"""Render 976 secondary images from the component photos and empty scene plates."""

import argparse
import os
from functools import lru_cache
from pathlib import Path
from shutil import copy2

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageEnhance, ImageFilter, ImageFont, ImageOps


ROOT = Path(__file__).resolve().parents[1] / 'raw/assets/generated/976'
PAPER = '#fbf5ea'
WINE = '#84283b'
PINE = '#25483d'
INK = '#382d28'
MUTED = '#765e50'
LINE = '#d9c6af'
RS = Image.Resampling.LANCZOS
# The hand-held photo shows ~357 px of label on a ~1034 px tube.
ATTACHED_LABEL_SIZE = (166, 356)
ATTACHED_LABEL_CENTER_Y = 416
V7_TAG_HEIGHT = 373


def lookup(folder, token):
    return next(folder.glob(f'*{token}*'))


def rgb(path):
    return np.asarray(Image.open(path).convert('RGB'))


def rgba(colors, mask):
    return Image.fromarray(np.clip(np.dstack((colors, mask)), 0, 255).astype('uint8'), 'RGBA')


def outline(mask):
    contours, _ = cv2.findContours(mask.astype('uint8'), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    filled = np.zeros_like(mask, dtype='uint8')
    cv2.drawContours(filled, [max(contours, key=cv2.contourArea)], 0, 255, cv2.FILLED)
    return filled


def sharpen(image, factor=100):
    return Image.fromarray(np.asarray(image.convert('RGB').filter(
        ImageFilter.UnsharpMask(radius=1.15, percent=factor, threshold=4))))


def cutout(colors, mask, saturation=1.0, light=1.0, edge=0.8):
    mask = cv2.GaussianBlur(mask, (0, 0), edge)
    image = Image.fromarray(colors, 'RGB')
    image = ImageEnhance.Color(image).enhance(saturation)
    image = ImageEnhance.Brightness(image).enhance(light)
    image = sharpen(image, 107).convert('RGBA')
    image.putalpha(Image.fromarray(mask))
    return image.crop(image.getbbox())


def spoon(src):
    a = rgb(lookup(src, 'c7ed6281'))[182:1284, 303:655]
    r, g, b = a.astype('int16').transpose(2, 0, 1)
    binary = ((r - g > 10) & (r - b > 28)).astype('uint8')
    mask = outline(cv2.morphologyEx(binary, cv2.MORPH_CLOSE, np.ones((5, 5), 'uint8')))
    mask = cv2.erode(mask, np.ones((2, 2), 'uint8'))
    part = cutout(a, mask, 1.07, 1.13).rotate(4, Image.Resampling.BICUBIC, expand=True)
    return part.crop(part.getbbox())


def tag(src):
    a = rgb(lookup(src, '449b66b4'))
    src_points = np.float32([[397, 589], [723, 603], [689, 1209], [350, 1187]])
    points = np.float32([[0, 0], [339, 0], [339, 611], [0, 611]])
    transform = cv2.getPerspectiveTransform(src_points, points)
    a = cv2.warpPerspective(a, transform, (340, 612), flags=cv2.INTER_CUBIC)
    mask = np.full((612, 340), 255, dtype='uint8')
    cv2.ellipse(mask, (169, 62), (18, 18), 0, 0, 360, 0, -1, cv2.LINE_AA)
    return cutout(a, mask, 0.99, 1.13)


def sticker(src):
    a = rgb(lookup(src, '68134578'))[525:1220, 333:882]
    r, g, b = a.astype('int16').transpose(2, 0, 1)
    red = ((r - g > 24) & (r - b > 18)).astype('uint8')
    red = cv2.morphologyEx(red, cv2.MORPH_CLOSE, np.ones((7, 7), 'uint8'))
    mask = outline(red)
    mask = cv2.dilate(mask, np.ones((3, 3), 'uint8'))
    # Neutralize the gray photographed paper while retaining the original print texture.
    a = np.clip(a.astype('float32') * np.array([1.17, 1.20, 1.22]) + [6, 6, 7], 0, 255).astype('uint8')
    return cutout(a, mask, 1.11, 1.04)


def twine(src):
    a = rgb(lookup(src, '225d0b8d'))[260:871, 158:1295].copy()
    r, g, b = a.astype('int16').transpose(2, 0, 1)
    red = (((r - g) > 28) & (r - b > 22)).astype('uint8')
    support = cv2.dilate(red, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (43, 37)))
    seeds = np.where(support, cv2.GC_PR_BGD, cv2.GC_BGD).astype('uint8')
    seeds[cv2.dilate(red, np.ones((10, 10), 'uint8')) > 0] = cv2.GC_PR_FGD
    seeds[red > 0] = cv2.GC_FGD
    cv2.grabCut(a, seeds, None, np.zeros((1, 65)), np.zeros((1, 65)), 4, cv2.GC_INIT_WITH_MASK)
    mask = np.where((seeds == cv2.GC_FGD) | (seeds == cv2.GC_PR_FGD), 255, 0).astype('uint8')
    mask = cv2.morphologyEx(mask, cv2.MORPH_CLOSE, np.ones((4, 4), 'uint8'))
    return cutout(a, mask, 1.10, 1.10, edge=0.65)


