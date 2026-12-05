from hashlib import sha256
from pathlib import Path
from shutil import copyfile
from zipfile import ZipFile,ZIP_DEFLATED

import numpy as np
from PIL import Image,ImageDraw,ImageFont

ROOT=Path('tmp/1071-main')
grading=ROOT/'compose-r9-soft-gold.py'
scope={}
definitions=grading.read_text(encoding='utf-8-sig').split("r8['r7']['metal']=soft_gold",1)[0]
exec(compile(definitions,str(grading),'exec'),scope)
r8=scope['r8']
r7=r8['r7']
r7_globals=r7['open_product'].__globals__
r8_globals=r8['wearing'].__globals__
r8_folder=r8['draft']
work=ROOT/'suite-r11'
job=r8['job']
draft=job/'\u4e03\u56fe\u7edf\u4e00\u4eae\u91d1-R11'
names=r8['names']
hero=next(job.glob('01-*R10-*.jpg'))
srgb=Image.open(hero).info['icc_profile']
soft_gold=scope['soft_gold']
old_finish=scope['base']
smooth=scope['smooth']
resample=Image.Resampling.LANCZOS
old_mask_for_scene=r7['mask_for_scene']
original_scene=old_mask_for_scene(r7['open_product']('necklace-27-r3.png'))
scene_alpha=original_scene.getchannel('A')


def attachment_gold(photo,key='',strength=1.):
    key=key if key in scope['gold']['STAMP'] else ''
    previous=old_finish(photo,key,strength)
    updated=soft_gold(photo,key,strength)
    rgba=np.asarray(updated.convert('RGBA'),np.float32).copy()
    old=np.asarray(previous.convert('RGBA'),np.float32)
    r,g,b,a=rgba.transpose(2,0,1)
    # Keep the corrected red material and only grade the printed gold and metal.
    crimson=smooth((r-g-48.)/42.)*smooth((r-b-35.)/55.)*(1.-smooth((g-.40*r-2.)/27.))
    rgb=rgba[:,:,:3]
    rgb[:]=rgb*(1.-crimson[...,None])+old[:,:,:3]*crimson[...,None]

    if not key:
        y=.215*r+.704*g+.081*b
        metallic=smooth((r-b-10.)/39.)*smooth((g-b-1.)/25.)*smooth((g-.44*r-4.)/29.)
        tones=smooth((y-25.)/55.)*(1.-smooth((y-158.)/77.))
        shape=smooth((a-50.)/197.)
        strength=.24 if photo.mode=='RGB' else .18
        lift=metallic*tones*shape*strength
        rgb+=np.maximum(np.array([241.,208.,143.])-rgb,0.)*lift[...,None]
    graded=Image.fromarray(np.uint8(np.clip(rgba+.5,0,255))).convert(photo.mode)
    if photo.mode=='RGBA':
        assert graded.getchannel('A').tobytes()==photo.getchannel('A').tobytes()
    return graded


def scene_mask(photo):
    result=old_mask_for_scene(photo)
    assert result.size==scene_alpha.size
    result.putalpha(scene_alpha)
    return result


def write(im,index,reframe=True):
    index=int(index)
    k=f'{index:02}'
    if reframe and k in r7['REFRAME']:
        im=im.crop(r7['REFRAME'][k]).resize((1600,1600),resample)
    quality=97 if index in (3,4,5) else 96
    im.convert('RGB').save(draft/names[index-1],quality=quality,subsampling=0,icc_profile=srgb)


def export_r7(im,name):
    write(im,name[:2])


def render():
    for directory in (draft,work):
        directory.mkdir(parents=True,exist_ok=True)
    copyfile(hero,draft/names[0])
    r7_globals['metal']=attachment_gold
    r7_globals['mask_for_scene']=scene_mask
    r7['mask_for_scene']=scene_mask
    r7_globals['WORK']=work
    r7['WORK']=work
    r7_globals['save']=export_r7
    r8_globals['save']=write
    r7['size_details']()
    r8['tabletop']()
    r8['packing']()
    r8['wearing']()
    r7['decorating']()
    r7['reunion']()
    for i in range(4,8):
        r8['tag_person'](draft/names[i-1])


def previews():
    labels=['\u9996\u56fe\uff08ST\uff09','\u5c3a\u5bf8\u4e0e\u6570\u91cf','\u684c\u9762\u5c55\u793a','\u6253\u5305\u7ec6\u8282','\u65b0\u5e74\u4f69\u6234','\u65b0\u5e74\u88c5\u9970','\u56e2\u5706\u9001\u793c']
    font=Path('C:/Windows/Fonts/msyh.ttc')
    bold=Path('C:/Windows/Fonts/msyhbd.ttc')
    overview=Image.new('RGB',(1496,886),'#f6efe5')
    d=ImageDraw.Draw(overview)
    d.text((34,23),'1071 \u7f8a\u5e74\u9879\u94fe',font=ImageFont.truetype(str(bold),41),fill='#722722')
    d.text((1462,53),'R11 \u4e03\u56fe\u67d4\u5149\u4eae\u91d1',font=ImageFont.truetype(str(font),24),fill='#67463c',anchor='ra')
    d.line((34,83,1462,83),fill='#c6a171',width=2)
    for k,(name,label) in enumerate(zip(names,labels)):
        with Image.open(draft/name) as im:
            assert im.size==(1600,1600) and im.mode=='RGB' and im.format=='JPEG' and im.info['icc_profile']
            photo=im.resize((346,346),resample)
        x=34+(k%4)*360+(180 if k>=4 else 0)
        y=105+(k//4)*386
        overview.paste(photo,(x,y))
        d.text((x,y+350),f'{k+1:02}',font=ImageFont.truetype(str(bold),23),fill='#722722')
        d.text((x+43,y+350),label,font=ImageFont.truetype(str(font),23),fill='#4c352a')
    overview.save(job/'1071-\u4e03\u56fe\u67d4\u5149\u4eae\u91d1\u603b\u89c8-R11.jpg',quality=96,subsampling=0,icc_profile=srgb)

    crops=[
        (77,1100,1533,1445),
        (112,162,650,710),
        (420,775,1120,1325),
        (530,940,1020,1340),
        (457,785,882,1562),
        (746,737,1228,1095),
    ]
    grid=Image.new('RGB',(1194,1038),'#f6efe5')
    d=ImageDraw.Draw(grid)
    d.text((26,16),'02\u201307 \u9644\u56fe\u91d1\u8272\u5bf9\u7167',font=ImageFont.truetype(str(bold),31),fill='#722722')
    for i,box in enumerate(crops):
        x=25+i%3*386
        y=70+i//3*471
        d.text((x,y),f'{i+2:02} R8 / R11',font=ImageFont.truetype(str(bold),21),fill='#722722')
        for j,path in enumerate([r8_folder/names[i+1],draft/names[i+1]]):
            with Image.open(path) as image:
                tile=image.crop(box)
                tile.thumbnail((368,209),resample)
            top=y+32+j*215
            d.rectangle((x,top,x+366,top+208),fill='white')
            grid.paste(tile,(x+(366-tile.width)//2,top+(209-tile.height)//2))
    grid.save(work/'r8-r11-product-crops.jpg',quality=95,subsampling=0,icc_profile=srgb)


if __name__=='__main__':
    render()
    previews()
    print('R11 review images and overview ready.')
