from pathlib import Path
from PIL import Image,ImageDraw
import numpy as np
p=Path('tmp/gimp-dec04');a=p/'assets';can=Image.new('RGB',(1130,810),'#ececec');d=ImageDraw.Draw(can)
for j,k in enumerate(['pink','red','heart','squad','be','rainbow']):
 im=Image.open(a/(k+'.png')).convert('RGBA');im.thumbnail((177,310))
 for i,b in enumerate(['#ffffff','#2f3037']):
  m=Image.new('RGBA',(181,330),b);m.alpha_composite(im,(int((181-im.width)/2),2));x=(j%3)*375+i*182;y=(j//3)*400;can.paste(m,(x,y));d.text((x,y+335),k,fill='black')
can.save(p/'qa-listing/bothbackgrounds.jpg',quality=95)
