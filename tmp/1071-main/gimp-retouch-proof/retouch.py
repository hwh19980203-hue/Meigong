from pathlib import Path
import cv2,numpy as np
from PIL import Image,ImageOps,ImageCms,ImageDraw,ImageFont
from io import BytesIO
w=Path('tmp/1071-main/gimp-retouch-proof');dest=Path('output/amazon-image-jobs/1071-24套2027羊年项链/吊坠材质精修样');dest.mkdir(exist_ok=True)
raw=ImageOps.exif_transpose(Image.open(next(Path('D:/黑伞美工知识库/1071').glob('*-22.jpg'))))
icc=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
if raw.info.get('icc_profile'):raw=ImageCms.profileToProfile(raw,ImageCms.ImageCmsProfile(BytesIO(raw.info['icc_profile'])),ImageCms.createProfile('sRGB'),outputMode='RGB')
S=1.8;W,H=1044,1674
box=np.array([420,752,1000,1682])*raw.width/1410
src=raw.resize((W,H),Image.Resampling.LANCZOS,tuple(box));a=np.array(src,dtype=np.float32)
r,g,b=a.transpose(2,0,1);lum=a@np.array([.213,.715,.072],np.float32); yy,xx=np.indices(lum.shape)/S
def blur(v,s):return cv2.GaussianBlur(v,(0,0),s*S)
def clip(v):return np.clip(v,0,1)
def smooth(v):
 v=clip(v);return v*v*(3-2*v)
def path(start,segments):
 pts=[];p=np.array(start)
 for seg in segments:
  a1,b1,c1=np.array(seg).reshape(3,2);t=np.arange(0,1,.025)[:,None];pts.extend((1-t)**3*p+3*(1-t)**2*t*a1+3*(1-t)*t*t*b1+t**3*c1);p=c1
 dst=np.zeros((H,W),np.uint8);cv2.fillPoly(dst,[np.int32(np.round(np.array(pts)*S*16))],255,cv2.LINE_AA,shift=4)
 return blur(dst.astype(np.float32)/255,.42)
