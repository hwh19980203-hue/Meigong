from pathlib import Path
from gi.repository import Gio
job=Path('D:/黑伞美工/output/amazon-image-jobs/1071-24套2027羊年项链/R21-按开发文档重做七图'); w=Path('D:/黑伞美工/tmp/1071-main/gimp-r21')
f=lambda p:Gio.File.new_for_path(str(p))
image=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,f(next((job/'GIMP分层源稿').glob('02-*.xcf'))))
text=next(ly for ly in image.get_layers() if ly.is_text_layer() and ly.get_text()=='FREE VELVET POUCH')
ok,x,y=text.get_offsets();center=x+text.get_width()/2
assert text.set_text('VELVET POUCH INCLUDED');assert text.set_font_size(31,Gimp.Unit.pixel());text.set_offsets(round(center-text.get_width()/2),y)
dest=job/'02-上架文案版';dest.mkdir(exist_ok=True)
assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,image,f(dest/'02-尺寸数量细节图.xcf'))
proc=Gimp.get_pdb().lookup_procedure('file-jpeg-export');cfg=proc.create_config()
for k,v in [('run-mode',Gimp.RunMode.NONINTERACTIVE),('image',image),('file',f(dest/'02-尺寸数量细节图.jpg')),('quality',.97),('include-color-profile',True)]:cfg.set_property(k,v)
assert proc.run(cfg).index(0)==Gimp.PDBStatusType.SUCCESS
image.delete()

