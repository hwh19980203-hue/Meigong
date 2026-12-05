from setup import *
from PIL import ImageEnhance as E
off=json.loads((p/'offsets.json').read_text())
def region(n,i,k,b):
 original=src(n,i);im=I.open(old/'assets'/(k+'.png')).convert('RGBA');x,y=off[k]
 ar=np.asarray(original.crop(tuple(round(v*3) for v in b))).astype('float32');X,Y=np.meshgrid(np.arange(ar.shape[1],dtype='float32')/3+b[0],np.arange(ar.shape[0],dtype='float32')/3+b[1]);return im,ar,X,Y,round(b[0]*3)-x,round(b[1]*3)-y
def matte_poly(size,b,points,blur):
 im=I.new('L',size);d=D.Draw(im);d.polygon([((x-b[0])*3,(y-b[1])*3) for x,y in points],fill=255)
 return np.asarray(im.filter(F.GaussianBlur(blur))).astype('float32')/255
def light(v):return 255*(1-np.clip(1-v/255,0,1)**1.10)
def repair_pink():
 # Kraft sleeve and every part of the face bow are opaque in this interior region.
 b=(228,214,381,399);im,ar,X,Y,dx,dy=region(1063,9,'pink',b)
 # Feather only the adjustment boundary. Never reveal the background behind the bow.
 e=np.minimum.reduce([X-b[0],b[2]-X,Y-b[1],b[3]-Y]);mix=np.clip(e/3,0,1)
 part=I.fromarray(np.uint8(light(ar))).convert('RGBA');oldpiece=im.crop((dx,dy,dx+part.width,dy+part.height))
 im.paste(I.composite(part,oldpiece,I.fromarray(np.uint8(mix*255))),(dx,dy));im.save(a/'pink.png')
def repair_favor():
 b=(130,317,188,362);im,ar,X,Y,dx,dy=region(1066,1,'favor',b);sz=(ar.shape[1],ar.shape[0]);Y0=Y-340;X0=X-156
 l=ar@np.float32([.3,.59,.11]);oldpart=np.array(im.crop((dx,dy,dx+sz[0],dy+sz[1]))).astype('float32')
 # Estimate the photographed cabinet around the return fold, using samples outside its perimeter.
 safe=((X>149)&(Y<323))|((X>164)&(Y<331))|((X>143)&(Y>358))|((X>172)&(Y>350))
 M=np.stack([np.ones_like(X),X0,Y0,X0**2,Y0**2,X0*Y0],axis=-1)
 sm=safe&(X<183);v=M[sm];v1=l[sm];keep=np.ones(len(v),bool)
 for _ in range(4):
  co=np.linalg.lstsq(v[keep],v1[keep],rcond=None)[0];err=v1-v@co;keep=abs(err-np.median(err))<3.8
 base=M@co
 shape=matte_poly(sz,b,[(140.2,325.5),(146,328),(154,333),(165,337),(176,340.8),(184,342.4),(187,343.2),(178,343),(174,346),(165,349),(158,351),(147,355),(139,358),(134,360),(132,356),(135,341)],1.55)
 opacity=np.clip((l-base)/(245-base),0,.94)
 # Recover the very low-contrast transmitted veil and its photographed upper hem.
 af=shape*np.maximum(opacity,.115);legacy=oldpart[:,:,3]/255;total=np.maximum(legacy,af);r=np.clip(229+(l-base)*.28,215,253)
 for c,shade in enumerate([1,.985,.992]):oldpart[:,:,c]=np.where(af>legacy,r*shade,oldpart[:,:,c])
 oldpart[:,:,3]=total*255;im.paste(I.fromarray(np.uint8(oldpart)),(dx,dy));im.save(a/'favor.png')
