from pathlib import Path
import numpy as np
from PIL import Image


def smooth(a):
    a=np.clip(a,0.,1.)
    return a*a*(3.-2.*a)


def finish(photo,strength=1.0):
    """Retouch color and photo matte pixels without changing geometry or printed detail."""
    mode=photo.mode
    data=np.array(photo.convert('RGBA'),dtype=np.float32)
    rgb=data[:,:,:3]
    r,g,b=rgb.transpose(2,0,1)
    y=.215*r+.704*g+.081*b
    alpha=data[:,:,3]/255.
    strong=smooth(alpha/.84)
    gold=smooth((r-b-12.)/43.)*smooth((g-.45*r-2.)/35.)
    red=smooth((r-g-31.)/71.)*smooth((r-b-25.)/66.)*(1-gold)
    gold_mid=smooth((y-33.)/62.)*(1-smooth((y-172.)/88.))
    # Shape the metal mids. Deep engraved shadows and the brightest foil stay distinct.
    mid=20.0*gold*gold_mid*strong*strength
    rgb+=mid[...,None]*np.array([.99,1.04,.82])
    velvet=13.0*red*smooth((r-30.)/73.)*(1-smooth((r-165.)/92.))*strong*strength
    rgb+=velvet[...,None]*np.array([1.,.255,.30])
    # Neutralize a trace of original light-background color at red photographic edges.
    edge=red*smooth((alpha-.12)/.33)*(1-smooth((alpha-.36)/.56))*strength
    rgb-=edge[...,None]*np.array([1.0,5.0,4.7])
    return Image.fromarray(np.uint8(np.floor(np.clip(data,0,255)+.5))).convert(mode)
