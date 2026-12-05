from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFilter as F
import numpy as np, cv2, json,shutil
p=Path(__file__).parent.resolve();old=p.parent/'gimp-dec04';a=p/'assets'
def src(n,i):
 im=O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob(f'*-{i}.jpg')))).convert('RGB');return im.resize((1800,round(im.height*1800/im.width)),I.Resampling.LANCZOS)
def locate(n,i,k):
 raw=src(n,i);master=I.open(old/'assets'/(k+'.png')).convert('RGBA');gray=lambda v:cv2.cvtColor(np.array(v.convert('RGB')),cv2.COLOR_RGB2GRAY)
 sf=cv2.SIFT_create(nfeatures=6000);kp1,des1=sf.detectAndCompute(gray(master),None);kp2,des2=sf.detectAndCompute(gray(raw),None);good=[z for z,t in cv2.BFMatcher().knnMatch(des1,des2,k=2) if z.distance<t.distance*.67]
 xy=np.array([np.array(kp2[z.trainIdx].pt)-kp1[z.queryIdx].pt for z in good]);t=np.rint(np.median(xy,axis=0)).astype(int);return list(map(int,t))
def run():
 for f in (old/'assets').glob('*.png'):shutil.copy2(f,a/f.name)
 offsets={k:locate(n,i,k) for n,i,k in [(1063,9,'pink'),(1063,5,'red'),(1066,1,'favor'),(1066,9,'gifts'),(1066,8,'be'),(1066,10,'heart'),(1066,3,'squad')]}
 (p/'offsets.json').write_text(json.dumps(offsets));print(offsets)
 for name,i,b in [('favgrid',1,(96,312,193,370)),('gifgrid',9,(14,350,165,495))]:
  raw=src(1066,i).crop(tuple(v*3 for v in b)).resize(((b[2]-b[0])*5,(b[3]-b[1])*5));d=D.Draw(raw,'RGBA')
  for x in range(((b[0]+4)//5)*5,b[2],5):
   xx=(x-b[0])*5;d.line((xx,0,xx,raw.height),fill=(255,83,50,80),width=1)
   if x%10==0:d.text((xx,1),str(x),fill='#ffffff',stroke_width=1,stroke_fill='black')
  for y in range(((b[1]+4)//5)*5,b[3],5):
   yy=(y-b[1])*5;d.line((0,yy,raw.width,yy),fill=(255,83,50,80),width=1)
   if y%10==0:d.text((1,yy),str(y),fill='#ffffff',stroke_width=1,stroke_fill='black')
  raw.save(p/(name+'.jpg'))
if __name__=='__main__':run()

