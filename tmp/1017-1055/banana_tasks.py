from base64 import b64encode
from io import BytesIO
from json import dumps
from PIL import Image, ImageOps, ImageDraw
from pathlib import Path

ROOT=Path(__file__).resolve().parents[2]
TMP=Path(__file__).parent
SOURCE=Path("D:/黑伞美工知识库")
DELIVERY=Path("D:/黑伞美工交付")

def photo(project, name):
    return ImageOps.exif_transpose(Image.open(SOURCE/project/"实拍图"/(name+".jpg"))).convert("RGB")

def ref(im,limit=1440):
    im=im.copy()
    im.thumbnail((limit,limit),Image.Resampling.LANCZOS)
    buf=BytesIO()
    im.convert("RGB").save(buf,"JPEG",quality=92,optimize=True)
    return "data:image/jpeg;base64,"+b64encode(buf.getvalue()).decode("ascii")

def sheet(parts,columns=4):
    pic=Image.new("RGB",(columns*360,360),"#dce0de")
    for k,part in enumerate(parts):
        im=ImageOps.contain(part,(352,349),Image.Resampling.LANCZOS)
        pic.paste(im,(k*360+(360-im.width)//2,(360-im.height)//2))
    return pic

def task(project,version,prompt,images,name="edit_image"):
    data={"name":name,"arguments":{
        "model":"nano-banana-2.1-2K","api_format":"videos","size":"2048x2048",
        "output_dir":str(ROOT/"raw/assets/generated"),
        "filename_prefix":f"{project}-banana-main-v{version}",
        "images":[ref(im) for im in images],"prompt":prompt}}
    (TMP/f"banana-{project}-main-v{version}.json").write_text(dumps(data,ensure_ascii=False),encoding="utf-8")

if __name__=="__main__":
    locked=Image.open(DELIVERY/"1017-法语教师礼品"/"01-首图（ST）.jpg")
    teacher_total=photo("1017","全部数量")
    teacher_details=sheet([photo("1017",str(i)) for i in (2,3,1,4)])
    task("1017",1,
        """Asset type: square Amazon MAIN for the actual French teacher gift set. Image 1 is the EDIT TARGET, the already checked photographic composition and exact pixel content. Image 2 is the actual full-package photograph, verification of counts and appearance only. Image 3 is the real four-cup verification strip, left to right in the same order as image 1. Retouch image 1 conservatively like a human photo retoucher. Keep composition and all product pixels, contours, proportions, arrangement, orientation, colors, and all French letterforms unchanged. Only remove residual gray masking edges outside the objects and gently even the white field to uniform RGB 255,255,255 with no ground line. Preserve the large cup silhouettes, four bamboo lids, and each clear straight/bent straw as photographed. Verify exactly four cups with four straws and lids, four matching patterned zipper pouches, four folded white apple cards, four heart-ring apple keychains, and four thin wire cleaning brushes with tiny loop and pale bristles. No pen, blue gift box, duplicate objects, missing items, borders, watermark, logo overlays, explanatory writing, shadows on the white background, or new artwork. Present all parts without clipping, square at 2K. Highest priority: do not redraw or rewrite print or replace accessories.""",
        [locked,teacher_total,teacher_details])
    ornament_total=photo("1055","全部数量")
    glasses=[]
    for i,box in [(7,(26,53,120,166)),(8,(49,54,111,151)),(12,(25,40,136,162)),(11,(34,51,109,148))]:
        source=photo("1055",str(i))
        f=source.width/160
        glasses.append(source.crop(tuple(round(p*f) for p in box)))
    ice=sheet([photo("1055",str(i)) for i in (1,4,5)],3)
    task("1055",1,
        """Create a square photographic LEAD LIFESTYLE image for the exact photographed clear holiday ornaments, NOT a white-background marketplace main. Reference 1 is the actual sample total, used to constrain appearance. Reference 2 shows four real glass surface and shape families. Reference 3 shows the three acrylic forms. Preserve the exact clear glass shapes and authentic ridge, fluted, crackle and rounded textures, narrow integral glass hanging eyes, and the exact smooth-drop, twisted and irregular branch-like acrylic icicles. Arrange a REPRESENTATIVE subset of all seven forms suspended from one roughly horizontal evergreen branch across the upper quarter. Stagger positions/heights, keep each whole shape readable and separated. The line for each piece is an unobtrusive fine neutral hanging filament, drawn continuously from a real branch contact to the actual eye. Do not add a retail cord spool or make packaging/count claims. Pine needles, mostly dark neutral backdrop and restrained warm distant bokeh. Keep ornament material genuinely transparent with crisp edges and subtle transmission, clean natural dark contrast. No silver caps, mouthpiece, metal hardware, replacement decorations, extra patterns, letters, watermark, or background signage; no flame. Use only products matching these real photos. Square 2K.""",
        [ornament_total,sheet(glasses),ice],"generate_image")
