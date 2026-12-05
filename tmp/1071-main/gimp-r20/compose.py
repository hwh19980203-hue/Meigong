from pathlib import Path
import json,math
from PIL import Image,ImageOps,ImageDraw,ImageFilter
import cv2,numpy as np
root=Path('tmp/1071-main'); src=root/'gimp-r19';w=root/'gimp-r20';ref=root/'gimp-retouch-proof'
spec=json.loads((src/'layers.json').read_text('utf8')); res=Image.Resampling.LANCZOS
old=Image.open(ref/'base.png').convert('RGBA');proof=Image.open(ref/'gimp-export.png').convert('RGB')
F=lambda p: np.asarray(Image.open(ref/(p+'.png')).getchannel('A'),np.float32)/255
def smooth(x):
 x=np.clip(x,0,1);return x*x*(3-2*x)
def rgba(rgb,m):return Image.fromarray(np.uint8(np.clip(np.dstack((rgb,m*255)),0,255)+.0001))
def material22(n):
 A=np.array(proof,np.float32);alpha=F('base');foil,case,knot,bead=[F(k) for k in ('gold','shell','cord','bead')]
 # Light transmission is highest on the red brocade; keep the colour of clothing and linen through the casing.
 shellop={2:.94,4:.40,5:.59,6:.23,7:.48}[n]
 gain={2:1.,4:.96,5:.96,6:.93,7:.93}[n]
 A*=gain;mask=np.maximum.reduce([foil,case*shellop,bead*.88,knot*.70])
 mask*=smooth(np.indices(mask.shape)[0]/24)
 return rgba(A,np.minimum(alpha,mask))
def component(m):
 contours=cv2.findContours(m.astype('uint8')*255,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0]
 tmp=np.zeros_like(m,np.uint8);cv2.drawContours(tmp,[max(contours,key=cv2.contourArea)],0,255,-1)
 return cv2.GaussianBlur(tmp.astype('float32')/255,(0,0),.75)
def photo27(onwhite):
 # This photograph has a different angle. Relight its own detail with the same metal curve used for photo 22.
 src27=np.array(Image.open(root/'necklace-27-r3.png').convert('RGBA'))
 sub=src27[1115:,:,:];A=sub[:,:,:3].astype('float32');alpha=sub[:,:,3]/255
 R,G,B=A.transpose(2,0,1);lum=A@np.array([.213,.715,.072],'float32')
 yy,xx=np.indices(R.shape)
 gold=component((R-B>26)&(G-B>6)&(yy>153)&(alpha>.7))
 def blur(v,s):return cv2.GaussianBlur(v,(0,0),s)
 L=np.log(np.maximum(.22*lum+.78*cv2.bilateralFilter(lum,9,8,4),2.2))
 def field(s):return blur(L*gold,s)/np.maximum(blur(gold,s),.0001)
 light,mid=field(18),field(4.1);level=.31*(light-4.65)+.51*(mid-light)+1.02*(L-mid)
 level-=.12*(field(2.5)-field(11));level+=.035
 pos=[-1.35,-.88,-.58,-.32,-.10,.12,.36,.62,.96,1.38]
 pal=np.array([[80,49,12],[126,85,19],[162,117,36],[191,148,55],[217,178,82],[235,203,113],[250,224,143],[255,239,171],[255,248,199],[255,253,220]])
 # Photo 27 has softer contrast than the close-up. Match its highlight and shadow distribution
 # to the approved foil at the same display scale, while retaining photo 27's real lighting pattern.
 levels=[0,.01,.03,.08,.18,.32,.5,.68,.82,.92,.97,.99,1.]
 refRGB=np.array(proof.resize((250,401),res),float)
 refmask=np.array(Image.open(ref/'gold.png').getchannel('A').resize((250,401),res))>245
 weights=np.array([.213,.715,.072])
 refq=np.quantile(refRGB[refmask]@weights,levels)
 oldq=np.quantile(level[gold>.96],levels)
 calibrated=np.interp(level,oldq,np.interp(refq,pal@weights,pos))
 level=.11*level+.89*calibrated
 metal=np.stack([np.interp(level,pos,pal[:,i]) for i in range(3)],2)
 cord=smooth((R-np.maximum(G,B)-9)/35)*(yy<163)
 case=(1-gold)*(1-cord)*alpha*(yy>128)
 back=blur(lum*case,5.5)/np.maximum(blur(case,5.5),.0001)
 diff=lum-back;ridge=lum-blur(lum,1.4)
 grey=np.clip(240+.10*(back-161)+1.85*np.minimum(diff,0)+.94*np.maximum(diff,0)+1.10*np.minimum(ridge,0),98,255)
 bead=(yy>41)&(yy<87)&(xx>104)&(xx<152)&(np.max(A,axis=2)<113)&(alpha>.5)
 bead=blur(bead.astype('float32'),.6)*(1-cord)
 shine=10+1.04*lum+34*np.exp(-.5*(((xx-126)/2.8)**2+((yy-59)/3.9)**2))
 k=A*np.array([1.24,1.12,1.15])+[7,3,3]
 mats=[(np.stack([grey+.9,grey+.3,grey-.4],2)*(1 if onwhite else .90),case*(.81 if onwhite else .29)),(metal*(1 if onwhite else .955),gold*alpha),(k,cord*alpha*.73),(np.stack([shine]*3,2),bead*alpha*.90)]
 out=Image.new('RGBA',(src27.shape[1],sub.shape[0])); 
 for colors,m in mats:out.alpha_composite(rgba(colors,m))
 tile=Image.new('RGBA',(src27.shape[1],src27.shape[0]));tile.alpha_composite(out,(0,1115))
 return tile
