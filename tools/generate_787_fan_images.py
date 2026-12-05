from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageOps
import math


ROOT = Path(__file__).resolve().parents[1]
ASSET_DIR = ROOT / "raw" / "787-英国纸扇-范晓云-图片"
SRC = ASSET_DIR / "产品拍摄图.png"
OUT = ROOT / "output" / "imagegen" / "787-英国纸扇-范晓云"
SIZE = 1600


def font(size, bold=False):
    name = "arialbd.ttf" if bold else "arial.ttf"
    return ImageFont.truetype(f"C:/Windows/Fonts/{name}", size)


F_TITLE = font(92, True)
F_H1 = font(70, True)
F_H2 = font(48, True)
F_BODY = font(36)
F_SMALL = font(28)
GREEN = (88, 149, 113)
INK = (54, 66, 70)
LINE = (78, 89, 94)
SOFT = (238, 244, 241)
GOLD = (195, 157, 91)


def canvas(bg=(255, 255, 255)):
    return Image.new("RGB", (SIZE, SIZE), bg)


def crop_product():
    im = Image.open(SRC).convert("RGBA")
    # The source screenshot has a pale edge artifact on the far right; remove it.
    im = im.crop((0, 0, min(im.width, 225), im.height))
    pix = im.convert("RGB")
    mask = Image.new("L", im.size, 0)
    mp = mask.load()
    for y in range(im.height):
        for x in range(im.width):
            r, g, b = pix.getpixel((x, y))
            if min(r, g, b) < 248 and not (r > 247 and g > 247 and b > 247):
                mp[x, y] = 255
    mask = mask.filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(1.2))
    bbox = mask.getbbox()
    im = im.crop(bbox)
    mask = mask.crop(bbox)
    out = Image.new("RGBA", im.size, (255, 255, 255, 0))
    out.alpha_composite(im)
    out.putalpha(mask)
    return out


FAN = crop_product()


def fit(img, w=None, h=None):
    iw, ih = img.size
    scale = min((w or iw) / iw, (h or ih) / ih)
    return img.resize((int(iw * scale), int(ih * scale)), Image.Resampling.LANCZOS)


def paste_shadow(base, img, xy, shadow=18, alpha=70):
    x, y = xy
    if img.mode != "RGBA":
        img = img.convert("RGBA")
    sh = Image.new("RGBA", img.size, (0, 0, 0, 0))
    sh.putalpha(img.split()[-1].filter(ImageFilter.GaussianBlur(shadow)).point(lambda p: min(p, alpha)))
    base.alpha_composite(sh, (x + 8, y + 12))
    base.alpha_composite(img, (x, y))


def draw_centered(draw, xy, text, fnt, fill=INK):
    box = draw.textbbox((0, 0), text, font=fnt)
    draw.text((xy[0] - (box[2] - box[0]) / 2, xy[1]), text, font=fnt, fill=fill)


def rounded_label(draw, box, text, fill=GREEN, text_fill=(255, 255, 255)):
    draw.rounded_rectangle(box, radius=22, fill=fill)
    tw = draw.textbbox((0, 0), text, font=F_BODY)
    x = (box[0] + box[2] - (tw[2] - tw[0])) / 2
    y = (box[1] + box[3] - (tw[3] - tw[1])) / 2 - 3
    draw.text((x, y), text, font=F_BODY, fill=text_fill)


