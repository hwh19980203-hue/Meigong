from pathlib import Path
import numpy as np,cv2,json,hashlib
from PIL import Image as I,ImageOps as O,ImageFont as F,ImageDraw as D
out=Path(__file__).parent;w=Path("D:/黑伞美工");p=w/'tmp/gimp-1063-1066-r4';old=w/'tmp/gimp-dec04';font=F.truetype('C:/Windows/Fonts/msyh.ttc',18);offset=json.loads((p/'offsets.json').read_text());stats={}
rr=[('pink',1063,9,(216,207,376,391)),('favor',1066,1,(103,295,198,370)),('gifts',1066,9,(24,332,177,495))]
def tile(artifact,im,x,y,wh):
 im=O.contain(im,wh,I.Resampling.LANCZOS);artifact.paste(im,(x+(wh[0]-im.width)//2,y+(wh[1]-im.height)//2))
def orig(n,i):
 im=O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob(f'*-{i}.jpg')))).convert('RGB');return im.resize((1800,round(im.height*1800/im.width)),I.Resampling.LANCZOS)
for k,num,i,b in rr:
 raw=orig(num,i); box=tuple(v*3 for v in b);original=raw.crop(box);new=I.open(p/'assets'/(k+'.png'));prev=I.open(old/'assets'/(k+'.png'));dx,dy=offset[k];dx-=new.width-prev.width;dy-=new.height-prev.height 
 newcrop=new.crop((box[0]-dx,box[1]-dy,box[2]-dx,box[3]-dy));pre=prev.crop((box[0]-offset[k][0],box[1]-offset[k][1],box[2]-offset[k][0],box[3]-offset[k][1]))
 can=I.new('RGB',(1200,700),'#f3f0ed');d=D.Draw(can)
 for j,(title,im) in enumerate([('实拍',original),('前版深底',pre),('新版深底',newcrop),('新版白底',newcrop),('新版粉底',newcrop),('新版灰度蒙版',newcrop.getchannel('A').convert('RGB'))]):
  x=j%3*400;y=j//3*350;d.text((x+6,y+5),title,font=font,fill='#222222'); bg=['','#342f34','#342f34','white','#db8a95',''][j]
  if bg:
   plate=I.new('RGBA',im.size,bg);plate.alpha_composite(im);im=plate.convert('RGB')
  tile(can,im,x,y+32,(395,310))
 can.save(out/(k+'-母版多底对照.jpg'),quality=95)
 stats[k]={'sha256':hashlib.sha256((p/'assets'/(k+'.png')).read_bytes()).hexdigest(),'size':new.size,'alpha_samples':[(pt,new.getpixel((int(pt[0]*3-dx),int(pt[1]*3-dy)))[-1]) for pt in ([(153,337),(158,339),(166,337),(171,340),(150,344)] if k=='favor' else [(257,237),(259,240),(270,251)] if k=='pink' else [(89,470),(97,473),(58,424)])]}
for hue in ('red','pink'):
 n=I.open(p/'assets'/(hue+'rose.png'));o=I.open(old/'assets'/(hue+'rose.png'));can=I.new('RGB',(960,900),'#eedad5');d=D.Draw(can)
 for j,(im,bg,title) in enumerate([(o,'#732a3e','旧母版・深底'),(n,'#732a3e','新母版・深底'),(n,'#2f3038','新母版・深底细部'),(n,'#ffe9ef','新母版・粉底细部')]):
  if j>=2: im=im.crop((0,round(im.height*.08),round(im.width*.73),round(im.height*.37)))
  else:im=im.crop((0,0,im.width,round(im.height*.61)))
  comp=I.new('RGBA',im.size,bg);comp.alpha_composite(im);x=j%2*480;y=j//2*450;tile(can,comp.convert('RGB'),x,y+34,(480,412));d.text((x+5,y+4),title,font=font,fill='#301d28')
 can.save(out/(hue+'rose-花材多底.jpg'),quality=95)
stats['redrose']=hashlib.sha256((p/'assets/redrose.png').read_bytes()).hexdigest();(out/'母版采样.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8');print(json.dumps(stats,ensure_ascii=True))

