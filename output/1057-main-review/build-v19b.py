from pathlib import Path
import json, numpy as np, cv2, hashlib
from PIL import Image,ImageOps,ImageFilter,ImageCms
p=Path(__file__).resolve().parent
canvas=Image.new("RGB",(1600,1600),"white")
def insert(im,center,size):
 im=ImageOps.contain(im,size,Image.Resampling.LANCZOS)
 x,y=round(center[0]-im.width/2),round(center[1]-im.height/2)
 canvas.paste(im,(x,y),im if im.mode=="RGBA" else None)
def plate(v):
 f=json.loads((p/f"generation-{v}-task.json.result.json").read_text(encoding="utf8"))['structuredContent']['file_path']
 return Image.open(f).convert('RGB')
# The gift is the only display of the red pair.
gift=ImageOps.fit(plate('v13'),(1600,1600)).crop((86,55,745,1110))
a=np.array(gift,dtype=float)
sat=a.max(2)-a.min(2)
k=np.clip((a.min(2)-210)/38,0,1)*np.clip(1-sat/45,0,1)
a+= (255-a)*k[:,:,None]
y,x=np.indices(a.shape[:2])
edge=np.minimum.reduce([y,x,a.shape[0]-1-y,a.shape[1]-1-x])
a+=(255-a)*(1-np.clip(edge/30,0,1))[:,:,None]
insert(Image.fromarray(np.uint8(a)),(282,367),(510,690))
# Original hosiery cutouts. Build directional shading inside each photographed outline.
master=Image.open(p/"photo-master-v3.png").convert("RGBA")
def textile(n,cx,base):
 sx,sy=330+n%3*470,424+n//3*752
 s=master.crop((sx-230,sy-345,sx+230,sy+345))
 s=s.crop(s.getbbox())
 a=np.array(s)
 alpha=a[:,:,3]
 d=cv2.distanceTransform(np.uint8(alpha>120),cv2.DIST_L2,5)
 d=cv2.GaussianBlur(d,(0,0),4)
 dy,dx=np.gradient(d)
 depth=np.clip(d/max(1,np.percentile(d[d>0],90)),0,1)
 rgb=a[:,:,:3].astype(float)/255
 light=np.clip(.93+.13*depth+.17*dx+.055*dy,.78,1.18)
 rgb=np.uint8(np.clip((rgb**.82)*light[:,:,None],0,1)*255)
 s=Image.fromarray(rgb).filter(ImageFilter.UnsharpMask(radius=.75,percent=55,threshold=4))
 s.putalpha(Image.fromarray(alpha))
 layers=[]
 for angle in (-6,7):
  obj=s.rotate(angle,Image.Resampling.BICUBIC,expand=True)
  layers.append(obj.crop(obj.getbbox()))
 sc=min(495/max(o.height for o in layers),377/max(o.width for o in layers))
 for j,o in enumerate(layers):
  o=o.resize((round(o.width*sc),round(o.height*sc)),Image.Resampling.LANCZOS)
  a=np.array(o)
  a[:,:,3]=np.uint8(255*np.clip((a[:,:,3].astype(float)/255-.10)/.84,0,1))
  if j==0: a[:,:,:3]=np.uint8(a[:,:,:3]*.94)
  o=Image.fromarray(a)
  xy=(int(cx-o.width/2+(64 if j==0 else -64)),int(base-o.height-(43 if j==0 else 0)))
  shadow=Image.new("L",canvas.size)
  shadow.paste(o.getchannel("A"),(xy[0]+3,xy[1]+6))
  canvas.paste((98,74,79),(0,0,1600,1600),shadow.filter(ImageFilter.GaussianBlur(5)).point(lambda x:int(x*.16)))
  canvas.paste(o,xy,o)
# Top and bottom pairs in a tight visual grid, all at one scale.
for n,x,b in [(0,789,616),(1,1310,616),(2,279,1190),(5,793,1190),(3,1310,1190)]: textile(n,x,b)
# Use a clear film reference for the bag edges, retaining the five actual paper prints.
source=plate("v18")
ratio=source.width/720
corners=np.float32([(158,625),(216,528),(298,554),(234,660)])*ratio
dest=np.float32([(0,318),(0,0),(235,0),(235,318)])
film=cv2.warpPerspective(np.asarray(source),cv2.getPerspectiveTransform(corners,dest),(236,319))
sat=film.max(axis=2).astype(float)-film.min(axis=2)
neutral=film.mean(axis=2)
falloff=np.indices(sat.shape)
yy,xx=falloff
edge=np.minimum.reduce([yy,xx,318-yy,235-xx])
retained=np.clip(1-edge/25,0,1)*np.clip((34-sat)/22,0,1)
shade=np.clip((250-neutral)*.82+4,0,38)*retained
film=Image.fromarray(np.uint8(255-np.repeat(shade[:,:,None],3,axis=2))).convert("RGBA")
lookup={"__file__":str(p/"build-v7.py")}
exec((p/"build-v7.py").read_text(encoding="utf-8-sig").split("for i in range(6):")[0],lookup)
photo=lookup["photo_part"]
papers=[("2d6dc7dd",(80,195,402,287),"pink"),("yju",(36,136,439,241),"blue"),("fwa",(90,129,429,247),"red"),("594759a6",(90,182,430,270),"pink"),("gtrhtu",(110,186,470,320),"yellow")]
bow=photo("5d27679c",(0,104,452,266),"bow")
def brighter(obj):
 rgba=np.array(obj)
 rgba[:,:,:3]=np.uint8(255*(rgba[:,:,:3].astype(float)/255)**.78)
 return Image.fromarray(rgba)
for i,params in enumerate(papers):
 cx=172+i*313
 piece=film.rotate(-9,Image.Resampling.BICUBIC,expand=True)
 insert(piece,(cx,1386),(248,304))
 paper=brighter(photo(*params)).rotate(2,Image.Resampling.BICUBIC,expand=True)
 insert(paper,(cx,1361),(286,100))
 insert(brighter(bow),(cx+5,1391),(194,89))
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
out=p/"1057-ST-v19b-gift-review.jpg"
canvas.save(out,quality=97,subsampling=0,icc_profile=profile)
for sz in (350,720):
 canvas.resize((sz,sz),Image.Resampling.LANCZOS).save(p/f"1057-ST-v19b-{sz}.jpg",quality=95,icc_profile=profile)
print(hashlib.sha256(out.read_bytes()).hexdigest())
