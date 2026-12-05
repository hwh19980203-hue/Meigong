from pathlib import Path
import json, math, runpy, sys
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageOps
root=Path('tmp/1071-main'); w=root/'gimp-r19'; a=Path('raw/assets/generated/1071')
prev=sorted(Path('output/amazon-image-jobs/1071-24套2027羊年项链/R18-七图审阅').glob('*.jpg'))
res=Image.Resampling.LANCZOS
photo=lambda name:Image.open(root/(name+'.png')).convert('RGBA')
r11=runpy.run_path(str(root/'suite-r11.py')); gold=r11['attachment_gold']
bag=gold(photo('bag-14'),'bag-14.png'); front=gold(photo('bag-1'),'bag-1.png')
side=gold(photo('bag-9-r1'),'bag-9-r1.png'); chain=gold(photo('necklace-27-r3'))
opaque=photo('suite-r11/detail-opaque'); transparent=photo('suite-r11/detail-transparent')
s={};script=(root/'compose-r10-double-arc.py').read_text('utf-8-sig').split('with Image.open(before)')[0];exec(script,s)
mainchain=s['tidy_loop'](chain)
manifest={}
def start(n,bg):
 global stack
 stack=[];manifest[str(n)]=stack;layer('背景',bg,(0,0))
def layer(name,im,pos):
 i=len(stack); path=w/('s%02d-%02d.png'%(len(manifest),i));im.save(path)
 stack.append({'name':name,'file':str(path.absolute()),'x':round(pos[0]),'y':round(pos[1])})
def text(t,font,size,x,y,color,align='left'):
 stack.append(dict(text=t,font=font,size=size,x=x,y=y,color=color,align=align))
def object_at(name,im,point,target,scale,angle=0,shadow=.16):
 # A fixed photographic object is transformed as one piece, with its attachment intact.
 tile=im.resize((round(im.width*scale),round(im.height*scale)),res)
 tile=tile.rotate(angle,Image.Resampling.BICUBIC,expand=True) if angle else tile
 t=math.radians(angle);dx=(point[0]-im.width*.5)*scale;dy=(point[1]-im.height*.5)*scale
 x=target[0]-tile.width/2-dx*math.cos(t)-dy*math.sin(t)
 y=target[1]-tile.height/2+dx*math.sin(t)-dy*math.cos(t)
 pad=24; sh=Image.new('RGBA',(tile.width+2*pad,tile.height+2*pad),(60,35,22,0));m=sh.getchannel('A');m.paste(tile.getchannel('A'),(pad+3,pad+5));sh.putalpha(m.filter(ImageFilter.GaussianBlur(4)).point(lambda u:round(u*shadow)))
 sh.alpha_composite(tile,(pad,pad));layer(name,sh,(x-pad,y-pad))
start(1,Image.new('RGB',(1600,1600),'white'))
for row,(count,x0,dx,y,angle) in enumerate(((12,178,65,382,16),(11,160,68,748,-6))):
 for i in range(count):
  object_at('项链 %02d · 实拍27'%((12 if row else 0)+i+1),mainchain,(109,1405),(x0+dx*i,y+(0,1,0,-1,0,2)[i%6]),.229,angle+(-2,1,3,-2,2,1)[(i+row)%6],.055)
for row,(x0,yy) in enumerate(((154,965),(168,1218))):
 for i in range(10):
  object_at('束口袋 %02d · 实拍14'%(10*row+i+1),bag,(567,588),(x0+70*i,yy+i*.6),.211,-1+(0,-3,3,0,3,-1)[i%6]*.38)
for k,xy in enumerate(((1220,1350),(1190,1304),(1160,1258))):
 object_at('侧放礼袋 %d · 实拍9'%(21+k),side,(side.width*.52,side.height*.5),xy,.378,10)
