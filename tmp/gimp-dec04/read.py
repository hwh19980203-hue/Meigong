from pathlib import Path
from zipfile import ZipFile
from lxml import etree as E
from PIL import Image, ImageOps, ImageDraw
from io import BytesIO
p=Path(__file__).parent
for no in ('1063','1066'):
 src=Path('D:/黑伞美工知识库')/no
 def sheet(photos,name):
  rows=(len(photos)+3)//4; out=Image.new('RGB',(880,rows*206),'#ddd9d5');d=ImageDraw.Draw(out)
  for i,(key,im) in enumerate(photos):
   im=ImageOps.exif_transpose(im).convert('RGB'); im.thumbnail((214,180))
   x=i%4*220;y=i//4*206;out.paste(im,(x+(220-im.width)//2,y));d.text((x+6,y+182),str(key),fill='black')
  out.save(p/(no+name+'.jpg'))
 sheet([(f.stem.split('-')[-1],Image.open(f)) for f in sorted((src/'实拍图').glob('*.jpg'),key=lambda f:int(f.stem.split('-')[-1]))],'photos')
 with ZipFile(next(src.glob('*.docx'))) as z:
  rels={a.get('Id'):a.get('Target') for a in E.fromstring(z.read('word/_rels/document.xml.rels'))}; root=E.fromstring(z.read('word/document.xml'));ns=root.nsmap
  for para in root.xpath('//w:p',namespaces=ns):
   s=''.join(para.xpath('.//w:t/text()',namespaces=ns)); imgs=[rels[k] for k in para.xpath('.//a:blip/@r:embed',namespaces={**ns,'a':'http://schemas.openxmlformats.org/drawingml/2006/main'})]
   if s or imgs:print(no,s,*imgs)
  pics=[]
  for k in z.namelist():
   if k.startswith('word/media/'):
    try:pics.append((Path(k).name,Image.open(BytesIO(z.read(k)))))
    except:pass
  sheet(pics,'doc')

