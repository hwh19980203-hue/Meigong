from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFilter as F,ImageEnhance as E,ImageFont as FF
import numpy as np,cv2,json,math,os
p=Path(__file__).parent.resolve();a=p/'assets';layout=p/'layouts';layout.mkdir(exist_ok=True);root=Path('D:/黑伞美工');env=root/'raw/assets/generated/1063-1066-GIMP/环境';res=I.Resampling.LANCZOS
def raw(n,i):return O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob(f'*-{i}.jpg')))).convert('RGB')
def prop(k):return I.open(a/(k+'.png')).convert('RGBA')
def grid(src,c,idx):
 im=I.open(next(env.glob('*'+src+'*'))).convert('RGB');w,h=im.size;col=idx%c;row=idx//c
 return im.crop((round(w*col/c)+8,round(h*row/c)+8,round(w*(col+1)/c)-8,round(h*(row+1)/c)-8))
def detail(n,i,box,size):
 im=raw(n,i);sc=im.width/600;im=im.crop(tuple(round(v*sc) for v in box));im=E.Brightness(im).enhance(1.10);return O.fit(im,size,res)
templates={};scene=None
def begin(code,stem):
 global scene,folder
 folder=layout/code;folder.mkdir(exist_ok=True);scene=[];templates[code]={'title':stem,'layers':scene}
def add(img,x,y,name,sharp=False):
 path=folder/f'{len(scene):03}.png'; img.save(path,compress_level=2);scene.append(dict(file=str(path),x=round(x),y=round(y),name=name,sharp=sharp))
def bg(color):add(I.new('RGB',(1600,1600),color),0,0,'底色')
def rect(x,y,w,h,color,name='底板'):add(I.new('RGB',(w,h),color),x,y,name)
def text(s,x,y,sz,font='Calibri Regular',col='#472e30',align='left'):
 scene.append(dict(text=s,x=round(x),y=round(y),size=sz,font=font,color=col,align=align))
def band(s,x,y,sz,col,align='center'):text(s,x,y,sz,'Calibri Bold',col,align)
def shadow(cx,base,w,h,op=.23):
 sw=max(5,round(w*1.45));sh=max(5,round(h*2.8)); yy,xx=np.indices((sh,sw));alpha=(255*op*np.exp(-((xx-sw*.5)/(w*.38))**2-((yy-sh*.5)/(h*.5))**2)).astype('uint8');im=I.new('RGBA',(sw,sh),(65,35,35));im.putalpha(I.fromarray(alpha));add(im,cx-sw/2,base-sh/2,'接触阴影')
def fitobj(k,cx,base,mw,mh,sh=True,name=None):
 im=O.contain(prop(k),(round(mw),round(mh)),res); x=round(cx-im.width/2);y=round(base-im.height)
 if sh:
  if k in ('heart','squad','gifts','rainbow','favor','be','roll','fill'):
   # Follow the perspective of the photographed bottom rather than placing a level ellipse underneath.
   w,h=im.size;alpha=np.array(im.getchannel('A'));xx=np.arange(w)
   if k in ('heart','squad','gifts','rainbow','favor','be'):
    samples={'heart':(.248,.888,.905,.996),'squad':(.246,.851,.845,.995),'gifts':(.300,.851,.884,.996),'rainbow':(.314,.888,.894,.995),'favor':(.194,.851,.847,.996),'be':(.035,.968,.966,.994)};left,by,right,ey=samples[k]
    x1=int(w*left);x2=int(w*right);y1=int(h*by);y2=int(h*ey)
    # Fit the actual alpha boundary locally along the photographed PVC hem.
    support=alpha>23;inds=np.where(support,np.arange(h)[:,None],-1).max(0)
    if x2>x1 and inds[x1:x2].min()>h*.71:
     y1=int(np.median(inds[x1+2:x1+max(5,int(.04*w))]));y2=int(np.median(inds[x2-max(5,int(.04*w)):x2-1]))
    pad=max(10,round(w*.06)); sm=I.new('L',(w+2*pad,h+2*pad));sd=D.Draw(sm);sd.line((x1+pad,y1+pad+1,x2+pad,y2+pad+1),fill=130,width=max(3,round(w*.012)))
    cm=sm.filter(F.GaussianBlur(max(1,w*.006)));soft=sm.filter(F.GaussianBlur(max(3,w*.024)));m=np.maximum(np.asarray(cm),np.asarray(soft));sha=I.new('RGBA',sm.size,(66,41,51));sha.putalpha(I.fromarray(m));add(sha,x-pad,y-pad,'沿实拍底缝接触影')
   else:shadow(cx,base-1,im.width*.78,max(7,im.height*.035),.17)
  else:shadow(cx,base-1,im.width*.56,max(5,im.height*.025),.21)
 add(im,x,y,name or k,True);return (x,y,im.width,im.height)
