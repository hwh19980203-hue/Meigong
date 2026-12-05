from pathlib import Path
import numpy as np,cv2,math,json,runpy,os
from PIL import Image,ImageDraw,ImageFilter,ImageOps,ImageFont
root=Path('tmp/1071-main'); w=root/'gimp-r21';plates=Path('raw/assets/generated/1071/suite-r21/plates')
asset=Path('raw/assets/generated/1071');res=Image.Resampling.LANCZOS; rgba=lambda p:Image.open(p).convert('RGBA')
reference=runpy.run_path(str(root/'suite-r11.py'));r7=reference['r7'];r8=reference['r8']
scope={};exec((root/'gimp-r20/compose.py').read_text('utf8').split('p27=photo27(True)')[0],scope)
def product(name):return reference['attachment_gold'](rgba(root/(name+'.png')),name+'.png' if 'bag' in name else '')
bag=product('bag-14');front=product('bag-1');side=product('bag-9-r1');full=product('necklace-27-r3')
def overlay(base,top):
 a=base.getchannel('A');out=base.copy();out.paste(top,(0,0),top.getchannel('A'));out.putalpha(a);return out
whitechain=overlay(full,scope['photo27'](True))
# Preserve the approved double-stranded crest at the top of the full chain.
ctx={};exec((root/'compose-r10-double-arc.py').read_text('utf-8-sig').split('with Image.open(before)')[0],ctx)
whitechain=ctx['tidy_loop'](whitechain)
otherchain=overlay(reference['scene_mask'](full),scope['photo27'](False))
chain_alpha=np.array(otherchain.getchannel('A'));original_alpha=np.array(full.getchannel('A'))
chain_alpha[:1235]=original_alpha[:1235]
otherchain.putalpha(Image.fromarray(chain_alpha))
detail=rgba(root/'suite-r11/detail-opaque.png')
def charm(n):
 im=detail.copy()
 if n!=2:
  clear=rgba(root/'suite-r11/detail-transparent.png');yy=np.indices((im.height,1))[0]
  m=np.broadcast_to(np.uint8(255*(.17+.83*np.clip((1070-yy)/120,0,1))),(im.height,im.width))
  im=Image.composite(im,clear,Image.fromarray(m))
 patch=scope['material22'](n).resize((580,930),res)
 im.alpha_composite(patch,(420,752));return im
def grade(im,gain):
 a=np.array(im);a[:,:,:3]=np.uint8(np.clip(a[:,:,:3]*np.array(gain),0,255));return Image.fromarray(a)
spec={};num=0
def add(name,im,xy=(0,0)):
 idx=len(spec[str(num)]);p=w/f'{num:02d}-{idx:02d}.png';im.save(p)
 spec[str(num)].append(dict(name=name,file=str(p.absolute()),x=round(xy[0]),y=round(xy[1])))
def start(n,bg):
 global num
 num=n;spec[str(n)]=[];add('底图',bg.convert('RGB').resize((1600,1600),res))
def obj(name,im,at,pivot,scale,angle=0,shadow=.13,soft=5):
 canvas=Image.new('RGBA',(1600,1600));r7['anchor'](canvas,im,pivot,at,scale,angle,shadow,soft)
 box=canvas.getbbox();assert box,name;add(name,canvas.crop(box),box[:2])
def txt(t,x,y,size,font='Segoe UI Bold',color='#56231e',center=False):
 spec[str(num)].append(dict(text=t,font=font,size=size,x=x,y=y,color=color,align='center' if center else 'left'))
def refbg(rev,n):
 return Image.open(next((asset/f'suite-r{rev}').glob(f'*-{n:02d}-bg.jpg'))).convert('RGB')
def realbg(n):
 return Image.open(next(plates.glob(f'*r21-{n:02d}-*.jpg'))).convert('RGB').resize((1600,1600),res)
def anchor1024(name,im,pivot,at,scale,angle=0,shadow=.18,soft=6):
 obj(name,im,(at[0]*1.5625,at[1]*1.5625),pivot,scale,angle,shadow,soft)
def put1024(name,im,at,scale,angle=0,shadow=.18,soft=6):
 anchor1024(name,im,(im.width/2,im.height/2),at,scale,angle,shadow,soft)
