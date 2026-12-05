from pathlib import Path
from zipfile import ZipFile, ZIP_DEFLATED
from shutil import copyfile
from hashlib import sha256
import runpy
from PIL import Image
import numpy as np

q=runpy.run_path('tmp/1071-main/suite-r8.py')
draft,job,work,tag=(q[k] for k in ('draft','job','work','tag_person'))
take=sorted(draft.glob('*.jpg'))
assert len(take)==7
assert [p.name for p in take]==q['names']
assets=Path('raw/assets/generated/1071/suite-r8')
assets.mkdir(parents=True,exist_ok=True)
overview=next(job.glob('*-R8.jpg'))
copyfile(overview,assets/'1071-R8-overview.jpg')
package=job/'1071-\u4e03\u56fe\u4e0a\u67b6\u5019\u9009-R8.zip'
approved_only={int(a) for a in __import__('sys').argv[1:]}
deliveries=[]
if approved_only:
    relative=Path('1071-24\u59572027\u7f8a\u5e74\u9879\u94fe')/'\u5df2\u51c6\u51fa\u9644\u56fe'/'R8'
    deliveries=[Path('output/imagegen')/relative,Path('D:/\u9ed1\u4f1e\u7f8e\u5de5\u4ea4\u4ed8')/relative]
    for directory in deliveries:
        directory.mkdir(parents=True,exist_ok=True)

rows=[]
with ZipFile(package,'w',compression=ZIP_DEFLATED,compresslevel=6) as bundle:
    for p in take:
        bundle.write(p,p.name)
with ZipFile(package) as bundle:
    assert bundle.testzip() is None and bundle.namelist()==q['names']
    for i,p in enumerate(take,1):
        data=p.read_bytes()
        assert bundle.read(p.name)==data
        with Image.open(p) as im:
            assert im.size==(1600,1600) and im.mode=='RGB' and im.format=='JPEG' and im.info.get('icc_profile')
            if i>=4:
                assert b'contains-synthetic-performer' in im.info['xmp']
                tag(p)
            if i==1:
                rgb=np.asarray(im)
                assert all(border.min()==255 for border in (rgb[:20],rgb[-20:],rgb[:,:20],rgb[:,-20:]))
                y,x=np.where(np.min(rgb,axis=-1)<220)
                assert (x.ptp()+1 if hasattr(x,'ptp') and np.__version__.startswith('1.') else np.ptp(x)+1)>=1360
            im.verify()
        dest=assets/f'1071-R8-{i:02}.jpg'
        if dest.exists():
            assert dest.read_bytes()==data
        else:
            copyfile(p,dest)
        for delivery in deliveries if i in approved_only else ():
            dest=delivery/p.name
            if dest.exists():
                assert dest.read_bytes()==data
            else:
                copyfile(p,dest)
            assert sha256(dest.read_bytes()).digest()==sha256(data).digest()
        rows.append(f'{sha256(data).hexdigest()}  {p.name}')
for delivery in deliveries:
    assert len(list(delivery.glob('*.jpg')))==len(approved_only)
(work/'sha256.txt').write_text('\n'.join(rows)+'\n',encoding='utf-8')
print(f'7 JPEG files verified, ZIP {package.stat().st_size} bytes, formal add-on photos: {sorted(approved_only)}')
