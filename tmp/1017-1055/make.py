from pathlib import Path
from PIL import Image, ImageDraw, ImageFont, ImageOps, ImageFilter, ImageEnhance

BASE = Path(__file__).parent
ROOT = BASE.parent.parent
SOURCE = Path("D:/黑伞美工知识库")
DEST = ROOT / "output" / "amazon-image-jobs" / "1017-1055-20261127"
SIZE = 1600

def photo(project, number):
    return ImageOps.exif_transpose(Image.open(SOURCE / str(project) / "实拍图" / f"{number}.jpg")).convert("RGB")

def cut(project, number, points, glass=False):
    original = photo(project, number)
    factor = original.width / 160
    mask = Image.new("L", original.size)
    draw = ImageDraw.Draw(mask)
    draw.polygon([(round(x*factor),round(y*factor)) for x,y in points], fill=255)
    if project == 1017 and number == 5:
        hole=[(52,52),(65,50),(75,55),(87,57),(96,64),(97,71),(92,80),(81,90),(64,97),(55,86),(51,75)]
        draw.polygon([(round(x*factor),round(y*factor)) for x,y in hole],fill=0)
    if project == 1055 and number in BALLS:
        hook = {7:(70,73),8:(79,82),9:(78,80),10:(75,78),11:(70,76),12:(81,85),13:(68,74),14:(79,85)}[number]
        top = min(y for _,y in points)
        step = 12
        for row in range(round(top*factor),round((top+step)*factor)):
            padding=2+3*(row/factor-top)/step
            left=max(0,round((hook[0]-padding)*factor))
            right=round((hook[1]+padding)*factor)
            draw.line((0,row,left,row),fill=0)
            draw.line((right,row,original.width-1,row),fill=0)
    box = mask.getbbox()
    mask = mask.crop(box).filter(ImageFilter.GaussianBlur(factor * .28))
    piece = original.crop(box)
    if glass:
        from PIL import ImageChops
        mono = ImageOps.grayscale(piece)
        shine = mono.point(lambda value: max(0, min(255, (value-102)*1.85)))
        mask = ImageChops.multiply(mask, shine)
        piece = Image.blend(piece, Image.new("RGB",piece.size,"#eff5ff"),.72)
    piece.putalpha(mask)
    return piece

CUPS = {
    1: [(52,66),(56,62),(77,60),(99,29),(102,30),(103,32),(83,60),(101,61),(106,64),(106,70),(103,75),(104,84),(103,173),(99,181),(87,186),(68,185),(57,181),(52,173),(51,88),(53,74)],
    2: [(49,65),(54,61),(76,59),(100,25),(103,26),(105,28),(82,59),(102,60),(106,63),(106,70),(103,75),(106,86),(105,174),(101,182),(88,186),(69,186),(55,181),(49,174),(48,86),(51,74)],
    3: [(52,67),(56,63),(79,62),(100,34),(103,35),(105,38),(85,62),(99,63),(103,66),(102,73),(100,77),(103,85),(102,161),(98,168),(86,172),(68,173),(57,168),(53,161),(52,89),(54,76)],
    4: [(45,48),(50,44),(79,41),(106,8),(110,8),(111,10),(84,42),(101,43),(107,47),(107,54),(104,61),(108,70),(109,156),(104,168),(93,174),(63,173),(51,166),(46,159),(45,74),(49,58)],
}
BAGS = {
    7: [(10,60),(18,61),(25,65),(146,65),(149,68),(150,151),(143,157),(20,157),(9,153),(10,70)],
    8: [(10,63),(20,51),(23,52),(17,63),(146,62),(149,68),(150,150),(146,155),(18,155),(7,151)],
    9: [(14,76),(29,75),(26,68),(34,66),(33,75),(145,74),(147,77),(150,160),(146,163),(24,164),(13,160)],
    10: [(8,69),(16,68),(22,73),(145,72),(148,75),(151,155),(145,161),(24,163),(9,160)],
}
KEY = [(46,51),(52,46),(65,45),(78,53),(91,55),(100,61),(104,73),(100,85),(105,91),(111,90),(114,86),(123,87),(132,91),(138,98),(139,110),(134,117),(126,123),(115,121),(105,116),(96,111),(98,129),(93,138),(85,137),(80,129),(76,143),(66,153),(54,160),(38,157),(28,152),(20,141),(17,129),(21,116),(29,105),(41,101),(50,98),(48,87),(44,72),(44,59)]
CARD = [(29,41),(143,58),(136,125),(152,131),(129,155),(23,118)]
BRUSH = [(33,161),(118,34),(126,33),(126,37),(36,166),(33,170),(30,170),(31,166)]

