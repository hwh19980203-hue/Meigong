from pathlib import Path
import runpy
import numpy as np
from PIL import Image,ImageCms

WORK=Path('tmp/1071-main')
mod=runpy.run_path(str(WORK/'compose-v9-straight-r3.py'))
add=mod['add']; grade=mod['grade']; finish=mod['finish']
metal=runpy.run_path(str(WORK/'finish-r7.py'))['metal_finish']
chain=metal(grade(Image.open(WORK/'necklace-27-r3.png').convert('RGBA'),1.0))
front=metal(grade(Image.open(WORK/'bag-1.png').convert('RGBA'),1.1),'bag-1.png')
close=metal(grade(Image.open(WORK/'bag-14.png').convert('RGBA'),.9),'bag-14.png')
side=metal(finish(Image.open(WORK/'bag-9-r1.png').convert('RGBA')),'bag-9-r1.png')
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()

def necklace_detail(chain,start):
    tile=chain.crop((0,start,chain.width,chain.height))
    # The two photographed strands fade at the same horizontal crop line.
    # A short edge transition distinguishes the detail crop from knotted ends.
    matte=np.asarray(tile.getchannel('A')).copy()
    n=15
    gain=np.linspace(.09,1,n)
    matte[:n]=np.uint8(np.round(matte[:n]*gain[:,None]))
    tile.putalpha(Image.fromarray(matte))
    return tile,(109,1405-start)


options={
 'a':dict(neck=((12,139,72,321,.343,0),(11,170,74,640,.343,0)), start=823,
          rows=((10,154,70,913,.232,-1),(10,168,70,1188,.232,-1)), spread=(0,-3,3,0,3,-1), hero=(1390,1340,.895,10),
          bags=(('side',(1220,1350),.378,10),('side',(1190,1304),.378,10),('side',(1160,1258),.378,10),('front',(1197,1050),.498,4))),
 'b':dict(neck=((12,142,71,330,.351,0),(11,178,72,646,.351,0)), start=874,
          rows=((10,154,70,925,.232,-1),(10,168,70,1204,.232,-1)), spread=(0,-3,3,0,3,-1), hero=(1390,1340,.895,10),
          bags=(('side',(1220,1350),.378,10),('side',(1190,1304),.378,10),('side',(1160,1258),.378,10),('front',(1197,1050),.498,4))),
}
for label,opt in (('r7',options['a']),):
 canvas=Image.new('RGBA',(3200,3200),'white')
 crop,eye=necklace_detail(chain,opt['start'])
 for row,(count,x0,dx,y,scale,rot) in enumerate(opt['neck']):
  for i in range(count):
   add(canvas,crop,(x0+dx*i,y),eye,scale,rot,.068)
 for row,(count,x0,dx,y,scale,rot) in enumerate(opt['rows']):
  for i in range(count):
   add(canvas,close,(x0+dx*i,y+(i*.6)+(0,0,1,-1,1,-1)[i%6]),(567,588),scale*.91,rot+opt['spread'][i%6]*.38,.145)
 for kind,at,sc,ang in opt['bags']:
  ex={'side':(side,(side.width*.52,side.height*.50)),'front':(front,(464,566)),'close':(close,(567,588))}
  im,pin=ex[kind];add(canvas,im,at,pin,sc,ang,.175)
 x,y,sc,ang=opt['hero'];add(canvas,chain,(x,y),(109,1405),sc,ang,.113)
 o=canvas.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)
 o.save(WORK/'1071-ST-v11-r7.jpg',quality=98,subsampling=0,icc_profile=profile)
 o.resize((660,660),Image.Resampling.LANCZOS).save(WORK/'preview-v11-r7.jpg',quality=96)
 o.resize((360,360),Image.Resampling.LANCZOS).save(WORK/'mobile-v11-r7.jpg',quality=96)
 o.crop((914,610,1545,1485)).save(WORK/'hero-v11-r7.jpg',quality=96)
 o.crop((41,815,951,1435)).save(WORK/'pouches-v11-r7.jpg',quality=96)
