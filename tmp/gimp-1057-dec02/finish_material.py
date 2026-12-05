from pathlib import Path
from PIL import Image as I,ImageDraw as D,ImageOps as O,ImageFilter as F
import numpy as np,cv2
a=Path('tmp/gimp-1057-dec02/assets')
def load(s):return I.open(a/(s+'.png')).convert('RGBA')
def save(im,n):im.save(a/(n+'.png'))
src=I.open(next(Path('output/1057-main-review/feishu').glob('*HqIub*'))).convert('RGB')
for i,box in [(4,(7,446,281,826)),(0,(284,445,558,826)),(2,(563,444,845,826))]:
 p=src.crop(box);rgb=np.asarray(p);h,w=rgb.shape[:2];hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV);mask=np.uint8((hsv[:,:,1]>31)|(rgb.mean(2)<175))*255
 m=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8))
 contours=cv2.findContours(m,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0];m[:]=0;cv2.drawContours(m,[max(contours,key=cv2.contourArea)],-1,255,-1)
 alpha=I.fromarray(m).filter(F.GaussianBlur(.48));p.putalpha(alpha);p=p.crop(p.getbbox());save(p,'cup%d'%i)
# Specular film crosses the cup rather than ending at the bow.
for i in range(6):
 im=load('giftclean');w,h=im.size;g=I.new('RGBA',im.size)
 head=im.crop((0,0,w,round(h*.477)));g.alpha_composite(head)
 shape=I.new('RGBA',(w,h));d=D.Draw(shape)
 outline=[(.48,.37),(.31,.49),(.12,.65),(.045,.935),(.18,.966),(.74,.979),(.967,.944),(.923,.73),(.83,.58),(.55,.38)]
 def conv(pts):return [(round(x*w),round(y*h)) for x,y in pts]
 d.polygon(conv(outline),fill=(248,247,245,25));d.line(conv(outline+[outline[0]]),fill=(192,191,185,84),width=2)
 g.alpha_composite(shape)
 cup=load('cup%d'%i);piece=O.contain(cup,(round(w*.81),round(h*.56)),I.Resampling.LANCZOS);g.alpha_composite(piece,((w-piece.width)//2,round(h*.953)-piece.height))
 pane=I.new('RGBA',g.size);d=D.Draw(pane)
 for pts,t in [([(.493,.378),(.234,.593),(.177,.83),(.099,.94),(.166,.732)],(255,255,255,90)),([(.544,.388),(.756,.505),(.865,.682),(.882,.905),(.852,.780)],(255,255,255,83)),([(.51,.409),(.390,.606),(.346,.70),(.351,.61)],(255,255,255,62)),([(.946,.942),(.724,.895),(.861,.959)],(255,255,255,85)),([(.053,.942),(.328,.966),(.165,.942)],(236,237,241,105))]:d.polygon(conv(pts),fill=t)
 g.alpha_composite(pane.filter(F.GaussianBlur(1)));save(g,'packed%d'%i)
red=load('cup4');w,h=red.size
im=I.new('RGBA',(480,355));d=D.Draw(im);d.ellipse((17,16,461,143),fill='#b8625c',outline='#9b383b',width=4);d.ellipse((24,24,453,127),fill='#fbede2')
band=red.crop((0,round(h*.61),w,h)).resize((470,255),I.Resampling.LANCZOS)
arr=np.array(band);yy,xx=np.indices(arr.shape[:2]);x=xx/469
edge=25+30*(1-(2*x-1)**2)+5*np.cos(2*np.pi*x*13)
arr[:,:,3][yy<edge]=0
im.alpha_composite(I.fromarray(arr),(5,73));d=D.Draw(im)
# Glints on a transparent strip show the join while leaving the print visible.
t=I.new('RGBA',im.size);dd=D.Draw(t);dd.polygon([(298,91),(339,86),(354,246),(314,252)],fill=(249,242,222,47),outline=(255,240,219,162),width=2);im.alpha_composite(t);save(im.crop(im.getbbox()),'sleeve')
# Rounded roll base with the actual burgundy pom-poms from the purchasing attachment.
q=red.crop((0,0,w,round(h*.582)));arr=np.array(q);yy,xx=np.indices(arr.shape[:2]);mid=arr.shape[1]/2
edge=arr.shape[0]*(.83+.165*np.sqrt(np.clip(1-((xx-mid)/mid)**2,0,1)))
arr[:,:,3][yy>edge]=0;save(I.fromarray(arr),'roll')
