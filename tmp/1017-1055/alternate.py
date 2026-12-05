from finish import *
from hashlib import sha256

V4 = ROOT / "output" / "amazon-image-jobs" / "1017-1055-v4"
V4.mkdir(parents=True,exist_ok=True)

def save4(canvas,name):
    canvas.convert("RGB").save(V4/(name+".jpg"),quality=98,subsampling=0)

def group_cups():
    shot=photo(1017,"全部数量").resize((3669,2752),Image.Resampling.LANCZOS)
    masks=[
        [(660,409),(680,371),(724,339),(774,320),(833,310),(883,199),(892,187),(906,185),(930,194),(927,212),(897,316),(933,325),(962,346),(987,373),(1002,406),(1004,440),(1025,491),(1067,592),(1087,738),(1117,858),(1114,923),(1096,972),(1069,1000),(1025,1026),(973,1033),(902,1021),(862,1002),(822,965),(791,914),(769,853),(731,741),(696,612),(679,506),(675,467),(658,437)],
        [(1037,405),(1056,366),(1090,337),(1136,318),(1190,308),(1243,303),(1321,196),(1332,188),(1346,192),(1357,201),(1356,216),(1295,311),(1325,326),(1352,347),(1367,373),(1373,411),(1368,443),(1380,489),(1404,579),(1423,730),(1429,853),(1429,917),(1413,961),(1380,990),(1344,1010),(1306,1018),(1244,1014),(1197,1000),(1160,972),(1140,929),(1123,874),(1103,782),(1081,646),(1058,543),(1048,470),(1037,447)],
        [(1403,417),(1422,375),(1462,343),(1507,325),(1557,316),(1596,315),(1647,244),(1663,236),(1675,241),(1690,252),(1691,268),(1647,326),(1683,342),(1713,365),(1727,395),(1733,422),(1731,458),(1746,506),(1754,590),(1766,730),(1771,855),(1771,930),(1758,974),(1727,1009),(1687,1030),(1630,1040),(1565,1038),(1517,1025),(1478,1000),(1453,966),(1437,923),(1431,844),(1427,714),(1422,597),(1416,502),(1404,460)],
        [(1767,428),(1786,385),(1825,353),(1873,333),(1929,325),(1978,327),(2076,221),(2087,211),(2098,215),(2112,228),(2113,241),(2025,348),(2056,368),(2077,398),(2089,434),(2091,467),(2089,482),(2095,529),(2082,638),(2070,749),(2055,868),(2046,938),(2027,981),(1998,1011),(1959,1034),(1905,1043),(1851,1038),(1812,1020),(1787,995),(1773,970),(1764,915),(1760,840),(1759,725),(1758,604),(1763,508),(1761,468)],
    ]
    mask=Image.new("L",shot.size)
    d=ImageDraw.Draw(mask)
    for path in masks:
        d.polygon(path,fill=255)
    box=mask.getbbox()
    alpha=mask.crop(box).filter(ImageFilter.GaussianBlur(1.5))
    rgb=np.asarray(shot.crop(box),dtype=np.float32).copy()
    ys=np.arange(alpha.height)[:,None]+box[1]
    gray=rgb.mean(2)
    neutral=1-smoothstep(13,67,rgb.max(2)-rgb.min(2))
    above_cap=1-smoothstep(360,390,ys)
    glass_band=smoothstep(475,514,ys)*(1-smoothstep(600,656,ys))
    add=(246-gray)*(above_cap*(1-smoothstep(94,160,gray))*.74+glass_band*neutral*(1-smoothstep(105,207,gray))*.51)
    rgb+=np.maximum(0,add)[:,:,None]
    piece=Image.fromarray(np.uint8(np.clip(rgb,0,255)))
    piece.putalpha(alpha)
    return piece

def teacher_v4():
    canvas=rgb_canvas("white")
    group=group_cups()
    place(canvas,group,(142,39,1316,749))
    bags=[cut(1017,i,BAGS[i]) for i in (7,8,10,9)]
    key,card=[cut(1017,i,p) for i,p in ((5,KEY),(6,CARD))]
    outline=[(31,165),(34,160),(38,159),(42,160),(44,156),(88,80),(117,33),(123,30),(127,31),(130,34),(128,40),(123,46),(116,55),(46,161),(42,165),(39,170),(34,172),(31,170)]
    brush=cut(1017,12,outline).rotate(-21,resample=Image.Resampling.BICUBIC,expand=True)
    for i,bag in enumerate(bags):
        x=267+i*355
        fitted_paste(canvas,bag,x,1056,326,238)
        fitted_paste(canvas,card,x-50,1302,188,205)
        fitted_paste(canvas,key,x+94,1281,125,139)
        fitted_paste(canvas,brush,x,1475,223,137)
    save4(canvas,"1017-01-alt-main")

def ornament_v4():
    canvas=rgb_canvas("#edf1ee")
    ink="#1d3838"
    write(canvas,"Glass & Acrylic Ornaments",(83,62),75,ink,bold=True)
    write(canvas,"Four glass styles and three acrylic styles",(87,169),44,"#4b6561")
    draw=ImageDraw.Draw(canvas)
    draw.rounded_rectangle((74,278,1526,822),34,fill="#233b3b")
    write(canvas,"GLASS", (113,323),45,"#f7efe0",bold=True)
    source=photo(1055,"全部数量").resize((3669,2752),Image.Resampling.LANCZOS)
    crops=[(1105,133,1755,623),(1117,733,1670,1204),(1121,1230,1631,1682),(1142,1685,1632,2190)]
    for n,box in enumerate(crops):
        asset=ImageEnhance.Contrast(source.crop(box).transpose(Image.Transpose.ROTATE_90)).enhance(1.20)
        x=111+n*350
        draw.rounded_rectangle((x,419,x+323,759),22,fill="#e1e6e2")
        tile(canvas,asset,(x+11,430,301,318),15)
    draw.rounded_rectangle((74,857,1526,1503),34,fill="#ffffff")
    write(canvas,"ACRYLIC",(113,908),45,ink,bold=True)
    sections=[("Smooth drop","drop short"),("Twist","twist long"),("Icicle branch","branch long")]
    for j,(label,group) in enumerate(sections):
        x=105+j*481
        tile(canvas,evidence_group(group,False),(x+2,1068,441,281),20)
        write(canvas,label,(x+222,1399),39,ink,"ma",True)
    save4(canvas,"1055-02-materials-style-alternate")

if __name__=="__main__":
    teacher_v4()
    ornament_v4()
    names=["1017-01-alt-main","1055-02-materials-style-alternate"]
    sheet=Image.new("RGB",(1120,601),"#e8edef")
    for i,name in enumerate(names):
        file=V4/(name+".jpg")
        with Image.open(file) as pic:
            assert (pic.size,pic.mode,pic.format)==((1600,1600),"RGB","JPEG")
            if i==0:
                assert all(pic.getpixel(p)==(255,255,255) for p in ((0,0),(1599,0),(0,1599),(1599,1599)))
            sheet.paste(pic.resize((540,540),Image.Resampling.LANCZOS),(i*560+10,49))
        write(sheet,("1017 Alternative Main","1055 Materials & Styles")[i],(i*560+13,10),25,"#19313a",bold=True)
        print(file.name,sha256(file.read_bytes()).hexdigest())
    sheet.save(V4/"v4-preview.jpg",quality=93)
