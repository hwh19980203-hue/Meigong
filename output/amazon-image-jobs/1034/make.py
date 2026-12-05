from pathlib import Path
import numpy as np, cv2
from PIL import Image, ImageEnhance, ImageOps

base=Path(__file__).parent
files=sorted(Path(r'D:\黑伞美工知识库\1034\实拍').iterdir())
canvas=Image.new('RGB',(1600,1600),'white')
def cut(i,points,fine=False):
    im=Image.open(files[i]).convert('RGB')
    im.thumbnail((2200,2200))
    a=np.array(im); h,w=a.shape[:2]
    poly=np.array([(round(x*w/300),round(y*h/400)) for x,y in points],np.int32)
    mask=np.zeros((h,w),np.uint8);cv2.fillPoly(mask,[poly],255)
    if i==2:
        # Trace the actual cup profile and isolate bristles from the dark monitor.
        pts=[(80,101),(90,96),(145,205),(152,205),(143,93),(151,87),(151,51),(156,49),(161,87),(170,91),(179,203),(196,205),(216,203),(235,203),(247,205),(291,207),(307,206),(324,203),(329,206),(328,215),(325,218),(326,246),(326,335),(328,397),(325,432),(319,455),(310,479),(298,499),(282,516),(264,525),(240,531),(213,534),(187,531),(166,524),(150,513),(136,498),(122,475),(114,450),(109,428),(106,404),(106,368),(112,245),(114,243),(115,209),(119,206),(133,206)]
        edges=np.array([(round(x*w/450),round(y*h/600)) for x,y in pts],np.int32)
        mask[:]=0;cv2.fillPoly(mask,[edges],255)
        yy,xx=np.indices(mask.shape);br=(xx>w*142/450)&(xx<w*181/450)&(yy>h*96/600)&(yy<h*203/600)
        mask[br]=np.minimum(mask[br],np.clip((a[br].mean(1)-68)*7,0,255).astype(np.uint8))
    if fine:
        gray=cv2.cvtColor(a,cv2.COLOR_RGB2GRAY)
        smooth=cv2.morphologyEx(gray,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(55,55)))
        sat=cv2.cvtColor(a,cv2.COLOR_RGB2HSV)[:,:,1]
        alpha=np.maximum((smooth.astype(float)-gray-17)*17,(sat.astype(float)-35)*12)
        if i==1:
            corridor=np.zeros_like(mask)
            def ribbon(coords,width):
                xy=np.array([(round(x*w/300),round(y*h/400)) for x,y in coords],np.int32)
                cv2.polylines(corridor,[xy],False,255,round(width*w/300),cv2.LINE_AA)
            ribbon([(56,148),(77,134),(104,110),(133,97),(157,97),(184,105),(211,118),(240,143)],10)
            ribbon([(98,134),(88,163),(78,189),(79,217),(88,246),(112,268),(133,280),(158,284),(175,268),(193,242),(201,209),(201,179),(192,148),(186,125)],22)
            ribbon([(144,287),(145,309),(143,349)],25)
            mask=np.minimum(mask,corridor)
        mask=np.minimum(mask,np.uint8(np.clip(alpha,0,255)))
        if i==8:
            mask=np.minimum(mask,np.clip((sat.astype(float)-20)*16,0,255).astype('uint8'))
        n,labels,stats,_=cv2.connectedComponentsWithStats(np.uint8(mask>65))
        keep=np.flatnonzero(stats[:,cv2.CC_STAT_AREA]>max(15,w*h*.000035));keep=keep[keep!=0]
        mask*=np.isin(labels,keep)
        if i in (1,3,9,8):
            cs,_=cv2.findContours(mask,cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
            for c in cs:
                if cv2.contourArea(c)>100 and i!=8:
                    x,y,b,d=cv2.boundingRect(c)
                    if d<h*.22: cv2.drawContours(mask,[c],0,255,-1)
    im=ImageEnhance.Brightness(im).enhance(1.10); im.putalpha(Image.fromarray(mask));return im.crop(im.getbbox())
def place(im,x,y,w,h):
    im=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS);canvas.paste(im,(x,y),im)
