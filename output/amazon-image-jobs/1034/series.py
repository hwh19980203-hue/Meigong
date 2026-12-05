from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter
import shutil
root=Path(__file__).parent
src=(root/'flatlay.py').read_text(encoding='utf8')
exec(src[:src.index('# The card')])
assets=Path('D:/黑伞美工/raw/assets/generated')
out=root/'Banana平铺版套图'
out.mkdir(exist_ok=True)
main=next(assets.glob('*1034-flatlay-Banana-v2.jpg'))
shutil.copyfile(main,out/'01-ST.jpg')
ink='#442b41'; berry='#964264'; pink='#f6dce5'; cream='#fffbf5'
def txt(x,y,s,size=42,font='segoeui',color=ink):
    d.text((x,y),s,font=ImageFont.truetype('C:/Windows/Fonts/'+font+'.ttf',size),fill=color,anchor='lt')
def new(color=cream):
    global im,d
    im=Image.new('RGB',(1600,1600),color);d=ImageDraw.Draw(im)
def head(k,s):
    txt(80,62,'A X O L O T L   C O L L E C T I O N     /     '+k,28,'segoeuib',berry)
    txt(76,122,s,91,'georgia')
def obj(a,x,y,w,h,angle=0):
    if angle:a=rotate_trim(a,angle)
    b=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS); x+=int((w-b.width)/2);y+=int((h-b.height)/2)
    sh=Image.new('RGBA',im.size);sh.paste((61,29,48,40),(x+4,y+8,x+4+b.width,y+8+b.height),b.getchannel('A'));sh=sh.filter(ImageFilter.GaussianBlur(8));im.paste(sh,(0,0),sh);im.paste(b,(x,y),b)
def photo(p,box):
    x,y,w,h=box; im.paste(ImageOps.fit(Image.open(p).convert('RGB'),(w,h)),(x,y))
def bg(pattern):
    f=list(assets.glob(pattern))
    if f:photo(f[-1],(0,0,1600,1600))
def save(n):
    im.save(out/(n+'.jpg'),quality=96,subsampling=0)
new();head('01','8-Piece Axolotl Gift Set')
items=[(box,'Gift box','21 × 16 × 10 cm'),(pouch,'Makeup bag','23 × 15 cm'),(tilted,'Canvas tote','35 × 40 cm'),(cup,'12 oz tumbler','12 × 8.5 cm'),(key,'Keychain','12 × 5.5 cm'),(rotate_trim(neck,60),'Necklace','Heart: 2.5 × 2.5 cm'),(ear,'Drop earrings','4 × 2.5 cm'),(brace,'Bracelet','7.5 × 7.5 cm')]
for i,(a,n,s) in enumerate(items):
    x=60+373*(i%4);y=308+595*(i//4)
    d.rounded_rectangle((x,y,x+354,y+550),radius=28,fill=('white' if i%3 else '#faeaf0'))
    if i==6:obj(a,x+55,y+42,115,292);obj(a,x+181,y+42,115,292)
    elif i==7:
        obj(card,x+45,y+24,245,215);obj(brace,x+102,y+165,202,185);s='Card: 7.5 × 7.5 cm'
    else:obj(a,x+25,y+24,305,330)
    txt(x+17,y+370,n,41,'segoeuib');txt(x+17,y+438,s,29)
    inch=['8.27 × 6.30 × 3.94 in','9.06 × 5.91 in','13.78 × 15.75 in','4.72 × 3.35 in','4.72 × 2.17 in','Heart: 0.98 × 0.98 in','1.57 × 0.98 in','2.95 × 2.95 in'][i]
    txt(x+17,y+489,('Card: ' if i==7 else '')+inch,26,'segoeui',berry)
txt(80,1510,'8-piece gift set   /   Measurements are approximate.',32,'segoeui',berry);save('02-CCT')
new('#f7e3ec');head('02','Axolotl tumbler')
d.ellipse((592,345,1615,1390),fill='#fff7f0');obj(cup,680,300,745,1090)
txt(90,460,'12',202,'georgia');txt(100,705,'FL OZ',57,'segoeuib',berry)
for j,s in enumerate(['304 stainless steel','Drinking straw','Cleaning brush']):
    y=995+j*121;d.line((90,y,600,y),fill='#c091a7',width=3);txt(90,y+27,s,44)
save('03-XJT')
new('#fae5d5');bg('*1034-backplate-0.*');d.rounded_rectangle((48,48,1350,250),radius=30,fill=cream);head('03','A matching set')
obj(tilted,65,340,840,1060,-4);obj(pouch,735,835,765,500,5);obj(cup,940,265,390,580,-5);obj(key,1280,415,230,375,8)
txt(80,1480,'Tote, pouch, tumbler & keychain',46,'georgiai');save('04-Scene1')
new();bg('*1034-backplate-1.*');head('04','Axolotl gifts set')
obj(brace,90,295,640,600);obj(key,1025,315,375,570,8);obj(rotate_trim(neck,69),65,1010,860,285);obj(ear,1050,950,140,280);obj(ear,1250,950,140,280)
for x,y,s in [(115,889,'Charm bracelet'),(1025,889,'Keychain'),(195,1360,'Heart necklace'),(1030,1360,'Drop earrings')]:txt(x,y,s,43,'georgiai')
save('05-Scene2')
new();head('05','Two bags, one print')
d.rounded_rectangle((60,305,915,1320),38,fill='#f5e2ea');d.rounded_rectangle((940,305,1540,1320),38,fill='#f5eddf')
obj(tilted,105,362,770,890);obj(pouch,964,540,550,475)
txt(84,1375,'Canvas tote',57,'georgia');txt(84,1465,'35 × 40 cm',37);txt(974,1375,'Makeup bag',57,'georgia');txt(974,1465,'23 × 15 cm',37);save('06-Scene3')
family=list(assets.glob('*1034-family-backplate*'))
if family:
    new();photo(family[-1],(0,0,1600,1000))
    d.rectangle((0,960,1600,1600),fill=cream)
    txt(70,1060,'FOR THE AXOLOTL LOVER',31,'segoeuib',berry)
    txt(64,1150,'Ideal axolotl',94,'georgia');txt(64,1270,'gifts',104,'georgiai',berry)
    p=Image.open(assets/'1034-ST-flatlay-v10.jpg');p.thumbnail((605,605));im.paste(p,(936,965))
    save('07-Scene4')
files2=sorted(out.glob('*.jpg'))
sheet=Image.new('RGB',(1000,500),'#eee6e7')
for i,p in enumerate(files2):
    tile=Image.open(p);tile.thumbnail((245,245));sheet.paste(tile,((i%4)*250,(i//4)*250))
sheet.save(root/'1034-Banana-series-preview.jpg',quality=92)
