from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageOps


source = Path("D:/黑伞美工知识库/1057/袜子实拍")
output = Path(__file__).resolve().parent
output.mkdir(parents=True, exist_ok=True)

# Coordinates are on the 200 px wide contact-sheet thumbnails.
shots = [
    ("203b9604", [(26,113),(44,97),(83,71),(109,34),(127,34),(153,41),(154,54),(139,66),(136,96),(86,143),(36,146),(25,132)]),
    ("39127073", [(32,112),(49,91),(91,65),(117,21),(137,20),(165,28),(164,45),(147,72),(143,100),(111,110),(83,139),(46,143),(32,130)]),
    ("9688f79a", [(40,117),(56,99),(100,72),(109,34),(151,34),(156,49),(143,62),(145,100),(103,118),(79,142),(49,144),(40,134)]),
    ("d9bec1d2", [(20,115),(23,85),(66,67),(80,34),(95,19),(133,22),(152,28),(154,50),(132,75),(104,99),(66,129),(43,132)]),
    ("f266861e", [(53,120),(54,100),(81,71),(99,40),(103,21),(134,20),(158,27),(163,45),(146,65),(128,90),(83,132),(64,134)]),
    ("ff13a804", [(28,116),(30,97),(58,73),(82,57),(102,26),(119,22),(148,22),(169,36),(165,61),(135,86),(101,106),(61,131),(39,129)]),
]


def cutout(key, polygon):
    path = next(source.glob(f"*{key}*"))
    photo = ImageOps.exif_transpose(Image.open(path)).convert("RGB")
    scaled = photo.resize((800, round(photo.height * 800 / photo.width)))
    pixels = np.asarray(scaled).copy()
    region = np.zeros(pixels.shape[:2], np.uint8)
    # Contact tiles were fit to 196 px wide.
    points = np.rint(np.array(polygon) * (800 / 196)).astype(np.int32)
    cv2.fillPoly(region, [points], 1)
    mask = np.zeros_like(region)
    mask[region != 0] = cv2.GC_PR_BGD
    hsv = cv2.cvtColor(pixels, cv2.COLOR_RGB2HSV)
    yarn = ((hsv[:, :, 1] > 37) & (region != 0)).astype(np.uint8)
    yarn = cv2.morphologyEx(yarn, cv2.MORPH_CLOSE, np.ones((7, 7), np.uint8))
    mask[yarn != 0] = cv2.GC_PR_FGD
    nearby = cv2.dilate(yarn, np.ones((13, 13), np.uint8))
    mask[nearby == 0] = cv2.GC_BGD
    if key == "39127073":
        cv2.ellipse(mask, (616, 149), (32, 30), 0, 0, 360, cv2.GC_PR_FGD, -1)
        cv2.ellipse(mask, (615, 147), (14, 13), 0, 0, 360, cv2.GC_FGD, -1)
    cv2.grabCut(pixels, mask, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK)
    fg = ((mask == cv2.GC_FGD) | (mask == cv2.GC_PR_FGD)).astype(np.uint8)
    count, labels, stats, _ = cv2.connectedComponentsWithStats(fg)
    if count < 2:
        raise RuntimeError(path.name)
    silhouette = (labels == 1 + stats[1:, cv2.CC_STAT_AREA].argmax()).astype(np.uint8)
    contours, _ = cv2.findContours(silhouette, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    cv2.drawContours(silhouette, contours, -1, 1, cv2.FILLED)
    alpha = Image.fromarray(cv2.GaussianBlur(silhouette * 255, (5, 5), 0.8))
    scaled.putalpha(alpha)
    return scaled.crop(alpha.getbbox())


canvas = Image.new("RGB", (1600, 1600), "white")
review = Image.new("RGB", (1200, 640), (235, 235, 235))
for i, (key, polygon) in enumerate(shots):
    sock = cutout(key, polygon)
    tile = ImageOps.contain(sock, (440, 540), Image.Resampling.LANCZOS)
    center_x, center_y = (335 + i % 3 * 465, 570 + i // 3 * 460)
    canvas.paste(tile, (center_x - tile.width // 2, center_y - tile.height // 2), tile)
    thumb = ImageOps.contain(sock, (365, 290))
    review.paste(thumb, (i % 3 * 400 + 12, i // 3 * 320 + 12), thumb)
canvas.save(output / "1057-ST-review.jpg", quality=97, subsampling=0)
ImageOps.contain(canvas, (350, 350)).save(output / "1057-mobile.jpg", quality=94)
review.save(output / "1057-edges.jpg", quality=94)
