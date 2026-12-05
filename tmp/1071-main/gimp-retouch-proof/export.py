from PIL import Image, ImageDraw, ImageFont
from pathlib import Path
w=Path('tmp/1071-main/gimp-retouch-proof');dest=Path('output/amazon-image-jobs/1071-24套2027羊年项链/吊坠材质精修样')
render=Image.open(w/'gimp-export.png');profile=render.info.get('icc_profile') or Image.open(dest/'1071-吊坠材质精修样.jpg').info['icc_profile']
render.convert('RGB').save(dest/'1071-吊坠材质精修样.jpg',quality=97,subsampling=0,icc_profile=profile)
subject=Image.open(w/'base.png');orig=Image.new('RGBA',subject.size,'white');orig.alpha_composite(subject)
board=Image.new('RGB',(1180,958),'white');d=ImageDraw.Draw(board)
title=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',29);small=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
for j,(im,caption) in enumerate([(orig,'实拍原色'),(render,'分区精修')]):
 x=25+j*590;board.paste(im.convert('RGB').resize((535,858),Image.Resampling.LANCZOS),(x,0));d.text((x+268,877),caption,fill='#322b28',font=title,anchor='mt')
d.text((590,927),'1071 羊年吊坠   ·   同一张实拍 / 同一倍率',font=small,fill='#675f59',anchor='mt')
board.save(dest/'1071-实拍与精修对照.jpg',quality=96,subsampling=0,icc_profile=profile)

