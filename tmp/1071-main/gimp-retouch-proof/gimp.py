from pathlib import Path
from gi.repository import Gio
root=Path('D:/黑伞美工');w=root/'tmp/1071-main/gimp-retouch-proof';dest=root/'output/amazon-image-jobs/1071-24套2027羊年项链/吊坠材质精修样'
img=Gimp.Image.new(1044,1674,Gimp.ImageBaseType.RGB)
img.undo_disable()
bg=Gimp.Layer.new(img,'白底',1044,1674,Gimp.ImageType.RGB_IMAGE,100,Gimp.LayerMode.NORMAL);img.insert_layer(bg,None,0);bg.fill(Gimp.FillType.WHITE)
for filename,title in [('base','实拍22 · 原始色调'),('shell','透明壳 · 透光与边缘'),('gold','金箔 · 面部与花束压纹'),('bead','黑珠 · 柔光'),('cord','红绳 · 结与纤维')]:
 ly=Gimp.file_load_layer(Gimp.RunMode.NONINTERACTIVE,img,Gio.File.new_for_path(str(w/(filename+'.png'))))
 assert img.insert_layer(ly,None,0);ly.set_name(title);ly.set_composite_space(Gimp.LayerColorSpace.RGB_NON_LINEAR)
img.set_color_profile(Gimp.ColorProfile.new_rgb_srgb());img.undo_enable()
p=dest/'1071-吊坠材质精修.xcf';assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,img,Gio.File.new_for_path(str(p)))
restored=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,Gio.File.new_for_path(str(p)));assert len(restored.get_layers())==6
assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE,restored,Gio.File.new_for_path(str(w/'gimp-export.png')))
print('REOPENED 6 layers; exported PNG.')