def repair_gifts():
 b=(15,348,165,490);im,ar,X,Y,dx,dy=region(1066,9,'gifts',b);sz=(ar.shape[1],ar.shape[0]);l=ar@np.float32([.32,.56,.12])
 yy=np.mean(l[:,np.where((X[0]>151)&(X[0]<162))[0]],axis=1);yy=cv2.GaussianBlur(yy[:,None],(1,0),6).reshape(-1,1)
 # The sweep is visible on either side of the translucent silk. Its diagonal edge goes behind the ribbon.
 plane=np.clip((Y-(458.1-.525*X))/2.1+.5,0,1);bg_l=plane*yy+(1-plane)*(37.5-.063*(Y-348))
 high=l-cv2.GaussianBlur(l,(0,0),2.4);density=np.clip((l-bg_l)/(246-bg_l),0,.92)
 outline=[(110,348),(101,359),(86,372),(77,385),(69,397),(61,408),(56,419),(50,425),(45,433),(46,442),(48,451),(55,453),(67,452),(74,458),(80,465),(89,470),(96,474),(102,475),(110,468),(120,459),(130,448),(139,433),(145,415),(147,396),(149,375),(150,348)]
 envelope=matte_poly(sz,b,outline,4.2)
 fuzz=matte_poly(sz,b,[(109,348),(76,376),(57,405),(48,417),(38,430),(32,447),(27,464),(14,468),(15,476),(46,466),(67,466),(83,477),(105,481),(139,449),(151,416),(156,349)],4)
 texture=np.clip(abs(high)/32,0,.78)
 alpha=np.maximum(envelope*(.13+.63*density+.23*texture),fuzz*(np.maximum(high,0)/84).clip(0,.86))
 # Protect the narrow back edge of the counter from leaking into a scrap of foreground.
 alpha*=1-((1-envelope)*np.exp(-((Y-(458.1-.525*X))/2.6)**2))*.97
 oldp=np.array(im.crop((dx,dy,dx+sz[0],dy+sz[1]))).astype('float32')
 # Crossfade up the ribbon into the accepted part of the original bow.
 t=np.clip((Y-359)/24,0,1)*np.clip((151-X)/6,0,1);cl=np.clip(225+(l-bg_l)*.16+high*.52,166,254)
 for c,shade in enumerate([1,.985,.994]):oldp[:,:,c]=oldp[:,:,c]*(1-t)+cl*shade*t
 oldp[:,:,3]=oldp[:,:,3]*(1-t)+255*alpha*t
 # Expanded canvas retains photographed wisps that extend beyond the former polygon crop.
 canvas=I.new('RGBA',(im.width+max(0,-dx),im.height));ox=max(0,-dx);canvas.paste(im,(ox,0));canvas.paste(I.fromarray(np.uint8(oldp)),(dx+ox,dy));canvas.save(a/'gifts.png')
def petals():
 im=I.open(next(Path('raw/assets/generated/1063-1066-GIMP/环境').glob('*玫瑰道具*'))).convert('RGB');w,h=im.size
 for i,key in enumerate(('red','pink')):
  v=np.asarray(im.crop((i*w//2,0,(i+1)*w//2,h))).copy();mi=v.min(2).astype('float32');sat=v.max(2).astype('float32')-mi
  # Cut outside the colored optical edge; recover edge RGB from the nearest fully covered petal/leaf.
  candidate=np.uint8((mi<222)&(sat>17));_,lab,st,_=cv2.connectedComponentsWithStats(candidate);hard=np.uint8(lab==1+st[1:,4].argmax());hard=cv2.morphologyEx(hard,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8))
  # Fill white interior blossoms connected to the bouquet, while leaving distinct gaps open.
  from scipy.ndimage import binary_fill_holes,distance_transform_edt
  hard=binary_fill_holes(hard).astype('uint8');dist=cv2.distanceTransform(hard,cv2.DIST_L2,5)
  alpha=np.clip((dist-1.25)/1.65,0,1);inner=dist>5;_,idx=distance_transform_edt(~inner,return_indices=True);near=v[tuple(idx)]
  wt=np.clip((5.5-dist)/3.5,0,1)[...,None];rgb=(v*(1-wt)+near*wt).astype('uint8')
  out=I.fromarray(rgb).convert('RGBA');out.putalpha(I.fromarray(np.uint8(alpha*255)));out.crop(out.getbbox()).save(a/(key+'rose.png'))
if __name__=='__main__':repair_pink();repair_favor();repair_gifts();petals()

