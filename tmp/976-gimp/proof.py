from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
p=Path('output/GIMP重制-1057与976/976'); sheet=Image.new('RGB',(1408,735),'#e8e1d8')
for i,path in enumerate(sorted(p.glob('*.jpg'))):
 im=Image.open(path);print(path.name,im.size,im.mode,bool(im.info.get('icc_profile')))
 if not i:
  a=np.asarray(im);Y,X=np.where(a.min(2)<230);print('non-white bbox',X.min(),Y.min(),X.max(),Y.max(),[a[y,x].tolist() for x,y in [(0,0),(1599,0),(0,1599),(1599,1599)]])
 x=(i%4)*352;y=(i//4)*368;im.thumbnail((350,350));sheet.paste(im,(x,y));ImageDraw.Draw(sheet).text((x+5,y+351),str(i+1).zfill(2),fill='black')
sheet.save('tmp/976-gimp/GIMP-final.jpg')
