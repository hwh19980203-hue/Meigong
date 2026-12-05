from pathlib import Path
from PIL import Image,ImageDraw,ImageFont,ImageOps,ImageFilter,ImageEnhance
import zipfile,hashlib
root=Path(__file__).parent
ss=(root/'rework.py').read_text(encoding='utf8')
exec(ss.split('if sys.argv')[0])
out=root/'七图精修-R1';out.mkdir(exist_ok=True)
old=root/'逐图返工'
def refine(a,thin=False):
    a=a.copy();al=np.array(a.getchannel('A'));rgb=np.asarray(a)[:,:,:3].copy()
    if not thin:
        # Move edge RGB inward by one physical source pixel; do not blur the printed surface.
        inner=cv2.erode(al,np.ones((3,3),np.uint8));edge=(al>2)&(inner<210)
        if edge.any():rgb[edge]=cv2.inpaint(rgb,edge.astype('uint8')*255,2,cv2.INPAINT_TELEA)[edge]
        al=cv2.addWeighted(al,.5,inner,.5,0)
    al=cv2.GaussianBlur(al,(3,3),.47)
    return Image.fromarray(np.dstack((rgb,al)))
box,pouch,cup,tilted,card=[refine(v) for v in [box,pouch,cup,tilted,card]]
brace,key,ear,neck=[refine(v,True) for v in [brace,key,ear,neck]]
def beadmatte():
    # Seed foreground from actual bead centres, so metal highlights are not interpreted as holes.
    f=Image.open(files[1]).convert('RGB');f.thumbnail((1450,1450));a=np.array(f);h,w=a.shape[:2]
    beads=[(72,138,6,10),(100,138,11,16),(91,159,6,10),(80,182,11,20),(76,211,6,10),(85,237,12,20),(99,257,7,11),(115,274,12,22),(132,282,7,11),(145,284,6,11),(161,276,12,21),(178,266,7,10),(190,246,11,20),(201,218,6,10),(201,193,11,19),(197,168,6,10),(191,143,11,19),(235,138,7,11),(143,328,16,28)]
    def ell(m,x,y,rx,ry,v):cv2.ellipse(m,(round(x*w/300),round(y*h/400)),(max(1,round(rx*w/300)),max(1,round(ry*h/400))),0,0,360,v,-1)
    m=np.zeros((h,w),'uint8')
    def cord(width,v):
        path=[(56,148),(73,137),(92,120),(111,109),(137,97),(154,97),(178,103),(208,117),(240,143)]
        cv2.polylines(m,[np.int32(np.array(path)*[w/300,h/400])],False,v,max(1,int(width*w/300)),cv2.LINE_AA)
    cord(13,2);cord(6,3)
    for x,y,rx,ry in beads:ell(m,x,y,rx+5,ry+4,2)
    for x,y,rx,ry in beads:ell(m,x,y,rx*.87,ry*.9,3);ell(m,x,y,rx*.60,ry*.65,1)
    m=np.minimum(m,3);cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),3,cv2.GC_INIT_WITH_MASK)
    al=cv2.GaussianBlur(np.uint8((m%2)*255),(3,3),.55);q=ImageEnhance.Brightness(f).enhance(1.12);q.putalpha(Image.fromarray(al));return q.crop(q.getbbox())
brace=beadmatte()
def shadowitem(a,x,y,w,h,angle=0,lift=1):
    if angle:a=rotate_trim(a,angle)
    t=ImageOps.contain(a,(w,h),Image.Resampling.LANCZOS);X=x+(w-t.width)//2;Y=y+(h-t.height)//2
    for radius,offset,strength in [(11*lift,7*lift,47),(2.0*lift,2*lift,54)]:
        mask=Image.new('L',im.size);mask.paste(t.getchannel('A'),(X+round(offset*.6),Y+round(offset)))
        mask=mask.filter(ImageFilter.GaussianBlur(radius)).point(lambda v:v*strength/255)
        # Multiply rather than painting an opaque grey silhouette.
        dark=ImageEnhance.Brightness(im).enhance(.25);im.paste(dark,(0,0),mask)
    im.paste(t,(X,Y),t)
