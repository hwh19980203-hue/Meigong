from make import *

for project,items in [(1017,{**CUPS,**BAGS,5:KEY,6:CARD,12:BRUSH}),(1055,{**ICICLES,**BALLS})]:
    canvas=Image.new("RGB",(1280,((len(items)+7)//8)*244),"#ffffff")
    d=ImageDraw.Draw(canvas)
    for k,(index, points) in enumerate(sorted(items.items())):
        x,y=k%8*160,k//8*244
        src=photo(project,index)
        src=src.resize((160,round(src.height*160/src.width)))
        d2=ImageDraw.Draw(src)
        d2.line(points+[points[0]], fill="#ff165e",width=1)
        for px in range(20,160,20):
            for py in range(20,src.height,20):
                d2.point((px,py),fill="lime")
        canvas.paste(src,(x,y))
        d.text((x+10,y+218),str(index),fill="black")
    canvas.save(BASE / f"{project}-masks.png")
