from pathlib import Path
import runpy
from PIL import Image, ImageFilter
import numpy as np

root = Path('tmp/1071-main')
scene = runpy.run_path(str(root/'suite-r12.py'))
work = root/'suite-r14'
work.mkdir(exist_ok=True)

def worn(canvas,*args):
    bank = scene['r7']['fabric_bank']()
    cord = scene['r8']['fitted_cord']
    cord(canvas, [((754,346),(750,356),(744,367),(741,384)),
                  ((741,384),(738,414),(750,458),(766.2,492))], 6.0, bank)
    cord(canvas, [((865,341),(863,353),(856,372),(849,386)),
                  ((849,386),(837,421),(802,465),(769.7,492))], 6.2, bank, True)
    base = scene['palette']['work']
    detail = Image.open(base/'detail-opaque.png').convert('RGBA')
    trans = Image.open(base/'detail-transparent.png').convert('RGBA')
    yy=np.arange(detail.height)
    weight=.16+.84*np.clip((1035-yy)/130,0,1)
    mask=Image.fromarray(np.broadcast_to(np.uint8(255*weight[:,None]),(detail.height,detail.width)))
    im=Image.composite(detail,trans,mask)
    tile,offset=scene['source_tile'](im,(419,450,995,1670))
    tile=tile.filter(ImageFilter.GaussianBlur(.42))
    scene['anchor'](canvas,tile,(724-offset[0],450-offset[1]),scene['pt']((768,492)),.125,-1.2,.26,3.6)

scene['decorating'].__globals__.update(draft=work,necklace=worn)
scene['decorating']()
p=work/scene['names'][5]
with Image.open(p) as im:
    im.resize((800,800),Image.Resampling.LANCZOS).save(work/'preview.jpg',quality=96)
    assert im.size==(1600,1600) and im.info.get('icc_profile') and b'contains-synthetic-performer' in im.info['xmp']

