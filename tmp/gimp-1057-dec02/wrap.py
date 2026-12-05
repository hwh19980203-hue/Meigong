from pathlib import Path
from PIL import Image as I, ImageDraw as D, ImageFilter as F,ImageOps as O
import cv2,numpy as np
a=Path('tmp/gimp-1057-dec02/assets')
def load(n):return I.open(a/(n+'.png')).convert('RGBA')
def save(im,n):im.save(a/(n+'.png'))
gift=load('gift');w,h=gift.size
mask=I.new('L',gift.size);d=D.Draw(mask)
pts=[(.15,.94),(.10,.948),(.03,.946),(.145,.72),(.142,.62),(.32,.445),(.198,.471),(.095,.45),(.2,.405),(.268,.375),(.212,.349),(.207,.308),(.258,.283),(.317,.28),(.37,.305),(.317,.245),(.193,.105),(.35,.061),(.52,.037),(.66,.058),(.85,.106),(.74,.241),(.635,.308),(.722,.287),(.79,.29),(.824,.337),(.79,.379),(.73,.392),(.91,.455),(.799,.475),(.663,.44),(.79,.566),(.9,.645),(.92,.846),(.91,.893),(.986,.945),(.90,.969),(.77,.969),(.70,.979),(.35,.984),(.235,.976)]
d.polygon([(x*w,y*h) for x,y in pts],fill=255)
o=np.asarray(gift).copy();o[:,:,3]=np.uint8(o[:,:,3]*(np.asarray(mask.filter(F.GaussianBlur(2)))/255));gift=I.fromarray(o);save(gift,'giftclean')
for i in range(6):
 obj=load('cake%d'%i).resize((330,374),I.Resampling.LANCZOS)
 arr=np.array(obj);v=arr[:,:,:3]/255
 yy,xx=np.indices(arr.shape[:2]);Y=yy/373;X=xx/329
 # Shape the tapered paper cup and replace the band with the photograph of this pattern.
 top=.545+.045*(1-(2*X-1)**2)
 bot=.956+.027*(1-(2*X-1)**2)
 t=np.clip((Y-top)/(bot-top),0,1)
 xl=.031+t*.082;xr=.961-t*.100
 u=(X-xl)/(xr-xl);z=np.clip(2*u-1,-1,1)
 # Straighten the printed ribbon along its photographed upper and lower edges before wrapping.
 source=np.array(load('paper%d'%i).resize((720,230),I.Resampling.LANCZOS))
 pm=source[:,:,3]>185
 xx0=np.arange(720)
 upper=np.argmax(pm,axis=0)
 lower=229-np.argmax(pm[::-1],axis=0)
 xs=(.08+.22*((np.arcsin(z)/np.pi)+.5))*719
 tops=np.interp(xs,xx0,upper);bottoms=np.interp(xs,xx0,lower)
 my=np.float32(tops+(.14+.74*t)*(bottoms-tops));mx=np.float32(xs)
 band=cv2.remap(source[:,:,:3],mx,my,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE).astype(float)
 # Neutralize incidental desk highlights on the printed paper while retaining the ink.
 l=np.mean(band,2); median=cv2.GaussianBlur(np.float32(l),(0,0),16)
 band*=np.clip((np.median(median[abs(z)<.65])+3)/(median+3),.85,1.15)[:,:,None]
 shade=(1.04-.18*z**2-.055*z);band=np.clip(band*shade[:,:,None],0,255)
 scallop=.009*np.cos(X*88)
 inside=(u>=0)&(u<=1)&(Y>top+scallop)&(Y<bot)
 arr[:,:,:3][inside]=band[inside];arr[:,:,3][inside]=255;arr[:,:,3][(Y>top+.006)&~inside]=0
 # Remove narrow pale studio fringe at the base of the cutout.
 obj=I.fromarray(arr);save(obj,'cup%d'%i)
 bag=gift.copy();b=np.array(bag);Y2,X2=np.indices(b.shape[:2]);low=Y2/h>.453
 colored=(b[:,:,:3].max(2).astype(float)-b[:,:,:3].min(2)>11)
 b[:,:,3][low&colored]=0
 b[:,:,3][(Y2/h>.88)&((X2/w>.82)|(X2/w<.17))]=np.uint8(b[:,:,3][(Y2/h>.88)&((X2/w>.82)|(X2/w<.17))]*.20)
 b[:,:,3][(Y2/h>.50)&(X2/w>.18)&(X2/w<.83)]=0
 bag=I.fromarray(b);piece=O.contain(obj,(int(w*.79),int(h*.53)),I.Resampling.LANCZOS);bag.alpha_composite(piece,((w-piece.width)//2,round(h*.973)-piece.height));save(bag,'packed%d'%i)
