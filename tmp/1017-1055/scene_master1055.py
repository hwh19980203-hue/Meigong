from make import *
import numpy as np, cv2
from shutil import copyfile
O=ROOT/'output/amazon-image-jobs/1055-开发参考场景版'; L=O/'套图'; A=O/'A+'
for d in (L,A):d.mkdir(parents=True,exist_ok=True)
B=ROOT/'output/amazon-image-jobs/1055-整套与A加'; H=Image.open(next((B/'套图').glob('01*.jpg'))).convert('RGB')
copyfile(next((B/'套图').glob('01*.jpg')),L/'01-首图（ST）.jpg')
ref=Image.open('C:/Users/Q/AppData/Local/Temp/codex-clipboard-c5cdff05-4027-463a-a326-1918ce5474cb.jpg').convert('RGB')
regions=[(18,20,369,412),(441,21,716,410),(781,20,1143,411),(1183,20,1516,411),(205,413,385,631),(610,412,752,627),(972,414,1167,629),(1359,412,1544,630),(25,1000,103,1320),(287,887,361,1320),(562,950,631,1320),(808,682,882,1318),(1083,951,1147,1319),(1344,863,1408,1318)]
def asset(box):
    g=np.array(ref.crop(box).convert('L'))
    mask=np.uint8(g<246)*255
    cs,_=cv2.findContours(cv2.morphologyEx(mask,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)),cv2.RETR_EXTERNAL,cv2.CHAIN_APPROX_SIMPLE)
    m=np.zeros_like(g);cv2.drawContours(m,[max(cs,key=cv2.contourArea)],-1,255,-1)
    x,y,w,h=cv2.boundingRect(m)
    return g[y:y+h,x:x+w],m[y:y+h,x:x+w]
