from pathlib import Path
import numpy as np
from PIL import Image, ImageOps, ImageDraw, ImageFilter, ImageCms

SOURCE = Path('D:/\u9ed1\u4f1e\u7f8e\u5de5\u77e5\u8bc6\u5e93/1071')
WORK = Path('tmp/1071-main')
S = 2
SIZE = (705*S, 940*S)


def polygon(points):
    mask = Image.new('L', SIZE)
    ImageDraw.Draw(mask).polygon([(int(x*S), int(y*S)) for x,y in points], fill=255)
    return np.asarray(mask.filter(ImageFilter.GaussianBlur(.65)), dtype=np.float32) / 255


def source(number):
    photo = ImageOps.exif_transpose(Image.open(next(SOURCE.glob(f'*-{number}.jpg'))))
    if photo.info.get('icc_profile'):
        from io import BytesIO
        photo = ImageCms.profileToProfile(photo, ImageCms.ImageCmsProfile(BytesIO(photo.info['icc_profile'])), ImageCms.createProfile('sRGB'), outputMode='RGB')
    return np.asarray(photo.convert('RGB').resize(SIZE, Image.Resampling.LANCZOS), dtype=np.float32)


def saturate(x):
    return np.clip(x, 0, 1)


def save_cutout(name, rgb, alpha):
    rgba = Image.fromarray(np.uint8(np.round(np.dstack((np.clip(rgb, 0, 255), alpha*255)))))
    bbox = rgba.getchannel('A').getbbox()
    print(name, bbox, (bbox[2]-bbox[0], bbox[3]-bbox[1]))
    rgba = rgba.crop(bbox)
    rgba.save(WORK / f'{name}.png')
    return rgba


def necklace(number):
    rgb = source(number)
    red, green, blue = rgb.transpose(2,0,1)
    if number == 27:
        cord_region = [(238,57),(428,57),(428,265),(369,330),(325,561),(337,700),(270,705),(268,394),(238,245)]
        bead_region = [(300,644),(314,642),(322,651),(320,662),(303,665),(297,656)]
        pendant = [(301,685),(311,687),(317,701),(328,699),(336,705),(341,720),(350,731),(353,743),(349,752),(340,762),(342,780),(340,789),(343,799),(336,811),(329,816),(323,825),(309,828),(298,827),(286,831),(275,827),(265,817),(260,802),(260,786),(256,775),(256,757),(249,745),(248,735),(255,724),(264,719),(267,707),(275,699),(288,702),(293,692)]
    else:
        cord_region = [(305,45),(387,45),(417,119),(420,216),(388,302),(398,390),(383,650),(383,745),(344,748),(342,645),(324,530),(311,267),(305,170)]
        bead_region = [(364,691),(371,692),(373,700),(369,708),(361,709),(357,703),(358,696)]
        pendant = [(358,732),(368,733),(372,745),(382,745),(391,755),(394,769),(399,778),(394,789),(386,798),(387,813),(383,825),(374,830),(367,843),(356,845),(345,842),(333,842),(326,835),(320,823),(320,806),(322,790),(315,780),(314,770),(321,758),(327,750),(329,742),(344,739),(350,742),(352,735)]
    chroma = red - (green+blue)*.5
    cord = saturate((chroma-11)/25) * polygon(cord_region)
    bead = saturate((140-np.max(rgb, axis=2))/70) * polygon(bead_region)
    p_mask = polygon(pendant)
    # The edges of the clear shell transmit the original tabletop. Lift that gray
    # consistently while keeping the opaque foil and its embossed relief intact.
    baseline = 179 if number == 27 else 172
    light = np.max(rgb, axis=2)
    opaque = saturate((red-blue-13)/32)
    transparent = saturate((light-92)/65) * (1-opaque)
    corrected = np.minimum(255, rgb*np.array([1.08,1.08,1.065]) + p_mask[...,None]*transparent[...,None]*np.clip(250-baseline, 0, 100))
    return save_cutout(f'necklace-{number}', corrected, np.maximum.reduce([cord,bead,p_mask]))


