from pathlib import Path
from PIL import Image as I,ImageDraw as D
p=Path(__file__).parent
root=Path('D:/黑伞美工/output/GIMP-1063与1066')
for d in root.glob('*'):
 files=sorted(d.glob('*.jpg'));s=395
 if not files:continue
 out=I.new('RGB',(min(3,len(files))*s,((len(files)+2)//3)*(s+20)),'#f5f5f5');dr=D.Draw(out)
 for k,f in enumerate(files):
  im=I.open(f);im.thumbnail((s,s));x=k%3*s;y=k//3*(s+20);out.paste(im,(x,y));dr.text((x+3,y+s),d.name+' '+f.name[:2],fill='black')
 out.save(p/(d.name+'.jpg'),quality=91)
