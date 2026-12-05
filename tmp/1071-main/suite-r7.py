from pathlib import Path
from io import BytesIO
import math
import re
import numpy as np
from PIL import Image, ImageCms, ImageDraw, ImageFilter, ImageFont, ImageOps

ROOT=Path('tmp/1071-main')
SRC=Path('D:/\u9ed1\u4f1e\u7f8e\u5de5\u77e5\u8bc6\u5e93/1071')
BG=Path('raw/assets/generated/1071/suite-r1')
ASSETS=Path('raw/assets/generated/1071/suite-r7')
PLATES=Path('raw/assets/generated/1071/suite-r5')
import runpy
finish=runpy.run_path(str(ROOT/'retouch-r2.py'))['finish']
refine=runpy.run_path(str(ROOT/'finish-r7.py'))
metal=refine['metal_finish']
balance=refine['balance_plate']

def open_product(name):
    return metal(finish(Image.open(ROOT/name).convert('RGBA')),name)
DRAFT=Path('output/amazon-image-jobs/1071-24\u59572027\u7f8a\u5e74\u9879\u94fe/\u4e03\u56fe\u5ba1\u9605\u7a3f-R7')
WORK=ROOT/'suite-r7'
for folder in [WORK,DRAFT]: folder.mkdir(parents=True,exist_ok=True)
RES=Image.Resampling.LANCZOS
SRGB=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
BURG='#722722'
INK='#3B271F'
GOLD='#996E37'
FONT=Path('C:/Windows/Fonts')


def f(family,size):return ImageFont.truetype(str(FONT/family),size)


