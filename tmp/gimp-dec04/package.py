from pathlib import Path
from PIL import Image as I, ImageDraw as D,ImageFont as F,ImageCms as C
from io import BytesIO
import json,hashlib,csv,shutil
p=Path(__file__).parent.resolve();root=p.parents[1];work=root/'output/GIMP-1063与1066';formal=root/'output/imagegen';central=Path('D:/黑伞美工交付');stable=root/'raw/assets/generated/1063-1066-GIMP';intake=Path('D:/黑伞美工知识库');names={'1063':'1063-情人节牛皮纸花束袋','1066':'1066-闺蜜节透明礼品袋'};case={'1063':'2026-12-04-1063花束袋-GIMP套图复检','1066':'2026-12-04-1066闺蜜节礼品袋-GIMP套图复检'}
subsets=[('1063','A-红色16个','red16'),('1063','B-红色32个','red32'),('1063','C-粉色16个','pink16'),('1063','D-粉色32个','pink32'),('1066','','')]
ren={'1063':{1:'01-首图（ST，白底实物替代手提花束）',2:'02-颜色数量细节图（内侧实拍替代防水演示）',5:'05-场景图1（玄关桌面替代门把手悬挂）'},'1066':{1:'01-首图（ST，第六款空袋展示）',4:'04-细节图（XJT，印花与结构替代防水演示）'}}
rows=[];sets={};thumb={}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def safe(src,dst):
 dst.parent.mkdir(exist_ok=True,parents=True)
 if dst.exists() and sha(dst)!=sha(src):raise ValueError(str(dst))
 if not dst.exists():shutil.copy2(src,dst)
 assert sha(dst)==sha(src)
for n,var,k in subsets:
 lst=[]
 for no in range(1,8):
  inp=work/n if n=='1066' else work/('1063-'+(k if no<3 else k[:-2]))
  src=next(inp.glob(f'{no:02}-*.jpg'));dst=Path(names[n])/var/(ren[n].get(no,src.stem)+'.jpg')
  with I.open(src) as im:
   assert im.size==(1600,1600) and im.format=='JPEG';prof=C.getProfileDescription(C.ImageCmsProfile(BytesIO(im.info['icc_profile']))).strip();assert 'sRGB' in prof
   if no==1:assert all(im.getpixel(pt)==(255,255,255) for pt in [(0,0),(0,1599),(1599,0),(1599,1599)])
  safe(src,formal/dst);safe(src,central/dst);h=sha(src);lst.append(src)
  rows.append([n,var or '六款各一',no,'R3' if n=='1066' and no==2 else 'R2',src.stem,dst.name,str(src.with_suffix('.xcf')),str(formal/dst),str(central/dst),h,prof])
 sets[(n,var)]=lst
fnt='C:/Windows/Fonts/msyh.ttc';bold='C:/Windows/Fonts/msyhbd.ttc'
def font(sz,b=False):return F.truetype(bold if b else fnt,sz)
for n in names:
 if n=='1063':
  W,H=1800,1208;out=I.new('RGB',(W,H),'#f8f3ee');d=D.Draw(out);d.text((35,15),'1063   情人节牛皮纸花束袋',font=font(39,True),fill='#532638')
  labels=['首图','颜色与数量','尺寸与花艺','手写袋面','花店与玄关','花艺工作室','四种赠花场合']
  for j,label in enumerate(labels):d.text((163+j*233,86),label,font=font(22),fill='#5e4644')
  for r,(_,var,k) in enumerate(subsets[:4]):
   y=132+r*264;d.text((22,y+87),var.split('-')[0]+'款',font=font(26,True),fill='#713746');d.text((22,y+133),var.split('-')[1],font=font(21),fill='#523844')
   for j,f in enumerate(sets[n,var]):
    tile=I.open(f).resize((226,226),I.Resampling.LANCZOS);out.paste(tile,(150+j*233,y))
 else:
  W,H=1592,914;out=I.new('RGB',(W,H),'#fcf4f4');d=D.Draw(out);d.text((28,12),'1066   闺蜜节透明礼品袋',font=font(38,True),fill='#67233f')
  for j,f in enumerate(sets[n,'']):
   x=26+j%4*393;y=85+j//4*406;out.paste(I.open(f).resize((374,374),I.Resampling.LANCZOS),(x,y));d.text((x,y+376),f.stem,font=font(18),fill='#602e40')
  d.text((1200,651),'六款各一',font=font(39,True),fill='#793a54');d.text((1200,720),'配粉色拉菲草和丝带',font=font(26),fill='#603548')
 preview=stable/(n+'-七图总览.jpg');out.save(preview,quality=92)
