from pathlib import Path
from gi.repository import Gio,Gegl
import json,os,gc
root=Path('D:/黑伞美工')
w=root/'tmp/976-gimp';d=root/'output/GIMP重制-1057与976/976';d.mkdir(exist_ok=True,parents=True)
names=['01-首图（ST）','02-颜色数量图','03-细节图（XJT）-旋盖结构替代防漏演示','04-场景图1','05-场景图2','06-场景图3','07-场景图4']
for i in map(int,os.environ.get('HS976_IDX','1 2 3 4 5 6 7').split()):
 z=w/f'{i:02}'; m=json.loads((z/'job.json').read_text('utf-8'));im=Gimp.Image.new(1600,1600,Gimp.ImageBaseType.RGB)
 im.undo_disable();im.set_color_profile(Gimp.ColorProfile.new_rgb_srgb())
 for item in m:
  x,y=item['xy']
  if 'text' in item:
   family=item['font'];font=Gimp.Font.get_by_name(family) or Gimp.Font.get_by_name(family+' Regular')
   assert font, family
   ly=Gimp.TextLayer.new(im,item['text'],font,item['size'],Gimp.Unit.pixel());im.insert_layer(ly,None,0);ly.set_color(Gegl.Color.new(item['color']))
   width,height=ly.get_width(),ly.get_height(); ax={'center':.5,'left':0,'right':1}[item['align']]
   ly.set_offsets(round(x-width*ax),round(y-height*.50))
  else:
   ly=Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE,im,Gio.File.new_for_path(item['path']));im.insert_layer(ly,None,0);ly.set_name(item['name']);ly.set_offsets(x,y);ly.set_composite_space(Gimp.LayerColorSpace.RGB_NON_LINEAR)
   if item.get('filter'):
    f=Gimp.DrawableFilter.new(ly,'gegl:unsharp-mask','实拍材质 · 微反差');cfg=f.get_config();cfg.set_property('std-dev',.82);cfg.set_property('scale',.21);cfg.set_property('threshold',.023);f.update();ly.append_filter(f)
 im.undo_enable()
 base=d/names[i-1];file=Gio.File.new_for_path(str(base.with_suffix('.xcf')))
 assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,im,file);im.delete()
 restored=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,file);assert len(restored.get_layers())==len(m)
 ex=Gimp.get_pdb().lookup_procedure('file-jpeg-export');cfg=ex.create_config()
 for k,v in [('image',restored),('file',Gio.File.new_for_path(str(base.with_suffix('.jpg')))),('quality',.96),('include-color-profile',True),('include-exif',False),('include-iptc',False),('include-xmp',False),('include-comment',False),('run-mode',Gimp.RunMode.NONINTERACTIVE)]:cfg.set_property(k,v)
 assert ex.run(cfg).index(0)==Gimp.PDBStatusType.SUCCESS
 print('DONE',i,len(m),flush=True);restored.delete();gc.collect()
