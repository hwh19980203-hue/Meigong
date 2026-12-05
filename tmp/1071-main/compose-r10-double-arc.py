from pathlib import Path
from io import BytesIO

import cv2
import numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageCms
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree

ROOT=Path('tmp/1071-main')
p=ROOT/'compose-r9-soft-gold.py'
grade_source=p.read_text(encoding='utf-8-sig').split("r8['r7']['metal']=soft_gold",1)[0]
style={}
exec(compile(grade_source,str(p),'exec'),style)
r8=style['r8']
smooth=style['smooth']
base=style['soft_gold']
job=r8['job']
before=style['candidate']
after=job/'01-\u9996\u56fe\uff08ST\uff09-R10-\u53cc\u5c42\u5f27\u7ebf.jpg'
board=job/'1071-\u9996\u56fe\u7ea2\u7ef3\u5bf9\u7167-R10.jpg'
work=ROOT/'suite-r10'
work.mkdir(exist_ok=True)


def center_arch():
    bends=[
        ((25.1,292),(37.1,220),(36.2,123),(101.7,69.4)),
        ((101.7,69.4),(147.7,31.75),(182.3,17.8),(219.2,12.7)),
        ((219.2,12.7),(275.1,4.97),(313.4,62.0),(325.4,104.0)),
        ((325.4,104.0),(346.9,179.25),(322.9,252.7),(298.9,322.9)),
    ]
    t=np.linspace(0,1,1100)[:,None]
    segments=[]
    for start,p1,p2,end in np.asarray(bends,dtype=np.float32):
        paths=(1-t)**3*start+3*(1-t)**2*t*p1+3*(1-t)*t**2*p2+t**3*end
        segments.append(paths[:-1])
    path=np.vstack([*segments,np.asarray(bends[-1][-1])])
    arc=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    travel=np.linspace(0,arc[-1],2100)
    core=np.c_[np.interp(travel,arc,path[:,0]),np.interp(travel,arc,path[:,1])]
    tangent=np.gradient(core,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    outward=np.c_[tangent[:,1],-tangent[:,0]]
    ends=np.minimum(smooth(travel/105),smooth((travel[-1]-travel)/105))
    half_gap=5.55+3.2*ends
    return core,outward,half_gap,travel


def texture(data):
    # Straighten only the texture strips sampled from the two separated photographed strands at the crest.
    xs=np.arange(138,281,dtype=np.float32)
    cross=np.linspace(-7.5,7.5,49,dtype=np.float32)
    center=[[],[]]
    for x in xs.astype(int):
        ink=np.flatnonzero(data[:68,x,3]>.42)
        strokes=np.split(ink,np.flatnonzero(np.diff(ink)>1)+1)
        strokes=[s for s in strokes if len(s)>4]
        assert len(strokes)==2,(x,strokes)
        for i,s in enumerate(strokes):
            center[i].append((s[0]+s[-1])*.5)
    strips=[]
    for ys in center:
        yc=gaussian_filter1d(np.array(ys,dtype=np.float32),1.6,mode='nearest')
        slope=np.gradient(yc)
        scale=np.sqrt(1+slope*slope)
        mx=xs[:,None]-slope[:,None]/scale[:,None]*cross
        my=yc[:,None]+cross/scale[:,None]
        strips.append(cv2.remap(data,mx.astype(np.float32),my.astype(np.float32),cv2.INTER_LINEAR))
    return strips


def draw_strand(path,travel,strip,size,phase):
    h,w=size
    grid=np.indices((h,w))
    xy=np.c_[grid[1].ravel(),grid[0].ravel()]
    d,i=cKDTree(path).query(xy)
    near=d<8.9
    coords=xy[near]; pick=i[near]
    local=coords-path[pick]
    tangent=np.gradient(path,axis=0)
    tangent/=np.linalg.norm(tangent,axis=1)[:,None]
    cross=local[:,1]*tangent[pick,0]-local[:,0]*tangent[pick,1]
    interval=strip.shape[0]-1
    phasepos=np.mod(travel[pick]*.92+phase,2*interval)
    us=np.minimum(phasepos,2*interval-phasepos)
    vs=np.clip((cross+7.5)*(strip.shape[1]-1)/15,0,strip.shape[1]-1)
    sample=cv2.remap(strip,vs.astype(np.float32)[:,None],us.astype(np.float32)[:,None],cv2.INTER_LINEAR)[:,0,:]
    sample*=np.clip((7.9-np.abs(cross))*.92,0,1)[:,None]
    out=np.zeros((h,w,4),dtype=np.float32)
    out[coords[:,1],coords[:,0]]=sample
    return out


def tidy_loop(photo):
    rgba=np.asarray(photo.convert('RGBA'),dtype=np.float32)/255
    h=326
    raw=rgba[:h].copy()
    raw[:,:,:3]*=raw[:,:,3,None]
    core,normal,half_gap,travel=center_arch()
    strips=texture(raw)
    far=draw_strand(core+normal*half_gap[:,None],travel,strips[0],raw.shape[:2],12)
    near=draw_strand(core-normal*half_gap[:,None],travel,strips[1],raw.shape[:2],98)
    arch=near+far*(1-near[:,:,3:4])
    y,x=np.ogrid[:h,:raw.shape[1]]
    # Below the join, keep the original photographed cord and its adjustable knots.
    change=np.where(x<165,1.-smooth((y-249)/33),1.-smooth((y-285)/28))
    composite=raw*(1-change[:,:,None])+arch*change[:,:,None]
    opacity=composite[:,:,3:4]
    composite[:,:,:3]=np.divide(composite[:,:,:3],opacity,out=np.zeros_like(composite[:,:,:3]),where=opacity>1.e-7)
    result=np.array(photo.convert('RGBA'),copy=True)
    active=change>0
    result[:h][active]=np.uint8(np.clip(composite[active]*255+.5,0,255))
    assert np.array_equal(result[h:],np.asarray(photo.convert('RGBA'))[h:])
    return Image.fromarray(result)


def finish(photo,key='',strength=1.):
    graded=base(photo,key,strength)
    if key:
        return graded
    loop=tidy_loop(graded)
    sample=loop.crop((0,0,loop.width,430))
    white=Image.new('RGBA',sample.size,'white')
    white.alpha_composite(sample)
    white.convert('RGB').save(work/'arc-source-preview.jpg',quality=96)
    return loop


with Image.open(before) as checked:
    srgb=checked.info['icc_profile']


def export_first(canvas,index,reframe=True):
    assert index=='01' and not reframe
    canvas.convert('RGB').save(after,quality=97,subsampling=0,icc_profile=srgb)


r8['r7']['metal']=finish
r8['main'].__globals__['save']=export_first
r8['main']()

old=np.asarray(Image.open(before))
new=np.asarray(Image.open(after))
assert old.shape==new.shape==(1600,1600,3)
assert np.array_equal(old[800:],new[800:])
assert all(p.min()==255 for p in (new[:20],new[-20:],new[:,:20],new[:,-20:]))
print('Verified: same RGB pixels from row 800 down, pure white edges.')

canvas=Image.new('RGB',(1240,1035),'#F6F0E7')
draw=ImageDraw.Draw(canvas)
font=Path('C:/Windows/Fonts/msyhbd.ttc')
draw.text((25,16),'1071 \u9996\u56fe\u7ea2\u7ef3\u5bf9\u7167',font=ImageFont.truetype(str(font),34),fill='#652D26')
draw.line((25,68,1215,68),fill='#C4A477',width=2)
for i,(path,name) in enumerate(((before,'R9 \u539f\u7ea2\u7ef3'),(after,'R10 \u53cc\u5c42\u5f27\u7ebf'))):
    x=25+i*605
    image=Image.open(path).convert('RGB')
    draw.text((x,78),name,font=ImageFont.truetype(str(font),25),fill='#652D26')
    canvas.paste(image.resize((585,585),Image.Resampling.LANCZOS),(x,116))
    canvas.paste(image.crop((1064,63,1454,453)).resize((317,317),Image.Resampling.LANCZOS),(x+134,707))
canvas.save(board,quality=96,subsampling=0,icc_profile=srgb)
