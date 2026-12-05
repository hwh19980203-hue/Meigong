from pathlib import Path
from PIL import Image as I, ImageDraw as D,ImageFont as FF, ImageOps as O,ImageFilter as F
import numpy as np,json
p=Path(__file__).parent.resolve();m=json.loads((p/'manifest.json').read_text(encoding='utf8'));ls=m['1066-02']['layers']
plate=I.open(ls[1]['file']).convert('RGB')
wall=plate.crop((0,0,1600,1042)); surf=I.open(next(Path('D:/黑伞美工/raw/assets/generated/1063-1066-GIMP/环境').glob('*闺蜜节环境*'))).convert('RGB');surf=surf.crop((34,1774,986,2030)).resize((1600,574),I.Resampling.LANCZOS)
bg=I.new('RGB',(1600,1600));bg.paste(wall,(0,0));bg.paste(surf,(0,1026))
mask=I.new('L',(1600,1600));d=D.Draw(mask);d.rectangle((0,1013,1599,1043),fill=255);bg=I.composite(bg.filter(F.GaussianBlur(7)),bg,mask.filter(F.GaussianBlur(6)));bg.save(p/'card-room.png')
ls[1]['file']=str(p/'card-room.png');ls[3]['y']+=88;ls[4]['y']+=88
card=I.new('RGBA',(299,482));d=D.Draw(card);d.rounded_rectangle((2,2,296,478),radius=6,fill='#fff0df',outline='#c09588',width=4);d.rounded_rectangle((12,13,285,469),radius=5,outline='#d8a8a1',width=2);d.text((55,24),'For you',font=FF.truetype('C:/Windows/Fonts/segoesc.ttf',48),fill='#8c3859')
card.rotate(-8,resample=I.Resampling.BICUBIC,expand=True).save(p/'card-prop.png');ls[2].update(file=str(p/'card-prop.png'),x=561,y=331)
ls[-1]['text']='Styling idea  /  Greeting card not included'
(p/'manifest.json').write_text(json.dumps(m,ensure_ascii=False),encoding='utf8')

