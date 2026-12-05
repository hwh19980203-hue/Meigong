from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile,ZIP_DEFLATED
import sys
import runpy

from PIL import Image

suite=runpy.run_path('tmp/1071-main/suite-r11.py')
job,draft,names,hero,work=[suite[k] for k in ('job','draft','names','hero','work')]
files=sorted(draft.glob('*.jpg'))
assert [p.name for p in files]==names
assert files[0].read_bytes()==hero.read_bytes()
archive=suite['Path']('raw/assets/generated/1071/suite-r11')
archive.mkdir(parents=True,exist_ok=True)
package=job/'1071-\u4e03\u56fe\u67d4\u5149\u4eae\u91d1-R11.zip'
overview=job/'1071-\u4e03\u56fe\u67d4\u5149\u4eae\u91d1\u603b\u89c8-R11.jpg'
approved='--approved-add-ons' in sys.argv
stores=[]
if approved:
    relative=Path('1071-24\u59572027\u7f8a\u5e74\u9879\u94fe')/'\u5df2\u51c6\u51fa\u9644\u56fe'/'R11'
    stores=[Path('output/imagegen')/relative,Path('D:/\u9ed1\u4f1e\u7f8e\u5de5\u4ea4\u4ed8')/relative]
    for folder in stores:
        folder.mkdir(parents=True,exist_ok=True)


def copy_checked(source,destination):
    if not destination.exists():
        copyfile(source,destination)
    assert sha256(source.read_bytes()).digest()==sha256(destination.read_bytes()).digest()


with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=6) as z:
    for p in files:
        z.write(p,p.name)
with ZipFile(package) as z:
    assert z.testzip() is None and z.namelist()==names
    lines=[]
    for i,p in enumerate(files,1):
        with Image.open(p) as im:
            assert im.size==(1600,1600) and im.mode=='RGB' and im.format=='JPEG' and im.info['icc_profile']
            if i>=4:
                assert b'contains-synthetic-performer' in im.info['xmp']
            im.verify()
        assert z.read(p.name)==p.read_bytes()
        if i>=2:
            assert (suite['r8_folder']/p.name).read_bytes()!=p.read_bytes()
        copy_checked(p,archive/f'1071-R11-{i:02}.jpg')
        lines.append(f'{sha256(p.read_bytes()).hexdigest()}  {p.name}')
        if i>=2:
            for store in stores:
                copy_checked(p,store/p.name)
    (work/'sha256.txt').write_text('\n'.join(lines)+'\n',encoding='utf-8')
copy_checked(overview,archive/'1071-R11-overview.jpg')
for store in stores:
    assert len(list(store.glob('*.jpg')))==6
print(f'7 checked JPEGs. ZIP bytes: {package.stat().st_size}. Approved add-on folders: {len(stores)}.')
