from pathlib import Path
import importlib.util, json, math, random, sys
from PIL import Image,ImageDraw,ImageEnhance,ImageFilter,ImageFont,ImageOps
import numpy as np,cv2
from functools import lru_cache
R=Path.cwd(); W=R/'tmp/976-gimp'; A=R/'raw/assets/generated/976'; S=1600; L=Image.Resampling.LANCZOS
spec=importlib.util.spec_from_file_location('old',R/'tools/compose-976-suite-v2.py');old=importlib.util.module_from_spec(spec);spec.loader.exec_module(old)
H=next(next(Path('D:/黑伞美工知识库').glob('06*热巧克力派对礼物')).glob('*主图'))
house=Image.open(H/'1.png').convert('RGB')
def canvas(c=(0,0,0,0)):return Image.new('RGBA',(S,S),c)
def placed(layer,im,c,h,angle=0):
 im=im.resize((round(h*im.width/im.height),round(h)),L)
 if angle:im=im.rotate(angle,Image.Resampling.BICUBIC,expand=True)
 old.at(layer,im,c)
 return im
def fixed(img,clr):
 org=np.asarray(img).astype(float); rgb=org[:,:,:3]; t=np.mean(rgb,axis=2); h,w=t.shape;y,x=np.indices((h,w))
 if clr=='gl' or clr=='glass_scene':
  cap=np.clip((141-y)/12,0,1); lin= .92+ .12*np.exp(-((x-w*.37)/(w*.18))**2)
  val=(rgb-115)*1.11+126
  rgb[:]=rgb*(1-cap[:,:,None])+val*(lin[:,:,None])*cap[:,:,None]
 elif clr=='st':
  white=(t>168)&(np.max(rgb,axis=2)-np.min(rgb,axis=2)<52)
  rgb[white]=rgb[white]*.79+ fifty
 elif clr in ['sp','ta']:
  gray=cv2.cvtColor(rgb.astype('uint8'),cv2.COLOR_RGB2GRAY).astype(float)
  smooth=cv2.GaussianBlur(gray,(0,0),22)
  # Local contrast increases legibility of stamped type without replacing its strokes.
  delta=(gray-smooth)*.20+6.5*np.exp(-((x-w*.34)/(.34*w))**2)-2
  rgb[:]+=delta[:,:,None]
 elif clr=='bu':
  rgb[:]=(rgb-132)*1.06+136
 rgb[:]=np.clip(rgb,0,255);return Image.fromarray(org.astype('uint8'))
fifty=51
parts={k:fixed(Image.open(A/'suite-v2/layers'/(k+'.png')).convert('RGBA'),k) for k in ['gl','sp','ta','st','bu','glass_scene']}
parts['attached_label']=old.curved_label(parts['st']).resize(old.ATTACHED_LABEL_SIZE,L);parts['revision']=3
@lru_cache(maxsize=1)
def mallows():
 # Isolate three real marshmallows from the warm-drink background photograph.
 source=Image.open(next(A.glob('*flatlay-empty*'))).crop((210,200,538,529)).resize((450,450),L).convert('RGBA')
 polygons=[[(82,185),(97,164),(126,153),(150,155),(159,173),(164,202),(156,222),(125,240),(103,239),(88,229),(83,212)],[(207,222),(218,207),(241,194),(266,199),(293,214),(303,226),(294,255),(281,275),(262,278),(228,267),(210,261)],[(245,151),(262,137),(287,126),(311,129),(330,140),(341,167),(336,192),(327,207),(305,211),(279,204),(254,192),(246,179)]]
 output=[]
 for poly in polygons:
  m=Image.new('L',source.size);ImageDraw.Draw(m).polygon(poly,fill=255);m=m.filter(ImageFilter.GaussianBlur(1.6));part=source.copy();part.putalpha(m);output.append(part.crop(m.getbbox()))
 return output
