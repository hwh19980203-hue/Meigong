from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps
from hashlib import sha256
import numpy as np

root=Path(__file__).resolve().parents[2]
source=root/"tmp/1017-1055/approved-1017/confirmed-main.jpg"
older=Path("D:/黑伞美工交付/1017-法语教师礼品/01-首图（ST）.jpg")
out=root/"output/amazon-image-jobs/1017-确认定稿复盘"
out.mkdir(parents=True,exist_ok=True)

def clean_perimeter(piece):
    data=np.asarray(piece).copy()
    # Whiten only already near-white pixels in the last two outer columns of
    # a photo strip. Printed and product pixels in the strip are untouched.
    for x in (0,1,piece.width-2,piece.width-1):
        nearly_white=data[:,x,:].min(1)>=249
        data[nearly_white,x,:]=255
    return Image.fromarray(data)

confirmed=Image.open(source).convert("RGB")
assert confirmed.size==(1600,1600)
canvas=Image.new("RGB",confirmed.size,"white")
# Keep four matching columns and all 20 components. Change only shared
# scale and vertical spacing of the five approved photographic strips.
for start,end,y in ((7,913,18),(913,993,894),(993,1259,971),(1259,1426,1234),(1426,1600,1398)):
    strip=clean_perimeter(confirmed.crop((0,start,1600,end)))
    new=strip.resize((1548,round(strip.height*1548/1600)),Image.Resampling.LANCZOS)
    canvas.paste(new,(26,y))
candidate=out/"01-首图（ST）-确认母版重排试稿.jpg"
canvas.save(candidate,quality=99,subsampling=0)
with Image.open(candidate) as checked:
    assert checked.size==(1600,1600) and checked.mode=="RGB" and checked.format=="JPEG"
    points=[(0,0),(800,5),(1599,0),(0,1599),(1599,1599),(800,1590)]
    assert all(checked.getpixel(p)==(255,255,255) for p in points)
print("candidate SHA-256",sha256(candidate.read_bytes()).hexdigest())

font=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",25)
subtitle=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",20)
board=Image.new("RGB",(1260,914),"#eaf0ef")
draw=ImageDraw.Draw(board)
for col,(title,path) in enumerate((("旧交付版",older),("你们的确认定稿",source),("本轮首图试稿",candidate))):
    x=col*420
    im=Image.open(path).convert("RGB")
    draw.text((x+18,16),title,font=font,fill="#173738")
    board.paste(im.resize((398,398),Image.Resampling.LANCZOS),(x+11,55))
    draw.text((x+18,476),"手机预览 · 350 px",font=subtitle,fill="#365656")
    board.paste(im.resize((350,350),Image.Resampling.LANCZOS),(x+35,514))
board.save(out/"1017-首图三版对照.jpg",quality=94)
