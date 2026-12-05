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
 'a':dict(neck=((12,133,65,366,.230,10),(11,166,68,742,.230,-5)), tilt=(0,3,-2,2,-1,2),
          rows=((11,165,64,998,.238,-1),(11,166,64,1275,.238,-1)), spread=(0,-3,3,0,3,-1), hero=(1390,1320,.905,13),
          bags=(('side',(1204,1260),.388,12),('front',(1199,1050),.510,5))),
 'b':dict(neck=((12,186,65,371,.229,17),(11,165,68,738,.229,-6)), tilt=(-3,-1,3,-2,2,2),
          rows=((10,165,70,982,.232,-1),(10,187,70,1248,.232,-1)), spread=(0,-3,3,0,3,-1), hero=(1397,1330,.895,10),
          bags=(('side',(1186,1341),.389,11),('side',(1154,1294),.389,11),('side',(1123,1247),.389,11),('front',(1175,1049),.491,4))),
 'c':dict(neck=((12,139,65,389,.221,8),(11,168,67,754,.221,8)), tilt=(-8,7,-8,7,-8,7),
          rows=((10,173,67,988,.238,-1),(10,176,67,1256,.238,-1)), spread=(0,-3,3,0,3,-1), hero=(1404,1330,.899,10),
          bags=(('side',(1243,1382),.365,12),('side',(1194,1336),.365,12),('side',(1145,1290),.365,12),('front',(1173,1058),.484,5))),
}
for label,opt in options.items():
 canvas=Image.new('RGBA',(3200,3200),'white')
 for row,(count,x0,dx,y,scale,rot) in enumerate(opt['neck']):
  for i in range(count):
   add(canvas,chain,(x0+dx*i,y+(0,1,0,-1,0,2)[i%6]),(109,1405),scale,rot+opt['tilt'][(i+row)%6],.062)
 for row,(count,x0,dx,y,scale,rot) in enumerate(opt['rows']):
  for i in range(count):
   add(canvas,front,(x0+dx*i,y+(i*.75)+(0,0,1,-1,1,-1)[i%6]),(472,573),scale,rot+opt['spread'][i%6]*.38,.173)
 for kind,at,sc,ang in opt['bags']:
  ex={'side':(side,(side.width*.52,side.height*.50)),'front':(front,(464,566)),'close':(close,(567,588))}
  im,pin=ex[kind];add(canvas,im,at,pin,sc,ang,.175)
 x,y,sc,ang=opt['hero'];add(canvas,chain,(x,y),(109,1405),sc,ang,.113)
 o=canvas.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)
 o.save(WORK/f'1071-ST-v10{label}.jpg',quality=98,subsampling=0,icc_profile=profile)
 o.resize((660,660),Image.Resampling.LANCZOS).save(WORK/f'preview-v10{label}.jpg',quality=96)
