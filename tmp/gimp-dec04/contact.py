from PIL import Image as I,ImageOps as O,ImageDraw as D
from pathlib import Path
p=Path(__file__).parent
imgs=sorted((p/'assets').glob('*.png')); out=I.new('RGB',(900,((len(imgs)+3)//4)*255),'#ffebee');d=D.Draw(out)
for k,f in enumerate(imgs):
 im=I.open(f).convert('RGBA');im.thumbnail((214,219));x=k%4*225;y=k//4*255;out.paste(im,(x+(225-im.width)//2,y),im);d.text((x+8,y+224),f.stem,fill='#771d38')
out.save(p/'masters.jpg')