box=cut(10,[(25,4),(295,4),(297,8),(297,101),(288,118),(278,127),(215,145),(236,317),(198,377),(48,369),(44,292),(44,222),(60,136),(18,110),(12,99),(12,88)])
tote=cut(6,[(43,66),(233,123),(230,322),(216,348),(18,378)])
pouch=cut(4,[(61,119),(78,120),(186,123),(201,108),(208,110),(205,124),(211,127),(233,296),(228,304),(37,314),(42,254)])
cup=cut(2,[(52,66),(60,63),(97,135),(104,136),(95,58),(102,54),(100,33),(105,32),(108,54),(115,59),(120,134),(217,134),(221,138),(218,145),(217,274),(812/4,318),(192,337),(174,349),(155,355),(128,355),(105,349),(89,336),(77,315),(71,292),(73,166),(77,137),(89,136)])
brace=cut(1,[(49,81),(247,80),(252,157),(220,169),(219,278),(170,316),(165,368),(117,368),(111,310),(65,283),(60,164),(48,162)],True)
ear=cut(3,[(88,157),(176,157),(179,303),(87,304)],True)
neck=cut(9,[(123,66),(165,66),(168,114),(146,116),(150,305),(158,352),(106,356),(111,307),(130,302)],True)
key=cut(8,[(89,153),(189,152),(183,214),(164,227),(201,227),(202,343),(91,343)],True)
card=cut(7,[(65,79),(211,80),(224,347),(58,354)])
place(box,68,90,850,775)
# Folded printed panel displayed inside the actual box; preserve the front lip.
tile=tote.rotate(-4,expand=True,resample=Image.Resampling.BICUBIC)
place(tile,222,297,470,457)
shell=ImageOps.contain(box,(850,775),Image.Resampling.LANCZOS)
front=shell.crop((0,int(shell.height*.84),shell.width,shell.height))
canvas.paste(front,(68,90+int(shell.height*.84)),front)
place(cup,1010,108,445,705)
place(pouch,60,845,730,358)
place(card,861,841,322,300)
place(key,1180,848,331,345)
place(brace,94,1220,440,280)
place(neck.rotate(69,expand=True,resample=Image.Resampling.BICUBIC),496,1238,610,260)
place(ear,1150,1195,140,260);place(ear,1310,1195,140,260)
canvas.save(base/'1034-ST-v2.jpg',quality=97,subsampling=0)
canvas.resize((350,350),Image.Resampling.LANCZOS).save(base/'mobile-v2.jpg')

# Angle the photographed bag so the gift box occludes the cropped strap tips.
canvas.paste('white',(0,0,1600,1600))
strap1=cut(6,[(129,11),(152,0),(133,88),(116,83)])
strap2=cut(6,[(159,0),(182,0),(201,35),(210,51),(200,114),(185,110),(188,65),(183,36)])
raw=Image.open(files[6]).convert('RGBA')
mask=np.zeros((400,300),np.uint8)
for pts in [[(44,63),(234,123),(230,325),(215,354),(16,379)],[(129,10),(152,0),(133,90),(116,86)],[(159,0),(181,0),(201,35),(209,52),(200,115),(185,112),(188,65),(183,36)]]:
    cv2.fillPoly(mask,[np.array(pts)],255)
mask=cv2.erode(mask,np.ones((3,3),np.uint8))
raw.putalpha(Image.fromarray(mask).resize(raw.size,Image.Resampling.LANCZOS))
raw=ImageEnhance.Brightness(raw).enhance(1.08)
tilted=raw.rotate(28,expand=True,resample=Image.Resampling.BICUBIC);tilted=tilted.crop(tilted.getbbox())
place(tilted,288,85,850,855)
place(box,46,60,545,530)
place(cup,1025,96,470,710)
place(pouch,62,740,730,490)
place(card,809,925,288,254)
place(key,1190,844,282,330)
place(brace,76,1240,425,260)
place(neck.rotate(69,expand=True,resample=Image.Resampling.BICUBIC),500,1252,585,260)
place(ear,1150,1210,135,251);place(ear,1310,1210,135,251)
canvas.save(base/'1034-ST-v5.jpg',quality=97,subsampling=0)
canvas.resize((350,350),Image.Resampling.LANCZOS).save(base/'mobile-v5.jpg')