def digits():
 start(1,Image.new('RGB',(1600,1600),'white'))
 for row,(count,x0,step,cy) in enumerate([(12,130,76,389),(11,168,76,730)]):
  for i in range(count):
   # Paired tilt crosses neighboring upper cords; every pendant has a separate landing position.
   angle=(8 if i%2==0 else -7)+(2 if row==0 else -1)
   obj('项链 %02d · 实拍27'%((12 if row else 0)+i+1),whitechain,(x0+step*i,cy+(7 if i%2 else -5)),(109,1405),.243,angle,.055,3)
 k=0
 for count,x0,cy in [(7,157,870),(7,180,1091),(6,210,1310)]:
  for i in range(count):
   k+=1;obj('束口礼袋 %02d · 实拍14'%k,bag,(x0+i*118,cy+6*(i%2)),(570,446),.208,(-2,1,2)[i%3],.17,5)
 for k,(x,y) in enumerate([(1236,1390),(1217,1339),(1198,1289)]):
  obj('叠放礼袋 %d'%(21+k),side,(x,y),(side.width*.50,side.height*.48),.405,12,.17,5)
 obj('展开礼袋 24',front,(1198,1034),(475,540),.49,7,.18,6)
 obj('主项链 24 · 已确认材质',whitechain,(1413,1398),(109,1405),.939,5,.10,4)
def second():
 start(2,Image.new('RGB',(1600,1600),'#faf5e9'))
 dec=Image.new('RGBA',(1600,1600));d=ImageDraw.Draw(dec)
 d.rectangle((0,0,1599,242),fill='#67231f');d.rectangle((0,238,1599,244),fill='#bf9254')
 d.line((787,306,787,1049),fill='#dbc9a9',width=2)
 d.line((84,1094,1516,1094),fill='#b18e62',width=3)
 for xc in [77,572,1067]:d.rectangle((xc,1448,xc+456,1564),fill='#752820')
 add('酒红标题与细节图版',dec)
 txt('Product Size',73,39,107,'Georgia Bold','#fff7e9')
 txt('24 SETS',1503-220,20,65,'Segoe UI Bold','#ffe3a9',True)
 txt('24 Necklaces',1283,100,39,'Segoe UI Semibold','#ffffff',True)
 txt('24 Velvet Bags',1283,152,39,'Segoe UI Semibold','#ffffff',True)
 c=charm(2).crop((417,100,1000,1667))
 obj('吊坠及可调绳 · 实拍22',c,(427,540),(291,777),.292,0,.10,3)
 obj('束口礼袋 · 实拍14',bag,(1130,533),(570,448),.52,0,.14,5)
 measure=Image.new('RGBA',(1600,1600));lines=ImageDraw.Draw(measure)
 # Measured boundaries of the casing and bag body exclude the necklace cord and pouch tassels.
 for x,lo,hi in [(536,568,764),(1399,300,765)]:
  lines.line((x,lo,x,hi),fill='#9e7847',width=3)
  for y in [lo,hi]:lines.line((x-12,y,x+12,y),fill='#9e7847',width=3)
 add('实物高度标线',measure)
 txt('4 cm',553,642,32,'Segoe UI Semibold')
 txt('9.5 cm',1412,514,31,'Segoe UI Semibold')
 for x,label,m,inch in [(407,'Goat pendant','3.5 × 4 cm','1.38 × 1.57 in'),(1147,'Drawstring bag','7 × 9.5 cm','2.76 × 3.74 in')]:
  txt(label,x,870,43,'Georgia Bold','#702922',True)
  txt(m,x,932,53,'Segoe UI Bold','#382924',True);txt(inch,x,1000,41,'Segoe UI Semibold','#594638',True)
 old=json.loads((root/'gimp-r20/layers.json').read_text('utf8'))['2']
 for i,(key,caption) in enumerate([(12,'ZODIAC DESIGN'),(14,'ADJUSTABLE SIZE'),(16,'FREE VELVET POUCH')]):
  x=77+i*495;tile=Image.open(old[key]['file']).convert('RGB');tile=ImageOps.fit(tile,(457,306),res)
  if i==2:
   tile=Image.new('RGBA',(457,306),'#e9dfcd');r7['lay'](tile,bag,(229,151),.247,0,.14,3)
  add('产品实拍细节 · '+caption,tile,(x,1142))
  if i==0:
   txt(caption,x+228,1451,34,'Segoe UI Bold','#fff7e9',True);txt('FOR 2027',x+228,1499,32,'Segoe UI Bold','#fff7e9',True)
  else:txt(caption,x+228,1476,34,'Segoe UI Bold','#fff7e9',True)
