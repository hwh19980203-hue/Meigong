from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFilter, ImageEnhance
import numpy as np, cv2, random
p=Path(__file__).resolve().parent
ns={'__file__':__file__}
exec((p/'build-v7.py').read_text(encoding='utf-8-sig').split('for i in range(6):')[0],ns)
part=ns['photo_part']
socks=ns['asset']
cups=[
 ('2d6dc7dd',(80,195,402,287),'pink'),
 ('yju',(36,136,439,241),'blue'),
 ('fwa',(90,129,429,247),'red'),
 ('gtrhtu',(110,186,470,320),'yellow'),
 ('jtr',(53,169,421,269),'red'),
 ('594759a6',(90,182,430,270),'pink'),
]
bow=part('5d27679c',(0,104,452,266),'bow')
canvas=Image.new('RGBA',(1600,1600),'white')

def add(dst,obj,center,extent):
 obj=ImageOps.contain(obj,extent,Image.Resampling.LANCZOS)
 dst.alpha_composite(obj,(round(center[0]-obj.width/2),round(center[1]-obj.height/2)))

def shade(image,factor):
 a=np.asarray(image).copy()
 a[:,:,:3]=np.uint8(np.clip(a[:,:,:3]*factor[:,:,None],0,255))
 return Image.fromarray(a)

