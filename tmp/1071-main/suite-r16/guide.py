from pathlib import Path
import cv2,numpy as np,runpy
from PIL import Image,ImageDraw,ImageFilter
root=Path('tmp/1071-main');w=root/'suite-r16'
palette=runpy.run_path(str(root/'suite-r11.py'))
im=Image.open(next(Path('raw/assets/generated/1071/suite-r15').glob('*06b.jpg'))).convert('RGB')
orig=np.asarray(im)
mask=Image.new('L',im.size)
d=ImageDraw.Draw(mask)
d.polygon([(640,577),(913,579),(912,854),(642,853)],fill=255)
d.polygon([(451,619),(477,617),(493,645),(520,617),(542,620),(533,654),(513,678),(513,700),(557,728),(557,805),(445,805),(446,704),(482,693),(480,667)],fill=255)
clean=cv2.inpaint(orig,np.asarray(mask),8,cv2.INPAINT_TELEA)
canvas=Image.fromarray(clean).convert('RGBA')
bag=palette['attachment_gold'](Image.open(root/'bag-14.png').convert('RGBA'),'bag-14.png')
bag=bag.resize((350,354),Image.Resampling.LANCZOS)
canvas.alpha_composite(bag,(606,575))
# Restore the original gripping fingers across the pouch base.
m=Image.new('L',im.size);d=ImageDraw.Draw(m)
d.polygon([(644,829),(660,822),(690,816),(706,818),(717,824),(720,836),(715,848),(709,855),(737,850),(782,846),(829,850),(848,856),(838,869),(641,880)],fill=255)
canvas.paste(im,(0,0),m.filter(ImageFilter.GaussianBlur(1)))
detail=Image.open(root/'suite-r11/detail-transparent.png').convert('RGBA').crop((419,450,995,1670))
detail=detail.resize((90,188),Image.Resampling.LANCZOS)
canvas.alpha_composite(detail,(451,645))
# Bridge the two cord ends into the real central bead stack in the guidance image.
d=ImageDraw.Draw(canvas)
d.line([(454,614),(475,633),(498,647)],fill=(151,39,22),width=4)
d.line([(539,614),(514,635),(498,647)],fill=(144,40,25),width=4)
canvas.convert('RGB').save(w/'guide.jpg',quality=97)
