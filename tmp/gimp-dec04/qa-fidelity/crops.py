from PIL import Image as I,ImageDraw as D
from pathlib import Path
p=Path(__file__).parent
root=Path('D:/黑伞美工/output/GIMP-1063与1066')
prefs=[('1063-red16','01',(15,140,810,1405)),('1063-pink16','01',(30,135,835,1400)),('1063-red','04',(135,507,786,1439)),('1063-pink','04',(805,550,1505,1310)),('1066','01',(30,378,861,1146)),('1066','01',(817,936,1116,1317)),('1066','02',(791,1133,1467,1461)),('1066','06',(250,1320,1368,1512))]
out=I.new('RGB',(4*360,2*392),'#ebe6df');d=D.Draw(out)
for k,(dn,idx,box) in enumerate(prefs):
 im=I.open(next((root/dn).glob(idx+'*.jpg'))).crop(box);im.thumbnail((350,350));xx,yy=k%4*360,k//4*392
 out.paste(im,(xx,yy));d.text((xx+2,yy+360),dn+' '+idx,fill='black')
out.save(p/'compare-crops.jpg',quality=95)