# Use the developer's dimensions for relative product scale in the flat lay.
canvas.paste('white',(0,0,1600,1600))
place(tilted,140,75,1010,1180)
place(box,60,42,565,525)
place(cup,1190,180,222,400)
place(pouch,926,654,590,360)
place(card,1120,1015,195,194)
place(key,1340,1015,153,279)
place(brace,76,1280,265,215)
place(neck.rotate(69,expand=True,resample=Image.Resampling.BICUBIC),395,1273,690,235)
place(ear,1180,1300,89,155);place(ear,1310,1300,89,155)
canvas.save(base/'1034-ST-v6.jpg',quality=97,subsampling=0)
canvas.resize((350,350),Image.Resampling.LANCZOS).save(base/'mobile-v6.jpg')

# Flat folded bag body, placed over the open gift box, with strap ends tucked behind.
canvas.paste('white',(0,0,1600,1600))
place(box,75,85,520,510)
body=Image.open(files[6]).convert('RGBA')
xy=[(46,66),(230,125),(225,323),(214,349),(21,373),(28,311),(36,199)]
mask=np.zeros((400,300),np.uint8);cv2.fillPoly(mask,[np.array(xy)],255)
body.putalpha(Image.fromarray(mask).resize(body.size,Image.Resampling.LANCZOS))
body=ImageEnhance.Brightness(body).enhance(1.08)
body=body.rotate(10,expand=True,resample=Image.Resampling.BICUBIC);body=body.crop(body.getbbox())
place(body,421,100,820,958)
place(cup,1250,168,225,400)
place(pouch,76,722,564,366)
place(card,1022,1050,200,198)
place(key,1280,841,160,290)
place(brace,96,1205,291,224)
place(neck.rotate(69,expand=True,resample=Image.Resampling.BICUBIC),435,1240,610,260)
place(ear,1230,1240,90,158);place(ear,1360,1240,90,158)
canvas.save(base/'1034-ST-v7.jpg',quality=97,subsampling=0)
canvas.resize((350,350),Image.Resampling.LANCZOS).save(base/'mobile-v7.jpg')

canvas.paste('white',(0,0,1600,1600))
shape=np.zeros((800,600),np.uint8)
for pts in [[(46,66),(230,125),(225,323),(214,349),(21,373),(28,311),(36,199)],[(129,10),(152,0),(132,92),(116,88)],[(159,0),(181,0),(201,35),(209,52),(200,116),(185,113),(188,65),(183,36)]]:
    cv2.fillPoly(shape,[2*np.array(pts)],255)
raw.putalpha(Image.fromarray(shape).resize(raw.size,Image.Resampling.LANCZOS))
tilted=raw.rotate(28,expand=True,resample=Image.Resampling.BICUBIC);tilted=tilted.crop(tilted.getbbox())
place(tilted,230,215,890,990)
place(pouch,80,52,550,305)
place(box,64,818,470,427)
place(cup,1160,231,235,440)
place(card,954,817,210,202)
place(key,1240,815,190,307)
place(brace,87,1280,295,227)
place(neck.rotate(69,expand=True,resample=Image.Resampling.BICUBIC),430,1260,650,252)
place(ear,1190,1260,91,162);place(ear,1320,1260,91,162)
canvas.save(base/'1034-ST-v8.jpg',quality=97,subsampling=0)
canvas.resize((350,350),Image.Resampling.LANCZOS).save(base/'mobile-v8.jpg')
