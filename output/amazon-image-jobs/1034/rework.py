from pathlib import Path
from PIL import Image, ImageOps, ImageDraw, ImageFont, ImageChops
import shutil,sys
root=Path(__file__).parent
src=(root/'series.py').read_text(encoding='utf8')
exec(src[:src.index("out=root/")]+src[src.index("ink='#"):src.index("new();head('01'")])
work=root/'逐图返工';work.mkdir(exist_ok=True);out=work
inputs=work/'输入';inputs.mkdir(exist_ok=True)
def get(p):
    q=inputs/(p+'-retouch.jpg')
    return q if q.exists() else next(assets.glob('*1034-redo-'+p+'.*'))
def filled():
    # A detail of the open box. All visible gift components originate in the photographic masks.
    b=ImageOps.contain(box,(840,760),Image.Resampling.LANCZOS)
    tile=Image.new('RGBA',b.size);tile.alpha_composite(b)
    def nest(a,px,py,w,h):
        t=ImageOps.contain(a,(int(b.width*w),int(b.height*h)),Image.Resampling.LANCZOS)
        tile.alpha_composite(t,(int(b.width*px),int(b.height*py)))
    nest(pouch,.20,.38,.63,.32);nest(cup,.53,.47,.24,.39);nest(card,.25,.65,.21,.17)
    front=b.crop((0,int(b.height*.84),b.width,b.height));tile.alpha_composite(front,(0,int(b.height*.84)))
    return tile
def seed(n,x):
    plate=Image.new('RGB',(1200,1200),'#f4f0ea')
    for a,X,Y,W,H in x:
        b=ImageOps.contain(a,(W,H),Image.Resampling.LANCZOS);plate.paste(b,(X,Y),b)
    plate.save(inputs/(n+'.jpg'),quality=98)
if sys.argv[-1]=='prep':
    seed('carry',[(tilted,430,345,515,720)])
    seed('pack',[(pouch,220,510,795,520)])
    seed('gift',[(box,415,480,375,335)])
    seed('drink',[(cup,595,285,405,735)])
    seed('wear',[(ear,147,447,85,134),(brace,474,502,230,200),(key,886,410,157,267)])
    sys.exit()
old=root/'Banana平铺版套图'
def retouch():
    rawphotos=sorted(Path('D:/黑伞美工知识库/1034/实拍').iterdir())
    def plate(n):return np.array(Image.open(next(assets.glob('*1034-redo-'+n+'.*'))).convert('RGB').resize((1600,1600)))
    def pts(v):return np.asarray(v,np.float32)*1600/600
    def region(v):
        m=np.zeros((1600,1600),np.uint8);cv2.fillPoly(m,[np.int32(pts(v))],255);return m
    def texture(im,i,srcq,dest,area):
        raw=np.array(Image.open(rawphotos[i]).convert('RGB').resize((900,1200)));H=cv2.getPerspectiveTransform(np.float32(srcq)*3,pts(dest))
        layer=cv2.warpPerspective(raw,H,(1600,1600));m=cv2.GaussianBlur(region(area),(7,7),1.5)/255
        layer=np.uint8(np.clip(layer.astype(float)*1.10,0,255));return np.uint8(im*(1-m[:,:,None])+layer*m[:,:,None])
    def write(n,im):Image.fromarray(im).save(inputs/(n+'-retouch.jpg'),quality=97)
    a=plate('carry');poly=[(191,220),(235,222),(241,247),(264,275),(317,287),(366,298),(356,469),(165,454)]
    a=texture(a,6,[(45,66),(233,124),(219,348),(20,375)],[(189,217),(374,235),(358,469),(164,454)],poly);write('carry',a)
    a=plate('pack');poly=[(154,277),(220,278),(285,279),(331,276),(392,267),(471,254),(471,472),(177,504),(152,328)]
    a=texture(a,4,[(62,126),(208,124),(231,306),(39,312)],[(151,278),(475,254),(472,474),(176,505)],poly);write('pack',a)
    a=plate('gift');poly=[(305,357),(311,349),(328,345),(344,337),(361,339),(365,344),(377,342),(390,349),(391,361),(372,371),(345,377),(310,370)]
    a=texture(a,4,[(65,128),(202,127),(224,300),(42,305)],[(310,352),(386,342),(392,365),(311,376)],poly);write('gift',a)
    a=plate('wear')
    for poly in [[(319,293),(339,296),(347,323),(333,331),(318,318)],[(488,247),(520,241),(525,270),(514,300),(531,310),(532,332),(552,351),(553,400),(534,440),(488,448),(459,435),(454,355),(469,339),(480,333),(476,315),(489,299)]]:
        a=cv2.inpaint(a,region(poly),9,cv2.INPAINT_TELEA)
    def implant(layer,x,y,w,h):
        nonlocal a
        q=Image.fromarray(a);t=ImageOps.contain(layer,(round(w*1600/600),round(h*1600/600)),Image.Resampling.LANCZOS);q.paste(t,(round(x*1600/600),round(y*1600/600)),t);a=np.array(q)
    a=cv2.inpaint(a,region([(250,335),(264,324),(294,302),(315,282),(331,253),(342,244),(355,246),(356,262),(341,282),(322,306),(289,333),(272,356),(257,358)]),11,cv2.INPAINT_TELEA)
    beads=brace.resize((360,300),Image.Resampling.LANCZOS)
    seq=[((36,83,71,127),259,342),((35,125,58,147),267,336),((45,141,86,185),274,330),((77,172,101,199),282,324),((95,178,142,225),290,318),((138,198,160,226),299,310),((165,197,189,224),307,303),((181,183,226,231),315,295),((224,183,250,209),322,286),((237,147,280,191),328,278),((265,128,288,151),333,268),((256,94,298,135),339,258)]
    for (l,t,r,b),cx,cy in seq:
        small=(r-l)<28;sz=8 if small else 16;implant(beads.crop((l,t,r,b)),cx-sz/2,cy-sz/2,sz,sz)
    implant(beads.crop((148,226,203,300)),301,305,21,29);implant(key,455,244,100,202);write('wear',a)
