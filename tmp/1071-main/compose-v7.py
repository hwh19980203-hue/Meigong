from pathlib import Path
import math
import numpy as np
from PIL import Image, ImageFilter, ImageCms

WORK = Path('tmp/1071-main')
RESAMPLE = Image.Resampling.LANCZOS
BEZIER = Image.Resampling.BICUBIC


def warm_light(photo, strength=1.0):
    rgba = np.asarray(photo).astype(np.float32)
    rgb = rgba[..., :3]
    red, green, blue = rgb.transpose(2, 0, 1)
    luminance = red*.21 + green*.72 + blue*.07
    gold = np.clip((green-red*.55-7)/36, 0, 1) * np.clip((red-blue-8)/49, 0, 1)
    midtone = np.clip((luminance-22)/48, 0, 1) * (1 - np.clip((luminance-183)/64, 0, 1))
    delta = strength*gold*midtone*(19+10*np.clip((luminance-95)/114,0,1))
    rgb += delta[...,None] * np.array([1.11, 1.06, .79])
    return Image.fromarray(np.uint8(np.clip(rgba, 0, 255)))


def geometry(photo, height, angle, point):
    scale = 2*height/photo.height
    tile = photo.resize((round(photo.width*scale), round(photo.height*scale)), RESAMPLE)
    if angle:
        tile = tile.rotate(angle, BEZIER, expand=True)
    rad = math.radians(angle)
    dx = (point[0]-photo.width/2)*scale
    dy = (point[1]-photo.height/2)*scale
    anchor = (tile.width/2 + dx*math.cos(rad) + dy*math.sin(rad),
              tile.height/2 - dx*math.sin(rad) + dy*math.cos(rad))
    return tile, anchor


def place(canvas, photo, xy, height, angle, point, shade=.0):
    tile, anchor = geometry(photo, height, angle, point)
    at = (round(2*xy[0]-anchor[0]), round(2*xy[1]-anchor[1]))
    if shade:
        rim = 48
        matte = Image.new('L', (tile.width+rim*2,tile.height+rim*2))
        matte.paste(tile.getchannel('A'), (rim,rim))
        for blur, opacity, dx, dy in ((16,shade*.62,9,18),(4,shade*.40,4,7)):
            alpha = matte.filter(ImageFilter.GaussianBlur(blur)).point(lambda c: round(c*opacity))
            shadow = Image.new('RGBA', matte.size, (100,78,66))
            shadow.putalpha(alpha)
            canvas.alpha_composite(shadow,(at[0]-rim+dx,at[1]-rim+dy))
    canvas.alpha_composite(tile,at)


def create(option):
    canvas = Image.new('RGBA', (3200,3200), 'white')
    chain = Image.open(WORK/'necklace-27.png').convert('RGBA')
    pouch = Image.open(WORK/'bag-14.png').convert('RGBA')
    open_pouch = Image.open(WORK/'bag-1.png').convert('RGBA')
    pendant = (109,1405)
    badge = (560,590)
    open_badge = (490,580)
    small_chain = warm_light(chain, .55)
    small_bag = warm_light(pouch, .5)
    for row,(count,start,step,y,angle,advance,height) in enumerate(reversed(option['chains'])):
        for i in range(count):
            tilt = angle + (-2,0,1,2,-1,1)[i%6] + (i-(count-1)/2)*option.get("chain_fan",0)
            pos = (start + step*i, y + advance*i + (0,1,-1,2,1,-1)[i%6])
            place(canvas,small_chain,pos,height,tilt,pendant,.045)
    for row,(count,start,step,y,angle,advance,height) in enumerate(option['pouches']):
        for i in range(count):
            pos = (start + step*i, y + advance*i + (0,2,-1,1,2,-2)[i%6] + option.get("arch",0)*((i-(count-1)/2)/((count-1)/2))**2)
            tilt = angle + (0,1,-1,0,-1,1)[(i+row)%6] + (i-(count-1)/2)*option.get("bag_fan",0)
            place(canvas,small_bag,pos,height,tilt,badge,.16)
    x,y,h,angle = option['hero_bag']
    place(canvas,warm_light(open_pouch,.9),(x,y),h,angle,open_badge,.19)
    x,y,h,angle = option['hero_chain']
    place(canvas,warm_light(chain,1.0),(x,y),h,angle,pendant,.12)
    final = Image.new('RGBA',canvas.size,'white')
    final.paste(canvas,(24,32))
    return final.convert('RGB').resize((1600,1600),RESAMPLE)


plan = dict(
    chains=((12,292,55,404,43,3,399),(11,159,60,738,-41,-.15,399)),
    pouches=((8,157,87,942,-16,-9,208),(8,187,87,1134,-13,-7,208),(7,169,87,1326,-9,-7,208)),
    hero_bag=(1230,1117,558,-9), hero_chain=(986,1206,1200,-19),
    chain_fan=1.5, bag_fan=2.8, arch=25,
)

if __name__ == '__main__':
    profile = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    im = create(plan)
    im.save(WORK/'1071-ST-v7.jpg', quality=98, subsampling=0, icc_profile=profile)
    im.resize((600,600),RESAMPLE).save(WORK/'preview-v7.jpg',quality=95)
    im.resize((360,360),RESAMPLE).save(WORK/'mobile-v7.jpg',quality=96)
    im.crop((880,750,1533,1430)).save(WORK/'hero-detail-v7.jpg',quality=97)
    im.crop((12,770,930,1520)).save(WORK/'bag-count-v7.jpg',quality=97)