def filled(seed):
 w,h=153,1013; rng=random.Random(91+seed);img=Image.new('RGBA',(w,h));yy,xx=np.indices((h,w));u=(xx-w/2)/(w/2)
 cocoa=house.crop((98,658,192,960)).resize((w,425),L);img.paste(cocoa,(0,587))
 chunks=house.crop((101,541,194,637)).resize((w,158),L)
 if seed%2:chunks=ImageOps.mirror(chunks)
 img.paste(chunks,(0,592));img.paste(chunks.rotate(180),(0,437));img.paste(chunks,(0,280))
 # The top of the filling follows the actual, irregular outlines of the individual pieces.
 for row in range(5):
  for col in range(4):
   item=mallows()[(row+col+seed)%3];sw=rng.randrange(44,57); item=item.resize((sw,round(sw*item.height/item.width)),L).rotate(rng.randrange(-32,32),Image.Resampling.BICUBIC,expand=True)
   item=old.tone(item,rng.uniform(.88,1.04),.010,1.01)
   x=round(-18+col*44+(row%2)*13+rng.randrange(-4,5));y=round(133+row*33+rng.randrange(-8,10));img.alpha_composite(item,(x,y))
 a=np.array(img);shape=np.clip((1005-16*u*u-yy)/3,0,1)*np.clip((1-np.abs(u))*13,0,1)
 a[...,3]=np.uint8(a[...,3]*shape)
 a[...,:3]=np.clip(a[...,:3].astype(float)*(1-.23*u**2+.045*np.cos((u+.39)*3.5))[:,:,None],0,255).astype('uint8')
 return Image.fromarray(a)
@lru_cache(maxsize=12)
def kit(v=0,food=False,studio=False,dressed=True):
 p=parts;a=Image.new('RGBA',(570,1260))
 if food:a.alpha_composite(filled(v),(184,231))
 tube=p['gl'] if studio else old.light_glass(p['glass_scene'],v,.27)
 a.alpha_composite(tube,(158,205))
 if dressed:old.at(a,p['attached_label'],(260,621))
 spoon=old.fit(p['sp'],260,862).rotate(4+[1,-1,3,0][v],Image.Resampling.BICUBIC,expand=True)
 old.at(a,spoon,(383+[1,8,0,3][v],711))
 tw=[179,176,168,181][v]; tg=p['ta'].resize((tw,373),L);angle=[-9,-14,-6,-10][v]; tx=[127,144,127,132][v];ty=565
 if dressed:old.at(a,tg.rotate(angle,Image.Resampling.BICUBIC,expand=True),(tx,ty))
 theta=math.radians(-angle);hx=tx+(-.003*tw)*math.cos(theta)-(-149)*math.sin(theta);hy=ty+(-.003*tw)*math.sin(theta)+(-149)*math.cos(theta)
 # Front loops cover the handle and join the hole in the tag.
 for ps,width in [([(378,363),(228,378),(hx,hy)],8), ([(180,344),(215,366),(326,377),(397,352)],11), ([(181,353),(224,379),(335,386),(398,361)],9), ([(354,366),(297,307),(291,368),(354,366)],9), ([(354,366),(410,296),(437,346),(354,366)],9), ([(354,366),(344,393),(313,420)],9), ([(354,366),(378,399),(400,405)],9)]:
  if dressed or ps[-1]!=(hx,hy):old.cord(a,ps,width)
 return a