object_at('展开礼袋 24 · 实拍1',front,(464,566),(1197,1050),.498,4)
object_at('完整项链 24 · 实拍27',mainchain,(109,1405),(1390,1340),.895,10,.11)
# Size card. Calibrate only the bodies so the drawstring tails do not count toward bag height.
start(2,Image.new('RGB',(1600,1600),'#fbf8f1'))
ink='#5b211b';dark='#322724'
text('24 Necklace Gift Sets','Georgia Bold',85,800,37,ink,'center')
text('24 adjustable necklaces  +  24 velvet bags','Segoe UI Semibold',49,800,151,dark,'center')
bg=Image.new('RGBA',(1600,1600));d=ImageDraw.Draw(bg)
d.line((78,247,1522,247),fill='#c6ad8b',width=3)
d.line((78,1134,1522,1134),fill='#c6ad8b',width=3)
layer('分隔线',bg,(0,0))
# Isolate the 4 cm casing with its clear eyelet; retain a short length of photographed thread.
pend=opaque.crop((413,945,1003,1668))
object_at('吊坠 · 实拍22',pend,(295,360),(439,619),.282,0,.13)
object_at('束口袋 · 实拍14',bag,(568,447),(1119,491),.49,0,.12)
for x,label,metric,inch in [(439,'Goat pendant','3.5 × 4 cm','1.38 × 1.57 in'),(1119,'Velvet bag','7 × 9.5 cm','2.76 × 3.74 in')]:
 for t,font,size,y,c in [(label,'Georgia Regular',48,858,ink),(metric,'Segoe UI Bold',61,929,dark),(inch,'Segoe UI Semibold',46,1020,dark)]:
  text(t,font,size,x,y,c,'center')
orig=Image.open(prev[1])
for i,(title,x) in enumerate([('2027 zodiac',77),('Adjustable cord',570),('Pouch included',1063)]):
 ox=77+i*490; tile=ImageOps.fit(orig.crop((ox+4,1154,ox+456,1450)),(460,254),res)
 layer(title+' · 实拍细节',tile,(x,1173));text(title,'Segoe UI Bold',42,x+230,1451,ink,'center')
# Tabletop with real pouches and an entire matching necklace, using an existing empty set.
wood=Image.open(next((a/'suite-r12').glob('*03-bg.jpg'))).convert('RGB').resize((1600,1600),res)
pix=np.asarray(wood).astype(float);rgb=np.uint8(np.clip(255*(pix/255)**.76,0,255));start(3,Image.fromarray(rgb))
# Translucent clear casing on a darker surface.
cc=np.asarray(chain).copy(); R,G,B=cc[:,:,:3].astype(float).transpose(2,0,1);Y=np.indices(R.shape)[0]
clear=np.clip((33-(R-B))/23,0,1)*np.clip((R-115)/80,0,1)*(Y>1240)
cc[:,:,3]=np.uint8(cc[:,:,3]*(1-.62*clear));scenechain=Image.fromarray(cc)
object_at('束口礼袋 · 实拍14',bag,(567,446),(1080,821),.75,-9,.40)
object_at('整条项链 · 实拍27',scenechain,(109,1405),(466,1272),.88,-17,.35)
def maskpoly(coords):
 m=Image.new('L',(1024,1024));ImageDraw.Draw(m).polygon(coords,fill=255);return np.array(m)
def erase(im,polys,radius):
 a=np.array(im);m=np.maximum.reduce([maskpoly(o) for o in polys]);m=cv2.dilate(m,np.ones((5,5),np.uint8))
 healed=cv2.inpaint(a,m,radius,cv2.INPAINT_TELEA);return Image.fromarray(healed)
def restore_hands(src,polygons,n):
 m=np.maximum.reduce([maskpoly(o) for o in polygons]);rgb=np.array(src);hsv=cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV)
 # Keep the fingers' photographed boundaries while suppressing the original red and gold bag.
 h,s,v=cv2.split(hsv);sel=((h<20)&(s<155)&(v>58))|((s<70)&(v>168))
 alpha=np.uint8(sel)*m;rgba=src.convert('RGBA');rgba.putalpha(Image.fromarray(alpha).filter(ImageFilter.GaussianBlur(.48)));box=rgba.getbbox()
 if box:
  tile=rgba.crop(box);layer('原场景手指遮挡',tile.resize((round(tile.width*1.5625),round(tile.height*1.5625)),res),(box[0]*1.5625,box[1]*1.5625))
