import numpy as np
from make import *

V2 = ROOT / "output" / "amazon-image-jobs" / "1017-1055-v2-20261128"
V2.mkdir(parents=True, exist_ok=True)

def save(canvas,name):
    canvas.convert("RGB").save(V2 / (name+".jpg"),quality=98,subsampling=0)

# Re-trace the straw neck and cover edges at source scale. Printed areas
# are protected by a saturation mask during neutral glass normalization.
CLEAN_CUPS={
 1:[(52.2,66),(55.9,62.8),(77.4,60.6),(99.6,29.5),(102.6,30.9),(102,33),(83.5,60.6),(100,62),(105.4,65.2),(105.1,70.4),(103.2,75.8),(104.2,84),(103,173),(99,181),(87,185),(68,185),(57,181),(52.5,172),(51.4,88),(53.5,74)],
 2:[(49.1,65.7),(53.7,62),(77.4,59.8),(101,25.5),(103.4,26.5),(104,28.7),(83.4,59.7),(101.2,60.9),(105.6,64.3),(105.7,70),(103.3,76),(105.7,86),(104.6,173),(101,181),(88,185.5),(69,185.5),(55.5,181),(49.5,174),(48.7,86),(51.7,74)],
 3:[(52.3,67),(56.4,63.6),(79.3,62.5),(101.4,35),(103.5,35.8),(104.3,38.4),(85.3,62.3),(98.8,63.5),(102.4,66.9),(101.6,73.7),(100,77),(102.2,85),(101.7,161),(98,168),(86,172),(68,172.5),(57,168),(53.1,161),(52.1,89),(54.6,76)],
 4:[(45.8,48.5),(51,44.4),(80.8,41.9),(106.7,8.5),(109.5,9),(110,10.8),(85.5,42.4),(100.6,44.2),(106.2,47.4),(106.3,54.1),(103.7,61),(107.4,70),(108.8,156),(104,168),(93,173.6),(63,172.5),(51.5,166),(46.4,159),(45.5,74),(49.4,58.6)]
}

def smoothstep(low,high,x):
    v=np.clip((x-low)/(high-low),0,1)
    return v*v*(3-2*v)

def cup(number):
    piece=cut(1017,number,CLEAN_CUPS[number])
    src=photo(1017,number)
    scale=src.width/160
    top=min(round(p[1]*scale) for p in CLEAN_CUPS[number])
    data=np.array(piece).astype(np.float32)
    y=(np.arange(piece.height)[:,None]+top)/scale
    rim=58 if number==4 else 76
    rgb=data[:,:,:3]
    neutral=1-smoothstep(14,74,rgb.max(2)-rgb.min(2))
    gray=rgb.mean(2)
    low=np.asarray(Image.fromarray(np.uint8(gray)).filter(ImageFilter.GaussianBlur(1.45*scale)),dtype=np.float32)
    dark_ink=smoothstep(8,32,low-gray)
    upper=smoothstep(rim-2,rim+4,y)*(1-smoothstep(92 if number==4 else 98,106 if number==4 else 113,y))
    lift=neutral*upper*(1-smoothstep(89,212,gray))*(1-.93*dark_ink)*.76
    rgb+=((246-rgb)*lift[:,:,None])
    straw_cut=42 if number==4 else 59
    clear_straw=(1-smoothstep(straw_cut-3,straw_cut+1,y))*(1-smoothstep(45,110,gray))*.75
    rgb+=(245-rgb)*clear_straw[:,:,None]
    return Image.fromarray(np.uint8(np.clip(data,0,255)))

def fitted_paste(canvas,asset,cx,baseline,width,height,shadow=False):
    piece=ImageOps.contain(asset,(width,height),Image.Resampling.LANCZOS)
    left=cx-piece.width//2
    top=baseline-piece.height
    if shadow:
        layer=Image.new("RGBA",canvas.size)
        draw=ImageDraw.Draw(layer)
        draw.ellipse((left+piece.width*.14,baseline-10,left+piece.width*.89,baseline+17),fill=(49,37,26,72))
        layer=layer.filter(ImageFilter.GaussianBlur(9))
        canvas.paste(layer,(0,0),layer)
    canvas.paste(piece,(left,top),piece if piece.mode=="RGBA" else None)

