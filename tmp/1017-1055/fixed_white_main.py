from make import *
import cv2
import numpy as np

out = ROOT/"output/amazon-image-jobs/1055-首图重做"
ref = Image.open("C:/Users/Q/AppData/Local/Temp/codex-clipboard-c5cdff05-4027-463a-a326-1918ce5474cb.jpg").convert("RGB")
assert ref.size==(1600,1600)
plate = Image.open(next((ROOT/"raw/assets/generated").glob("*1055-standard-emptywhite.jpg"))).convert("RGB").resize((1600,1600))
plate = plate.point(lambda x:255 if x>230 else x)
def put(asset,cx,bottom,h):
    w=round(asset.width*h/asset.height)
    asset=asset.resize((w,h),Image.Resampling.LANCZOS)
    plate.paste(asset,(round(cx-w/2),bottom-h),asset if asset.mode=="RGBA" else None)
# Matched glass details and cord are fixed cutouts from user's white product plate.
for i,(x0,x1) in enumerate(((21,360),(441,714),(782,1141),(1184,1512))):
    put(ref.crop((x0,24,x1,413)),205+395*i,412,364)
for i,(x0,x1) in enumerate(((205,387),(606,755),(971,1162),(1358,1540))):
    put(ref.crop((x0,413,x1,631)),205+395*i,644,214)
put(ref.crop((616,1357,985,1554)),800,1553,173)
# Use each actual 1--6 close-up; remove low-frequency grey tabletop only.
def icicle(n,h):
    im=photo(1055,n)
    s=im.width/160
    coords=np.array(ICICLES[n])*s
    pad=int(s*6)
    a,b=np.floor(coords.min(axis=0)).astype(int)-pad;c,d=np.ceil(coords.max(axis=0)).astype(int)+pad
    arr=np.array(im.crop((a,b,c,d)).convert("L")).astype("float32")
    base=np.median(np.concatenate((arr[:,:pad//2],arr[:,-pad//2:]),axis=1),axis=1)[:,None]
    local=cv2.GaussianBlur(arr,(0,0),s*1.2)
    ink=np.maximum(np.abs(arr-base)-7,0)*1.3+np.maximum(np.abs(arr-local)-2,0)*1.15
    m=np.zeros(arr.shape,np.uint8)
    cv2.fillPoly(m,[np.int32(coords-[a,b])],255)
    m=cv2.GaussianBlur(cv2.dilate(m,np.ones((pad//2,pad//2),np.uint8)),(0,0),s*.5)
    v=np.uint8(255-np.clip(ink,0,200)*m.astype("float32")/255)
    img=Image.fromarray(v).convert("RGB")
    return img.crop((pad//2,pad//2,img.width-pad//2,img.height-pad//2))
for i,(n,h) in enumerate(((3,302),(1,425),(2,362),(4,620),(5,365),(6,452))):
    obj=icicle(n,h)
    for j in range(3):put(obj,64+260*i+j*76,1325,h)
dst=out/"01-首图（ST）-实拍锁定版.jpg"
plate.save(dst,quality=98,subsampling=0)
plate.resize((600,600),Image.Resampling.LANCZOS).save(out/"1055-实拍锁定预览.jpg",quality=95)
board=Image.new("RGB",(960,570),"#f2f2f2")
for i,(n,box) in enumerate(((7,(34,45,376,410)),(9,(455,45,739,410)),(12,(810,45,1182,410)),(6,(1327,870,1400,1325)))):
    pts=np.array((BALLS if n>=7 else ICICLES)[n])
    im=photo(1055,n)
    s=im.width/160
    q=im.crop(tuple(np.int32(np.r_[pts.min(axis=0)-3,pts.max(axis=0)+3]*s)))
    for y,src in ((37,q),(310,plate.crop(box))):
        t=ImageOps.contain(src,(218,238),Image.Resampling.LANCZOS);board.paste(t,(i*240+(240-t.width)//2,y))
write(board,"Original photos: 7 / 9 / 12 / 6",(10,3),22,"#222222")
write(board,"White hero: corresponding details",(10,278),22,"#222222")
board.save(out/"1055-四处实拍细节对照.jpg",quality=96)
