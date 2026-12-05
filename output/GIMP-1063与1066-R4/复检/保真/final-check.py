from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFont as F,ImageCms
from io import BytesIO
import cv2,numpy as np,json,hashlib,csv
out=Path(__file__).parent;work=out.parent.parent; root=Path('D:/黑伞美工'); tmp=root/'tmp/gimp-1063-1066-r4';font=F.truetype('C:/Windows/Fonts/msyh.ttc',15)
m=json.loads((tmp/'manifest.json').read_text(encoding='utf-8-sig'))
spec={'red':(1063,5,(145,195,460,680)),'pink':(1063,9,(165,185,475,690)),'flatred':(1063,6,(43,201,546,743)),'flatpink':(1063,8,(40,177,570,721)),'heart':(1066,10,(68,139,485,609)),'squad':(1066,3,(43,216,460,650)),'favor':(1066,1,(98,166,489,616)),'rainbow':(1066,6,(34,177,484,599)),'gifts':(1066,9,(14,194,480,641)),'be':(1066,8,(395,145,568,365)),'roll':(1066,14,(142,238,457,575)),'fill':(1066,4,(44,315,531,548))}
assets={k:I.open(tmp/'assets'/(k+'.png')).convert('RGBA') for k in spec}
def summary(im):
 return np.asarray(im.resize((24,24),I.Resampling.LANCZOS)).astype('float32')
small={k:summary(v) for k,v in assets.items()}
def key(im):
 if im.mode!='RGBA':return None
 ratio=im.width/im.height;pool=[k for k,v in assets.items() if abs(np.log(ratio/(v.width/v.height)))<.03];small_im=summary(im)
 if not pool:return None
 def d(k):
  aa=small_im[:,:,3:]/255;bb=small[k][:,:,3:]/255
  return np.abs((small_im[:,:,:3]*aa+(1-aa)*200)-(small[k][:,:,:3]*bb+(1-bb)*200)).mean()+np.abs(aa-bb).mean()*50
 vals=sorted((d(k),k) for k in pool);return vals[0][1] if vals[0][0]<3.5 else None
files={};instances={k:[] for k in spec};rows=[]
for code,ent in m.items():
 sub,slot=code.rsplit('-',1);candidates=list((work/sub).glob(slot+'*.jpg'))
 if len(candidates)!=1:continue
 f=candidates[0];im=I.open(f).convert('RGB');files[code]=f;ks=[]
 for ll in ent['layers']:
  if 'file' not in ll:continue
  v=I.open(ll['file']);kk=key(v)
  if kk:
   instances[kk].append((v.width*v.height,code,ll['x'],ll['y'],v.width,v.height));ks.append(kk)
 count=None
 if code.endswith('-01') and code.startswith('1063'):
  v=np.asarray(im).astype('int16');mask=np.uint8((v.max(2)-v.min(2)>25)&(v.min(2)<222));mask=cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((5,5),np.uint8));_,_,st,_=cv2.connectedComponentsWithStats(mask);count=sum(1 for x,y,w,h,a in st[1:] if a>450 and h>50 and w>24)
 rows.append(dict(code=code,hash=hashlib.sha256(f.read_bytes()).hexdigest(),path=str(f),photo_layers=ks,visible_color_groups=count))
