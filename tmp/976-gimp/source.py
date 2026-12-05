from pathlib import Path
from zipfile import ZipFile
from PIL import Image,ImageDraw
from lxml import etree
from io import BytesIO
src=Path('D:/黑伞美工知识库');p=next((src/'976').glob('*.docx'));w=Path('tmp/976-gimp')
z=ZipFile(p); doc=etree.fromstring(z.read('word/document.xml')); ns=doc.nsmap
for para in doc.xpath('//w:p',namespaces=ns):
 s=''.join(para.xpath('.//w:t/text()',namespaces=ns)); print(s) if s else None
groups={'Doc':[(Path(n).stem, Image.open(BytesIO(z.read(n))).convert('RGB')) for n in z.namelist() if n.startswith('word/media/') and n.lower().endswith(('.png','.jpg','.jpeg'))],'Source':[(x.stem[:23],Image.open(x).convert('RGB')) for x in sorted((src/'976'/'实拍').glob('*'))],'House':[(x.stem,Image.open(x).convert('RGB')) for x in sorted(next(next(src.glob('06*热巧克力派对礼物')).glob('*主图')).glob('*'))]}
for key,a in groups.items():
 sheet=Image.new('RGB',(275*4,250*((len(a)+3)//4)), 'silver');d=ImageDraw.Draw(sheet)
 for i,(l,v) in enumerate(a):
  v.thumbnail((265,220));x=(i%4)*275;y=(i//4)*250;sheet.paste(v,(x,y));d.text((x,y+222),l,fill='black')
 sheet.save(w/(key+'.jpg'))