def read_photo(number):
    im=ImageOps.exif_transpose(Image.open(next(SRC.glob(f'*-{number}.jpg'))))
    if im.info.get('icc_profile'):
        im=ImageCms.profileToProfile(im,ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile'])),ImageCms.createProfile('sRGB'),outputMode='RGB')
    return im.convert('RGB')


def polygon(size,points):
    out=Image.new('L',size)
    ImageDraw.Draw(out).polygon([(round(x*2),round(y*2)) for x,y in points],fill=255)
    return np.asarray(out.filter(ImageFilter.GaussianBlur(.85)),dtype=np.float32)/255


def detail_photo(transparent=True):
    img=read_photo(22).resize((1410,1880),RES)
    rgb=np.array(img,dtype=np.float32)
    r,g,b=rgb.transpose(2,0,1)
    chroma=r-(g+b)*.5
    cord_mask=polygon(img.size,[(280,0),(406,0),(378,169),(374,228),(397,253),(399,303),(402,398),(394,455),(376,516),(338,519),(353,441),(352,386),(348,360),(349,274),(341,230),(313,142)])
    bead_mask=polygon(img.size,[(362,388),(381,386),(393,393),(395,408),(391,422),(381,432),(366,431),(355,423),(351,414),(352,401)])
    cord=np.maximum(np.clip((chroma-13)/30,0,1)*cord_mask, np.clip((120-np.max(rgb,axis=-1))/72,0,1)*bead_mask)
    pendant=polygon(img.size,[(350,486),(364,490),(374,500),(375,524),(395,521),(410,517),(427,524),(440,536),(448,563),(452,578),(472,587),(482,602),(482,617),(470,634),(463,650),(459,672),(454,686),(453,711),(459,725),(468,744),(468,758),(461,774),(441,792),(430,808),(417,817),(397,823),(374,820),(352,821),(329,827),(309,825),(287,815),(274,795),(268,775),(265,746),(265,721),(270,690),(262,666),(243,639),(235,622),(230,607),(233,593),(248,581),(259,572),(267,552),(271,534),(283,525),(296,522),(313,523),(329,528),(328,515),(331,503),(337,491)])
    gold=np.clip((r-b-13)/38,0,1)
    high=np.clip((np.max(rgb,axis=-1)-135)/105,0,1)
    shell=pendant*(1-gold)
    rgb=rgb*np.array([1.07,1.07,1.055]) + 3
    rgb+=pendant[...,None]*gold[...,None]*np.clip((220-g)[...,None]/170,0,1)*12
    if transparent:
        rgb=rgb*(1-shell[...,None]*.56) + shell[...,None]*.56*222
        pendant*=np.maximum(gold,.23+high*.67)
    else:
        rgb+=shell[...,None]*np.clip((np.max(rgb,axis=-1)-95)[...,None]/95,0,1)*50
    a=np.maximum(cord,pendant)
    return metal(finish(Image.fromarray(np.uint8(np.clip(np.dstack([rgb,a*255]),0,255))),.94))


REFRAME={
    '03':(34,36,1560,1562),
    '04':(67,119,1462,1514),
    '05':(110,60,1480,1430),
    '06':(170,176,1472,1478),
    '07':(40,80,1560,1600),
}


def save(im,name):
    if name[:2] in REFRAME:
        im=im.crop(REFRAME[name[:2]]).resize((1600,1600),RES)
    im.convert('RGB').save(DRAFT/(name+'.jpg'),quality=96,subsampling=0,icc_profile=SRGB)


def lay(canvas,im,xy,scale,angle=0,shadow=.13,soft=12):
    a=im.resize((max(1,round(im.width*scale)),max(1,round(im.height*scale))),RES)
    if angle:a=a.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    x,y=round(xy[0]),round(xy[1]); pos=(x-a.width//2,y-a.height//2)
    if shadow:
        b=45
        m=Image.new('L',(a.width+2*b,a.height+2*b));m.paste(a.getchannel('A'),(b,b))
        shadow_im=Image.new('RGBA',m.size,(47,24,15));shadow_im.putalpha(m.filter(ImageFilter.GaussianBlur(soft)).point(lambda v:round(v*shadow)))
        canvas.alpha_composite(shadow_im,(pos[0]-b+round(soft*.4),pos[1]-b+round(soft*.65)))
    canvas.alpha_composite(a,pos)


def teaser(visible,min_y=420):
    tile=visible.crop((420,min_y,990,1671))
    return tile.crop(tile.getchannel('A').getbbox())


def bg(num):
    hits=sorted(PLATES.glob(f'*suite-r5-{num}-bg*'),key=lambda p:p.stat().st_mtime)
    if not hits and num=='02':return card_texture(1600,1600)
    if not hits:hits=sorted(BG.glob(f'*suite-r1-{num}-bg*'),key=lambda p:p.stat().st_mtime)
    if not hits:raise FileNotFoundError(f'Missing reviewed Banana plate {num}')
    plate=ImageOps.fit(Image.open(hits[-1]).convert('RGB'),(1600,1600),RES).convert('RGBA')
    return balance(plate,num)


def fit_box(canvas,image,box,background=None):
    if background: canvas.paste(background,box)
    tile=ImageOps.fit(image.convert('RGB'),(box[2]-box[0],box[3]-box[1]),RES)
    canvas.paste(tile,box[:2])


def tracking(draw,xy,text,font,fill,step=3):
    x,y=xy
    for c in text:
        draw.text((x,y),c,font=font,fill=fill,anchor='lt');x+=draw.textlength(c,font=font)+step


def h_dimension(draw,x0,x1,y,caption):
    draw.line((x0,y,x1,y),fill=GOLD,width=3)
    for x in [x0,x1]:draw.line((x,y-14,x,y+14),fill=GOLD,width=3)
    draw.text(((x0+x1)/2,y+24),caption,font=f('segoeuib.ttf',35),fill=INK,anchor='mt')


def v_dimension(draw,x,y0,y1,caption):
    draw.line((x,y0,x,y1),fill=GOLD,width=3)
    for y in (y0,y1):draw.line((x-14,y,x+14,y),fill=GOLD,width=3)
    tag=Image.new('RGBA',(300,50)); d=ImageDraw.Draw(tag)
    d.text((150,24),caption,font=f('segoeuib.ttf',35),fill=INK,anchor='mm')
    draw._image.alpha_composite(tag.rotate(90,expand=True),(x-62,round((y0+y1-300)/2)))


def card_texture(w,h):
    y,x=np.mgrid[0:h,0:w]
    v=np.clip(((x-w*.25)/w)**2+((y-h*.17)/h)**2,0,1)
    data=np.broadcast_to(np.array([252.,247,238]),(h,w,3)).copy()
    data-=v[...,None]*np.array([5,8,14])
    rng=np.random.default_rng(6161)
    data+=rng.normal(0,.6,(h,w,1))
    return Image.fromarray(np.uint8(np.clip(data,0,255))).convert('RGBA')


def size_details():
    a=Image.blend(card_texture(1600,1600),bg('02'),.54); d=ImageDraw.Draw(a)
    tracking(d,(79,55),'YEAR OF THE GOAT / 2027',f('segoeuib.ttf',27),BURG,4.4)
    d.text((72,103),'Size & Details',font=f('georgia.ttf',104),fill=BURG,anchor='lt')
    d.rounded_rectangle((956,52,1520,225),radius=24,fill='#772721')
    d.text((995,70),'24 SETS',font=f('georgiab.ttf',66),fill='#FFF3D8',anchor='lt')
    d.text((995,158),'24 Necklaces + 24 Velvet Bags',font=f('segoeuib.ttf',33),fill='#FFF6E6',anchor='lt')
    d.line((83,244,1518,244),fill='#B88B51',width=3)
    for left,right,label in [(84,774,'GOAT PENDANT'),(826,1516,'DRAWSTRING BAG')]:
        d.rounded_rectangle((left,269,right,1063),radius=25,fill='#FFF9EE',outline='#E2C9A4',width=2)
        tracking(d,(left+36,302),label,f('segoeuib.ttf',33),BURG,4)
    detail=detail_photo(False)
    shape=teaser(detail,966)
    full_bag=open_product('bag-1.png')
    # The body heights share a single pixels-per-centimeter baseline. No anisotropic scaling.
    stage_base=831
    pixels_per_cm=48.
    charm_h=4*pixels_per_cm
    bag_h=9.5*pixels_per_cm
    lay(a,shape,(426,stage_base-charm_h/2),charm_h/shape.height,0,.14,11)
    lay(a,full_bag,(1174,stage_base-bag_h/2),bag_h/full_bag.height,0,.12,13)
    d.line((114,stage_base+15,747,stage_base+15),fill='#C5A879',width=2)
    d.line((856,stage_base+15,1489,stage_base+15),fill='#C5A879',width=2)
    d.text((426,430),'Size comparison',font=f('segoeui.ttf',29),fill='#765B47',anchor='mt')
    dimensions=[(111,747,'3.5 × 4 cm','1.38 × 1.57 in'),(853,1489,'7 × 9.5 cm','2.76 × 3.74 in')]
    for x0,x1,metric,imperial in dimensions:
        c=(x0+x1)//2
        d.rounded_rectangle((x0,874,x1,1037),radius=16,fill='#F3E5D0')
        d.text((c,893),metric,font=f('segoeuib.ttf',51),fill=BURG,anchor='mt')
        d.text((c,954),imperial,font=f('segoeuib.ttf',42),fill=INK,anchor='mt')
        d.text((c,1008),'Width × height',font=f('segoeui.ttf',24),fill='#664739',anchor='mt')
    original22=read_photo(22).resize((705,940),RES)
    original23=read_photo(23).resize((705,940),RES)
    original14=read_photo(14).resize((705,940),RES)
    photos=[original22.crop((234,540,478,815)),original23.crop((271,236,574,738)).transpose(Image.Transpose.ROTATE_90),original14.crop((151,160,519,560))]
    labels=['ZODIAC DESIGN FOR 2027','ADJUSTABLE SIZE','VELVET POUCH INCLUDED']
    for idx,(im,label) in enumerate(zip(photos,labels)):
        x=84+idx*485
        d.rounded_rectangle((x,1102,x+461,1528),radius=18,fill='#772721')
        fit_box(a,metal(finish(im,.95),'macro-bag' if idx==2 else ''),(x+5,1107,x+456,1437))
        d.text((x+230,1480),label,font=f('segoeuib.ttf',29),fill='#FFF4E0',anchor='mm')
    save(a,'02-\u5c3a\u5bf8\u6570\u91cf\u7ec6\u8282\u56fe')
    detail.save(WORK/'detail-opaque.png')
    detail_photo(True).save(WORK/'detail-transparent.png')
    original23.save(WORK/'photo-23.jpg',quality=95)




def anchor(canvas,photo,start,at,scale,angle=0,shadow=.12,soft=9):
    px,py=start
    radians=math.radians(angle)
    mx,my=(px-photo.width/2)*scale,(py-photo.height/2)*scale
    rx=mx*math.cos(radians)+my*math.sin(radians)
    ry=-mx*math.sin(radians)+my*math.cos(radians)
    lay(canvas,photo,(at[0]-rx,at[1]-ry),scale,angle,shadow,soft)


def restore(canvas,original,points,src_size=1024,soft=1.7):
    mask=Image.new('L',original.size)
    q=canvas.width/src_size
    ImageDraw.Draw(mask).polygon([(round(x*q),round(y*q)) for x,y in points],fill=255)
    mask=mask.filter(ImageFilter.GaussianBlur(soft))
    canvas.paste(original,(0,0),mask)


def source_tile(im,box):
    im=im.crop(box)
    al=im.getchannel('A')
    b=al.getbbox()
    return im.crop(b),(b[0]+box[0],b[1]+box[1])


def mask_for_scene(im):
    # Remove light tabletop contamination around the cord. Let the dark wood show
    # through unprinted shell regions while the embossed gold keeps its detail.
    a=np.array(im,dtype=np.float32)
    y=np.arange(im.height)[:,None]
    rgb=a[:,:,:3]; r,g,b=rgb.transpose(2,0,1)
    alpha=a[:,:,3]/255
    below=y>im.height*.821
    red=np.clip((r-(g+b)/2-11)/31,0,1)
    fringe=(1-alpha)*(1-red)
    rgb*=1-np.where(below,0,.62*fringe)[...,None]
    gold=np.clip((r-b-17)/32,0,1)
    glint=np.clip((np.max(rgb,axis=-1)-176)/79,0,1)
    a[:,:,3]*=np.where(below,np.maximum(gold,.19+.58*glint),.70+.30*red)
    return Image.fromarray(np.uint8(np.clip(a,0,255)))


def tabletop():
    a=bg('03')
    open_p=open_product('bag-1.png')
    closed=open_product('bag-14.png')
    chain=mask_for_scene(open_product('necklace-27-r3.png'))
    stage_ppcm=48.
    pouch_height=9.5*stage_ppcm
    # A tied pouch may extend below its actual fabric body with the tassels.
    lay(a,open_p,(364,443),pouch_height/open_p.height,24,.20,17)
    lay(a,closed,(1242,1138),pouch_height/885,-15,.22,18)
    charm_scale=4*stage_ppcm/277.
    anchor(a,chain,(109,1405),(558,1145),charm_scale,-21,.23,12)
    anchor(a,chain,(109,1405),(984,694),charm_scale,-31,.20,12)
    save(a,'03-\u5c55\u793a\u56fe\uff08CCT\uff09')


def open_pouch(photo):
    # Sample only the real gold hem to build a side-facing opening for the packing proof.
    # The front red velvet, original mark and original drawstrings stay photographic.
    gap=93
    result=Image.new('RGBA',(photo.width,photo.height+gap))
    texture=ImageOps.fit(photo.crop((251,32,637,198)).convert('RGB'),(590,146),RES)
    rim=Image.new('RGBA',(590,146))
    out=Image.new('L',rim.size);d=ImageDraw.Draw(out);d.ellipse((0,0,589,144),fill=255)
    rim.paste(texture,(0,0));rim.putalpha(out.filter(ImageFilter.GaussianBlur(1.75)))
    inner=Image.new('RGBA',rim.size)
    mat=Image.new('L',rim.size);dr=ImageDraw.Draw(mat);dr.ellipse((21,21,568,127),fill=255)
    surf=np.asarray(texture,dtype=np.float32)
    dep=(.48-.25*np.linspace(0,1,146))[:,None,None]
    face=surf*dep+np.array([14,10,4])
    inner.paste(Image.fromarray(np.uint8(np.clip(face,0,255))),(0,0));inner.putalpha(mat.filter(ImageFilter.GaussianBlur(2.2)))
    rim.alpha_composite(inner)
    result.alpha_composite(rim,(148,7))
    result.alpha_composite(photo,(0,gap))
    return result


def packing():
    original=bg('04');a=original.copy()
    full_bag=open_product('bag-1.png')
    tied=open_product('bag-14.png')
    flat=open_product('bag-9-r1.png')
    detail=Image.open(WORK/'detail-opaque.png').convert('RGBA')
    charm,offset=source_tile(detail,(411,430,1000,1667))
    lay(a,flat,(427,1287),.357,5,.22,18)
    lay(a,tied,(357,1041),.385,-10,.23,16)
    lay(a,open_pouch(full_bag),(730,1100),.352,-1,.23,18)
    anchor(a,charm,(713-offset[0],431-offset[1]),(591,671),.232,8,.075,7)
    restore(a,original,[(349,367),(376,370),(408,405),(398,421),(388,435),(379,445),(367,446),(355,439),(350,419),(343,399)],soft=1.3)
    restore(a,original,[(529,544),(548,529),(570,516),(594,507),(623,502),(651,508),(659,521),(625,537),(594,545),(567,556),(546,569),(535,571),(525,563),(524,556)],soft=1.7)
    save(a,'04-细节图（XJT）')



def point(q):return (q[0]*1.5625,q[1]*1.5625)


def fabric_bank():
    import cv2
    base=np.array(open_product('necklace-27.png'),dtype=np.float32)
    ys=np.arange(803,963,dtype=np.float32)
    mid=np.array([np.median(np.flatnonzero(base[int(y),:115,3]>90)) for y in ys],dtype=np.float32)
    columns=mid[:,None]+np.arange(-7,7.2,.35,dtype=np.float32)[None,:]
    grid=np.broadcast_to(ys[:,None],columns.shape).copy()
    return cv2.remap(base,columns,grid,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def fiber(canvas,controls,diameter,depth=.13):
    from scipy.spatial import cKDTree
    path=[]
    for pts in controls:
        start,b,c,end=np.array([point(x) for x in pts]); t=np.linspace(0,1,850)[:,None]
        path.extend((1-t)**3*start+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*end)
    path=np.array(path)
    minx,miny=np.floor(path.min(axis=0)-diameter-6).astype(int)
    maxx,maxy=np.ceil(path.max(axis=0)+diameter+7).astype(int)
    h,w=maxy-miny,maxx-minx
    y,x=np.indices((h,w)); loc=np.c_[x.ravel()+minx,y.ravel()+miny]
    ds,ii=cKDTree(path).query(loc); keep=ds<diameter*.56
    sx,sy=x.ravel()[keep],y.ravel()[keep]
    tangent=np.gradient(path,axis=0); tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    ids=ii[keep]; rel=loc[keep]-path[ids]
    cross=rel[:,0]*tangent[ids,1]-rel[:,1]*tangent[ids,0]
    length=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    bank=fabric_bank()
    xx=np.clip(np.round((cross/diameter+.5)*(bank.shape[1]-1)).astype(int),0,bank.shape[1]-1)
    step=np.mod(length[ids]*2.1,2*(bank.shape[0]-1)); yy=np.minimum(step,2*(bank.shape[0]-1)-step).astype(int)
    extract=bank[yy,xx].copy();extract[:,:3]*=np.array([1.10,1.06,1.035]);extract[:,3]*=np.clip((diameter*.57-np.abs(cross))*1.15,0,1)
    out=np.zeros((h,w,4),dtype=np.uint8);out[sy,sx]=np.uint8(np.clip(extract,0,255))
    tile=Image.fromarray(out); a=tile.getchannel('A').filter(ImageFilter.GaussianBlur(1.5)).point(lambda v:round(v*depth))
    shadow=Image.new('RGBA',tile.size,(65,28,17));shadow.putalpha(a)
    canvas.alpha_composite(shadow,(minx+1,miny+2));canvas.alpha_composite(tile,(minx,miny))


def necklace_on_model(a,left,right,knot,scale,gravity=0):
    detail=Image.open(WORK/'detail-opaque.png').convert('RGBA')
    neck,off=source_tile(detail,(419,450,995,1670))
    delta=2.1 if scale>.15 else 1.65
    lx,ly=left; rx,ry=right; x,y=knot
    def span(start,end):
        a,b=start; c,d=end
        dx,dy=c-a,d-b
        return (start,(a+dx*.215,b+dy*.305),(a+dx*.67,b+dy*.785),end)
    fiber(a,[span(left,(x-delta,y)),span(right,(x+delta,y))],6.1 if scale>.15 else 4.6)
    anchor(a,neck,(724-off[0],450-off[1]),point(knot),scale,gravity,.19,6)


def wearing():
    original=bg('05'); a=original.copy()
    necklace_on_model(a,(447,450),(652,450),(551,641),.151,0)
    restore(a,original,[(438,446),(444,439),(455,441),(455,452),(452,459),(447,464),(441,464),(438,458)],soft=1.5)
    restore(a,original,[(647,443),(653,440),(661,444),(660,454),(655,462),(648,463),(645,457)],soft=1.4)
    bag=open_product('bag-14.png')
    lay(a,bag,point((472,729)),.174,-7,.22,11)
    # The two visible supporting fingertips sit in front of the lower right pouch edge.
    restore(a,original,[(398,781),(421,765),(443,757),(462,752),(482,747),(499,747),(502,753),(500,759),(494,767),(483,773),(466,776),(453,779),(445,785),(442,796),(432,805),(400,811)],soft=1.4)
    restore(a,original,[(502,757),(507,752),(515,753),(521,760),(526,779),(523,794),(515,806),(507,805),(502,797),(499,782)],soft=1.4)
    save(a,'05-场景图1-越南新年佩戴')


def contact(a,at,radii,depth=.28,radius=12):
    x,y=point(at);rx,ry=point(radii)
    alpha=Image.new('L',a.size)
    ImageDraw.Draw(alpha).ellipse((round(x-rx),round(y-ry),round(x+rx),round(y+ry)),fill=round(255*depth))
    surface=Image.new('RGBA',a.size,(72,40,23));surface.putalpha(alpha.filter(ImageFilter.GaussianBlur(radius)))
    a.alpha_composite(surface)


def decorating():
    original=bg('06');a=original.copy()
    chain=mask_for_scene(open_product('necklace-27-r3.png'))
    anchor(a,chain,(213,10),point((434,392)),.232,-7,.067,7)
    restore(a,original,[(447,365),(451,365),(451,370),(441,387),(436,399),(433,406),(430,412),(424,413),(419,408),(419,403),(423,399),(429,395),(434,385),(442,374)],soft=1.3)
    flat=open_product('bag-9-r1.png')
    contact(a,(492,907),(52,10),.24,11)
    lay(a,flat,point((491,891)),.195,9,.23,14)
    save(a,'06-场景图2-越南新年装饰')


def reunion():
    original=bg('07-refine');a=original.copy()
    necklace_on_model(a,(431,453),(528,449),(490,563),.133,0)
    restore(a,original,[(424,440),(437,434),(444,448),(440,457),(434,463),(429,463),(424,455)],soft=1.5)
    restore(a,original,[(518,442),(525,439),(534,442),(535,451),(531,458),(525,459),(520,452)],soft=1.5)
    pouch=open_product('bag-14.png')
    flat=open_product('bag-9-r1.png')
    contact(a,(456,859),(59,13),.33,12)
    lay(a,flat,point((455,835)),.219,11,.24,14)
    anchor(a,pouch,(555,10),point((582,588)),.137,6,.15,7)
    # Front occlusion by the giver's pinch and the recipient's supporting palm.
    restore(a,original,[(557,566),(574,554),(587,557),(595,568),(593,579),(589,591),(581,599),(575,605),(569,602),(568,592),(563,583),(557,576)],soft=1.4)
    restore(a,original,[(518,651),(540,648),(561,649),(583,655),(602,655),(628,653),(645,650),(655,654),(658,659),(654,666),(638,673),(617,681),(597,688),(572,692),(549,688),(529,680),(515,674),(507,669),(509,661)],soft=1.4)
    save(a,'07-\u573a\u666f\u56fe3-\u8d8a\u5357\u65b0\u5e74\u56e2\u5706')


if __name__=='__main__':
    import shutil
    shutil.copyfile(ROOT/'1071-ST-v11-r7.jpg',DRAFT/'01-\u9996\u56fe\uff08ST\uff09.jpg')
    for fn in (size_details,tabletop,packing,wearing,decorating,reunion):fn()
