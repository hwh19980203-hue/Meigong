from pathlib import Path
import json,os,traceback
from gi.repository import Gio,Gegl
p=Path('D:/黑伞美工/tmp/gimp-1063-1066-r4')
out=Path('D:/黑伞美工/output/GIMP-1063与1066-R4')
def build():
 manifest=json.loads((p/'manifest.json').read_text(encoding='utf8'))
 for code,entry in manifest.items():
  if os.environ.get('GIFT_ONLY') and code not in os.environ['GIFT_ONLY'].split(','):continue
  im=Gimp.Image.new(1600,1600,Gimp.ImageBaseType.RGB);im.undo_disable();im.set_color_profile(Gimp.ColorProfile.new_rgb_srgb())
  for l in entry['layers']:
   if 'file' in l:
    ly=Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE,im,Gio.File.new_for_path(l['file']));assert im.insert_layer(ly,None,0);ly.set_name(l['name']);ly.set_composite_space(Gimp.LayerColorSpace.RGB_NON_LINEAR);ly.set_offsets(l['x'],l['y'])
    if l.get('sharp'):
     f=Gimp.DrawableFilter.new(ly,'gegl:unsharp-mask','实拍纹理精修');cfg=f.get_config();cfg.set_property('std-dev',.82);cfg.set_property('scale',.20);cfg.set_property('threshold',.013);f.update();ly.append_filter(f)
   else:
    font=Gimp.Font.get_by_name(l['font']);assert font,l['font'];ly=Gimp.TextLayer.new(im,l['text'],font,l['size'],Gimp.Unit.pixel());assert im.insert_layer(ly,None,0);ly.set_color(Gegl.Color.new(l['color']));ly.set_offsets(l['x']-ly.get_width()//2 if l['align']=='center' else l['x'],l['y']);ly.set_name(l['text'])
  im.undo_enable();directory=out/('-'.join(code.split('-')[:-1]));directory.mkdir(parents=True,exist_ok=True)
  xcf=directory/(entry['title']+'.xcf');jpg=directory/(entry['title']+'.jpg');assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,im,Gio.File.new_for_path(str(xcf)));im.delete()
  check=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,Gio.File.new_for_path(str(xcf)));assert len(check.get_layers())==len(entry['layers'])
  proc=Gimp.get_pdb().lookup_procedure('file-jpeg-export');cfg=proc.create_config();cfg.set_property('run-mode',Gimp.RunMode.NONINTERACTIVE);cfg.set_property('image',check);cfg.set_property('file',Gio.File.new_for_path(str(jpg)));cfg.set_property('quality',.965);cfg.set_property('include-color-profile',True);assert proc.run(cfg).index(0)==Gimp.PDBStatusType.SUCCESS
  check.delete()
  with (p/'gimp-log.txt').open('a',encoding='utf8') as h:h.write(f'{code} | {len(entry["layers"])} | {xcf.stat().st_size} | {jpg.stat().st_size}\n')
try:build()
except:
 (p/'error.txt').write_text(traceback.format_exc(),encoding='utf8');raise

