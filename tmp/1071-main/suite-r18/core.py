from pathlib import Path
from shutil import copyfile
import runpy
import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
root=Path('tmp/1071-main'); w=root/'suite-r18'
job=Path('output/amazon-image-jobs/1071-24套2027羊年项链')
base=job/'七图按开发文档修订-R12'; assets=Path('raw/assets/generated/1071/suite-r18'); assets.mkdir(exist_ok=True,parents=True)
names=[p.name for p in sorted(base.glob('*.jpg'))]
icc=Image.open(base/names[0]).info['icc_profile']
res=Image.Resampling.LANCZOS
r11=runpy.run_path(str(root/'suite-r11.py'));r7=r11['r7']
def save(n,im):
 p=assets/f'1071-R18-{n:02d}.jpg'
 im.convert('RGB').resize((1600,1600),res).save(p,quality=96,subsampling=0,icc_profile=icc)
 if n>=4: r11['r8']['tag_person'](p)
def first():
 im=Image.open(base/names[0]).convert('RGB')
 a=np.asarray(im,dtype=np.float32);r,g,b=a.transpose(2,0,1)
 weight=np.clip((r-b-13)/35,0,1)*np.clip((g-b-6)/26,0,1)*np.clip((g-.58*r)/50,0,1)
 detail=a-cv2.GaussianBlur(a,(0,0),2.2)
 lift=np.clip(1-(np.abs(g-144)/125)**2,0,1)
 out=a+weight[:,:,None]*(.29*detail+lift[:,:,None]*np.array([3.,4.,3.]))
 save(1,Image.fromarray(np.uint8(np.clip(out,0,255))))
def font(name,size):return ImageFont.truetype('C:/Windows/Fonts/'+name+'.ttf',size)
def fit(canvas,im,center,height):
 tile=im.resize((round(im.width*height/im.height),height),res)
 shadow=Image.new('RGBA',tile.size,(75,47,27));shadow.putalpha(tile.getchannel('A').filter(ImageFilter.GaussianBlur(5)).point(lambda v:round(v*.15)))
 x=round(center[0]-tile.width/2);y=round(center[1]-height/2)
 canvas.alpha_composite(shadow,(x+3,y+6));canvas.alpha_composite(tile,(x,y))
def second():
 im=Image.new('RGBA',(1600,1600),'#fcf9f3');d=ImageDraw.Draw(im)
 ink='#56241f';dark='#312a27';muted='#6b574b';line='#bc9b73'
 d.text((76,61),'24 Necklace Gift Sets',font=font('georgia',86),fill=ink,anchor='lt')
 d.text((81,184),'24 adjustable necklaces  +  24 velvet gift bags',font=font('segoeui',41),fill=dark,anchor='lt')
 d.line((80,265,1518,265),fill=line,width=2)
 bag=r11['attachment_gold'](Image.open(root/'bag-1.png').convert('RGBA'),'bag-1.png')
 charm=r7['teaser'](Image.open(root/'suite-r11/detail-opaque.png').convert('RGBA'),966)
 # Photos use a common scale, measured against the body height without the drawstrings.
 ground=904;ppcm=61
 fit(im,bag,(1067,ground-9.5*ppcm/2),round(9.5*ppcm))
 fit(im,charm,(428,ground-4*ppcm/2),round(4*ppcm))
 d=ImageDraw.Draw(im)
 for x,y0,label in [(579,ground-4*ppcm,'4 cm'),(1395,ground-9.5*ppcm,'9.5 cm')]:
  y0=round(y0);d.line((x,y0,x,ground),fill=line,width=2)
  for y in [y0,ground]:d.line((x-8,y,x+8,y),fill=line,width=2)
  d.text((x+18,(y0+ground)//2),label,font=font('segoeui',28),fill=muted,anchor='lm')
 for x,title,cm,inch in [(426,'Goat pendant','3.5 × 4 cm','1.38 × 1.57 in'),(1067,'Velvet gift bag','7 × 9.5 cm','2.76 × 3.74 in')]:
  d.text((x,934),title,font=font('georgia',48),fill=ink,anchor='mt')
  d.text((x,1009),cm+'   /   '+inch,font=font('segoeuib',34),fill=dark,anchor='mt')
 d.line((80,1106,1518,1106),fill=line,width=2)
 original=Image.open(base/names[1]).convert('RGB')
 for i,label in enumerate(['Zodiac design for 2027','Adjustable cord','Velvet pouch included']):
  x=77+i*490; ox=84+i*485
  tile=original.crop((ox+7,1110,ox+452,1431))
  tile=ImageOps.fit(tile,(462,300),res)
  im.paste(tile,(x,1152)); d.text((x+231,1501),label,font=font('segoeuib',32),fill=ink,anchor='mm')
 save(2,im)
if __name__=='__main__':first();second()
