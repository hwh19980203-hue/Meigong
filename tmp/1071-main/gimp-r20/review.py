from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np,json
root=Path('output/amazon-image-jobs/1071-24套2027羊年项链');before=root/'R19-GIMP七图审阅';after=root/'R20-吊坠材质精修七图';w=Path('tmp/1071-main/gimp-r20')
items=[(1,(1250,1140,1515,1457),'01 首图 · 主吊坠'),(2,(77,1173,537,1427),'02 浮雕特写'),(3,(356,1120,620,1415),'03 灰木桌面'),(4,(734,319,1005,653),'04 装袋'),(4,(864,1414,1107,1585),'04 桌面项链'),(5,(757,1128,868,1392),'05 白衣佩戴'),(6,(984,973,1139,1243),'06 红衣佩戴'),(7,(1374,1000,1498,1235),'07 团圆佩戴')]
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',19)
for j in range(2):
 b=Image.new('RGB',(960,545),'#f5f1e9');d=ImageDraw.Draw(b)
 for i,(n,box,t) in enumerate(items[4*j:4*j+4]):
  d.text((i*240+6,6),t,font=font,fill='#332222')
  for k,folder in enumerate((before,after)):
   f=next(folder.glob('%02d-*jpg'%n));im=Image.open(f).crop(box);im.thumbnail((227,220),Image.Resampling.LANCZOS)
   x=240*i+(240-im.width)//2;y=50+k*250;b.paste(im,(x,y));d.text((240*i+7,28+k*250),['R19','R20'][k],font=font,fill='#5c4844')
 b.save(w/('check%d.jpg'%j),quality=97)

