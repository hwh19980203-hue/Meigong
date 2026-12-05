from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps
root=Path(__file__).parent
exec((root/'rework.py').read_text(encoding='utf8').split('if sys.argv')[0])
out=root/'尺寸确认版';out.mkdir(exist_ok=True)
new('#fff9f6');d.rectangle((0,0,1600,205),fill='#ad5e79')
txt(59,29,'SIZE GUIDE    /    MEASUREMENTS IN CM & IN',32,'segoeuib','white')
txt(53,82,'8-Piece Axolotl Gift Set',88,'georgiab','white')
def tile(i,n):
    x=44+(i%4)*380;y=250+(i//4)*635
    d.rounded_rectangle((x,y,x+367,y+602),26,fill='white',outline='#ead5d8',width=2)
    txt(x+17,y+24,n,39,'segoeuib',ink)
    return x,y
def measure(a,b):
    x,y=a;u,v=b;d.line((x,y,u,v),fill=berry,width=3)
    for xx,yy in [a,b]:
        if x==u:d.line((xx-7,yy,xx+7,yy),fill=berry,width=3)
        else:d.line((xx,yy-7,xx,yy+7),fill=berry,width=3)
def p(a,x,y,w,h):
    b=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS);X=x+(w-b.width)//2;Y=y+(h-b.height)//2;im.paste(b,(X,Y),b);return X,Y,X+b.width,Y+b.height
def label(x,y,what,cm,inch):
    txt(x+20,y+402,what,30,'segoeuib',berry);txt(x+20,y+460,cm,34,'segoeuib');txt(x+20,y+524,inch,30)
for i,(name,a,what,cm,inch) in enumerate([
    ('Gift box',box,'Closed box · L × W × H','21 × 16 × 10 cm','8.27 × 6.30 × 3.94 in'),
    ('Makeup bag',pouch,'Bag · W × H','23 × 15 cm','9.06 × 5.91 in'),
    ('Canvas tote',tilted,'Bag body · W × H','35 × 40 cm','13.78 × 15.75 in'),
    ('12 oz tumbler',cup,'Cup body · H × W','12 × 8.5 cm','4.72 × 3.35 in'),
    ('Keychain',key,'With clasp · H × W','12 × 5.5 cm','4.72 × 2.17 in'),
    ('Necklace',neck,'Heart pendant · W × H','2.5 × 2.5 cm','0.98 × 0.98 in'),
    ('Drop earrings',ear,'One earring · H × W','4 × 2.5 cm','1.57 × 0.98 in'),
]):
    x,y=tile(i,name)
    if i==5:
        p(a,x+15,y+94,157,272);a=a.crop((0,int(a.height*.842),a.width,a.height));a=a.crop(a.getbbox());l,t,r,b=p(a,x+166,y+145,140,156)
    elif i==6:
        p(a,x+50,y+90,92,283);l,t,r,b=p(a,x+185,y+90,105,283)
    else:l,t,r,b=p(a,x+32,y+82,282,287)
    if i in (1,3,4,5,6):
        if i==3:l+=int((r-l)*.105)
        measure((l,b+9),(r,b+9));measure((r+10,t if i!=3 else t+int((b-t)*.34)),(r+10,b))
    label(x,y,what,cm,inch)
x,y=tile(7,'Bracelet')
p(brace,x+23,y+88,180,185);p(card,x+234,y+100,106,107)
a=brace.crop((int(brace.width*.385),int(brace.height*.765),int(brace.width*.59),brace.height))
zoom=ImageOps.fit(Image.open(root/'1034-brace.jpg').crop((167,222,266,321)),(85,85))
mask=Image.new('L',(85,85));ImageDraw.Draw(mask).ellipse((0,0,84,84),fill=255)
im.paste(zoom,(x+11,y+299),mask);d.ellipse((x+11,y+299,x+96,y+384),outline='#b9778e',width=2)
d.line((x+116,y+266,x+64,y+299),fill=berry,width=3)
txt(x+100,y+295,'Charm diameter',27,'segoeuib',berry);txt(x+100,y+339,'2.5 cm / 0.98 in',29,'segoeuib')
txt(x+20,y+412,'Charm thickness',27,'segoeuib',berry);txt(x+20,y+451,'1 cm / 0.39 in',31,'segoeuib')
txt(x+20,y+517,'Backing card · square',25,'segoeuib',berry);txt(x+20,y+554,'7.5 cm / 2.95 in per side',25)
txt(60,1543,'Approximate measurements. Product photos are not shown to a common scale.',27,'segoeui',berry)
save('02-CCT-尺寸确认版')
im.resize((850,850),Image.Resampling.LANCZOS).save(out/'02-预览.jpg',quality=93)
