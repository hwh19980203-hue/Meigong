from pathlib import Path
from io import BytesIO
from zipfile import ZipFile
from PIL import Image, ImageOps, ImageDraw, ImageFont

base=Path(__file__).parent
target=base/"approved-1017"
target.mkdir(exist_ok=True)
archive=Path("C:/Users/Q/Downloads/1017-加拿大站法语教师感谢礼物-确认定稿套图.zip")
label=ImageFont.truetype("C:/Windows/Fonts/msyh.ttc",22)
with ZipFile(archive) as package:
    for prefix,slug in (("商品图/","listing"),("A+/","aplus")):
        entries=sorted(p for p in package.namelist() if p.startswith(prefix) and p.endswith(".jpg"))
        board=Image.new("RGB",(1600,((len(entries)+3)//4)*422),"#edf0f0")
        draw=ImageDraw.Draw(board)
        for n,entry in enumerate(entries):
            data=package.read(entry)
            im=ImageOps.exif_transpose(Image.open(BytesIO(data))).convert("RGB")
            print(slug,n+1,im.size)
            if slug=="listing" and n==0:
                (target/"confirmed-main.jpg").write_bytes(data)
            thumb=ImageOps.contain(im,(380,374),Image.Resampling.LANCZOS)
            x,y=n%4*400,n//4*422
            board.paste(thumb,(x+(400-thumb.width)//2,y))
            draw.text((x+13,y+380),entry.split("/")[-1].removesuffix(".jpg"),font=label,fill="#192322")
        board.save(target/(slug+"-contact.jpg"),quality=93)
