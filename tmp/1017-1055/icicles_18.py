from hashlib import sha256
from make import *
from ornament_hero_rework import specimen

OUT = ROOT / "output/amazon-image-jobs/1055-首图重做"
EYES = {1:(72,31), 2:(72,39), 3:(70,45), 4:(70,25), 5:(82,28), 6:(70,28)}
# Per row, every x marks one object. Gaps separate the three physical styles.
GROUPS = (
    (3, 212, (121,241,361,481), 407), (2, 263, (650,786,922), 381),
    (5, 252, (1111,1267,1423), 387),
    (1, 301, (148,301,454), 915), (4, 474, (650,786,922), 828),
    (6, 328, (1189,1345), 901),
)

def main():
    # Hold the original holiday palette while moving greenery out of the product area.
    bg = backdrop(1055,0)
    flat = Image.new("RGB", (SIZE,SIZE))
    pixels = flat.load()
    for y in range(SIZE):
        for x in range(SIZE):
            radial = max(0,1-((x-800)/900)**2-((y-810)/960)**2)
            warm = y/SIZE
            pixels[x,y] = tuple(int(b+radial*k+warm*v) for b,k,v in ((18,30,3),(24,28,-6),(25,24,-10)))
    hazy = bg.filter(ImageFilter.GaussianBlur(24))
    flat = Image.blend(flat,hazy,.21)
    bough = bg.resize((1600,900),Image.Resampling.LANCZOS)
    bough = ImageEnhance.Brightness(bough).enhance(.65)
    band = Image.new("L", bough.size)
    band.paste(Image.frombytes("L",(1,900),bytes(int(255*max(0,min(1,(335-y)/195))**1.45) for y in range(900))).resize(bough.size))
    flat.paste(bough,(0,0),band)

    boxes = []
    for ref, height, xs, y in GROUPS:
        asset, _ = specimen(ref, ICICLES[ref], EYES[ref], height)
        # Boost transmitted highlights, leaving the actual silhouette and texture in place.
        threshold = 20 if ref in (5,6) else 9
        asset.putalpha(asset.getchannel("A").point(lambda a: min(251,round(1.41*max(0,a-threshold)))))
        for x in xs:
            left = x-asset.width//2
            bounds = (left,y,left+asset.width,y+asset.height)
            assert all(bounds[2] < a or d < bounds[0] or bounds[3] < b or e < bounds[1]
                       for a,b,d,e in boxes)
            boxes.append(bounds)
            flat.paste(asset,(left,y),asset)
    assert len(boxes) == 18
    OUT.mkdir(parents=True,exist_ok=True)
    dst = OUT/"01-首图（ST）-18个冰柱-v3.jpg"
    flat.save(dst,quality=98,subsampling=0)
    with Image.open(dst) as result:
        assert result.size == (1600,1600) and result.mode == "RGB" and result.format == "JPEG"
        result.resize((350,350),Image.Resampling.LANCZOS).save(OUT/"1055-18个冰柱-v3-350px复检.jpg",quality=95)
    print(dst,sha256(dst.read_bytes()).hexdigest())

if __name__ == "__main__":
    main()
