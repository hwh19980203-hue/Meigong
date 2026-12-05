from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFont as F
import json,csv,numpy as np,cv2,hashlib
p=Path(__file__).parent.resolve();root=Path('D:/黑伞美工');w=root/'output/GIMP-1063与1066';out=w/'交付标准复核';m=json.loads((p.parent/'manifest.json').read_text('utf8'));rows=list(csv.DictReader((w/'逐图交付与SHA256.csv').open(encoding='utf-8-sig')))
tests=[
('1063-red16-01','本款单袋放大',5,(145,195,460,680),'红色立袋'),('1063-pink16-01','本款单袋放大',9,(165,185,475,690),'粉色立袋'),('1063-red-04','平铺实拍 · 可手写',6,(43,201,546,743),'红色平袋'),('1063-pink-04','平铺实拍 · 可手写',8,(40,177,570,721),'粉色平袋'),('1066-01','爱心环主款',10,(68,139,485,609),'爱心环'),('1066-05','squad',3,(43,216,460,650),'字母蝴蝶结'),('1066-07','favor',1,(98,166,489,616),'双心棋盘'),('1066-06','rainbow',6,(34,177,484,599),'彩虹'),('1066-06','gifts',9,(38,194,480,641),'礼盒'),('1066-04','be',8,(397,145,568,365),'丘比特空袋'),('1066-01','roll',14,(142,238,457,575),'丝带卷'),('1066-01','fill',4,(44,315,531,548),'填充纸')]
font=F.truetype('C:/Windows/Fonts/msyh.ttc',19)
sift=cv2.SIFT_create(nfeatures=9000,contrastThreshold=.009); results=[];allpairs=[]
for code,layer,i,bb,nm in tests:
 n=code[:4];entry=m[code];l=next(q for q in entry['layers'] if q.get('name')==layer);x,y=l['x'],l['y'];dw,dh=I.open(l['file']).size
 jpg=next(r for r in rows if Path(r['分层源稿']).parent.name+'-'+r['图序'].zfill(2)==code)
 f=Path(jpg['D盘终版']); final=I.open(f).convert('RGB').crop((x,y,x+dw,y+dh));original=O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/n/'实拍图').glob(f'*-{i}.jpg')))).convert('RGB');rs=original.width/600; ref=original.crop(tuple(round(z*rs) for z in bb));u=dw/(bb[2]-bb[0]);width=round((bb[2]-bb[0])*u);height=round((bb[3]-bb[1])*u);ref=ref.resize((width,height),I.Resampling.LANCZOS)
 src=np.array(ref); dst=np.array(final);ka,de=sift.detectAndCompute(cv2.cvtColor(src,cv2.COLOR_RGB2GRAY),None);kb,df=sift.detectAndCompute(cv2.cvtColor(dst,cv2.COLOR_RGB2GRAY),None);ms=cv2.BFMatcher().knnMatch(de,df,k=2);good=[f1 for f1,f2 in ms if f1.distance<.76*f2.distance];a=np.float32([ka[g.queryIdx].pt for g in good]);b=np.float32([kb[g.trainIdx].pt for g in good])
 A,msk=cv2.estimateAffine2D(a,b,method=cv2.RANSAC,ransacReprojThreshold=1.5,maxIters=7000,confidence=.999); assert A is not None,code;mask=msk.ravel()>0;err=np.linalg.norm(a@A[:,:2].T+A[:,2]-b,axis=1)[mask];sv=np.linalg.svd(A[:,:2],compute_uv=False);ratio=sv[0]/sv[-1];reg=I.fromarray(cv2.warpAffine(src,A,(dw,dh),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE))
 results.append({'产品':n,'源照片号':i,'图位':code,'区域':nm,'内点':int(mask.sum()),'匹配点中位误差_px':round(float(np.median(err)),2),'主轴比例差_pct':round((ratio-1)*100,3),'实拍':str(next((Path('D:/黑伞美工知识库')/n/'实拍图').glob(f'*-{i}.jpg'))),'成品':str(f)})
 reg.save(p/(nm+'-ref.png'));final.save(p/(nm+'-final.png'))
 pair=I.new('RGB',(440,283),'#f7f5f2');dd=D.Draw(pair);dd.text((7,4),f'{n}  {nm}   实拍 {i} ｜交付 {code[-2:]}',font=font,fill='#322a27')
 for j,im in enumerate([reg,final]):
  z=O.contain(im,(211,232),I.Resampling.LANCZOS);pair.paste(z,(j*220+(220-z.width)//2,40+(232-z.height)//2))
 allpairs.append(pair)
for idx,(start,end,name) in enumerate([(0,4,'1063-实拍与成图对照'),(4,12,'1066-实拍与成图对照')]):
 imgs=allpairs[start:end];can=I.new('RGB',(880,((len(imgs)+1)//2)*283),'#f5f2ee')
 for j,b in enumerate(imgs):can.paste(b,(j%2*440,j//2*283))
 can.save(out/(name+'.jpg'),quality=95)
(out/'实拍配准测量.json').write_text(json.dumps(results,ensure_ascii=False,indent=2),encoding='utf8')
for i in results:print(i['区域'],i['内点'],i['匹配点中位误差_px'],i['主轴比例差_pct'])

