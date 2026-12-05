from pathlib import Path
import shutil
import json
import numpy as np
from PIL import Image,ImageEnhance
p=Path('output/amazon-image-jobs/773-20261127-input')
target=p/'neutralized'
target.mkdir(exist_ok=True)
for f in p.glob('*.png'):
 if f.name=='photo-double-set.png':
  continue
 with Image.open(f) as cut:
  if f.stem=='bow':
   shutil.copyfile(f,target/f.name)
   continue
  a=np.array(cut)
  frame=a[int(cut.height*.18):int(cut.height*.7),int(cut.width*.21):int(cut.width*.79),:3].astype(float)
  paper=np.median(frame[frame.max(axis=2)-frame.min(axis=2)<=np.percentile(frame.max(axis=2)-frame.min(axis=2),65)],axis=0)
  rgb=a[:,:,:3].astype(float)
  gray=rgb @ [0.299,.587,.114]
  adjusted=rgb+np.array([237,234,232])-paper
  neutral=adjusted @ [.299,.587,.114]
  a[:,:,:3]=np.clip(adjusted+(adjusted-neutral[:,:,None])*.23,0,255)
  Image.fromarray(a).save(target/f.name)
script=Path('output/773-pilot-compose-master.py').read_text(encoding='utf-8-sig')
exec(script.replace('773-20261127-input\'','773-20261127-input/neutralized\''))
job=json.loads((target.parent/'job.json').read_text(encoding='utf8'))
job['job_id']='773-20261127-pilot-v2'
job['master']=str((target/'photo-double-set.png').resolve())
job['scene']['center']=[.52,.425]
(target/'job.json').write_text(json.dumps(job,indent=2,ensure_ascii=False),encoding='utf8')

