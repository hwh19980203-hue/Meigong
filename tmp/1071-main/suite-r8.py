from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile, ZIP_DEFLATED
from xml.etree import ElementTree as ET
import hashlib
import math
import runpy
import struct

import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont
from scipy.spatial import cKDTree

ROOT = Path('tmp/1071-main')
r7 = runpy.run_path(str(ROOT / 'suite-r7.py'))
source = r7['DRAFT']
job = source.parent
draft = job / '\u4e03\u56fe\u4e0a\u67b6\u5019\u9009-R8'
work = ROOT / 'suite-r8'
for directory in (draft, work):
    directory.mkdir(parents=True, exist_ok=True)
files = sorted(source.glob('*.jpg'))
names = [file.name for file in files]
resample = Image.Resampling.LANCZOS
lay, anchor, restore, point = (r7[name] for name in ('lay','anchor','restore','point'))
product, bg = r7['open_product'], r7['bg']


def save(image, index, reframe=True):
    if reframe and index in r7['REFRAME']:
        image = image.crop(r7['REFRAME'][index]).resize((1600, 1600), resample)
    image.convert('RGB').save(draft / names[int(index)-1], quality=97, subsampling=0, icc_profile=r7['SRGB'])


def main():
    mod = runpy.run_path(str(ROOT / 'compose-v9-straight-r3.py'))
    finish = r7['metal']
    chain = finish(mod['grade'](Image.open(ROOT / 'necklace-27-r3.png').convert('RGBA'),1.0))
    front = finish(mod['grade'](Image.open(ROOT / 'bag-1.png').convert('RGBA'),1.1),'bag-1.png')
    tied = finish(mod['grade'](Image.open(ROOT / 'bag-14.png').convert('RGBA'),.9),'bag-14.png')
    side = finish(mod['finish'](Image.open(ROOT / 'bag-9-r1.png').convert('RGBA')),'bag-9-r1.png')
    add = mod['add']
    canvas=Image.new('RGBA',(3200,3200),'white')
    for row,(count,x0,dx,y,angle) in enumerate(((12,178,65,382,16),(11,160,68,748,-6))):
        for i in range(count):
            add(canvas,chain,(x0+dx*i,y+(0,1,0,-1,0,2)[i%6]),(109,1405),.229,angle+(-2,1,3,-2,2,1)[(i+row)%6],.055)
    for count,x0,dx,y in ((10,154,70,965),(10,168,70,1218)):
        for i in range(count):
            add(canvas,tied,(x0+dx*i,y+i*.6),(567,588),.211,-1+(0,-3,3,0,3,-1)[i%6]*.38,.145)
    for xy in ((1220,1350),(1190,1304),(1160,1258)):
        add(canvas,side,xy,(side.width*.52,side.height*.50),.378,10,.175)
    add(canvas,front,(1197,1050),(464,566),.498,4,.175)
    add(canvas,chain,(1390,1340),(109,1405),.895,10,.113)
    image = canvas.resize((1600,1600),resample)
    save(image,'01',False)


def grey_wood(plate):
    rgb = np.asarray(plate.convert('RGB'),np.float32)
    y = rgb @ np.array([.213,.715,.072],np.float32)
    # Transform the existing diffuse grain while retaining luminance detail and light direction.
    grey = 31 + y*.655
    silver = np.stack((grey+2.5,grey+4.5,grey+6.5),axis=-1)
    cool = silver+(rgb-y[...,None])*.115
    # Keep the small festive branch and the corner fabric red.
    hh,ww = y.shape
    branch_mask=Image.new('L',plate.size)
    draw=ImageDraw.Draw(branch_mask)
    draw.polygon(((0,0),(336,0),(164,118),(15,265),(0,280)),fill=255)
    draw.polygon(((1510,1500),(1599,1470),(1599,1599),(1507,1599)),fill=255)
    r,g,b=rgb.transpose(2,0,1)
    branch=np.asarray(branch_mask.filter(ImageFilter.GaussianBlur(16)),np.float32)/255.
    keep=np.maximum(np.clip((.38*r-g+20)/22,0,1)*np.clip((r-b-12)/29,0,1),np.clip((71-y)/55,0,1))
    weight=(branch*keep)[...,None]
    return Image.fromarray(np.uint8(np.clip(cool*(1-weight)+rgb*weight+.5,0,255))).convert('RGBA')


def tabletop():
    a=grey_wood(bg('03'))
    loose=product('bag-1.png')
    tied=product('bag-14.png')
    chain=r7['mask_for_scene'](product('necklace-27-r3.png'))
    pouch=9.5*48
    lay(a,loose,(364,443),pouch/loose.height,24,.20,17)
    lay(a,tied,(1242,1138),pouch/885,-15,.22,18)
    scale=4*48/277
    anchor(a,chain,(109,1405),(558,1145),scale,-21,.23,12)
    anchor(a,chain,(109,1405),(984,694),scale,-31,.20,12)
    save(a,'03')


