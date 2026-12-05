from zipfile import ZipFile
from pathlib import Path
from lxml import etree as E
from PIL import Image, ImageOps,ImageDraw
from io import BytesIO
b=Path('tmp/gimp-1057-dec02')
for product in ('1057','976'):
 d=Path('D:/黑伞美工知识库')/product
 with ZipFile(next(d.glob('*.docx'))) as z:
  xml=E.fromstring(z.read('word/document.xml'))
  ns=xml.nsmap
  print(product)
  for p in xml.xpath('//w:p',namespaces=ns):
   line=''.join(p.xpath('.//w:t/text()',namespaces=ns));imgs=p.xpath('.//a:blip/@r:embed',namespaces={'a':'http://schemas.openxmlformats.org/drawingml/2006/main','r':ns['r']})
   if line.strip() or imgs: print(line.strip(),' '.join(imgs))
  files=[(Path(f).name, Image.open(BytesIO(z.read(f))).copy()) for f in z.namelist() if f.startswith('word/media/') and not f.endswith('/')]
 photos=[(p.stem,ImageOps.exif_transpose(Image.open(p))) for p in sorted(d.glob('*/*')) if p.suffix.lower() in ('.png','.jpg')]
 for label, group in [('doc',files),('photos',photos)]:
  sheet=Image.new('RGB',(250*4,215*((len(group)+3)//4)),'#eeeae3');draw=ImageDraw.Draw(sheet)
  for i,(name,pic) in enumerate(group):
   pic.thumbnail((245,184));x=i%4*250;y=i//4*215;sheet.paste(pic,(x+(250-pic.width)//2,y));draw.text((x+6,y+185),name.replace('img_v3_0217','')[:24].encode('ascii','replace').decode(),fill='black')
  sheet.save(b/(product+label+'.jpg'))
