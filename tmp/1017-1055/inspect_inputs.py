from io import BytesIO
from pathlib import Path
from zipfile import ZipFile
from PIL import Image, ImageDraw, ImageFont, ImageOps

workspace = Path(__file__).parent
source = Path("D:/黑伞美工知识库")
font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 22)

def sheet(entries, name):
    canvas = Image.new("RGB", (1280, ((len(entries) + 3) // 4) * 250), "#f4f5f8")
    draw = ImageDraw.Draw(canvas)
    for index, (label, original) in enumerate(entries):
        x, y = index % 4 * 320, index // 4 * 250
        im = ImageOps.exif_transpose(original).convert("RGB")
        im.thumbnail((310, 213))
        canvas.paste(im, (x + (320-im.width)//2, y))
        draw.text((x+12, y+219), label, font=font, fill="#22252d")
    canvas.save(workspace / name, quality=90)

for number in ("1017", "1055"):
    directory = source / number
    def key(photo):
        return int(photo.stem) if photo.stem.isdigit() else 99
    sheet([(p.stem, Image.open(p)) for p in sorted((directory/"实拍图").glob("*.jpg"), key=key)], f"{number}-photos.jpg")
    with ZipFile(next(directory.glob("*.docx"))) as doc:
        pics = [name for name in doc.namelist() if name.startswith("word/media/") and not name.endswith("/")]
        sheet([(Path(p).stem, Image.open(BytesIO(doc.read(p)))) for p in pics], f"{number}-word.jpg")
