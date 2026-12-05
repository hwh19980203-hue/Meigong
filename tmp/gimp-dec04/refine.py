from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFilter as F
import numpy as np, cv2
p=Path(__file__).parent.resolve();a=p/'assets'
def original(n,i):
 im=O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob('*-'+str(i)+'.jpg')))).convert('RGB');return im.resize((1800,round(im.height/im.width*1800)),I.Resampling.LANCZOS)
def polygon(size,s):
 m=I.new('L',size);d=D.Draw(m);d.polygon([(round(float(t.split(',')[0])*3),round(float(t.split(',')[1])*3)) for t in s.split()],fill=255);return np.asarray(m.filter(F.GaussianBlur(.85))).astype('float32')/255
# Trace the long curves from the actual maximum chroma edge, then trim contamination.
for name,i,outline in [('red',5,'154,218 188,213 217,210 267,207 313,207 371,209 416,214 450,219 407,406 399,484 398,529 410,580 412,614 410,632 402,643 369,643 361,633 357,644 337,652 315,660 300,666 286,663 269,660 255,652 243,642 238,615 231,625 215,633 198,626 185,620 179,604 177,589 181,573 192,547 191,512 189,487 187,433 188,377 190,356'),
 ('pink',9,'181,211 204,205 243,200 283,197 328,197 368,199 407,204 466,218 406,448 404,511 409,589 411,632 407,643 383,650 372,648 363,627 357,653 332,663 313,672 293,678 282,675 268,661 252,647 244,608 235,626 227,634 207,630 190,625 184,611 180,582 176,533 175,506 181,468 184,445 185,404 188,371 196,323')]:
 im=original(1063,i);v=np.asarray(im).astype('float32');r,g,b=v.transpose(2,0,1);Y,X=np.indices(r.shape)/3
 paper=np.clip((np.minimum(r-b,(g-b)*2)-17)/18,0,1)
 if name=='red':silk=np.clip((r-g-42)/26,0,1)
 else:silk=np.clip(((r-g)*.68+(b-g)*.32-6)/7,0,1)
 al=np.maximum(paper,silk)*polygon(im.size,outline)
 # Edge-aware foreground extraction removes pink reflected light on the studio floor.
 mask=np.uint8(np.where(al>.87,cv2.GC_PR_FGD,cv2.GC_PR_BGD));mask[al<.08]=cv2.GC_BGD;mask[(paper>.995)&(Y>225)&(Y<650)&(X>252)&(X<349)]=cv2.GC_FGD
 cv2.grabCut(np.uint8(v[:,:,::-1]).copy(),mask,None,None if False else np.zeros((1,65),float),np.zeros((1,65),float),2,cv2.GC_INIT_WITH_MASK)
 chosen=np.uint8((mask==cv2.GC_FGD)|(mask==cv2.GC_PR_FGD))*255
 al=np.minimum(al,cv2.GaussianBlur(chosen,(5,5),.8)/255)
 v=255*(1-(1-v/255)**1.10);out=I.fromarray(np.uint8(v)).convert('RGBA');out.putalpha(I.fromarray(np.uint8(255*al)));out.crop(out.getbbox()).save(a/(name+'.png'))
for name in ('flatred','flatpink'):
 im=I.open(a/(name+'.png'));v=np.array(im);rr=v[:,:,:3].astype('float32')
 # Locally match paper exposure between the tabletop and standing studio setups.
 r,g,b=rr.transpose(2,0,1);strength=np.clip((g-b-5)/19,0,1)*np.clip((62-(r-g))/30,0,1)
 lit=255*(rr/255)**.61;v[:,:,:3]=np.uint8(rr*(1-strength[:,:,None])+lit*strength[:,:,None]);I.fromarray(v).save(a/(name+'.png'))