BALLS = {
  7: [(31,120),(35,101),(44,86),(58,76),(65,66),(66,60),(70,57),(75,60),(79,68),(84,75),(101,86),(112,101),(117,121),(113,137),(100,150),(85,159),(64,160),(48,153),(36,140)],
  8: [(71,68),(75,59),(79,56),(84,59),(87,72),(90,91),(97,103),(104,112),(108,123),(106,130),(100,134),(92,138),(86,144),(81,147),(76,141),(68,138),(60,135),(54,129),(53,122),(58,111),(66,103)],
  9: [(69,28),(73,23),(77,27),(78,42),(84,62),(89,79),(101,91),(120,106),(125,119),(119,132),(105,141),(89,148),(82,156),(77,156),(72,149),(55,141),(46,132),(42,121),(43,109),(56,98),(66,87),(73,67)],
  10: [(68,68),(70,62),(75,61),(81,66),(85,73),(94,78),(100,87),(104,97),(100,110),(91,119),(81,128),(76,136),(70,132),(66,126),(53,122),(45,114),(42,105),(44,96),(51,87),(62,79)],
  11: [(66,60),(69,55),(74,55),(79,61),(81,70),(91,78),(98,87),(103,98),(104,113),(100,125),(91,136),(81,141),(67,142),(54,137),(44,127),(38,115),(39,102),(44,89),(52,79),(63,72)],
  12: [(70,48),(77,42),(83,40),(88,45),(91,57),(105,64),(119,75),(125,89),(129,104),(124,121),(115,133),(101,142),(84,151),(79,157),(73,151),(62,147),(46,140),(34,128),(28,114),(28,99),(38,80),(53,67),(67,61)],
  13: [(62,62),(67,57),(72,57),(77,62),(79,70),(88,78),(96,90),(101,102),(102,113),(97,128),(88,135),(76,139),(63,136),(54,132),(47,123),(42,113),(44,101),(49,89),(60,76)],
  14: [(75,51),(79,47),(82,47),(87,55),(91,64),(100,74),(111,91),(115,108),(111,122),(103,132),(92,139),(76,142),(64,138),(53,132),(46,122),(43,110),(45,94),(53,79),(65,67)],
}
ICICLES = {
  1: [(67,29),(72,28),(78,32),(79,45),(77,128),(81,146),(87,155),(89,164),(83,174),(75,179),(67,175),(61,167),(62,157),(68,148),(67,64)],
  2: [(65,36),(74,34),(80,42),(80,56),(81,77),(80,96),(78,111),(80,127),(79,145),(78,176),(75,188),(70,188),(68,175),(66,139),(63,119),(64,98),(62,80),(66,64),(62,47)],
  3: [(63,43),(71,42),(76,47),(76,69),(75,126),(77,138),(83,145),(84,153),(79,159),(71,162),(64,159),(60,155),(59,148),(63,139),(65,114)],
  4: [(63,23),(71,22),(77,28),(76,45),(78,61),(75,85),(77,102),(76,138),(76,182),(72,197),(66,196),(65,179),(66,144),(63,122),(65,93),(63,71),(65,55),(63,41)],
  5: [(78,25),(86,25),(90,39),(86,49),(93,60),(91,75),(88,85),(94,99),(91,114),(87,128),(83,141),(82,163),(81,184),(76,185),(72,179),(73,152),(70,139),(73,125),(68,113),(73,100),(69,87),(75,76),(71,64),(77,48),(74,36)],
  6: [(66,25),(74,25),(78,38),(76,51),(84,66),(79,77),(82,94),(82,109),(85,122),(80,139),(83,158),(81,180),(82,192),(76,195),(70,189),(71,169),(68,152),(69,135),(66,120),(65,102),(68,87),(64,73),(67,61),(62,52),(65,43)],
}