shell=path((245,305),[(231,294,231,266,237,248),(242,229,265,219,284,220),(308,217,329,238,333,254),(338,274,335,291,325,302),(341,306,350,302,365,295),(386,285,406,280,421,289),(445,298,456,316,463,345),(468,366,482,389,502,406),(519,415,536,435,542,457),(548,483,539,499,523,513),(507,524,504,544,502,552),(500,569,496,586,487,607),(479,627,486,648,493,672),(500,691,501,706,509,724),(519,749,511,772,493,791),(476,804,457,805,447,825),(435,850,420,872,398,884),(373,898,342,891,320,885),(306,883,291,896,264,899),(238,902,208,894,193,879),(175,864,170,845,160,830),(146,812,135,794,130,778),(121,755,113,733,114,708),(109,691,108,670,110,648),(112,628,116,606,111,589),(107,563,102,542,85,528),(66,518,51,503,46,489),(36,467,41,444,57,429),(68,416,83,411,95,405),(111,391,109,366,115,345),(118,321,135,304,153,298),(174,288,195,294,212,302),(221,306,234,309,245,305)])
# Register original edges precisely: inner ridges come exclusively from the captured luminance.
alpha0=np.array(Image.open('tmp/1071-main/suite-r1/detail-opaque.png').getchannel('A').crop((420,752,1000,1682)).resize((W,H),Image.Resampling.LANCZOS),np.float32)/255
wire=smooth((r/(np.maximum(g,b)+1)-1.38)/.52)*smooth((r-np.maximum(g,b)-18)/27)*smooth((69-abs(xx-325))/12)*(yy<273)
t=cv2.morphologyEx(np.uint8(wire*255),cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
wire=np.maximum(wire,.96*t.astype(np.float32)/255)
count,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(wire>.2))
keep=np.flatnonzero((stats[:,cv2.CC_STAT_AREA]>180)&(np.arange(count)>0))
wire*=cv2.dilate(np.uint8(np.isin(labels,keep)),np.ones((5,5),np.uint8))
bead=path((322,28),[(345,23,361,38,365,61),(369,85,359,103,337,110),(318,117,296,107,289,92),(277,66,288,34,311,29),(316,27,318,29,322,28)])
bead=bead*smooth((139-np.max(a,axis=2))/46)
alpha=np.maximum.reduce([shell,wire,bead]);alpha=clip(alpha)
# Preserve the original complex internal silhouette of the embossed foil.
seed=np.uint8((r-b>22)&(g-b>4)&(yy>320)&(shell>.5))*255
seed=cv2.morphologyEx(seed,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
cont=max(cv2.findContours(seed,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
gold=np.zeros_like(seed);cv2.drawContours(gold,[cont],-1,255,-1)
gold=blur(gold.astype(np.float32)/255,1.25)
def rgba(rgb,mask):
 return Image.fromarray(np.uint8(np.clip(np.dstack((rgb,mask*255)),0,255)+.001),'RGBA')
def store(name,rgb,m):
 im=rgba(rgb,m);im.save(w/name);return im
before=store('base.png',a,alpha)
# Optical shell: even the grey tint while retaining the actual rim highlights and refraction bands.
shellregion=shell*(1-gold)*(1-wire)
base=blur(lum*shellregion,12)/np.maximum(blur(shellregion,12),.0001)
signed=lum-base
cleanlum=cv2.bilateralFilter(lum,9,5,4)
signed=.15*signed+.85*(cleanlum-base)
grey=241+np.clip((base-161)*.10,-6,5)+np.minimum(signed,0)*1.86+np.maximum(signed,0)*.94
ridge=cleanlum-blur(cleanlum,2.4)
grey+=np.minimum(ridge,0)*1.15+np.maximum(ridge,0)*.24
# Recover the lower clear rim and waist where low-contrast reflections disappear on white.
distance=cv2.distanceTransform(np.uint8(shell>.53),cv2.DIST_L2,5)/S
where=np.clip((yy-566)/110,0,1)*smooth((distance-.25)/2.2)
valley=np.minimum(cleanlum-blur(cleanlum,7),0)
grey+=where*(-4.5+valley*1.7+np.minimum(ridge,0)*.62)
# Keep thickness and edge separation readable on a white backing.
edge=5*np.exp(-((distance-1.5)/1.25)**2)
grey=np.clip(grey-edge,95,255)
shellRGB=np.stack([grey+.9,grey+.3,grey-.4],2)
layers=[before,store('shell.png',shellRGB,shellregion)]
# Remove uneven broad reflections in log luminance; preserve fine raised features at several scales.
metal_lum=.22*lum+.78*cv2.bilateralFilter(lum,15,9,7)
L=np.log(np.maximum(metal_lum,2.2))
gf=np.maximum(gold,0)
def field(radius):return blur(L*gf,radius)/np.maximum(blur(gf,radius),.00001)
illum=field(40);mid=field(9)
rel=L-illum
level=.31*(illum-4.58)+.51*(mid-illum)+1.02*(L-mid)
# Lift broad foil reflections on the left cheek, forehead, left paw and torso.
# Fade the stroke out inside the deepest engraved lines so their edge remains legible.
def dodge(x,y,rx,ry):
 return np.exp(-.5*(((xx-x)/rx)**2+((yy-y)/ry)**2))
fill=.26*dodge(202,540,50,81)+.25*dodge(196,695,42,57)+.17*dodge(225,789,65,50)+.12*dodge(276,391,76,47)
level+=fill*(.24+.76*smooth((L-mid+.57)/.6))
local=np.minimum(1.,dodge(192,529,58,84)+dodge(200,768,62,69)+.8*dodge(394,427,53,63))
coarse=field(6)-field(26)
level-=local*.27*coarse
level=cv2.bilateralFilter(level.astype(np.float32),5,.045,2)
grit=level-blur(level,.8);level=level-.30*grit
pos=[-1.35,-.88,-.58,-.32,-.10,.12,.36,.62,.96,1.38]
palette=np.array([[80,49,12],[126,85,19],[162,117,36],[191,148,55],[217,178,82],[235,203,113],[250,224,143],[255,239,171],[255,248,199],[255,253,220]],float)
tone=np.stack([np.interp(level,pos,palette[:,i]) for i in range(3)],2)
layers.append(store('gold.png',tone,gold))
# Bring back detail already present in the red braided cord and the black bead.
rc=np.clip(a*np.array([1.26,1.20,1.21])+[14,4,5],0,251);micro=lum-blur(lum,1.8)
rc=np.clip(rc+.13*micro[:,:,None],0,255)
black=1.12*lum+8+.16*(lum-blur(lum,6))
# Dodge the two highlight positions present in the photographed bead with soft falloff.
black+=54*np.exp(-.5*(((xx-317)/8.0)**2+((yy-53)/10.)**2))+40*np.exp(-.5*(((xx-346)/7.)**2+((yy-73)/10.)**2))
beadRGB=np.stack([black+.4,black+.1,black],2)
layers.extend([store('bead.png',beadRGB,bead*(1-wire)),store('cord.png',rc,wire)])
white=Image.new('RGBA',(W,H),'white')
def flat(seq):
 tile=white.copy()
 for q in seq:tile.alpha_composite(q)
 return tile.convert('RGB')
rawview=flat([before]);ret=flat(layers)
ret.save(dest/'1071-吊坠材质精修样.jpg',quality=97,subsampling=0,icc_profile=icc)
title=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',29);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
board=Image.new('RGB',(1180,958),'white');d=ImageDraw.Draw(board)
for j,(q,t) in enumerate([(rawview,'实拍原色'),(ret,'分区精修')]):
 x=25+j*590;crop=q.resize((535,858),Image.Resampling.LANCZOS)
 board.paste(crop,(x,0));d.text((x+268,877),t,fill='#322b28',font=title,anchor='mt')
d.text((590,927),'1071 羊年吊坠   ·   同一张实拍 / 同一倍率',font=small,fill='#675f59',anchor='mt')
board.save(dest/'1071-实拍与精修对照.jpg',quality=96,subsampling=0,icc_profile=icc)