def place_within_layer(n,i,im,scale,angle):
 item=spec[str(n)][i];base=Image.open(item['file']).convert('RGBA')
 tile=im.resize((round(im.width*scale),round(im.height*scale)),res)
 if angle:tile=tile.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 assert base.size==(tile.width+48,tile.height+48),(i,base.size,tile.size)
 mask=base.getchannel('A')
 base.paste(tile,(24,24),tile.getchannel('A'));base.putalpha(mask)
 p=w/f'{n}-{i}.png';base.save(p);item['file']=str(p.absolute())
def local(n,i,im):
 layer=spec[str(n)][i];path=w/f'{n}-{i}.png';im.save(path);layer['file']=str(path.absolute())
def attach(n,canvas):
 bb=canvas.getbbox();p=w/f'scene{n}.png';canvas.crop(bb).save(p)
 spec[str(n)].insert(1,{'name':'吊坠材质 · 已确认实拍22精修','file':str(p.absolute()),'x':bb[0],'y':bb[1]})
p27=photo27(True)
for row,count in enumerate([12,11]):
 for i in range(count):
  angle=(16,-6)[row]+(-2,1,3,-2,2,1)[(i+row)%6]
  place_within_layer(1,1+i+row*12,p27,.229,angle)
place_within_layer(1,48,p27,.895,10)
p27scene=photo27(False);place_within_layer(3,2,p27scene,.88,-17);place_within_layer(4,1,p27scene,.635,70)
# Source 22 at its original working coordinates, shared by the size card and hand-held/neck shots.
def coord22(n):
 out=Image.new('RGBA',(1410,1880));out.alpha_composite(material22(n).resize((580,930),res),(420,752));return out
new22=coord22(2);place_within_layer(2,4,new22.crop((413,945,1003,1668)),.282,0)
# Recover the precise macro crop from the existing size card using photographed relief landmarks.
original=np.array(old.resize((580,930),res).convert('RGB'));oldtile=np.array(Image.open(spec['2'][12]['file']).convert('RGB'))
sift=cv2.SIFT_create();k1,d1=sift.detectAndCompute(cv2.cvtColor(original,cv2.COLOR_RGB2GRAY),None);k2,d2=sift.detectAndCompute(cv2.cvtColor(oldtile,cv2.COLOR_RGB2GRAY),None)
matches=[m for m,s in cv2.BFMatcher().knnMatch(d1,d2,k=2) if m.distance<.75*s.distance]
M,valid=cv2.estimateAffinePartial2D(np.array([k1[m.queryIdx].pt for m in matches]),np.array([k2[m.trainIdx].pt for m in matches]),method=cv2.RANSAC,ransacReprojThreshold=2)
assert valid.sum()>=10,(valid.sum(),M);print('macro match',valid.sum(),M)
tile=cv2.warpAffine(np.array(proof.resize((580,930),res)),M,(460,254),flags=cv2.INTER_LANCZOS4,borderValue=(255,255,255))
local(2,12,Image.fromarray(tile))
for n,top,width,angle in [(4,(494,184),125,21),(5,(517,729),83,-1),(6,None,79,-2),(7,(925,644),66,-2)]:
 cell=coord22(n).crop((419,450,995,1670))
 size=(79,166) if n==6 else (width,round(1220*width/576));cell=cell.resize(size,res)
 s=width/576;ang=math.radians(angle)
 px=(724-419)*s-cell.width/2;py=-cell.height/2+2*s
 dx=px*math.cos(ang)+py*math.sin(ang);dy=-px*math.sin(ang)+py*math.cos(ang)
 cell=cell.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 xy=(634,623) if n==6 else (round(top[0]-dx-cell.width/2),round(top[1]-dy-cell.height/2))
 c=Image.new('RGBA',(1024,1024));c.alpha_composite(cell,xy)
 if n==4:
  m=Image.new('L',c.size,255);ImageDraw.Draw(m).polygon([(480,415),(502,399),(538,381),(571,369),(607,351),(648,333),(689,313),(719,305),(756,356),(790,438),(784,500),(472,514)],fill=0)
  c.putalpha(Image.fromarray(np.uint8(np.array(c.getchannel('A'))*(np.array(m.filter(ImageFilter.GaussianBlur(.65)))/255))))
 attach(n,c.resize((1600,1600),res))
(w/'layers.json').write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8')

