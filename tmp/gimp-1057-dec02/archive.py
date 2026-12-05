from pathlib import Path
import shutil,hashlib,json
from PIL import Image as I,ImageDraw as D,ImageFont,ImageOps as O
base=Path('output/GIMP重制-1057与976')
R=I.Resampling.LANCZOS
art=Path('raw/assets/generated');db=Path('D:/黑伞美工交付'); local=Path('output/imagegen')
font=ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',24);large=ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc',36)
verified={}
def sha(f):return hashlib.sha256(f.read_bytes()).hexdigest()
def safecopy(src,dst):
 dst.parent.mkdir(parents=True,exist_ok=True)
 if dst.exists():assert sha(src)==sha(dst),dst
 else:shutil.copy2(src,dst)
 assert sha(src)==sha(dst)
for n,product,accept,sub in [('1057','1057-圣诞蛋糕袜',{2,3,5},Path('已准出附图/GIMP精修版')),('976','976-圣诞热巧克力派对礼物',set(range(1,8)),Path('GIMP精修版'))]:
 fs=sorted((base/n).glob('*.jpg'));assert len(fs)==7 and len(list((base/n).glob('*.xcf')))==7
 sheet=I.new('RGB',(1700,970),'#f3eee7');d=D.Draw(sheet);d.text((24,9),product.replace('-','  '),font=large,fill='#3d2e28')
 for i,f in enumerate(fs):
  seq=i+1;im=I.open(f);assert im.size==(1600,1600) and im.mode=='RGB' and im.info.get('icc_profile')
  x=20+420*(i%4);y=73+446*(i//4);sheet.paste(im.resize((397,397),R),(x,y));label=f.stem.split('-旋盖')[0].replace('（ST）','').replace('（CCT）','').replace('（XJT）','');state=' · 审阅' if seq not in accept else (' · 旋盖替代' if n=='976' and seq==3 else '')
  d.text((x,y+400),label+state,font=font,fill='#543b30')
  if seq in accept:
   for root in [db,local]:safecopy(f,root/product/sub/f.name)
  verified[f'{n}/{f.name}']=sha(f)
 dst=base/(n+'-七图预览.jpg');sheet.save(dst,quality=94,subsampling=0)
 safecopy(dst,art/n/'GIMP-20261202'/dst.name)
 assert len(list((db/product/sub).glob('*.jpg')))==len(accept)
 assert len(list((local/product/sub).glob('*.jpg')))==len(accept)
pair=I.new('RGB',(1250,675),'#f4f0ea');d=D.Draw(pair)
for j,(n,label) in enumerate([('1057','1057  圣诞蛋糕袜 · 首图审阅稿'),('976','976  圣诞热巧克力派对礼物')]):
 x=17+j*625;im=I.open(next((base/n).glob('01-*.jpg')));pair.paste(im.resize((596,596),R),(x,13));d.text((x+2,621),label,font=font, fill='#49382e')
pair.save(base/'两款首图.jpg',quality=94,subsampling=0)
Path('tmp/gimp-1057-dec02/final-hashes.json').write_text(json.dumps(verified,ensure_ascii=False,indent=2),encoding='utf8')
print('Verified 14 JPEGs, 14 XCFs, 10 double archived JPEGs')