def tabletop():
 start(3,refbg(1,3))
 # Three pendant faces descend across the centre; two real pouches bracket the set as in the brief.
 put1024('展开礼袋 · 实拍1',front,(132,151),.59,33,.30,11)
 put1024('束口礼袋 · 实拍14',bag,(882,300),.56,-18,.30,11)
 for i,(x,y,s,angle) in enumerate([(277,689,.87,-20),(521,463,.88,-15),(669,847,.86,-11)]):
  anchor1024('项链正面 %d · 已确认材质'%(i+1),otherchain,(109,1405),(x,y),s,angle,.27,8)
def keep(name,bg,points,soft=.75,skin_only=False):
 canvas=bg.convert('RGBA').resize((1600,1600),res);m=Image.new('L',canvas.size);d=ImageDraw.Draw(m)
 d.polygon([(round(x*1.5625),round(y*1.5625)) for x,y in points],fill=255)
 m=m.filter(ImageFilter.GaussianBlur(soft))
 if skin_only:
  rgb=np.asarray(canvas).astype(float);skin=np.clip((rgb[:,:,0]-rgb[:,:,1]-18)/22,0,1)
  m=Image.fromarray(np.uint8(np.array(m)*skin))
 canvas.putalpha(m);box=canvas.getbbox();add(name,canvas.crop(box),box[:2])
def open_cuff():
 # Use the actual rim profile and inner fold texture. Rear lip, held pendant, and near lip are separate layers.
 A=np.array(front);h,ww=A.shape[:2];pad=85
 base=np.zeros((h+pad,ww,4),np.uint8);base[pad:]=A
 y,x=np.indices(base.shape[:2],np.float32);u=np.clip((x-150)/615,0,1);bend=np.maximum(0,np.sin(np.pi*u))**.76
 edge=np.zeros(ww)
 for i in range(150,766):
  loc=np.flatnonzero(A[:115,i,3]>128);edge[i]=loc[0] if len(loc) else 27
 edge=cv2.GaussianBlur(edge[None,:].astype('float32'),(13,1),2)[0][None,:]+pad
 near=edge+23*bend;far=edge-70*bend
 v=np.clip((y-far)/np.maximum(near-far,1),0,1)
 sample=cv2.remap(A,x, np.clip(edge-pad+8+v*94,0,140).astype('float32'),cv2.INTER_LINEAR)
 mix=(.22+.27*(1-v)+.43*np.exp(-(v/.115)**2))[:,:,None]
 sample[:,:,:3]=np.uint8(np.clip(sample[:,:,:3]*mix+[13,7,3],0,255))
 sample[:,:,3]=np.uint8(255*np.clip(y-far+.3,0,1)*np.clip(near-y+1,0,1)*np.clip(bend*35,0,1))
 near_y=y-23*bend*np.exp(-np.maximum(y-edge,0)/115)
 fore=cv2.remap(base,x,near_y.astype('float32'),cv2.INTER_CUBIC)
 return Image.fromarray(sample),Image.fromarray(fore), (ww/2,pad+h/2)