def handle_asset(h=320):
    w = int(h * 0.18)
    im = Image.new("RGBA", (w + 28, h + 26), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    cx = im.width // 2
    d.rounded_rectangle((cx - w // 2, 8, cx + w // 2, h - 46), radius=w // 2, fill=(248, 251, 252), outline=(198, 211, 218), width=5)
    d.line((cx, 24, cx, h - 64), fill=(210, 222, 228), width=3)
    d.rounded_rectangle((cx - w // 3, h - 74, cx + w // 3, h - 10), radius=12, fill=(250, 252, 252), outline=(196, 208, 216), width=4)
    d.ellipse((cx - 8, h - 48, cx + 8, h - 32), fill=(215, 225, 230))
    return im


HANDLE = handle_asset()


def dim_line(d, p1, p2, text, offset=(0, 0)):
    d.line((*p1, *p2), fill=LINE, width=4)
    for p, q in [(p1, p2), (p2, p1)]:
        ang = math.atan2(q[1] - p[1], q[0] - p[0])
        for s in (-1, 1):
            a = ang + math.pi * 0.82 * s
            d.line((p[0], p[1], p[0] + 28 * math.cos(a), p[1] + 28 * math.sin(a)), fill=LINE, width=4)
    mx = (p1[0] + p2[0]) / 2 + offset[0]
    my = (p1[1] + p2[1]) / 2 + offset[1]
    box = d.textbbox((0, 0), text, font=F_BODY)
    pad = 14
    d.rounded_rectangle((mx - (box[2]-box[0])/2 - pad, my - 26, mx + (box[2]-box[0])/2 + pad, my + 34), 16, fill=(255, 255, 255), outline=(214, 222, 225), width=2)
    draw_centered(d, (mx, my - 20), text, F_BODY)


def save(im, name):
    OUT.mkdir(parents=True, exist_ok=True)
    im.save(OUT / name)


def main_image():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    big = fit(FAN, w=660)
    paste_shadow(im, big, (70, 65), shadow=6, alpha=26)
    small_h = fit(HANDLE, h=370)
    for i in range(10):
        x = 635 + i * 88
        paste_shadow(im, small_h, (x, 105), shadow=4, alpha=20)
    grid_fan = fit(FAN, w=260)
    xs = [150, 405, 660, 915, 1170]
    for row, y in enumerate([570, 930]):
        for x in xs:
            paste_shadow(im, grid_fan, (x, y), shadow=4, alpha=22)
    draw_centered(d, (800, 1345), "80 pcs", F_H1, fill=INK)
    save(im.convert("RGB"), "01-首图-ST.png")


def size_image():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_centered(d, (800, 74), "Product Size", F_TITLE, fill=INK)
    fan = fit(FAN, h=1080)
    paste_shadow(im, fan, (395, 210), shadow=7, alpha=28)
    dim_line(d, (390, 1250), (1125, 1250), "23cm/9in", (0, 40))
    dim_line(d, (1230, 250), (1230, 1220), "26cm/10.2in", (175, 0))
    handle = fit(HANDLE, h=520)
    paste_shadow(im, handle, (210, 590), shadow=8, alpha=35)
    dim_line(d, (180, 540), (375, 540), "2cm/0.8in", (0, -66))
    dim_line(d, (385, 590), (385, 1100), "14cm/5.7in", (150, 0))
    save(im.convert("RGB"), "02-尺寸图-CCT.png")


def details_image():
    im = canvas((250, 253, 251)).convert("RGBA")
    d = ImageDraw.Draw(im)
    d.text((95, 62), "Product Details", font=font(86, True), fill=GREEN, stroke_width=3, stroke_fill=(235, 248, 238))
    fan = fit(FAN, h=820)
    fan = fan.rotate(-18, expand=True, resample=Image.Resampling.BICUBIC)
    paste_shadow(im, fan, (640, 555), shadow=8, alpha=30)

    def circle_detail(cx, cy, txt, crop, text_xy, line_to):
        crop_img = FAN.crop(crop).resize((270, 270), Image.Resampling.LANCZOS).convert("RGBA")
        mask = Image.new("L", (260, 260), 0)
        ImageDraw.Draw(mask).ellipse((0, 0, 260, 260), fill=255)
        detail = Image.new("RGBA", (300, 300), (255, 255, 255, 0))
        crop_img = crop_img.crop((5, 5, 265, 265))
        white_crop = Image.new("RGBA", (260, 260), (255, 255, 255, 255))
        white_crop.alpha_composite(crop_img, (0, 0))
        white_crop.putalpha(mask)
        detail.alpha_composite(white_crop, (20, 20))
        d.ellipse((cx, cy, cx + 300, cy + 300), fill=(255, 255, 255), outline=GREEN, width=8)
        im.alpha_composite(detail, (cx, cy))
        d.line((cx + 300, cy + 150, *line_to), fill=GREEN, width=3)
        d.multiline_text(text_xy, txt, font=font(28), fill=INK, spacing=6)

    circle_detail(135, 260, "Cleverly designed with\nsmooth opening and closing.", (30, 30, 190, 190), (110, 600), (650, 610))
    circle_detail(1065, 180, "Premium paper material,\nsturdy and durable.", (20, 18, 185, 120), (930, 540), (1000, 590))
    circle_detail(130, 980, "Plastic handle\nand fixed buckle.", (75, 105, 145, 212), (100, 1320), (720, 1060))
    save(im.convert("RGB"), "03-细节图-XJT.png")


def draw_hand(d, x, y, scale=1.0):
    skin = (231, 190, 165)
    d.rounded_rectangle((x, y, x + 180*scale, y + 58*scale), 28, fill=skin)
    for i in range(4):
        d.rounded_rectangle((x + (25+i*34)*scale, y - 42*scale, x + (55+i*34)*scale, y + 22*scale), 14, fill=skin)


def use_image():
    im = canvas().convert("RGBA")
    d = ImageDraw.Draw(im)
    draw_centered(d, (800, 30), "How to use", F_TITLE, fill=GREEN)
    boxes = [(90, 210, 745, 745), (855, 210, 1510, 745), (90, 835, 745, 1370), (855, 835, 1510, 1370)]
    labels = ["Step 1", "Step 2", "Step 3", "Step 4"]
    notes = ["Open the handle", "Spread the fan", "Fully opened", "Fold to store"]
    for i, box in enumerate(boxes):
        d.rounded_rectangle(box, 0, outline=GREEN, width=3, fill=(255, 255, 255))
        for x in range(box[0], box[2], 24):
            d.line((x, box[1], min(x + 12, box[2]), box[1]), fill=GREEN, width=2)
            d.line((x, box[3], min(x + 12, box[2]), box[3]), fill=GREEN, width=2)
        for y in range(box[1], box[3], 24):
            d.line((box[0], y, box[0], min(y + 12, box[3])), fill=GREEN, width=2)
            d.line((box[2], y, box[2], min(y + 12, box[3])), fill=GREEN, width=2)
        rounded_label(d, (box[0] + 28, box[1] + 24, box[0] + 185, box[1] + 86), labels[i])
        d.text((box[0] + 220, box[1] + 38), notes[i], font=F_SMALL, fill=INK)
    handle = fit(HANDLE, h=345)
    im.alpha_composite(handle, (350, 345))
    draw_hand(d, 260, 570, 0.9)
    fan1 = fit(FAN, w=370).rotate(-18, expand=True, resample=Image.Resampling.BICUBIC)
    paste_shadow(im, fan1, (1015, 335), shadow=7, alpha=34)
    draw_hand(d, 965, 585, 0.85)
    fan2 = fit(FAN, w=470)
    paste_shadow(im, fan2, (185, 940), shadow=8, alpha=35)
    fan3 = fit(FAN, w=360).rotate(28, expand=True, resample=Image.Resampling.BICUBIC)
    paste_shadow(im, fan3, (1040, 930), shadow=8, alpha=35)
    d.line((1290, 1120, 1400, 1050), fill=GREEN, width=10)
    d.polygon([(1400, 1050), (1360, 1040), (1382, 1082)], fill=GREEN)
    save(im.convert("RGB"), "04-使用图-How-to-use.png")


def gradient_bg(top, bottom):
    im = Image.new("RGB", (SIZE, SIZE), top)
    d = ImageDraw.Draw(im)
    for y in range(SIZE):
        t = y / (SIZE - 1)
        c = tuple(int(top[i] * (1 - t) + bottom[i] * t) for i in range(3))
        d.line((0, y, SIZE, y), fill=c)
    return im.convert("RGBA")


def floral(d, seedx, seedy, scale=1):
    for a in range(0, 360, 45):
        x = seedx + math.cos(math.radians(a)) * 32 * scale
        y = seedy + math.sin(math.radians(a)) * 20 * scale
        d.ellipse((x-22*scale, y-14*scale, x+22*scale, y+14*scale), fill=(246, 225, 225), outline=(232, 188, 189))
    d.ellipse((seedx-12*scale, seedy-12*scale, seedx+12*scale, seedy+12*scale), fill=GOLD)


def clean_reference_image(name, crop):
    src = Image.open(ASSET_DIR / name).convert("RGB")
    src = src.crop(crop)
    return ImageOps.fit(src, (SIZE, SIZE), method=Image.Resampling.LANCZOS, centering=(0.5, 0.5)).convert("RGBA")


def scene1():
    im = clean_reference_image("image5.png", (0, 8, 488, 488))
    save(im.convert("RGB"), "05-场景图1-Wedding.png")


def scene2():
    im = clean_reference_image("image6.png", (0, 0, 488, 488))
    save(im.convert("RGB"), "06-场景图2-Party-Ideas.png")


def scene3():
    im = clean_reference_image("image7.png", (0, 22, 548, 494))
    save(im.convert("RGB"), "07-场景图3-Bridal-Shower.png")


def main():
    main_image()
    size_image()
    details_image()
    use_image()
    scene1()
    scene2()
    scene3()
    print(OUT)
    for p in sorted(OUT.glob("*.png")):
        print(p.name)


if __name__ == "__main__":
    main()
