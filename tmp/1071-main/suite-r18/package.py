from pathlib import Path
from zipfile import ZipFile
from hashlib import sha256
from shutil import copyfile
from PIL import Image,ImageDraw,ImageFont
job=Path('output/amazon-image-jobs/1071-24套2027羊年项链')
dest=job/'R18-七图审阅';dest.mkdir(exist_ok=True)
a=Path('raw/assets/generated/1071')
names=[p.name for p in sorted((job/'七图按开发文档修订-R12').glob('*.jpg'))]
src=[a/'suite-r18'/f'1071-R18-{i:02d}.jpg' if i!=6 else a/'suite-r17'/'1071-06-R17.jpg' for i in range(1,8)]
board=Image.new('RGB',(1500,876),'#fbf9f5')
d=ImageDraw.Draw(board);font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24);title=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',34)
d.text((31,18),'1071  羊年项链与礼袋',font=title,fill='#52231d')
short=['首图','尺寸与数量','桌面展示','新年装袋','新年佩戴','佩戴与礼袋','团圆送礼']
zip_path=job/'1071-R18-七张原图.zip'; out=job/'1071-R18-七图总览.jpg'
with ZipFile(zip_path,'w') as z:
 for i,(p,name,label) in enumerate(zip(src,names,short)):
  target=dest/name;copyfile(p,target);z.write(target,name)
  with Image.open(target) as im:
   assert im.format=='JPEG' and im.size==(1600,1600) and im.info.get('icc_profile')
   if i>=3:assert b'contains-synthetic-performer' in im.info['xmp']
   x=32+(i%4)*363+(181 if i>3 else 0);y=83+392*(i//4)
   board.paste(im.resize((347,347),Image.Resampling.LANCZOS),(x,y));d.text((x,y+351),f'{i+1:02d}  {label}',font=font,fill='#5f4334')
with ZipFile(zip_path) as z:
 assert z.testzip() is None and z.namelist()==names and all(sha256(z.read(n)).digest()==sha256(p.read_bytes()).digest() for n,p in zip(names,src))
board.save(out,quality=96,subsampling=0)
copyfile(out,a/'suite-r18'/'1071-R18-overview.jpg')