def glass(src, studio):
    image = rgb(lookup(src, '7c4eb9a8'))
    width, height = 204, 1040
    y, x = np.indices((height, width), dtype='float32')
    y += 387
    dx = x - width / 2
    ctr = 637.0 - (y - 397) * 0.0352
    xp = ctr + dx
    raw = cv2.remap(image, xp, y, cv2.INTER_CUBIC).astype('float32')

    # Recover the transmitted tones and vertical reflection from the unobstructed actual tube.
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY).astype('float32')
    sy = 1295 + (y - 514) * 0.070
    sy = np.where(y > 1363, y, sy).astype('float32')
    sx = (637.0 - (sy - 397) * 0.0352 + dx).astype('float32')
    values = cv2.remap(gray, sx, sy, cv2.INTER_LINEAR)
    lbg = cv2.remap(gray, (sx * 0 + 496).astype('float32'), sy, cv2.INTER_LINEAR)
    rbg = cv2.remap(gray, (sx * 0 + 707).astype('float32'), sy, cv2.INTER_LINEAR)
    base = lbg + (rbg - lbg) * np.clip((sx - 496) / 211, 0, 1)
    shift = np.clip((y - 533) / 160, 0, 1)
    # Carry the narrow neck reflection down into the clear wall; avoid a sudden end at the cap.
    neck_ray = 28 * np.exp(-((dx - (12 + shift * 4)) / 3.0) ** 2)
    neck_ray += 14 * np.exp(-((dx - (17 + shift * 4)) / 2.5) ** 2)
    neck_ray *= np.clip((814 - y) / 320, 0, 1) * np.clip((y - 505) / 23, 0, 1)
    lift = (values - base) * 0.84 + neck_ray
    section = np.clip(1.0 - ((y - 1400) / 26) ** 2, 0, 1)
    half = np.where(y > 1400, 83.7 * np.sqrt(section), 84 + (y - 610) * -0.001)
    half -= np.where(y < 585, 2.8 * np.exp(-((y - 528) / 15) ** 2), 0)
    edge = np.abs(dx) / np.maximum(half, 1)
    shape = np.clip((half - np.abs(dx)) * .78, 0, 1)
    shape *= np.clip((y - 490 - 7 * np.minimum(edge, 1)) / 12, 0, 1)
    rim = 8 * np.exp(-((edge - .935) / .055) ** 2)
    lip = 13 * np.exp(-((y - (511 + 12 * np.sqrt(np.clip(1 - edge**2, 0, 1)))) / 8) ** 2)
    shading = lift - rim - lip - 2.1
    if studio:
        # A studio plate retains a slight dark Fresnel edge on off-white paper.
        value = np.clip(244 + shading * 1.25 - 29 * np.minimum(edge, 1) ** 7, 77, 253)
        mat = .20 + .51 * np.minimum(edge, 1) ** 5 + .23 * np.clip((y - 1370) / 48, 0, 1)
        color = np.clip(255 - (255 - value) / mat, 62, 255)
        al = shape * mat
    else:
        left = np.exp(-((dx + 64 - 2 * np.sin(y / 193)) / 4.8) ** 2)
        right = np.exp(-((dx - 77) / 3.6) ** 2)
        inner = np.exp(-((dx + 43 - (y - 800) / 244) / 6.3) ** 2)
        base_ray = np.exp(-((y - (1402 + 21 * np.sqrt(np.clip(1 - edge**2, 0, 1)))) / 5.2) ** 2)
        hi = .015 + np.clip(shading / 126, 0, .34) + .19 * left + .11 * right + .075 * inner + .11 * base_ray
        lo = .085 + np.clip(-shading / 226, 0, .33) + .035 * np.minimum(edge, 1) ** 3
        al = shape * np.clip(hi + lo, 0, .55)
        color = (hi * 246 + lo * 52) / (hi + lo)
    glass_rgb = np.stack((color, np.minimum(color + 1, 255), np.minimum(color + 2, 255)), axis=-1)
    plate = rgba(glass_rgb, al * 255)

    points = [(561, 420), (565, 409), (580, 401), (600, 394), (625, 390), (648, 390),
              (673, 394), (694, 400), (711, 410), (719, 424), (719, 446), (717, 459),
              (722, 482), (723, 496), (723, 503), (718, 513), (707, 518), (688, 522),
              (666, 522), (644, 520), (623, 518), (599, 516), (575, 513), (559, 511),
              (551, 507), (550, 503), (552, 497), (558, 491), (557, 473), (558, 457), (562, 444), (560, 432)]
    polygon = np.array([[(px - (637 - (py - 397) * .0352) + width / 2, py - 387)
                        for px, py in points]], dtype='float32')
    shell = np.zeros((height * 3, width * 3), dtype='uint8')
    cv2.fillPoly(shell, np.round(3 * polygon).astype('int32'), 255)
    shell = cv2.resize(shell, (width, height), interpolation=cv2.INTER_AREA)
    shell = cv2.GaussianBlur(shell, (0, 0), .55)
    metal = np.clip(raw @ np.array([.23, .64, .13]) * 1.12 + 16, 0, 253)
    metal += np.clip((y - 498) / 23, 0, 1) * 27
    shell = (shell * (1 - .55 * np.clip((y - 510) / 15, 0, 1))).astype('uint8')
    hook = ((dx > 6) & (dx < 28) & (y > 505) & (y < 526) & (metal > 135)).astype('uint8')
    hook = cv2.dilate(hook, np.ones((3, 3), 'uint8'))
    smooth_metal = cv2.inpaint(metal.astype('uint8'), hook, 4, cv2.INPAINT_TELEA)
    mix = cv2.GaussianBlur(hook.astype('float32'), (0, 0), .85) * (.70 if studio else .92)
    metal = metal * (1 - mix) + smooth_metal * mix
    cap = rgba(np.stack((metal - 1, metal, metal + 1), axis=-1), shell)
    plate.alpha_composite(cap)
    return plate


