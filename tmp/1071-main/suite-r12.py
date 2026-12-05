from functools import lru_cache
from pathlib import Path
from shutil import copyfile
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import numpy as np
import runpy
import sys

ROOT=Path('tmp/1071-main')
palette=runpy.run_path(str(ROOT/'suite-r11.py'))
r7=palette['r7']
r8=palette['r8']
job=palette['job']
src=palette['draft']
names=palette['names']
srgb=palette['srgb']
assets=Path('raw/assets/generated/1071/suite-r12')
work=ROOT/'suite-r12'
draft=job/'\u4e03\u56fe\u6309\u5f00\u53d1\u6587\u6863\u4fee\u8ba2-R12'
for p in (work,draft):
    p.mkdir(parents=True,exist_ok=True)
res=Image.Resampling.LANCZOS
r7['open_product'].__globals__['metal']=palette['attachment_gold']
lay=r7['lay']
anchor=r7['anchor']
restore=r7['restore']
source_tile=r7['source_tile']
pt=r7['point']


@lru_cache(maxsize=5)
def product(name):
    return r7['open_product'](name)


def background(index):
    sources=sorted(assets.glob(f'*-{index:02d}-bg.*'))
    if not sources: raise FileNotFoundError(f'missing scene {index:02d}')
    with Image.open(sources[-1]) as im:
        return ImageOps.fit(im.convert('RGB'),(1600,1600),res).convert('RGBA')


def save(index,image):
    output=draft/names[index-1]
    image.convert('RGB').save(output,quality=96,subsampling=0,icc_profile=srgb)
    if index>=4:
        r8['tag_person'](output)


def put(canvas,name,position,scale,angle=0,shadow=.20,blur=13):
    lay(canvas,product(name),pt(position),scale,angle,shadow,blur)


def keep_hands(canvas,plate,*polygons):
    for points in polygons:
        restore(canvas,plate,points,soft=1.15)


def necklace(canvas,left,right,knot,scale,lean=0,diameter=4.9):
    bank=r7['fabric_bank']()
    xl,yl=left; xr,yr=right;x,y=knot
    def span(start,end,direction):
        x0,y0=start;x1,y1=end
        dx=x1-x0;dy=y1-y0
        return [(start,(x0+dx*.16+direction*4,y0+dy*.28),(x0+dx*.66,y0+dy*.78),end)]
    r8['fitted_cord'](canvas,span(left,(x-1.85,y),-1),diameter,bank)
    r8['fitted_cord'](canvas,span(right,(x+1.85,y),1),diameter*.96,bank,True)
    detail=Image.open(palette['work']/'detail-opaque.png').convert('RGBA')
    translucent=Image.open(palette['work']/'detail-transparent.png').convert('RGBA')
    yrows=np.arange(detail.height)
    weight=.60+.40*np.clip((1065-yrows)/105,0,1)
    overlay_mask=np.broadcast_to(np.uint8(weight[:,None]*255),(detail.height,detail.width))
    detail=Image.composite(detail,translucent,Image.fromarray(overlay_mask))
    tile,off=source_tile(detail,(419,450,995,1670))
    anchor(canvas,tile,(724-off[0],450-off[1]),pt(knot),scale,lean,.15,4)


def tabletop():
    a=background(3)
    chain=palette['scene_mask'](product('necklace-27-r3.png'))
    put(a,'bag-1.png',(232,378),.447,23,.22,17)
    put(a,'bag-14.png',(804,765),.499,-16,.23,18)
    anchor(a,chain,(109,1405),pt((396,737)),.596,-19,.22,13)
    anchor(a,chain,(109,1405),pt((653,459)),.574,-35,.19,12)
    save(3,a)


