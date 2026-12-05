from pathlib import Path
from PIL import Image,ImageCms
import cv2,numpy as np,json,hashlib,sys
p=Path(__file__).resolve().parent
version=sys.argv[1]
asset=json.loads((p/f"generation-{version}-task.json.result.json").read_text(encoding="utf8"))["structuredContent"]["file_path"]
src=Image.open(asset).convert("RGB")
def bounds(a,threshold=225):
 mask=np.uint8(a.min(axis=-1)<threshold)
 _,_,stats,_=cv2.connectedComponentsWithStats(mask)
 parts=stats[1:][stats[1:,4]>65]
 return tuple(map(int,[parts[:,0].min(),parts[:,1].min(),(parts[:,0]+parts[:,2]).max(),(parts[:,1]+parts[:,3]).max()]))
a=np.array(src)
x0,y0,x1,y1=bounds(a)
side=min(src.width, max(x1-x0,y1-y0)+round(.035*src.width))
left=max(0,min(src.width-side,(x0+x1-side)//2))
top=max(0,min(src.height-side,(y0+y1-side)//2))
a=a[top:top+side,left:left+side]
# Preserve subtle reflections next to the product, neutralize near-white noise on the sweep.
weak=np.uint8(a.min(axis=2)<238)
dist=cv2.distanceTransform(1-weak,cv2.DIST_L2,5)
fade=np.clip((dist-3)/10,0,1)
a=np.uint8(np.rint(a+(255-a)*fade[:,:,None]))
im=Image.fromarray(a).resize((1600,1600),Image.Resampling.LANCZOS)
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile("sRGB")).tobytes()
out=p/f"1057-ST-{version}-single-kit-review.jpg"
im.save(out,quality=97,subsampling=0,icc_profile=profile)
for w in (350,720):
 im.resize((w,w),Image.Resampling.LANCZOS).save(p/f"1057-ST-{version}-{w}.jpg",quality=96,icc_profile=profile)
im=Image.open(out); a=np.array(im); b=bounds(a)
print(out.name,b,[(b[0]+1600-b[2])/16,(b[1]+1600-b[3])/16], [list(im.getpixel(pt)) for pt in ((0,0),(1599,0),(0,1599),(1599,1599))],hashlib.sha256(out.read_bytes()).hexdigest())
