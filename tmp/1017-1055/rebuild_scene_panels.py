from make import *
from shutil import copyfile
base=ROOT/"output/amazon-image-jobs/1055-整套与A加"
out=ROOT/"output/amazon-image-jobs/1055-整套返工-实拍分区版"
ls=out/"套图"; ap=out/"A+"
for d in [ls,ap]:d.mkdir(parents=True,exist_ok=True)
for folder,target,prefixes in [('套图',ls,('01','02')),('A+',ap,('A+02','A+03'))]:
    for f in (base/folder).glob('*.jpg'):
        if f.name.startswith(prefixes):copyfile(f,target/f.name)
hero=Image.open(next(ls.glob('01*.jpg'))).convert('RGB')
green='#173c35';cream='#faf8f2';ink='#17332c'
def canvas(w=1600,h=1600):return Image.new('RGB',(w,h),cream)
def txt(a,s,x,y,z,c=ink,b=False):write(a,s,(x,y),z,c,bold=b)
def fit(a,im,box):
    x,y,w,h=box;a.paste(ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS),(x,y))
def contain(a,im,box):
    x,y,w,h=box
    t=ImageOps.contain(im,(w,h),Image.Resampling.LANCZOS)
    ImageDraw.Draw(a).rectangle((x,y,x+w-1,y+h-1),fill='white')
    a.paste(t,(x+(w-t.width)//2,y+(h-t.height)//2))
def hdr(a,num,title):
    txt(a,'WINTER ORNAMENTS    /    '+num,64,42,28,green,True);txt(a,title,60,99,82,ink,True)
def save(a,d,n):a.save(d/(n+'.jpg'),quality=97,subsampling=0)
gl=hero.crop((0,32,1600,650)); ic=hero.crop((0,682,1600,1336))
# Unmasked macro photographs: no reconstruction, no source stand in eye close-up.
glass=[crop(1055,7,(47,88,99,145)),crop(1055,9,(50,82,112,137)),crop(1055,12,(46,77,113,129))]
ac=[crop(1055,1,(56,136,96,182)),crop(1055,4,(58,50,84,95)),crop(1055,5,(57,59,96,110))]
for n,title,strip,macros,labels,name in [
 ('03','Glass, up close',gl,glass,['Spiral ridges','Fluted glass','Crackle texture'],'03-玻璃球细节图（CCT）'),
 ('04','Icicles, up close',ic,ac,['Rounded drop','Twisted edge','Branch detail'],'04-冰柱细节图（XJT）')]:
    a=canvas();hdr(a,n,title);contain(a,strip,(64,235,1472,625))
    for i,(im,caption) in enumerate(zip(macros,labels)):
        x=64+i*497;fit(a,im,(x,917,478,475));txt(a,caption,x,1420,39,ink,True)
    save(a,ls,name)
tree=tree_only();person=backdrop(1055,1);stairs=backdrop(1055,2);room=backdrop(1055,3)
for n,bg,title,detail,caption,name in [
 ('05',tree,'A tree after dark',gl,'Four glass styles in two sizes','05-场景图1（圣诞树夜景示意）'),
 ('06',person,'Decorating the tree',ic,'Mix short and long icicles','06-场景图2（人物装饰示意）')]:
    a=canvas();hdr(a,n,title);fit(a,bg,(64,229,1472,682))
    txt(a,'STYLING INSPIRATION',68,932,25,green,True);txt(a,caption,65,1003,55,ink,True)
    contain(a,detail,(64,1096,1472,440));save(a,ls,name)
a=canvas();hdr(a,'07','Places to decorate')
places=[(tree,'Christmas tree'),(stairs,'Stair garland'),(room.crop((0,620,820,1600)),'Tabletop greenery'),(room.crop((780,0,1600,880)),'Chandelier')]
for k,(im,s) in enumerate(places):
    x=64+(k%2)*748;y=237+(k//2)*477;fit(a,im,(x,y,723,374));txt(a,s,x,y+382,40,ink,True)
contain(a,gl,(64,1210,1472,324));save(a,ls,'07-场景图3（四处悬挂示意）')
for n,bg,title,sub,strip,name in [
 ('01',tree,'Winter in glass','Spiral ridges and crackle textures',gl,'A+01-节日氛围横幅'),
 ('05',person,'Dress the tree','Pair short and long icicles.',ic,'A+05-装饰搭配')]:
    a=canvas(970,600);fit(a,bg,(0,0,440,600));txt(a,'ORNAMENT COLLECTION   /   '+n,465,40,16,green,True)
    txt(a,title,462,126,49,ink,True);txt(a,sub,465,207,23)
    contain(a,strip,(460,280,490,266));save(a,ap,name)
a=canvas(970,600);txt(a,'ORNAMENT COLLECTION   /   04',31,29,16,green,True);txt(a,'Beyond the tree',29,63,46,ink,True)
for i,(im,caption) in enumerate(places[1:]):
    x=25+i*313;fit(a,im,(x,137,297,236));txt(a,caption,x,390,23,ink,True)
contain(a,gl,(25,445,920,138));save(a,ap,'A+04-多处悬挂灵感')
files=sorted(ls.glob('*.jpg'))+sorted(ap.glob('*.jpg'));assert len(files)==12
a=canvas(1200,957)
for i,p in enumerate(files):
    im=Image.open(p);assert im.size==((1600,1600) if i<7 else (970,600))
    x=i%4*300;y=i//4*319
    contain(a,im,(x+5,y+5,290,271));txt(a,p.name.split('-')[0],x+14,y+277,24,ink,True)
save(a,out,'1055-返工总览')
