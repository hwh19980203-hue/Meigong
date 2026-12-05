from pathlib import Path
from hashlib import sha256
from shutil import copyfile
from PIL import Image,ImageDraw,ImageFont
import numpy as np

root=Path('tmp/1071-main')
source=root/'suite-r12.py'
code=source.read_text(encoding='utf-8-sig')
prev="necklace(a,(740,371),(862,351),(809,552),.145,0,4.85)"
new="necklace(a,(736,367),(851,350),(775,532),.145,0,4.85)"
assert code.count(prev)==1
scene={'__name__':'scene_r13'}
exec(compile(code.replace(prev,new),str(source),'exec'),scene)
job=scene['job']
older=scene['draft']/scene['names'][5]
work=root/'suite-r13'
work.mkdir(exist_ok=True)
scene['draft']=work
scene['decorating']()
after=work/scene['names'][5]
res=Image.Resampling.LANCZOS
a=np.asarray(Image.open(older))
b=np.asarray(Image.open(after))
assert a.shape==b.shape==(1600,1600,3)
with Image.open(after) as image:
    assert image.info.get('icc_profile') and b'contains-synthetic-performer' in image.info['xmp']
delta=np.max(np.abs(a.astype(np.int16)-b.astype(np.int16)),axis=2)
ys,xs=np.where(delta>4)
bounds=(int(xs.min()),int(ys.min()),int(xs.max()),int(ys.max()))
assert bounds[0]>1100 and bounds[1]>510 and bounds[2]<1380 and bounds[3]<1090,bounds
newloc=job/'06-\u573a\u666f\u56fe2-\u8d8a\u5357\u65b0\u5e74\u88c5\u9970-R13-\u80f8\u53e3\u5c45\u4e2d.jpg'
copyfile(after,newloc)
preview=Image.open(after).resize((820,820),res)
preview.save(work/'06-preview.jpg',quality=95,subsampling=0,icc_profile=scene['srgb'])
raw=Path('raw/assets/generated/1071/suite-r13')
raw.mkdir(parents=True,exist_ok=True)
asset=raw/'1071-R13-06.jpg'
if asset.exists(): assert asset.read_bytes()==newloc.read_bytes()
else:copyfile(newloc,asset)
print(bounds,sha256(newloc.read_bytes()).hexdigest())

board=Image.new('RGB',(950,710),'#f6efe5')
draw=ImageDraw.Draw(board)
font='C:/Windows/Fonts/msyhbd.ttc'
draw.text((22,14),'1071  06 \u80f8\u524d\u540a\u5760\u4f4d\u7f6e',font=ImageFont.truetype(font,32),fill='#722722')
labels=('R12 \u539f\u4f4d\u7f6e','R13 \u80f8\u53e3\u5c45\u4e2d')
for i,p in enumerate((older,newloc)):
    x=22+466*i
    draw.text((x,65),labels[i],font=ImageFont.truetype(font,23),fill='#722722')
    im=Image.open(p).crop((862,448,1534,1352)).resize((440,590),res)
    board.paste(im,(x,106))
compare=job/'1071-06-\u80f8\u53e3\u5c45\u4e2d\u5bf9\u7167-R13.jpg'
board.save(compare,quality=96,subsampling=0,icc_profile=scene['srgb'])