def curved_label(label):
    a = np.asarray(label)
    h, w = a.shape[:2]
    y, x = np.indices((h, w), dtype='float32')
    edge = (x / (w - 1) - .5) * 2
    xx = (np.arcsin(.90 * edge) / (2 * np.arcsin(.90)) + .5) * (w - 1)
    mapped = cv2.remap(a, xx.astype('float32'), y, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE)
    mapped[..., :3] = (mapped[..., :3] * (1 - .13 * edge[..., None] ** 4)).astype('uint8')
    return Image.fromarray(mapped, 'RGBA')


def fit(image, width, height):
    return ImageOps.contain(image, (round(width), round(height)), RS)


def at(canvas, image, center, width=None, height=None):
    if width is not None and height is not None:
        image = fit(image, width, height)
    x, y = center
    canvas.alpha_composite(image, (round(x - image.width / 2), round(y - image.height / 2)))
    return image


def tone(image, light=1.0, warm=0.0, sat=1.0):
    original_alpha = image.getchannel('A')
    a = np.asarray(ImageEnhance.Color(image.convert('RGB')).enhance(sat), dtype='float32')
    a *= np.array([light + warm, light, light - warm])
    result = Image.fromarray(np.clip(a, 0, 255).astype('uint8')).convert('RGBA')
    result.putalpha(original_alpha)
    return result


@lru_cache(maxsize=80)
def font(size, kind='body'):
    names = {'body': 'calibri.ttf', 'bold': 'calibrib.ttf', 'serif': 'georgia.ttf', 'title': 'georgiab.ttf'}
    return ImageFont.truetype(str(Path(os.environ['WINDIR']) / 'Fonts' / names[kind]), size)


def text(draw, xy, value, size, color=INK, kind='body', anchor='mm'):
    draw.text(xy, value, font=font(size, kind), fill=color, anchor=anchor)


def card(draw, box, fill='#fffaf3', border=LINE, radius=22):
    draw.rounded_rectangle(box, radius, fill=fill, outline=border, width=2 if border else 0)


def berry(draw, x, y, sign=1):
    for idx in range(7):
        p = idx * 10
        draw.line((x + sign * p, y + idx * 2, x + sign * (p + 26), y - 13 + idx * 2), fill=PINE, width=4)
        draw.line((x + sign * p, y + idx * 2, x + sign * (p + 24), y + 20 + idx * 2), fill='#57715d', width=3)
    draw.line((x, y, x + sign * 77, y + 13), fill='#72664b', width=3)
    for xx, yy in [(4, 9), (12, 21), (23, 12)]:
        q = x + sign * xx
        draw.ellipse((q - 4, y + yy - 4, q + 4, y + yy + 4), fill=WINE)


def arrows(draw, a, b, double=True):
    ax, ay = a
    bx, by = b
    d = np.hypot(bx - ax, by - ay)
    dx, dy = (bx - ax) / d, (by - ay) / d
    draw.line((ax, ay, bx, by), fill=WINE, width=3)
    for x, y, sign in [(bx, by, -1)] + ([(ax, ay, 1)] if double else []):
        tx, ty = x + sign * 15 * dx, y + sign * 15 * dy
        draw.polygon([(x, y), (tx - 6 * dy, ty + 6 * dx), (tx + 6 * dy, ty - 6 * dx)], fill=WINE)


def save(image, target):
    image.convert('RGB').save(target, quality=96, subsampling=0, optimize=True)


