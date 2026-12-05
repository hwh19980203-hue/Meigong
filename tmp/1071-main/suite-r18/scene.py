from core import *
# Work in the 1024-pixel camera coordinates. The real goods are fitted into the in-scene lighting.
bag=r11['attachment_gold'](Image.open(root/'bag-14.png').convert('RGBA'),'bag-14.png')
a=np.asarray(bag)
def extract(box):
 x,y,X,Y=box;part=a[y:Y,x:X].copy();r,g,b=part[:,:,:3].astype(float).transpose(2,0,1)
 m=np.uint8((g>.46*r)&(r>1.13*b)&(part[:,:,3]>100))*255
 m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
 cnt=max(cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
 mask=np.zeros_like(m);cv2.drawContours(mask,[cnt],0,255,-1)
 part[:,:,3]=np.minimum(part[:,:,3],mask);t=Image.fromarray(part);return t.crop(t.getbbox())
foil=extract((292,206,868,806));cap=extract((975,1001,1132,1150))
opaque=Image.open(root/'suite-r11/detail-opaque.png').convert('RGBA')
trans=Image.open(root/'suite-r11/detail-transparent.png').convert('RGBA')
rows=np.arange(opaque.height)[:,None]
mask=np.broadcast_to(np.uint8(255*(.16+.84*np.clip((1070-rows)/120,0,1))),(opaque.height,opaque.width))
pendant=Image.composite(opaque,trans,Image.fromarray(mask)).crop((419,450,995,1670))
def baseimg(n):
 return Image.open(next(assets.glob(f'*-scene-{n:02d}.jpg'))).convert('RGBA')
def realcap(im,center,size,tilt,ellipse):
 x,y=center
 mat=np.array(im.convert('RGB'));mask=np.zeros(mat.shape[:2],np.uint8)
 cv2.ellipse(mask,(round(x),round(y)),ellipse,0,0,360,255,-1)
 # Retain the cord above the real smooth tip.
 mask[:round(y-size[1]/2)-1,:]=0
 healed=cv2.inpaint(mat,mask,4,cv2.INPAINT_TELEA)
 im.paste(Image.fromarray(healed),(0,0),Image.fromarray(mask))
 tile=cap.resize(size,res).rotate(tilt,Image.Resampling.BICUBIC,expand=True)
 mounted(im,tile,x-tile.width/2,y-tile.height/2,.18,max(1,size[0]/18),1,2)
def mounted(im,tile,x,y,shadow=.19,blur=2,dx=1,dy=2):
 pad=round(blur*3+4)
 al=Image.new('L',(tile.width+2*pad,tile.height+2*pad));al.paste(tile.getchannel('A'),(pad,pad))
 sh=Image.new('RGBA',al.size,(63,40,28));sh.putalpha(al.filter(ImageFilter.GaussianBlur(blur)).point(lambda v:round(v*shadow)))
 im.alpha_composite(sh,(round(x)-pad+dx,round(y)-pad+dy))
 im.alpha_composite(tile,(round(x),round(y)))
def stamp(im,center,size,angle=0,bright=1):
 tile=foil.resize(size,res)
 A=np.array(tile);yy,xx=np.indices(A.shape[:2],np.float32)
 A=cv2.remap(A,xx+.012*(yy-size[1]/2)+.7*np.sin(yy/32),yy+.75*np.sin(xx/35),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
 x=round(center[0]-size[0]/2);y=round(center[1]-size[1]/2)
 field=np.array(im.convert('RGB').crop((x,y,x+size[0],y+size[1])),np.float32)[:,:,0]
 field=cv2.GaussianBlur(field,(0,0),max(1,size[0]/10))
 light=np.clip(1+(field-np.median(field))/520,.86,1.10)
 A[:,:,:3]=np.uint8(np.clip(A[:,:,:3]*(light*bright)[:,:,None],0,255))
 tile=Image.fromarray(A).rotate(angle,Image.Resampling.BICUBIC,expand=True)
 mounted(im,tile,center[0]-tile.width/2,center[1]-tile.height/2,.09,1)
def charm(im,top,width,angle=0,bright=1,shade=.22):
 # Place the original upper red knot, both beads and clear eyelet using a single perspective scale.
 s=width/576
 tile=pendant.resize((round(width),round(1220*s)),res)
 A=np.array(tile);A[:,:,:3]=np.uint8(np.clip(A[:,:,:3]*bright,0,255))
 # Grade only the original red fiber to the shadows in the longer scene cord.
 R,G,B=A[:,:,:3].astype(float).transpose(2,0,1);y=np.indices(R.shape)[0]
 sel=np.clip((R-np.maximum(G,B)-18)/53,0,1)*np.clip((tile.height*.55-y)/max(1,tile.height*.09),0,1)
 A[:,:,:3]=np.uint8(np.clip(A[:,:,:3]*(1-sel[:,:,None]*np.array([.25,.10,.02]))+sel[:,:,None]*np.array([0.,1.,4.]),0,255))
 tile=Image.fromarray(A)
 ang=np.deg2rad(angle); x=(724-419)*s-tile.width/2;y=-tile.height/2+2*s
 xo=x*np.cos(ang)+y*np.sin(ang);yo=-x*np.sin(ang)+y*np.cos(ang)
 tile=tile.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 mounted(im,tile,top[0]-xo-tile.width/2,top[1]-yo-tile.height/2,shade,max(.9,width/40))
def cover(im,orig,poly,blur=.65):
 m=Image.new('L',im.size);ImageDraw.Draw(m).polygon(poly,fill=255)
 im.paste(orig,(0,0),m.filter(ImageFilter.GaussianBlur(blur)))
def heal(im,poly,feather=1):
 a=np.array(im.convert('RGB'));m=np.zeros(a.shape[:2],np.uint8);cv2.fillPoly(m,[np.array(poly)],255)
 result=cv2.inpaint(a,m,4,cv2.INPAINT_TELEA)
 im.paste(Image.fromarray(result),(0,0),Image.fromarray(m).filter(ImageFilter.GaussianBlur(feather)))
def preview(n,im):
 im.convert('RGB').save(w/f'{n:02d}-review.jpg',quality=97,subsampling=0)
 save(n,im)
