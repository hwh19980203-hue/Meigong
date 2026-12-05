from repair import *
from scipy.ndimage import distance_transform_edt
from scipy.interpolate import PchipInterpolator
def paper(k,i,points):
 im=I.open(a/(k+'.png')).convert('RGBA');x,y=off[k];photo=src(1063,i).crop((x,y,x+im.width,y+im.height));ar=np.asarray(photo).astype('float32');mask=I.new('L',im.size);d=D.Draw(mask);d.polygon([(xx*3-x,yy*3-y) for xx,yy in points],fill=255)
 data=np.array(im);op=np.asarray(mask.filter(F.GaussianBlur(1.0))).astype('float32')/255;aa=data[:,:,3]/255;fade=np.clip((op-aa)/(1-aa+1e-8),0,1);data[:,:,:3]=np.uint8(data[:,:,:3]*(1-fade[...,None])+light(ar)*fade[...,None]);data[:,:,3]=np.uint8(255*np.maximum(aa,op));I.fromarray(data).save(a/(k+'.png'))
def cleanflowers():
 for k in ['red','pink']:
  original=I.open(old/'assets'/(k+'rose.png')).convert('RGBA');v=np.array(original);rgb=v[:,:,:3].astype(float);op=v[:,:,3]/255;mi=rgb.min(2);sat=rgb.max(2)-mi
  # Use the original full soft silhouette: pale roses and cream petals keep their coverage.
  m=np.uint8(op>.38);di=cv2.distanceTransform(m,cv2.DIST_L2,5);al=np.minimum(op,np.clip((di-.65)/2.25,0,1))
  # Replace white-matted edge color from the nearest uncontaminated point on the same petal.
  core=(di>6)&(op>.94);_,near=distance_transform_edt(~core,return_indices=True);inside=rgb[tuple(near)];blend=np.clip((6.4-di)/4.2,0,1)[...,None]
  out=np.uint8(np.clip(rgb*(1-blend)+inside*blend,0,255));res=I.fromarray(out).convert('RGBA');res.putalpha(I.fromarray(np.uint8(al*255)));res.save(a/(k+'rose.png'))
def blend_tail(key,i,b,which):
 initial=I.open(old/'assets'/(key+'.png')).convert('RGBA');x0,y0=off[key];left=max(0,x0-round(b[0]*3));canvas=I.new('RGBA',(initial.width+left,initial.height));canvas.paste(initial,(left,0));x0-=left
 raw=src(1066,i).crop(tuple(int(t*3) for t in b));v=np.asarray(raw).astype('float32');l=v@np.float32([.32,.56,.12]);Y,X=np.indices(l.shape)/3;X+=b[0];Y+=b[1];sz=raw.size;dx=int(b[0]*3)-x0;dy=int(b[1]*3)-y0;part=np.array(canvas.crop((dx,dy,dx+sz[0],dy+sz[1]))).astype('float32')
 def smoothstep(z):z=np.clip(z,0,1);return z*z*(3-2*z)
 hp=l-cv2.GaussianBlur(l,(0,0),1.75)
 if which=='favor':
  # Outline of the fold; the left free filament is a separate strand, not a triangular sheet.
  pts=[(129,308),(134,317),(141,323),(148,329),(155,333),(166,338),(178,342),(187,343.3),(179,344),(174,346.6),(166,349.1),(154,352.8),(145,356),(136,359.6),(132,362),(127,361),(123,359),(118.3,351.6),(122,352.5),(130,354),(136,354),(138,341),(141,330),(137,325),(132,318)]
  shape=matte_poly(sz,b,pts,1.5)
  # Source-derived narrow seam isolation also retains its loose fibers.
  bands=I.new('L',sz);bd=D.Draw(bands)
  for points,wi in [([(108.6,324.7),(111.5,333.5),(115.9,344.8),(118.9,351.4),(122.3,356.7),(127.5,360.8),(131.8,362),(135.4,359),(137.1,349),(138.4,340),(141.3,332),(145,325)],20), ([(140,325.6),(152,332.5),(165,337.4),(177,341.6),(187,343.2)],15)]:
   bd.line([((xx-b[0])*3,(yy-b[1])*3) for xx,yy in points],fill=255,width=wi,joint='curve')
  band=np.asarray(bands.filter(F.GaussianBlur(2.2)))/255
  # Thin hems are brighter than their immediate local background in the original.
  local=cv2.morphologyEx(l,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(21,21)))
  signal=np.clip((l-local-1)/75,0,.97)
  alpha=np.maximum(shape*(.19+.32*np.clip((l-109)/73,0,1)) + shape*np.clip(hp/45,-.1,.28), band*signal)
  mix=smoothstep((Y-315)/9)*smoothstep((184-X)/3)
  shade=np.clip(230+hp*.6+signal*14,180,253)
 else:
  # True smooth contours through the photographed selvage and the frayed tip.
  lx=PchipInterpolator([347,366,385,399,413,420,430,439,450,457,462,469,475,479],[112,94,77,66,58,54,47,45,46,72,77,88,98,101],extrapolate=True)
  rx=PchipInterpolator([347,367,391,412,431,445,456,466,475,479],[149,146.7,145.3,143.5,139,132.1,122,112,100,101],extrapolate=True)
  lo=lx(np.clip(Y,347,479));hi=rx(np.clip(Y,347,479));edge=np.minimum(X-lo,hi-X)
  inside=smoothstep((edge+.35)/1.6)*smoothstep((477.7-Y)/2.8)
  # Low-frequency transmittance varies only with the physical width. The micro-weave comes from the photograph.
  rxnorm=(X-lo)/np.maximum(hi-lo,1)
  base=.29+.10*np.clip(rxnorm,0,1)+.065*np.cos(np.clip(rxnorm,0,1)*6+.35)
  notch=abs(Y-(458.1-.525*X));tex=hp*np.clip((notch-.65)/2,0,1)
  alpha=inside*np.clip(base+tex/86,.05,.8)
  across=matte_poly(sz,b,[(113,347),(89,363),(61,397),(48,417),(33,433),(28,450),(17,464),(15,476),(48,465),(72,462),(91,475),(108,479),(145,443),(155,398),(156,347)],4)
  # Only fiber details may extend beyond the traced edge, not the original desk line.
  loose=np.clip((tex-1.7)/57,0,.82)*across
  seam=np.exp(-(np.abs(edge)/2.5)**2)*np.clip((tex-1)/28,0,.88)*across
  alpha=np.maximum.reduce([alpha,loose,seam])
  mix=smoothstep((Y-352)/15)
  shade=np.clip(232+tex*.7,177,254)
 for j,t in enumerate([1,.985,.995]):part[:,:,j]=part[:,:,j]*(1-mix)+shade*t*mix
 part[:,:,3]=part[:,:,3]*(1-mix)+np.clip(alpha,0,1)*255*mix
 canvas.paste(I.fromarray(np.uint8(part)),(dx,dy));canvas.save(a/(key+'.png'))
if __name__=='__main__':
 paper('pink',9,[(184,214),(213,206),(250,202),(300,200),(355,201),(403,207),(463,220),(354,651),(327,664),(293,674),(277,665),(256,644)])
 paper('red',5,[(157,221),(209,214),(262,209),(308,209),(366,212),(409,216),(447,222),(356,640),(334,651),(300,662),(272,656),(246,640)])
 cleanflowers()
 blend_tail('favor',1,(102,308,189,367),'favor')
 blend_tail('gifts',9,(15,347,159,490),'gifts')

