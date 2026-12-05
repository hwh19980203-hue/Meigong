from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFilter as F,ImageEnhance as E,ImageFont
import numpy as np, cv2,json,math
b=Path(__file__).resolve().parent
a=b/'assets'; layouts=b/'layout';layouts.mkdir(exist_ok=True)
out=Path('output/GIMP重制-1057与976/1057');out.mkdir(exist_ok=True,parents=True)
R=I.Resampling.LANCZOS
W=1600; wine='#92283C';ink='#42272b'; rose='#aa334c';green='#27493d';milk='#fff5e5'
scenes={};layers=[]; counter=0
def clear(slot,title):
 global layers,counter,di
 layers=[];counter=0;di=layouts/('%02d'%slot);di.mkdir(exist_ok=True);scenes[str(slot)]={'title':title,'layers':layers}
def put(im,x=0,y=0,name='图层',sharp=False):
 global counter
 counter+=1;im=im.convert('RGBA'); bb=im.getbbox()
 if not bb:return
 im=im.crop(bb);x+=bb[0];y+=bb[1]
 path=di/('%03d.png'%counter);im.save(path,compress_level=3)
 layers.append(dict(file=str(path.resolve()),name=name,x=round(x),y=round(y),sharp=sharp))
def blank():return I.new('RGBA',(W,W))
def bg(col):put(I.new('RGB',(W,W),col),name='底色')
def text(t,x,y,size,face,col,align='left'):
 layers.append(dict(text=t,x=x,y=y,size=size,font=face,color=col,align=align))
def shape(draw,name):
 z=blank();draw(D.Draw(z));put(z,name=name)
def rect(box,c,name): shape(lambda d:d.rectangle(box,fill=c),name)
def line(pts,col,width,name):shape(lambda d:d.line(pts,fill=col,width=width),name)
def asset(n):return I.open(a/(n+'.png')).convert('RGBA')
def contain(im,wh):return O.contain(im,tuple(map(round,wh)),R)
def rotate(im,deg):
 if not deg:return im
 q=im.rotate(deg,I.Resampling.BICUBIC,expand=True);return q.crop(q.getbbox())
def obj(im,cx,cy,wh,name,angle=0,shadow=True,sharp=False):
 q=contain(rotate(im,angle),wh);x=round(cx-q.width/2);y=round(cy-q.height/2)
 if shadow:
  pad=32;z=I.new('RGBA',(q.width+pad*2,q.height+pad*2))
  mask=I.new('L',z.size);mask.paste(q.getchannel('A'),(pad+5,pad+11));mask=mask.filter(F.GaussianBlur(8)).point(lambda v:round(v*.16));z.paste('#3d2423',(0,0,*z.size));z.putalpha(mask);put(z,x-pad,y-pad,name+' · 投影')
 put(q,x,y,name,sharp);return (x,y,q.width,q.height)
colors=['玫红','蓝','紫','彩黄','大红','浅粉']
def sock(i,*args,**kw):return obj(asset('sock%d'%i),*args,**kw,sharp=True)
def field(im,box,name,fit=True):
 x,y,r,d=box;q=O.fit(im,(r-x,d-y),method=R) if fit else im.resize((r-x,d-y),R);put(q,x,y,name)
