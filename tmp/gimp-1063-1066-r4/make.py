from setup import *
import sys
s=(old/'layout.py').read_text(encoding='utf-8-sig')
s=s[:s.index('flowers=I.open')]+s[s.index('templates={}'):]
s=s.replace("fitobj(hue,436,1364,782,1180","fitobj(hue,436,1364,782,1180") 
s=s.replace("(3 if pink else 1,(225,211,385,314) if pink else (256,174,414,278),'Satin ribbon handle'),(9 if pink else 5,(195,197,382,257) if pink else (169,207,361,264),'Kraft paper rim'),(4,(173,315,471,493),'Open base'),(4,(181,355,363,443),'Inside the sleeve')", "(3 if pink else 1,(152,719,331,780) if pink else (164,662,352,731),'Ribbon handle'),(7 if pink else 2,(140,214,452,336) if pink else (124,192,410,297),'Satin bow'),(9 if pink else 5,(191,177,402,248) if pink else (177,184,390,256),'Kraft paper rim'),(4,(165,329,480,485),'Open base')")
s=s.replace("""   sceneplate(s,0,0,1600,1305); cx=(1100 if slot==3 else (500 if pink else 1000));bouq(hue,cx,1220,470 if slot==3 else 544)
   text('A bouquet for two' if slot==3 else 'At the flower studio',76,1345,85,'Georgia Regular',wine)
   text('30 cm tall   /   20 cm at the top   /   10 cm at the base' if slot==3 else 'Kraft paper with '+('blush' if pink else 'red')+' satin ribbon',80,1467,47,'Calibri Regular',ink)""","""   if slot==3:
    sceneplate(s,0,0,1600,1305);bouq(hue,1100,1220,470)
   else:
    # The photographed sleeve sits beneath the held stem. The mouth occludes the inserted length.
    panel=O.fit(s,(1600,1305),res)
    if not pink:
     ar=np.array(panel);mask=np.zeros(ar.shape[:2],np.uint8)
     def coords(points):return np.int32([(round(x*1600/780),round(y*1305/636)) for x,y in points])
     cv2.polylines(mask,[coords([(270,414),(296,438),(327,468),(351,485),(370,507),(399,544)])],False,255,20,cv2.LINE_AA)
     cv2.fillPoly(mask,[coords([(303,461),(326,454),(348,442),(359,445),(364,453),(359,468),(344,482),(348,494),(335,487),(322,478)])],255)
     cv2.fillPoly(mask,[coords([(346,493),(363,483),(371,487),(370,504),(365,517)])],255)
     panel=I.fromarray(cv2.inpaint(ar,mask,7,cv2.INPAINT_TELEA))
    add(panel,0,0,'花艺师与手持鲜花 · 使用场景')
    sx,sy,sb=(566,397,600) if pink else (273,418,609)
    hh=round((sb-sy)*1305/636);fitobj(hue,sx*1600/780,sb*1305/636,1000,hh,True,'本款实拍 · 袋口遮住正在插入的花茎')
   text('A bouquet for two' if slot==3 else 'Arrange the stems',76,1345,85,'Georgia Regular',wine)
   text('30 cm tall   /   20 cm at the top   /   10 cm at the base' if slot==3 else 'Slide the stems into the open sleeve.',80,1467,47,'Calibri Regular',ink)""")
s=s.replace("'In the entryway'","'On the entry table'").replace("tw=[520,365,380]","tw=[520,365,430]")
s=s.replace("sceneplate(grid('书写台面',2,1 if pink else 0),0,0,1600,1600);bouq(hue,466,1420,694)","sceneplate(grid('书写台面',2,1 if pink else 0),0,0,1600,1600);bouq(hue,466,1420,694,False)")
# Broader tonal separation on the smallest bag in the six pack: empty view remains the original design.
s=s.replace("sceneplate(grid('闺蜜节环境',2,0),0,0,1600,1600)","add(I.open(r'D:/黑伞美工/tmp/gimp-dec04/card-room.png'),0,0,'粉色平桌与自然光')")
i=s.index("  card=I.new(");j=s.index(" if no==3:",i)
s=s[:i]+"""  add(I.open(r'D:/黑伞美工/tmp/gimp-dec04/card-prop.png'),561,331,'摆拍道具 · 贺卡');fitobj('heart',575,1308,838,850,True,'爱心环款 · 装卡示意')
  rect(1000,223,549,1152,cream)
  full=detail(1066,5,(99,193,465,609),(471,489));add(full,1039,260,'实拍5 · 完整空袋斜侧照');text('Unfilled bag',1046,755,50,'Georgia Regular',wine)
  # The open side fold, seam and its lower corner are all visible in this photograph.
  sourcecard(1066,13,(57,37,574,637),(471,371),1039,857)
  text('Side gusset',1046,1232,50,'Georgia Regular',wine);text('8 cm / 3.15 in deep',1048,1301,38,'Calibri Regular',ink)
  rect(0,0,1600,185,cream);text('Ready to gift',76,23,100,'Georgia Regular',wine);rect(0,1463,1600,137,cream);text('Styling idea  /  Greeting card not included',800,1498,45,'Calibri Regular',ink,'center')
"""+s[j:]
s=s.replace("full=detail(1066,5,(99,193,465,609),(471,489));add(full,1039,260", "full=detail(1066,5,(70,187,492,625),(471,489));add(full,1039,260")
(p/'layout.py').write_text(s,encoding='utf8')
g=(old/'gimp.py').read_text(encoding='utf-8-sig').replace('/tmp/gimp-dec04','/tmp/gimp-1063-1066-r4').replace("/output/GIMP-1063与1066'","/output/GIMP-1063与1066-R4'")
(p/'gimp.py').write_text(g,encoding='utf8')
(p/'build.ps1').write_text((old/'build.ps1').read_text(encoding='utf-8-sig').replace('tmp/gimp-dec04','tmp/gimp-1063-1066-r4'),encoding='utf-8-sig')

