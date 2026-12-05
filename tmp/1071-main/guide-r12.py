from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
p=Path('raw/assets/generated/1071/suite-r12'); w=Path('tmp/1071-main/suite-r12');w.mkdir(exist_ok=True)
font=ImageFont.truetype('C:/Windows/Fonts/arial.ttf',13)
for n in range(3,8):
 a=next(p.glob(f'*-{n:02d}-bg.*'),None)
 if not a: continue
 im=Image.open(a).convert('RGB'); im.thumbnail((768,768));d=ImageDraw.Draw(im)
 for i in range(100,1024,50):
  k=round(i*im.width/1024);d.line((k,0,k,im.height),fill='#568e91',width=1);d.line((0,k,im.width,k),fill='#568e91',width=1)
  d.text((k+2,7),str(i),font=font,fill='white',stroke_width=1,stroke_fill='#305e65');d.text((6,k+2),str(i),font=font,fill='white',stroke_width=1,stroke_fill='#305e65')
 im.save(w/f'{n:02d}-grid.jpg',quality=92)