class Scene:
 def __init__(self,i):
  self.i=i; self.dir=W/f'{i:02}';self.dir.mkdir(exist_ok=True);self.m=[];self.im=canvas()
 def layer(self,name,im,xy=None,filter=False):
  if xy is None:
   bb=im.getbbox()
   if bb is None:return
   xy=bb[:2];im=im.crop(bb)
  file=self.dir/f'{len(self.m):02}.png';im.save(file,compress_level=1)
  self.m.append(dict(name=name,path=str(file),xy=xy,filter=filter));self.im.alpha_composite(im,xy)
 def text(self,value,pt,xy,color,font='Georgia Bold',align='center'):
  files={'Georgia Bold':'georgiab.ttf','Georgia':'georgia.ttf','Georgia Italic':'georgiai.ttf','Arial':'arial.ttf','Arial Bold':'arialbd.ttf'}
  f=ImageFont.truetype('C:/Windows/Fonts/'+files[font],pt)
  dr=ImageDraw.Draw(self.im);dr.text(xy,value,anchor={'center':'mm','left':'lm','right':'rm'}[align],font=f,fill=color)
  self.m.append(dict(text=value,size=pt,xy=xy,color=color,font=font,align=align))
 def finish(self):
  (self.dir/'job.json').write_text(json.dumps(self.m,ensure_ascii=False),'utf-8');self.im.convert('RGB').save(self.dir/'preview.jpg',quality=93)
def adds(s,n,k,xy,h,angle=0,shade=False):
 im=canvas();placed(im,k,xy,h,angle)
 if shade:
  a=im.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda x:round(x*.22)); bg=canvas('#4c352c');bg.putalpha(a);shift=canvas();shift.alpha_composite(bg,(3,6));s.layer(n+' · 台面影',shift)
 s.layer(n,im,filter=True)
def seat(s,n,v,x,y,h,angle,food=True,studio=False):
 c=canvas()
 if studio:
  k=h/1260; old.multiply_shadow(c,(x-68*k,y-8*k,155*k,18*k),.24,7*k)
  c.alpha_composite(old.transformed(kit(v,False,True),(260,1241),(x,y),h,angle))
 else:old.standing(c,kit(v,food,False),x,y,h,angle,(1,.008,1.01),antialias=True)
 s.layer(n,c,filter=True)
def flat(s,n,im,c,h,angle):
 x=canvas();old.flat(x,im,c,h,angle,.40,False);s.layer(n,x,filter=True)
def bg(s,p):
 s.layer('场景底片 · 灯光与白平衡',p.convert('RGBA'),(0,0))
