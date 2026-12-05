from pathlib import Path
import json, math
import cv2
import numpy as np
from PIL import Image as I, ImageOps as O, ImageDraw as D, ImageFilter as F, ImageEnhance as E
here=Path(__file__).resolve().parent
old=Path('output/1057-main-review')
src=Path('D:/黑伞美工知识库/1057/袜子实拍')
assets=here/'assets';assets.mkdir(exist_ok=True)
master=I.open(old/'photo-master-v3.png').convert('RGBA')
keys=['203b9604','39127073','9688f79a','d9bec1d2','f266861e','ff13a804']
def img(k):return O.exif_transpose(I.open(next(src.glob('*'+k+'*')))).convert('RGB')
def rgba(rgb,a):
 o=I.fromarray(np.uint8(np.clip(rgb,0,255))); o.putalpha(I.fromarray(np.uint8(np.clip(a,0,255))));return o
def save(im,name): im.save(assets/(name+'.png'))
def cut(im): return im.crop(im.getbbox())
def material(i):
 cx,cy=330+i%3*470,424+i//3*752
 tile=cut(master.crop((cx-230,cy-345,cx+230,cy+345)))
 orig=img(keys[i]); source=orig.resize((1300,975),I.Resampling.LANCZOS)
 detect=cv2.SIFT_create(6000)
 k1,d1=detect.detectAndCompute(np.asarray(source.convert('L')),None)
 k2,d2=detect.detectAndCompute(np.asarray(tile.convert('L')),np.array(tile.getchannel('A')))
 matches=cv2.BFMatcher().knnMatch(d1,d2,k=2);good=[a for a,b in matches if a.distance<.77*b.distance]
 m,_=cv2.estimateAffinePartial2D(np.float32([k1[a.queryIdx].pt for a in good]),np.float32([k2[a.trainIdx].pt for a in good]),ransacReprojThreshold=3)
 sc=2.2;mat=m.copy()*sc;mat[:,:2]*=1300/orig.width
 w,h=round(tile.width*sc),round(tile.height*sc)
 rgb=cv2.warpAffine(np.asarray(orig),mat,(w,h),flags=cv2.INTER_LANCZOS4).astype(np.float32)
 a=np.array(tile.getchannel('A').resize((w,h),I.Resampling.LANCZOS)).astype(float)
 # Retain the fine outer yarn against the neutral photographed tabletop.
 hsv=cv2.cvtColor(np.uint8(rgb),cv2.COLOR_RGB2HSV)
 edge=(a>8)&(a<238);a[edge]=np.clip(a[edge]+(hsv[:,:,1].astype(float)[edge]-36)*.38,0,255)
 base=rgba(rgb,a);save(base,'base%d'%i)
 lab=cv2.cvtColor(np.uint8(rgb),cv2.COLOR_RGB2LAB).astype(np.float32)
 L=lab[:,:,0]/255
 dist=cv2.distanceTransform(np.uint8(a>136),cv2.DIST_L2,5)
 smooth=cv2.GaussianBlur(dist,(0,0),12)
 yy,xx=np.indices(a.shape);dx=np.gradient(smooth,axis=1)
 depth=np.clip(smooth/np.percentile(smooth[smooth>1],92),0,1)
 lum=L**.87 + .024*depth + .026*np.clip(dx,-1,1)*depth-.018*(xx/w)*depth
 lum+=.07*(L-cv2.GaussianBlur(L,(0,0),4))
 lab[:,:,0]=np.clip(lum,0,1)*255
 # Neutralize warm yellow light in the light yarn, preserve dyed fibers.
 neutral=np.clip((L-.5)/.4,0,1)*np.clip((60-hsv[:,:,1])/60,0,1)
 lab[:,:,2]-=3.2*neutral;lab[:,:,1]-=1.1*neutral
 rgb=cv2.cvtColor(np.uint8(np.clip(lab,0,255)),cv2.COLOR_LAB2RGB)
 out=rgba(rgb,a);save(out,'sock%d'%i); print(i,'match',len(good),out.size)