def measure(parts, out):
    image = Image.new('RGBA', (1600, 1600), '#f5ecdc')
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1600, 14), fill=WINE)
    berry(draw, 126, 106)
    berry(draw, 1473, 106, -1)
    text(draw, (800, 104), 'PRODUCT SIZE', 99, WINE, 'title')
    text(draw, (800, 192), '50 FAVOR SETS', 43, PINE, 'bold')
    entries = [
        ('gl', 'Glass tube', '4.72 in', '12 cm', '0.79 in', '2 cm'),
        ('sp', 'Wooden spoon', '3.94 in', '10 cm', '1.10 in', '2.8 cm'),
        ('ta', 'Kraft gift tag', '1.77 in', '4.5 cm', '0.98 in', '2.5 cm'),
        ('st', 'Holiday sticker', '1.77 in', '4.5 cm', '1.18 in', '3 cm'),
    ]
    for i, (key, title, long_in, long_cm, short_in, short_cm) in enumerate(entries):
        x, y = 68 + (i % 2) * 749, 247 + (i // 2) * 553
        card(draw, (x, y, x + 714, y + 524))
        text(draw, (x + 38, y + 45), title, 48, PINE, 'title', 'lm')
        for sx in [x + 38, x + 676]:
            draw.ellipse((sx - 4, y + 84, sx + 4, y + 92), fill='#b8936e')
        draw.line((x + 38, y + 88, x + 676, y + 88), fill=LINE, width=2)
        part = parts[key]
        part = part.crop(part.getbbox())
        dim_height = {'gl': 306, 'sp': 291, 'ta': 274, 'st': 262}[key]
        part = fit(part, 272, dim_height)
        px, py = x + 300 - part.width // 2, y + 108 + (312 - part.height) // 2
        image.alpha_composite(part, (px, py))
        x1, x2, y1, y2 = px, px + part.width - 1, py, py + part.height - 1
        vx = x + 490
        draw.line((x2 + 7, y1, vx + 9, y1), fill=LINE, width=2)
        draw.line((x2 + 7, y2, vx + 9, y2), fill=LINE, width=2)
        arrows(draw, (vx, y1), (vx, y2))
        text(draw, (x + 598, (y1 + y2) / 2 - 19), long_in, 46, INK, 'bold')
        text(draw, (x + 598, (y1 + y2) / 2 + 24), long_cm, 37, MUTED)
        vy = y + 441
        draw.line((x1, y2 + 7, x1, vy + 8), fill=LINE, width=2)
        draw.line((x2, y2 + 7, x2, vy + 8), fill=LINE, width=2)
        if x2 - x1 < 75:
            arrows(draw, (x1 - 25, vy), (x1, vy), False)
            arrows(draw, (x2 + 25, vy), (x2, vy), False)
            draw.line((x1, vy, x2, vy), fill=WINE, width=3)
        else:
            arrows(draw, (x1, vy), (x2, vy))
        text(draw, (x + 300, y + 484), f'{short_in}  /  {short_cm}', 42, INK, 'bold')
    card(draw, (68, 1352, 1532, 1536), '#f0e2cc', '#d7c2a6')
    at(image, parts['bu'], (369, 1446), 340, 155)
    arrows(draw, (691, 1451), (567, 1451), False)
    text(draw, (750, 1414), 'Cotton twine', 47, PINE, 'title', 'lm')
    text(draw, (750, 1474), '66 ft / 20 m total length', 43, INK, 'bold', 'lm')
    save(image, out / '02-size.jpg')


def curve(points):
    p = np.asarray(points, dtype='float32')
    t = np.linspace(0, 1, 90)[:, None]
    if len(points) == 3:
        return (1-t)**2*p[0] + 2*t*(1-t)*p[1] + t*t*p[2]
    return (1-t)**3*p[0] + 3*t*(1-t)**2*p[1] + 3*t*t*(1-t)*p[2] + t**3*p[3]


def cord(canvas, points, width):
    path = curve(points)
    distance = 0.0
    draw = ImageDraw.Draw(canvas)
    draw.line([tuple(p) for p in path], fill='#ab8b70', width=width + 2)
    for start, end in zip(path[:-1], path[1:]):
        delta = end - start
        length = float(np.linalg.norm(delta))
        if length < .01:
            continue
        distance += length
        perp = np.array([-delta[1], delta[0]]) / length
        for offset in range(-width // 2, width // 2 + 1):
            band = (distance - offset * .67) % (width * 1.71)
            tint = [155, 31, 47] if band < width * .79 else [251, 239, 220]
            mul = 1 - .15 * (abs(offset) / (width / 2 + 1)) ** 1.6
            color = tuple(int(v * mul) for v in tint)
            draw.line((tuple(start + offset * perp), tuple(end + offset * perp)), fill=color, width=1)


def powder(height, level, seed):
    h, w = height, round(height * .15)
    y, x = np.indices((h, w), dtype='float32')
    t = (x / (w - 1) - .5) * 2
    rng = np.random.default_rng(seed)
    coarse = cv2.resize(rng.normal(0, 1, (h // 14 + 1, w // 10 + 1)), (w, h), interpolation=cv2.INTER_LINEAR)
    fine = rng.normal(0, 1, (h, w))
    coarse_y = np.interp(x[0], np.linspace(0, w - 1, 17), rng.normal(0, 1.2, 17))
    top = h * (1 - level) + w * .10 * t**2 + coarse_y + (seed % 3 - 1) * t * 6
    bottom = h - 11 - 17 * t**2
    v = 14 * np.exp(-((t + .38) / .56) ** 2) - 9 * t + 2.4 * coarse + 2.8 * fine
    v += 12 * np.exp(-((y - top - 5) / 7) ** 2)
    color = np.stack([v + 89, v + 56, v + 37], axis=-1)
    mask = np.clip((y - top) * .61, 0, 1) * np.clip((bottom - y) * .68, 0, 1)
    mask *= np.clip((1 - np.abs(t)) * 19, 0, 1)
    return rgba(color, mask * 255)


def light_glass(image, variant, light_lines=.1):
    old = np.asarray(image).astype('float32')
    y, x = np.indices((image.height, image.width), dtype='float32')
    cap_height = np.clip((140 - y) / 41, 0, 1)
    positions = [78, 118, 63, 151, 131, 69]
    strength = [1.02, .81, .94, .86, .99, .94]
    u = variant % len(positions)
    reflected = .139 * np.exp(-((x - positions[u]) / (22 + 3 * u)) ** 2)
    adjustment = 1 + cap_height * (strength[u] - 1 + reflected)
    old[..., :3] *= adjustment[..., None]
    art = rgba(old[..., :3], old[..., 3])

    start = np.clip((y - 127) / 39, 0, 1)
    end = np.clip((1028 - y) / 26, 0, 1)
    left = np.exp(-((x - (27 + u % 3 * 2)) / 3.4) ** 2)
    right = np.exp(-((x - (175 + u % 2 * 2)) / 3.1) ** 2)
    waist = .57 + .43 * np.sin(np.pi * np.clip((y - 119) / 940, 0, 1))
    foot = np.exp(-((y - (1014 + 21 * np.sqrt(np.clip(1-((x-102)/83)**2, 0, 1)))) / 4.3) ** 2)
    foot *= np.clip((83 - np.abs(x - 102)) / 10, 0, 1)
    a = (left * np.clip(.95 - u * .075, .52, .95) + right * (.72 + u % 3 * .09)) * start * end * waist
    a += .72 * foot
    reflection = Image.new('RGBA', image.size, '#f7efde')
    reflection.putalpha(Image.fromarray(np.clip(a * light_lines * 255, 0, 255).astype('uint8')))
    art.alpha_composite(reflection)
    return art


def assembly(parts, variant, studio=False, level=0.0):
    art = Image.new('RGBA', (545, 1260))
    tube = parts['gl'] if studio else light_glass(parts['glass_scene'], variant, .10 if level else .27)
    if level:
        fill = powder(1040, level, 17 + variant)
        art.alpha_composite(fill, (260 - fill.width // 2, 205))
    art.alpha_composite(tube, (158, 205))
    if parts['revision'] == 3:
        # The flat print is already projected across a cylinder by curved_label.
        # Its visible width and axial height are independent after wrapping.
        at(art, parts['attached_label'], (260, 205 + ATTACHED_LABEL_CENTER_Y))
    else:
        label = fit(parts['label'], 147, 318)
        at(art, label, (260 + [0, -3, 5, 0][variant], 680))
    wood = fit(tone(parts['sp'], .98, .015), 252, 858).rotate(181 + [0, 2, -1, 3][variant], Image.Resampling.BICUBIC, expand=True)
    at(art, wood, (381 + [0, 1, 8, 8][variant], 462))
    # Keep the V7 arrangement: a tied spoon and a single-hole kraft tag on the same neck wrap.
    if parts['revision'] == 3:
        # Long edge follows V7; yaw narrows the projected width of the hanging card.
        tag_width = [171, 187, 163, 177][variant]
        card_photo = parts['ta'].resize((tag_width, V7_TAG_HEIGHT), RS)
        angle = [8, 13, 5, 9][variant]
        tag_x = [114, 132, 111, 119][variant]
        tag_y = [569, 571, 562, 569][variant]
        hole_x = tag_width * (169 / 340 - .5)
        hole_y = V7_TAG_HEIGHT * (62 / 612 - .5)
    else:
        card_photo = fit(parts['ta'], 175, 309)
        angle = [11, 19, 7, 25][variant]
        tag_x = [145, 141, 125, 158][variant]
        tag_y = [538, 539, 554, 533][variant]
        hole_x, hole_y = 0, -124
    card_photo = card_photo.rotate(-angle, Image.Resampling.BICUBIC, expand=True)
    at(art, tone(card_photo, .94, .017), (tag_x, tag_y))
    theta = np.radians(angle)
    hole = (tag_x + hole_x * np.cos(theta) - hole_y * np.sin(theta),
            tag_y + hole_x * np.sin(theta) + hole_y * np.cos(theta))
    cord(art, [(327, 359), (230, 369), hole], 8)
    cord(art, [(183, 351), (228, 371), (324, 376), (385, 354)], 10)
    cord(art, [(182, 359), (230, 381), (326, 384), (385, 363)], 9)
    knot = (333, 368)
    cord(art, [knot, (287, 315), (288, 368), knot], 8)
    cord(art, [knot, (379, 322), (397, 353), knot], 8)
    cord(art, [knot, (325, 390), (311, 412)], 8)
    cord(art, [knot, (354, 389), (380, 402)], 8)
    return art


def detail_art(parts, out):
    image = Image.new('RGBA', (1600, 1600), PAPER)
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 0, 1600, 14), fill=WINE)
    text(draw, (800, 127), 'PRODUCT DETAILS', 91, WINE, 'title')
    draw.line((90, 209, 1510, 209), fill=LINE, width=2)
    berry(draw, 106, 109)
    berry(draw, 1494, 109, -1)
    card(draw, (569, 252, 1031, 1530), '#f1e1c6', '#dbc4a2', 238)
    inner = [(606, 290), (994, 1496)]
    draw.rounded_rectangle((*inner[0], *inner[1]), 204, outline='#dfcbae', width=2)

    body = assembly(parts, 2, True)
    body = body.crop(body.getbbox())
    at(image, body, (797, 877), 379, 1015)

    panels = [
        (68, 252, 'Kraft gift tag', 'Punch hole and paper grain', parts['ta'], (.12, .005, .85, .46)),
        (1081, 252, 'Holiday sticker', 'Red border and cocoa print', parts['st'], (.07, .35, .98, .89)),
        (68, 906, 'Silver screw cap', 'Ribbed metal and glass neck', parts['gl'], (.035, .0, .965, .215)),
        (1081, 906, 'Wooden spoon', 'Snowflake and wood grain', parts['sp'], (.05, .0, 1., .39)),
    ]
    for x, y, title, sub, asset, box in panels:
        card(draw, (x, y, x + 451, y + 624), '#fffaf1', '#d8c6b2', 24)
        background = Image.new('RGBA', (450, 491), '#e7d4b9' if title == 'Silver screw cap' else '#e9d8bc')
        if title == 'Kraft gift tag':
            photo = asset.resize((390, 702), RS).crop((0, 6, 390, 507))
        elif title == 'Holiday sticker':
            photo = asset.resize((502, 672), RS).crop((26, 172, 476, 663))
        elif title == 'Silver screw cap':
            photo = fit(asset.crop((0, 0, 204, 291)), 381, 537)
            photo = photo.rotate(-9, Image.Resampling.BICUBIC, expand=True)
        else:
            photo = asset.crop(tuple(round(f * n) for f, n in zip(box, asset.size * 2)))
            photo = photo.resize((round(photo.width * 1.77), round(photo.height * 1.77)), RS)
            photo = photo.rotate(-28, Image.Resampling.BICUBIC, expand=True)
        at(background, photo, (225, 266 if title == 'Silver screw cap' else 244))
        mask = Image.new('L', background.size)
        md = ImageDraw.Draw(mask)
        md.rounded_rectangle((0, 0, 449, 490), 22, fill=255)
        md.rectangle((0, 360, 449, 490), fill=255)
        image.paste(background, (x + 1, y + 1), mask)
        draw.line((x + 26, y + 514, x + 97, y + 514), fill=WINE, width=4)
        text(draw, (x + 27, y + 551), title, 36, PINE, 'title', 'lm')
        text(draw, (x + 27, y + 594), sub, 29, MUTED, 'body', 'lm')
    text(draw, (800, 1448), 'Assembled favor', 40, PINE, 'serif')
    save(image, out / '03-details.jpg')


def new_scene(token, saturation=1.0, brightness=1.0):
    plate = Image.open(lookup(ROOT, token)).convert('RGB')
    plate = ImageOps.fit(plate, (1600, 1600), RS)
    plate = ImageEnhance.Color(plate).enhance(saturation)
    return ImageEnhance.Brightness(plate).enhance(brightness).convert('RGBA')


def multiply_shadow(image, box, opacity, blur, mask=None):
    x, y, w, h = map(round, box)
    if mask is None:
        margin = max(12, round(4 * blur))
        mask = Image.new('L', (w + margin * 2, h + margin * 2))
        ImageDraw.Draw(mask).ellipse((margin, margin, margin + w - 1, margin + h - 1), fill=255)
        x, y = x - margin, y - margin
    layer = Image.new('RGBA', mask.size, '#422619')
    mask = mask.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: round(v * opacity))
    layer.putalpha(mask)
    image.alpha_composite(layer, (x, y))


def transformed(image, anchor, location, size, degrees=0):
    scale = size / image.height
    angle = np.radians(degrees)
    c, s = np.cos(angle) / scale, np.sin(angle) / scale
    ox, oy = location
    ax, ay = anchor
    return image.transform((1600, 1600), Image.Transform.AFFINE,
                           (c, -s, ax - c * ox + s * oy, s, c, ay - s * ox - c * oy),
                           Image.Resampling.BICUBIC)


def tube_refraction(image, anchor, location, height, degrees, sprite_height, tube_offset, visible_until):
    # Sample the scene through the clear cylinder so the local background bends at both walls.
    scale = height / sprite_height
    angle = np.radians(degrees)
    c, s = np.cos(angle), np.sin(angle)
    ax, ay = anchor
    ox, oy = location
    tx, ty = tube_offset
    vx = (tx + 102 - ax) * scale
    vy = (ty + 280 - ay) * scale
    cx, cy = ox + c * vx + s * vy, oy - s * vx + c * vy
    radius = round(700 * scale + 8)
    x1, x2 = max(0, int(cx-radius)), min(1600, int(cx+radius))
    y1, y2 = max(0, int(cy-radius)), min(1600, int(cy+radius))
    yy, xx = np.indices((y2-y1, x2-x1), dtype='float32')
    rx, ry = xx + x1 - ox, yy + y1 - oy
    u = (rx*c - ry*s) / scale + ax - tx - 102
    v = (rx*s + ry*c) / scale + ay - ty
    lateral = u / 84
    end = np.clip((v - 119) / 22, 0, 1) * np.clip((visible_until - v) / 42, 0, 1)
    side = np.clip((1 - np.abs(lateral)) * 12, 0, 1)
    warp = np.sin(lateral * 3.32) * 11 * scale * end * side
    raw = np.asarray(image.crop((x1, y1, x2, y2)))
    sample = cv2.remap(raw, (xx + c * warp).astype('float32'), (yy - s * warp).astype('float32'),
                       cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT_101)
    blend = (255 * .74 * end * side).astype('uint8')
    image.paste(Image.fromarray(sample, 'RGBA'), (x1, y1), Image.fromarray(blend))


def standing(image, product, x, y, height, angle=0, tint=(1., .015, 1.10), blur=0.0, antialias=False):
    size = height / 1260
    multiply_shadow(image, (x - 35 * size, y - 24 * size, height * .44, height * .063), .39, height * .021)
    multiply_shadow(image, (x - height * .066, y - height * .016, height * .145, height * .029), .57, height * .0055)
    lit = tone(product, *tint)
    anchor = (260, 1241)
    if antialias:
        scale = min(1, height * 1.24 / lit.height)
        lit = lit.resize((round(lit.width * scale), round(lit.height * scale)), RS)
        anchor = (anchor[0] * scale, anchor[1] * scale)
    layer = transformed(lit, anchor, (x, y), height, angle)
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(blur))
    image.alpha_composite(layer)


def flat(image, product, location, height, angle, contrast=.45, clear_tube=False):
    product = tone(product, .94, .042, 1.10)
    anchor = (product.width / 2, product.height / 2)
    layer = transformed(product, anchor, location, height, angle)
    full_mask = layer.getchannel('A').point(lambda p: min(255, round(p * 1.65)))
    for dx, dy, op, blur in [(20, 29, .21, 13), (5, 9, contrast, 4.6)]:
        shifted = Image.new('L', (1600, 1600))
        shifted.paste(full_mask, (dx, dy))
        multiply_shadow(image, (0, 0, 1600, 1600), op, blur, shifted)
    if clear_tube:
        tube_refraction(image, anchor, location, height, angle, product.height, (158, 205), 1035)
    image.alpha_composite(layer)


def scene_foot(image):
    draw = ImageDraw.Draw(image)
    draw.rectangle((0, 1528, 1600, 1600), fill='#f7efe0')
    draw.rectangle((0, 1528, 1600, 1531), fill='#cdb696')
    text(draw, (800, 1568), 'Food and styling props not included.', 40, INK, 'bold')


def cart(parts, out):
    plate = Image.open(lookup(ROOT, 'wheel-cart-plate')).convert('RGB')
    plate = ImageEnhance.Color(plate).enhance(1.16)
    arranged = [
        (443, 550, 253, 1, 1, .43, (.93, .012, 1.06), .8),
        (799, 560, 234, -1, 3, .38, (.91, .018, 1.07), .75),
        (340, 582, 245, -1, 2, .51, (1.01, .025, 1.10), .3),
        (538, 601, 331, 0, 0, .47, (1.05, .024, 1.12), 0),
        (683, 585, 275, 1, 2, .54, (1.00, .020, 1.10), .25),
    ]
    products = [(x, y, height, angle, assembly(parts, variant, level=level), tint, blur)
                for x, y, height, angle, variant, level, tint, blur in arranged]

    def render(x0, y0, width, show_twine):
        k = plate.width / 1600
        crop = tuple(round(value * k) for value in (x0, y0, x0 + width, y0 + width))
        image = plate.crop(crop).resize((1600, 1600), RS).convert('RGBA')
        scale = 1600 / width
        for x, y, height, angle, product, tint, blur in products:
            standing(image, product, (x - x0) * scale, (y - y0) * scale, height * scale,
                     angle, tint, blur * scale, antialias=True)
        flat(image, assembly(parts, 3), ((940 - x0) * scale, (567 - y0) * scale), 220 * scale,
             89, .36, clear_tube=True)
        if show_twine:
            flat(image, parts['bu'], ((1112 - x0) * scale, (583 - y0) * scale), 42 * scale, -15, .38)
        return image

    context = render(84, 85, 1432, True).resize((420, 420), RS)
    closeup = render(192, 38, 887, False)
    ix, iy = 1114, 1052
    multiply_shadow(closeup, (ix + 4, iy + 420, 420, 31), .33, 21)
    draw = ImageDraw.Draw(closeup)
    draw.rectangle((ix - 10, iy - 10, ix + 429, iy + 429), fill='#f7ebd9')
    closeup.alpha_composite(context, (ix, iy))
    scene_foot(closeup)
    save(closeup, out / '04-cocoa-cart.jpg')


def fireplace(parts, out):
    image = new_scene('fireplace-empty', 1.08, .98)
    arranged = [
        (481, 948, 438, 0, 1, .40, (.89, .037, 1.06), .85),
        (741, 1042, 495, -1, 3, .0, (.94, .034, 1.10), .35),
        (307, 1097, 507, 2, 2, .54, (.95, .031, 1.10), .3),
        (574, 1174, 646, 0, 0, .46, (1., .027, 1.11), 0),
    ]
    for x, y, height, angle, variant, level, tint, blur in arranged:
        standing(image, assembly(parts, variant, level=level), x, y, height, angle, tint, blur)
    flat(image, parts['bu'], (847, 1223), 118, -14, .43)
    flat(image, parts['ta'], (929, 1293), 124, 68, .42)
    scene_foot(image)
    save(image, out / '05-holiday-table.jpg')


def flatlay(parts, out):
    image = new_scene('flatlay-empty', 1.03, 1.035)
    flat(image, assembly(parts, 3), (1118, 548), 672, -68, clear_tube=True)
    flat(image, assembly(parts, 0), (645, 969), 854, -28, clear_tube=True)
    flat(image, parts['bu'], (410, 1146), 131, 15, .62)
    flat(image, parts['ta'], (360, 777), 173, 21, .55)
    flat(image, parts['st'], (1069, 1231), 166, -13, .49)
    scene_foot(image)
    save(image, out / '06-winter-table.jpg')


def basket_tube(parts, level, seed, variant):
    art = Image.new('RGBA', (204, 1040))
    if level:
        fill = powder(1040, level, seed)
        art.alpha_composite(fill, ((204 - fill.width) // 2, 0))
    art.alpha_composite(light_glass(parts['glass_scene'], variant, .21))
    if parts['revision'] == 3:
        at(art, parts['attached_label'], (102, ATTACHED_LABEL_CENTER_Y))
    else:
        at(art, parts['label'], (102, 508), 150, 310)
    return art


def basket(parts, out):
    source = Image.open(ROOT / '976-four-empty-scenes.png').convert('RGB')
    width, height = source.width // 2, source.height // 2
    original = source.crop((width + 3, height + 3, width * 2 - 3, height * 2 - 3))
    a = ImageEnhance.Color(original.resize((1600, 1600), RS)).enhance(1.09)
    image = a.convert('RGBA')
    rim = Image.new('L', (1600, 1600))
    draw = ImageDraw.Draw(rim)
    # Foreground lip follows the visible wicker strands in the plate.
    wicker = [(0, 1095), (66, 1115), (150, 1122), (228, 1125), (319, 1117),
              (398, 1098), (478, 1078), (557, 1051), (638, 1021), (721, 977),
              (800, 921), (879, 844), (921, 794), (960, 726), (987, 654)]
    draw.polygon([(0, 0), *wicker, (988, 0)], fill=255)
    rim = rim.filter(ImageFilter.GaussianBlur(1.1))
    layer = image.copy()
    tubes = [
        (235, 1161, 678, 12, .54, 31, .83), (449, 1129, 735, 5, .49, 43, .92),
        (655, 1072, 698, -6, .58, 56, .90), (800, 1008, 619, -9, .45, 92, .93),
        (353, 1210, 634, 14, .56, 64, .95), (553, 1165, 611, -3, .51, 84, 1.00),
    ]
    for variant, (x, y, size, angle, fill, seed, exposure) in enumerate(tubes):
        product = tone(basket_tube(parts, fill, seed, variant), exposure, .036, 1.13)
        tracked = transformed(product, (102, 1035), (x, y), size, angle)
        local_alpha = tracked.getchannel('A').point(lambda p: round(p * .28))
        shadow_mask = Image.new('L', (1600, 1600))
        shadow_mask.paste(local_alpha, (16, 16))
        multiply_shadow(layer, (0, 0, 1600, 1600), .70, 13, shadow_mask)
        tube_refraction(layer, (102, 1035), (x, y), size, angle, 1040, (0, 0), 1040 * (1 - fill))
        layer.alpha_composite(tracked)
    image = Image.composite(layer, image, rim)

    wood = tone(parts['sp'], .94, .038, 1.10)
    # The spoon continues under the drink surface. The liquid edge follows the cup perspective.
    wood_layer = transformed(wood, (wood.width * .53, wood.height * .61), (1257, 447), 475, -16)
    yy, xx = np.indices((1600, 1600), dtype='float32')
    surface = 447 + .032 * (xx - 1253) - .0042 * (xx - 1253) ** 2
    wood_pixels = np.asarray(wood_layer, dtype='float32')
    wet = np.clip((yy - surface + 15) / 17, 0, 1)
    wood_pixels[..., :3] *= (1 - .30 * wet[..., None])
    wood_pixels[..., 3] *= np.clip((surface - yy + 1) / 6, 0, 1)
    wood_layer = rgba(wood_pixels[..., :3], wood_pixels[..., 3])
    multiply_shadow(image, (1230, 436, 66, 20), .47, 4)
    image.alpha_composite(wood_layer)
    Draw = ImageDraw.Draw(image)
    Draw.arc((1233, 432, 1283, 453), 21, 161, fill='#865e4c', width=2)
    Draw.arc((1235, 434, 1279, 454), 24, 157, fill='#b88362', width=2)
    scene_foot(image)
    save(image, out / '07-basket-spoon.jpg')


def review(parts, out):
    proof = Image.new('RGBA', (1360, 790), '#f5ecdc')
    draw = ImageDraw.Draw(proof)
    draw.rectangle((270, 0, 530, 790), fill='#342a27')
    at(proof, parts['gl'], (139, 398), 180, 740)
    at(proof, parts['glass_scene'], (402, 398), 180, 740)
    at(proof, parts['sp'], (662, 395), 160, 603)
    at(proof, parts['ta'], (861, 286), 155, 278)
    at(proof, parts['st'], (1080, 286), 167, 241)
    at(proof, parts['bu'], (1016, 611), 402, 211)
    save(proof, out / f"976-v{parts['revision']}-master-proof.jpg")

    thumb = Image.new('RGBA', (1118, 758), '#eee3d2')
    draw = ImageDraw.Draw(thumb)
    for idx, item in enumerate(sorted(out.glob('0[2-7]-*.jpg'))):
        x, y = 16 + idx % 3 * 368, 14 + idx // 3 * 374
        thumb.paste(Image.open(item).resize((350, 350), RS), (x, y))
        text(draw, (x + 175, y + 362), item.name[:2], 21, INK, 'bold')
    save(thumb, out / f"976-v{parts['revision']}-mobile.jpg")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('photos', type=Path)
    parser.add_argument('output', type=Path)
    parser.add_argument('--revision', type=int, choices=(2, 3), default=2)
    args = parser.parse_args()
    out = args.output
    out.mkdir(parents=True, exist_ok=True)
    p = args.photos
    parts = {'sp': spoon(p), 'ta': tag(p), 'st': sticker(p), 'bu': twine(p),
             'gl': glass(p, True), 'glass_scene': glass(p, False)}
    parts['label'] = curved_label(parts['st'])
    if args.revision == 3:
        parts['attached_label'] = parts['label'].resize(ATTACHED_LABEL_SIZE, RS)
    master = out / 'layers'
    master.mkdir(exist_ok=True)
    for name, component in parts.items():
        component.save(master / f'{name}.png')
    parts['revision'] = args.revision

    if args.revision == 3:
        copy2(ROOT / 'suite-v2/02-size.jpg', out / '02-size.jpg')
    else:
        measure(parts, out)
    detail_art(parts, out)
    cart(parts, out)
    fireplace(parts, out)
    flatlay(parts, out)
    basket(parts, out)
    review(parts, out)


if __name__ == '__main__':
    main()
