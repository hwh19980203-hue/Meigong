from pathlib import Path
p=Path('tmp/976-gimp/build.py');t=p.read_text('utf-8-sig')
t=t.replace('(254,570,(108,541,196,637)),(558,1009,','(254,742,(108,541,196,637)),(730,1009,')
t=t.replace('tx=[108,120,116,115]','tx=[127,144,127,132]')
t=t.replace('c=canvas();old.standing(c,kit(v,food,studio),x,y,h,angle,(1,.008,1.01),antialias=True);s.layer(n,c,filter=True)',"""c=canvas()
 if studio:
  k=h/1260; old.multiply_shadow(c,(x-68*k,y-8*k,155*k,18*k),.24,7*k)
  c.alpha_composite(old.transformed(kit(v,False,True),(260,1241),(x,y),h,angle))
 else:old.standing(c,kit(v,food,False),x,y,h,angle,(1,.008,1.01),antialias=True)
 s.layer(n,c,filter=True)""")
t=t.replace('(195,1509,871,-2),(372,1478,922,0),(572,1501,772,-1),(755,1468,735,1),(949,1484,770,-1),(1122,1472,751,0),(1320,1488,751,-1),(1480,1473,722,0)','(197,1508,856,-2),(377,1430,868,0),(565,1514,701,-1),(752,1442,703,1),(932,1510,689,-1),(1113,1440,700,0),(1294,1510,693,-1),(1451,1437,639,0)')
t=t.replace("cy=717;img=", "cy=765;img=").replace("('st','Holiday sticker','4.5 cm / 1.77 in','3 cm / 1.18 in',350)","('st','Holiday sticker','4.5 cm / 1.77 in','3 cm / 1.18 in',350)").replace('1166,1514,1166','1191,1514,1191').replace("i%2==0 else '#8a4939'","i%2==0 else '#8a4939'")
t=t.replace('(1049,665),865,-57','(1118,706),785,-43').replace('(698,958),982,-39','(594,881),840,-37')
t=t.replace('(195,1134,907,9)','(260,1134,807,5)').replace('(396,1116,920,2)','(422,1116,888,2)')
start=t.index(' x0,y0,side=45,140,1310');end=t.index(' foot(s);s.finish()',start)
t=t[:start]+''' frames=[(0,0,1030,1528,(213,174,573,708)),(1044,0,556,1528,(695,83,1239,1578))]
 c=canvas('#f3e3c9')
 for ox,oy,ww,hh,box in frames:
  c.alpha_composite(plate0.crop(box).resize((ww,hh),L).convert('RGBA'),(ox,oy))
 bg(s,c)
 props=[(245,550,247),(416,550,247),(582,549,245),(775,545,246),(938,552,247),(330,598,309),(485,610,330),(675,603,319),(846,607,335),(1012,593,298)]
 for ix,(ox,oy,ww,hh,box) in enumerate(frames):
  k=ww/(box[2]-box[0])
  for j,(x,y,h) in enumerate(props):
   xx=(x-box[0])*k+ox; yy=(y-box[1])*k+oy
   if xx<ox-130 or xx>ox+ww+140:continue
   lay=canvas();old.standing(lay,kit(j%4,True,False),xx,yy,h*k,[0,-1,1,0][j%4],(1,.018,1.03),antialias=True)
   cut=lay.crop((ox,oy,ox+ww,oy+hh))
   s.layer(f'小车镜头 {ix+1} · 礼物管 {j+1}',cut,(ox,oy),filter=True)
'''+t[end:]
p.write_text(t,encoding='utf-8')
