from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageCms
from zipfile import ZipFile
from shutil import copyfile
import runpy
jobs=Path('output/amazon-image-jobs/1071-24套2027羊年项链')
dest=jobs/'R15-明亮场景审阅'
dest.mkdir(exist_ok=True)
assets=Path('raw/assets/generated/1071/suite-r15')
def package():
    base=jobs/'七图按开发文档修订-R12'
    names=[p.name for p in sorted(base.glob('*.jpg'))]
    srgb=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    tag=runpy.run_path('tmp/1071-main/suite-r8.py')['tag_person']
    for n,name in enumerate(names,1):
        path=dest/name
        if n<=2:
            copyfile(base/name,path)
        else:
            candidate=sorted(assets.glob(f'*-1071-r15-{n:02d}*.jpg'))[-1]
            with Image.open(candidate) as im:
                assert im.width==im.height
                im.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS).save(path,quality=95,subsampling=0,icc_profile=srgb)
            if n>=4: tag(path)
    overview=jobs/'1071-R15-七图总览.jpg'
    board=Image.new('RGB',(1440,846),'#faf8f3')
    draw=ImageDraw.Draw(board)
    title=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',30)
    font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',21)
    draw.text((26,15),'1071  羊年项链',font=title,fill='#592920')
    with ZipFile(jobs/'1071-R15-七图审阅.zip','w') as z:
        for i,name in enumerate(names):
            p=dest/name
            x=26+(i%4)*350+(175 if i>=4 else 0)
            y=72+(i//4)*386
            with Image.open(p) as im: board.paste(im.resize((334,334),Image.Resampling.LANCZOS),(x,y))
            draw.text((x,y+339),name[:-4],font=font,fill='#423731')
            z.write(p,name)
    board.save(overview,quality=95,icc_profile=srgb)
    with ZipFile(jobs/'1071-R15-七图审阅.zip') as z:
        assert z.namelist()==names and all(z.read(name)==(dest/name).read_bytes() for name in names)
if __name__=='__main__': package()
