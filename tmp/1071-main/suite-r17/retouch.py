from pathlib import Path
from PIL import Image,ImageFilter,ImageDraw,ImageCms
import cv2,numpy as np,runpy
root=Path("tmp/1071-main")
w=root/"suite-r17"
base=Image.open(next(Path('raw/assets/generated/1071/suite-r16').glob('*guided.jpg'))).convert('RGB')
raw=np.array(base)
palette=runpy.run_path(str(root/'suite-r11.py'))
bag=palette['attachment_gold'](Image.open(root/'bag-14.png').convert('RGBA'),'bag-14.png')
a=np.array(bag)
# Recover the dress underneath the previous charm from an adjacent piece of the same brocade.
mask=np.zeros(raw.shape[:2],np.uint8)
cv2.fillPoly(mask,[np.array([(676,626),(691,625),(694,641),(720,665),(721,695),(709,734),(696,751),(645,754),(628,737),(625,704),(628,661),(660,641)])],255)
# Heal every pixel in the old charm, then restore the dress weave across the healed region.
mask=cv2.dilate(mask,np.ones((9,9),np.uint8))
healed=cv2.inpaint(raw,mask,7,cv2.INPAINT_TELEA).astype(np.float32)
texture=np.roll(raw.astype(np.float32),-103,axis=1)
texture-=cv2.GaussianBlur(texture,(0,0),6)
blend=cv2.GaussianBlur(mask.astype(np.float32)/255,(0,0),1.5)[:,:,None]
bg=np.uint8(np.clip(healed+texture*blend*.87,0,255))
im=Image.fromarray(bg).convert('RGBA')
# Preserve the existing velvet silhouette, finger pressure and highlights. Transfer the actual foil surface.
def isolategold(box):
 x,y,X,Y=box
 data=a[y:Y,x:X].copy()
 r,g,b=data[:,:,:3].astype(float).transpose(2,0,1)
 mask=((g>r*.46)&(r>b*1.13)&(data[:,:,3]>100)).astype('uint8')*255
 mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
 cnt=max(cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
 cv2.drawContours(mask*0,[cnt],0,255,-1)
 m=np.zeros_like(mask);cv2.drawContours(m,[cnt],0,255,-1)
 data[:,:,3]=np.minimum(data[:,:,3],m)
 tile=Image.fromarray(data);return tile.crop(tile.getbbox())
seal=isolategold((292,206,868,806))
# A low-curvature surface wrap retains the lettering as the velvet slopes into the palm.
def shapedseal():
 tile=seal.resize((360,363),Image.Resampling.LANCZOS)
 a=np.array(tile); y,x=np.indices(a.shape[:2],dtype=np.float32)
 wave=3.0*np.sin((x-180)/155)+1.2*np.sin(y/98)
 z=cv2.remap(a,x+.018*(y-180)+wave,y+.00013*(x-160)**2,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
 asfloat=z[:,:,:3].astype(float)
 exposure=(.93+.13*x/360+.032*np.sin(x/44.))[...,None]
 z[:,:,:3]=np.uint8(np.clip(asfloat*exposure+[3,2,0],0,255))
 return Image.fromarray(z).resize((174,174),Image.Resampling.LANCZOS).rotate(-2,Image.Resampling.BICUBIC,expand=True)
def lay(tile,xy,shadow=.23):
 al=tile.getchannel('A')
 if shadow:
  sh=Image.new('RGBA',tile.size,(49,19,12));sh.putalpha(al.filter(ImageFilter.GaussianBlur(1.9)).point(lambda v:int(shadow*v)))
  im.alpha_composite(sh,(xy[0]-1,xy[1]+2))
 im.alpha_composite(tile,xy)
lay(shapedseal(),(341,633),.05)
# Finger edge in front of the stamp.
skin=np.zeros((1024,1024),np.uint8)
cv2.fillPoly(skin,[np.array([(425,822),(430,813),(440,808),(452,805),(468,806),(492,811),(523,819),(554,822),(555,862),(421,865)])],255)
im.paste(base,(0,0),Image.fromarray(skin).filter(ImageFilter.GaussianBlur(.55)))
# Match metallic cuff microtexture to the scene's gathered shape using a scanline material projection.
cr=np.array(im).astype(float)
source=np.array(bag)
sx,sy=443,0
c=source[:152,443:760]
sr,sg,sb=c[:,:,:3].astype(float).transpose(2,0,1)
sel=(c[:,:,3]>175)&(sg>.48*sr)&(sr>sb*1.14)
scene=raw[528:612,341:511].astype(float)
r,g,b=scene.transpose(2,0,1)
target=(g>.58*r)&(b<g*.86)&(g>100)&(r>150)
# Limit transfer to the gold textile above the drawstring channel.
roi=Image.new('L',(170,84));ImageDraw.Draw(roi).polygon([(1,19),(30,7),(66,0),(91,8),(121,0),(166,14),(158,37),(136,69),(151,77),(113,83),(30,80),(24,68),(3,27)],fill=255)
target&=np.array(roi)>0
for j in range(84):
 tx=np.flatnonzero(target[j]); k=int(6+j*1.60); sxrow=np.flatnonzero(sel[k])
 if len(tx)<5 or len(sxrow)<6: continue
 ids=np.interp(tx,[tx.min(),tx.max()],[0,len(sxrow)-1]).astype(int)
 material=c[k,sxrow[ids],:3].astype(float)
 blend=.17
 vals=scene[j,tx]*(1-blend)+material*blend
 cr[528+j,341+tx,:3]=vals
im=Image.fromarray(np.uint8(cr))
# Original smooth bell-shaped end caps replace the embroidered caps.
cap=isolategold((975,1001,1132,1150))
def tip(xy,size,angle):
 part=cap.resize(size,Image.Resampling.LANCZOS).rotate(angle,Image.Resampling.BICUBIC,expand=True)
 return part
# Remove the left engraved cap only; its original cord remains at the channel.
region=np.zeros(raw.shape[:2],np.uint8)
cv2.ellipse(region,(281,886),(16,21),0,0,360,255,-1)
mat=np.array(im.convert('RGB'))
clean=cv2.inpaint(mat,region,3,cv2.INPAINT_TELEA)
im=Image.fromarray(clean).convert('RGBA')
lay(tip(None,(29,36),-11),(263,867),.18)
lay(tip(None,(26,33),-16),(557,804),.14)
# Lower half of the right cap is physically hidden behind the supporting hand.
front=Image.new('L',im.size);ImageDraw.Draw(front).polygon([(550,823),(565,823),(579,824),(599,826),(611,830),(611,854),(550,854)],fill=255)
im.paste(base,(0,0),front.filter(ImageFilter.GaussianBlur(.5)))
# True relief, including both beads and the transparent eyelet, with cloth showing through the shell.
opaque=Image.open(root/'suite-r11/detail-opaque.png').convert('RGBA')
trans=Image.open(root/'suite-r11/detail-transparent.png').convert('RGBA')
yy=np.indices((opaque.height,1))[0]
mix=np.broadcast_to(np.uint8(255*(.18+.82*np.clip((1070-yy)/120,0,1))),(opaque.height,opaque.width))
charm=Image.composite(opaque,trans,Image.fromarray(mix)).crop((419,450,995,1670))
charm=charm.resize((79,166),Image.Resampling.LANCZOS).rotate(-2,Image.Resampling.BICUBIC,expand=True)
cordmask=Image.new('L',im.size)
ImageDraw.Draw(cordmask).polygon([(656,602),(664,603),(677,621),(683,625),(692,621),(705,612),(710,614),(700,625),(688,632),(677,632),(668,624)],fill=255)
rc,gc,bc=raw.astype(float).transpose(2,0,1)
keep=np.uint8((np.array(cordmask)/255)*(rc>2.1*gc)*(rc>2.1*bc)*255)
im.paste(base,(0,0),Image.fromarray(keep).filter(ImageFilter.GaussianBlur(.28)))
# Tone the scene braid down to the wine-red of the real lower ties, retaining its twisted highlights.
rope=Image.new('L',im.size); rd=ImageDraw.Draw(rope)
for pts,width in [([(585,412),(586,429),(591,451),(598,474),(608,499),(618,525),(627,550),(638,575),(650,598),(664,617),(675,626),(681,628)],7), ([(891,405),(883,419),(870,435),(851,454),(831,475),(808,500),(785,525),(762,550),(740,574),(719,597),(703,615),(691,625),(682,629)],9)]:
 rd.line(pts,fill=225,width=width,joint='curve')
tone=np.asarray(im).copy(); yy=np.asarray(rope.filter(ImageFilter.GaussianBlur(2.15)),float)/255
rgb=tone[:,:,:3].astype(float)
lift=np.clip((rgb[:,:,1]-12)/58,0,1)
weight=yy*(.45+.55*lift)
rgb*=1-weight[:,:,None]*np.array([.19,.33,.21])
rgb[:,:,2]+=4*weight
tone[:,:,:3]=np.uint8(np.clip(rgb,0,255))
im=Image.fromarray(tone)
lay(charm,(634,623),.31)
im=im.convert('RGB')
im.save(w/'review.png')
im.crop((226,495,760,936)).resize((760,628),Image.Resampling.LANCZOS).save(w/'close.jpg',quality=96)
