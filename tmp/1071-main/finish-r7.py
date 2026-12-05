from pathlib import Path
import runpy
import cv2
import numpy as np
from PIL import Image,ImageFilter

ROOT=Path('tmp/1071-main')
_base=runpy.run_path(str(ROOT/'gold-r6.py'))
base_finish=_base['metal_finish']
smooth=_base['smooth']


def metal_finish(photo,key='',strength=1.):
    result=base_finish(photo,key,strength)
    old=np.array(photo.convert('RGBA'),dtype=np.float32)
    dst=np.array(result.convert('RGBA'),dtype=np.float32)
    r,g,b,alpha=old.transpose(2,0,1)
    l=.215*r+.704*g+.081*b
    a=alpha/255.
    solid=smooth((a-.71)/.27)
    colored=smooth((r-b-12.)/30.)*smooth((g-b-2.)/20.)*smooth((g-.44*r-3.)/27.)
    red=smooth((r-g-31.)/58.)*smooth((r-b-26.)/53.)*(1.-colored)
    def local(radius):
        divisor=cv2.GaussianBlur(a,(0,0),radius)
        blurred=cv2.GaussianBlur(l*a,(0,0),radius)
        return l-np.divide(blurred,divisor,out=l.copy(),where=divisor>1.e-5)
    # Recover small molded relief and printed grain while respecting the retained bright reflection.
    h=np.max(dst[:,:,:3],axis=2)
    shoulder=1.-.75*smooth((h-231.)/24.)
    detailed=np.clip(local(1.9)*.29+local(8.4)*.24,-10.,8.)*colored*solid*shoulder
    fabric=np.clip(local(1.45)*.18,-3.,3.)*red*solid
    dst[:,:,:3]+=(detailed+fabric)[...,None]*np.array([1.,.99,.94])
    # Remove fractional pale fringe near the original photographic red cord edge. Keep all coverage.
    fr=red*smooth((a-.10)/.32)*(1.-smooth((a-.37)/.50))
    dst[:,:,:3]-=fr[...,None]*np.array([1.5,4.2,4.4])
    return Image.fromarray(np.uint8(np.floor(np.clip(dst,0,255)+.5))).convert(photo.mode)


def balance_plate(image,num):
    params={
        '03':(.92,4.9,(-1.3,-.1,1.1)),
        '04':(.94,2.2,(-.6,.0,2.4)),
        '05':(.965,2.9,(-.3,.3,1.3)),
        '06':(.925,1.6,(-.5,.1,1.25)),
        '07-refine':(.95,7.2,(-.1,.3,1.05)),
    }
    sat,lift,wb=params[num]
    arr=np.array(image.convert('RGBA'),dtype=np.float32)
    rgb=arr[:,:,:3]; l=rgb@np.array([.215,.704,.081],dtype=np.float32)
    shadow=smooth((l-9.)/48.)*(1.-smooth((l-128.)/122.))
    near_neutral=1.-.65*smooth((np.max(rgb,axis=2)-np.min(rgb,axis=2)-19.)/73.)
    rgb[:]=l[...,None]+(rgb-l[...,None])*sat+lift*shadow[...,None]+np.array(wb)*near_neutral[...,None]
    result=Image.fromarray(np.uint8(np.clip(arr+.5,0,255)))
    if num=='04': result=result.filter(ImageFilter.UnsharpMask(radius=1.0,percent=28,threshold=3))
    return result