for i in range(6): material(i)
ns={'__file__':str(old/'build-v7.py')};exec((old/'build-v7.py').read_text(encoding='utf-8-sig').split('for i in range(6):')[0],ns)
parts=[('2d6dc7dd',(80,195,402,287),'pink'),('yju',(36,136,439,241),'blue'),('fwa',(90,129,429,247),'red'),('gtrhtu',(110,186,470,320),'yellow'),('jtr',(53,169,421,269),'red'),('594759a6',(90,182,430,270),'pink')]
for i,z in enumerate(parts):
 paper=ns['photo_part'](*z); arr=np.asarray(paper); rgb=arr[:,:,:3]/255
 # Rebuild small occluded segments of the lower arc from neighboring paper texture.
 a=arr[:,:,3].copy();H,W=a.shape
 low=np.array([max(np.where(a[:,x]>160)[0],default=0) for x in range(W)]); row=np.arange(W)
 left,right=int(W*.32),int(W*.70)
 interp=np.interp(row,[left,right],[low[left],low[right]])+5*np.sin(np.pi*np.clip((row-left)/(right-left),0,1))
 yy,xx=np.indices(a.shape);fix=(xx>left)&(xx<right)&(yy<interp[None,:])&(yy>low[None,:]-1)
 rgb[fix]=rgb[np.clip(yy[fix]-int(H*.25),0,H-1),np.clip(xx[fix]-int(W*.09),0,W-1)]
 a[fix]=255
 paper=rgba((rgb**.78)*255,a);save(paper,'paper%d'%i)
bow=ns['photo_part']('5d27679c',(0,104,452,266),'bow')
a=np.array(bow);save(rgba(255*((a[:,:,:3]/255)**.75),a[:,:,3]),'bow')
# Studio gift plate is confined to the existing reviewed presentation state.
plate=I.open(next(Path('raw/assets/generated').glob('*refined-plate-v13*'))).convert('RGB')
ref=plate.resize((1120,1120),I.Resampling.LANCZOS)
def isolate(box,subject):
 pic=ref.crop(box);v=np.asarray(pic).astype(float);h,w=v.shape[:2]
 sat=v.max(2)-v.min(2);Y=v.mean(2)
 white=np.clip((249-Y)/40,0,1);ink=np.clip((sat-5)/22,0,1)
 alpha=np.maximum(white,ink)
 if subject=='cake':
  blob=np.uint8(ink>.45)*255
  contours=cv2.findContours(cv2.morphologyEx(blob,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
  mask=np.zeros((h,w),np.uint8);cv2.drawContours(mask,[max(contours,key=cv2.contourArea)],-1,255,-1)
  alpha=cv2.GaussianBlur(mask,(3,3),.55)/255
 else:
  # Keep saturated areas solid, preserve transparent film rather than a white rectangle.
  yy,xx=np.indices((h,w));edge=np.minimum.reduce([yy,xx,h-1-yy,w-1-xx]);alpha*=np.clip(edge/11,0,1)
 return cut(rgba(v,255*alpha))
hero=isolate((65,16,512,775),'gift');save(hero,'gift')
ranges=[(78,815,234,999),(242,818,392,1002),(400,819,554,1002),(560,818,718,1001),(727,816,881,1002),(889,814,1049,1003)]
for i,box in enumerate(ranges):
 obj=isolate(box,'cake');save(obj,'cake%d'%i)
 # Use the existing bag's top and bow, the pictured colorway, and a neutral film sidewall.
 gift=I.new('RGBA',hero.size); crown=hero.crop((0,0,hero.width,round(hero.height*.46)));gift.alpha_composite(crown,(0,0))
 hull=I.new('RGBA',hero.size); d=D.Draw(hull);w,h=hull.size
 for k in range(4):
  d.line([(w*.49,h*.39),(w*(.14-k*.013),h*.78),(w*(.118-k*.012),h*.95),(w*.22,h*.97)],fill=(220-k*8,224-k*8,225-k*8,160-k*17),width=2+k)
  d.line([(w*.52,h*.40),(w*(.86+k*.014),h*.76),(w*(.87+k*.018),h*.94),(w*.79,h*.97)],fill=(238,239,237,150-k*20),width=2+k)
 gift.alpha_composite(hull);piece=O.contain(obj,(round(w*.82),round(h*.53)),I.Resampling.LANCZOS);gift.alpha_composite(piece,((w-piece.width)//2,int(h*.96)-piece.height))
 save(cut(gift),'bag%d'%i)
