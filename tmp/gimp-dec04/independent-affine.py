from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFont as F
import cv2,numpy as np,csv,json
root=Path('D:/黑伞美工'); ev=root/'output/GIMP-1063与1066/交付标准复核/保真证据';m=json.loads((root/'tmp/gimp-dec04/manifest.json').read_text(encoding='utf8'))
rows=list(csv.DictReader((root/'output/GIMP-1063与1066/逐图交付与SHA256.csv').open(encoding='utf-8-sig')));sift=cv2.SIFT_create(nfeatures=6000,contrastThreshold=.014)
assets=[('red',1063,5,'1063-red16-01','本款单袋放大',(152,204,452,667)),('pink',1063,9,'1063-pink16-01','本款单袋放大',(173,195,465,682)),('redflat',1063,6,'1063-red-04','平铺实拍 · 可手写',(48,210,535,736)),('pinkflat',1063,8,'1063-pink-04','平铺实拍 · 可手写',(45,187,560,709)),('heart',1066,10,'1066-01','爱心环主款',(76,146,477,597)),('squad',1066,3,'1066-01','第2款 · squad',(50,223,445,635)),('favor',1066,1,'1066-01','第3款 · favor',(108,177,479,604)),('rainbow',1066,6,'1066-01','第4款 · rainbow',(45,188,476,589)),('gifts',1066,9,'1066-01','第5款 · gifts',(45,204,470,628)),('be',1066,8,'1066-01','第6款 · be',(401,150,566,359)),('roll',1066,14,'1066-01','roll',(147,244,452,565)),('fill',1066,4,'1066-01','fill',(49,324,522,541))]
def getdest(key):
 n=key[:4];src=key.split('-')[1];no=int(key.split('-')[-1]);v='A-' if 'red' in src else 'C-'
 return Path(next(r['D盘终版'] for r in rows if r['编号']==n and int(r['图序'])==no and (n=='1066' or r['变体'].startswith(v))))
def rgba(f):return np.array(O.exif_transpose(I.open(f)).convert('RGB'))
font=F.truetype('C:/Windows/Fonts/msyh.ttc',18)
records={};images={}
for k,n,idx,key,ly,box in assets:
 dest=rgba(getdest(key));l=next(v for v in m[key]['layers'] if v.get('name')==ly);x,y=l['x'],l['y'];w,h=I.open(l['file']).size;dst=dest[y:y+h,x:x+w];raw=rgba(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob(f'*-{idx}.jpg')))
 sc=w/(box[2]-box[0]);rw=round(600*sc);src=cv2.resize(raw,(rw,round(rw*raw.shape[0]/raw.shape[1])),interpolation=cv2.INTER_AREA);boxpx=np.array(box)*sc;xl,yt,xr,yb=np.around(boxpx).astype(int);clip=src[yt:yb,xl:xr]
 sp,sd=sift.detectAndCompute(cv2.cvtColor(clip,cv2.COLOR_RGB2GRAY),None);dp,dd=sift.detectAndCompute(cv2.cvtColor(dst,cv2.COLOR_RGB2GRAY),None)
 matches=cv2.BFMatcher().knnMatch(sd,dd,k=2);ms=[a for a,b in matches if a.distance<.78*b.distance];aa=np.float32([sp[v.queryIdx].pt for v in ms]);bb=np.float32([dp[v.trainIdx].pt for v in ms]);mat,inl=cv2.estimateAffine2D(aa,bb,method=cv2.RANSAC,ransacReprojThreshold=2.3)
 if mat is None:print(k,'failed');continue
 j=inl.ravel()==1;svals=np.linalg.svd(mat[:,:2],compute_uv=False);err=np.linalg.norm(aa@mat[:,:2].T+mat[:,2]-bb,axis=1)
 records[k]=dict(photo=idx,code=key,dst=getdest(key).name,inliers=int(j.sum()),axis_ratio=round(float(svals[0]/svals[1]),5),median_error=round(float(np.median(err[j])),2),notes='裁切框相对于600像素宽实拍参考坐标')
 # original 600-wide coordinate system maps to full JPEG pixels.
 H=mat.copy();H[:,2]-=mat[:,:2]@np.array([xl,yt]);H[:,:2]*=rw/600;H[:,2]+=np.array([x,y]);raw600=cv2.resize(raw,(1200,round(1200*raw.shape[0]/raw.shape[1])),interpolation=cv2.INTER_AREA)
 images[k]=(raw600,dest,H,box)
 print(k,records[k]['inliers'],records[k]['axis_ratio'],records[k]['median_error'])
