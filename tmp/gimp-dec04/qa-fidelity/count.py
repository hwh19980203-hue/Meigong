from pathlib import Path
import cv2, numpy as np
from PIL import Image
root=Path('D:/黑伞美工/output/GIMP-1063与1066')
for d in sorted(root.glob('1063-*')):
 pp=list(d.glob('01*.jpg'))
 if not pp:continue
 im=np.asarray(Image.open(pp[0])).astype('int16');fg=np.uint8(((im[:,:,0]-im[:,:,2])>16)&(im[:,:,0]<253))
 n,l,stats,cent=cv2.connectedComponentsWithStats(cv2.morphologyEx(fg,cv2.MORPH_CLOSE,np.ones((3,3),np.uint8)))
 components=[(np.rint(xy).astype(int).tolist(),ar[4]) for ar,xy in zip(stats[1:],cent[1:]) if ar[4]>400 and ar[3]>55 and ar[2]>20]
 rows={}
 for (x,y),area in components:
  if area>100000:continue
  row=round(y/100);rows.setdefault(row,0);rows[row]+=1
 print(d.name,len(components),rows)