retouch()
for p in ['01-ST.jpg','02-CCT.jpg']:shutil.copyfile(old/p,out/p)
new();photo(old/'02-CCT.jpg',(0,0,1600,1600))
d.rectangle((0,0,1600,250),fill='#ca8096')
txt(77,48,'SIZE GUIDE   /   MEASUREMENTS IN CM AND IN',32,'segoeuib','white')
txt(68,105,'8Pcs Axolotl Gifts Set',93,'georgiab','white')
mini=key.crop((0,int(key.height*.37),key.width,key.height));obj(mini,1320,20,165,205,-8)
for y in [320,620,920,1220]:
    for x in [4,1560]:obj(mini,x,y,36,44)
save('02-CCT')
def frame(p,xy):photo(p,xy)
def cap(x,y,s):txt(x,y,s,36,'segoeuib',berry)
new();photo(get('drink'),(0,0,1600,1600))
d.rounded_rectangle((48,72,628,1088),36,fill='#fff8f3');txt(90,146,'THE DRINKWARE EDIT',31,'segoeuib',berry)
txt(82,258,'Axolotl',92,'georgia');txt(82,368,'Tumbler',92,'georgia')
for i,s in enumerate(['12 oz tumbler','304 stainless steel','Keep hot','Keep cold']):
    yy=585+i*110;d.line((90,yy-19,590,yy-19),fill='#d8b5bf',width=2);txt(156,yy,s,39)
    xx=96; col=berry
    if i==0:d.line([(xx,yy+2),(xx+7,yy+42),(xx+34,yy+42),(xx+40,yy+2),(xx,yy+2)],fill=col,width=4)
    if i==1:d.line([(xx+19,yy),(xx+39,yy+7),(xx+35,yy+29),(xx+19,yy+43),(xx+3,yy+29),(xx,yy+7),(xx+19,yy)],fill=col,width=4)
    if i==2:
        for k in [0,13,26]:d.line([(xx+k,yy+40),(xx+k+5,yy+27),(xx+k,yy+15),(xx+k+5,yy+2)],fill=col,width=3)
    if i==3:
        for dx,dy in [(0,20),(18,10),(18,-10)]:d.line((xx+20-dx,yy+21-dy,xx+20+dx,yy+21+dy),fill=col,width=4)
save('03-XJT')
new('#f8dfe7');d.polygon([(510,1600),(1600,370),(1600,1600)],fill='#dbeef4');head('THE MATCHING SET','Made to match')
obj(tilted,80,325,770,990,-8);obj(box,170,256,445,270);obj(pouch,805,825,680,400,3);obj(cup,880,270,315,526);obj(key,1260,380,185,315);obj(brace,115,1300,268,225);obj(rotate_trim(neck,69),505,1295,660,225);obj(ear,1250,1250,90,170);obj(ear,1365,1250,90,170)
save('04-Scene1')
new();bg('*1034-backplate-1.*')
obj(filled(),85,30,560,475);obj(brace,680,120,345,270);obj(key,1255,50,205,345);obj(rotate_trim(neck,65),590,397,525,170);obj(ear,1150,385,98,143);obj(ear,1295,385,98,143)
txt(70,605,'Axolotl Gifts Set',93,'georgia')
# Separate photographic crops from the three-panel use plate.
use=Image.open(get('wear'));W,H=use.size
for i,s in enumerate(['Wear the earrings','Bracelet & card','Clip on the charm']):
    panel=use.crop((round(i*W/3),0,round((i+1)*W/3),H));panel=ImageOps.fit(panel,(486,645))
    x=48+510*i
    if i==1:
        d.rounded_rectangle((x,775,x+486,1420),18,fill='#f6e7e7')
        obj(card,x+68,815,352,295,-6);obj(brace,x+55,1052,377,328)
    else:im.paste(panel,(x,775))
    cap(x,1470,s)
save('05-Scene2')
new();head('THE BAG EDIT','Carry it your way')
photo(get('carry'),(50,300,794,1180));photo(get('pack'),(867,840,685,640))
d.rounded_rectangle((867,300,1552,812),26,fill='#f3e6e6');obj(tilted,942,365,380,426);obj(pouch,1000,316,425,174)
cap(66,1510,'On the shoulder');cap(887,1510,'Inside the pouch');save('06-Scene3')
new('#c27089');photo(get('gift'),(0,219,1600,1381));txt(64,60,'Ideal Axolotl Gifts',96,'georgia','white')
circle=Image.new('RGB',(500,500),'#fff8f3')
for a,x,y,w,h in [(tilted,193,76,161,214),(filled(),64,105,187,185),(brace,80,293,103,88),(key,340,130,82,139),(rotate_trim(neck,65),130,350,220,70),(ear,320,283,38,75),(ear,372,283,38,75)]:
    t=ImageOps.contain(a,(w,h));circle.paste(t,(x,y),t)
mask=Image.new('L',circle.size);ImageDraw.Draw(mask).ellipse((0,0,499,499),fill=255);im.paste(circle,(1070,1070),mask)
save('07-Scene4')
sheet=Image.new('RGB',(1200,600),'#f5edef')
for i,p in enumerate(sorted(work.glob('*.jpg'))):
    a=Image.open(p);a.thumbnail((296,296));sheet.paste(a,(300*(i%4),300*(i//4)))
sheet.save(root/'1034-逐图返工总览.jpg',quality=95)