def teacher_rework():
    cups=[cup(i) for i in range(1,5)]
    for k,asset in enumerate(cups,1):
        asset.save(V2 / f"1017-cup-master-{k}.png")
    bags=[cut(1017,i,BAGS[i]) for i in (10,7,8,9)]
    key,card,brush=[cut(1017,i,p) for i,p in ((5,KEY),(6,CARD),(12,BRUSH))]
    canvas=rgb_canvas("white")
    for k,(cup_asset,bag) in enumerate(zip(cups,bags)):
        x=267+k*355
        fitted_paste(canvas,cup_asset,x,778,289,699)
        fitted_paste(canvas,bag,x,1045,320,223)
        fitted_paste(canvas,card,x-46,1277,182,200)
        fitted_paste(canvas,key,x+98,1260,125,137)
        fitted_paste(canvas,brush.rotate(-28,resample=Image.Resampling.BICUBIC,expand=True),x,1455,241,145)
    save(canvas,"1017-01-main-v2")
    canvas=backdrop(1017,0)
    if canvas is None:
        canvas=rgb_canvas("#edf6f8")
    draw=ImageDraw.Draw(canvas)
    draw.rectangle((0,0,1600,264),fill="#eff8f9")
    write(canvas,"A Gift for the Teacher",(115,73),86,"#173d53",bold=True)
    write(canvas,"Four French-language glass cup designs",(120,179),44,"#4a6d79")
    for k,asset in enumerate(cups):
        fitted_paste(canvas,asset,266+k*355,1340,291,837,True)
    save(canvas,"1017-02-cup-collection-v2")

# Coordinates come from the single all-quantity photo, scaled to its
# 3669×2752 preview. Each group is extracted once and kept intact.
GROUPS={
    "large glass":(1065,92,1755,2225),
    "small glass":(1732,145,2295,1375),
    "drop short":(2508,270,3129,720),
    "drop long":(2260,726,3115,1140),
    "twist short":(2340,1165,3120,1470),
    "twist long":(1775,1472,3130,1861),
    "branch short":(2310,1870,3110,2230),
    "branch long":(2180,2235,3140,2550),
}

def evidence_group(name,for_white):
    src=photo(1055,"全部数量")
    w,h=src.size
    x0,y0,x1,y1=GROUPS[name]
    patch=src.crop((round(x0*w/3669),round(y0*h/2752),round(x1*w/3669),round(y1*h/2752)))
    if "glass" in name:
        patch=patch.transpose(Image.Transpose.ROTATE_90)
    if not for_white:
        return ImageEnhance.Contrast(patch).enhance(1.14)
    plain=ImageOps.grayscale(patch)
    signal=np.asarray(plain,dtype=np.float32)
    surround=np.asarray(plain.filter(ImageFilter.GaussianBlur(max(12,min(plain.size)*.10))),dtype=np.float32)
    contrast=surround-signal
    tone=np.clip(255-np.maximum(0,contrast-1.2)*(3.1 if "glass" in name else 2.35),42,255)
    yy,xx=np.indices(tone.shape)
    edge=np.minimum(np.minimum(xx,tone.shape[1]-1-xx),np.minimum(yy,tone.shape[0]-1-yy))
    tone=255-(255-tone)*smoothstep(2,22,edge)
    return Image.fromarray(tone.astype(np.uint8)).convert("RGB")

def ornaments_rework():
    c=rgb_canvas("white")
    place(c,evidence_group("large glass",True),(100,75,1400,328))
    place(c,evidence_group("small glass",True),(170,385,1260,264))
    for row,prefix in enumerate(("drop","twist","branch")):
        for col,variant in enumerate(("short","long")):
            place(c,evidence_group(f"{prefix} {variant}",True),(95+col*729,675+row*270,680,245))
    save(c,"1055-01-white-count-review-v2")

    c=rgb_canvas("#edf3f2")
    draw=ImageDraw.Draw(c)
    ink="#15353a"
    write(c,"Ornament Set | Sample Check",(82,73),71,ink,bold=True)
    write(c,"8 glass ornaments and 18 acrylic icicles in the sample photo",(84,175),39,ink)
    cards=[("Glass ornaments","4 larger + 4 smaller","large glass","small glass"),
           ("Smooth drops","4 shorter + 3 longer","drop short","drop long"),
           ("Twisted icicles","3 shorter + 3 longer","twist short","twist long"),
           ("Branch icicles","3 shorter + 2 longer","branch short","branch long")]
    for i,(title,quantity,short,long) in enumerate(cards):
        x=75+i%2*730
        y=277+i//2*495
        draw.rounded_rectangle((x,y,x+706,y+465),28,fill="#ffffff")
        write(c,title,(x+34,y+23),53,ink,bold=True)
        write(c,quantity,(x+37,y+99),36,"#40656b")
        for j,name in enumerate((short,long)):
            asset=evidence_group(name,False)
            place(c,asset,(x+38+j*318,y+172,302,229))
        write(c,"COUNTED FROM PHOTO",(x+37,y+414),23,"#40656b",bold=True)
    draw.rounded_rectangle((76,1280,1525,1507),28,fill="#1b3d40")
    write(c,"Packaging details to verify",(119,1317),51,"#f6f4e9",bold=True)
    write(c,"Design brief: 3 per icicle size and one 10 m / 32.8 ft silver cord.",(120,1393),36,"#f6f4e9")
    write(c,"Confirm measured lengths, variant quantities and the actual cord.",(120,1444),34,"#d6e5e1")
    save(c,"1055-02-evidence-count-v2")

if __name__=="__main__":
    teacher_rework()
    ornaments_rework()
