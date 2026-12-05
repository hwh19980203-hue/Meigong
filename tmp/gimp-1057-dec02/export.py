from pathlib import Path
import json,os,traceback
from gi.repository import Gio,Gegl
p=Path('D:/黑伞美工/tmp/gimp-1057-dec02')
out=Path('D:/黑伞美工/output/GIMP重制-1057与976/1057');out.mkdir(exist_ok=True,parents=True)
def export_all():
 manifest=json.loads((p/'spec.json').read_text(encoding='utf8'))
 stats=[]
 for n,entry in manifest.items():
  if os.environ.get('ONLY1057') and n not in os.environ['ONLY1057'].split(','):continue
  im=Gimp.Image.new(1600,1600,Gimp.ImageBaseType.RGB);im.undo_disable();im.set_color_profile(Gimp.ColorProfile.new_rgb_srgb())
  count=0
  for l in entry['layers']:
   if 'file' in l:
    ly=Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE,im,Gio.File.new_for_path(l['file']));assert im.insert_layer(ly,None,0);ly.set_name(l['name'])
    ly.set_composite_space(Gimp.LayerColorSpace.RGB_NON_LINEAR);ly.set_offsets(l['x'],l['y'])
    if l.get('sharp'):
     f=Gimp.DrawableFilter.new(ly,'gegl:unsharp-mask','纱线与纸面微反差');config=f.get_config();config.set_property('std-dev',1.05);config.set_property('scale',.19);config.set_property('threshold',.012);f.update();ly.append_filter(f)
   else:
    font=Gimp.Font.get_by_name(l['font']);assert font,l['font'];ly=Gimp.TextLayer.new(im,l['text'],font,l['size'],Gimp.Unit.pixel());assert im.insert_layer(ly,None,0);ly.set_color(Gegl.Color.new(l['color']));ly.set_offsets(l['x']-ly.get_width()//2 if l['align']=='center' else l['x'],l['y']);ly.set_name(l['text'])
   count+=1
  im.undo_enable(); stem='%02d-%s'%(int(n),entry['title']);xcf=out/(stem+'.xcf');jpg=out/(stem+'.jpg')
  assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,im,Gio.File.new_for_path(str(xcf))),xcf
  im.delete(); check=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,Gio.File.new_for_path(str(xcf)));assert len(check.get_layers())==count,(stem,len(check.get_layers()),count)
  proc=Gimp.get_pdb().lookup_procedure('file-jpeg-export');cfg=proc.create_config();cfg.set_property('run-mode',Gimp.RunMode.NONINTERACTIVE);cfg.set_property('image',check);cfg.set_property('file',Gio.File.new_for_path(str(jpg)));cfg.set_property('quality',.965);cfg.set_property('include-color-profile',True);rs=proc.run(cfg);assert rs.index(0)==Gimp.PDBStatusType.SUCCESS,str(rs.index(0))
  check.delete();stats.append([stem,count,xcf.stat().st_size,jpg.stat().st_size]);print(stem,count,flush=True)
 (p/'verify.json').write_text(json.dumps(stats,ensure_ascii=False),encoding='utf8')
try:export_all()
except Exception:
 (p/'gimp-error.txt').write_text(traceback.format_exc(),encoding='utf8');raise
