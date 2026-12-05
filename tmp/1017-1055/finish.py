from rework import *

V3 = ROOT / "output/amazon-image-jobs/1017-1055-v3"
V3.mkdir(parents=True, exist_ok=True)

def save_v3(image,name,person=False):
    metadata={}
    if person:
        metadata["xmp"]=b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description rdf:about="" xmlns:dc="http://purl.org/dc/elements/1.1/"><dc:subject><rdf:Bag><rdf:li>contains-synthetic-performer</rdf:li></rdf:Bag></dc:subject></rdf:Description></rdf:RDF></x:xmpmeta>'
    image.save(V3/(name+".jpg"),quality=98,subsampling=0,**metadata)

def white_cup(index):
    piece=cup(index)
    source=photo(1017,index)
    scale=source.width/160
    top=min(round(y*scale) for _,y in CLEAN_CUPS[index])
    ys=(np.arange(piece.height)[:,None]+top)/scale
    data=np.array(piece,dtype=np.float32)
    rgb=data[:,:,:3]
    gray=rgb.mean(2)
    blurry=np.array(Image.fromarray(np.uint8(gray)).filter(ImageFilter.GaussianBlur(1.8*scale)),dtype=np.float32)
    # Raise low-frequency neutral reflections, protecting fine dark ink.
    no_color=1-smoothstep(10,63,rgb.max(2)-rgb.min(2))
    no_ink=1-smoothstep(5,28,blurry-gray)
    a,b=(58,96) if index==4 else (77,104)
    zone=smoothstep(a,a+5,ys)*(1-smoothstep(b-8,b,ys))
    adjustment=np.clip(211-blurry,0,100)*.90*no_color*no_ink*zone
    rgb+=adjustment[:,:,None]
    return Image.fromarray(np.uint8(np.clip(data,0,255)))

def teacher_finish():
    cups=[white_cup(i) for i in range(1,5)]
    bags=[cut(1017,i,BAGS[i]) for i in (10,7,8,9)]
    key,card=[cut(1017,i,p) for i,p in ((5,KEY),(6,CARD))]
    brush_outline=[(31,165),(34,160),(38,159),(42,160),(44,156),(88,80),(117,33),(123,30),(127,31),(130,34),(128,40),(123,46),(116,55),(46,161),(42,165),(39,170),(34,172),(31,170)]
    brush=cut(1017,12,brush_outline)
    alpha=brush.getchannel("A")
    brush_source=photo(1017,12)
    scale=brush_source.width/160
    hole=(34,162,39,168)
    ImageDraw.Draw(alpha).ellipse(tuple(round((v-origin)*scale) for v,origin in zip(hole,(31,30,31,30))),fill=0)
    brush.putalpha(alpha)
    canvas=rgb_canvas("white")
    for k,(cup_asset,bag) in enumerate(zip(cups,bags)):
        x=266+k*355
        fitted_paste(canvas,cup_asset,x,787,310,720)
        fitted_paste(canvas,bag,x,1057,320,218)
        fitted_paste(canvas,card,x-42,1290,181,206)
        fitted_paste(canvas,key,x+102,1273,116,134)
        fitted_paste(canvas,brush.rotate(-29,resample=Image.Resampling.BICUBIC,expand=True),x,1446,215,121)
    save_v3(canvas,"1017-01-white-main")

    # Every detail uses an actual source photograph. Keep the documented dimensions;
    # do not imply a feature has been photographed when its evidence is absent.
    canvas=rgb_canvas("#eef6f6")
    ink="#173d53"
    header(canvas,"16 OZ Glass Cups","4 designs, 1 of each")
    for n,asset in enumerate(cups):
        fitted_paste(canvas,asset,250+365*n,836,276,622)
    write(canvas,"Height 15 cm / 5.91 in     |     Mouth diameter 7 cm / 2.76 in",(800,885),47,ink,"ma",True)
    details=(("Bamboo Lids",crop(1017,4,(45,38,108,69))),
             ("French Print",crop(1017,2,(55,103,102,153))),
             ("Glass Straws",crop(1017,1,(70,24,106,68))),
             ("Cleaning Brush",crop(1017,12,(25,21,137,179))))
    for i,(caption,asset) in enumerate(details):
        x=77+365*i
        ImageDraw.Draw(canvas).rounded_rectangle((x,1025,x+349,1445),24,fill="#ffffff")
        if i==3:
            place(canvas,asset,(x+12,1033,325,304))
        else:
            tile(canvas,asset,(x+8,1033,333,304),19)
        write(canvas,caption,(x+175,1374),34,ink,"ma",True)
    save_v3(canvas,"1017-03-dimensions-photo-supported")

    canvas=rgb_canvas("#f4f8f6")
    header(canvas,"Keychains & Greeting Cards","4 keychains and 4 French-language cards")
    fitted_paste(canvas,key,414,876,527,510)
    fitted_paste(canvas,card,1173,876,571,490)
    for x,caption,dimensions in [(411,"4 Keychains","6 × 3 cm  /  2.36 × 1.18 in"),(1172,"4 Cards","10 × 15 cm  /  3.94 × 5.91 in")]:
        write(canvas,caption,(x,892),51,ink,"ma",True)
        write(canvas,dimensions,(x,958),37,ink,"ma")
    for i,(title,asset) in enumerate((("Thank-You Message",crop(1017,13,(3,88,148,194))),
            ("Apple Charm",crop(1017,14,(36,70,123,153))),
            ("French Card Front",crop(1017,6,(24,53,145,146))))):
        x=76+i*490
        tile(canvas,asset,(x,1068,466,330),27)
        write(canvas,title,(x+233,1433),36,ink,"ma",True)
    save_v3(canvas,"1017-05-keychains-cards-photo-supported")

    product_scene=backdrop(1017,0)
    portrait_scene=backdrop(1017,2)
    workspace_scene=backdrop(1017,3)
    canvas=rgb_canvas("#eef7fa")
    write(canvas,"PERFECT GIFT FOR TEACHERS",(86,61),74,ink,bold=True)
    # Keep the complete recognizable gift grouping dominant and omit the unrelated box.
    hero=ImageOps.fit(product_scene,(1448,814),centering=(.5,1)).resize((1600,900))
    fitted_paste(hero,cups[3],420,794,306,630,True)
    fitted_paste(hero,bags[3],925,788,430,294,True)
    fitted_paste(hero,card,1257,810,220,156,True)
    fitted_paste(hero,key,1415,797,108,108)
    tile(canvas,hero,(76,186,1448,814),27)
    tile(canvas,portrait_scene,(76,1022,711,502),25,(.5,.16))
    tile(canvas,workspace_scene,(812,1022,712,502),25,(.5,.24))
    save_v3(canvas,"1017-06-teacher-gift-no-prop-box",True)