with (work/'逐图交付与SHA256.csv').open('w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['编号','变体','图序','复检版本','GIMP图位','交付名','分层源稿','工作区终版','D盘终版','SHA-256','ICC']);w.writerows(rows)
for key,note in [('qa-listing','上架视觉'),('qa-fidelity','产品保真')]:
 target=work/'独立复检记录'/note;target.mkdir(parents=True,exist_ok=True)
 for f in (p/key).iterdir():
  if f.suffix in ('.md','.csv','.json') and ('R2' in f.name or 'R3' in f.name or '终' in f.name or 'r2' in f.name or 'r3' in f.name):shutil.copy2(f,target/f.name)
# Summarize the exact version decisions and provide the registered store and child ASIN identifiers.
reg=json.loads(next((root/'output').rglob('holiday_product_registry.json')).read_text(encoding='utf-8-sig'))
by={num:[r for r in reg if r.get('project_number_candidate')==num and r.get('sku','').startswith(('06US-FBA-MYL','06CA-FBA-MYL'))] for num in names}
for n in names:
 product=names[n];cc=case[n];shop='LeoMora-US、LeoMora-CA' if n=='1063' else 'LeoMora-US';src=intake/n;doc=next(src.glob('*.docx'))
 mapping='\n'.join('| '+', '.join(r.get('store_names',[]))+' | '+r['sku']+' | '+', '.join(dict.fromkeys(z['asin'] for z in r.get('listings',[]) if z.get('asin')))+' | '+r['name']+' |' for r in sorted(by[n],key=lambda r:r['sku']))
 fact=('红色与粉色缎带各有16个、32个一卖。上口宽20 cm，下口宽10 cm，高30 cm。实拍1–9。' if n=='1063' else '六种印花各一只，一卷粉色丝带、一包粉色拉菲草。袋子宽16 cm、高18 cm、侧宽8 cm，丝带卷直径6 cm，拉菲草包24 × 18 × 6.5 cm、200 g。实拍1–14。')
 productpage=f"""---
title: "{product}"
date: 2026-12-04
tags: [产品, 商品图, GIMP]
---
# {product}

所属店铺为 {shop}。本轮为英语商品图。{fact}

[产品开发 Word](<{doc.as_posix()}>) · [本款实拍目录](<{(src/'实拍图').as_posix()}>)

| 所属店铺 | SKU | 登记的子 ASIN | 登记商品 |
|---|---|---|---|
{mapping}

店铺与 SKU 引自本库 11 月节日商品登记快照，本轮使用同编号开发 Word 和实拍锁定颜色、数量及印花。

![[raw/assets/generated/1063-1066-GIMP/{n}-七图总览.jpg]]

## 参见

- [[wiki/cases/{cc}]]
- [[wiki/products/2026节日与活动产品登记]]
"""
 (root/'wiki/products'/(product+'.md')).write_text(productpage,encoding='utf8')
 per=([('01','R2','四款分别1+15或1+31，白底展示所售商品。开发示例的人手与玫瑰移到使用场景口径，首图用白底商品版。'),('02','R2','三处尺寸和16/32袋数逐项核对。展示提手、纸口、袋底和内侧。防水及加固性能无实测。'),('03','R2','红、粉采用不同情侣花艺环境、同色玫瑰及明确尺寸，合成场景用于说明成品外观。'),('04','R2','平铺袋与装花示意同框。使用手写体，校亮底纸并保留纸纹。'),('05','R2','花市台面、窗边与玄关桌面成图通过。门把手承重点和装花受力状态待实拍。'),('06','R2','花艺师理花、台面陈列同色成品。合成画面用于花艺场景。'),('07','R2','情人节、母亲节、毕业、婚礼四宫格与英文文案核对。')] if n=='1063' else [('01','R2','六种印花各一、爱心环款为主体，配粉色丝带卷和拉菲草。第六款以合照中的真实空袋展示，原文档六只均绑带装填的第六款待对应实拍。'),('02','R3','爱心环正面与实拍13侧底。可见的 For you 贺卡为摆拍道具，图注说明未随售。改为完整平桌，斜底贴合。'),('03','R2','袋宽/高/深、配件尺寸数量和六种印花逐项核对。开发 Word 侧宽英寸笔误已按8 cm换算3.15 in。'),('04','R2','展示缝线手提、袋面印花及侧褶。以实拍结构替代原防水演示，无水滴实测及性能声明。'),('05','R2','宴会桌三款实物，斜底接触影与台面复查。'),('06','R2','两位朋友场景中摆放礼物款和彩虹款，正面印花及袋底接触已复查。'),('07','R2','聚会场景保留文档要求的英文标题，前排两款与实物对应。')])
 detail='\n'.join('| '+' | '.join(x)+' |' for x in per); summary='4个变体各7张，合计28份JPEG。同色的03–07共用，独立分层画面18份。' if n=='1063' else '7张JPEG、7份独立分层画面。'
 cp=f"""---
title: "{cc}"
date: 2026-12-04
tags: [案例, GIMP, 套图, 独立复检]
---
# {cc}

所属店铺为 {shop}。{summary}终版按下表实际展示内容通过本地出品质检。图位名称保留替代关系。

| 图位 | 版本 | 独立复检与主控裁决 |
|---|---|---|
{detail}

GIMP 3.2.8 重开分层 XCF 后导出 1600 × 1600 JPEG，嵌入 sRGB。商品取自开发目录实拍，工作室环境及鲜花道具使用独立生成素材。商品保真和上架视觉由两名独立复检员对照母版及成图，查看原尺寸细节和本地 350 px 预览。首图四角纯白。平台后台尚未上传或预览。

[开发文档](<{doc.as_posix()}>) · [本款实拍](<{(src/'实拍图').as_posix()}>) · [分层源稿及独立复检记录](<{work.as_posix()}>) · [逐张哈希及两处终版路径](<{(work/'逐图交付与SHA256.csv').as_posix()}>) · [D盘正式交付](<{(central/product).as_posix()}>)

![[raw/assets/generated/1063-1066-GIMP/{n}-七图总览.jpg]]

## 参见

- [[wiki/products/{product}]]
- [[wiki/workflows/作图多角色复检与准出]]
"""
 (root/'wiki/cases'/(cc+'.md')).write_text(cp,encoding='utf8')
idx=root/'wiki/index.md';s=idx.read_text(encoding='utf8'); anchor='## 使用方式';new='\n'.join('- [[wiki/products/'+names[n]+']] · [[wiki/cases/'+case[n]+'|GIMP 套图与逐图复检]]' for n in names)
if case['1063'] not in s:idx.write_text(s.replace(anchor,new+'\n\n'+anchor,1),encoding='utf8')
log=root/'wiki/log.md';newlog="\n## 2026-12-04 1063 与 1066 的 GIMP 套图\n\n- 依据两份开发 Word 与 23 张本款实拍制作，保留 25 份分层 XCF。按四个花束袋变体和一套闺蜜节礼袋归档共 35 张 JPEG，工作区和 D 盘逐张核对 SHA-256。两轮复检后，1066 的 02 单独修至 R3。详见 "+'、'.join('[[wiki/cases/'+v+']]' for v in case.values())+'。\n'
if case['1063'] not in log.read_text(encoding='utf8'):
 with log.open('a',encoding='utf8') as f:f.write(newlog)
print('unique',len(set(r[9] for r in rows)),'delivered',len(rows),'hash pairs verified')

