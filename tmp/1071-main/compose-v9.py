import math
from pathlib import Path
import runpy
import numpy as np
import cv2
from PIL import Image, ImageCms, ImageFilter
from scipy.spatial import cKDTree

WORK=Path('tmp/1071-main')
STUDIO=runpy.run_path(str(WORK/'compose-v8-unwarped.py'))
add=STUDIO['add']
grade=STUDIO['grade']


def bezier(a,b,c,d,count):
    t=np.linspace(0,1,count)[:,None]
    return (1-t)**3*a+3*(1-t)**2*t*b+3*(1-t)*t**2*c+t**3*d


def cord_texture(photo):
    rgba=np.asarray(photo,dtype=np.float32)
    center=[]
    for y in range(792,976):
        xx=np.flatnonzero(rgba[y,:112,3]>98)
        center.append(np.median(xx))
    x=np.array(center,dtype=np.float32)
    pixels=np.arange(-6.6,6.8,.4,dtype=np.float32)
    xs=x[:,None]+pixels[None,:]
    ys=np.broadcast_to(np.arange(792,976,dtype=np.float32)[:,None],xs.shape).copy()
    return cv2.remap(rgba,xs,ys,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)


def oval_wind(horizontal, turns, rotate):
    start=2.27
    finish=2*math.pi*turns+0.88
    angle=np.linspace(start,finish,3700)
    f=np.linspace(0,1,len(angle))
    rx=horizontal-10*f
    ry=45-7*f
    cx=115+3*f
    cy=61+10*f
    dx=rx*np.cos(angle)
    dy=ry*np.sin(angle)
    r=math.radians(rotate)
    spiral=np.c_[cx+dx*math.cos(r)-dy*math.sin(r),cy+dx*math.sin(r)+dy*math.cos(r)]
    entry=bezier(np.array([93.,152.]),np.array([89.,124.]),np.array([50.,117.]),spiral[0],100)
    exit=bezier(spiral[-1],np.array([154.,114.]),np.array([139.,128.]),np.array([132.,152.]),100)
    path=np.concatenate((entry[:-1],spiral,exit[1:]))
    distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    idx=np.unique(distance,return_index=True)[1]
    distance=distance[idx]; path=path[idx]
    regular=np.arange(0,distance[-1],.48)
    curve=np.c_[np.interp(regular,distance,path[:,0]),np.interp(regular,distance,path[:,1])]
    return curve,regular


def lay_coil(photo, curve, arc, band):
    cut_y=950
    base=np.zeros((156,photo.width,4),dtype=np.uint8)
    tang=np.gradient(curve,axis=0)
    norm=np.linalg.norm(tang,axis=1)
    tangent=tang/norm[:,None]
    y,x=np.indices(base.shape[:2])
    q=np.c_[x.ravel(),y.ravel()]
    ds,ix=cKDTree(curve).query(q)
    hit=ds<7.2
    q=q[hit]; j=ix[hit]
    relative=q-curve[j]
    side=relative[:,0]*tangent[j,1]-relative[:,1]*tangent[j,0]
    u=np.clip(((side+6.6)/.4).astype(int),0,band.shape[1]-1)
    interval=band.shape[0]-1
    v=np.mod(arc[j]*.98,2*interval)
    v=np.minimum(v,2*interval-v).astype(int)
    sampled=band[v,u].copy()
    matte=np.clip(7.1-np.abs(side),0,1)
    sampled[:,3]*=matte
    base[q[:,1],q[:,0]]=np.uint8(np.clip(sampled,0,255))
    under=Image.fromarray(base)
    im=Image.new('RGBA',(photo.width,152+photo.height-cut_y))
    im.alpha_composite(under)
    im.alpha_composite(photo.crop((0,cut_y,photo.width,photo.height)),(0,152))
    bbox=im.getchannel('A').getbbox()
    return im.crop(bbox),(109-bbox[0],152+1405-cut_y-bbox[1])


if __name__=='__main__':
    raw=Image.open(WORK/'necklace-27.png').convert('RGBA')
    chain=grade(raw,1.0)
    close=grade(Image.open(WORK/'bag-14.png'),.9)
    front=grade(Image.open(WORK/'bag-1.png'),1.1)
    flat=Image.open(WORK/'bag-9-r1.png').convert('RGBA')
    fabric=cord_texture(chain)
    coils=[]
    for variant,(width,n,tilt) in enumerate(((96,4,-4),(99,4,3),(93,4,-1))):
        curve,arc=oval_wind(width,n,tilt)
        coil,point=lay_coil(chain,curve,arc,fabric)
        coil.save(WORK/f'coil-source-v9-{variant}.png')
        print('rope path',round(arc[-1]),'image',coil.size,'anchor',point)
        coils.append((coil,point))
    srgb=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    for tag,bands in [('a',((12,140,72,349,.340),(11,176,74,665,.340))),('b',((12,138,73,350,.336),(11,179,74,639,.336)))]:
        canvas=Image.new('RGBA',(3200,3200),'white')
        for row,(count,x0,gap,y,scale) in enumerate(bands):
            for i in range(count):
                coil,point=coils[(i+row)%3]
                add(canvas,coil,(x0+gap*i,y+(0,3,1,3,-1,2)[i%6]),point,scale,(2,-3,3,-2,1,-1)[(i+row)%6],.075)
        for row in range(4):
            for i in range(5):
                add(canvas,close,(170+i*149+(9 if row%2 else 0),807+row*174),(567,588),.173,(-2,0,1,-1,2)[i],.132)
        for k in range(3):
            add(canvas,flat,(1253-52*k,1354-55*k),(flat.width*.52,flat.height*.50),.365,11+2*k,.156)
        add(canvas,front,(1195,989),(464,566),.478,4,.185)
        add(canvas,chain,(1411,1193),(109,1405),.763,19,.117)
        im=canvas.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)
        im.save(WORK/f'1071-ST-v9{tag}.jpg',quality=98,subsampling=0,icc_profile=srgb)
        im.resize((660,660),Image.Resampling.LANCZOS).save(WORK/f'preview-v9{tag}.jpg',quality=96)
        im.crop((60,110,1010,710)).save(WORK/f'group-v9{tag}.jpg',quality=96)
