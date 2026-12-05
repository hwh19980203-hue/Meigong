from pathlib import Path
from PIL import Image,ImageOps,ImageFilter
import json,sys,hashlib,cv2
import numpy as np
p=Path(__file__).resolve().parent
asset=Image.open(p/'photo-master-v3.png').convert('RGBA')

def sock_group():
 layer=Image.new('RGBA',(960,1135))
 for i in range(6):
  r,c=divmod(i,2)
  sx,sy=330+(i%3)*470,424+(i//3)*752
  sock=asset.crop((sx-230,sy-345,sx+230,sy+345))
  sock=sock.crop(sock.getbbox()).rotate(14,Image.Resampling.BICUBIC,expand=True)
  sock=sock.crop(sock.getbbox())
  alpha=sock.getchannel('A')
  pixels=np.asarray(sock.convert('RGB'),dtype=np.float32)/255
  rgb=Image.fromarray(np.uint8((np.clip(pixels,0,1)**.83)*255+.5))
  rgb=rgb.filter(ImageFilter.UnsharpMask(radius=1.0,percent=32,threshold=4))
  rgb.putalpha(alpha)
  sock=ImageOps.contain(rgb,(204,348),Image.Resampling.LANCZOS)
  for j in range(2):
   cx=(104,319,639,854)[2*c+j]
   cy=182+r*380+(5 if j==0 else -5)
   layer.alpha_composite(sock,(cx-sock.width//2,cy-sock.height//2))
 return layer

def plate_photo():
 if len(sys.argv)>1 and sys.argv[1]=='v12':
  version='v12'
 else:
  version='v13'
 result=json.loads((p/f'generation-{version}-task.json.result.json').read_text(encoding='utf8'))['structuredContent']
 img=Image.open(result['file_path']).convert('RGB')
 img=ImageOps.fit(img,(1600,1600),Image.Resampling.LANCZOS)
 img.resize((560,560),Image.Resampling.LANCZOS).save(p/f'1057-{version}-plate-preview.jpg',quality=95)
 return img

def trim_white(a):
 neutral=a.max(axis=2)-a.min(axis=2)<=10
 lum=a.min(axis=2).astype(np.float32)
 strength=np.clip((lum-210)/30,0,1)*neutral
 a=np.uint8(np.rint(a.astype(np.float32)+(255-a.astype(np.float32))*strength[:,:,None]))
 return Image.fromarray(a)

def place(canvas,img,box,center,maxsize):
 crop=ImageOps.contain(img.crop(box),maxsize,Image.Resampling.LANCZOS)
 crop=trim_white(np.array(crop))
 w,h=crop.size
 ax=np.minimum(np.arange(w),np.arange(w)[::-1])
 ay=np.minimum(np.arange(h),np.arange(h)[::-1])
 edge=np.clip(np.minimum(ay[:,None],ax[None,:])/23,0,1)
 mask=Image.fromarray(np.uint8((edge**.8)*255))
 canvas.paste(crop,(round(center[0]-w/2),round(center[1]-h/2)),mask)

plate=plate_photo()
if len(sys.argv)<=2:
 raise SystemExit()
left=tuple(map(int,sys.argv[2:6]))
bottom=tuple(map(int,sys.argv[6:10]))
name=sys.argv[10] if len(sys.argv)>10 else 'v13'
canvas=Image.new('RGB',(1600,1600),'white')
place(canvas,plate,left,(307,594),(555,1120))
place(canvas,plate,bottom,(800,1369),(1540,365))
group=sock_group()
canvas.paste(group,(594,36),group)
f=p/f'1057-ST-{name}-retouched-review.jpg'
canvas.save(f,quality=97,subsampling=0)
canvas.resize((560,560),Image.Resampling.LANCZOS).save(p/f'1057-ST-{name}-mobile.jpg',quality=95)
output=Image.open(f)
assert output.size==(1600,1600) and output.mode=='RGB'
assert all(output.getpixel(v)==(255,255,255) for v in ((0,0),(1599,0),(0,1599),(1599,1599)))
a=np.asarray(canvas)
deviation=255-a.min(axis=2)
mask=np.uint8(deviation>24)
n,_,stats,_=cv2.connectedComponentsWithStats(mask)
relevant=[s for s in stats[1:] if s[4]>40]
x0=min(s[0] for s in relevant);y0=min(s[1] for s in relevant)
x1=max(s[0]+s[2] for s in relevant);y1=max(s[1]+s[3] for s in relevant)
print('bounds',x0,y0,x1,y1,'external axis white',round(100*(1600-x1+x0)/1600,2),round(100*(1600-y1+y0)/1600,2))
print('sock area width',group.getbbox()[2]-group.getbbox()[0],'sha256',hashlib.sha256(f.read_bytes()).hexdigest())


