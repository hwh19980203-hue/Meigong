from pathlib import Path
from hashlib import sha256
import json, struct, shutil
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageCms,ImageDraw,ImageFont
import numpy as np
w=Path('tmp/1071-main/gimp-r20');job=Path('output/amazon-image-jobs/1071-24套2027羊年项链');dest=job/'R20-吊坠材质精修七图'
previous=sorted((job/'R18-七图审阅').glob('*.jpg'))
preview=Image.new('RGB',(1484,826),'#f5f1e9');d=ImageDraw.Draw(preview)
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',22)
heading=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',29)
d.text((27,8),'1071  羊年项链与礼袋     /     GIMP R20',font=heading,fill='#59261f')
labels=['首图 · 待补整卖包装','尺寸与数量','桌面展示','装袋细节','白衣佩戴','红衣佩戴','团圆送礼']
records=[]
for i,old in enumerate(previous):
 p=w/'render'/old.name; data=p.read_bytes()
 if i>=3:
  # Carry forward the source's synthetic performer keyword, without recompressing GIMP pixels.
  rawx=Image.open(old).info['xmp'];payload=b'http://ns.adobe.com/xap/1.0/\0'+rawx
  if b'contains-synthetic-performer' not in data:
   data=data[:2]+b'\xff\xe1'+struct.pack('>H',len(payload)+2)+payload+data[2:]
 out=dest/old.name;out.write_bytes(data)
 with Image.open(out) as im:
  assert im.format=='JPEG' and im.size==(1600,1600) and im.mode=='RGB'
  assert im.info['icc_profile'];assert i<3 or b'contains-synthetic-performer' in im.info['xmp']
  if i==0:
   rgb=np.array(im);assert all(p.min()==255 for p in (rgb[:20],rgb[-20:],rgb[:,:20],rgb[:,-20:]))
  pos=(25+(i%4)*363+(181 if i>3 else 0),52+(i//4)*382);preview.paste(im.resize((347,347),Image.Resampling.LANCZOS),pos);d.text((pos[0],pos[1]+348),f'{i+1:02d}  '+labels[i],font=font,fill='#4b302c')
 records.append({'name':out.name,'sha256':sha256(data).hexdigest()})
preview.save(dest/'1071-R20-七图总览.jpg',quality=95,subsampling=0)
with ZipFile(dest/'1071-R20-七张原图.zip','w',ZIP_DEFLATED) as z:
 for rec in records:z.write(dest/rec['name'],rec['name'])
with ZipFile(dest/'1071-R20-七张原图.zip') as z:
 assert z.testzip() is None and len(z.namelist())==7
 assert all(sha256(z.read(rec['name'])).hexdigest()==rec['sha256'] for rec in records)
(w/'checks.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf-8')