def rgb_canvas(color):
    return Image.new("RGB",(SIZE,SIZE),color)

def place(canvas, asset, box, shadow=False):
    x,y,w,h = box
    im = asset.copy()
    im.thumbnail((w,h),Image.Resampling.LANCZOS)
    if im.width < w and im.height < h:
        im = ImageOps.contain(asset,(w,h),Image.Resampling.LANCZOS)
    px, py = x+(w-im.width)//2, y+(h-im.height)//2
    if shadow:
        layer = Image.new("RGBA",canvas.size)
        ImageDraw.Draw(layer).ellipse((px+im.width*.13,py+im.height-15,px+im.width*.87,py+im.height+25), fill=(24,22,21,70))
        layer = layer.filter(ImageFilter.GaussianBlur(19))
        canvas.paste(layer,(0,0),layer)
    canvas.paste(im,(px,py),im if im.mode=="RGBA" else None)

def write(canvas,text,xy,size,fill,anchor="la",bold=False):
    font = ImageFont.truetype("C:/Windows/Fonts/" + ("arialbd.ttf" if bold else "arial.ttf"),size)
    ImageDraw.Draw(canvas).text(xy,text,font=font,fill=fill,anchor=anchor)

def tile(canvas, asset, box, radius=28, centering=(.5,.5)):
    x,y,w,h = box
    fit=ImageOps.fit(asset,(w,h),Image.Resampling.LANCZOS,centering=centering)
    mask=Image.new("L",(w,h))
    ImageDraw.Draw(mask).rounded_rectangle((0,0,w-1,h-1),radius=radius,fill=255)
    canvas.paste(fit,(x,y),mask)

def crop(project, number, box):
    im=photo(project,number)
    return im.crop(tuple(round(value*im.width/160) for value in box))

def header(canvas, title, subtitle="", dark=False):
    fg="#f8eee1" if dark else "#173d53"
    text="#dfc595" if dark else "#52727b"
    write(canvas,title,(84,63),76,fg,bold=True)
    if subtitle:
        write(canvas,subtitle,(89,160),43,text)

def export(canvas, product, name, synthetic_person=False):
    directory=DEST / str(product)
    directory.mkdir(parents=True,exist_ok=True)
    options={}
    if synthetic_person:
        options["xmp"] = b'''<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:subject><rdf:Bag><rdf:li>contains-synthetic-performer</rdf:li></rdf:Bag></dc:subject></rdf:Description></rdf:RDF></x:xmpmeta>'''
    canvas.save(directory / (name+".jpg"),quality=98,subsampling=0,**options)

