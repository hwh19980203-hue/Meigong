import csv
import hashlib
import io
import shutil
from pathlib import Path
from PIL import Image, ImageCms, ImageDraw, ImageFont

root = Path("D:/黑伞美工")
work = root / "output/GIMP-1066-R5"
r4 = root / "output/GIMP-1063与1066-R4"
product = "1066-闺蜜节透明礼品袋"
workspace = root / "output/imagegen" / product / "R5-上架版"
delivery = Path("D:/黑伞美工交付") / product / "R5-上架版"
assets = root / "raw/assets/generated/1063-1066-GIMP/R5"

def sha(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()

def copy_checked(src, dst):
    if dst.exists():
        assert sha(src) == sha(dst), dst
    else:
        shutil.copyfile(src, dst)
    assert sha(src) == sha(dst), dst

with next(r4.glob("*.csv")).open(encoding="utf-8-sig") as f:
    rows = [r for r in csv.DictReader(f) if r["编号"] == "1066"]
assert len(rows) == 7
proofs = {"02": "128f421058c538ec2b5c6ac4fd11dcf125ea89ea70694ca16ce9d42b60392309",
          "03": "6bcf86a1cb28db9b5afad203c057fdad601fadd709aa6ed40ac5c838ea2a31c6"}
for directory in (assets, delivery, workspace):
    directory.mkdir(parents=True, exist_ok=True)
listing = []
sheet = Image.new("RGB", (1430, 780), "#f6f1f0")
draw = ImageDraw.Draw(sheet)
font = ImageFont.truetype("C:/Windows/Fonts/msyh.ttc", 18)
captions = ["六款与随售配件", "装卡示意与袋深", "尺寸与数量", "印花与结构", "宴会桌", "闺蜜赠礼", "聚会场景"]
for j, row in enumerate(rows):
    number = row["图序"]
    old = Path(row["D盘上架文件"])
    assert sha(old) == sha(Path(row["工作区上架文件"])) == row["JPEG SHA-256"]
    src = next(work.glob(number + "-*.jpg")) if number in proofs else old
    xcf = src.with_suffix(".xcf") if number in proofs else Path(row["GIMP源稿"])
    digest = sha(src)
    assert digest == proofs.get(number, row["JPEG SHA-256"])
    if number not in proofs:
        assert sha(xcf) == row["XCF SHA-256"]
    assert xcf.is_file()
    with Image.open(src) as im:
        im.load()
        assert im.format == "JPEG" and im.size == (1600, 1600)
        assert "sRGB" in ImageCms.getProfileDescription(ImageCms.ImageCmsProfile(io.BytesIO(im.info["icc_profile"])))
        small = im.resize((340, 340), Image.Resampling.LANCZOS)
        x, y = 12 + (j % 4)*356, 12 + (j // 4)*385
        sheet.paste(small, (x,y))
        draw.text((x,y+344), number + "  " + captions[j], font=font, fill="#51273c")
    if number in proofs:
        copy_checked(src, assets / old.name)
    for dest in (workspace, delivery):
        copy_checked(src, dest / old.name)
    listing.append([number, "R5" if number in proofs else "沿用R4", digest, workspace / old.name, delivery / old.name, xcf, sha(xcf)])
for directory in (workspace,delivery):
    assert sorted(p.name for p in directory.iterdir()) == sorted(Path(r["D盘上架文件"]).name for r in rows)
with (work / "R5-七图交付核验.csv").open("w", encoding="utf-8-sig", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["图序","图位版本","JPEG SHA-256","工作区文件","交付盘文件","分层源稿","XCF SHA-256"])
    writer.writerows(listing)
sheet.save(assets / "1066-七图总览.jpg", quality=95)
print(f"{len(listing)} verified files in each delivery directory")
