from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile,ZIP_DEFLATED
from PIL import Image,ImageDraw,ImageFont
import runpy

suite=runpy.run_path('tmp/1071-main/suite-r12.py')
job,draft,src,names,work,assets,srgb=[suite[k] for k in ('job','draft','src','names','work','assets','srgb')]
files=sorted(draft.glob('*.jpg'))
assert [p.name for p in files]==names
fonts=Path('C:/Windows/Fonts')
font=fonts/'msyh.ttc'
bold=fonts/'msyhbd.ttc'
board=Image.new('RGB',(1496,886),'#f6efe5')
d=ImageDraw.Draw(board)
d.text((34,23),'1071 \u7f8a\u5e74\u9879\u94fe',font=ImageFont.truetype(str(bold),41),fill='#722722')
d.text((1462,53),'R12 \u6309\u5f00\u53d1\u6587\u6863\u4fee\u8ba2',font=ImageFont.truetype(str(font),24),fill='#67463c',anchor='ra')
d.line((34,83,1462,83),fill='#c6a171',width=2)
labels=['\u9996\u56fe\uff08ST\uff09','\u5c3a\u5bf8\u4e0e\u6570\u91cf','\u65b0\u5e74\u684c\u9762','\u6253\u5305\u7ec6\u8282','\u65b0\u5e74\u4f69\u6234','\u65b0\u5e74\u88c5\u9970','\u56e2\u5706\u9001\u793c']
res=Image.Resampling.LANCZOS
package=job/'1071-\u5f00\u53d1\u6587\u6863\u573a\u666f\u4fee\u8ba2-R12.zip'
overview=job/'1071-\u4e03\u56fe\u573a\u666f\u4fee\u8ba2\u603b\u89c8-R12.jpg'
proof=[]
with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=6) as bundle:
    for i,(p,label) in enumerate(zip(files,labels)):
        data=p.read_bytes()
        assert (data==(src/p.name).read_bytes())==(i<2)
        with Image.open(p) as photo:
            assert photo.format=='JPEG' and photo.mode=='RGB' and photo.size==(1600,1600) and photo.info.get('icc_profile')
            if i>=3:
                suite['r8']['tag_person'](p)
                assert b'contains-synthetic-performer' in photo.info['xmp']
            else:
                assert b'contains-synthetic-performer' not in photo.info.get('xmp',b'')
            tile=photo.resize((346,346),res)
        x=34+(i%4)*360+(180 if i>=4 else 0)
        y=105+(i//4)*386
        board.paste(tile,(x,y))
        d.text((x,y+350),f'{i+1:02}',font=ImageFont.truetype(str(bold),23),fill='#722722')
        d.text((x+43,y+350),label,font=ImageFont.truetype(str(font),23),fill='#4c352a')
        bundle.write(p,p.name)
        skill_out=assets/(f'1071-R12-{i+1:02}.jpg' if i!=4 else '1071-R12-05-contact.jpg')
        if skill_out.exists(): assert skill_out.read_bytes()==data
        else: copyfile(p,skill_out)
        proof.append(f'{sha256(data).hexdigest()}  {p.name}')
with ZipFile(package) as bundle:
    assert bundle.namelist()==names and bundle.testzip() is None
    for p in files: assert bundle.read(p.name)==p.read_bytes()
board.save(overview,quality=96,subsampling=0,icc_profile=srgb)
copyfile(overview,assets/'1071-R12-overview.jpg')
(work/'sha256.txt').write_text('\n'.join(proof)+'\n',encoding='utf-8')
print(f'Exported and verified {len(files)} JPEGs in document order, {package.stat().st_size} zip bytes.')