def packing():
 bg=refbg(12,4);start(4,bg)
 put1024('左侧已束口礼袋',bag,(246,529),.35,8,.19,8)
 put1024('备用礼袋',side,(710,755),.25,-8,.19,8)
 anchor1024('桌面完整项链',otherchain,(109,1405),(550,823),.54,75,.20,6)
 backlip,frontlip,center=open_cuff()
 anchor1024('松口袋内沿 · 实拍金边合成',backlip,center,(610,603),.383,10,.07,3)
 c=charm(4).crop((419,450,995,1670))
 cordplate=bg.convert('RGBA').resize((1600,1600),res);back=cordplate.copy()
 r8['fitted_cord'](cordplate,[((500,326),(496,352),(482,399),(478,432)),((478,432),(476,453),(474,469),(469,464)),((469,464),(464,453),(477,372),(500,326))],4.2,r7['fabric_bank']())
 ca=np.asarray(cordplate);ba=np.asarray(back);cordplate.putalpha(Image.fromarray(np.uint8(np.any(ca!=ba,axis=2))*255))
 bbox=cordplate.getbbox();add('握持处垂下的完整红绳环',cordplate.crop(bbox),bbox[:2])
 anchor1024('手持项链 · 准备装袋',c,(305,0),(500,326),.264,26,.16,4)
 anchor1024('待装礼袋 · 前沿遮住羊形下端',frontlip,center,(610,603),.383,10,.20,5)
 keep('上手指尖',bg,[(475,314),(488,297),(500,303),(512,311),(526,321),(527,331),(516,339),(509,340),(503,335),(496,340),(488,335)],skin_only=True)
 keep('袋侧手指',bg,[(690,552),(704,532),(724,518),(745,505),(777,474),(801,468),(809,483),(795,495),(775,520),(748,551),(712,572),(696,569)])
def person_neck(n,bg,left,right,knot,scale,lean,diam,curves=None):
 base=bg.resize((1600,1600),res).convert('RGBA');out=base.copy();bank=r7['fabric_bank']()
 for i,pt in enumerate([left,right]):
  x,y=pt;kx,ky=knot;end=(kx+(-1.3 if i==0 else 1.3),ky)
  ctrl=((x+(kx-x)*.12+(-3 if i==0 else 2),y+(ky-y)*.30),(x+(kx-x)*.65,y+(ky-y)*.78))
  nodes=[(pt,ctrl[0],ctrl[1],end)] if not curves else curves[i]
  r8['fitted_cord'](out,nodes,diam*(1-.03*i),bank,bool(i))
 A=np.array(base);B=np.array(out);m=np.uint8(np.any(A!=B,axis=2))*255
 layer=out.copy();layer.putalpha(Image.fromarray(m));box=layer.getbbox();add('实拍红绳纹理 · 胸前佩戴',layer.crop(box),box[:2])
 c=charm(n).crop((419,450,995,1670));anchor1024('羊年吊坠 · 实拍22精修',c,(305,0),knot,scale,lean,.20,3)
def onpalm(bg,n,xy,scale,angle,front_edge=None):
 # Source pickup at the bottom of the bag body; the two real tassels hang lower.
 shadow=Image.new('RGBA',(1600,1600));r7['contact'](shadow,(xy[0],xy[1]+1),(max(9,scale*165),max(2,scale*12)),.20,3)
 sb=shadow.getbbox();add('袋底掌面接触影',shadow.crop(sb),sb[:2])
 a=grade(bag,(.97,.955,.94));anchor1024('手托束口礼袋 · 实拍14',a,(573,879),xy,scale,angle,.105,4)
 if front_edge:
  layer=spec[str(n)][-1];bv=np.asarray(Image.open(layer['file'])).astype(float);r,g,b,al=bv.transpose(2,0,1)
  red=(r>1.65*g)&(r>1.6*b)&(al>85);ct=max(cv2.findContours(np.uint8(red),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)[0],key=cv2.contourArea)
  bm=np.zeros(red.shape,np.uint8);cv2.drawContours(bm,[ct],0,255,-1)
  bod=Image.new('L',(1600,1600));bod.paste(Image.fromarray(bm).filter(ImageFilter.GaussianBlur(.6)),(layer['x'],layer['y']))
  hands=Image.new('L',(1600,1600));ImageDraw.Draw(hands).polygon([(round(x*1.5625),round(y*1.5625)) for x,y in front_edge],fill=255)
  out=bg.convert('RGBA').copy();out.putalpha(Image.fromarray(np.uint8(np.asarray(bod)*(np.asarray(hands.filter(ImageFilter.GaussianBlur(.7)))/255))))
  box=out.getbbox()
  if box:add('手指搭在袋身边缘',out.crop(box),box[:2])
def render_manifest():
 (w/'layers.json').write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8')
def prep():
 digits();second();tabletop();packing()
if __name__=='__main__':
 prep();render_manifest()

