from pathlib import Path
import math
import numpy as np
import cv2
from PIL import Image,ImageDraw,ImageFilter,ImageCms,ImageOps

WORK = Path('tmp/1071-main')
SOURCE = Path('D:/\u9ed1\u4f1e\u7f8e\u5de5\u77e5\u8bc6\u5e93/1071')
LZ = Image.Resampling.LANCZOS


def prepare_flat():
    photo = ImageOps.exif_transpose(Image.open(next(SOURCE.glob('*-9.jpg')))).convert('RGB').resize((1800,1350),LZ)
    def path(points):
        mask=Image.new('L',photo.size)
        ImageDraw.Draw(mask).polygon([(x*2,y*2) for x,y in points],fill=255)
        return np.asarray(mask.filter(ImageFilter.GaussianBlur(.9)), dtype=np.float32)/255
    body=path([(262,279),(308,277),(366,279),(411,275),(484,279),(531,275),(566,268),(590,260),(613,260),(620,263),(651,279),(684,297),(727,331),(753,351),(778,360),(794,367),(800,375),(799,385),(790,394),(776,400),(757,405),(732,410),(717,415),(682,426),(650,423),(608,429),(560,431),(518,435),(475,443),(443,444),(418,448),(404,449),(387,452),(337,456),(299,454),(295,450),(288,427),(283,401),(278,364),(271,325)])
    cords=path([(305,279),(307,264),(312,252),(323,242),(339,236),(341,227),(350,220),(361,218),(380,222),(385,229),(383,247),(378,259),(367,260),(355,258),(344,255),(335,267),(328,280),(319,283),(307,283)])
    cords=np.maximum(cords,path([(380,405),(410,410),(442,420),(476,427),(562,432),(614,433),(663,427),(670,417),(691,409),(719,405),(738,405),(750,413),(754,428),(764,424),(772,427),(774,434),(765,439),(750,443),(749,474),(741,485),(715,485),(685,482),(666,471),(660,457),(650,450),(606,459),(570,465),(537,472),(507,480),(478,484),(449,482),(417,476),(396,466),(380,461),(372,450),(371,425)]))
    rgb=np.asarray(photo,dtype=np.float32)
    r,g,b=rgb.transpose(2,0,1)
    chroma=r-b+(g-b)*.38
    body_core=cv2.erode(body,np.ones((27,27),np.uint8))
    edge=np.clip((chroma-13)/24,0,1)
    body=np.maximum(body_core,body*edge)
    alpha=np.maximum(body,np.clip((chroma-24)/30,0,1)*cords)
    rgba=Image.fromarray(np.uint8(np.dstack([rgb,alpha*255])))
    return rgba.crop(rgba.getchannel('A').getbbox())


def grade(photo,strength=1):
    data=np.array(photo.convert('RGBA'),dtype=np.float32)
    rgb=data[:,:,:3]
    r,g,b=rgb.transpose(2,0,1)
    lm = r*.22+g*.70+b*.08
    gold = np.clip((g-r*.44-1)/30,0,1)*np.clip((r-b-7)/35,0,1)
    redf=np.clip((r-g-32)/64,0,1)*np.clip((r-b-32)/64,0,1)*(1-gold)
    delta=gold*strength*np.clip((lm-12)/45,0,1)*np.clip((244-lm)/152,0,1)*33
    rgb+=delta[...,None]*np.array([1.07,1.025,.83])
    redlight=redf*strength*np.clip((193-lm)/190,0,1)
    rgb+=redlight[...,None]*np.array([10.,2.,1.])
    return Image.fromarray(np.uint8(np.clip(data,0,255)))


