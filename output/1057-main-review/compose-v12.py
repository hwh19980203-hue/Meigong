from pathlib import Path
from PIL import Image,ImageOps
import numpy as np,json,sys,hashlib
p=Path(__file__).resolve().parent
data=json.loads((p/'generation-v12-task.json.result.json').read_text(encoding='utf8'))
parsed=data.get('structuredContent') or json.loads(data['content'][0]['text'])
src=Path(parsed['file_path'])
if not src.is_absolute():
 src=p.parents[1]/src
guide=Image.open(p/'1057-ST-v11-gift-layout-review.jpg').convert('RGB')
plate=ImageOps.fit(Image.open(src).convert('RGB'),(1600,1600),Image.Resampling.LANCZOS)
canvas=Image.new('RGB',(1600,1600),'white')
# Coordinates select only the generated presentation regions; the right-hand pairs come from the locked reference.
if len(sys.argv)!=9:
 raise ValueError('Pass four coordinates for the gift crop and four for the row crop.')
left,right=tuple(map(int,sys.argv[1:5])),tuple(map(int,sys.argv[5:9]))
def place(box,center,extent):
 region=ImageOps.contain(plate.crop(box),extent,Image.Resampling.LANCZOS)
 a=np.array(region)
 neutral=a.max(axis=2)-a.min(axis=2)<=9
 white=(a.min(axis=2)>=248)&neutral
 a[white]=255
 region=Image.fromarray(a)
 canvas.paste(region,(round(center[0]-region.width/2),round(center[1]-region.height/2)))
place(left,(362,550),(552,944))
place(right,(799,1312),(1414,311))
fixed=(640,88,1518,1095)
canvas.paste(guide.crop(fixed),fixed[:2])
assert np.array_equal(np.array(guide.crop(fixed)),np.array(canvas.crop(fixed)))
out=p/'1057-ST-v12-generated-review.jpg'
canvas.save(out,quality=97,subsampling=0)
canvas.resize((540,540),Image.Resampling.LANCZOS).save(p/'1057-ST-v12-mobile.jpg',quality=94)
res=Image.open(out)
assert res.size==(1600,1600)
assert all(res.getpixel(x)==(255,255,255) for x in [(0,0),(0,1599),(1599,0),(1599,1599)])
print(hashlib.sha256(out.read_bytes()).hexdigest())
