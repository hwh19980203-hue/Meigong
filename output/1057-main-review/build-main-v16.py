from pathlib import Path
from PIL import Image,ImageOps,ImageFilter
import json,numpy as np,cv2,hashlib
p=Path(__file__).resolve().parent
asset=Image.open(p/'photo-master-v3.png').convert('RGBA')
meta=json.loads((p/'generation-v13-task.json.result.json').read_text(encoding='utf8'))['structuredContent']
plate=ImageOps.fit(Image.open(meta['file_path']).convert('RGB'), (1600,1600), Image.Resampling.LANCZOS)
canvas=Image.new('RGB',(1600,1600),'white')
sock_layer=Image.new('RGBA',canvas.size)
shadow=Image.new('L',canvas.size)

def place_plate(box,center,limit,clean):
 crop=ImageOps.contain(plate.crop(box),limit,Image.Resampling.LANCZOS)
 rgb=np.asarray(crop,dtype=np.float32)
 sat=rgb.max(axis=2)-rgb.min(axis=2)
 lum=rgb.min(axis=2)
 # Isolate subtle film and paper highlights without a visible studio-floor patch.
 shift=np.clip((lum-clean)/32,0,1)*np.clip(1-sat/25,0,1)
 rgb=rgb+(255-rgb)*shift[:,:,None]
 w,h=crop.size
 dx=np.minimum(np.arange(w),np.arange(w)[::-1])
 dy=np.minimum(np.arange(h),np.arange(h)[::-1])
 soft=Image.fromarray(np.uint8(255*np.clip(np.minimum(dx[None,:],dy[:,None])/16,0,1)))
 canvas.paste(Image.fromarray(np.uint8(np.rint(rgb))),(round(center[0]-w/2),round(center[1]-h/2)),soft)

# Align the larger gift with the top and bottom of the textile display.

order=(0,1,4,2,5,3)
pair_centers=(321,800,1279)
for i,n in enumerate(order):
 row,col=divmod(i,3)
 sx,sy=330+(n%3)*470,424+(n//3)*752
 original=asset.crop((sx-230,sy-345,sx+230,sy+345))
 original=original.crop(original.getbbox())
 rgb=np.asarray(original.convert('RGB'),dtype=np.float32)/255
 alpha=np.asarray(original.getchannel('A'))
 # Restore depth with soft highlights constrained to the actual photographed silhouette.
 dt=cv2.distanceTransform(np.uint8(alpha>147),cv2.DIST_L2,5)
 inner=np.clip(dt/max(1,np.percentile(dt[dt>0],92)),0,1)
 yy,xx=np.indices(dt.shape)
 gain=1.+.13*inner-.075*(xx/max(1,original.width-1))*inner
 mapped=np.clip((rgb**.81)*gain[:,:,None],0,1)
 rgb=Image.fromarray(np.uint8(255*mapped+.5))
 rgb=rgb.filter(ImageFilter.UnsharpMask(radius=.85,percent=58,threshold=4))
 rgb.putalpha(original.getchannel('A'))
 # One uniform scale per pair; small rotation and stagger give depth without hiding toes.
 pair=[]
 for angle in (-2,3):
  turn=rgb.rotate(angle,Image.Resampling.BICUBIC,expand=True)
  pair.append(turn.crop(turn.getbbox()))
 scale=min(447/max(piece.height for piece in pair),303/max(piece.width for piece in pair))
 for j,piece in enumerate(pair):
  piece=piece.resize((round(scale*piece.width),round(scale*piece.height)),Image.Resampling.LANCZOS)
  cx=pair_centers[col]+(55 if j==0 else -55)
  sole=(560,1094)[row]-(43 if j==0 else 0)
  x,y=round(cx-piece.width/2),sole-piece.height
  alpha=np.array(piece.getchannel('A'),dtype=np.float32)/255
  alpha=np.clip((alpha-.16)/.72,0,1)
  piece.putalpha(Image.fromarray(np.uint8(alpha*255+.5)))
  a=piece.getchannel('A')
  shadow.paste(a,(x+4,y+8),a)
  if j==0:
   behind=np.array(piece)
   behind[:,:,:3]=np.uint8(behind[:,:,:3].astype(np.float32)*.94)
   piece=Image.fromarray(behind)
  else:
   box=(x,y,x+piece.width,y+piece.height)
   back=sock_layer.crop(box)
   shade=np.array(a.filter(ImageFilter.GaussianBlur(7)),dtype=np.float32)/255
   back_pixels=np.array(back)
   back_pixels[:,:,:3]=np.uint8(back_pixels[:,:,:3]*(1-.22*shade[:,:,None]))
   sock_layer.paste(Image.fromarray(back_pixels),box[:2])
  sock_layer.alpha_composite(piece,(x,y))
shadow=shadow.filter(ImageFilter.GaussianBlur(3)).point(lambda x:round(.085*x))
canvas.paste((90,67,72),(0,0,1600,1600),shadow)
canvas.paste(sock_layer,(0,0),sock_layer)
# Use the actual included paper wrappers and ribbons from the 1057 source photos.
ns={'__file__':__file__}
exec((p/'build-v7.py').read_text(encoding='utf-8-sig').split('for i in range(6):')[0],ns)
paper=[
 ('2d6dc7dd',(80,195,402,287),'pink'),('yju',(36,136,439,241),'blue'),
 ('jtr',(53,169,421,269),'red'),('fwa',(90,129,429,247),'red'),
 ('594759a6',(90,182,430,270),'pink'),('gtrhtu',(110,186,470,320),'yellow')
]
ribbon=ns['photo_part']('5d27679c',(0,104,452,266),'bow')
for i,params in enumerate(paper):
 x=190+i*244
 for obj,y,limit in [(ns['photo_part'](*params),1219,(214,90)),(ribbon,1390,(194,100))]:
  obj=ImageOps.contain(obj,limit,Image.Resampling.LANCZOS)
  canvas.paste(obj,(round(x-obj.width/2),round(y-obj.height/2)),obj)
out=p/'1057-ST-v16-single-unit-review.jpg'
canvas.save(out,quality=97,subsampling=0)
canvas.resize((560,560),Image.Resampling.LANCZOS).save(p/'1057-ST-v16-single-unit-mobile.jpg',quality=95)
im=Image.open(out)
assert im.size==(1600,1600) and all(im.getpixel(v)==(255,255,255) for v in ((0,0),(1599,0),(0,1599),(1599,1599)))
mask=np.uint8((255-np.asarray(canvas).min(axis=2))>24)
n,_,stats,_=cv2.connectedComponentsWithStats(mask)
s=[v for v in stats[1:] if v[4]>40]
x0=min(v[0] for v in s); y0=min(v[1] for v in s); x1=max(v[0]+v[2] for v in s); y1=max(v[1]+v[3] for v in s)
print((x0,y0,x1,y1),sock_layer.getbbox(),hashlib.sha256(out.read_bytes()).hexdigest())





