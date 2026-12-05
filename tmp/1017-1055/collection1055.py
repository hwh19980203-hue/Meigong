from make import *
from shutil import copyfile
from hashlib import sha256
out=ROOT/"output/amazon-image-jobs/1055-整套与A加"
listing=out/"套图"; ap=out/"A+"
for folder in (listing,ap):folder.mkdir(parents=True,exist_ok=True)
black="#193831"; gold="#e8c88e"; paper="#faf7ef"; teal="#365d52"
def label(im,s,x,y,pt,col,b=False):
    write(im,s,(x,y),pt,col,bold=b)
def rect(im,x,y,w,h,col):ImageDraw.Draw(im).rectangle((x,y,x+w-1,y+h-1),fill=col)
def fit(im,src,box):
    x,y,w,h=box
    im.paste(ImageOps.fit(src,(w,h),method=Image.Resampling.LANCZOS),(x,y))
def contain(im,src,box):
    x,y,w,h=box
    obj=ImageOps.contain(src,(w,h),Image.Resampling.LANCZOS)
    im.paste(obj,(x+(w-obj.width)//2,y+(h-obj.height)//2))
def save(im,folder,name):im.convert("RGB").save(folder/(name+".jpg"),quality=97,subsampling=0)
def openim(p):return Image.open(p).convert("RGB")
hero=ROOT/"output/amazon-image-jobs/1055-首图重做/01-首图（ST）-实拍锁定版.jpg"
copyfile(hero,listing/"01-首图（ST）.jpg")
h=openim(hero)
src=Path("D:/黑伞美工交付/1055-透明圣诞挂件/已准出附图")
for p in sorted(src.glob("*.jpg")):
    if p.name[:2] in ("03","04","05","06","07"):copyfile(p,listing/p.name)
def ls(n):return openim(next(listing.glob(n+"-*")))
def bg(w=970,h=600,c=paper):return Image.new("RGB",(w,h),c)
a=bg(1600,1600,"white");rect(a,0,0,1600,192,black)
label(a,"Inside the ornament set",65,46,78,"white",True)
def band(im,y,title,sub):
    rect(im,0,y,1600,91,paper);label(im,title,65,y+19,43,black,True)
    label(im,sub,685,y+26,31,teal)
band(a,192,"8 glass ornaments","Four styles, each in two sizes")
contain(a,h.crop((0,35,1600,650)),(40,293,1520,443))
band(a,744,"18 acrylic icicles","Three styles in short and long sets of three")
contain(a,h.crop((0,686,1600,1330)),(42,838,1516,536))
rect(a,52,1384,1496,2,"#c5cfc9");label(a,"1 bundle of silver hanging cord",74,1450,47,black,True)
contain(a,h.crop((600,1360,1000,1565)),(1060,1390,440,176))
save(a,listing,"02-数量尺寸图（数量与相对大小）")

def num(im,k,light=False):
    label(im,"ORNAMENT COLLECTION   /   "+k,36,30,16,gold if light else teal,True)
a=bg(c=black);fit(a,ls("05"),(450,0,520,600));num(a,"01",True)
for j,s in enumerate(("A little light","on every","branch.")):label(a,s,35,135+j*65,57,"white",True)
label(a,"Glass ornaments & acrylic icicles",36,439,23,gold);save(a,ap,"A+01-节日氛围横幅")
a=bg(c="white");rect(a,0,0,970,143,black);num(a,"02",True);label(a,"Four shapes in glass",35,63,47,"white",True)
contain(a,h.crop((0,38,1600,646)),(12,154,946,385))
label(a,"Look for the spiral ridges, tapered necks and fine crackle patterns.",36,548,24,teal)
save(a,ap,"A+02-玻璃款式与纹理")
a=bg(c=paper);num(a,"03");label(a,"Three icicle silhouettes",35,63,45,black,True)
for k,(name,l,r) in enumerate((("Smooth drop",8,515),("Twisted",520,1035),("Branch",1040,1597))):
    x=25+k*313;rect(a,x,145,296,413,"white")
    contain(a,h.crop((l,697,r,1332)),(x+10,155,276,330))
    label(a,name,x+20,502,28,black,True)
save(a,ap,"A+03-三种冰柱细节")
a=bg(c=black);num(a,"04",True);label(a,"Beyond the tree",35,62,47,"white",True)
scene=ls("07")
for i,(x,y,title) in enumerate(((800,0,"Stair garland"),(0,800,"Tabletop tree"),(800,800,"Chandelier"))):
    fit(a,scene.crop((x+12,y+12,x+788,y+788)),(23+i*315,155,294,328))
    label(a,title,25+i*315,509,27,"white",True)
save(a,ap,"A+04-多处悬挂灵感")
a=bg(c=paper);fit(a,ls("06"),(0,0,455,600));rect(a,455,0,515,600,paper)
label(a,"ORNAMENT COLLECTION   /   05",486,35,16,teal,True)
label(a,"Trim the tree",486,133,48,black,True)
for i,s in enumerate(("Loop the silver cord through","the hanging eye. Stagger short","and long icicles among the","glass ornaments.")):label(a,s,487,224+i*39,26,black)
contain(a,h.crop((610,1360,990,1562)),(504,416,347,145))
save(a,ap,"A+05-挂绳与装饰搭配")
files=sorted(listing.glob("*.jpg"))+sorted(ap.glob("*.jpg"))
assert len(files)==12
b=bg(1200,950); 
for i,p in enumerate(files):
    im=openim(p);assert im.size==((1600,1600) if i<7 else (970,600))
    x=(i%4)*300;y=(i//4)*315
    contain(b,im,(x+7,y+8,286,268));label(b,("Listing %02d"%(i+1) if i<7 else "A+ %02d"%(i-6)),x+12,y+279,20,black,True)
save(b,out,"1055-套图与A加总览")
# Separate proof for the requested numerical size slot; never mix an unverified proof
# into the listing image sequence or an approved archive.
proof=out/"待核尺寸稿";proof.mkdir(exist_ok=True)
t=bg(1600,1600,"white");rect(t,0,0,1600,180,black)
label(t,"Size & quantity guide",65,42,76,"white",True)
label(t,"Glass ornaments",70,215,55,black,True)
contain(t,h.crop((0,35,1600,646)),(45,295,1510,355))
label(t,"Small: 6 × 5 cm  /  2.36 × 1.97 in",65,670,38,teal)
label(t,"Large: 12 × 8 cm  /  4.72 × 3.15 in",805,670,38,teal)
rect(t,65,752,1470,2,"#c5cfc9")
label(t,"Acrylic icicles",70,780,52,black,True)
contain(t,h.crop((0,686,1600,1330)),(55,848,1490,415))
label(t,"Development specifications — confirm style-to-length mapping before use",65,1288,34,teal)
for i,line in enumerate(("Water drops: 10 / 14 cm     •     3.94 / 5.51 in",
                         "Other icicle pairs: 13 / 16 cm and 13 / 23 cm     •     5.12 / 6.30 in and 5.12 / 9.06 in",
                         "Silver hanging cord: 10 m  /  32.8 ft")):
    label(t,line,65,1360+63*i,32,black)
save(t,proof,"02-数量尺寸图（开发标称值-待实测勿上传）")
