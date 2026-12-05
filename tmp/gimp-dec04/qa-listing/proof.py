from pathlib import Path
from PIL import Image,ImageDraw,ImageCms
from hashlib import sha256
import json, numpy as np
p=Path('output/GIMP-1063与1066');q=Path('tmp/gimp-dec04/qa-listing');summ=[]
for folder in sorted(p.iterdir()):
 files=sorted(folder.glob('*.jpg'));out=Image.new('RGB',(350*min(max(1,len(files)),3),375*((len(files)+2)//3 or 1)),'#ddd');d=ImageDraw.Draw(out)
 for i,f in enumerate(files):
  try:
   im=Image.open(f);im.load();rgb=np.array(im.convert('RGB')); m=rgb.min(2)<242;y,x=np.where(m);bbox=(x.min(),y.min(),x.max(),y.max()); digs=sha256(f.read_bytes()).hexdigest();summ.append([folder.name,f.name,im.size,im.format,len(im.info.get('icc_profile',b'')),[tuple(rgb[h,w].tolist()) for h,w in [(0,0),(0,-1),(-1,0),(-1,-1)]],list(map(int,bbox)),digs])
   small=im.resize((350,350),Image.Resampling.LANCZOS);X=(i%3)*350;Y=(i//3)*375;out.paste(small,(X,Y));d.text((X+5,Y+352),folder.name+' '+f.name[0:2],fill='black')
  except Exception as ex: print(ex)
 out.save(q/(folder.name+'.jpg'),quality=94)
(q/'tech.json').write_text(json.dumps(summ,ensure_ascii=False),encoding='utf8')
print(len(summ))
