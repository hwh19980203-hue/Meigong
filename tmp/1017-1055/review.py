from hashlib import sha256
from csv import writer
from make import *

for product in ("1017","1055"):
    directory=DEST/product
    files=sorted(directory.glob("*.jpg"))
    sheet=Image.new("RGB",(1440,((len(files)+3)//4)*396),"#e9e9e9")
    for k,file in enumerate(files):
        with Image.open(file) as img:
            assert img.size==(1600,1600) and img.format=="JPEG",file
            if file.name=="01-main.jpg":
                assert all(img.getpixel(p)==(255,255,255) for p in [(0,0),(800,15),(1599,1599),(10,800)])
            x,y=k%4*360,k//4*396
            sheet.paste(img.resize((350,350),Image.Resampling.LANCZOS),(x+5,y+5))
            write(sheet,file.stem,(x+9,y+362),19,"#343434",bold=True)
        sha=sha256(file.read_bytes()).hexdigest()
        print(product,file.name,sha,sep=" | ")
        if (product=="1017" and file.stem[:2] in ("06","07")) or (product=="1055" and file.stem[:2]=="06"):
            assert b"contains-synthetic-performer" in file.read_bytes(),file
    sheet.save(DEST/f"{product}-preview.jpg",quality=91)

with (DEST/"file-checks.csv").open("w",encoding="utf-8-sig",newline="") as report:
    rows=writer(report)
    rows.writerow(["product","file","width","height","format","SHA-256","AI-person disclosure"])
    for product in ("1017","1055"):
        for file in sorted((DEST/product).glob("*.jpg")):
            content=file.read_bytes()
            rows.writerow([product,file.name,1600,1600,"JPEG",sha256(content).hexdigest(),"contains-synthetic-performer" if b"contains-synthetic-performer" in content else ""])
