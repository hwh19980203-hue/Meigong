from pathlib import Path
from PIL import Image as I,ImageDraw as D,ImageOps as O
p=Path(__file__).parent;env=Path('raw/assets/generated/1063-1066-GIMP/环境')
for k,num,idx in [('花艺环境',3,4),('书写台面',2,3),('花艺环境',3,0),('书写台面',2,2)]:
 im=I.open(next(env.glob('*'+k+'*')));w,h=im.size;c=idx%num;r=idx//num
 im=im.crop((round(w*c/num)+8,round(h*r/num)+8,round(w*(c+1)/num)-8,round(h*(r+1)/num)-8));im=O.fit(im,(780,636));im.save(p/(k+str(idx)+'.jpg'))
for name,n,i,box in [('favor',1066,1,(91,280,202,373)),('gifts',1066,9,(25,329,177,503)),('pink',1063,9,(170,190,466,430)),('side',1066,13,(0,0,600,800)),('empty',1066,8,(392,142,574,366))]:
 im=O.exif_transpose(I.open(next((Path('D:/黑伞美工知识库')/str(n)/'实拍图').glob(f'*-{i}.jpg'))));z=im.width/600
 im=im.crop(tuple(round(v*z) for v in box));im.thumbnail((690,690));d=D.Draw(im)
 for x in range(((box[0]+9)//10)*10,box[2],10 if name in ('favor','gifts') else 50):
  xx=round((x-box[0])/(box[2]-box[0])*im.width);d.text((xx,5),str(x),fill='yellow',stroke_width=1,stroke_fill='black')
 for y in range(((box[1]+9)//10)*10,box[3],10 if name in ('favor','gifts') else 50):
  yy=round((y-box[1])/(box[3]-box[1])*im.height);d.text((1,yy),str(y),fill='yellow',stroke_width=1,stroke_fill='black')
 im.save(p/(name+'.jpg'))

