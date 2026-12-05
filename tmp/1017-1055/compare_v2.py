from hashlib import sha256
from rework import *

jobs=[
    ("1017-01-main-v2.jpg","1017/01-main.jpg","01 Main"),
    ("1017-02-cup-collection-v2.jpg","1017/02-cup-collection.jpg","02 Cups"),
    ("1055-01-white-count-review-v2.jpg",None,"White-background count"),
    ("1055-02-evidence-count-v2.jpg","1055/02-size-and-quantity-review.jpg","Count evidence"),
]

def thumbnails(items,output):
    col=576
    c=Image.new("RGB",(col*2,len(items)//2*(col+52)),"#e8edef")
    for i,(caption,file) in enumerate(items):
        x,y=(i%2)*col,(i//2)*(col+52)
        write(c,caption,(x+19,y+12),25,"#1b3439",bold=True)
        with Image.open(file) as img:
            c.paste(img.resize((col-24,col-24),Image.Resampling.LANCZOS),(x+12,y+49))
    c.save(V2/output,quality=93)

for name,_,_ in jobs:
    path=V2/name
    with Image.open(path) as image:
        assert (image.size,image.mode,image.format)==((1600,1600),"RGB","JPEG")
        if "-main-" in name or "white-count" in name:
            assert all(image.getpixel(p)==(255,255,255) for p in ((0,0),(1599,0),(0,1599),(1599,1599),(800,5)))
    print(name,sha256(path.read_bytes()).hexdigest())

thumbnails([(f"{label} | {version}",p) for new,old,label in jobs[:2]
            for version,p in (("V1",DEST/old),("V2",V2/new))],"1017-before-after.jpg")
thumbnails([(label+" | V2", V2/new) for new,_,label in jobs[2:]],"1055-v2-preview.jpg")