def crop(k,b,ww,hh):
 raw,dst,H,box=images[k];x,y,X,Y=b;S=ww/(X-x);T=hh/(Y-y);M=np.array([[1/S,0,x],[0,1/T,y],[0,0,1.]])
 R=2*M[:2];B=np.r_[H,[[0,0,1]]]@M
 return tuple(I.fromarray(cv2.warpAffine(im,mat,(ww,hh),flags=cv2.INTER_LINEAR|cv2.WARP_INVERSE_MAP)) for im,mat in [(raw,R),(dst,B[:2])])
def montage(name,items,ww,hh):
 out=I.new('RGB',(ww*2+24,(hh+35)*len(items)+35),'#f3f0ed');d=D.Draw(out);d.text((8,2),'原始实拍（已配准）',font=font,fill='#402538');d.text((ww+16,2),'交付盘实图（同倍率）',font=font,fill='#402538')
 for j,(k,b,lab) in enumerate(items):
  u,v=crop(k,b,ww,hh);y=36+j*(hh+35);out.paste(u,(5,y));out.paste(v,(ww+17,y));d.text((5,y+hh+3),lab,font=font,fill='#402538')
 out.save(ev/(name+'.jpg'),quality=94)
montage('花束袋配准对照',[('red',(149,200,455,674),'1063 红色 · 实拍5 与 A01'),('pink',(169,191,473,680),'1063 粉色 · 实拍9 与 C01'),('pinkflat',(42,186,565,711),'1063 粉色平袋 · 实拍8 与 C04')],335,485)  # aspect kept below in local crops
montage('透明袋局部核对',[('heart',(72,142,222,272),'1066 爱心环款 · 蝴蝶结左耳'),('heart',(177,305,345,450),'1066 爱心环款 · 蝴蝶结右尾和填纸'),('favor',(104,196,241,342),'1066 心形格纹款 · 左耳和垂带'),('be',(398,150,568,294),'1066 第六款 · 透明侧壁和提手'),('heart',(345,220,474,349),'1066 爱心环款 · 右侧透明片')],330,280)
montage('粉袋丝带和袋底',[('pink',(169,439,253,643),'1063 粉色 · 左提手下半段'),('pink',(348,417,419,657),'1063 粉色 · 右提手下半段'),('red',(177,481,244,642),'1063 红色 · 左提手下半段')],195,369)
(ev/'配准统计.json').write_text(json.dumps(records,ensure_ascii=False,indent=2),encoding='utf8')