p=I.open(next(Path('raw/assets/generated/1057').glob('*four-empty*'))).convert('RGB')
def tile(im,c,r):
 w,h=im.size;return im.crop((c*w//2+9,r*h//2+9,(c+1)*w//2-9,(r+1)*h//2-9))
desk,reader,oak,wood=[tile(p,c,r) for c,r in [(0,0),(1,0),(0,1),(1,1)]]
extra=list(Path('raw/assets/generated/1057').glob('*hand-and*'));p2=I.open(extra[0]).convert('RGB') if extra else p
hands,boy,legs,craft=[tile(p2,c,r) for c,r in [(0,0),(1,0),(0,1),(1,1)]]
def vignette(col,edge=0.12):
 yy,xx=np.indices((W,W));alpha=np.uint8(255*edge*np.clip(((xx-710)/1000)**2+((yy-650)/1000)**2,0,1))
 z=I.new('RGBA',(W,W),col);z.putalpha(I.fromarray(alpha));put(z,name='边缘柔光')
def tint(c,opacity,box=(0,0,1600,1600)):
 rgb=I.new('RGBA',(box[2]-box[0],box[3]-box[1]),c);rgb.putalpha(int(opacity*255));put(rgb,box[0],box[1],'环境调色')
def medal(background,cx,cy,diam,name):
 im=O.fit(background,(diam,diam),method=R).convert('RGBA');m=I.new('L',(diam,diam));D.Draw(m).ellipse((1,1,diam-2,diam-2),fill='white');im.putalpha(m)
 shape(lambda d:d.ellipse((cx-diam//2-6,cy-diam//2-6,cx+diam//2+6,cy+diam//2+6),fill='#fff6e3'),name+' · 描边')
 put(im,cx-diam//2,cy-diam//2,name)
def foot_pair(col):
 one=asset('sock%d'%col);w,h=one.size
 # The source toes point to the left; both pieces retain their photographed profiles.
 return one
def pair(i,cx,cy,w,h):
 for back in [True,False]:
  q=asset('sock%d'%i)
  if back:
   z=E.Brightness(q.convert('RGB')).enhance(.865);z.putalpha(q.getchannel('A'));q=z
  obj(q,cx+(w*.151 if back else -w*.144),cy+(-h*.066 if back else h*.026),(w*.77,h*.93),'%s · %s袜'%(colors[i],'后' if back else '前'),3 if back else 4,True,True)
def film():
 v=I.open(next(Path('raw/assets/generated').glob('*v18*'))).convert('RGB');s=v.width/720
 cor=np.float32([(158,625),(216,528),(298,554),(234,660)])*s;to=np.float32([(0,358),(0,0),(252,0),(252,358)])
 f=cv2.warpPerspective(np.asarray(v),cv2.getPerspectiveTransform(cor,to),(253,359));val=f.mean(2);sat=f.max(2).astype(float)-f.min(2);yy,xx=np.indices(sat.shape);edge=np.minimum.reduce([yy,xx,358-yy,252-xx])
 mask=np.uint8(np.clip((252-val)*1.4+10,0,100)*np.clip(1-edge/35,0,1)*np.clip((38-sat)/20,0,1))
 # Narrow film seals and irregular specular creases distinguish clear OPP from a rigid frame.
 q=I.new('RGBA',(253,359),'#9ba2a4');q.putalpha(I.fromarray(np.uint8(mask*.41)))
 d=D.Draw(q)
 for pts,c in [([(4,3),(246,5),(248,350),(12,353),(4,3)],(179,185,188,91)), ([(8,6),(13,120),(27,147),(14,101)],(219,223,225,129)), ([(243,2),(231,62),(207,94),(226,51)],(210,216,218,113)), ([(247,352),(226,317),(204,303),(228,325)],(211,215,218,144)), ([(12,350),(37,343),(57,309)],(203,209,212,107))]:
  d.line(pts,fill=c,width=2)
 return q
clear(1,'首图（ST）');bg('#ffffff')
obj(asset('packed4'),351,645,(675,1145),'红色礼品 · 包装与卷制示意',shadow=False)
for i,cx,cy,sw,sh in [(0,898,320,395,512),(1,1332,319,401,514),(2,887,856,416,521),(5,1309,857,420,523),(3,1310,1337,425,435)]:pair(i,cx,cy,sw,sh)
# Five unused accessory groups remain visible beside the one packed red pair.
for j,i in enumerate([2,1,0,5,3]):
 cx=102+j*211
 obj(film(),cx+22,1359,(220,313),'备用透明袋 %d'%(j+1),angle=-7,shadow=False)
 obj(asset('paper%d'%i),cx+26,1334,(205,101),'备用波点纸托 %d'%(j+1),angle=8,sharp=True)
 obj(asset('bow'),cx+24,1415,(167,79),'备用粉色拉花 %d'%(j+1),angle=-4,sharp=True)
clear(2,'尺寸图（CCT）');field(wood,(0,0,1600,1600),'柔光白木与枝叶');tint('#fff7e9',.58)
text('SIZE INFORMATION',800,66,89,'Georgia Bold',wine,'center')
line([(125,206),(1475,206)],'#cba697',3,'细分隔线')
# Size card separates body measurements from packaging.
rect((82,346,660,1394),'#f3e8db','暖米色尺寸栏')
text('Sock height',130,432,51,'Calibri Regular',ink)
text('30 cm',124,487,111,'Georgia Regular',green)
text('11.81 in',134,636,46,'Calibri Regular',ink)
line([(137,746),(583,746)],'#c7aaa0',3,'尺寸栏分隔')
text('Sock width',130,821,51,'Calibri Regular',ink)
text('8 cm',124,875,111,'Georgia Regular',green)
text('3.15 in',134,1021,46,'Calibri Regular',ink)
text('One size',133,1232,47,'Georgia Italic',wine)
sock(4,1050,832,(848,1070),'大红袜 · 实拍尺寸展示',angle=2)
text('6 pairs  /  6 colours',1093,1430,51,'Calibri Bold',green,'center')
clear(3,'细节图（XJT）')
yy,xx=np.indices((W,W));t=np.clip(.23+.6*xx/W+.19*yy/W,0,1);c0=np.array([255,246,237]);c1=np.array([246,197,205]);put(I.fromarray(np.uint8(c0+(c1-c0)*t[:,:,None])),name='浅粉渐变')
z=blank();d=D.Draw(z)
for x,y,sz in [(70,425,62),(528,918,65),(1510,1150,95),(1445,290,43),(747,1370,69),(140,1388,45),(586,390,31)]:
 pts=[(x+sz*math.sin(k)**3,y-sz*(13*math.cos(k)-5*math.cos(2*k)-2*math.cos(3*k)-math.cos(4*k))/16) for k in np.linspace(0,2*np.pi,100)];d.polygon(pts,fill=(255,255,255,77))
put(z.filter(F.GaussianBlur(2)),name='爱心柔光')
text('CUPCAKE DIY GIFT SOCKS',800,62,82,'Georgia Bold',wine,'center')
text('Women’s US 5–10   •   Hand washing recommended',800,180,44,'Calibri Regular',ink,'center')
sock(4,1125,918,(875,1080),'大红花纱 · 主体',angle=-5)
red=asset('sock4');wr,hr=red.size
for cy,box,t1,t2 in [(478,(.69,0,.998,.23),'Pom-pom','design'),(850,(.42,0,.81,.20),'Stretchy','cuff'),(1222,(.34,.42,.67,.66),'Soft plush','fabric')]:
 patch=red.crop(tuple(round(v*(wr if k%2==0 else hr)) for k,v in enumerate(box)))
 base=I.new('RGBA',patch.size,'#f9e3dc');base.alpha_composite(patch)
 medal(base,218,cy,265,'圆形细节 · '+t1);text(t1,390,cy-76,54,'Georgia Bold',wine);text(t2,390,cy-7,48,'Calibri Regular',ink)
def ground(cx,base,width,trail=0):
 z=I.new('RGBA',(int(width*1.65),int(width*.38)));d=D.Draw(z)
 h=z.height;d.ellipse((width*.25,h*.26,width*1.22,h*.72),fill=(62,35,25,74))
 d.ellipse((width*.50,h*.29,width*1.49,h*.65),fill=(71,42,29,55))
 z=z.filter(F.GaussianBlur(max(3,width*.033)));put(z,int(cx-width*.83),int(base-h*.46),'桌面接触影与侧投影')
def fitted(i,mirror=False):
 from scipy.spatial import Delaunay
 src=asset('sock%d'%i).resize((480,680),R)
 sp=np.float32([(53,7),(68,8),(82,7),(88,0),(98,4),(94,15),(88,27),(98,45),(80,57),(60,80),(46,94),(31,99),(13,98),(1,89),(8,73),(27,56),(44,43),(48,25),(68,28),(65,51),(39,71),(24,88)])
 dp=np.float32([(51,6),(69,5),(84,6),(89,0),(98,4),(95,13),(91,41),(96,80),(97,95),(71,98),(45,99),(26,99),(10,98),(1,94),(3,86),(18,78),(43,67),(48,40),(71,39),(69,71),(38,84),(20,91)])
 # Extend the mesh outside the fabric edge to preserve its alpha falloff.
 ext=np.float32([(-8,-8),(108,-8),(-8,108),(108,108)])
 sp=np.vstack([sp,ext]);dp=np.vstack([dp,ext]);sp*=np.float32([4.79,6.79]);dp*=np.float32([4.79,6.79])
 target=np.zeros((680,480,4),np.uint8);pixels=np.array(src)
 for idx in Delaunay(sp).simplices:
  s=sp[idx];d=dp[idx];M=cv2.getAffineTransform(s,d);bb=cv2.boundingRect(d);x=max(0,bb[0]);y=max(0,bb[1]);r=min(480,bb[0]+bb[2]);bot=min(680,bb[1]+bb[3])
  if r<=x or bot<=y:continue
  M[:,2]-=[x,y];q=cv2.warpAffine(pixels,M,(r-x,bot-y),flags=cv2.INTER_CUBIC);m=np.zeros((bot-y,r-x),np.uint8);cv2.fillConvexPoly(m,np.int32(np.rint(d-[x,y])),255)
  target[y:bot,x:r][m>0]=q[m>0]
 im=I.fromarray(target);return O.mirror(im) if mirror else im
def look_on(base,which):
 bg=base.copy().convert('RGBA').resize((900,900),R)
 boxes=([(389,345,704,729),(249,375,638,804)] if which=='adult' else [(245,632,438,808),(258,692,466,883)])
 indices=(4,4) if which=='adult' else (1,1)
 for i,box in zip(indices,boxes):
  x,y,r,d=box;q=fitted(i,which=='adult').resize((r-x,d-y),R);bg.alpha_composite(q,(x,y))
 return bg
clear(4,'场景图1');field(oak,(0,0,1600,1600),'圣诞原木礼品桌')
shade=I.new('RGBA',(W,450),'#18392d');shade.putalpha(I.fromarray(np.uint8(np.tile(185*np.clip(1-np.arange(450)/450,0,1)**1.2,(W,1)).T)));put(shade,name='标题区深绿柔光')
text('CHRISTMAS CUPCAKE SOCKS',810,55,76,'Georgia Bold','#fff5df','center')
medal(look_on(legs,'adult').crop((125,188,818,881)),254,438,330,'穿着效果 · 本款红袜贴合示意')
for i,cx,cy,sw,sh in [(1,654,827,340,594),(4,1075,730,426,717),(3,1400,887,278,508)]:
 ground(cx,cy+sh*.47,sw*.76)
 obj(asset('packed%d'%i),cx,cy,(sw,sh),colors[i]+' · 装袋礼品',sharp=False)
sock(2,405,1234,(620,349),'展开的紫色袜',angle=-55)
for i,cx,cy,s in [(5,1006,1233,313),(0,1270,1298,298)]:
 ground(cx,cy+s*.46,s*.91)
 obj(asset('cup%d'%i),cx,cy,(s,s),colors[i]+' · 卷制纸杯')
clear(5,'场景图2');field(wood,(0,0,1600,1600),'白木纹 · 花艺');tint('#fff7ed',.14)
for i,cx,cy,deg in [(2,383,390,-9),(4,795,345,9),(3,1223,344,18),(1,405,915,-13),(0,829,907,5),(5,1234,875,17)]:
 sock(i,cx,cy,(440,551),colors[i]+' · 绒面平铺',angle=deg)
rect((0,1240,1600,1600),'#f5d7da','粉色通栏')
text('BEST',76,1260,92,'Georgia Bold',wine);text('GIFT',76,1364,92,'Georgia Bold',wine)
line([(420,1300),(420,1515)],'#bc7d86',3,'文案分隔')
text('Women’s fuzzy fluffy socks are mixed with',476,1282,48,'Calibri Regular',ink)
text('different color prints, which are very cute and',476,1345,48,'Calibri Regular',ink)
text('interesting. They are a great gift choice for',476,1408,48,'Calibri Regular',ink)
text('family and friends.',476,1471,48,'Calibri Regular',ink)
clear(6,'场景图3');bg('#f6eadc')
field(hands,(0,0,790,790),'教室 · 三位小朋友')
# Match top edges to the three photographed pinching hands, at different heights.
for j,(x,y,i) in enumerate([(145,292,0),(368,294,3),(634,323,2)]):
 obj(asset('packed%d'%i),x,y+101,(104,185),'手持礼品 %d'%(j+1),shadow=False)
field(oak,(805,0,1600,790),'组装款 · 圣诞桌')
field(wood,(0,805,790,1600),'六款平铺 · 白木桌')
for j,i in enumerate([2,1,0,4,3,5]):
 col=j%3;row=j//3
 obj(asset('packed%d'%i),953+col*236,217+row*335,(188,305),colors[i]+' · 陈列礼品',angle=0)
 obj(asset('packed%d'%i),140+col*251,1019+row*340,(180,295),colors[i]+' · 平放礼品',angle=[-12,6,12][col])
field(look_on(boy,'boy'),(805,805,1600,1600),'阅读男孩 · 本款蓝袜穿着示意')
clear(7,'场景图4');field(craft,(0,0,1600,1600),'浅粉手作桌 · 胶带与剪刀')
rect((207,65,1410,221),(255,239,236,231),'标题衬底')
text('Enjoy the DIY process',810,80,82,'Georgia Bold',wine,'center')
def card(cx,cy):
 shape(lambda d:d.rounded_rectangle((cx-328,cy-285,cx+328,cy+282),radius=32,fill=(255,249,242,229),outline='#ebc3bd',width=2),'步骤底卡')
for x,y in [(434,572),(1168,572),(434,1210),(1168,1210)]:card(x,y)
# Construct an open paper sleeve from the same red dotted wrapper.
cup=asset('cup4');band=cup.crop((0,190,cup.width,cup.height));sleeve=I.new('RGBA',(360,260));d=D.Draw(sleeve);d.ellipse((18,12,338,93),fill='#cd8d88',outline='#b86d68',width=4);d.ellipse((33,22,323,77),fill='#f2ded7')
sleeve.alpha_composite(band.resize((340,194),R),(8,48));d=D.Draw(sleeve);d.polygon([(222,54),(256,52),(266,185),(229,191)],fill=(255,223,215,123),outline=(244,220,213,195))
obj(asset('sleeve'),432,516,(430,286),'红波点纸托 · 搭接胶带示意')
roll=asset('cup4').crop((0,0,330,205));obj(asset('roll'),1167,515,(380,272),'大红毛绒 · 卷制示意')
obj(asset('cup4'),433,1145,(307,315),'卷制后放入纸托')
obj(asset('packed4'),1168,1140,(261,365),'透明袋与粉色丝带')
for k,(x,y,msg1,msg2) in enumerate([(434,681,'Secure the cup','with tape.'),(1168,681,'Roll the sock into','a cake shape.'),(434,1320,'Stuff the sock','into the cup.'),(1168,1320,'Place in a clear bag','and tie the ribbon.')]):
 shape(lambda d:d.ellipse((x-305,y-358,x-240,y-293),fill=wine),'步骤号底')
 text(str(k+1),x-272,y-359,42,'Georgia Bold','#fff9ed','center')
 text(msg1,x,y,47,'Georgia Bold',wine,'center');text(msg2,x,y+62,47,'Calibri Regular',ink,'center')
(b/'spec.json').write_text(json.dumps(scenes,ensure_ascii=False),encoding='utf8')
# Draw a layout proof using the same fonts and glyph sizes for rapid structural inspection.
fm={'Georgia Bold':'georgiab.ttf','Georgia Regular':'georgia.ttf','Georgia Italic':'georgiai.ttf','Calibri Bold':'calibrib.ttf','Calibri Regular':'calibri.ttf'}
grid=I.new('RGB',(1200,600),'#ded8d3')
for no,v in scenes.items():
 im=I.new('RGBA',(W,W))
 for l in v['layers']:
  if 'file' in l: im.alpha_composite(I.open(l['file']),(l['x'],l['y']))
  else:
   dr=D.Draw(im);f=ImageFont.truetype('C:/Windows/Fonts/'+fm[l['font']],l['size']);dr.text((l['x'],l['y']),l['text'],font=f,fill=l['color'],anchor='ma' if l['align']=='center' else 'la')
 im.convert('RGB').resize((750,750),R).save(b/(no+'-proof.jpg'),quality=90)
 i=int(no)-1;grid.paste(im.convert('RGB').resize((300,300),R),((i%4)*300,(i//4)*300))
grid.save(b/'previews.jpg',quality=92)