im=Image.open(prev[3]).convert('RGB').resize((1024,1024),res)
cord_poly=[(39,761),(68,715),(142,683),(246,687),(357,717),(398,759),(407,790),(386,801),(406,853),(447,881),(492,896),(558,907),(600,888),(690,890),(725,927),(713,980),(653,1000),(585,987),(554,953),(483,933),(417,920),(352,899),(267,889),(157,876),(69,842),(37,810)]
# Inpaint the original object and its shadow; preserve the linen inside the loop.
m=maskpoly(cord_poly);A=np.array(im);R,G,B=A.astype(float).transpose(2,0,1);Y,X=np.indices(R.shape)
obj=(((R>1.28*G)&(G<130))|((X>561)&(Y>884)))&(m>0)
new=cv2.dilate(np.uint8(obj)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(25,25)))
area=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(55,55)))
small=cv2.resize(A,(128,128),interpolation=cv2.INTER_AREA)
low=cv2.resize(cv2.inpaint(small,cv2.resize(area,(128,128),interpolation=cv2.INTER_AREA),6,cv2.INPAINT_TELEA),(1024,1024),interpolation=cv2.INTER_CUBIC).astype(float)
linen=A[912:1024,0:360].astype(float)
grain=linen-cv2.GaussianBlur(linen,(0,0),8)
grain=np.concatenate((grain,grain[:,::-1]),axis=1);grain=np.concatenate((grain,grain[::-1]),axis=0)
ys,xs=np.indices(area.shape);replacement=low+grain[ys%grain.shape[0],xs%grain.shape[1]]
blend=cv2.GaussianBlur(area.astype(float)/255,(0,0),5)[:,:,None]
clean=Image.fromarray(np.uint8(np.clip(A*(1-blend)+replacement*blend,0,255)))
start(4,clean.resize((1600,1600),res))
object_at('桌面完整项链 · 实拍27',scenechain,(109,1405),(982,1488),.635,70,.32)
# Each hand-held closed pouch uses one intact photo. Only the photograph of the fingers overlaps it.
configs={
5:((751,448),.333,0,[(618,544),(620,472),(648,394),(690,351),(684,302),(826,301),(828,344),(864,375),(887,447),(891,548),(864,548),(849,538),(854,598),(649,607),(650,548)], [[(816,527),(835,525),(863,540),(887,556),(886,587),(844,573),(814,550)],[(813,585),(847,568),(878,577),(900,601),(871,621),(833,615),(804,623)]]),
6:((425,674),.336,-2,[(251,890),(258,813),(294,673),(319,610),(350,580),(340,530),(420,521),(515,525),(518,568),(501,592),(551,615),(600,695),(603,812),(583,842),(528,846),(490,829),(436,820),(375,826),(331,829),(299,841),(292,900),(260,906)], [[(202,586),(235,554),(267,541),(296,539),(326,518),(366,514),(378,525),(372,539),(353,547),(340,549),(352,570),(352,588),(332,604),(309,621),(286,635),(230,646)],[(271,826),(284,815),(310,811),(350,820),(389,822),(420,825),(430,810),(446,805),(471,808),(526,822),(570,823),(619,836),(639,866),(624,909),(414,902),(277,850)]]),
7:((536,581),.265,0,[(420,689),(422,649),(440,582),(468,532),(491,513),(477,464),(543,456),(607,467),(590,513),(622,537),(644,592),(648,673),(633,688),(613,680),(610,700),(448,709),(447,689)], [[(422,447),(451,441),(473,443),(491,452),(506,471),(508,490),(500,498),(486,476),(467,468)],[(449,465),(471,465),(489,475),(501,490),(505,501),(495,515),(482,519),(455,514)],[(403,676),(425,680),(451,691),(499,699),(512,701),(518,689),(548,683),(583,685),(608,686),(635,679),(664,685),(693,707),(680,749),(475,743),(414,719)]])}
for n,(target,scale,angle,erase_poly,fingers) in configs.items():
 im=Image.open(prev[n-1]).convert('RGB').resize((1024,1024),res)
 rgb=np.array(im);h,sat,v=cv2.split(cv2.cvtColor(rgb,cv2.COLOR_RGB2HSV))
 skin=((h<20)&(sat<150)&(v>55))|((sat<60)&(v>166))
 remove=maskpoly(erase_poly)
 # Preserve the original hand surfaces anywhere the old bag was already occluded.
 if n==6:
  target=(398,678);scale=.348
  palm=[(285,828),(304,823),(333,825),(386,828),(419,829),(430,817),(443,809),(461,806),(489,810),(529,821),(555,825),(593,823),(620,828),(651,851),(657,923),(280,923)]
  oldcord=[(262,898),(266,856),(264,811),(267,768),(277,711),(288,669),(313,626),(335,602),(347,610),(323,645),(301,689),(289,753),(281,814),(282,857),(299,872),(298,909)]
  remove=np.maximum(remove,maskpoly(oldcord))
  fingers=[[(260,517),(331,509),(363,510),(376,518),(377,533),(368,538),(344,549),(342,557),(348,571),(360,584),(367,588),(364,597),(346,606),(323,612),(300,610),(272,588)],palm]
 elif n==7:
  palm=[(394,691),(407,680),(421,675),(434,679),(446,687),(456,692),(487,697),(508,701),(519,692),(533,687),(550,687),(573,689),(601,693),(619,686),(633,681),(655,680),(680,694),(693,752),(390,750)]
  fingers=[[(410,446),(453,432),(479,435),(495,445),(499,455),(489,466),(480,466),(492,470),(503,485),(506,497),(500,506),(490,513),(470,514),(450,516),(419,504)],palm]
 protect=np.maximum.reduce([maskpoly(o) for o in fingers])
 remove[(protect>0)&skin]=0
 restored=Image.fromarray(cv2.inpaint(rgb,remove,5,cv2.INPAINT_TELEA))
 if n==6:
  # Start from the original wrist and brocade. Heal only the two old narrow drawstrings.
  left=[(347,599),(327,618),(312,639),(299,661),(287,695),(279,733),(273,771),(270,805),(271,839),(278,866),(281,886)]
  right=[(506,604),(530,614),(550,630),(569,653),(582,680),(590,710),(595,743),(591,778),(581,810)]
  wire=Image.new('L',im.size);wd=ImageDraw.Draw(wire)
  for line in [left,right]:wd.line(line,fill=255,width=28,joint='curve')
  wd.ellipse((262,863,301,910),fill=255);wd.ellipse((554,798,598,831),fill=255)
  wm=np.array(wire)
  # Restrict the broad strokes to gold; neighbouring skin and velvet stay intact.
  goldpix=(h>=11)&(h<=36)&(sat>51)&(v>90)
  wm=cv2.dilate(wm,np.ones((7,7),np.uint8))
  cleaned=cv2.inpaint(rgb,wm,5,cv2.INPAINT_TELEA)
  bod=maskpoly([(343,539),(371,530),(400,522),(422,531),(445,527),(472,525),(514,538),(504,561),(491,593),(511,608),(529,639),(544,681),(556,736),(568,798),(568,821),(500,825),(451,807),(425,817),(420,832),(331,828),(310,819),(287,821),(294,754),(305,693),(315,650),(329,614),(347,601),(346,579)])
  # Restore the underlying garment from clean, similarly lit brocade of this same shoulder.
  ys,xs=np.indices(bod.shape)
  # This rectangular swatch contains only red brocade. Mirror its boundaries to avoid seams.
  sw=rgb[518:752,816:975];sw=np.concatenate([sw,sw[:,::-1]],1);sw=np.concatenate([sw,sw[::-1]],0)
  donor=sw[(ys-520)%sw.shape[0],(xs-337)%sw.shape[1]]
  ropezone=maskpoly([(492,587),(522,598),(551,615),(577,637),(601,673),(612,706),(615,746),(609,785),(591,822),(559,823),(552,802),(559,789),(561,766),(553,723),(543,697),(532,661),(509,633),(491,619)])
  bod=np.maximum(bod,ropezone)
  donor=donor.astype(float)
  # Fit the tone to the adjacent lit clothing, keeping skin and the former bag out of the estimate.
  redfield=(rgb[:,:,0].astype(float)>2.65*(rgb[:,:,1].astype(float)+2))&(rgb[:,:,0].astype(float)>2.28*(rgb[:,:,2].astype(float)+2))
  support=(redfield&(cv2.dilate(bod,np.ones((33,33),np.uint8))==0)&(xs>305)&(ys>435)&(ys<832)).astype(float)
  weight=cv2.GaussianBlur(support,(0,0),35)
  smoothfield=cv2.GaussianBlur(rgb.astype(float)*support[:,:,None],(0,0),35)/np.maximum(weight[:,:,None],.00001)
  valid=weight>.002
  smoothfield[~valid]=[130,12,23]
  texture=donor-cv2.GaussianBlur(donor,(0,0),4)
  donor=np.clip(smoothfield+.28*texture,0,255)
  fade=cv2.GaussianBlur(cv2.dilate(bod,np.ones((9,9),np.uint8)).astype(float)/255,(0,0),4)[:,:,None]
  keep=maskpoly(fingers[0])*(skin.astype('uint8'));fade*=1-keep[:,:,None]/255.
  cleaned=np.uint8(cleaned*(1-fade)+donor*fade)
  restored=Image.fromarray(cleaned)
 if n==7:
  target=(536,593)
  # The receiving palm's silhouette is available below the original pouch. Keep every original skin pixel there.
  yy,xx=np.indices(skin.shape)
  edge=np.interp(xx,[394,410,425,447,468,490,509,522,535,550,575,600,618,631,650],[695,680,677,689,696,699,702,693,687,687,690,692,687,682,684])
  keep=(xx>=392)&(xx<=657)&(yy>=edge)&(yy<759)
  arr=np.array(restored);arr[keep]=rgb[keep]
  lip=(xx>448)&(xx<623)&(yy>=edge-7)&(yy<edge+3)
  arr[lip]=rgb[(yy+10)[lip],xx[lip]];restored=Image.fromarray(arr)
 start(n,restored.resize((1600,1600),res))
 data=np.array(bag).copy();by,bx=np.indices(data.shape[:2]);fac=.90+.065*(1-bx/bag.width)+.024*np.cos(by/430)
 data[:,:,:3]=np.uint8(np.clip(data[:,:,:3]*fac[:,:,None]*np.array([1.015,1.,.965]),0,255))
 object_at('收紧礼袋与双绳坠 · 实拍14',Image.fromarray(data),(568,447),(target[0]*1.5625,target[1]*1.5625),scale*1.5625,angle,.20)
 # Restrict the foreground to the body contact. The longer photographed tassels fall in front of the hands.
 if n>=6:
  hold=fingers[-1]
  xx,yy=(434,819) if n==6 else (532,694)
  cut=np.array(im);clip=maskpoly(hold);lim=(np.indices(clip.shape)[1]>xx-38)&(np.indices(clip.shape)[1]<xx+75)
  if n==7:lim[:]=False
  hand=np.maximum(maskpoly(fingers[0]),clip*np.uint8(lim))
  # Feather edges taken from the original finger contours and keep natural skin highlights.
  hh,ss,vv=cv2.split(cv2.cvtColor(cut,cv2.COLOR_RGB2HSV))
  hand=np.minimum(hand,np.uint8((hh<18)&(ss<148)&(vv>80))*255)
  top=im.convert('RGBA');top.putalpha(Image.fromarray(hand).filter(ImageFilter.GaussianBlur(.45)))
  box=top.getbbox();tile=top.crop(box);layer('手指与袋身接触',tile.resize((round(tile.width*1.5625),round(tile.height*1.5625)),res),(box[0]*1.5625,box[1]*1.5625))
 else:restore_hands(im,fingers,n)
(w/'layers.json').write_text(json.dumps(manifest,ensure_ascii=False),encoding='utf-8')

