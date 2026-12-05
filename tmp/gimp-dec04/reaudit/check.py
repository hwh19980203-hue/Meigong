from pathlib import Path
from PIL import Image as I,ImageDraw as D,ImageFont as F,ImageOps as O,ImageCms
from io import BytesIO
import hashlib,json,csv,cv2,numpy as np
p=Path(__file__).parent.resolve();root=Path('D:/黑伞美工');w=root/'output/GIMP-1063与1066';out=w/'交付标准复核'
with (w/'逐图交付与SHA256.csv').open(encoding='utf-8-sig') as f:rows=list(csv.DictReader(f))
def sha(path):return hashlib.sha256(path.read_bytes()).hexdigest()
actual=set(f.resolve() for fol in Path('D:/黑伞美工交付').iterdir() if fol.name.startswith(('1063-','1066-')) for f in fol.rglob('*.jpg'))
assert actual==set(Path(r['D盘终版']).resolve() for r in rows)
stats=[];unique={};photos={}
for r in rows:
 dest=Path(r['D盘终版']);ref=Path(r['工作区终版']);jpg=Path(r['分层源稿']).with_suffix('.jpg');h=sha(dest);tec={'variant':r['变体'],'slot':int(r['图序']),'item':r['编号'],'hash':h,'three_paths_match':h==sha(ref)==sha(jpg)==r['SHA-256']}
 with I.open(dest) as im:
  im.load();v=np.asarray(im);tec.update(size=im.size,fmt=im.format,profile=ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile']))).strip())
  if tec['slot']==1:
   border=np.concatenate((v[0],v[-1],v[:,0],v[:,-1]));tec['border_white_pct']=round(100*np.mean((border==255).all(1)),4)
   mask=(v.min(2)<235);n,lab,st,cent=cv2.connectedComponentsWithStats(mask.astype('uint8'));chosen=st[1:][st[1:,4]>180];lo=chosen[:,:2].min(0);hi=(chosen[:,:2]+chosen[:,2:4]).max(0);tec['bbox235']=list(map(int,[*lo,*hi]));tec['long_axis_pct']=round((hi-lo).max()/16,2);tec['short_axis_pct']=round((hi-lo).min()/16,2)
  unique[h]=dest
 stats.append(tec)
assert all(r['three_paths_match'] and r['size']==(1600,1600) and r['fmt']=='JPEG' and 'sRGB' in r['profile'] for r in stats)
(out/'文件核验.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8')
font=F.truetype('C:/Windows/Fonts/msyh.ttc',17)
for n in ('1063','1066'):
 refs=sorted((Path('D:/黑伞美工知识库')/n/'实拍图').glob('*.jpg'),key=lambda f:int(f.stem.split('-')[-1]));can=I.new('RGB',(860,((len(refs)+3)//4)*221),'#eee8e2');d=D.Draw(can)
 for k,f in enumerate(refs):
  im=O.exif_transpose(I.open(f));im.thumbnail((208,192));x=k%4*215;y=k//4*221;can.paste(im,(x+(215-im.width)//2,y));d.text((x+8,y+192),str(k+1),font=font,fill='#28262a')
 can.save(p/(n+'src.jpg'))
 clips=[f for f in unique.values() if n in f.as_posix().split('/')[2]]
 can=I.new('RGB',(4*350,((len(clips)+3)//4)*380),'#f3f0eb');d=D.Draw(can)
 for j,f in enumerate(clips):
  im=I.open(f).resize((350,350),I.Resampling.LANCZOS);x=j%4*350;y=j//4*380;can.paste(im,(x,y));d.text((x+12,y+350),f.parent.name+' / '+f.name[:2],font=font,fill='#302d31')
 can.save(p/(n+'output.jpg'),quality=90)
print('files',len(rows),'unique',len(unique));print([(r['variant'],r['long_axis_pct'],r['short_axis_pct'],r['border_white_pct']) for r in stats if r['slot']==1])

