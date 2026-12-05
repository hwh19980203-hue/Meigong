from setup import *
r=(p/'refine.py').read_text(encoding='utf8').replace("np.exp(-(np.maximum(edge,0)/2.5)**2)*np.clip((tex+2)/28","np.exp(-(np.abs(edge)/2.5)**2)*np.clip((tex-1)/28")
(p/'refine.py').write_text(r,encoding='utf8')
import refine
refine.blend_tail('gifts',9,(15,347,159,490),'gifts')
s=(p/'layout.py').read_text(encoding='utf8')
s=s.replace('(140,214,452,336) if pink else (124,192,410,297)','(114,255,470,374) if pink else (107,251,473,373)')
s=s.replace("y=331+index*289;sourcecard(1063,pic,box,(570,191),80,y);text(lab,80,y+194,49,'Calibri Regular',ink)","""y=331+index*289
   if index==2:
    u=prop(hue);uox,uoy=json.loads((p/'offsets.json').read_text())[hue];imcard=I.new('RGBA',(1800,2400),'#f1e5df');imcard.alpha_composite(u,(uox,uoy));tile=imcard.crop(tuple(int(b*3) for b in box));add(O.fit(tile,(570,191),res),80,y,'实拍袋口与牛皮纸')
   else:sourcecard(1063,pic,box,(570,191),80,y)
   text(lab,80,y+194,49,'Calibri Regular',ink)""")
s=s.replace("panel=I.fromarray(cv2.inpaint(ar,mask,7,cv2.INPAINT_TELEA))","""cv2.fillPoly(mask,[coords([(248,398),(279,390),(319,421),(343,430),(373,432),(381,438),(387,469),(376,486),(390,499),(418,537),(416,548),(386,550),(365,526),(335,509),(308,486),(275,453),(255,424)])],255)
     panel=I.fromarray(cv2.inpaint(ar,mask,15,cv2.INPAINT_TELEA))""")
# Natural directional cloth shadow in the overhead scene, below both real objects.
s=s.replace("(p/'manifest.json').write_text(", """for code,ent in templates.items():
 if not code.startswith('1063-') or not code.endswith('-04'):continue
 layers=ent['layers'];obj=[v for v in layers if v.get('name','') in ('玫瑰使用道具','本款花袋','平铺实拍 · 可手写')]
 layer=I.new('L',(1600,1600))
 for v in obj:
  ob=I.open(v['file']).convert('RGBA');mask=ob.getchannel('A');layer.paste(mask,(v['x']+10,v['y']+17))
 shade=I.new('RGBA',(1600,1600),(64,30,32));shade.putalpha(layer.filter(F.GaussianBlur(15)).point(lambda z:round(z*.22)));f=layout/code/'real-desk-shadow.png';shade.save(f);layers.insert(2,dict(file=str(f),x=0,y=0,name='纸面与桌面接触影'))
(p/'manifest.json').write_text(""")
(p/'layout.py').write_text(s,encoding='utf8')

