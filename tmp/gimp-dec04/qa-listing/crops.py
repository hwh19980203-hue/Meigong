from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
p=Path('output/GIMP-1063与1066');q=Path('tmp/gimp-dec04/qa-listing')
for no,cases in [('1063-detail',[('1063-red16','01',(30,140,840,376)),('1063-red16','01',(215,1110,675,1400)),('1063-red','03',(920,485,1330,760)),('1063-red','04',(355,680,663,844)),('1063-red','05',(850,455,1240,710))]),('1066-detail',[('1066','01',(70,400,870,800)),('1066','01',(60,735,859,1150)),('1066','03',(1030,600,1545,900)),('1066','04',(500,220,1080,850))])]:
 out=Image.new('RGB',(750,len(cases)*250),'#eee');d=ImageDraw.Draw(out)
 for j,(fo,n,box) in enumerate(cases):
  f=next((p/fo).glob(n+'*.jpg'),None)
  if f:
   im=Image.open(f).crop(box);im.thumbnail((740,219));out.paste(im,(2,j*250));d.text((2,j*250+220),fo+' '+n+' '+str(box),fill='black')
 out.save(q/(no+'.jpg'),quality=97)
