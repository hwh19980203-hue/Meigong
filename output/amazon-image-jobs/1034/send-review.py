from pathlib import Path
from PIL import Image,ImageOps,ImageDraw,ImageFont
root=Path(__file__).parent
exec((root/'rework.py').read_text(encoding='utf8').split('if sys.argv')[0])
out=root/'飞书审阅';out.mkdir(exist_ok=True)
imgs=sorted((root/'逐图返工').glob('*.jpg'));assert len(imgs)==7
imgs[1]=root/'尺寸确认版'/'02-CCT-尺寸确认版.jpg'
board=Image.new('RGB',(3300,1850),'#faf7f5');bd=ImageDraw.Draw(board)
def cn(n):return ImageFont.truetype('C:/Windows/Fonts/msyh.ttc',n)
bd.text((56,23),'1034  /  蝾螈主题礼物 · 七图审阅',font=cn(55),fill='#492c3c')
for i,(path,name) in enumerate(zip(imgs,['首图 · Banana 平铺','尺寸 · 确认版','杯子细节 · 杯盖待核实','全套搭配','饰品细节','双包使用','母女赠礼'])):
    x=54+810*(i%4);y=130+853*(i//4)
    board.paste(ImageOps.fit(Image.open(path),(780,780)),(x,y))
    bd.text((x,y+785),f'{i+1:02}   {name}',font=cn(36),fill='#493540')
bd.text((2500,1210),'1034',font=cn(105),fill='#9b6277')
bd.text((2500,1370),'设计审阅版',font=cn(58),fill='#493540')
bd.text((2500,1480),'03 透明杯盖结构待实拍核对',font=cn(34),fill='#694556')
board.save(out/'1034-seven.jpg',quality=95);board.thumbnail((1100,620));board.save(out/'overview-preview.jpg')
new('#fbf8ef');d.rectangle((0,0,1600,226),fill='#204e50')
txt(66,40,'THE AXOLOTL COLLECTION     /     8-PIECE GIFT SET',31,'segoeuib','#d6e7ce')
txt(62,97,'The size handbook',93,'georgia','white')
d.rectangle((800,226,1600,1510),fill='#f0f3eb')
def title(x,s):txt(x,270,s,54,'georgia','#23494a')
title(58,'Everyday essentials');title(848,'Little accessories')
def row(x,y,a,name,desc,metric,imperial):
    d.line((x,y,x+704,y),fill='#9db0a5',width=2)
    obj(a,x+2,y+15,178,203)
    txt(x+211,y+27,name,40,'segoeuib','#193f41');txt(x+212,y+86,desc,30,'segoeui','#466866')
    txt(x+212,y+139,metric,38,'segoeuib','#243738');txt(x+212,y+200,imperial,31,'segoeui','#344e4d')
for i,(a,n,s,cm,inch) in enumerate([(box,'Gift box','Closed box · L × W × H','21 × 16 × 10 cm','8.27 × 6.30 × 3.94 in'),(tilted,'Canvas tote','Bag body · W × H','35 × 40 cm','13.78 × 15.75 in'),(pouch,'Makeup bag','Bag · W × H','23 × 15 cm','9.06 × 5.91 in'),(cup,'12 oz tumbler','Cup body · H × W','12 × 8.5 cm','4.72 × 3.35 in')]):row(52,370+280*i,a,n,s,cm,inch)
pend=neck.crop((0,int(neck.height*.842),neck.width,neck.height));pend=pend.crop(pend.getbbox())
for i,(a,n,s,cm,inch) in enumerate([(key,'Keychain','With clasp · H × W','12 × 5.5 cm','4.72 × 2.17 in'),(pend,'Necklace','Heart pendant · W × H','2.5 × 2.5 cm','0.98 × 0.98 in'),(ear,'Drop earrings','One earring · H × W','4 × 2.5 cm','1.57 × 0.98 in')]):row(840,370+260*i,a,n,s,cm,inch)
d.line((840,1150,1544,1150),fill='#9db0a5',width=2);obj(brace,842,1190,184,174)
txt(1052,1170,'Bracelet',40,'segoeuib','#193f41')
for j,line in enumerate(['Charm diameter: 2.5 cm / 0.98 in','Charm thickness: 1 cm / 0.39 in','Square backing card:','7.5 cm / 2.95 in per side']):
    txt(1052,1232+j*53,line,29,'segoeui','#263f3c')
txt(56,1533,'Approximate measurements. Photos are not shown to a common scale.',29,'segoeui','#446563')
save('1034-size-B');im.thumbnail((850,850));im.save(out/'size-B-preview.jpg',quality=94)
