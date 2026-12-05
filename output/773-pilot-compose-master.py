from pathlib import Path
from PIL import Image,ImageDraw
p=Path('output/amazon-image-jobs/773-20261127-input')
canvas=Image.new('RGBA',(1200,830))
for row, letters in enumerate(('+GOD+','+BLESS+','+GOD+','+BLESS+')):
 y=(32,210,430,608)[row]
 halfspan=465 if len(letters)==7 else 395
 draw=ImageDraw.Draw(canvas)
 points=[(x,round(y+45*(1-((x-600)/halfspan)**2))) for x in range(600-halfspan,601+halfspan)]
 draw.line(points,fill=(170,116,139,255),width=4)
 for index,letter in enumerate(letters):
  x=600+(index-(len(letters)-1)/2)*(119 if len(letters)==7 else 128)
  cut=Image.open(p/(('cross' if letter=='+' else letter)+'.png')).convert('RGBA')
  cut=cut.resize((round(cut.width*135/cut.height),135),Image.Resampling.LANCZOS)
  top=round(y+45*(1-((x-600)/halfspan)**2))-11
  canvas.alpha_composite(cut,(round(x-cut.width/2),top))
 bow=Image.open(p/'bow.png').convert('RGBA').transpose(Image.Transpose.ROTATE_180)
 bow=bow.resize((106,round(bow.height*106/bow.width)),Image.Resampling.LANCZOS)
 for x in (600-halfspan,600+halfspan):
  canvas.alpha_composite(bow,(x-bow.width//2,y-13))
canvas.save(p/'photo-double-set.png')
