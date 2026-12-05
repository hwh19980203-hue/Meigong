from pathlib import Path
from PIL import Image, ImageDraw, ImageOps, ImageFilter
import math, numpy as np
root=Path.cwd()
asset=root/'raw/assets/generated'
bg=next(asset.rglob('*v3-background-01-hero.png'))
out=root/'output/amazon-image-jobs/773-20261127-history-remake'
out.mkdir(parents=True,exist_ok=True)
cuts=out.parent/'773-20261127-input/neutralized'
W,H=1600,990
scene=ImageOps.fit(Image.open(bg).convert('RGB'),(W,H),method=Image.Resampling.LANCZOS).convert('RGBA')
product=Image.new('RGBA',(W,H))
bows=Image.new('RGBA',(W,H))

def flag_img(symbol,height,angle):
    name='cross' if symbol=='+' else symbol
    with Image.open(cuts/(name+'.png')) as source:
        im=source.convert('RGBA')
    a=np.array(im).astype(float)
    pink=np.clip((a[:,:,0]-a[:,:,1]-6)/42,0,1)
    a[:,:,:3]+=pink[:,:,None]*np.array([2,-17,-10])
    im=Image.fromarray(np.uint8(np.clip(a,0,255)))
    im=im.resize((round(im.width*height/im.height),height),Image.Resampling.LANCZOS)
    return im.rotate(angle,Image.Resampling.BICUBIC,expand=True)

def lay(target, image, x, y):
    target.alpha_composite(image,(round(x-image.width/2),round(y-image.height/2)))

cord=ImageDraw.Draw(product)
for i,letters in enumerate(('+GOD+','+BLESS+','+GOD+','+BLESS+')):
    y0=[55,209,365,515][i]
    is_long=len(letters)==7
    radius=605 if is_long else 520
    sag=62 if is_long else 49
    def line_y(x):
        return y0+sag*(1-((x-800)/radius)**2)
    points=[(x,round(line_y(x))) for x in range(800-radius-55,801+radius+55)]
    cord.line(points,fill='#ba6c88',width=5)
    cord.line([(x,y-1) for x,y in points],fill='#dc9cad',width=2)
    pitch=142 if is_long else 159
    for j,char in enumerate(letters):
        x=800+(j-(len(letters)-1)/2)*pitch
        angle=math.degrees(math.atan(2*sag*(x-800)/radius**2))
        im=flag_img(char,131,angle)
        lay(product,im,x,line_y(x)+52)
    bow=Image.open(cuts/'bow.png').convert('RGBA').transpose(Image.Transpose.ROTATE_180)
    bow=bow.resize((104,round(bow.height*104/bow.width)),Image.Resampling.LANCZOS)
    for sign in (-1,1):
        im=bow.rotate(sign*8,Image.Resampling.BICUBIC,expand=True)
        lay(bows,im,800+sign*radius,y0+22)

product.alpha_composite(bows)
alpha=product.getchannel('A')
shadow=Image.new('L',(W,H))
shadow.paste(alpha,(4,9))
shadow=shadow.filter(ImageFilter.GaussianBlur(6)).point(lambda n:round(n*.32))
layer=Image.new('RGBA',(W,H),(87,52,53,0))
layer.putalpha(shadow)
scene.alpha_composite(layer)
scene.alpha_composite(product)
scene.convert('RGB').save(out/'SCENE-remake.png')
product.save(out/'subject.png')
preview=scene.convert('RGB')
preview.thumbnail((900,600))
preview.save(out/'preview.jpg',quality=94)
print(bg,scene.size)

