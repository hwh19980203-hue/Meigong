from pathlib import Path
from shutil import copyfile
import runpy

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

root = Path('tmp/1071-main')
r8 = runpy.run_path(str(root / 'suite-r8.py'))
gold = runpy.run_path(str(root / 'gold-r6.py'))
smooth = gold['smooth']
base = r8['r7']['metal']
job = r8['job']
candidate = job/'01-\u9996\u56fe\uff08ST\uff09-R9-\u67d4\u5149\u4eae\u91d1\u8272\u7a3f.jpg'
before = r8['draft']/r8['names'][0]
ref = root/'online-refs/B0DLK5PQ3G.jpg'


def soft_gold(photo, key='', strength=1.0):
    graded = np.asarray(base(photo, key, strength).convert('RGBA'), dtype=np.float32).copy()
    image = graded[:, :, :3]
    r, g, b, alpha = graded.transpose(2, 0, 1)
    luminance = .215*r+.704*g+.081*b
    solid = smooth((alpha-52)/196)
    warm_metal = smooth((r-b-12)/39)*smooth((g-b-3)/35)*smooth((g-.48*r-4)/34)*solid

    if not key:
        # Move yellow-green highlights toward a warmer, pale gold without brightening the shell.
        bright = smooth((luminance-142)/86)
        gild = warm_metal*smooth((luminance-84)/71)
        tint = (np.array([1.,-7.5,4.])+bright[...,None]*[ -4.,-5.,2.])*gild[...,None]
        image += tint
        return Image.fromarray(np.uint8(np.clip(graded+.5,0,255))).convert(photo.mode)

    cx,cy,rx,ry,angle = gold['STAMP'][key]
    yy,xx = np.ogrid[:photo.height,:photo.width]
    theta = np.radians(angle)
    dx,dy = xx-cx,yy-cy
    u = (dx*np.cos(theta)+dy*np.sin(theta))/rx
    v = (-dx*np.sin(theta)+dy*np.cos(theta))/ry
    image_radius = np.sqrt(u*u+v*v)
    # Stay within the actual stamped circle. Keep its engraved edges and original characters.
    metal_area = (1.-smooth((image_radius-.905)/.117))*solid
    recede_outside_metal = 1.-smooth((r-g-46)/54)
    stamp = metal_area*recede_outside_metal*smooth((luminance-9)/28)
    diffuse = stamp*(.34+.13*smooth((luminance-24)/74))*(1.-.77*smooth((luminance-138)/106))
    reflection = np.maximum(np.array([235.,200.,127.])-image,0.)
    image += reflection*diffuse[...,None]

    # Lift the dark folds of the metallic cuff, while keeping a small amount of texture.
    if key=='bag-1.png':
        cuff = (1.-smooth((yy-205)/75))*smooth((xx-150)/52)*(1.-smooth((xx-738)/58))
    elif key=='bag-14.png':
        cuff = (1.-smooth((yy-117)/65))*smooth((xx-434)/40)*(1.-smooth((xx-729)/56))
    else:
        cuff = np.zeros_like(luminance)
    reflect = cuff*solid*recede_outside_metal*smooth((luminance-7)/37)*(1.-smooth((luminance-137)/87))
    image += np.maximum(np.array([233.,200.,133.])-image,0.)*reflect[...,None]*.36

    # Preserve threads, velvet texture, and neutral clear-plastic edges.
    shoulder = smooth((luminance-178)/72)*warm_metal
    image += warm_metal[...,None]*[0.,-3.,4.]
    image += shoulder[...,None]*[-5.,-6.,2.]
    velvet = smooth((r-g-45)/54)*smooth((r-b-40)/62)*(1.-warm_metal)*solid
    image += velvet[...,None]*[2.5,3.,3.1]
    return Image.fromarray(np.uint8(np.clip(graded+.5,0,255))).convert(photo.mode)


def export_first(canvas, index, reframe=True):
    assert index=='01' and not reframe
    canvas.convert('RGB').save(candidate,quality=97,subsampling=0,icc_profile=r8['r7']['SRGB'])


r8['r7']['metal']=soft_gold
r8['main'].__globals__['save']=export_first
r8['main']()
with Image.open(candidate) as current:
    assert current.size==(1600,1600) and current.mode=='RGB'
    current.load()
    rgb=np.asarray(current)
    assert all(k.min()==255 for k in (rgb[:20],rgb[-20:],rgb[:,:20],rgb[:,-20:]))
for name in ('necklace-27-r3.png','bag-1.png','bag-14.png','bag-9-r1.png'):
    obj=Image.open(root/name).convert('RGBA')
    key='' if name.startswith('necklace') else name
    assert soft_gold(obj,key).getchannel('A').tobytes()==obj.getchannel('A').tobytes()

# Align previews and close-ups to compare treatment at shopping and full-image scale.
board = Image.new('RGB',(1590,965),'#F6F0E7')
draw = ImageDraw.Draw(board)
font = Path('C:/Windows/Fonts/msyh.ttc')
bold = Path('C:/Windows/Fonts/msyhbd.ttc')
draw.text((27,21),'1071 \u9996\u56fe\u8272\u8c03\u5bf9\u7167',font=ImageFont.truetype(str(bold),34),fill='#662D27')
draw.line((27,72,1563,72),fill='#C9AA7D',width=2)
labels=['\u7ade\u54c1\u7559\u5b58\u56fe','R8 \u4eae\u91d1','R9 \u67d4\u5149\u4eae\u91d1']
big_crops=[(0,317,301,598),(972,757,1479,1445),(972,757,1479,1445)]
for i, path in enumerate((ref,before,candidate)):
    x=27+i*517
    im=Image.open(path).convert('RGB')
    draw.text((x,86),labels[i],font=ImageFont.truetype(str(bold),25),fill='#632B26')
    board.paste(im.resize((500,500),Image.Resampling.LANCZOS),(x,126))
    close=im.crop(big_crops[i])
    close.thumbnail((490,306),Image.Resampling.LANCZOS)
    draw.rectangle((x,642,x+499,946),fill='white')
    board.paste(close,(x+(500-close.width)//2,642+(306-close.height)//2))
compare=job/'1071-\u9996\u56fe\u8272\u8c03\u5bf9\u7167-R9.jpg'
board.save(compare,quality=95,subsampling=0,icc_profile=r8['r7']['SRGB'])
print(candidate.stat().st_size,compare.stat().st_size)