def reunion():
    original=background(7); a=original.copy()
    necklace(a,(431,487),(548,482),(493,611),.150,-2,4.8)
    tied=product('bag-14.png')
    r7['contact'](a,(613,944),(58,12),.19,12)
    put(a,'bag-9-r1.png',(613,935),.175,7,.16,9)
    anchor(a,tied,(555,13),pt((627,618)),.142,4,.14,7)
    keep_hands(a,original,
      [(604,604),(611,600),(623,600),(635,603),(644,610),(647,616),(643,624),(633,630),(623,632),(611,630),(605,625),(603,620)],
      [(510,677),(524,669),(543,668),(558,671),(572,675),(602,677),(622,680),(646,679),(667,674),(678,676),(683,683),(679,690),(665,697),(642,702),(620,705),(591,706),(571,710),(549,716),(527,719),(515,711),(510,698)])
    save(7,a)


def packing():
    original=background(4); a=original.copy()
    detail=Image.open(palette['work']/'detail-opaque.png').convert('RGBA')
    charm,off=source_tile(detail,(411,430,1000,1667))
    chain=palette['scene_mask'](product('necklace-27-r3.png'))
    anchor(a,chain,(109,1405),pt((528,749)),.404,83,.19,10)
    put(a,'bag-14.png',(320,551),.322,-12,.22,15)
    r7['contact'](a,(629,714),(63,16),.27,15)
    put(a,'bag-1.png',(633,623),.362,5,.25,14)
    put(a,'bag-9-r1.png',(674,791),.239,9,.21,13)
    anchor(a,charm,(713-off[0],431-off[1]),pt((500,333)),.256,24,.066,6)
    keep_hands(a,original,
      [(472,317),(480,301),(492,300),(505,307),(514,314),(526,321),(525,332),(516,339),(512,341),(502,337),(495,340),(488,338),(480,330)],
      [(694,535),(712,520),(736,506),(755,489),(781,473),(801,467),(815,480),(801,494),(789,509),(777,523),(764,535),(749,551),(731,567),(714,574),(700,571),(692,563),(689,554)])
    save(4,a)


def wearing():
    original=background(5); a=original.copy()
    necklace(a,(548,457),(716,454),(642,659),.156,-1,5.0)
    put(a,'bag-14.png',(335,430),.215,-25,.11,6)
    keep_hands(a,original,
      [(241,430),(243,426),(250,422),(258,422),(267,426),(277,430),(288,435),(299,442),(310,451),(321,458),(332,466),(344,474),(356,481),(369,487),(380,493),(391,504),(391,531),(378,524),(368,516),(357,510),(343,503),(330,496),(318,490),(305,483),(292,478),(281,475),(271,464),(258,455),(249,446),(245,440)],
      [(366,458),(369,452),(377,447),(383,446),(391,450),(398,456),(406,467),(412,478),(414,490),(410,503),(405,511),(394,513),(385,501),(377,487),(369,473)],
      [(355,507),(364,506),(377,512),(387,523),(389,540),(376,537),(366,530),(357,523),(352,515)])
    save(5,a)


def decorating():
    original=background(6); a=original.copy()
    necklace(a,(740,371),(862,351),(809,552),.145,0,4.85)
    hanging=palette['scene_mask'](product('necklace-27-r3.png'))
    anchor(a,hanging,(213,10),pt((249,451)),.296,-8,.055,5)
    keep_hands(a,original,
      [(234,447),(242,438),(248,437),(257,438),(265,443),(270,449),(278,452),(283,456),(278,466),(268,469),(259,467),(249,464),(240,460),(233,455)])
    r7['contact'](a,(155,909),(55,10),.21,12)
    put(a,'bag-9-r1.png',(153,888),.245,7,.19,9)
    save(6,a)


scenes={3:tabletop,4:packing,5:wearing,6:decorating,7:reunion}
if __name__=='__main__':
    indices=[int(i) for i in sys.argv[1:]] or sorted(scenes)
    for i in (1,2):
        copyfile(src/names[i-1],draft/names[i-1])
    for i in indices:
        scenes[i]()
        print(f'Exported {i:02}',flush=True)