def hook(canvas,asset,anchor,dx,drop,height,width=None):
    max_width=width or height
    piece=ImageOps.contain(asset,(max_width,height),Image.Resampling.LANCZOS)
    top_alpha=np.asarray(piece.getchannel("A"))[:max(6,piece.height//9)]
    weights=top_alpha.sum(axis=0)
    center=int(np.average(np.arange(piece.width),weights=weights)) if weights.sum() else piece.width//2
    px=anchor[0]+dx-center
    py=anchor[1]+drop
    hanging=Image.new("RGBA",canvas.size)
    draw=ImageDraw.Draw(hanging)
    draw.line((anchor,(px+center,py+3)),fill=(226,220,200,170),width=2)
    canvas.paste(hanging,(0,0),hanging)
    canvas.paste(piece,(px,py),piece)

def ornament_finish():
    balls={i:cut(1055,i,BALLS[i],True) for i in (7,11,12,13,14)}
    ice={i:cut(1055,i,ICICLES[i],True) for i in (1,2,4,5)}
    model=backdrop(1055,1)
    for asset,anchor,dx,drop,height in [
        (balls[7],(353,325),-1,45,192),
        (ice[4],(455,466),1,35,226),
        (balls[13],(207,723),0,34,179),
        (balls[14],(316,1120),0,62,181),
        (balls[11],(444,795),0,26,137),
        (ice[1],(131,1022),3,42,203)]:
        hook(model,asset,anchor,dx,drop,height)
    save_v3(model,"1055-06-hanging-tree-scene",True)

    tree=tree_only()
    stairs=backdrop(1055,2)
    dining=backdrop(1055,3)
    twig=ImageOps.fit(dining.crop((0,0,985,1600)),(1600,1600),centering=(.5,.57))
    chandelier=ImageOps.fit(dining.crop((890,0,1600,1600)),(1600,1600),centering=(.5,.18))
    arrangements=[
        (tree,[(balls[7],(420,290),52,312),(balls[12],(1000,631),52,322),(ice[2],(671,548),36,341)]),
        (stairs,[(balls[11],(443,447),54,259),(balls[13],(1146,795),75,278),(ice[4],(826,688),50,264)]),
        (twig,[(balls[14],(361,552),45,271),(ice[1],(735,639),41,282),(balls[13],(1070,706),45,193)]),
        (chandelier,[(balls[11],(644,865),43,238),(ice[4],(1015,954),47,216),(balls[7],(1280,900),48,220)]),
    ]
    canvas=rgb_canvas("#f7f1e8")
    for i,(scene,placements) in enumerate(arrangements):
        for asset,anchor,drop,height in placements:
            hook(scene,asset,anchor,0,drop,height)
        tile(canvas,scene,(18+i%2*791,18+i//2*791,773,773),15)
    save_v3(canvas,"1055-07-four-hanging-settings")

if __name__=="__main__":
    teacher_finish()
    ornament_finish()
