from pathlib import Path
from PIL import Image as I,ImageOps as O,ImageDraw as D,ImageFilter as F,ImageEnhance as E
import numpy as np, cv2
p=Path(__file__).parent.resolve();a=p/'assets';a.mkdir(exist_ok=True)
def source(n,i):
 f=next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob(f'*-{i}.jpg'))
 im=O.exif_transpose(I.open(f)).convert('RGB'); return im.resize((1800,round(1800*im.height/im.width)),I.Resampling.LANCZOS)
def poly(s,im,blur=.8):
 m=I.new('L',im.size);d=D.Draw(m);v=[tuple(3*int(t) for t in pt.split(',')) for pt in s.split()];d.polygon(v,fill=255);return np.asarray(m.filter(F.GaussianBlur(blur))).astype('float32')/255
def smooth(x):return np.clip(x,0,1)
def save_mask(im,alpha,name,fac=1.08):
 data=np.asarray(im).astype('float32');data=255*(1-(1-np.clip(data/255,0,1))**fac)
 out=I.fromarray(data.astype('uint8')).convert('RGBA');ar=np.uint8(np.clip(alpha*255,0,255));out.putalpha(I.fromarray(ar));out=out.crop(out.getbbox());out.save(a/(name+'.png'))
kraft=[
 (5,'red','151,215 214,204 316,203 404,207 453,215 405,429 403,520 418,616 411,648 362,651 303,672 260,661 239,647 237,624 212,637 178,623 173,586 185,540 185,414 180,365',''),
 (9,'pink','178,206 225,195 289,192 370,193 417,200 469,214 409,457 414,637 404,650 372,655 357,656 319,677 289,682 252,655 244,633 243,614 229,640 182,637 172,578 169,493 181,428 181,369 199,302',''),
 (6,'flatred','190,211 245,209 345,217 422,234 507,257 464,397 538,695 534,717 499,725 482,696 427,482 350,740 315,729 252,711 173,703 182,455 119,619 61,646 49,639 50,592 153,421 184,338',''),
 (8,'flatpink','215,189 269,187 343,192 410,201 493,221 530,229 500,327 521,407 505,551 551,613 562,706 547,710 506,695 478,665 449,551 447,493 387,710 331,694 272,681 206,675 217,297 162,342 140,517 124,551 91,575 54,576 43,551 50,499 115,360 173,281 214,249','')]
for i,name,outline,_ in kraft:
 im=source(1063,i); ar=np.asarray(im).astype('float32');r,g,b=ar.transpose(2,0,1)
 # Separate warm kraft, ruby and blush silk from the neutral sweep by color dominance.
 sig=np.maximum.reduce([(r-b-8)/12,(r-g-4)/11,(r-(g+b)/2-6)/12])
 alpha=smooth(sig)*poly(outline,im)
 # Retain light satin highlights within the silhouette.
 hard=np.uint8(alpha>.40); ker=np.ones((5,5),np.uint8);hard=cv2.morphologyEx(hard,cv2.MORPH_CLOSE,ker);num,lab,stats,_=cv2.connectedComponentsWithStats(hard);hard=np.uint8(np.isin(lab,1+np.where(stats[1:,4]>400)[0]));alpha*=cv2.dilate(hard,np.ones((7,7),np.uint8))
 save_mask(im,alpha,name,1.23 if 'flat' in name else 1.10)
