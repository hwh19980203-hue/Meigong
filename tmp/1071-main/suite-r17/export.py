from pathlib import Path
from PIL import Image,ImageFont,ImageDraw,ImageOps
import runpy
from shutil import copyfile
p=Path('tmp/1071-main'); w=p/'suite-r17'; job=Path('output/amazon-image-jobs/1071-24套2027羊年项链')
asset=Path('raw/assets/generated/1071/suite-r17');asset.mkdir(exist_ok=True)
im=Image.open(w/'review.png')
r8=runpy.run_path(str(p/'suite-r8.py'))
profile=Image.open(next(job.glob('01-*R10-*.jpg'))).info['icc_profile']
target=asset/'1071-06-R17.jpg'
im.resize((1600,1600),Image.Resampling.LANCZOS).save(target,quality=96,subsampling=0,icc_profile=profile)
r8['tag_person'](target)
copyfile(target,job/'06-越南新年佩戴展示-R17-实物款.jpg')
with Image.open(target) as check:
 assert check.size==(1600,1600) and check.info.get('icc_profile') and b'contains-synthetic-performer' in check.info['xmp']
sheet=Image.new('RGB',(1080,564),'#faf6f0'); d=ImageDraw.Draw(sheet)
f=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',25)
for x,txt in [(20,'1071 实拍'),(547,'第 06 张 · 佩戴细节')]: d.text((x,15),txt,font=f,fill='#42322b')
ref=Image.open(p/'r15-real-reference.jpg')
for src,box in [(ref.crop((90,8,474,877)),(20,55,212,545)),(ref.crop((553,120,1229,810)),(216,55,518,545)),(im.crop((254,510,723,916)),(544,55,1061,545))]:
 pic=ImageOps.contain(src,(box[2]-box[0],box[3]-box[1]),Image.Resampling.LANCZOS)
 sheet.paste(pic,((box[0]+box[2]-pic.width)//2,(box[1]+box[3]-pic.height)//2))
sheet.save(job/'1071-06-R17-实拍款式对照.jpg',quality=96,icc_profile=profile)