def bag(number):
    rgb = source(number)
    red, green, blue = rgb.transpose(2,0,1)
    if number == 14:
        body = [(276,158),(320,157),(335,161),(331,169),(357,175),(376,172),(400,178),(415,191),(425,221),(409,229),(428,239),(448,257),(471,271),(491,300),(501,342),(509,410),(514,529),(515,586),(509,592),(369,592),(257,594),(170,600),(157,596),(154,582),(156,532),(166,480),(173,421),(180,373),(185,331),(199,297),(213,276),(235,258),(254,248),(265,229),(281,219),(274,202),(271,183),(273,166)]
        strands = [(45,722),(59,681),(83,660),(88,604),(93,520),(98,471),(117,400),(141,338),(172,297),(210,264),(245,241),(289,222),(312,251),(238,284),(191,316),(155,363),(133,429),(125,502),(126,573),(121,631),(113,661),(128,675),(116,724),(103,744),(67,739),(45,728)], [(414,225),(459,235),(514,274),(552,327),(572,380),(583,422),(610,465),(626,514),(628,563),(618,602),(602,642),(596,657),(609,679),(615,724),(598,731),(559,723),(540,710),(548,677),(556,663),(570,652),(570,599),(561,523),(551,468),(540,411),(523,354),(496,310),(459,274),(412,256)]
    else:
        body = [(139,266),(142,253),(182,251),(278,249),(385,246),(428,246),(446,251),(452,314),(456,363),(460,403),(470,491),(476,552),(484,650),(491,720),(490,728),(475,731),(373,728),(264,731),(184,739),(145,744),(137,740),(134,724),(134,690),(140,630),(144,544),(146,469),(142,447),(139,392)]
        strands = [(64,615),(60,577),(69,545),(83,540),(93,456),(103,406),(116,361),(137,326),(161,308),(169,341),(135,365),(118,413),(110,466),(105,519),(110,541),(124,572),(126,603),(100,617),(66,620)], [(438,305),(466,304),(495,329),(522,378),(541,433),(541,476),(534,527),(535,544),(547,562),(555,603),(548,612),(497,610),(488,602),(490,566),(498,550),(510,542),(514,489),(506,431),(489,377),(467,348),(442,336)]
    chroma = (red - blue) + (green - blue)*.45
    string = saturate((chroma-28)/33) * np.maximum(polygon(strands[0]), polygon(strands[1]))
    body_mask = polygon(body)
    body_core = np.asarray(Image.fromarray(np.uint8(body_mask*255)).filter(ImageFilter.MinFilter(11)), dtype=np.float32)/255
    alpha = np.maximum.reduce([body_core, body_mask*saturate((chroma-4)/20), string])
    # Modest exposure lift on the photography. Keep the red velvet and gold foil hue.
    corrected = rgb*np.array([1.12,1.105,1.09]) + 4
    return save_cutout(f'bag-{number}',corrected,alpha)


def resized(photo, height, rotation=0):
    image = photo.resize((round(photo.width*height/photo.height*2), round(height*2)), Image.Resampling.LANCZOS)
    if rotation:
        image = image.rotate(rotation, Image.Resampling.BICUBIC, expand=True)
    return image


def place(canvas, photo, x, y, height, rotation=0, shadow=0):
    tile = resized(photo, height, rotation)
    spot = (round(x*2-tile.width/2), round(y*2))
    if shadow:
        margin = 24
        matte = Image.new('L',(tile.width+2*margin,tile.height+2*margin))
        matte.paste(tile.getchannel('A'),(margin,margin))
        matte = matte.filter(ImageFilter.GaussianBlur(7)).point(lambda v: round(v*shadow))
        dark = Image.new('RGBA',matte.size,(78,51,32))
        dark.putalpha(matte)
        canvas.alpha_composite(dark,(spot[0]-margin+3,spot[1]-margin+7))
    canvas.alpha_composite(tile,spot)


def place_by_pendant(canvas, photo, style, x, y, height, angle):
    real_anchors = ((600-491,1533-128),(713-625,1589-100))
    tile = resized(photo,height,angle)
    ax, ay = real_anchors[style]
    scale = 2*height/photo.height
    dx = (ax-photo.width/2)*scale
    dy = (ay-photo.height/2)*scale
    rad = np.radians(angle)
    rotated_x = dx*np.cos(rad) + dy*np.sin(rad)
    rotated_y = -dx*np.sin(rad) + dy*np.cos(rad)
    canvas.alpha_composite(tile,(round(2*x-tile.width/2-rotated_x),round(2*y-tile.height/2-rotated_y)))


def compose(necklaces, bags):
    canvas = Image.new('RGBA', (3200,3200), (255,255,255,255))
    for row, (count, start, step, height, baseline) in enumerate(((12,354,59,448,438),(11,148,62,454,729))):
        for col in range(count):
            style = (col+row)%2
            angle = ((44,47,45,48,45,46),(-47,-49,-46,-48,-47,-49))[row][col%6]
            offset = (0,3,-4,4,-5,1)[col%6]
            place_by_pendant(canvas,necklaces[style],style,start+col*step,baseline+offset,height,angle)
    for row in range(4):
        count = (6,6,6,5)[row]
        for col in range(count):
            x = (153,179,149,218)[row] + 154*col
            y = 794+row*146+(0,5,1,-3,4,0)[col%6]
            place(canvas,bags[1],x,y,194+(col%3)*2,(-7,-2,4,-3,5,1)[(col+row)%6],.075)
    # The separate pouch and necklace are each one of the 24 retail pieces.
    place(canvas,bags[0],1319,987,415,-6,.11)
    place(canvas,necklaces[0],1285,122,1233,-6,.085)
    return canvas.convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)


if __name__ == '__main__':
    necklaces = [necklace(27),necklace(3)]
    bags = [bag(1),bag(14)]
    result = compose(necklaces,bags)
    icc = ImageCms.ImageCmsProfile(ImageCms.createProfile('sRGB')).tobytes()
    result.save(WORK/'1071-ST-v4.jpg',quality=98,subsampling=0,icc_profile=icc)
    result.resize((600,600),Image.Resampling.LANCZOS).save(WORK/'preview-v4.jpg',quality=94)
    for i,im in enumerate(necklaces + bags):
        tile = Image.new('RGBA', im.size, (255,255,255,255)); tile.alpha_composite(im)
        tile.thumbnail((610,650));tile.convert('RGB').save(WORK/f'cut-{i}.jpg',quality=95)
