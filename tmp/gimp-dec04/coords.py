from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
p=Path(__file__).parent
for n in ['1063','1066']:
 for f in (Path('D:/黑伞美工知识库')/n/'实拍图').glob('*.jpg'):
  im=ImageOps.exif_transpose(Image.open(f)).convert('RGB');w,h=im.size;i=f.stem.split('-')[-1]
  im=im.resize((600,round(600*h/w))); d=ImageDraw.Draw(im,'RGBA')
  for x in range(0,600,50):
   d.line((x,0,x,im.height),fill=(30,130,225,70));d.text((x+2,4),str(x),fill='white',stroke_width=1,stroke_fill='black')
  for y in range(0,im.height,50):
   d.line((0,y,600,y),fill=(30,130,225,70));d.text((2,y+1),str(y),fill='white',stroke_width=1,stroke_fill='black')
  im.save(p/f'{n}-{i}.jpg')

