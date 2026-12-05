from pathlib import Path
from PIL import Image, ImageOps

# Reuse the photographic masks without executing the historical exports.
source = Path(__file__).with_name("make.py").read_text(encoding="utf8")
exec(source.split("place(box,68")[0])
exec("raw=Image.open(files[6]).convert('RGBA')\n" + source.split("shape=np.zeros((800,600)")[1].split("place(tilted,230")[0].join(["shape=np.zeros((800,600)", ""]))

def rotate_trim(layer, angle):
    result=layer.rotate(angle,expand=True,resample=Image.Resampling.BICUBIC)
    return result.crop(result.getbbox())

# The card and its actual bracelet share the box opening.
place(box,65,85,680,590)
place(card,185,305,274,225)
place(brace,58,1188,288,240)
place(tilted,695,235,830,940)
place(pouch,583,62,605,342)
place(cup,365,710,285,508)
place(key,68,755,208,360)
place(rotate_trim(neck,76),368,1270,790,212)
place(ear,1220,1180,115,191)
place(ear,1360,1180,115,191)
canvas.save(base/"1034-ST-flatlay-v10.jpg",quality=98,subsampling=0)
canvas.resize((350,350),Image.Resampling.LANCZOS).save(base/"flatlay-mobile-v10.jpg",quality=96)