P=list(map(asset,regions))
def hang(im,k,x,branch,drop,h):
    g,m=P[k];w=round(h*g.shape[1]/g.shape[0]);g=cv2.resize(g,(w,h),interpolation=cv2.INTER_AREA);m=cv2.resize(m,(w,h),interpolation=cv2.INTER_AREA)
    # Locate actual top eye instead of centering the string on the bounding box.
    yy,xx=np.where(m[:max(2,h//45)]>100);eye=int(np.mean(xx)) if len(xx) else w//2
    y=branch+drop;left=x-eye
    overlay=Image.new('RGBA',im.size);ImageDraw.Draw(overlay).line((x,branch,x,y+2),fill=(238,226,204,156),width=2);im.paste(overlay,(0,0),overlay)
    patch=im.crop((left,y,left+w,y+h));t=np.array(patch.filter(ImageFilter.GaussianBlur(max(2,w/17))),float)
    # Silhouette stays fixed; the blurred background is visible INSIDE the closed contour.
    f=g.astype(float);detail=f-cv2.GaussianBlur(f,(0,0),max(2,w/15))
    transmission=.35 if k>=8 else .50
    col=np.clip(t*transmission+f[:,:,None]*(1-transmission)+detail[:,:,None]*1.10,0,255)
    piece=Image.fromarray(col.astype('uint8'));im.paste(piece,(left,y),Image.fromarray(m))
def arrange(im,arr):
    for a in arr:hang(im,*a)
    return im
def fit(a,im,box):
    x,y,w,h=box;a.paste(ImageOps.fit(im,(w,h),method=Image.Resampling.LANCZOS),(x,y))
def save(a,d,n):
    meta={}
    if n.startswith(('06-','A+05')):
        meta['xmp']=b'<x:xmpmeta xmlns:x="adobe:ns:meta/"><rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#"><rdf:Description xmlns:dc="http://purl.org/dc/elements/1.1/" rdf:about=""><dc:subject><rdf:Bag><rdf:li>contains-synthetic-performer</rdf:li></rdf:Bag></dc:subject></rdf:Description></rdf:RDF></x:xmpmeta>'
    a.save(d/(n+'.jpg'),quality=97,subsampling=0,**meta)
def field(color='#322b25',s=(1600,1600)):return Image.new('RGB',s,color)
def text(a,s,x,y,z):write(a,s,(x,y),z,'#fff9eb',bold=True)
night=arrange(tree_only(),[(0,349,210,52,229),(9,589,265,80,285),(1,789,322,50,200),(6,660,610,55,190),(11,1010,541,48,349),(3,388,835,42,209),(4,518,1100,59,172),(12,1095,920,51,240),(2,1208,1145,38,226)])
save(night,L,'05-场景图1（圣诞树夜景）')
person=arrange(backdrop(1055,1),[(0,353,325,44,195),(11,455,466,36,220),(4,207,723,34,178),(3,388,753,58,122),(8,131,1022,40,200),(1,316,1120,55,174)])
save(person,L,'06-场景图2（人物装饰圣诞树）')
room=backdrop(1055,3)
scenes=[night,arrange(backdrop(1055,2),[(2,443,447,54,259),(4,1146,795,75,278),(11,826,688,50,264)]),arrange(ImageOps.fit(room.crop((0,0,985,1600)),(1600,1600)),[(0,361,552,45,271),(8,735,639,41,282),(6,1070,706,45,193)]),arrange(ImageOps.fit(room.crop((890,0,1600,1600)),(1600,1600)),[(3,644,865,43,238),(10,1015,954,47,216),(1,1280,900,48,220)])]
a=field()
for i,im in enumerate(scenes):fit(a,im,(12+i%2*795,12+i//2*795,781,781))
save(a,L,'07-场景图3（四处悬挂）')
header=arrange(backdrop(1055,0),[(0,184,265,94,430),(11,380,283,158,445),(1,585,335,122,401),(9,790,345,183,399),(2,977,320,119,353),(13,1172,289,185,406),(3,1380,610,43,271)])
flat=Image.open('D:/黑伞美工知识库/1055/实拍图/全部数量.jpg').convert('RGB')
flat=flat.resize((3669,2752),Image.Resampling.LANCZOS)
gm=[crop(1055,9,(50,72,117,138)),crop(1055,12,(43,73,129,139)),flat.crop((1500,925,1695,1112)).transpose(Image.Transpose.ROTATE_90)]
ac=[crop(1055,1,(56,136,96,182)),crop(1055,4,(58,50,84,95)),crop(1055,5,(57,59,96,110))]
a=field();fit(a,header.crop((0,0,1600,1030)),(0,0,1600,1008))
for i,p in enumerate(gm):fit(a,p,(17+i*528,1028,510,552))
save(a,L,'03-玻璃球细节图（CCT）')
a=field();fit(a,night,(0,0,990,1600))
for i,p in enumerate(ac):fit(a,p,(1011,17+i*526,569,510))
save(a,L,'04-冰柱细节图（XJT）')
a=field();fit(a,header.crop((0,140,1600,990)),(0,0,1600,735))
text(a,'Inside the set',65,783,68)
for i,(s,sub) in enumerate([('8 glass ornaments','Four styles in two sizes'),('18 acrylic icicles','Three styles, in short and long lengths'),('Silver hanging cord','One bundle for threading the hanging eyes')]):
    y=941+i*200;text(a,s,65,y,53);write(a,sub,(69,y+71),37,'#e3d9c3')
for k,x,hgt in [(0,1190,146),(4,1390,89),(8,1090,94),(9,1190,130),(10,1290,116),(11,1390,154),(12,1465,111),(13,1533,137)]:
    bot=1080 if k in (0,4) else 1300
    hang(a,k,x,bot-hgt,0,hgt)
cord=ref.crop((618,1360,981,1557)).resize((243,132),Image.Resampling.LANCZOS)
a.paste(cord,(1200,1370))
save(a,L,'02-数量尺寸图（数量与相对大小）')
for i,(src,title,line) in enumerate([(night,'On the Christmas tree','Clear glass against evergreen branches'),(header.crop((0,190,1600,1000)),'Glass in the light','Spiral ridges and fine crackle patterns'),(None,'Icicle details','Smooth drops, twists and branch shapes'),(None,'Beyond the tree','Stair garland, tabletop branches and chandelier'),(person,'Decorating together','Stagger long and short ornaments')]):
    a=field(s=(970,600))
    if i==2 or i==3:
        for j,p in enumerate(ac if i==2 else scenes[1:]):fit(a,p,(j*324,0,321,423))
    else:fit(a,src,(0,0,970,423))
    text(a,title,32,447,47);write(a,line,(34,524),28,'#e9dfcb');save(a,A,'A+0'+str(i+1)+'-'+['节日氛围','玻璃纹理','冰柱细节','多处悬挂','人物装饰'][i])
files=sorted(L.glob('*.jpg'))+sorted(A.glob('*.jpg'));assert len(files)==12
a=field('#f2eee6',(1200,960))
for i,p in enumerate(files):
    im=Image.open(p);assert im.size==((1600,1600) if i<7 else (970,600));im.thumbnail((287,268))
    x=i%4*300;y=i//4*320;a.paste(im,(x+(300-im.width)//2,y+(272-im.height)//2));write(a,p.name.split('-')[0],(x+15,y+277),23,'#332d24',bold=True)
save(a,O,'1055-开发参考场景总览')
