import numpy as np
import cv2
from PIL import Image


STAMP={
    'bag-1.png':(489,611,249,252,-2),
    'bag-14.png':(581,509,260,263,0),
    'bag-9-r1.png':(594,244,212,96,11),
    'macro-bag':(188,250,126,128,0),
}


def smooth(v):
    v=np.clip(v,0.,1.)
    return v*v*(3.-2.*v)


def metal_finish(photo,key='',strength=1.):
    mode=photo.mode
    data=np.asarray(photo.convert('RGBA')).astype(np.float32)
    rgb=data[:,:,:3]
    r,g,b=rgb.transpose(2,0,1)
    l=.215*r+.704*g+.081*b
    a=data[:,:,3]/255.
    hue=smooth((r-b-11.)/34.)*smooth((g-b-4.)/24.)*smooth((g-.44*r-4.)/31.)
    shape=smooth((l-17.)/94.)*(1.-.16*smooth((l-202.)/47.))
    mid=hue*shape*smooth(a/.81)*strength
    targets=np.array([255.,250.,208.])
    # Raise warm reflections with headroom instead of flattening the luster into white.
    reflected=np.maximum(targets-rgb,0.)*mid[...,None]*np.array([.54,.47,.13])
    local_shape=l-cv2.GaussianBlur(l,(0,0),5.5)
    relief=np.clip(local_shape*.29,-8.,8.)*hue*smooth(a/.81)*strength
    reflected+=relief[...,None]*np.array([1.0,.97,.91])
    if key in STAMP:
        cx,cy,rx,ry,angle=STAMP[key]
        y,x=np.ogrid[:photo.height,:photo.width]
        theta=np.radians(angle)
        dx,dy=x-cx,y-cy
        u=(dx*np.cos(theta)+dy*np.sin(theta))/rx
        v=(-dx*np.sin(theta)+dy*np.cos(theta))/ry
        region=1.-smooth((np.sqrt(u*u+v*v)-.84)/.145)
        neutral=1.-smooth((r-g-18.)/29.)
        dark=region*neutral*smooth((l-3.)/21.)*(1.-smooth((l-68.)/36.))*smooth(a/.85)*strength
        reflected+=dark[...,None]*np.array([22.,17.,7.])
    rgb+=reflected
    return Image.fromarray(np.uint8(np.floor(np.clip(data,0,255)+.5))).convert(mode)
