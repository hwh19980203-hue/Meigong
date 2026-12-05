from hashlib import sha256
from finish import *

files=sorted(path for path in V3.glob("*.jpg") if path.name!="v3-preview.jpg")
sheet=Image.new("RGB",(1080,815),"#e8edef")
for i,path in enumerate(files):
    with Image.open(path) as img:
        assert(img.size,img.mode,img.format)==((1600,1600),"RGB","JPEG")
        if "white-main" in path.name:
            assert all(img.getpixel(p)==(255,255,255) for p in ((0,0),(1599,0),(0,1599),(1599,1599),(800,5)))
        if "-06-" in path.name:
            assert b"contains-synthetic-performer" in path.read_bytes()
        x,y=i%3*360,i//3*405
        sheet.paste(img.resize((350,350),Image.Resampling.LANCZOS),(x+5,y+5))
        write(sheet,path.stem,(x+10,y+368),18,"#19313a",bold=True)
    print(path.name,sha256(path.read_bytes()).hexdigest())
sheet.save(V3/"v3-preview.jpg",quality=93)
