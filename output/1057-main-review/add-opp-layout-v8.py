from pathlib import Path
from PIL import Image,ImageDraw,ImageFilter
p=Path('output/1057-main-review')
src=Image.open(p/'1057-ST-v7-confirmed-parts-review.jpg').convert('RGBA')
for i in range(6):
 bag=Image.new('RGBA',(158,219))
 d=ImageDraw.Draw(bag)
 d.polygon([(9,12),(145,10),(148,204),(11,207)],fill=(240,244,245,146))
 d.line([(9,12),(11,207),(148,204),(145,10)], fill=(167,177,181,173),width=3)
 d.line([(13,16),(141,14)],fill=(177,188,194,158),width=3)
 d.line([(15,197),(143,195)],fill=(170,181,183,151),width=3)
 d.line([(18,31),(20,191),(139,187)],fill=(255,255,255,250),width=4)
 d.line([(138,43),(119,67),(137,96)],fill=(249,251,252,250),width=4)
 d.line([(22,158),(35,173),(22,187)],fill=(188,198,203,137),width=2)
 bag=bag.rotate((i%3-1)*3,Image.Resampling.BICUBIC,expand=True)
 src.alpha_composite(bag,(209+i*236-bag.width//2,1385-bag.height//2))
out=p/'1057-ST-v8-complete-count-mockup.jpg'
src.convert('RGB').save(out,quality=97,subsampling=0)
src.resize((520,520),Image.Resampling.LANCZOS).convert('RGB').save(p/'1057-ST-v8-mobile.jpg',quality=95)