def fold_loop(photo, foreshortening=.35):
    # Photograph of the long necklace seen with its upper textile loop laid back.
    # Reproject the flexible cord section only. The beads, ring and rigid pendant stay at original scale.
    straight=np.arange(photo.height,dtype=np.float32)
    ratio=np.interp(straight,[0,690,860,1020,photo.height-1],[foreshortening,foreshortening,(foreshortening+1)*.47,1,1])
    compact=np.insert(np.cumsum((ratio[1:]+ratio[:-1])*.5),0,0.)
    rows=np.interp(np.arange(round(compact[-1])+1),compact,straight).astype(np.float32)
    x,y=np.meshgrid(np.arange(photo.width,dtype=np.float32),rows)
    rgba=np.asarray(photo,dtype=np.float32)/255
    rgba[:,:,:3]*=rgba[:,:,3:4]
    result=cv2.remap(rgba,x,y,cv2.INTER_LINEAR,borderMode=cv2.BORDER_CONSTANT)
    opacity=result[:,:,3:4]
    rgb=np.divide(result[:,:,:3],opacity,out=np.zeros_like(result[:,:,:3]),where=opacity>1e-6)
    return Image.fromarray(np.uint8(np.clip(np.concatenate((rgb,opacity),axis=-1)*255+.5,0,255))), float(compact[1405])


def add(canvas,photo,anchor,point,scale,angle=0,depth=0):
    scale*=2
    tile=photo.resize((round(photo.width*scale),round(photo.height*scale)),LZ)
    if angle:
        tile=tile.rotate(angle,Image.Resampling.BICUBIC,expand=True)
    t=math.radians(angle)
    dx=(point[0]-photo.width/2)*scale
    dy=(point[1]-photo.height/2)*scale
    ax=tile.width/2+dx*math.cos(t)+dy*math.sin(t)
    ay=tile.height/2-dx*math.sin(t)+dy*math.cos(t)
    spot=(round(anchor[0]*2-ax),round(anchor[1]*2-ay))
    if depth:
        gap=58
        alpha=Image.new('L',(tile.width+gap*2,tile.height+gap*2))
        alpha.paste(tile.getchannel('A'),(gap,gap))
        for blur,right,down,mix in [(17,9,18,.66),(5,2,6,.46)]:
            matte=alpha.filter(ImageFilter.GaussianBlur(blur)).point(lambda c:round(c*depth*mix))
            shadow=Image.new('RGBA',matte.size,(79,63,51))
            shadow.putalpha(matte)
            canvas.alpha_composite(shadow,(spot[0]-gap+right,spot[1]-gap+down))
    canvas.alpha_composite(tile,spot)


if __name__=='__main__':
    chain=grade(Image.open(WORK/'necklace-27.png'),1.0)
    close=grade(Image.open(WORK/'bag-14.png'),.9)
    front=grade(Image.open(WORK/'bag-1.png'),1.1)
    flat=grade(prepare_flat(),1.05)
    flat.save(WORK/'bag-9-r1.png')
    profile=ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    options={
        'p': (((12,133,68,389,.217,9),(11,164,71,728,.217,6)),(-9,8,-6,7,-8,8)),
        'q': (((12,185,66,376,.235,17),(11,166,68,726,.235,-10)),(-3,-1,3,-2,2,2)),
        's': (((12,205,65,361,.229,21),(11,192,67,704,.229,15)),(-6,1,-2,3,-4,4)),
        't': (((12,248,62,372,.228,28),(11,123,66,710,.228,-27)),(-4,2,-1,2,0,3)),
    }
    for key,(bands,angles) in options.items():
        canvas=Image.new('RGBA',(3200,3200),'white')
        for row,(count,x0,gap,y,scale,rotation) in enumerate(bands):
            for i in range(count):
                angle=rotation+angles[(i+row)%6]
                dy=(0,4,1,-2,3,0)[i%6]
                add(canvas,chain,(x0+gap*i,y+dy),(109,1405),scale,angle,.041)
        for row in range(4):
            for i in range(5):
                add(canvas,close,(170+i*149+(9 if row%2 else 0),862+row*157),(567,588),.173,(-2,0,1,-1,2)[i],.132)
        for k in range(3):
            add(canvas,flat,(1253-52*k,1354-55*k),(flat.width*.52,flat.height*.50),.365,11+2*k,.156)
        add(canvas,front,(1195,989),(464,566),.478,4,.185)
        add(canvas,chain,(1411,1193),(109,1405),.763,19,.117)
        im=canvas.convert('RGB').resize((1600,1600),LZ)
        im.save(WORK/f'1071-ST-v8{key}.jpg',quality=98,subsampling=0,icc_profile=profile)
        im.resize((630,630),LZ).save(WORK/f'preview-v8{key}.jpg',quality=95)
