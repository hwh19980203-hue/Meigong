from gi.repository import Gio,Gegl
print(Gimp.TextLayer.new.__doc__)
print(Gimp.Font.get_by_name.__doc__)
print(Gimp.DrawableFilter.new.__doc__)
print(Gimp.DrawableFilter.update.__doc__)
print(Gimp.Drawable.append_filter.__doc__)
print(Gimp.TextLayer.set_color.__doc__)
print(Gimp.TextLayer.set_justification.__doc__)
print(Gimp.get_fonts("Georgia") if hasattr(Gimp,"get_fonts") else Gimp.Font.get_by_name("Georgia Bold"))
