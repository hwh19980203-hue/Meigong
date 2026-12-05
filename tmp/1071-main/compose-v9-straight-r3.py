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
old_grade=STUDIO['grade']
finish=runpy.run_path(str(WORK/'retouch-r2.py'))['finish']

def grade(im,strength):
    return finish(old_grade(im,strength))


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
    # The long loop goes behind the foil sheep. Its two visible turns lie beside the
    # real V, with the bundle tucked within the central opaque part of the charm.
    shift=rotate*.32
    start_point=np.array([92.,44.])
    end_point=np.array([134.,44.])
    l_tip=np.array([84.+shift,17.+shift])
    r_tip=np.array([143.+shift,18.-shift])
    left1=bezier(start_point,np.array([91.,36.]),np.array([80.,22.]),l_tip,78)
    left2=bezier(l_tip,np.array([87.,10.]),np.array([94.,22.]),np.array([96.,40.]),65)
    left3=bezier(left2[-1],np.array([96.,53.]),np.array([100.,80.]),np.array([119.,112.]),92)
    right1=bezier(np.array([122.,112.]),np.array([130.,82.]),np.array([131.,57.]),np.array([132.,40.]),90)
    right2=bezier(right1[-1],np.array([132.,26.]),np.array([136.,13.]),r_tip,66)
    right3=bezier(r_tip,np.array([148.,21.]),np.array([141.,32.]),end_point,75)
    path=np.concatenate((left1[:-1],left2[:-1],left3[:-1],right1[:-1],right2[:-1],right3))
    distance=np.r_[0,np.cumsum(np.linalg.norm(np.diff(path,axis=0),axis=1))]
    idx=np.unique(distance,return_index=True)[1]
    distance=distance[idx];path=path[idx]
    regular=np.arange(0,distance[-1],.45)
    return np.c_[np.interp(regular,distance,path[:,0]),np.interp(regular,distance,path[:,1])],regular


def lay_coil(photo, curve, arc, band):
    cut_y=947
    base=np.zeros((110,photo.width,4),dtype=np.uint8)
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
    im=Image.new('RGBA',(photo.width,44+photo.height-cut_y))
    im.alpha_composite(under)
    im.alpha_composite(photo.crop((0,cut_y,photo.width,photo.height)),(0,44))
    bbox=im.getchannel('A').getbbox()
    return im.crop(bbox),(109-bbox[0],44+1405-cut_y-bbox[1])


if __name__=='__main__':
    raw=Image.open(WORK/'necklace-27.png').convert('RGBA')
    chain=grade(raw,1.0)
    laid=grade(Image.open(WORK/'necklace-27-r3.png').convert('RGBA'),1.0)
    close=grade(Image.open(WORK/'bag-14.png'),.9)
    front=grade(Image.open(WORK/'bag-1.png'),1.1)
    flat=finish(Image.open(WORK/'bag-9-r1.png').convert('RGBA'))
    fabric=cord_texture(chain)
    coils=[]
    for variant,(width,n,tilt) in enumerate(((96,4,-4),(99,4,3),(93,4,-1))):
        curve,arc=oval_wind(width,n,tilt)
        coil,point=lay_coil(chain,curve,arc,fabric)
        coil.save(WORK/f'coil-source-v9r3-{variant}.png')
        print('visible rope path',round(arc[-1]),'image',coil.size,'anchor',point)
        coils.append((coil,point))
    srgb=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    for tag,bands in [('final',((12,142,72,308,.346),(11,176,74,595,.346)))]:
        canvas=Image.new('RGBA',(3200,3200),'white')
        for row,(count,x0,gap,y,scale) in enumerate(bands):
            for i in range(count):
                coil,point=coils[(i+row)%3]
                add(canvas,coil,(x0+gap*i,y+(0,3,1,3,-1,2)[i%6]),point,scale,(1,-1,1,-1,0,0)[(i+row)%6],.075)
        for row in range(4):
            for i in range(5):
                add(canvas,close,(170+i*149+(9 if row%2 else 0),807+row*174),(567,588),.173,(-2,0,1,-1,2)[i],.132)
        for k in range(3):
            add(canvas,flat,(1253-52*k,1354-55*k),(flat.width*.52,flat.height*.50),.365,11+2*k,.156)
        add(canvas,front,(1195,989),(464,566),.478,4,.185)
        add(canvas,laid,(1404,1195),(109,1405),.763,13,.117)
        im=canvas.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)
        im.save(WORK/'1071-ST-v9-r3.jpg',quality=98,subsampling=0,icc_profile=srgb)
        im.resize((660,660),Image.Resampling.LANCZOS).save(WORK/'preview-v9-r3.jpg',quality=96)
        im.crop((60,110,1010,710)).save(WORK/'group-v9-r3.jpg',quality=96)
        im.resize((360,360),Image.Resampling.LANCZOS).save(WORK/'mobile-v9-r3.jpg',quality=96)
        im.crop((950,610,1545,1490)).save(WORK/'hero-v9-r3.jpg',quality=96)