def cup(i):
 cx,cy=330+(i%3)*470,424+(i//3)*752
 sock=socks.crop((cx-230,cy-345,cx+230,cy+345))
 sock=sock.crop(sock.getbbox())
 w,h=sock.size
 cloth_alpha=np.uint8(np.array(sock.getchannel('A'))>235)
 distance=cv2.distanceTransform(cloth_alpha,cv2.DIST_L2,5)
 distance[:int(.2*h)]=0
 distance[int(.8*h):]=0
 iy,ix=np.unravel_index(np.argmax(distance),distance.shape)
 rad=round(distance[iy,ix]*.69)
 cloth=sock.crop((ix-rad,iy-rad,ix+rad,iy+rad)).convert('RGB')
 result=Image.new('RGBA',(440,440))
 # Fabric and pom-poms use pixels from this colour's sample.
 cover=ImageOps.fit(cloth,(334,202),method=Image.Resampling.LANCZOS)
 fabric=Image.new('L',cover.size)
 ImageDraw.Draw(fabric).ellipse((2,1,331,261), fill=255)
 cover.putalpha(fabric.filter(ImageFilter.GaussianBlur(2)))
 yy,xx=np.indices((202,334))
 cover=shade(cover, np.clip(1.08-.27*((xx-132)/203)**2-.16*(yy/202)**1.7,.70,1.10))
 result.alpha_composite(cover,(53,80))
 # The scalloped band is cropped from the photographed wrapper and curved around a tapered cup.
 wrapper=part(*cups[i])
 sw,sh=wrapper.size
 warpy,warpx=np.indices((190,356),dtype=np.float32)
 yn=warpy/189
 half=177-41*yn
 u=np.clip((warpx-178)/half,-1.0,1.0)
 top=17+15*(1-u*u)
 bot=174+16*(1-u*u)
 v=(warpy-top)/np.maximum(bot-top,1)
 rgba=wrapper.resize((400,120),Image.Resampling.LANCZOS)
 rg=np.asarray(rgba)
 mx=np.float32(((np.arcsin(np.clip(u,-1,1))/(np.pi))*0.84+.5)*398)
 my=np.float32(np.clip(v,0,1)*67+23)
 paper_mask=np.uint8(rg[:,:,3]<210)*255
 paper_rgb=cv2.inpaint(np.ascontiguousarray(rg[:,:,:3]),paper_mask,5,cv2.INPAINT_TELEA)
 rgb=cv2.remap(paper_rgb,mx,my,cv2.INTER_LINEAR)
 scallop=3.7*(1+np.cos((warpx-10)*.22))
 alpha=np.uint8((abs(warpx-178)<=half)&(warpy>=top+scallop)&(warpy<=bot))*255
 rgb=np.uint8(np.clip(rgb*(.95+.105*(1-u*u)-.12*u)[:,:,None],0,255))
 band=np.dstack((rgb,cv2.GaussianBlur(alpha,(5,5),.85)))
 result.alpha_composite(Image.fromarray(band),(42,228))
 # Pick the round pom-pom at the upper right of the photographed sock.
 pom=sock.crop((round(w*.77),0,w,round(h*.15))).convert('RGBA')
 a=Image.new('L',pom.size)
 ImageDraw.Draw(a).ellipse((2,1,pom.width-3,pom.height-3),fill=255)
 pom.putalpha(Image.fromarray(np.minimum(np.asarray(pom.getchannel('A')),np.asarray(a))).filter(ImageFilter.GaussianBlur(.8)))
 for x,y,angle in [(178,83,9),(247,83,-10)]:
  add(result,pom.rotate(angle,Image.Resampling.BICUBIC,expand=True),(x,y),(108,100))
 return result.crop(result.getbbox()),sock

rendered=[cup(i) for i in range(6)]
# Right-hand sock pairs. Each same-colour pair uses one locked scale.
for i,(_,sock) in enumerate(rendered):
 r,c=divmod(i,2)
 turn=sock.rotate(9,Image.Resampling.BICUBIC,expand=True)
 turn=turn.crop(turn.getbbox())
 for dx,dy in [(-78,11),(78,-10)]:
  add(canvas,turn,(814+c*389+dx,260+r*307+dy),(144,270))

# Large gift presentation on the left with clear tissue-like folds derived from the in-bag reference.
hero=Image.new('RGBA',(520,980))
film=Image.new('RGBA',hero.size)
fd=ImageDraw.Draw(film)
outline=[(64,24),(141,34),(228,19),(295,36),(445,22),(330,281),(471,866),(467,922),(62,922),(47,871),(196,280)]
fd.polygon(outline,fill=(225,230,233,104),outline=(191,200,205,145),width=3)
for pts, tint in [
 ([(91,32),(201,277),(206,284),(116,31)],(255,255,255,236)),
 ([(168,38),(221,277),(195,37)],(185,195,200,84)),
 ([(217,28),(246,275),(235,23)],(255,255,255,255)),
 ([(307,34),(268,277),(327,31)],(201,212,218,134)),
 ([(388,35),(286,281),(405,25)],(255,255,255,247)),
 ([(454,826),(318,312),(449,877)],(198,206,212,102)),
 ([(62,890),(205,320),(73,904)],(207,215,219,99))]:
 fd.polygon(pts,fill=tint)
hero.alpha_composite(film.filter(ImageFilter.GaussianBlur(1.5)))
cup_example=rendered[4][0]
add(hero,cup_example,(257,692),(403,496))
shine=Image.new('RGBA',hero.size)
d=ImageDraw.Draw(shine)
d.line([(86,898),(104,810),(89,780),(143,557),(195,338)],fill=(255,255,255,150),width=6)
d.line([(421,887),(425,836),(388,735),(404,696),(351,486)],fill=(255,255,255,190),width=7)
d.line([(98,908),(236,912),(449,906)],fill=(177,186,194,124),width=3)
hero.alpha_composite(shine.filter(ImageFilter.GaussianBlur(1)))
add(hero,bow,(259,289),(335,140))
add(canvas,hero,(369,559),(510,997))

# Six DIY display examples, using the six photographed wrapper patterns.
for i,(obj,_) in enumerate(rendered):
 x=224+i*230
 shadow=Image.new('RGBA',(203,60))
 ImageDraw.Draw(shadow).ellipse((24,32,179,49),fill=(89,72,68,28))
 canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(8)),(x-101,1392))
 add(canvas,obj,(x,1301),(211,270))

canvas.convert('RGB').save(p/'1057-ST-v11-gift-layout-review.jpg',quality=97,subsampling=0)
canvas.resize((540,540),Image.Resampling.LANCZOS).convert('RGB').save(p/'1057-ST-v11-mobile.jpg',quality=96)