def bouq(hue,cx,base,h,shadow_yes=True):
 im=prop(hue); bw=round(h*im.width/im.height); flower=prop(hue+'rose');fw=round(bw*.95);fh=round(fw*flower.height/flower.width);imf=flower.resize((fw,fh),res)
 # Flower heads rest in the photographed mouth. Only their stems behind the bag are hidden.
 ytop=round(base-h-fw*.84);visible=round(base-h+14-ytop)
 add(imf.crop((0,0,fw,min(visible,fh))),cx-fw/2,ytop,'玫瑰使用道具');return fitobj(hue,cx,base,bw+1,h,shadow_yes,'本款花袋')
def sceneplate(img,x,y,w,h,flip=False):
 if flip:img=O.mirror(img)
 add(O.fit(img,(w,h),res),x,y,'摄影环境')
def lines(points,col,width=3):
 im=I.new('RGBA',(1600,1600));dr=D.Draw(im)
 for ls in points:dr.line(ls,fill=col,width=width)
 bb=im.getbbox();add(im.crop(bb),bb[0],bb[1],'测量引导线')
def sourcecard(n,i,box,sz,x,y):add(detail(n,i,box,sz),x,y,'实拍细节 '+str(i),True)
for hue,letter,counts in [('red','红',[(16,'A'),(32,'B')]),('pink','粉',[(16,'C'),(32,'D')])]:
 pink=hue=='pink';wine='#713745' if pink else '#752334';ink='#422d2b';cream='#fff5f2' if pink else '#fff8ef';tint='#f1d9db' if pink else '#e9cac0';key='1063-'+hue
 for qty,variant in counts:
  begin(key+str(qty)+'-01','01-首图（ST）');bg('white');fitobj(hue,436,1364,782,1180,True,'本款单袋放大');rows=4 if qty==32 else 3;cols=8 if qty==32 else 5
  # Arrange the balance of the sales unit into exact, individually countable rows.
  for row in range(rows):
   cnt=min(cols,qty-1-row*cols);spacing=(765/cols);bh=198 if qty==32 else 266
   baseline=(440+row*282) if qty==32 else (575+row*352)
   for i in range(cnt):fitobj(hue,1190+(i-(cnt-1)/2)*spacing,baseline,spacing*.92,bh,True,f'实际销售单位 · 第{2+row*cols+i}袋')
  begin(key+str(qty)+'-02','02-颜色数量细节图');bg(cream);rect(0,0,1600,20,wine);text('FLOWER BAGS',80,62,97,'Georgia Regular',wine);band(('PINK' if pink else 'RED')+' SATIN RIBBON',84,202,43,wine,'left');rect(80,297,614,3,wine)
  for index,(pic,box,lab) in enumerate([(3 if pink else 1,(152,719,331,780) if pink else (164,662,352,731),'Ribbon handle'),(7 if pink else 2,(114,255,470,374) if pink else (107,251,473,373),'Satin bow'),(9 if pink else 5,(191,177,402,248) if pink else (177,184,390,256),'Kraft paper rim'),(4,(165,329,480,485),'Open base')]):
   y=331+index*289
   if index==2:
    u=prop(hue);uox,uoy=json.loads((p/'offsets.json').read_text())[hue];imcard=I.new('RGBA',(1800,2400),'#f1e5df');imcard.alpha_composite(u,(uox,uoy));tile=imcard.crop(tuple(int(b*3) for b in box));add(O.fit(tile,(570,191),res),80,y,'实拍袋口与牛皮纸')
   else:sourcecard(1063,pic,box,(570,191),80,y)
   text(lab,80,y+194,49,'Calibri Regular',ink)
  fitobj(hue,1031,1225,500,800,True,'实拍正面');lines([[(1344,415),(1344,1228)],[(1331,415),(1357,415)],[(1331,1228),(1357,1228)]],wine,4)
  text('30 cm',1458,730,51,'Calibri Bold',wine,'center');text('11.81 in',1458,804,45,'Calibri Regular',wine,'center')
  text('20 cm / 7.87 in',1031,329,52,'Calibri Bold',wine,'center');text('10 cm / 3.94 in',1031,1243,51,'Calibri Bold',wine,'center')
  rect(735,1403,766,119,wine);band(str(qty)+' BAGS',1118,1421,62,'#ffffff')
 for slot in range(3,8):
  titles={3:'03-尺寸图（CCT）',4:'04-细节图（XJT）',5:'05-场景图1',6:'06-场景图2',7:'07-场景图3'};begin(key+f'-{slot:02}',titles[slot]);bg(cream)
  if slot in (3,6):
   idx=0 if slot==3 else 4;s=grid('书写台面',2,2 if slot==3 else 3) if pink else grid('花艺环境',3,idx)
   if slot==3:
    sceneplate(s,0,0,1600,1305);bouq(hue,1100,1220,470)
   else:
    # The photographed sleeve sits beneath the held stem. The mouth occludes the inserted length.
    panel=O.fit(s,(1600,1305),res)
    # Extend the actual wood surface below the original photo. The original stem and apron remain intact.
    more=I.new('RGB',(1600,1412));more.paste(panel,(0,0));more.paste(O.flip(panel.crop((0,1198,1600,1305))),(0,1305));add(more,0,0,'花艺师与手持鲜花 · 使用场景')
    sx,sy,sb=(566,397,605) if pink else (368,466,669)
    hh=round((sb-sy)*1305/636);fitobj(hue,sx*1600/780,sb*1305/636,1000,hh,True,'本款实拍 · 袋口遮住正在插入的花茎')
   text('A bouquet for two' if slot==3 else 'Arrange the stems',76,1345 if slot==3 else 1416,85 if slot==3 else 67,'Georgia Regular',wine)
   text('30 cm tall   /   20 cm at the top   /   10 cm at the base' if slot==3 else 'Slide the stems into the open sleeve.',80,1467 if slot==3 else 1510,47 if slot==3 else 43,'Calibri Regular',ink)
  if slot==4:
   sceneplate(grid('书写台面',2,1 if pink else 0),0,0,1600,1600);bouq(hue,466,1420,694,False)
   x,y,w,h=fitobj('flat'+hue,1149,1313,736,806,False,'平铺实拍 · 可手写');tw=round(x+w*.51);text('Happy',tw,round(y+h*.47),49,'Segoe Script Regular','#261a15','center');text("Valentine’s",tw-6,round(y+h*.55),49,'Segoe Script Regular','#261a15','center');text('Day!',tw-15,round(y+h*.63),48,'Segoe Script Regular','#261a15','center')
   rect(0,0,1600,185,cream);text('Make it personal',72,28,85,'Georgia Regular',wine)
  if slot==5:
   for idx,(x,y,w,h,label,loc) in enumerate([(0,0,1600,735,'At the flower market',1),(0,751,792,741,'By the window',2),(808,751,792,741,'On the entry table',3)]):
    im=grid('花艺环境',3,loc)
    if loc==3:
     # The real handles are relaxed. Place the product on an entry table in front of the door.
     im=im.copy();strip=grid('花艺环境',3,2).crop((0,542,660,657)).resize((im.width,round(im.height*.21)),res);im.paste(strip,(0,im.height-strip.height))
    if idx==0:
     if pink:im=O.mirror(im)
     add(O.fit(im,(w,h),res,centering=(.5,1.)),x,y,'花市台面'); 
    else:sceneplate(im,x,y,w,h,flip=pink and loc!=3)
    cx=x+int(w*(.63 if idx==0 else (.62 if loc==2 else .59)));base=y+int(h*.92);bouq(hue,cx,base,int(h*(.41 if idx==0 else .43)))
    tw=[520,365,430][idx];rect(x,y,tw,83,wine);text(label,x+26,y+10,45,'Calibri Regular','#ffffff')
   band('FLOWER BAGS',800,1508,51,wine)
  if slot==7:
   for j,(label,idx) in enumerate([("FOR VALENTINE'S DAY",5),("FOR MOTHER'S DAY",6),('FOR GRADUATION',7),('FOR WEDDING',8)]):
    x=(j%2)*808;y=(j//2)*808;sceneplate(grid('花艺环境',3,idx),x,y,792,692,flip=pink)
    bouq(hue,x+(283 if pink else 504),y+661,237);rect(x,y+692,792,100,wine);band(label,x+396,y+709,49,'#ffffff')
# Transparent gift bags
wine='#7c294f';ink='#47273a';cream='#fff5f5';blush='#f1d7df';designs=['squad','favor','heart','gifts','rainbow','be']
for no in range(1,8):
 begin('1066-'+f'{no:02}',{1:'01-首图（ST）',2:'02-展示图（CCT）',3:'03-颜色数量图',4:'04-细节图（XJT）',5:'05-场景图1',6:'06-场景图2',7:'07-场景图3'}[no]);bg('white' if no==1 else cream)
 if no==1:
  fitobj('heart',442,1134,810,935,True,'爱心环主款');subs=['squad','favor','rainbow','gifts','be']
  for i,k in enumerate(subs):fitobj(k,985+i%2*376,487+i//2*398,344,346,True,'第'+str(i+2)+'款 · '+k)
  fitobj('roll',1353,1300,253,245);fitobj('fill',475,1503,593,292)
 if no==2:
  add(I.open(r'D:/黑伞美工/tmp/gimp-dec04/card-room.png'),0,0,'粉色平桌与自然光')
  # Position a small gift card behind the real clear bag, visible above the crinkle paper.
  add(I.open(r'D:/黑伞美工/tmp/gimp-dec04/card-prop.png'),561,331,'摆拍道具 · 贺卡');fitobj('heart',575,1308,838,850,True,'爱心环款 · 装卡示意')
  rect(1000,223,549,1152,cream)
  full=detail(1066,5,(70,187,492,625),(471,489));add(full,1039,260,'实拍5 · 完整空袋斜侧照');text('Unfilled bag',1046,755,50,'Georgia Regular',wine)
  # The open side fold, seam and its lower corner are all visible in this photograph.
  sourcecard(1066,13,(57,37,574,637),(471,371),1039,857)
  text('Side gusset',1046,1232,50,'Georgia Regular',wine);text('8 cm / 3.15 in deep',1048,1301,38,'Calibri Regular',ink)
  rect(0,0,1600,185,cream);text('Ready to gift',76,23,100,'Georgia Regular',wine);rect(0,1463,1600,137,cream);text('Styling idea  /  Greeting card not included',800,1498,45,'Calibri Regular',ink,'center')
 if no==3:
  text('PRODUCT SIZE',73,42,88,'Georgia Regular',wine);rect(76,183,1450,3,wine)
  fitobj('heart',378,837,576,610);text('16 × 18 × 8 cm',373,842,50,'Calibri Bold',ink,'center');text('6.30 × 7.09 × 3.15 in',373,910,42,'Calibri Regular',ink,'center')
  text('Width × height × depth',373,970,36,'Calibri Regular',wine,'center')
  rect(730,237,3,752,'#dfb9c7');fitobj('roll',899,478,230,215);text('Ribbon roll',1060,260,49,'Georgia Regular',wine);text('1 roll   /   Ø 6 cm',1060,337,45,'Calibri Bold',ink);text('2.36 in diameter',1060,405,41,'Calibri Regular',ink)
  fitobj('fill',899,816,270,176);text('Paper filler',1060,630,50,'Georgia Regular',wine);text('200 g   /   1 pack',1060,707,44,'Calibri Bold',ink);text('24 × 18 × 6.5 cm',1060,774,41,'Calibri Regular',ink);text('9.45 × 7.09 × 2.56 in',1060,836,38,'Calibri Regular',ink)
  rect(0,1050,1600,550,blush);text('6 bags, 1 of each design',800,1083,64,'Georgia Regular',wine,'center')
  for j,k in enumerate(designs):fitobj(k,148+261*j,1496,227,244,True)
 if no==4:
  text('PRODUCT DETAILS',66,47,90,'Georgia Regular',wine);rect(68,188,1462,3,wine)
  for j,(i,box,lab) in enumerate([(11,(120,219,526,506),'Stitched handles'),(7,(57,296,383,595),'Printed front'),(13,(152,234,555,554),'Clear PVC gusset')]):
   xx=67+j*496;sourcecard(1066,i,box,(466,585),xx,244);text(lab,xx,851,45,'Calibri Bold',ink)
  rect(0,972,1600,628,blush);fitobj('gifts',370,1516,495,458);fitobj('be',790,1516,387,423);fitobj('rainbow',1221,1516,481,460)
 if no in (5,6,7):
  sceneplate(grid('闺蜜节环境',2,no-4),0,0,1600,1600 if no!=7 else 1360)
  if no==5:
   fitobj('squad',429,1223,430,457);fitobj('heart',854,1424,553,560);fitobj('favor',1275,1240,423,447)
  if no==6:
   fitobj('gifts',526,1457,553,549);fitobj('rainbow',1086,1488,565,568)
  if no==7:
   fitobj('heart',544,1301,541,523);fitobj('favor',1064,1291,533,518);text("GALENTINE’S DAY",800,1387,69,'Georgia Regular',wine,'center');band('EXQUISITE GIFT BAGS',800,1480,54,wine)
for code,ent in templates.items():
 if not code.startswith('1063-') or not code.endswith('-04'):continue
 layers=ent['layers'];obj=[v for v in layers if v.get('name','') in ('玫瑰使用道具','本款花袋','平铺实拍 · 可手写')]
 layer=I.new('L',(1600,1600))
 for v in obj:
  ob=I.open(v['file']).convert('RGBA');mask=ob.getchannel('A');layer.paste(mask,(v['x']+10,v['y']+17))
 shade=I.new('RGBA',(1600,1600),(64,30,32));shade.putalpha(layer.filter(F.GaussianBlur(15)).point(lambda z:round(z*.22)));f=layout/code/'real-desk-shadow.png';shade.save(f);layers.insert(2,dict(file=str(f),x=0,y=0,name='纸面与桌面接触影'))
(p/'manifest.json').write_text(json.dumps(templates,ensure_ascii=False),encoding='utf8')

