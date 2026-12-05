from pathlib import Path
import runpy
from PIL import Image,ImageCms

WORK=Path('tmp/1071-main')
mod=runpy.run_path(str(WORK/'compose-v9-straight-r3.py'))
add=mod['add']; grade=mod['grade']; finish=mod['finish']
chain=grade(Image.open(WORK/'necklace-27-r3.png').convert('RGBA'),1.0)
front=grade(Image.open(WORK/'bag-1.png').convert('RGBA'),1.1)
close=grade(Image.open(WORK/'bag-14.png').convert('RGBA'),.9)
side=finish(Image.open(WORK/'bag-9-r1.png').convert('RGBA'))
profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()

options={
 'final':dict(neck=((12,178,65,382,.229,16),(11,160,68,748,.229,-6)), tilt=(-2,1,3,-2,2,1),
         rows=((10,154,70,989,.232,-1),(10,168,70,1257,.232,-1)), spread=(0,-3,3,0,3,-1), hero=(1390,1340,.895,10),
         bags=(('side',(1220,1350),.378,10),('side',(1190,1304),.378,10),('side',(1160,1258),.378,10),('front',(1197,1050),.498,4))),
}
for label,opt in options.items():
 canvas=Image.new('RGBA',(3200,3200),'white')
 for row,(count,x0,dx,y,scale,rot) in enumerate(opt['neck']):
  for i in range(count):
   add(canvas,chain,(x0+dx*i,y+(0,1,0,-1,0,2)[i%6]),(109,1405),scale,rot+opt['tilt'][(i+row)%6],.062)
 for row,(count,x0,dx,y,scale,rot) in enumerate(opt['rows']):
  for i in range(count):
   add(canvas,close,(x0+dx*i,y+(i*.6)+(0,0,1,-1,1,-1)[i%6]),(567,588),scale*.91,rot+opt['spread'][i%6]*.38,.145)
 for kind,at,sc,ang in opt['bags']:
  ex={'side':(side,(side.width*.52,side.height*.50)),'front':(front,(464,566)),'close':(close,(567,588))}
  im,pin=ex[kind];add(canvas,im,at,pin,sc,ang,.175)
 x,y,sc,ang=opt['hero'];add(canvas,chain,(x,y),(109,1405),sc,ang,.113)
 o=canvas.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)
 o.save(WORK/'1071-ST-v10d.jpg',quality=98,subsampling=0,icc_profile=profile)
 o.resize((660,660),Image.Resampling.LANCZOS).save(WORK/'preview-v10d.jpg',quality=96)
 o.resize((360,360),Image.Resampling.LANCZOS).save(WORK/'mobile-v10d.jpg',quality=96)
 o.crop((914,610,1545,1485)).save(WORK/'hero-v10d.jpg',quality=96)
 o.crop((41,815,951,1435)).save(WORK/'pouches-v10d.jpg',quality=96)