# All 25 unique signed images are viewed as actual contact sheets.
for n in ['1063','1066']:
 items=[];seen=set()
 for r in rows:
  if r['编号']!=n or r['SHA-256'] in seen:continue
  seen.add(r['SHA-256']);thumb=I.open(r['D盘终版']).convert('RGB').resize((300,300),I.Resampling.LANCZOS);items.append((r['变体']+' '+r['图序'],thumb))
 for page in range((len(items)+5)//6):
  v=items[page*6:page*6+6];out=I.new('RGB',(918,((len(v)+2)//3)*335),'#f1edeb');d=D.Draw(out)
  for q,(s,im) in enumerate(v):
   x=q%3*306;y=q//3*335;out.paste(im,(x,y));d.text((x+5,y+302),s,font=font,fill='#533044')
  out.save(ev/f'{n}-实际交付独立画面{page+1}.jpg',quality=94)
def true_montage(name,items,w=330,maxh=490):
 # Preserves aspect ratio in all displayed images; padding only.
 out=I.new('RGB',(2*w+24,sum(min(maxh,round((b[3]-b[1])*w/(b[2]-b[0])))+37 for _,b,_ in items)+36),'#f3f0ed');d=D.Draw(out);d.text((7,1),'原始实拍（已配准）',font=font,fill='#402538');d.text((w+18,1),'交付盘 JPEG（同倍率）',font=font,fill='#402538');y=35
 for k,b,lab in items:
  sw,sh=b[2]-b[0],b[3]-b[1];fac=min(w/sw,maxh/sh);ww=round(sw*fac);hh=round(sh*fac);imgs=crop(k,b,ww,hh)
  for j,im in enumerate(imgs):out.paste(im,(5+j*(w+12)+(w-ww)//2,y))
  d.text((5,y+hh+3),lab,font=font,fill='#402538');y+=hh+37
 out.save(ev/(name+'.jpg'),quality=95)
true_montage('花束袋配准对照',[('red',(149,200,455,674),'1063 红色 · 实拍5 与 A01'),('pink',(169,191,473,680),'1063 粉色 · 实拍9 与 C01'),('pinkflat',(42,186,565,711),'1063 粉色平袋 · 实拍8 与 C04')])
true_montage('透明袋局部核对',[('heart',(72,142,222,272),'1066 爱心环款 · 蝴蝶结左耳'),('heart',(177,305,345,450),'1066 爱心环款 · 蝴蝶结右尾和填纸'),('favor',(104,196,241,342),'1066 心形格纹款 · 左耳和垂带'),('be',(398,150,568,294),'1066 第六款 · 透明侧壁和提手'),('heart',(345,220,474,349),'1066 爱心环款 · 右侧透明片')])
true_montage('粉袋丝带和袋底',[('pink',(169,439,253,643),'1063 粉色 · 左提手下半段'),('pink',(348,417,419,657),'1063 粉色 · 右提手下半段'),('red',(177,481,244,642),'1063 红色 · 左提手下半段')],w=250,maxh=390)
# Transfer registered position into source photo and another different final scene: matrix
# maps original normalized to white-background JPEG. Scene offset follows its individual final layer bounds.
for nm,origkey,origly,altkey,altly in [('heart-scene','1066-01','爱心环主款','1066-02','爱心环款 · 装卡示意'),('favor-scene','1066-01','第3款 · favor','1066-05','favor'),('gifts-scene','1066-01','第5款 · gifts','1066-06','gifts')]:
 asset=nm.split('-')[0];raw,_,H,box=images[asset];lo=next(z for z in m[origkey]['layers'] if z.get('name')==origly);la=next(z for z in m[altkey]['layers'] if z.get('name')==altly)
 w,h=I.open(lo['file']).size;W,HH=I.open(la['file']).size;A=H.copy();A[:,2]-=[lo['x'],lo['y']];A[0]*=W/w;A[1]*=HH/h;A[:,2]+=[la['x'],la['y']]
 images[nm]=raw,rgba(getdest(altkey)),A,box
true_montage('透明袋场景边缘核对',[('heart-scene',(72,142,222,272),'1066 图02 · 爱心环款左纱结'),('heart-scene',(326,222,475,344),'1066 图02 · 右侧透明壁'),('favor-scene',(105,196,240,342),'1066 图05 · 左纱结'),('gifts-scene',(46,308,178,477),'1066 图06 · 礼物印花款的左侧飘带')],w=375,maxh=370)
colorrows=[]
for name,b,lab in [('red',(269,447,299,470),'红立袋纸面'),('pink',(265,456,291,482),'粉立袋纸面'),('redflat',(278,433,305,462),'红平袋纸面'),('pinkflat',(277,391,303,414),'粉平袋纸面'),('heart',(248,435,279,452),'爱心环袋印花／字混合'),('pink',(257,240,272,253),'粉色蝴蝶结'),('red',(247,254,270,267),'红色蝴蝶结')]:
 aa,bb=crop(name,b,96,96);stats=[]
 for im in [aa,bb]:
  rr=np.asarray(im);rgb=np.median(rr.reshape(-1,3),axis=0);li=cv2.cvtColor(rr.astype('float32')/255,cv2.COLOR_RGB2LAB);stats.append((rgb,np.median(li.reshape(-1,3),axis=0)))
 colorrows.append([name,lab,b,*[tuple(np.around(x[0]).astype(int).tolist()) for x in stats],*[round(float(x[1][0]),1) for x in stats]])
print(colorrows)
(ev/'纸色取样.json').write_text(json.dumps(colorrows,ensure_ascii=False,indent=2),encoding='utf8')

for sub,alt in [('pink','1063-pink-06'),('pink','1063-pink-03')]:
 nm=sub+alt[-2:];raw,_,H,box=images[sub];lo=next(z for z in m['1063-pink16-01']['layers'] if z.get('name')=='本款单袋放大');la=next(z for z in m[alt]['layers'] if z.get('name')=='本款花袋');w,h=I.open(lo['file']).size;W,HH=I.open(la['file']).size;A=H.copy();A[:,2]-=[lo['x'],lo['y']];A[0]*=W/w;A[1]*=HH/h;A[:,2]+=[la['x'],la['y']];images[nm]=raw,rgba(getdest(alt)),A,box
true_montage('粉色蝴蝶结左耳原位核查',[('pink',(231,213,310,284),'实拍9 与 01 · 左耳亮面'),('pink03',(231,213,310,284),'实拍9 与 03 · 同位置'),('pink06',(231,213,310,284),'实拍9 与 06 · 同位置')],w=390,maxh=380)
al=I.open(root/'tmp/gimp-dec04/assets/pink.png').getchannel('A');ar=np.array(al);hh,ww=ar.shape;lo=next(z for z in m['1063-pink16-01']['layers'] if z.get('name')=='本款单袋放大');w,h=I.open(lo['file']).size
_,_,H,_=images['pink'];Ha=H.copy();Ha[:,2]-=[lo['x'],lo['y']];Ha[0]*=ww/w;Ha[1]*=hh/h
ver=np.float32([[250,235],[282,235],[282,260],[250,260]]);poly=cv2.transform(ver[None],Ha)[0].astype(int);xx,yy=poly[0];XX,YY=poly[2];mask=ar[yy:YY,xx:XX];rr,lab,st,cen=cv2.connectedComponentsWithStats(np.uint8(mask<10))
for a1,(le,top,width,height,num) in enumerate(st[1:],1):
 if num>7:
  center=np.r_[cen[a1]+[xx,yy],1];org=cv2.invertAffineTransform(Ha)@center;print('hole at orig 600:',org,'mat (w,h,area)',width,height,num,'JPEG 06 centroid',images['pink06'][2]@np.r_[org,1])

true_montage('纱带边缘局部放大',[('heart',(76,146,158,245),'实拍10 与 01 · 爱心款左耳外边'),('heart-scene',(76,146,158,245),'实拍10 与 02 · 同位置粉底'),('favor',(107,267,174,369),'实拍1 与 01 · 飘带末端'),('favor-scene',(107,267,174,369),'实拍1 与 05 · 同位置粉底'),('gifts-scene',(47,373,159,480),'实拍9 与 06 · 软带末端')],w=340,maxh=360)

def maskpt(asset,key,ly,origpts):
 src,des,H,box=images[asset];lo=next(z for z in m[key]['layers'] if z.get('name')==ly);W,HH=I.open(lo['file']).size;A=I.open(root/'tmp/gimp-dec04/assets'/(asset+'.png')).getchannel('A');aw,ah=A.size
 for x,y in origpts:
  z=H@np.array([x,y,1]);xx=int((z[0]-lo['x'])*aw/W);yy=int((z[1]-lo['y'])*ah/HH);out=A.getpixel((xx,yy));print(asset,x,y,'alpha',out,'JPEG01',tuple(np.round(z).astype(int)),'scene',tuple(np.round(images[('favor-scene' if asset=='favor' else 'gifts-scene')][2]@np.array([x,y,1])).astype(int)))
maskpt('favor','1066-01','第3款 · favor',[(153,337),(158,339),(166,337),(171,340),(150,344)])
maskpt('gifts','1066-01','第5款 · gifts',[(68,451),(85,460),(80,464),(70,458)])

