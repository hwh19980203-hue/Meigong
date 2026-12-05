from pathlib import Path
from PIL import Image as I,ImageDraw as D,ImageFont as F,ImageCms
from io import BytesIO
import csv,hashlib,shutil,json
root=Path('D:/黑伞美工');src=root/'output/GIMP-1063与1066-R4';results=src/'复检';main=Path('D:/黑伞美工交付');local=root/'output/imagegen';stable=root/'raw/assets/generated/1063-1066-GIMP/R4';stable.mkdir(exist_ok=True,parents=True)
prod={'1063':'1063-情人节牛皮纸花束袋','1066':'1066-闺蜜节透明礼品袋'};ver='R4-上架版'
def read_csv(f):return list(csv.DictReader(f.open(encoding='utf-8-sig')))
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def safe_copy(a,b):
 b.parent.mkdir(exist_ok=True,parents=True)
 if b.exists():assert sha(a)==sha(b),b
 else:shutil.copy2(a,b)
 assert sha(a)==sha(b),b
def link(lbl,f):return '['+lbl+'](<'+f.as_posix()+'>)'
qs=[read_csv(results/'保真/R4-保真逐图签出.csv'),read_csv(results/'上架/逐图视觉签出.csv')]
for q in qs: assert len(q)==25 and all('通过' in (r.get('保真裁决') or r.get('上架视觉')) for r in q)
hs=[{r['SHA-256'] for r in q} for q in qs];full={sha(f) for sub in src.iterdir() if sub.name.startswith(('1063','1066')) for f in sub.glob('*.jpg')};assert len(full)==25 and hs[0]==hs[1]==full
verify=json.loads((results/'上架/技术核验.json').read_text(encoding='utf8'));assert len(verify)==25
variants=[('1063','A-红色16个','red16'),('1063','B-红色32个','red32'),('1063','C-粉色16个','pink16'),('1063','D-粉色32个','pink32'),('1066','','')]
names={'1063':{1:'01-首图（ST，白底销售单位）',2:'02-颜色数量细节图（实拍结构替代防水演示）',5:'05-场景图1（玄关桌面替代门把手悬挂）',6:'06-场景图2（插花使用示意）'},'1066':{1:'01-首图（ST，第六款空袋展示）',2:'02-展示图（CCT，正面、空袋与侧褶）',4:'04-细节图（XJT，实拍结构替代防水演示）'}}
items=[];sets={}
for n,var,v in variants:
 pictures=[]
 for i in range(1,8):
  gp='1066' if n=='1066' else '1063-'+(v if i<3 else v[:-2]);j=next((src/gp).glob(f'{i:02}-*.jpg'));x=j.with_suffix('.xcf');assert x.exists()
  part=Path(prod[n])/ver/var/(names[n].get(i,j.stem)+'.jpg')
  im=I.open(j);im.load();assert im.format=='JPEG' and im.size==(1600,1600) and 'sRGB' in ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(BytesIO(im.info['icc_profile'])))
  safe_copy(j,local/part);safe_copy(j,main/part);pictures.append(main/part);items.append([n,var or '六款各一',f'{i:02}',sha(j),str(main/part),str(local/part),str(x),sha(x),'保真与上架视觉通过'])
 sets[(n,var)]=pictures
for n in prod:
 for base in (main,local):
  actual={f.resolve() for f in (base/prod[n]/ver).rglob('*') if f.is_file()};want={Path(r[4 if base==main else 5]).resolve() for r in items if r[0]==n};assert actual==want
with (src/'R4-逐张上架清单与SHA256.csv').open('w',encoding='utf-8-sig',newline='') as h:
 w=csv.writer(h);w.writerow(['编号','变体','图序','JPEG SHA-256','D盘上架文件','工作区上架文件','GIMP源稿','XCF SHA-256','复检结果']);w.writerows(items)
