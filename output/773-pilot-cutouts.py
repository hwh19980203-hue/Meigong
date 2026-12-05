from pathlib import Path
import cv2
import numpy as np
from PIL import Image,ImageOps,ImageDraw
p=next(Path('raw/cases').glob('773-*'))
out=Path('output/amazon-image-jobs/773-20261127-input')
out.mkdir(parents=True,exist_ok=True)
mapping={'cross':'cct-2','D':'detail-3','E':'extra-a','L':'extra-b','B':'scene1-4','S':'scene2-5','O':'scene3-6','G':'scene4-7','bow':'st-1'}
sheet=Image.new('RGB',(900,600),'#decbbb')
d=ImageDraw.Draw(sheet)
for i,(letter,suffix) in enumerate(mapping.items()):
 im=ImageOps.exif_transpose(Image.open(p/f'773-{suffix}.jpg')).convert('RGB')
 im.thumbnail((1300,1300))
 rgb=np.array(im); h,w=rgb.shape[:2]
 lab=cv2.cvtColor(rgb,cv2.COLOR_RGB2LAB)
 a=lab[:,:,1].astype(np.float32)
 edge=np.concatenate([a[:30].ravel(),a[-30:].ravel(),a[:,:30].ravel(),a[:,-30:].ravel()])
 pink=np.uint8(a>max(130,np.percentile(edge,98)+5))*255
 pink=cv2.morphologyEx(pink,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8))
 contours,_=cv2.findContours(pink,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
 shape=max(contours,key=cv2.contourArea)
 filled=np.zeros((h,w),np.uint8);cv2.drawContours(filled,[shape],-1,255,cv2.FILLED)
 inner=cv2.erode(filled,np.ones((21,21),np.uint8)); outer=cv2.dilate(filled,np.ones((51,51),np.uint8))
 mask=np.where(outer>0,cv2.GC_PR_BGD,cv2.GC_BGD).astype(np.uint8)
 mask[filled>0]=cv2.GC_PR_FGD;mask[inner>0]=cv2.GC_FGD
 cv2.grabCut(rgb,mask,None,np.zeros((1,65),np.float64),np.zeros((1,65),np.float64),3,cv2.GC_INIT_WITH_MASK)
 alpha=np.uint8((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD))*255
 contours,_=cv2.findContours(alpha,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
 largest=np.zeros_like(alpha);cv2.drawContours(largest,[max(contours,key=cv2.contourArea)],-1,255,cv2.FILLED)
 if letter=='bow':
  largest=cv2.bitwise_and(largest,alpha)
 rgba=im.convert('RGBA');rgba.putalpha(Image.fromarray(cv2.GaussianBlur(largest,(5,5),.85)))
 rgba=rgba.crop(rgba.getbbox())
 if letter not in ('cross','bow'):
  rgba=rgba.transpose(Image.Transpose.ROTATE_270)
 if letter=='bow':
  rgba=rgba.transpose(Image.Transpose.ROTATE_90)
 rgba.save(out/f'{letter}.png')
 rgba.thumbnail((250,174))
 x=i%3*300;y=i//3*200
 sheet.paste(rgba,(x+(300-rgba.width)//2,y),rgba);d.text((x+12,y+179),letter,fill='black')
sheet.save(out/'cutout-review.jpg')
