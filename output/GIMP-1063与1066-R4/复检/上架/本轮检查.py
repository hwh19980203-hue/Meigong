from pathlib import Path
import csv,hashlib,json
from PIL import Image as I,ImageDraw as D,ImageFont as F,ImageOps as O,ImageCms as CMS
from io import BytesIO
import numpy as np, cv2
w=Path('D:/黑伞美工/output/GIMP-1063与1066-R4'); out=w/'复检/上架'
font=F.truetype('C:/Windows/Fonts/msyh.ttc',18)
files=sorted(f for di in w.glob('106*') if di.is_dir() for f in di.glob('*.jpg'))
def mosaic(name,ims,ncol=3,side=350):
 if not ims:return
 card=I.new('RGB',(ncol*side,((len(ims)+ncol-1)//ncol)*(side+38)),'#f4efed')
 dd=D.Draw(card)
 for k,(title,i) in enumerate(ims):
  x=(k%ncol)*side;y=(k//ncol)*(side+38)
  img=O.contain(i,(side,side),I.Resampling.LANCZOS)
  card.paste(img,(x+(side-img.width)//2,y+(side-img.height)//2));dd.text((x+4,y+side+4),title,font=font,fill='#3e2933')
 card.save(out/(name+'.jpg'),quality=91)
if not (out/'开发实拍-1066.jpg').exists():
 for n in ['1063','1066']:
  src=Path('D:/黑伞美工知识库')/n/'实拍图'
  q=sorted(src.glob('*.jpg'),key=lambda t:int(t.stem.split('-')[-1]))
  mosaic('开发实拍-'+n,[(str(i+1),O.exif_transpose(I.open(f))) for i,f in enumerate(q)],4,180)
data=[]
for f in files:
 try:
  with I.open(f) as im:
   arr=np.array(im.convert('RGB'));prof=CMS.getProfileDescription(CMS.ImageCmsProfile(BytesIO(im.info['icc_profile']))).strip()
   dd=dict(path=str(f),sha=hashlib.sha256(f.read_bytes()).hexdigest(),dimensions=im.size,format=im.format,profile=prof)
   if f.name.startswith('01'):
    edge=np.concatenate([arr[0],arr[-1],arr[:,0],arr[:,-1]])
    dd['white_border']=float(np.mean(np.all(edge==255,axis=1)))
    m=(arr.min(-1)<237).astype('uint8');_,_,st,_=cv2.connectedComponentsWithStats(m)
    good=st[1:][st[1:,4]>180];lo=good[:,:2].min(0);hi=(good[:,:2]+good[:,2:4]).max(0)
    dd['bbox_long_pct']=round(float(max(hi-lo))/16,2)
   data.append(dd)
 except (ValueError,OSError):continue
for variant in ['1063-red16','1063-red32','1063-pink16','1063-pink32','1063-red','1063-pink','1066']:
 chosen=[Path(r['path']) for r in data if Path(r['path']).parent.name==variant]
 if chosen:mosaic(variant,[(q.stem,I.open(q).copy()) for q in chosen],3 if len(chosen)>2 else 2)
(out/'技术核验.json').write_text(json.dumps(data,ensure_ascii=False,indent=2),encoding='utf-8')
print('exports',len(data),'mains',[(Path(r['path']).parent.name,r['white_border'],r['bbox_long_pct']) for r in data if 'white_border'in r])
