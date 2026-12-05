from pathlib import Path
p=Path(__file__).parent
s=(p/'master.py').read_text(encoding='utf-8-sig').replace('393,146 410,154 412,225','393,146 408,148 418,156 419,225')
(p/'master.py').write_text(s,encoding='utf8')
exec(s.split('kraft=[')[0]+s[s.index('subjects=['):s.index('for ent in subjects:')]+ '\npvc(*subjects[0])')
s=(p/'layout.py').read_text(encoding='utf-8-sig')
s=s.replace("if sh:shadow(cx,base-3,im.width*.77,max(9,im.height*.043))",'''if sh:
  if k in ('heart','squad','gifts','rainbow','favor','be','roll','fill'):
   # Follow the perspective of the photographed bottom rather than placing a level ellipse underneath.
   w,h=im.size;alpha=np.array(im.getchannel('A'));xx=np.arange(w)
   if k in ('heart','squad','gifts','rainbow','favor','be'):
    samples={'heart':(.248,.888,.905,.996),'squad':(.246,.851,.845,.995),'gifts':(.300,.851,.884,.996),'rainbow':(.314,.888,.894,.995),'favor':(.194,.851,.847,.996),'be':(.035,.968,.966,.994)};left,by,right,ey=samples[k]
    x1=int(w*left);x2=int(w*right);y1=int(h*by);y2=int(h*ey)
    # Fit the actual alpha boundary locally along the photographed PVC hem.
    support=alpha>23;inds=np.where(support,np.arange(h)[:,None],-1).max(0)
    if x2>x1 and inds[x1:x2].min()>h*.71:
     y1=int(np.median(inds[x1+2:x1+max(5,int(.04*w))]));y2=int(np.median(inds[x2-max(5,int(.04*w)):x2-1]))
    pad=max(10,round(w*.06)); sm=I.new('L',(w+2*pad,h+2*pad));sd=D.Draw(sm);sd.line((x1+pad,y1+pad+1,x2+pad,y2+pad+1),fill=130,width=max(3,round(w*.012)))
    cm=sm.filter(F.GaussianBlur(max(1,w*.006)));soft=sm.filter(F.GaussianBlur(max(3,w*.024)));m=np.maximum(np.asarray(cm),np.asarray(soft));sha=I.new('RGBA',sm.size,(66,41,51));sha.putalpha(I.fromarray(m));add(sha,x-pad,y-pad,'沿实拍底缝接触影')
   else:shadow(cx,base-1,im.width*.78,max(7,im.height*.035),.17)
  else:shadow(cx,base-1,im.width*.56,max(5,im.height*.025),.21)''')
s=s.replace("""(7 if pink else 2,(133,205,475,381) if pink else (164,145,474,326),'Satin ribbon handle')""","""(3 if pink else 1,(225,211,385,314) if pink else (256,174,414,278),'Satin ribbon handle')""")
s=s.replace("""(4,(173,315,471,493),'Open base')""","""(4,(173,315,471,493),'Open base'),(4,(181,355,363,443),'Inside the sleeve')""")
s=s.replace('y=340+index*374','y=331+index*289').replace('(570,250),80,y);text(lab,80,y+256,52','(570,191),80,y);text(lab,80,y+194,49')
s=s.replace("fitobj(hue,1096,1225,545,800","fitobj(hue,1031,1225,500,800").replace('1450,415','1344,415').replace('1450,1228','1344,1228').replace('1437,415','1331,415').replace('1463,415','1357,415').replace('1437,1228','1331,1228').replace('1463,1228','1357,1228')
s=s.replace("1469,740,34,'Calibri Bold',wine","1458,730,51,'Calibri Bold',wine,'center'").replace("1461,791,31,'Calibri Regular',wine","1458,804,45,'Calibri Regular',wine,'center'").replace("1096,329","1031,329").replace("1096,1243","1031,1243")
s=s.replace("49,'Georgia Italic'","49,'Segoe Script Regular'").replace("51,'Georgia Italic'","49,'Segoe Script Regular'").replace("48,'Georgia Italic'","48,'Segoe Script Regular'")
s=s.replace('sceneplate(im,x,y,w,h,flip=pink and loc!=3);cx=',"""if idx==0:
     if pink:im=O.mirror(im)
     add(O.fit(im,(w,h),res,centering=(.5,1.)),x,y,'花市台面'); 
    else:sceneplate(im,x,y,w,h,flip=pink and loc!=3)
    cx=""")
s=s.replace("""  sceneplate(grid('闺蜜节环境',2,0),0,0,1600,1600)
  fitobj('squad',501,1280,696,764,True,'缎带礼袋 · 斜侧面');fitobj('heart',1126,1395,698,760,True,'爱心环款 · 正面印花')
  rect(0,0,1600,190,cream);text('Ready to gift',76,23,100,'Georgia Regular',wine)""","""  sceneplate(grid('闺蜜节环境',2,0),0,0,1600,1600)
  # Position a small gift card behind the real clear bag, visible above the crinkle paper.
  card=I.new('RGBA',(285,305));dd=D.Draw(card);dd.rounded_rectangle((2,2,281,302),radius=6,fill='#fff3df',outline='#dcc9ae',width=3);dd.text((38,18),'For you',font=FF.truetype('C:/Windows/Fonts/segoesc.ttf',43),fill='#963d5d');card=card.rotate(-7,resample=I.Resampling.BICUBIC,expand=True)
  add(card,454,776,'摆拍道具 · 贺卡');fitobj('heart',575,1220,838,850,True,'爱心环款 · 装卡示意')
  rect(1032,340,491,715,cream);sourcecard(1066,13,(130,138,557,556),(435,488),1060,368);text('Side view',1072,880,58,'Georgia Regular',wine)
  rect(0,0,1600,185,cream);text('Ready to gift',76,23,100,'Georgia Regular',wine);rect(0,1463,1600,137,cream);text('Styling idea  /  Greeting card shown for inspiration',800,1498,45,'Calibri Regular',ink,'center')""")
(p/'layout.py').write_text(s,encoding='utf8')

