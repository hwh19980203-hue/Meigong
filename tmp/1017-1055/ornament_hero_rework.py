import numpy as np
from hashlib import sha256
from make import *

OUT = ROOT / "output/amazon-image-jobs/1055-首图重做"
OUT.mkdir(parents=True, exist_ok=True)

# Separate physical specimens photographed in raw close-ups.
# Positions are in a 160px-wide view of the source photograph.
SPECS = [
    (7, BALLS[7], (71,61), 311, (188,265), 487),
    (1, ICICLES[1], (72,31), 399, (378,283), 828),
    (8, [(77,57),(83,58),(86,66),(88,81),(92,98),(99,109),
         (105,119),(105,126),(98,132),(89,137),(82,145),
         (77,139),(68,134),(58,128),(55,123),(58,114),(68,100),
         (73,86),(75,67)], (80,61), 352, (565,334), 560),
    (4, ICICLES[4], (69,26), 417, (749,343), 866),
    (12, BALLS[12], (83,46), 313, (940,320), 504),
    (5, ICICLES[5], (82,29), 398, (1147,292), 760),
    (11, [(67,60),(68,59),(70,59),(71,62),(71,67),(74,71),
          (79,74),(81,80),(87,85),(93,92),(98,101),(101,112),
          (101,122),(98,131),(92,139),(83,144),(73,146),(64,145),
          (54,142),(46,136),(40,129),(36,121),(34,113),(35,103),
          (39,93),(46,86),(56,80),(57,75),(60,71),(66,67)],
         (69,61), 277, (1355,639), 734),
]

def specimen(number, outline, eye, height):
    source=photo(1055,number)
    s=source.width/160
    mask=Image.new("L",source.size)
    pen=ImageDraw.Draw(mask)
    pen.polygon([(round(x*s),round(y*s)) for x,y in outline],fill=255)
    if number in (7,11,12):
        # Keep the authentic narrow eye and remove surrounding studio rod.
        for yy in range(round((eye[1]-6)*s), round((eye[1]+11)*s)):
            half=2.6+max(0,yy/s-eye[1])*.33
            pen.line((0,yy,round((eye[0]-half)*s),yy),fill=0)
            pen.line((round((eye[0]+half)*s),yy,source.width-1,yy),fill=0)
    bounds=mask.getbbox()
    rgb=source.crop(bounds)
    matte=np.array(mask.crop(bounds).filter(ImageFilter.GaussianBlur(.19*s)),dtype=np.float32)/255
    gray=np.array(ImageOps.grayscale(rgb),dtype=np.float32)
    if number < 7:
        # Make even gray backdrop residue transparent without sketching edges.
        local=np.array(ImageOps.grayscale(rgb).filter(ImageFilter.GaussianBlur(2.3*s)),dtype=np.float32)
        signal=np.maximum(gray-152,0)*.008 + np.maximum(gray-local-1,0)*.026
        opacity=np.clip(signal+.045,0,.91)*matte
    else:
        opacity=np.clip((gray-117)/118,0,.96)*matte
    cleaned=Image.blend(rgb,Image.new("RGB",rgb.size,(244,244,239)),.76)
    cleaned.putalpha(Image.fromarray(np.uint8(opacity*255)))
    w=round(cleaned.width*height/cleaned.height)
    relative=((eye[0]*s-bounds[0])/cleaned.width,(eye[1]*s-bounds[1])/cleaned.height)
    return cleaned.resize((w,height),Image.Resampling.LANCZOS),relative

def main():
    scene=ImageEnhance.Color(backdrop(1055,0)).enhance(.83)
    # Slightly subdue the darkest part of the background so the glass leads.
    scene=ImageEnhance.Brightness(scene).enhance(.93)
    lines=Image.new("RGBA",scene.size)
    pen=ImageDraw.Draw(lines)
    fg=[]
    for number,outline,eye,height,branch,y in SPECS:
        piece,relative=specimen(number,outline,eye,height)
        pos=(round(branch[0]-piece.width*relative[0]),y)
        end=y+round(piece.height*relative[1])+2
        pen.line((branch[0],branch[1],branch[0],end),fill=(224,208,176,142),width=2)
        fg.append((piece,pos))
    scene.paste(lines,(0,0),lines)
    for piece,pos in fg:
        scene.paste(piece,pos,piece)
    candidate=OUT/"01-首图（ST）-暗夜场景重做.jpg"
    scene.save(candidate,quality=98,subsampling=0)
    with Image.open(candidate) as jpg:
        assert (jpg.size,jpg.format,jpg.mode)==((1600,1600),"JPEG","RGB")
        board=Image.new("RGB",(1280,1000),"#e9efec")
        versions=[("旧合成稿",Image.open(DEST/"1055/01-night-hero.jpg")),("重做版",jpg)]
        for i,(label,im) in enumerate(versions):
            write(board,("Previous composite","Reworked hero")[i],(22+640*i,13),30,"#173b37",bold=True)
            board.paste(im.resize((590,590),Image.Resampling.LANCZOS),(25+640*i,57))
            board.paste(im.resize((320,320),Image.Resampling.LANCZOS),(160+640*i,663))
        board.save(OUT/"1055-首图前后对照.jpg",quality=94)
    print(candidate,sha256(candidate.read_bytes()).hexdigest())

if __name__=="__main__":
    main()