def backdrop(project, index):
    assets=sorted((ROOT/"raw/assets/generated").glob(f"*{project}-20261127-empty-scenes*"))
    if not assets:
        return None
    with Image.open(assets[-1]) as source:
        w,h=source.size
        x,y=index%2,index//2
        return source.crop((x*w//2,y*h//2,(x+1)*w//2,(y+1)*h//2)).convert("RGB").resize((SIZE,SIZE),Image.Resampling.LANCZOS)

def tree_only():
    matches=sorted((ROOT/"raw/assets/generated").glob("*1055-20261127-tree-only*"))
    if matches:
        with Image.open(matches[-1]) as source:
            return ImageOps.fit(source.convert("RGB"),(SIZE,SIZE),Image.Resampling.LANCZOS)
    return None

def teacher():
    cups=[cut(1017,i,CUPS[i]) for i in (1,2,3,4)]
    bags=[cut(1017,i,BAGS[i]) for i in (10,7,8,9)]
    key, card, brush=[cut(1017,i,p) for i,p in ((5,KEY),(6,CARD),(12,BRUSH))]
    ink="#173d53"
    c=rgb_canvas("white")
    for i, (cup,bag) in enumerate(zip(cups,bags)):
        x=93+i*355
        place(c,cup,(x,56,335,765))
        place(c,bag,(x,826,335,246))
        place(c,card,(x,1090,220,236))
        place(c,key,(x+195,1130,135,145))
        place(c,brush,(x+22,1360,275,120))
    export(c,1017,"01-main")

    bg=backdrop(1017,0)
    c=bg.copy() if bg else rgb_canvas("#eaf5f5")
    if bg:
        ImageDraw.Draw(c).rectangle((0,0,1600,210),fill="#eff8f8")
    header(c,"A Gift for the Teacher","Four French-language glass cup designs")
    for i,cup in enumerate(cups):
        place(c,cup,(85+i*365,420,335,880),shadow=bool(bg))
    export(c,1017,"02-cup-collection")

    c=rgb_canvas("#f1f7f7")
    header(c,"16 OZ Glass Cups","4 designs, 1 of each")
    for i,cup in enumerate(cups):
        place(c,cup,(85+i*365,238,325,620))
    write(c,"Height 15 cm / 5.91 in     •     Mouth diameter 7 cm / 2.76 in",(800,905),48,ink,"ma",True)
    for i,(label,detail) in enumerate([
        ("Bamboo Lids",crop(1017,4,(45,36,108,69))),
        ("Exquisite Printing",crop(1017,2,(55,103,102,153))),
        ("Glass Straws",crop(1017,1,(70,24,106,68))),
        ("Cup Brush",crop(1017,12,(31,47,119,163))),
    ]):
        x=77+i*365
        tile(c,detail,(x,1030,350,343))
        write(c,label,(x+175,1410),35,ink,"ma",True)
    export(c,1017,"03-cup-dimensions")

    c=rgb_canvas("#fbf7ed")
    header(c,"Unique Makeup Bag / Pencil Bag","4 designs, 1 of each")
    for i,bag in enumerate(bags):
        place(c,bag,(85+i%2*728,235+i//2*352,698,340))
    write(c,"23 × 15 cm  /  9.06 × 5.91 in",(800,966),51,ink,"ma",True)
    for i,(label,detail) in enumerate([
        ("Sturdy Zipper",crop(1017,11,(30,33,137,100))),
        ("Unique Design",crop(1017,7,(47,91,118,138))),
        ("Exquisite Workmanship",crop(1017,15,(47,32,140,108))),
    ]):
        x=78+i*487
        tile(c,detail,(x,1080,465,322))
        write(c,label,(x+232,1430),36,ink,"ma",True)
    export(c,1017,"04-bag-dimensions")

    c=rgb_canvas("#eef7f5")
    header(c,"Exquisite Keychain","A matching card for your personal message")
    place(c,key,(110,235,600,600))
    place(c,card,(817,235,640,600))
    for x,a,b in [(405,"4 Keychains","6 × 3 cm  /  2.36 × 1.18 in"),(1130,"4 Cards","10 × 15 cm  /  3.94 × 5.91 in")]:
        write(c,a,(x,856),52,ink,"ma",True)
        write(c,b,(x,928),37,ink,"ma")
    for i,(label,detail) in enumerate([
        ("Appreciation Message",crop(1017,13,(7,99,119,179))),
        ("Apple Charm",crop(1017,14,(36,70,123,153))),
        ("Apple Greeting Card",crop(1017,6,(24,53,145,146))),
    ]):
        x=78+i*487
        tile(c,detail,(x,1040,465,350))
        write(c,label,(x+232,1430),37,ink,"ma",True)
    export(c,1017,"05-keychain-and-card")

    backgrounds=[backdrop(1017,i) for i in (1,2,3)]
    if all(backgrounds):
        c=rgb_canvas("#eff8f8")
        header(c,"PERFECT GIFT FOR TEACHERS")
        tile(c,backgrounds[0],(62,196,730,648),centering=(.5,1))
        tile(c,backgrounds[1],(808,196,730,648),centering=(.5,1))
        tile(c,backgrounds[2],(62,860,730,648),centering=(.5,1))
        tile(c,backdrop(1017,0),(808,860,730,648),centering=(.5,1))
        place(c,card,(89,718,112,100),True)
        place(c,cups[1],(1326,585,149,226),True)
        place(c,cups[3],(123,1234,153,248),True)
        place(c,bags[3],(286,1342,217,130),True)
        place(c,cups[0],(975,1060,193,405),True)
        place(c,bags[0],(1166,1276,317,164),True)
        place(c,key,(1258,1421,95,63))
        export(c,1017,"06-teacher-gift",True)
        c=backgrounds[2].copy()
        place(c,cups[2],(148,968,250,492),True)
        place(c,bags[2],(367,1237,459,274),True)
        place(c,key,(856,1400,142,115))
        export(c,1017,"07-classroom-use",True)

def hang(canvas, assets, layout, line_color="#c7bdac"):
    draw=ImageDraw.Draw(canvas)
    for asset,(x,top,y,w,h) in zip(assets,layout):
        fitted=ImageOps.contain(asset,(w,h))
        hook = y + (h-fitted.height)//2 + 3
        draw.line((x+w//2,top,x+w//2,hook), fill=line_color,width=2)
        place(canvas,asset,(x,y,w,h))

def ornaments():
    balls={i:cut(1055,i,points,True) for i,points in BALLS.items()}
    icicles={i:cut(1055,i,points,True) for i,points in ICICLES.items()}
    colors="#18292c"
    dark=backdrop(1055,0)
    if dark:
        c=dark.copy()
        layout=[(105,355,415,194,214),(367,300,467,210,226),(662,322,409,206,242),(933,295,505,195,216),(1220,343,424,240,252),(180,355,863,210,232),(516,322,842,225,254),(980,295,920,222,252)]
        hang(c,list(balls.values()),layout)
        hang(c,list(icicles.values()),[(286,340,554,74,290),(590,326,566,65,310),(886,298,547,67,275),(1162,322,630,65,350),(446,310,1018,74,304),(1315,340,892,64,305)])
        export(c,1055,"01-night-hero")

    c=rgb_canvas("#20383b")
    colors="#f8f2e7"
    header(c,"Christmas Ornament Set","27 pcs in the development specification",dark=True)
    write(c,"8 GLASS ORNAMENTS",(85,270),55,colors,bold=True)
    for k,i in enumerate(balls):
        place(c,balls[i],(78+k*181,345,166,189))
    write(c,"Small 6 × 5 cm / 2.36 × 1.97 in    •    Large 12 × 8 cm / 4.72 × 3.15 in",(800,565),35,colors,"ma")
    write(c,"18 ACRYLIC ICICLES",(85,682),55,colors,bold=True)
    descriptions=[("Drops","10 / 14 cm","3.94 / 5.51 in",1,3),("Spirals","13 / 16 cm","5.12 / 6.30 in",2,4),("Icicles","13 / 23 cm","5.12 / 9.06 in",5,6)]
    for k,(label,metric,imperial,a,b) in enumerate(descriptions):
        x=88+493*k
        short,long=(b,a) if a==1 else (a,b)
        for m,i in enumerate((short,long)):
            length=232 if m==0 else 332
            place(c,icicles[i],(x+94+m*145,1092-length,135,length))
        write(c,label,(x+218,1120),44,colors,"ma",True)
        write(c,metric,(x+218,1181),37,colors,"ma")
        write(c,imperial,(x+218,1230),34,colors,"ma")
    write(c,"Silver hanging cord     10 m / 32.8 ft",(800,1402),45,colors,"ma",True)
    export(c,1055,"02-size-and-quantity-review")

    c=rgb_canvas("#142326")
    if dark:
        tile(c,dark,(0,0,1600,777),0)
    hang(c,[balls[i] for i in (7,12,13)],[(148,143,316,190,235),(874,102,305,230,244),(1260,205,329,170,210)])
    hang(c,[icicles[i] for i in (1,4,5)],[(388,194,387,53,274),(773,166,416,54,255),(1158,181,479,59,247)])
    for k,detail in enumerate([crop(1055,9,(50,72,117,138)),crop(1055,12,(43,73,129,139)),crop(1055,11,(60,53,84,81))]):
        tile(c,detail,(50+k*505,854,490,640))
    export(c,1055,"03-glass-details")

    c=rgb_canvas("#253a39")
    if dark:
        tile(c,dark,(0,0,1000,1600),0)
    hang(c,[balls[i] for i in (7,12,13)],[(115,357,516,190,280),(617,375,616,212,301),(324,412,1020,226,275)])
    hang(c,[icicles[i] for i in (1,4,5)],[(305,378,645,62,423),(575,444,512,63,370),(808,425,740,62,403)])
    for n,(i,box) in enumerate([(1,(54,132,102,184)),(4,(52,51,89,136)),(5,(61,38,103,129))]):
        tile(c,crop(1055,i,box),(1050,76+n*502,480,450))
    export(c,1055,"04-icicle-details")

    indoor=backdrop(1055,1)
    if indoor:
        c=indoor.copy()
        hang(c,[balls[i] for i in (7,8,10,12,13,14)],[(210,219,298,136,142),(463,374,415,130,151),(276,513,627,173,181),(571,673,720,146,155),(171,877,954,177,203),(425,1155,1221,178,197)])
        hang(c,[icicles[i] for i in (1,2,5,3)],[(385,398,460,55,217),(590,530,587,47,206),(510,1025,1070,43,175),(113,699,786,50,181)])
        export(c,1055,"06-tree-decorating",True)
    tree=tree_only()
    if tree:
        c=tree.copy()
        hang(c,[balls[i] for i in (7,8,10,11,12,13,14)],[(351,202,302,156,190),(731,276,377,145,156),(575,522,639,170,191),(248,701,815,172,190),(887,754,870,210,241),(439,932,1104,181,217),(1136,1002,1134,191,221)])
        hang(c,[icicles[i] for i in (1,2,3,4,5,6)],[(575,263,356,62,215),(882,362,450,61,245),(360,545,664,55,207),(721,739,847,56,280),(164,855,991,60,247),(1017,959,1053,61,251)])
        export(c,1055,"05-christmas-tree")
    staircase,dining=backdrop(1055,2),backdrop(1055,3)
    if indoor and staircase and dining:
        c=rgb_canvas("#f2ede6")
        for n,(bg,items,layout) in enumerate([
            (tree or indoor, [balls[7],icicles[4],balls[12]], [(104,260,310,186,190),(336,311,357,63,220),(489,364,412,176,196)]),
            (staircase,[balls[8],icicles[1],balls[13]],[(102,184,222,165,188),(354,295,340,64,210),(505,370,423,172,205)]),
            (dining.crop((0,0,840,1600)),[balls[10],icicles[2]],[(212,369,413,164,183),(427,311,360,51,210)]),
            (dining.crop((760,0,1600,1600)),[balls[8],icicles[5]],[(457,195,263,156,202),(630,171,212,57,240)]),
        ]):
            panel=ImageOps.fit(bg,(1600,1600))
            large=[tuple(int(v*2) for v in row) for row in layout]
            hang(panel,items,large)
            tile(c,panel,(20+n%2*790,20+n//2*790,770,770),7)
        export(c,1055,"07-four-holiday-scenes",not bool(tree))

if __name__ == "__main__":
    teacher()
    ornaments()
