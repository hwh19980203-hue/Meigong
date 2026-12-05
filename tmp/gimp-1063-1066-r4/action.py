from setup import *
s=(p/'layout.py').read_text(encoding='utf8')
start=s.index("    if not pink:\n     ar=np.array(panel)");end=s.index("    hh=round",start)
s=s[:start]+"""    # Extend the actual wood surface below the original photo. The original stem and apron remain intact.
    more=I.new('RGB',(1600,1412));more.paste(panel,(0,0));more.paste(O.flip(panel.crop((0,1198,1600,1305))),(0,1305));add(more,0,0,'花艺师与手持鲜花 · 使用场景')
    sx,sy,sb=(566,397,605) if pink else (368,466,669)
"""+s[end:]
s=s.replace("76,1345,85,'Georgia Regular',wine)", "76,1345 if slot==3 else 1416,85 if slot==3 else 67,'Georgia Regular',wine)").replace("80,1467,47,'Calibri Regular',ink)", "80,1467 if slot==3 else 1510,47 if slot==3 else 43,'Calibri Regular',ink)")
(p/'layout.py').write_text(s,encoding='utf8')

