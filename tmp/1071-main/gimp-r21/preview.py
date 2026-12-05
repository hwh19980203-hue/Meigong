from pathlib import Path
from PIL import Image
import json
w=Path('tmp/1071-main/gimp-r21')
layers=json.loads((w/'layers.json').read_text('utf8'))
b=Image.new('RGB',(1500,500),'white')
for j in range(5,8):
 im=Image.new('RGBA',(1600,1600))
 for it in layers[str(j)]:im.alpha_composite(Image.open(it['file']).convert('RGBA'),(it['x'],it['y']))
 b.paste(im.resize((500,500),Image.Resampling.LANCZOS),((j-5)*500,0))
 for k,box in enumerate({5:[(270,650,605,970)],6:[(235,508,523,891)],7:[(670,840,945,1115),(171,837,290,1058)]}[j]):
  im.crop(box).convert('RGB').save(w/f'hand{j}-{k}.jpg',quality=97)
b.save(w/'people.jpg',quality=96)