def orig(n):return next(assets.glob('*1034-redo-'+n+'.jpg'))
def harmonize(n):
    # Recover low-frequency illumination from the original photographed scene while keeping
    # high-frequency print, original lettering and product boundary of our corrected derivative.
    oldp=np.array(Image.open(get(n)).convert('RGB').resize((1600,1600))).astype('float32')
    env=np.array(Image.open(orig(n)).convert('RGB').resize((1600,1600))).astype('float32')
    if n=='gift':
        # Use the folds already lit in-camera. Transfer only authentic printed motifs, not the
        # zipper, rectangular pouch silhouette, or an opaque new cloth layer.
        raw=np.array(Image.open(files[6]).convert('RGB').resize((600,800)))
        srcq=np.float32([(34,274),(112,278),(109,343),(30,353)])*2
        dstq=np.float32([(299,347),(392,339),(395,371),(302,380)])*(1600/600)
        hm=cv2.getPerspectiveTransform(srcq,dstq)
        tex=cv2.warpPerspective(raw,hm,(1600,1600),borderMode=cv2.BORDER_REPLICATE).astype('float32')
        lum=cv2.cvtColor(env,cv2.COLOR_RGB2GRAY);Y,X=np.indices(lum.shape,dtype='float32')
        tex=cv2.remap(tex,X+np.sin(Y/13)*2.4,Y+(lum-202)*.21,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
        basecloth=np.maximum(np.percentile(raw[550:660,85:180],80,axis=(0,1)),1)
        pigment=np.clip(tex/basecloth,.53,1.08)
        m=np.zeros(lum.shape,'uint8')
        poly=[(299,361),(302,349),(310,346),(327,340),(343,337),(353,341),(365,343),(376,341),(387,345),(392,351),(394,359),(386,359),(381,365),(369,370),(352,376),(343,376),(325,372),(312,370),(310,363),(305,365)]
        cv2.fillPoly(m,[np.int32(np.array(poly)*1600/600)],255);mask=cv2.GaussianBlur(m,(0,0),1.6).astype('float32')[:,:,None]/255
        cotton=env*(.13+.87*pigment)*np.float32([.99,1.01,1.055])
        return Image.fromarray(np.uint8(np.clip(env*(1-mask)+cotton*mask,0,255)))
    delta=np.max(abs(env-oldp),axis=2);m=cv2.morphologyEx((delta>9).astype('uint8'),cv2.MORPH_CLOSE,np.ones((11,11),np.uint8))
    m=cv2.GaussianBlur(m.astype('float32'),(0,0),2.5)
    if n=='wear':return Image.fromarray(oldp.astype('uint8'))
    def smooth(a):return cv2.GaussianBlur(a,(0,0),21)
    base=smooth(cv2.cvtColor(env,cv2.COLOR_RGB2GRAY))
    face=smooth(cv2.cvtColor(oldp,cv2.COLOR_RGB2GRAY))
    gain=np.clip(base/np.maximum(face,30),.62,1.22)
    adjusted=oldp*(1+.84*(gain-1))[:,:,None]
    return Image.fromarray(np.uint8(np.clip(oldp*(1-m[:,:,None])+adjusted*m[:,:,None],0,255)))
def savepic(n):im.convert('RGB').save(out/(n+'.jpg'),quality=97,subsampling=0)
# MAIN: estimate the neutral backdrop from unobstructed border samples and lift it to white.
v=np.array(Image.open(old/'01-ST.jpg').convert('RGB'));H,W=v.shape[:2];yy,xx=np.indices((H,W));xn=xx/W;yn=yy/H
samples=np.zeros((H,W),bool);samples[:12]=True;samples[-12:]=True;samples[:,:12]=True;samples[:,-12:]=True
samples &= v.min(2)>195
S=np.c_[np.ones(samples.sum()),xn[samples],yn[samples],xn[samples]*yn[samples]]
co=np.linalg.lstsq(S,v[samples],rcond=None)[0]
surface=co[0]+xn[:,:,None]*co[1]+yn[:,:,None]*co[2]+(xn*yn)[:,:,None]*co[3]
lift=np.clip((v.min(2).astype(float)-145)/67,0,1)
protect=np.zeros((H,W),'uint8')
for shape in [[(30,78),(28,58),(45,26),(252,24),(280,40),(285,75),(259,82),(287,91),(288,182),(261,210),(258,361),(56,364),(54,216),(16,193),(17,91)],[(312,118),(332,110),(389,110),(397,120),(397,216),(387,239),(365,247),(332,240),(311,218)],[(330,285),(502,285),(515,295),(522,415),(311,419)]]:
    cv2.fillPoly(protect,[np.int32(np.array(shape)*W/550)],255)
strength=1-.83*cv2.GaussianBlur(protect,(0,0),6).astype('float32')/255
res=np.clip(v+(258-surface)*(lift*strength)[:,:,None],0,255).astype('uint8')
dist=np.minimum(np.minimum(xx,W-1-xx),np.minimum(yy,H-1-yy));margin=np.clip((dist-10)/30.,0,1)[:,:,None]
res=np.uint8(255+(res.astype('float32')-255)*margin)
im=Image.fromarray(res);d=ImageDraw.Draw(im)
# Remove the incorrect original card from clean tabletop, then place the actual photographic pair.
u=lambda z:round(z*W/550)
area=np.zeros((H,W),'uint8');cv2.rectangle(area,(u(36),u(416)),(u(141),u(519)),255,-1)
cv2.rectangle(area,(u(399),u(427)),(u(494),u(492)),255,-1)
cv2.fillPoly(area,[np.int32(np.array([(147,445),(165,434),(166,405),(187,399),(306,490),(313,514),(302,523),(280,518),(272,498),(146,456)])*W/550)],255)
# Continue the neighbouring tabletop under the real card instead of erasing to a white rectangle.
tiny=cv2.resize(res,(550,550));tm=cv2.resize(area,(550,550));repair=cv2.resize(cv2.inpaint(tiny,tm,5,cv2.INPAINT_TELEA),(W,H))
blend=cv2.GaussianBlur(cv2.dilate(area,np.ones((15,15),np.uint8)),(0,0),2)
im.paste(Image.fromarray(repair),(0,0),Image.fromarray(blend))
shadowitem(card,u(33),u(414),u(108),u(105),0,.55);shadowitem(brace,u(38),u(419),u(99),u(95),0,.36)
shadowitem(rotate_trim(neck,58),u(152),u(402),u(165),u(119),0,.45)
for ex in [399,453]:shadowitem(ear,u(ex),u(429),u(42),u(60),0,.5)
savepic('01-首图')
# SIZE: retain all labels and rulers; replace each physical cutout with the refined matte.
s=(root/'size-final.py').read_text(encoding='utf8');s=s[s.index("new('#fff9"):s.index("save('02-CCT")]
s=s.replace('im.paste(b,(X,Y),b);return','shadowitem(a,x,y,w,h,lift=.38);return')
exec(s);savepic('02-尺寸')
# CUP: keep the same photo but print copy directly on the empty studio area, not on an opaque sticker.
new()
drink=Image.open(orig('drink')).convert('RGB').resize((1600,1600),Image.Resampling.LANCZOS)
# Keep the ice-and-orange hero. Take the unverified loose lid out of shot while retaining the
# actual installed rim and supporting verified straw/brush from the real cup photo below.
a=np.array(drink);m=np.zeros((1600,1600),'uint8')
lidpoly=[(487,376),(536,379),(567,386),(587,399),(589,410),(581,427),(566,438),(545,446),(516,453),(483,454),(482,443),(487,425),(489,404)]
cv2.fillPoly(m,[np.int32(np.array(lidpoly)*1600/600)],255)
clean=cv2.inpaint(cv2.resize(a,(600,600)),cv2.resize(m,(600,600)),9,cv2.INPAINT_TELEA)
# Rebuild uncovered tabletop from nearby clean samples (inpainting alone leaves crescent highlights).
Y,X=np.indices((1600,1600));U=X*600/1600;V=Y*600/1600
edge=np.interp(V,[367,395,418,435,450,472],[487,487,486,484,482,475])
field=(U>edge)&(V>367)&(V<469)&(V<(.86*(600-U)+419)-5)
soft=cv2.GaussianBlur(field.astype('float32'),(0,0),1.4)
c0=np.median(a[(U>517)&(U<589)&(V>365)&(V<375)],axis=0);c1=np.median(a[(U>580)&(U<595)&(V>516)&(V<525)],axis=0)
fac=np.clip((V-370)/151,0,1)[:,:,None];floor=c0*(1-fac)+c1*fac
grain=np.random.default_rng(1034).normal(0,.52,(1600,1600,1))
drink=Image.fromarray(np.uint8(np.clip(a*(1-soft[:,:,None])+(floor+grain)*soft[:,:,None],0,255)));im.paste(drink,(0,0))
txt(70,115,'DRINKWARE  /  12 FL OZ',32,'segoeuib','#773d51');txt(60,225,'Axolotl',115,'georgia');txt(60,370,'Tumbler',115,'georgia')
for i,line in enumerate(['12 oz tumbler','304 stainless steel','Keep hot','Keep cold']):
    y=675+120*i;d.line((72,y-24,618,y-24),fill='#ae7284',width=2)
    if i==0:d.line([(79,y+3),(84,y+39),(109,y+39),(114,y+3),(79,y+3)],fill=berry,width=3)
    if i==1:d.line([(96,y),(114,y+8),(110,y+28),(96,y+41),(81,y+28),(78,y+8),(96,y)],fill=berry,width=3)
    if i==2:
        for k in [0,12,24]:d.line([(79+k,y+39),(83+k,y+26),(79+k,y+15),(83+k,y+2)],fill=berry,width=3)
    if i==3:
        for dx,dy in [(0,19),(16,9),(16,-9)]:d.line((96-dx,y+21-dy,96+dx,y+21+dy),fill=berry,width=3)
    txt(138,y,line,42,'segoeuib','#532d3b')
savepic('03-杯子细节')
# MATCHED SET: objects share one actual lit tabletop and one shadow direction.
new('#f8e7eb')
plate=list(assets.glob('*1034-polish-studio-empty*'))
if plate:photo(plate[-1],(0,0,1600,1600))
else:bg('*1034-backplate-0.*')
txt(72,62,'THE AXOLOTL COLLECTION',29,'segoeuib',berry);txt(66,125,'Made to match',96,'georgia')
shadowitem(tilted,52,290,790,935,-7,1.15);shadowitem(box,140,260,450,247,-3,1.5)
shadowitem(pouch,711,766,765,460,6,.85);shadowitem(cup,857,256,290,500,-4,1.55);shadowitem(key,1252,380,179,319,5,.8)
shadowitem(brace,92,1255,290,238,3,.66);shadowitem(rotate_trim(neck,69),472,1255,705,245,0,.5)
for x in (1265,1380):shadowitem(ear,x,1230,99,177,0,.47)
savepic('04-套装搭配')
# JEWELLERY: keep deliberate photo borders, replace the nested fake box arrangement with a real open box.
new();bg('*1034-backplate-1.*')
shadowitem(box,56,35,520,430,-4,1.2);shadowitem(card,175,215,170,138,-4,.46)
shadowitem(brace,650,57,341,273,2,.65);shadowitem(key,1200,54,210,326,-7,.63)
shadowitem(rotate_trim(neck,65),558,374,566,185,0,.45)
for x in (1165,1280):shadowitem(ear,x,364,100,154,0,.45)
txt(67,595,'Axolotl Gifts Set',91,'georgia')
wear=harmonize('wear')
for i,label_ in enumerate(['Wear the earrings','Bracelet & card','Clip on the charm']):
    x=50+510*i
    if i==1:
        d.rectangle((x,765,x+487,1418),fill='#f2e3db')
        shadowitem(card,x+52,807,375,330,-5,.68);shadowitem(brace,x+48,1050,380,310,0,.58)
    else:
        a=wear.crop((round(i*wear.width/3),0,round((i+1)*wear.width/3),wear.height))
        im.paste(ImageOps.fit(a,(487,654)),(x,765))
    txt(x,1469,label_,35,'segoeuib',berry)
savepic('05-饰品')
# BAGS: treat the scene as the hero, leaving the factual comparison in a smaller, separate tile.
new('#fff9f4');txt(66,54,'THE BAG EDIT',30,'segoeuib',berry);txt(58,118,'Carry it your way',96,'georgia')
im.paste(ImageOps.fit(harmonize('carry'),(822,1125)),(45,309))
im.paste(ImageOps.fit(harmonize('pack'),(651,665)),(902,769))
d.rectangle((902,309,1553,739),fill='#f0e8e4')
shadowitem(tilted,984,348,370,370,0,.65);shadowitem(pouch,1054,317,320,145,2,.72)
txt(47,1474,'On the shoulder',40,'georgiai');txt(907,1474,'Inside the pouch',40,'georgiai');savepic('06-双包')
# GIFT: remove the floating white badge from the photo and move the product inset to its own caption panel.
new('#fff9f4');im.paste(ImageOps.fit(harmonize('gift'),(1600,1135),centering=(.5,.52)),(0,0))
txt(68,1217,'THE GIFT EDIT',30,'segoeuib',berry);txt(60,1300,'Ideal Axolotl Gifts',83,'georgia')
panel=Image.open(root/'1034-ST-flatlay-v10.jpg').resize((430,430),Image.Resampling.LANCZOS)
d.rounded_rectangle((1100,1147,1548,1595),radius=19,fill='white');im.paste(panel,(1108,1155));savepic('07-送礼')
pics=sorted(out.glob('0*.jpg'));assert len(pics)==7
board=Image.new('RGB',(1400,700),'#f5eff0')
for i,p in enumerate(pics):board.paste(ImageOps.fit(Image.open(p),(345,345)),(i%4*350,i//4*350))
board.save(root/'1034-精修R1总览.jpg',quality=95)
with zipfile.ZipFile(root/'1034-精修R1七图.zip','w',zipfile.ZIP_STORED) as z:
    for p in pics:z.write(p,p.name)
