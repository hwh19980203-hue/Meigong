from scene import *
def fullneck(im,center,scale,angle):
 photo=r11['attachment_gold'](Image.open(root/'necklace-27-r3.png').convert('RGBA'))
 # Photographic transparent shell reflects the surface and the scene's warm window fill.
 arr=np.asarray(photo).copy();Y=np.indices(arr.shape[:2])[0]
 R,G,B=arr[:,:,:3].astype(float).transpose(2,0,1)
 edge=(Y>1240)&((R-B)<26)&(R>110)
 clear=np.clip((35-(R-B))/22,0,1)*np.clip((R-115)/82,0,1)*(Y>1240)
 arr[:,:,3]=np.uint8(arr[:,:,3]*(1-.72*clear))
 photo=Image.fromarray(arr)
 r7['anchor'](im,photo,(109,1405),center,scale,angle,.20,max(3,round(8*scale)))
def tabletop():
 im=baseimg(3);a=np.array(im.convert('RGB'));r,g,b=a.astype(float).transpose(2,0,1)
 yy,xx=np.indices(r.shape)
 red=(r>g*1.18+4)&(b>g*.76)&(xx<512)&(yy>105)
 red&=~((xx<95)&(yy>680)&(yy<851))
 m=cv2.dilate(np.uint8(red)*255,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(23,23)))
 # Match both the removed cord and its broad cast shadows to the surrounding unmarked wood grain.
 m=cv2.dilate(m,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(47,49)))
 field=a[923:1024,:,:].astype(float)
 pattern=np.concatenate([field,field[::-1]],axis=0)
 newwood=pattern[(np.arange(1024)*.73).astype(int)%len(pattern)]
 # The top end of the wood is more brightly illuminated.
 newwood+=((1-np.arange(1024)/1024)[:,None,None]*np.array([22,19,17]))
 k=cv2.GaussianBlur(m.astype(float)/255,(0,0),5)[:,:,None]
 clean=np.uint8(np.clip(a*(1-k)+newwood*k,0,255))
 im=Image.fromarray(clean).convert('RGBA')
 cover(im,baseimg(3),[(466,627),(462,601),(477,569),(489,537),(496,525),(516,522),(519,546),(503,581),(514,626),(494,635)],2.5)
 realcap(im,(491,596),(37,45),-12,(23,26))
 realcap(im,(968,625),(35,43),3,(24,27))
 stamp(im,(739,547),(258,259),-3)
 fullneck(im,(214,765),.80,17)
 fullneck(im,(402,627),.75,13)
 preview(3,im)
def packing():
 im=baseimg(4); orig=im.copy()
 # Clear the lower section of the two temporary cords down to the actual bag rim.
 a=np.array(orig.convert('RGB')); R,G,B=a.astype(float).transpose(2,0,1)
 y,x=np.indices(R.shape)
 possible=(y>=185)&(y<=375)&(x>483)&(x<614)&(np.abs(x-(495+(y-185)*.54))<32)
 band=np.uint8(possible&(G<.61*R)&(B<.68*R))*255
 band=cv2.dilate(band,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(11,11)))
 clean=cv2.inpaint(a,band,6,cv2.INPAINT_TELEA);im=Image.fromarray(clean).convert('RGBA')
 charm(im,(494,184),125,21,1.02,.16)
 # The lower part of the pendant passes behind the open gold rim and the holder's hand.
 cover(im,orig,[(480,415),(502,399),(538,381),(571,369),(607,351),(648,333),(689,313),(719,305),(756,356),(790,438),(784,500),(472,514)])
 # Rear side of the adjustable loop curves around with no second pendant.
 heal(im,[(316,574),(338,570),(343,601),(337,609),(319,605)],.5)
 d=ImageDraw.Draw(im);d.line([(320,569),(322,577),(326,581),(330,578),(332,568)],fill=(99,22,19),width=6,joint='curve')
 # Match the table necklace perspective to its shallow angle against linen.
 heal(im,[(467,901),(489,902),(505,913),(505,928),(490,935),(467,926)],.5)
 charm(im,(464,908),125,78,1.015,.25)
 # Restore the clean inner lip, where the filler cord originally crossed the gold fabric.
 fold=np.array(im.convert('RGB'));y,x=np.indices(fold.shape[:2])
 patch=(x>576)&(x<610)&(y>350)&(y<382)&(fold[:,:,1].astype(float)<fold[:,:,0]*.48)
 m=cv2.dilate(np.uint8(patch)*255,np.ones((3,3),np.uint8))
 if np.any(m): im.paste(Image.fromarray(cv2.inpaint(fold,m,3,cv2.INPAINT_TELEA)),(0,0),Image.fromarray(m))
 realcap(im,(479,738),(36,42),0,(24,24))
 realcap(im,(874,570),(36,45),17,(25,28))
 stamp(im,(712,607),(220,224),24)
 preview(4,im)
def wearing():
 im=baseimg(5)
 heal(im,[(507,730),(527,728),(532,749),(526,764),(509,765),(502,750)],.5)
 charm(im,(517,729),83,-1,1.015,.24)
 realcap(im,(641,530),(24,29),-5,(15,16))
 realcap(im,(869,521),(26,28),3,(15,17))
 stamp(im,(751,490),(133,139),1)
 preview(5,im)
def reunion():
 im=Image.open(next(assets.glob('*-receiving-07.jpg'))).convert('RGBA')
 heal(im,[(916,632),(923,630),(925,638),(931,634),(937,632),(940,637),(933,652),(928,659),(920,656)],.4)
 # Continue both fine red braids to a single shared upper knot.
 d=ImageDraw.Draw(im)
 d.line([(920,631),(921,636),(923,642),(925,646)],fill=(102,34,32),width=4,joint='curve')
 d.line([(936,634),(933,637),(929,642),(925,646)],fill=(93,28,24),width=4,joint='curve')
 charm(im,(925,644),66,-2,1.02,.24)
 stamp(im,(536,610),(118,123),1)
 realcap(im,(435,670),(20,24),-7,(12,15))
 realcap(im,(630,660),(18,23),5,(12,15))
 preview(7,im)
if __name__=='__main__':reunion()
