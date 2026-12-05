from pathlib import Path
import json, os, traceback
from gi.repository import Gio,Gegl
root=Path('D:/黑伞美工');w=root/'tmp/1071-main/gimp-r21'
job=root/'output/amazon-image-jobs/1071-24套2027羊年项链'; prior=sorted((job/'R18-七图审阅').glob('*.jpg'))
dest=job/'R21-按开发文档重做七图'; dest.mkdir(exist_ok=True)
archive=w/'render';archive.mkdir(exist_ok=True)
sources=dest/'GIMP分层源稿';sources.mkdir(exist_ok=True)
spec=json.loads((w/'layers.json').read_text(encoding='utf-8'))
def file(p):return Gio.File.new_for_path(str(p))
def render(n):
 name=prior[n-1].name
 img=Gimp.Image.new(1600,1600,Gimp.ImageBaseType.RGB)
 img.undo_disable()
 for item in spec[str(n)]:
  if 'file' in item:
   lay=Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE,img,file(item['file']));assert lay
   lay.set_name(item['name'])
  else:
   font=Gimp.Font.get_by_name(item['font'])
   if not font:raise ValueError(item['font'])
   lay=Gimp.TextLayer.new(img,item['text'],font,item['size'],Gimp.Unit.pixel())
  assert img.insert_layer(lay,None,0)
  if 'text' in item:assert lay.set_color(Gegl.Color.new(item['color']))
  x=item['x']
  if item.get('align')=='center':x-=round(lay.get_width()/2)
  lay.set_offsets(x,item['y'])
 img.set_color_profile(Gimp.ColorProfile.new_rgb_srgb())
 img.undo_enable()
 p=sources/(prior[n-1].stem+'.xcf')
 assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,img,file(p)),p
 # Explicit high-quality full-colour JPEG export by GIMP.
 proc=Gimp.get_pdb().lookup_procedure('file-jpeg-export');cfg=proc.create_config()
 for key,val in [('run-mode',Gimp.RunMode.NONINTERACTIVE),('image',img),('file',file(archive/name)),('quality',.97),('include-color-profile',True)]:
  cfg.set_property(key,val)
 result=proc.run(cfg)
 assert result.index(0)==Gimp.PDBStatusType.SUCCESS,(name,result.index(0))
 img.delete()
 check=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,file(p))
 assert len(check.get_layers())==len(spec[str(n)])
 if n==2:assert sum(ly.is_text_layer() for ly in check.get_layers())==sum('text' in item for item in spec['2'])
 check.delete()
with (w/'render-status.txt').open('w',encoding='utf-8') as f:
 try:
  selected=os.environ.get('GIMP_REVIEW_PAGES','1234567')
  for n in map(int,selected):
   render(n);print(n,'OK',file=f,flush=True)
 except BaseException:
  traceback.print_exc(file=f);raise