for sub in ['red','pink','1066']:
 codes=[code for code in files if ('-'+sub in code) or (sub=='1066' and code.startswith('1066'))]
 codes=sorted(codes,key=lambda x:(int(x.split('-')[-1]),x));W=310;can=I.new('RGB',(W*3,((len(codes)+2)//3)*(W+25)),'#f2efeb');dr=D.Draw(can)
 for j,code in enumerate(codes):
  x=j%3*W;y=j//3*(W+25);can.paste(I.open(files[code]).resize((W,W),I.Resampling.LANCZOS),(x,y));dr.text((x+4,y+W),code,font=font,fill='#302d33')
 if codes:can.save(out/(sub+'-最终导出预览.jpg'),quality=93)
sift=cv2.SIFT_create(nfeatures=6000,contrastThreshold=.009);stats=[];pairs=[]
for k,areas in instances.items():
 if not areas:continue
 ar,code,x,y,w,h=max(areas); n,idx,b=spec[k];im=I.open(files[code]).convert('RGB').crop((x,y,x+w,y+h));src=O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob('*-'+str(idx)+'.jpg')))).convert('RGB');u=src.width/600;src=src.crop(tuple(round(t*u) for t in b));rs=w/(b[2]-b[0]);src=src.resize((w,round(rs*(b[3]-b[1]))),I.Resampling.LANCZOS);ar1=np.asarray(src);ar2=np.asarray(im);p1,d1=sift.detectAndCompute(cv2.cvtColor(ar1,cv2.COLOR_RGB2GRAY),None);p2,d2=sift.detectAndCompute(cv2.cvtColor(ar2,cv2.COLOR_RGB2GRAY),None)
 if d1 is None or d2 is None:continue
 matches=[a for a,bm in cv2.BFMatcher().knnMatch(d1,d2,k=2) if a.distance<.77*bm.distance];A=np.float32([p1[z.queryIdx].pt for z in matches]);B=np.float32([p2[z.trainIdx].pt for z in matches])
 if len(A)<3:continue
 T,mask=cv2.estimateAffine2D(A,B,method=cv2.RANSAC,ransacReprojThreshold=1.5,maxIters=5000,confidence=.999);keep=mask.ravel().astype(bool);err=np.linalg.norm(A@T[:,:2].T+T[:,2]-B,axis=1)[keep];ev=np.linalg.svd(T[:,:2],compute_uv=False);scale=ev.max()/ev.min();stats.append(dict(key=k,code=code,n=int(keep.sum()),px=round(float(np.median(err)),3),scale_ratio=round(float(scale),6)))
 registered=I.fromarray(cv2.warpAffine(ar1,T,(w,h),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE));pair=I.new('RGB',(400,238),'#f5f1ea');dd=D.Draw(pair);dd.text((4,3),f'{n}#{idx}   {k} | {code}',font=font,fill='#251b28')
 for j,z in enumerate([registered,im]):z=O.contain(z,(195,208),I.Resampling.LANCZOS);pair.paste(z,(j*200+(200-z.width)//2,24+(208-z.height)//2))
 pairs.append(pair)
 # Local comparisons in raw-equivalent coordinates using registered actual JPEG.
 roi={'pink':(215,211,408,370),'favor':(105,306,194,367),'gifts':(22,346,163,489),'heart':(75,148,238,324)}
 if k in roi:
  q=roi[k];corn=np.float32([[(q[0]-b[0])*rs,(q[1]-b[1])*rs],[(q[2]-b[0])*rs,(q[3]-b[1])*rs]])
  q2=np.round(corn@T[:,:2].T+T[:,2]).astype(int);box=tuple([*q2[0],*q2[1]]);can=I.new('RGB',(900,440),'#f3eeea');d=D.Draw(can)
  for jj,src2 in enumerate((registered,im)):
   crop=O.contain(src2.crop(box),(441,400),I.Resampling.LANCZOS);can.paste(crop,(jj*450+(450-crop.width)//2,34+(400-crop.height)//2));d.text((jj*450+8,4),'实拍 '+str(idx) if jj==0 else code,font=font,fill='#242127')
  can.save(out/(k+'-终稿等位局部.jpg'),quality=96)
if pairs:
 can=I.new('RGB',(800,((len(pairs)+1)//2)*238),'#eee')
 for j,z in enumerate(pairs):can.paste(z,(j%2*400,j//2*238))
 can.save(out/'十二母版与实际JPEG配准.jpg',quality=94)
(out/'实际导出逐稿身份.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
(out/'实际导出配准统计.json').write_text(json.dumps(stats,ensure_ascii=False,indent=2),encoding='utf8');print('files',len(files),'registered',len(stats),[(r['code'],r['visible_color_groups']) for r in rows if r['visible_color_groups'] is not None]);print(stats)

