from pathlib import Path
from zipfile import ZipFile,ZIP_DEFLATED
import hashlib
import runpy
from PIL import Image, ImageDraw, ImageFont

suite=runpy.run_path('tmp/1071-main/suite-r3.py')
source=suite['DRAFT']
assets=suite['ASSETS']
assets.mkdir(parents=True,exist_ok=True)
review=suite['WORK']
filenames=sorted(source.glob('*.jpg'))
assert len(filenames)==7
assert [p.stem[:2] for p in filenames]==[f'{i:02}' for i in range(1,8)]
expected_main='b7e521d125515b56218314c15fd1db4e37ca8f939b321cb2626f65236a3a2e9f'
assert hashlib.sha256(filenames[0].read_bytes()).hexdigest()==expected_main
for p in filenames:
    im=Image.open(p)
    assert im.size==(1600,1600) and im.mode=='RGB' and im.format=='JPEG' and im.info.get('icc_profile')
    im.verify()

labels=['\u9996\u56fe\uff08ST\uff09','\u5c3a\u5bf8\u4e0e\u6570\u91cf','\u684c\u9762\u5c55\u793a','\u6253\u5305\u7ec6\u8282','\u65b0\u5e74\u4f69\u6234','\u8d8a\u5357\u65b0\u5e74\u88c5\u9970','\u56e2\u5706\u9001\u793c']
montage=Image.new('RGB',(1792,1080),'#f6efe5')
draw=ImageDraw.Draw(montage)
font=Path('C:/Windows/Fonts/msyh.ttc')
font_bold=Path('C:/Windows/Fonts/msyhbd.ttc')
main_font=ImageFont.truetype(str(font_bold),46)
label_font=ImageFont.truetype(str(font),24)
tag_font=ImageFont.truetype(str(font_bold),23)
draw.text((45,34),'1071 \u7f8a\u5e74\u9879\u94fe',font=main_font,fill='#722722')
draw.text((1747,67),'\u4e03\u56fe\u5ba1\u9605\u7a3f R3',font=label_font,fill='#644137',anchor='ra')
draw.line((45,109,1747,109),fill='#c6a171',width=2)
for i,p in enumerate(filenames):
    x=45+(i%4)*429 if i<4 else 259+(i-4)*429
    y=135+(i//4)*461
    image=Image.open(p).resize((415,415),Image.Resampling.LANCZOS)
    montage.paste(image,(x,y))
    draw.text((x,y+438),f'{i+1:02d}',font=tag_font,fill='#722722',anchor='lm')
    draw.text((x+47,y+438),labels[i],font=label_font,fill='#4c352a',anchor='lm')
board = source.parent/'1071-\u4e03\u56fe\u603b\u89c8-R3.jpg'
zip_file=source.parent/'1071-\u7f8a\u5e74\u9879\u94fe-\u4e03\u56fe\u5ba1\u9605\u7a3f-R3.zip'
montage.save(board,quality=96,subsampling=0,icc_profile=suite['SRGB'])
with ZipFile(zip_file,'w',compression=ZIP_DEFLATED,compresslevel=6) as bundle:
    for p in filenames:bundle.write(p,p.name)
with ZipFile(zip_file) as bundle:
    assert len(bundle.namelist())==7 and bundle.testzip() is None
    for p in filenames:
        source_bytes=p.read_bytes(); digest=hashlib.sha256(source_bytes).hexdigest()
        assert bundle.read(p.name)==source_bytes
        dest=assets/f'1071-R3-{p.stem[:2]}.jpg'
        if dest.exists():
            assert dest.read_bytes()==source_bytes
        else:
            dest.write_bytes(source_bytes)
        print(p.name,digest)
print(board.absolute(),board.stat().st_size)
print(zip_file.absolute(),zip_file.stat().st_size)