def font(sz,b=False):return F.truetype('C:/Windows/Fonts/'+('msyhbd.ttc' if b else 'msyh.ttc'),sz)
for n in prod:
 if n=='1063':
  o=I.new('RGB',(1810,1216),'#f9f5f1');d=D.Draw(o);d.text((26,16),'1063  情人节牛皮纸花束袋',font=font(38,True),fill='#592632')
  for j,label in enumerate(['销售单位','数量与结构','尺寸与赠花','袋面手写','花市与玄关','插花示意','四种赠花场合']):d.text((150+j*235,83),label,font=font(21),fill='#5c4344')
  for k,(num,var,v) in enumerate(variants[:4]):
   y=127+k*265;d.text((16,y+81),var[:1]+' 款',font=font(28,True),fill='#7d3b47');d.text((16,y+131),var[2:],font=font(21),fill='#643d42')
   for j,f in enumerate(sets[n,var]):o.paste(I.open(f).resize((229,229),I.Resampling.LANCZOS),(147+235*j,y))
 else:
  o=I.new('RGB',(1580,920),'#faf3f5');d=D.Draw(o);d.text((24,14),'1066  闺蜜节透明礼品袋',font=font(38,True),fill='#672841')
  for j,f in enumerate(sets[n,'']):
   x=23+392*(j%4);y=85+(j//4)*413;o.paste(I.open(f).resize((373,373),I.Resampling.LANCZOS),(x,y));d.text((x,y+378),['01  六款与配件','02  装卡示意与侧褶','03  数量与尺寸','04  实拍结构','05  宴会桌','06  闺蜜赠礼','07  聚会场景'][j],font=font(18),fill='#61334a')
  d.text((1194,657),'六款各一',font=font(36,True),fill='#75384f');d.text((1195,723),'丝带卷与粉色填充纸',font=font(23),fill='#75384f')
 o.save(stable/(n+'-七图总览.jpg'),quality=93)
o=I.new('RGB',(1038,398),'#f8f3f1');d=D.Draw(o)
for j,(f,label) in enumerate([(sets['1063','C-粉色16个'][0],'1063 · 粉色 16 个装'),(sets['1063','A-红色16个'][5],'1063 · 插花使用示意'),(sets['1066',''][1],'1066 · 礼袋正面与侧褶')]):
 x=9+j*344;o.paste(I.open(f).resize((334,334),I.Resampling.LANCZOS),(x,9));d.text((x+5,353),label,font=font(20),fill='#653747')
o.save(stable/'新版实图预览.jpg',quality=94)
audit='2026-12-04-1063与1066-R4上架交付';page=root/'wiki/analyses'/(audit+'.md');back='[[wiki/analyses/'+audit+'|R4 上架交付与实拍复检]]'
report=f"""---
title: "1063 与 1066 R4 上架交付"
date: 2026-12-04
tags: [商品图, GIMP, 实拍, 上架交付]
---

# 1063 与 1066 R4 上架交付

**R4 按现有实拍、开发事实和实际展示用途通过产品保真及上架视觉两项独立复检。** 1063 有 4 个变体，每个 7 张；1066 有 7 张。合计 35 份正式文件，对应 25 个独立画面和 25 份可编辑 XCF。两款均为英文套图。1063 所属店铺为 LeoMora-US、LeoMora-CA，1066 为 LeoMora-US，具体 SKU 见产品页。

## 运营取图

| 产品 | D 盘正式交付 | 工作区正式交付 |
|---|---|---|
| 1063 | {link('四个变体',main/prod['1063']/ver)} | {link('R4 工作区',local/prod['1063']/ver)} |
| 1066 | {link('六款礼品袋七图',main/prod['1066']/ver)} | {link('R4 工作区',local/prod['1066']/ver)} |

{link('35 份文件路径、分层源稿和双处副本哈希',src/'R4-逐张上架清单与SHA256.csv')}。运营从各产品的 R4-上架版 取用；早期 R2/R3 图仅作追溯。

## 本轮修正

| 图位 | 处理及签出范围 |
|---|---|
| 1063 全套 | 用实拍 9 填回粉缎结耳高光、提手穿入处和后方不透明纸面，红袋一并核查。浅色奶油玫瑰保留完整花瓣，红花去白边。 |
| 1063 02、04 | 02 的提手、结心、纸口和底部开口各有独立实拍局部。04 复查深红背景叶缘、粉花轮廓和桌面接触影。 |
| 1063 01、05、06 | 首图按一卖件数展示。05 采用玄关桌面场景，图注明确。06 手持花茎在实拍袋口处被遮挡，展示插花使用方法，属于合成示意。 |
| 1066 全套 | 用实拍 1 的织纹和包边恢复格纹心形袋三角回折纱面；按实拍 9 还原礼物印花款的斜切纱尾和散纱，去掉台面斜线及灰边，再验证实际 JPEG 的半透效果。 |
| 1066 01–04 | 01 六款各一，第六款按实拍空袋展示。02 展示装卡效果、完整斜侧空袋与侧褶，并标示卡片不随售。03 袋深 8 cm 对应 3.15 in。04 只展示缝线、印花、侧褶。 |

## 验收边界

本轮按现有 23 张实拍完成，保留两份开发 Word 的七图顺序。5 张不同首图展示真实销售单位，四边为纯白。35 份均为 1600 × 1600 的 sRGB JPEG。GIMP 重开分层稿后导出，实际 JPG 经原尺寸、350 px 预览、母版深浅底和独立实拍配准检查，工作区与 D 盘终版逐文件复算 SHA-256。

门把手悬挂受力、两款防水性能和第六款绑带装填均无对应实拍或实测，因此使用文件名及图注明确的桌面、可见结构及空袋版本。插花画面是产品使用合成，不是现场操作摄影。未在卖家后台发布或取得平台审核结果。

{link('产品保真逐图签出',results/'保真/R4-保真逐图签出.csv')} · {link('上架视觉逐图签出',results/'上架/逐图视觉签出.csv')} · {link('最终实拍配准记录',results/'保真/实际导出配准统计.json')}

![[raw/assets/generated/1063-1066-GIMP/R4/1063-七图总览.jpg]]

![[raw/assets/generated/1063-1066-GIMP/R4/1066-七图总览.jpg]]

## 参见

- [[wiki/products/1063-情人节牛皮纸花束袋]]
- [[wiki/products/1066-闺蜜节透明礼品袋]]
- [[wiki/analyses/2026-12-04-1063和1066交付标准与实拍复核]]
- [[wiki/workflows/作图多角色复检与准出]]
"""
page.write_text(report,encoding='utf8')
for n,oldcase in [('1063','2026-12-04-1063花束袋-GIMP套图复检'),('1066','2026-12-04-1066闺蜜节礼品袋-GIMP套图复检')]:
 pf=root/'wiki/products'/(prod[n]+'.md');t=pf.read_text(encoding='utf8')
 t=t.replace(f'![[raw/assets/generated/1063-1066-GIMP/{n}-七图总览.jpg]]',f'![[raw/assets/generated/1063-1066-GIMP/R4/{n}-七图总览.jpg]]')
 if back not in t:t=t.replace('## 参见',back+'。当前运营取图使用 '+link('R4-上架版',main/prod[n]/ver)+'。\n\n## 参见')
 pf.write_text(t,encoding='utf8')
 cf=root/'wiki/cases'/(oldcase+'.md');t=cf.read_text(encoding='utf8')
 if back not in t:t=t.replace('> [!important] 最新复核：整套退回。','> [!success] 当前版本为 '+back+'，已按现有实拍通过两项复检。\n\n> [!note] 以下为 R2/R3 退回记录。',1)
 cf.write_text(t,encoding='utf8')
pf=root/'wiki/analyses/2026-12-04-1063和1066交付标准与实拍复核.md';t=pf.read_text(encoding='utf8')
if back not in t:t=t.replace('**两套当前均退回整套准出。**','> [!note] 本页记录 R2/R3 的退回原因。当前可用版本见'+back+'。\n\n**R2/R3 当时均退回整套准出。**')
pf.write_text(t,encoding='utf8')
pf=root/'wiki/index.md';t=pf.read_text(encoding='utf8').replace('（1063、1066 当前均须返修）','（R2/R3 历史退回记录）')
if back not in t:t=t.replace('## 使用方式','- '+back+'（四个花束袋变体及六款礼袋，35 张 JPEG）\n\n## 使用方式',1)
pf.write_text(t,encoding='utf8')
pf=root/'wiki/log.md'
if back not in pf.read_text(encoding='utf8'):
 with pf.open('a',encoding='utf8') as h:h.write('\n## 2026-12-04 1063 与 1066 R4 正式交付\n\n- 实拍蒙版、花材白边、四处结构、插花动作及透明袋侧面返修后，用 GIMP 重开并导出。25 幅独立画面两项复检通过，35 张按款归档并复算双处哈希。见'+back+'。\n')
print('release verified',len(items),len(full),len(hs[0]),len(hs[1]))

