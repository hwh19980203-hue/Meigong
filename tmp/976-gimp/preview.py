from pathlib import Path
from PIL import Image,ImageDraw
w=Path('tmp/976-gimp'); pths=sorted(w.glob('??/preview.jpg')); out=Image.new('RGB',(4*360,2*380),'#ded9d2')
for i,p in enumerate(pths):
 im=Image.open(p);im.thumbnail((350,350));x=i%4*360;y=i//4*380;out.paste(im,(x,y));ImageDraw.Draw(out).text((x,y+351),p.parent.name,fill='black')
out.save(w/'all.jpg')
