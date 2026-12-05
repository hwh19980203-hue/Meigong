from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFilter
import numpy as np,cv2,json,hashlib
p=Path(__file__).resolve().parent
src=Path(json.loads((p/'main-job-v6.json').read_text(encoding='utf8'))['photos'][0]).parent
asset=Image.open(p/'photo-master-v3.png').convert('RGBA')
canvas=Image.new('RGBA',(1600,1600),'white')

def photo_part(key,box,kind):
 path=next(src.glob('*'+key+'*'))
 im=ImageOps.exif_transpose(Image.open(path)).convert('RGB')
 im=im.resize((960,round(960*im.height/im.width)),Image.Resampling.LANCZOS)
 im=im.crop(tuple(v*2 for v in box))
 rgb=np.array(im)
 hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
 h,s,v=cv2.split(hsv)
 cut={
  'red': (s>76)&((h<13)|(h>165)),
  'yellow': (s>75)&(h>=19)&(h<=47),
  'pink': (s>73)&(h>=143),
  'blue': (s>64)&(h>=85)&(h<=121),
  'bow': (s>41)&((h>148)|(h<6))
 }[kind]
 close=cv2.morphologyEx(np.uint8(cut)*255,cv2.MORPH_CLOSE,np.ones((7,7),np.uint8))
 contours,_=cv2.findContours(close,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
 filled=np.zeros_like(close)
 cv2.drawContours(filled,[max(contours,key=cv2.contourArea)],-1,255,cv2.FILLED)
 if kind=='bow':
  filled=cv2.bitwise_and(filled,close)
 if key in ('gtrhtu','2d6dc7dd','594759a6','jtr','yju'):
  # Only keep air-free printed paper color below the fingertips' height.
  local_y,local_x=np.indices(filled.shape)
  paper_hue={'red':(h<8)|(h>170),'yellow':(h>=20)&(h<=42),'pink':h>=149,'blue':(h>=88)&(h<=117)}[kind]
  occlusion=(local_x>filled.shape[1]*.35)&(local_x<filled.shape[1]*.69)&(local_y>filled.shape[0]*.48)
  skin=(h>=8)&(h<=25)&(s>33)&(v>62)&~paper_hue
  filled[occlusion&skin]=0
  if key=='jtr':
   source_x=local_x/2+box[0]
   source_y=local_y/2+box[1]
   cutoff=np.interp(source_x,[156,183,211,237,264,284],[238,230,224,226,232,237])
   filled[(source_x>=156)&(source_x<=284)&(source_y>=cutoff)]=0
  filled[:]=cv2.morphologyEx(filled,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
 alpha=Image.fromarray(cv2.GaussianBlur(filled,(5,5),.85))
 im=im.convert('RGBA'); im.putalpha(alpha)
 return im.crop(alpha.getbbox())

def place(component,center,extent):
 obj=ImageOps.contain(component,extent,Image.Resampling.LANCZOS)
 x,y=center
 canvas.alpha_composite(obj,(x-obj.width//2,y-obj.height//2))

for i in range(6):
 row,col=divmod(i,3)
 cx,cy=330+col*470,424+row*752
 sock=asset.crop((cx-230,cy-345,cx+230,cy+345))
 sock=sock.crop(sock.getbbox()).rotate(14,Image.Resampling.BICUBIC,expand=True)
 sock=sock.crop(sock.getbbox())
 for dx,dy in [(-91,6),(91,-6)]:
  place(sock,(323+col*477+dx,290+row*457+dy),(169,384))

cups=[
 ('fwa',(90,129,429,247),'red'),
 ('gtrhtu',(110,186,470,320),'yellow'),
 ('2d6dc7dd',(80,195,402,287),'pink'),
 ('594759a6',(90,182,430,270),'pink'),
 ('jtr',(53,169,421,269),'red'),
 ('yju',(36,136,439,241),'blue'),
]
bow=photo_part('5d27679c',(0,104,452,266),'bow')
for i,(key,box,kind) in enumerate(cups):
 x=209+i*236
 place(photo_part(key,box,kind),(x,1030),(214,87))
 place(bow,(x,1170),(193,91))
canvas.convert('RGB').save(p/'1057-ST-v7-confirmed-parts-review.jpg',quality=97,subsampling=0)
canvas.resize((400,400),Image.Resampling.LANCZOS).convert('RGB').save(p/'1057-ST-v7-mobile.jpg',quality=95)


