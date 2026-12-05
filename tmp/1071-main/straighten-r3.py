from pathlib import Path
import numpy as np
import cv2
from PIL import Image
from scipy.ndimage import gaussian_filter1d

ROOT=Path('tmp/1071-main')


def split(alpha,y):
    xs=np.flatnonzero(alpha[y]>103)
    if len(xs)<10:
        raise ValueError(f'Cannot trace rope row {y}')
    index=np.argmax(np.diff(xs))
    return np.mean(xs[:index+1]),np.mean(xs[index+1:]),(xs[index]+xs[index+1])/2


def smoothstep(v):
    v=np.clip(v,0.,1.)
    return v*v*(3.-2.*v)


def straighten(photo,first,last,feather):
    """Re-lay the free spans of the two photographed cords, keeping all original knots."""
    a=np.array(photo.convert('RGBA'),dtype=np.float32)
    rows=np.arange(first,last+1)
    observed=np.array([split(a[:,:,3],int(y)) for y in rows])
    tracked=gaussian_filter1d(observed[:,:2],3.,axis=0,mode='nearest')
    reference=np.array([np.linspace(tracked[0,k],tracked[-1,k],len(rows)) for k in range(2)]).T
    weight=np.minimum(smoothstep((rows-first)/feather),smoothstep((last-rows)/feather))
    shift=(reference-tracked)*weight[:,None]
    # Transition in the empty gap between the two cords, so neither strand's weave
    # or cross-section is stretched by interpolation.
    gx,gy=np.meshgrid(np.arange(a.shape[1],dtype=np.float32),rows.astype(np.float32))
    ylocal=a[first:last+1].copy()/255.
    ylocal[:,:,:3]*=ylocal[:,:,3:4]
    center=observed[:,2]
    # Separate the strands in the empty interval, then translate each on its own.
    # This avoids widening a strand when the two traces get close to the knot.
    regions=(gx<=center[:,None],gx>center[:,None])
    shifted=[cv2.remap(ylocal*region[...,None],np.asarray(gx-shift[:,k,None],dtype=np.float32),gy-first,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT) for k,region in enumerate(regions)]
    out=shifted[0]+shifted[1]*(1-shifted[0][:,:,3:4])
    opacity=out[:,:,3:4]
    rgb=np.divide(out[:,:,:3],opacity,out=np.zeros_like(out[:,:,:3]),where=opacity>1.e-6)
    changed=np.clip(np.concatenate((rgb,opacity),axis=2)*255.+.5,0,255)
    active=weight>0
    a[rows[active]]=changed[active]
    return Image.fromarray(np.uint8(a))


if __name__=='__main__':
    for n,first,last,feather in [(27,407,986,47),(3,294,1338,56)]:
        im=Image.open(ROOT/f'necklace-{n}.png').convert('RGBA')
        lat=straighten(im,first,last,feather)
        lat.save(ROOT/f'necklace-{n}-r3.png')