def plate(token):return ImageOps.fit(Image.open(next(A.glob('*'+token+'*'))).convert('RGB'),(1600,1600),L)
def chalk(s,x,y,width): # native layout for a vintage cart sign
 c=canvas();d=ImageDraw.Draw(c);d.rounded_rectangle((x-width//2,y-78,x+width//2,y+78),radius=5,fill='#193b31',outline='#cdb99a',width=3);s.layer('木车招牌',c);s.text('HOT COCOA',57,(x,y-11),'#ffecd0');s.text('F A V O R   B A R',23,(x,y+42),'#ffecd0','Arial Bold')
def foot(s):
 c=canvas();d=ImageDraw.Draw(c);d.rectangle((0,1528,1600,1600),fill='#f8edda');d.line((0,1528,1600,1528),fill='#c9b18b',width=2);s.layer('说明底纹',c);s.text('Food and styling props not included.',48,(800,1562),'#443c32','Arial')
def pine(im,cx,cy,direction,scale=1):
 dr=ImageDraw.Draw(im);rng=random.Random(34);sgn=direction
 for off,angle in [(0,.38),(25,.72),(13,.13)]:
  for k in range(78):
   t=k/78; x=cx+sgn*(k*3.1)*scale;y=cy+(off+k*angle)*scale
   len0=(1-t*.8)*rng.uniform(20,48)*scale
   for sign in [-1,1]:
    end=(x+sgn*len0*.75,y+sign*len0*.56)
    dr.line((x,y,*end),fill=rng.choice(['#385340','#4e6b48','#718059','#546647']),width=max(1,round(2*scale)))
 for dx,dy,rad in [(57,19,11),(78,33,10),(44,40,9),(89,10,8)]:
  x=cx+sgn*dx*scale;y=cy+dy*scale;r=rad*scale
  dr.ellipse((x-r,y-r,x+r,y+r),fill='#9e293e'); dr.ellipse((x-r*.48,y-r*.53,x-r*.01,y-r*.1),fill='#d68c89')
def paper(color,style='light'):
 rng=np.random.default_rng(51); yy,xx=np.indices((S,S));v=(rng.normal(0,1,(S,S))*.9 +5.7*(.6-((xx-S/2)/S)**2-((yy-S/2)/S)**2));col=np.array(color)[None,None,:];return Image.fromarray(np.uint8(np.clip(col+v[:,:,None],0,255))).convert('RGBA')
def main_img():
 s=Scene(1);bg(s,canvas('white'))
 block=canvas()
 for i in range(9,-1,-1):placed(block,parts['st'],(118+32*i,132-1.6*i),176)
 for i in range(9,-1,-1):placed(block,parts['ta'],(113+31*i,360-1.5*i),215)
 s.layer('左上 · 吊牌与原印花贴纸',block,filter=True);adds(s,'棉绳纤维',parts['bu'],(282,572),186)
 # 42 rear samples and eight presentation samples, one unfilled 50-set unit.
 for r in range(6):
  group=canvas()
  for j in range(7):
   h=280+r*4;x=625+j*139+(r%2)*22;y=80+r*86+224
   if r==5:old.multiply_shadow(group,(x-15,y-2,34,5),.18,3)
   group.alpha_composite(old.transformed(kit((r+j)%4,False,True,not (r==5 or (r==4 and j<3))),(260,1241),(x,y),h,0))
  s.layer(f'后排 {r+1} · 7支',group,filter=True)
 for j,(x,y,h,angle) in enumerate([(197,1508,856,-2),(377,1430,868,0),(565,1514,701,-1),(752,1442,703,1),(932,1510,689,-1),(1113,1440,700,0),(1294,1510,693,-1),(1425,1437,639,0)]):
  seat(s,f'前景 {j+1} · 空管与绑勺',j%4,x,y,h,angle,False,True)
 s.finish()
def measure():
 s=Scene(2);bg(s,paper((246,235,211)));c=canvas()
 for cx,cy,d in [(0,23,1),(1599,23,-1),(0,1453,1),(1599,1453,-1)]:pine(c,cx,cy,d,.95)
 draw=ImageDraw.Draw(c);draw.line((86,278,1514,278),fill='#ae8f64',width=2);draw.line((86,1191,1514,1191),fill='#ae8f64',width=2)
 s.layer('米黄纸底 · 四角松针与浆果',c)
 s.text('PRODUCT SIZE',100,(800,128),'#842737');s.text('50 FAVOR SETS',39,(800,231),'#365543','Arial Bold')
 entries=[('gl','Glass tube','12 cm / 4.72 in','2 cm / 0.79 in',675),('sp','Wooden spoon','10 cm / 3.94 in','2.8 cm / 1.10 in',567),('ta','Kraft gift tag','4.5 cm / 1.77 in','2.5 cm / 0.98 in',350),('st','Holiday sticker','4.5 cm / 1.77 in','3 cm / 1.18 in',350)]
 for i,(key,name,ht,wt,h) in enumerate(entries):
  cx=226+382*i;cy=765;img=parts[key].crop(parts[key].getbbox());x0=cx-(img.width*h/img.height)/2;x1=cx+(img.width*h/img.height)/2;y0=cy-h/2;y1=cy+h/2
  adds(s,name,img,(cx,cy),h,shade=True);c=canvas();d=ImageDraw.Draw(c);x=cx-137
  for y in [y0,y1]:d.line((x-8,y,x0-3,y),fill='#9c7962',width=2)
  old.arrows(d,(x,y0),(x,y1));old.arrows(d,(x0,y1+27),(x1,y1+27));s.layer(name+' · 测量方向',c)
  s.text(name,41,(cx,334),'#274a39');s.text(ht,33,(cx,y0-24),'#573b33','Arial Bold');s.text(wt,33,(cx,y1+62),'#573b33','Arial Bold')
 adds(s,'棉绳',parts['bu'],(477,1354),255,shade=True)
 s.text('Cotton twine',52,(849,1301),'#274a39','Georgia Bold','left');s.text('20 m / 66 ft total',48,(849,1380),'#573b33','Arial','left');s.finish()
def details():
 s=Scene(3); bg(s,paper((122,34,44)));c=canvas();d=ImageDraw.Draw(c)
 d.rounded_rectangle((34,35,1566,1565),radius=14,fill='#f5e9d4',outline='#c09962',width=4);d.rectangle((55,55,1545,242),fill='#234b3a');s.layer('红边 · 松绿标题底',c)
 s.text('PRODUCT DETAILS',91,(800,145),'#ffefd5')
 cx=canvas();d=ImageDraw.Draw(cx);d.ellipse((498,353,1110,1397),fill='#e9d4ae',outline='#ceb185',width=3);s.layer('中央礼品陈列底',cx)
 adds(s,'整套组装 · 印花、绑绳与银盖',kit(1,False,True).crop(kit(1,False,True).getbbox()),(798,893),986,shade=True)
 for i,(title,key,box) in enumerate([('Kraft gift tag','ta',(0,0,340,511)),('Holiday sticker','st',(0,0,491,673)),('Silver screw cap','gl',(5,0,200,216)),('Wooden spoon','sp',(33,1,304,497))]):
  x=77+((i%2)*1035);y=304+(i//2)*611;w,h=409,453
  c=canvas();d=ImageDraw.Draw(c);d.rounded_rectangle((x,y,x+w,y+h+89),14,fill='#faf3e7',outline='#b89970',width=3);d.rectangle((x,y+h,x+w,y+h+81), fill='#355541' if i%2==0 else '#8a4939');s.layer(title+' · 底色',c)
  part=parts[key].crop(box).rotate([4,-6,-9,-16][i],Image.Resampling.BICUBIC,expand=True)
  oldimg=old.fit(part,w-46,h-42);adds(s,title+' · 实拍纹理特写',oldimg,(x+w//2,y+h//2),oldimg.height,shade=True)
  s.text(title,41,(x+w//2,y+h+40),'#fff0d9')
 s.finish()
def cart():
 s=Scene(4)
 plate0=plate('wheel-cart-plate')
 # A near-square crop keeps the large foreground examples on the counter and the turning wheel below.
 frames=[(0,0,1030,1528,(213,174,573,708)),(1044,0,556,1528,(695,83,1239,1578))]
 c=canvas('#f3e3c9')
 for ox,oy,ww,hh,box in frames:
  c.alpha_composite(plate0.crop(box).resize((ww,hh),L).convert('RGBA'),(ox,oy))
 bg(s,c)
 props=[(245,550,247),(416,550,247),(582,549,245),(775,545,246),(938,552,247),(330,598,309),(485,610,330),(675,603,319),(846,607,335),(1012,593,298)]
 for ix,(ox,oy,ww,hh,box) in enumerate(frames):
  k=ww/(box[2]-box[0])
  for j,(x,y,h) in enumerate(props):
   xx=(x-box[0])*k+ox; yy=(y-box[1])*k+oy
   if xx<ox-130 or xx>ox+ww+140:continue
   lay=canvas();old.standing(lay,kit(j%4,True,False),xx,yy,h*k,[0,-1,1,0][j%4],(1,.018,1.03),antialias=True)
   cut=lay.crop((ox,oy,ox+ww,oy+hh))
   s.layer(f'小车镜头 {ix+1} · 礼物管 {j+1}',cut,(ox,oy),filter=True)
 foot(s);s.finish()
def hearth():
 s=Scene(5);p=plate('fireplace-empty')
 bg(s,ImageEnhance.Color(p).enhance(1.08))
 for i,(x,y,h,a) in enumerate([(564,959,560,-2),(796,1001,558,1),(354,1100,759,1),(649,1141,756,-1)]):
  seat(s,f'礼物管 {i+1} · 可可装填示意',i,x,y,h,a)
 flat(s,'横放的礼物 · 木面贴地与暗部',kit(2,False).crop(kit(2,False).getbbox()),(875,1222),560,-73)
 foot(s);s.finish()
def flatlay():
 s=Scene(6);bg(s,plate('flatlay-empty'))
 # Diagonal arrangement follows the mug handle and the woven napkin at the opposite edge.
 flat(s,'上方斜置 · 空管礼物',kit(3,False).crop(kit(3,False).getbbox()),(1118,706),785,-43)
 flat(s,'中间主礼物 · 标签与木纹',kit(0,False).crop(kit(0,False).getbbox()),(594,881),840,-37)
 flat(s,'边角辅件 · 牛皮纸吊牌',parts['ta'],(233,1053),181,13)
 flat(s,'边角辅件 · 备用贴纸',parts['st'],(1160,1223),187,-14)
 flat(s,'边角辅件 · 棉绳纤维',parts['bu'],(373,1321),145,15)
 foot(s);s.finish()
def basket():
 s=Scene(7);src=Image.open(A/'976-four-empty-scenes.png').convert('RGB');w,h=src.width//2,src.height//2
 p=src.crop((w+3,h+3,w*2-3,h*2-3)).resize((1600,1600),L)
 p=ImageEnhance.Color(p).enhance(1.12); bg(s,p)
 rim=Image.new('L',(1600,1600));dr=ImageDraw.Draw(rim)
 wicker=[(0,1095),(66,1115),(150,1122),(228,1125),(319,1117),(398,1098),(478,1078),(557,1051),(638,1021),(721,977),(800,921),(879,844),(921,794),(960,726),(987,654)]
 dr.polygon([(0,0),*wicker,(988,0)],fill=255);rim=rim.filter(ImageFilter.GaussianBlur(1))
 for i,(x,y,size,angle) in enumerate([(260,1134,807,5),(422,1116,888,2),(593,1045,885,-5),(777,951,743,-12),(312,1226,802,13),(554,1178,789,-4)]):
  tube=Image.new('RGBA',(204,1040));tube.alpha_composite(filled(i),(25,26));tube.alpha_composite(old.light_glass(parts['glass_scene'],i,.26));old.at(tube,parts['attached_label'],(102,416))
  tube=old.tone(tube,[.91,.89,.94,.95,.98,1][i],.020,1.03); layer=old.transformed(tube,(102,1035),(x,y),size,angle);a=np.asarray(layer.getchannel('A'))*np.asarray(rim).astype(float)/255
  layer.putalpha(Image.fromarray(a.astype('uint8')));s.layer(f'篮内玻璃管 {i+1} · 篮沿遮挡',layer,filter=True)
 wood=old.tone(parts['sp'],.99,.02,1.03);layer=old.transformed(wood,(wood.width*.53,wood.height*.65),(1257,447),540,-16)
 yy,xx=np.indices((S,S));surface=447+.032*(xx-1253)-.0042*(xx-1253)**2
 ar=np.array(layer).astype(float);wet=np.clip((yy-surface+16)/18,0,1);ar[:,:,:3]*=(1-.32*wet[:,:,None]);ar[:,:,3]*=np.clip((surface-yy+1)/5,0,1)
 s.layer('木勺 · 入液湿边与柄印花',Image.fromarray(np.clip(ar,0,255).astype('uint8')),filter=True)
 c=canvas();d=ImageDraw.Draw(c);d.arc((1234,433,1285,456),17,164,fill='#885b42',width=3);d.arc((1239,441,1279,453),18,162,fill='#c39370',width=2);s.layer('液面弧光',c)
 foot(s);s.finish()
if __name__=='__main__':
 steps=[main_img,measure,details,cart,hearth,flatlay,basket]
 for i in map(int,sys.argv[1:] or list(range(1,8))):
  print('Rendering',i,flush=True);steps[i-1]()