# PVC transmits the destination scene. Recover the printed and reflective components from each photograph.
subjects=[
 ('heart',10,'154,540 158,232 201,228 211,151 393,146 408,148 418,156 419,225 477,222 450,538 430,597 398,595','76,209 98,176 98,156 106,150 129,152 211,204 232,207 266,179 287,172 320,174 344,185 354,202 351,217 336,238 312,247 288,246 335,263 365,298 381,332 378,365 363,388 330,404 297,408 314,377 327,346 320,317 287,275 237,233 218,222 188,255 157,303 148,359 147,397 141,430 125,417 87,413 80,398 80,366 87,331 105,296 151,246 103,247 84,241'),
 ('favor',1,'177,539 184,258 232,255 240,188 248,181 410,177 421,181 424,255 478,251 469,538 427,605','111,324 132,353 131,327 127,313 126,293 129,268 120,251 117,238 150,218 167,207 182,201 198,204 218,215 229,227 263,223 275,233 279,241 302,247 327,263 345,289 350,305 341,316 324,319 301,313 269,281 255,263 271,296 289,344 291,381 281,412 270,414 280,368 274,333 245,269 239,311 226,344 209,374 196,385 219,324 227,271 217,251 194,256 161,303 141,322 137,360 128,365'),
 ('squad',3,'148,567 149,307 199,303 201,233 209,225 383,225 394,230 394,300 446,298 424,562 383,635','55,405 64,382 78,361 78,343 95,313 140,282 115,276 108,273 113,247 143,255 152,250 163,245 177,249 198,263 209,274 232,261 243,267 258,284 282,295 303,326 307,344 294,352 272,354 254,368 224,380 213,397 202,403 195,384 201,351 193,330 198,309 192,295 163,307 138,323 112,346 95,378 93,410 111,452 89,437 69,430 57,421'),
 ('rainbow',6,'171,544 173,261 213,258 216,197 224,190 419,191 427,198 429,260 476,263 451,541 429,589','45,413 68,390 97,349 115,304 143,261 98,262 96,252 110,222 112,204 125,201 151,201 166,210 185,211 212,242 223,249 243,242 278,253 303,258 321,269 320,285 310,297 314,328 302,342 273,342 280,377 275,405 258,435 238,451 210,471 181,464 150,450 130,438 106,444 98,456 102,413 100,377 67,413'),
 ('gifts',9,'174,559 176,280 221,279 226,212 234,204 411,206 422,213 422,277 471,274 450,565 432,628','48,434 67,403 86,366 133,319 179,283 154,290 134,284 127,234 137,228 164,229 196,242 225,256 251,256 271,259 298,257 323,264 340,278 348,294 340,307 322,312 315,327 294,337 285,340 308,367 327,399 319,431 302,439 263,444 230,440 211,432 248,415 265,392 275,357 265,334 248,305 233,280 222,273 200,279 174,310 150,348 147,394 143,421 123,454 96,478 76,465'),
 ('be',8,'403,352 402,191 426,187 429,158 436,153 529,152 536,158 536,190 564,191 558,360',''),
]
def pvc(name,i,body,bow):
 im=source(1066,i);ar=np.asarray(im).astype('float32');r,g,b=ar.transpose(2,0,1);lum=(.32*r+.55*g+.13*b)
 body=poly(body,im); bow=poly(bow,im) if bow else body*0
 c=smooth(((r-g)-1)/17); mag=smooth(((b-g)+r-g-6)/35)
 # Gray shelf and table lines from the studio are excluded. Real crimped seams and small specular glints remain.
 detail=lum-cv2.GaussianBlur(lum,(0,0),7);edge=smooth(abs(detail)/24-.09);alpha=body*np.maximum.reduce([c,mag,.13+.37*edge]);alpha=np.maximum(alpha,bow*(.17+.74*smooth((lum-128)/100)))
 fg=ar.copy();neutral=(1-np.maximum(c,mag))[...,None]
 fg=fg*(1-neutral)+(np.clip(205+detail*2.1,107,254)[...,None])*neutral
 bowmix=bow*(1-c); fg=fg*(1-bowmix[...,None])+np.clip(227+(lum-168)*.6,177,255)[...,None]*bowmix[...,None]
 if name=="heart":
  X,Y=np.meshgrid(np.arange(im.width)/3,np.arange(im.height)/3);ink=(X>216)&(X<404)&(Y>420)&(Y<480)&(lum<108);fg[ink]=ar[ink];alpha[ink]=1
 # Zero the transparent handle openings where no bow crosses.
 rect={10:(283,194,367,277),1:(288,215,378,301),3:(260,261,337,337),6:(287,221,369,306),9:(277,237,375,322),8:(451,170,517,214)}[i]
 x,y,X,Y=rect; sub=alpha[y*3:Y*3,x*3:X*3]; colors=np.maximum(c,mag)[y*3:Y*3,x*3:X*3]; bm=bow[y*3:Y*3,x*3:X*3];sub[:]=np.where((colors<.35)&(bm<.1),0,sub)
 save_mask(I.fromarray(np.uint8(fg)),alpha,name,1.19)
for ent in subjects:pvc(*ent)
for name,i,outline in [('fill',4,'54,510 64,490 100,451 109,397 119,358 139,342 180,331 208,327 405,337 437,343 457,354 470,386 484,447 508,497 521,506 512,514 485,514 436,530 390,535 182,526 115,537 71,541 58,534'),('roll',14,'152,439 154,408 170,356 192,317 213,285 247,260 278,248 307,245 342,252 373,268 400,292 418,321 426,347 430,379 443,415 448,451 443,478 428,503 402,527 363,551 328,563 281,566 252,562 214,545 185,521 167,492 156,465')]:
 im=source(1066,i);save_mask(im,poly(outline,im),name,1.15)


