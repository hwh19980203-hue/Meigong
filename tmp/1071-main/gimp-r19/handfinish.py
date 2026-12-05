from pathlib import Path
import json
import numpy as np
from PIL import Image,ImageDraw,ImageFilter
w=Path('tmp/1071-main/gimp-r19')
spec=json.loads((w/'layers.json').read_text('utf8'));items=spec['6']
original=Image.open('raw/assets/generated/1071/suite-r17/1071-06-R17.jpg').convert('RGB')
def outline(pts,origin):
 return [(origin[0]+x/2,origin[1]+y/2) for x,y in pts]
def matte(paths):
 out=Image.new('L',(3200,3200));d=ImageDraw.Draw(out)
 for p in paths:d.polygon([(round(x*2),round(y*2)) for x,y in p],fill=255)
 return out.resize((1600,1600),Image.Resampling.LANCZOS).filter(ImageFilter.GaussianBlur(.45))
def record(name,im,mask,tag):
 top=im.convert('RGBA');top.putalpha(mask);box=mask.getbbox();p=w/(tag+'.png');top.crop(box).save(p)
 return {'name':name,'file':str(p.absolute()),'x':box[0],'y':box[1]}
# These points follow the real photographed boundary where the former pouch met each finger.
top=outline([(-88,138),(4,106),(126,80),(222,72),(266,81),(283,98),(288,114),(289,135),(278,138),(261,142),(239,149),(215,160),(198,166),(183,176),(178,185),(183,205),(193,229),(208,255),(225,279),(246,298),(257,308),(256,317),(250,332),(236,347),(216,355),(200,361),(171,365),(167,375),(159,392),(149,405),(137,417),(119,425),(97,428),(80,443),(35,479),(-65,487)],(445,765))
thumb=outline([(-28,235),(14,208),(19,187),(26,171),(40,156),(55,148),(78,144),(103,141),(140,140),(176,141),(214,145),(253,149),(291,151),(331,151),(368,152),(405,155),(435,160),(438,142),(440,124),(448,110),(460,99),(477,92),(500,85),(527,81),(555,80),(587,82),(623,88),(665,98),(707,110),(749,121),(784,129),(822,134),(857,135),(918,136),(929,238),(946,310),(-38,315)],(448,1220))
m=np.asarray(matte([top,thumb]),dtype=float)
y,x=np.indices(m.shape)
# Fade on the far side of the held body, leaving the photographed long tassels in front.
lower=(y>1190);m[lower]*=np.clip((x[lower]-464)/23,0,1)*np.clip((860-x[lower])/27,0,1)*np.clip((1381-y[lower])/23,0,1)
source=np.asarray(original)
# Continue the lit upper surface of the supporting finger through the narrow gap behind the bag.
edge=np.interp(x,[460,478,501,522,557,582,617,645,667],[1321,1303,1291,1290,1291,1294,1296,1298,1300])
wgt=np.clip((x-466)/25,0,1)*np.clip((691-x)/30,0,1)*np.clip((y-1273)/9,0,1)*np.clip((edge+9-y)/8,0,1)
sample=source[np.clip(np.maximum(y,np.round(edge+4)).astype(int),0,1599),x].astype(float)
shade=np.clip((edge-y)/17,0,1)
sample*=1-.15*shade[:,:,None]
basefix=record('托手接触阴影',Image.fromarray(np.uint8(sample)),Image.fromarray(np.uint8(wgt*255)),'skin-shadow')
items.pop()
items.insert(1,basefix)
items.append(record('原场景双手 · 原尺寸边缘遮挡',original,Image.fromarray(np.uint8(m)),'skin-precise'))
(w/'layers.json').write_text(json.dumps(spec,ensure_ascii=False),encoding='utf8')

