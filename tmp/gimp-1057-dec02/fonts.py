for f in Gimp.fonts_get_list("Georgia") + Gimp.fonts_get_list("Calibri"):
 print(f.get_name(), f.get_lookup_name() if hasattr(f,'get_lookup_name') else '')
