from pathlib import Path
from PIL import Image as I,ImageDraw as D,ImageFont as F
p=Path(__file__).parent.resolve(); out=p.parents[1]/'output/GIMP-1063与1066'
def proof(name,files):
 files=[f for f in files if f.exists()];w=350;can=I.new('RGB',(w*min(4,len(files)),(w+32)*((len(files)+3)//4)),'#eceae8');d=D.Draw(can)
 for i,f in enumerate(files):
  try:im=I.open(f).convert('RGB').resize((w,w),I.Resampling.LANCZOS)
  except:continue
  x=i%4*w;y=i//4*(w+32);can.paste(im,(x,y));d.text((x+8,y+w+5),f.parent.name+' / '+f.name[:2],fill='#523b41')
 can.save(p/(name+'.jpg'),quality=93)
for k in ('red','pink'):
 ff=[]
 for variant in (k+'16',k+'32',k):ff+=sorted((out/('1063-'+variant)).glob('*.jpg'))
 if ff:proof(k+'-proof',ff)
ff=sorted((out/'1066').glob('*.jpg'))
if ff:proof('1066-proof',ff)

