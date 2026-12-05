from setup import *
from PIL import ImageFont as FF
import sys
m=json.loads((p/'manifest.json').read_text(encoding='utf8'))
for k in sys.argv[1:]:
 im=I.new('RGBA',(1600,1600),'white')
 for l in m[k]['layers']:
  if l.get('file'):
   ob=I.open(l['file']).convert('RGBA');im.alpha_composite(ob,(l['x'],l['y']))
  else:
   fonts={'Calibri Regular':'calibri.ttf','Calibri Bold':'calibrib.ttf','Georgia Regular':'georgia.ttf','Segoe Script Regular':'segoesc.ttf'}
   ft=FF.truetype('C:/Windows/Fonts/'+fonts.get(l['font'],'calibri.ttf'),l['size']);d=D.Draw(im);x=l['x']-d.textlength(l['text'],font=ft)/2 if l['align']=='center' else l['x'];d.text((round(x),l['y']),l['text'],font=ft,fill=l['color'])
 im.convert('RGB').resize((640,640),I.Resampling.LANCZOS).save(p/(k+'.jpg'),quality=95)