def packing():
    original=bg('04')
    a=original.copy()
    loose=product('bag-1.png')
    tied=product('bag-14.png')
    flat=product('bag-9-r1.png')
    detail=Image.open(r7['WORK']/'detail-opaque.png').convert('RGBA')
    charm,offset=r7['source_tile'](detail,(411,430,1000,1667))
    lay(a,flat,(420,1302),.340,5,.24,13)
    lay(a,tied,(331,1041),.378,-10,.24,14)
    # Use the real mouth from the uncinched bag photographed flat. Present the moment before insertion.
    r7['contact'](a,(467,798),(66,13),.31,13)
    lay(a,loose,(731,1090),.350,5,.26,13)
    anchor(a,charm,(713-offset[0],431-offset[1]),(591,671),.224,17,.065,6)
    restore(a,original,[(349,367),(376,370),(408,405),(398,421),(388,435),(379,445),(367,446),(355,439),(350,419),(343,399)],soft=1.3)
    restore(a,original,[(523,552),(529,541),(549,527),(570,516),(594,507),(623,502),(651,508),(659,521),(625,537),(598,547),(568,556),(546,569),(535,571),(527,570),(522,563)],soft=1.45)
    save(a,'04')


def bezier(nodes):
    p=[]
    for controls in nodes:
        a,b,c,d=np.asarray([point(x) for x in controls])
        t=np.linspace(0,1,700)[:,None]
        pts=(1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d
        p.extend(pts[:-1])
    p.append(d)
    return np.asarray(p)


def fitted_cord(canvas, segments, diameter, bank, right=False):
    path=bezier(segments)
    vector=np.gradient(path,axis=0)
    vector/=np.maximum(np.linalg.norm(vector,axis=1),.0001)[:,None]
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    x0,y0=np.floor(path.min(axis=0)-10).astype(int)
    x1,y1=np.ceil(path.max(axis=0)+11).astype(int)
    ys,xs=np.indices((y1-y0,x1-x0))
    points=np.c_[xs.ravel()+x0,ys.ravel()+y0]
    dist,index=cKDTree(path).query(points)
    keep=dist<4.75
    index=index[keep]
    t=length[index]
    offset=points[keep]-path[index]
    cross=offset[:,0]*vector[index,1]-offset[:,1]*vector[index,0]
    width=diameter*(.93+.08*np.sin(t/54)+.025*np.sin(t/9))
    skim=np.clip((t+.15)/9,0,1)
    width*=.80+.20*skim
    col=np.clip(np.round((cross/width+.5)*(bank.shape[1]-1)).astype(int),0,bank.shape[1]-1)
    step=np.mod(t*1.72,2*(bank.shape[0]-1))
    row=np.minimum(step,2*(bank.shape[0]-1)-step).astype(int)
    sampled=bank[row,col].copy()
    bright=np.clip((sampled[:,:3]-np.array([104,17,12]))*.84+np.array([121,27,21]),0,255)
    cloth=np.clip((t-107.)/39.,0,1)
    side=.93 if right else 1.03
    ambient=side*(.72+.28*skim)*(.88+.12*cloth)
    sampled[:,:3]=bright*ambient[:,None]
    red_plate=np.asarray(canvas.getchannel('R'),np.float32)[points[keep,1],points[keep,0]]
    low,high=(17,102) if right else (67,171)
    exposed=np.clip((red_plate-low)/(high-low),0,1)
    exposed=exposed*exposed*(3-2*exposed)
    over_hair=1.-np.clip((t-76.)/23.,0,1)
    hair_matte=1.-over_hair*(1.-exposed)
    sampled[:,3]*=np.clip((width*.56-np.abs(cross))*1.08,0,1)*skim*hair_matte
    arr=np.zeros((y1-y0,x1-x0,4),np.uint8)
    arr[ys.ravel()[keep],xs.ravel()[keep]]=np.uint8(np.clip(sampled,0,255))
    tile=Image.fromarray(arr).filter(ImageFilter.GaussianBlur(.32))
    matte=tile.getchannel('A')
    for radius,opacity,dx,dy in ((2.6,.23,2,3),(.85,.15,1,1)):
        shadow=Image.new('RGBA',tile.size,(64,39,31))
        shadow.putalpha(matte.filter(ImageFilter.GaussianBlur(radius)).point(lambda v:round(v*opacity)))
        canvas.alpha_composite(shadow,(x0+dx,y0+dy))
    canvas.alpha_composite(tile,(x0,y0))


def wearing():
    original=bg('05')
    a=original.copy()
    bank=r7['fabric_bank']()
    left=[((469.5,431),(467.2,446),(467.1,460),(473.7,479.4)),((473.7,479.4),(488.2,531),(516.0,587),(545.6,631.7))]
    right=[((626.4,421),(635.7,437),(640.5,453),(637.7,470.4)),((637.7,470.4),(631.8,521),(586.1,592),(549.3,631.8))]
    fitted_cord(a,left,4.9,bank)
    fitted_cord(a,right,4.75,bank,True)
    translucent=Image.open(r7['WORK']/'detail-transparent.png').convert('RGBA')
    solid=Image.open(r7['WORK']/'detail-opaque.png').convert('RGBA')
    rows=np.arange(solid.height)
    opacity=.57+.43*(np.clip((1065-rows)/105,0,1))
    weights=np.broadcast_to(np.uint8(opacity[:,None]*255),(solid.height,solid.width))
    detail=Image.composite(solid,translucent,Image.fromarray(weights))
    pendant,off=r7['source_tile'](detail,(419,450,995,1670))
    anchor(a,pendant,(724-off[0],450-off[1]),point((547.7,631.7)),.150,-2,.19,4)
    lay(a,product('bag-14.png'),point((472,729)),.174,-7,.22,11)
    restore(a,original,[(398,781),(421,765),(443,757),(462,752),(482,747),(499,747),(502,753),(500,759),(494,767),(483,773),(466,776),(453,779),(445,785),(442,796),(432,805),(400,811)],soft=1.4)
    restore(a,original,[(502,757),(507,752),(515,753),(521,760),(526,779),(523,794),(515,806),(507,805),(502,797),(499,782)],soft=1.4)
    save(a,'05')


XMP_URI=b'http://ns.adobe.com/xap/1.0/\0'
XMP=(b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">'
     b'<rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:subject><rdf:Bag>'
     b'<rdf:li>contains-synthetic-performer</rdf:li></rdf:Bag></dc:subject></rdf:Description>'
     b'</rdf:RDF></x:xmpmeta>')


def tag_person(path):
    data=path.read_bytes()
    assert data[:2]==b'\xff\xd8'
    if XMP_URI not in data:
        payload=XMP_URI+XMP
        path.write_bytes(data[:2]+b'\xff\xe1'+struct.pack('>H',len(payload)+2)+payload+data[2:])
    meta=Image.open(path).info.get('xmp')
    assert meta is not None
    tag=ET.fromstring(meta).find('.//{http://purl.org/dc/elements/1.1/}subject/{http://www.w3.org/1999/02/22-rdf-syntax-ns#}Bag/{http://www.w3.org/1999/02/22-rdf-syntax-ns#}li')
    assert tag is not None and tag.text=='contains-synthetic-performer'


def contact_sheet():
    montage=Image.new('RGB',(1792,1080),'#F5EEE4')
    draw=ImageDraw.Draw(montage)
    font=Path('C:/Windows/Fonts/msyh.ttc')
    bold=Path('C:/Windows/Fonts/msyhbd.ttc')
    labels=['\u9996\u56fe\uff08ST\uff09','\u5c3a\u5bf8\u4e0e\u6570\u91cf','\u684c\u9762\u5c55\u793a','\u6253\u5305\u7ec6\u8282','\u65b0\u5e74\u4f69\u6234','\u8d8a\u5357\u65b0\u5e74\u88c5\u9970','\u56e2\u5706\u9001\u793c']
    draw.text((45,34),'1071 \u7f8a\u5e74\u9879\u94fe',font=ImageFont.truetype(str(bold),46),fill='#722722')
    draw.text((1747,65),'R8 \u4eae\u91d1\u7cbe\u4fee',font=ImageFont.truetype(str(font),25),fill='#644137',anchor='ra')
    draw.line((45,109,1747,109),fill='#C6A171',width=2)
    for i,name in enumerate(names):
        x=45+i*429 if i<4 else 259+(i-4)*429
        y=135+(i//4)*461
        im=Image.open(draft/name)
        assert im.size==(1600,1600) and im.mode=='RGB' and im.format=='JPEG' and im.info.get('icc_profile')
        im.verify()
        im=Image.open(draft/name)
        montage.paste(im.resize((415,415),resample),(x,y))
        draw.text((x,y+438),f'{i+1:02}',font=ImageFont.truetype(str(bold),23),fill='#722722',anchor='lm')
        draw.text((x+47,y+438),labels[i],font=ImageFont.truetype(str(font),24),fill='#4C352A',anchor='lm')
    montage.save(job/'1071-\u4e03\u56fe\u603b\u89c8-R8.jpg',quality=96,subsampling=0,icc_profile=r7['SRGB'])
    for i,box in ((4,(390,580,1180,1380)),(5,(410,550,1160,1360))):
        Image.open(draft/names[i-1]).crop(box).save(work/f'{i:02}-crop.jpg',quality=95)


if __name__=='__main__':
    main()
    for index in (2,6,7):
        copyfile(files[index-1],draft/names[index-1])
    tabletop()
    packing()
    wearing()
    for index in (4,5,6,7):
        tag_person(draft/names[index-1])
    contact_sheet()
    print('R8: seven files and contact sheet')
