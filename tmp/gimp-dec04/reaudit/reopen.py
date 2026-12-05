from pathlib import Path
import json
from gi.repository import Gio
base=Path('D:/黑伞美工/output/GIMP-1063与1066')
r={}
for p in base.glob('*/*.xcf'):
 im=Gimp.file_load(Gimp.RunMode.NONINTERACTIVE,Gio.File.new_for_path(str(p))); ls=im.get_layers();r[str(p)]={'width':im.get_width(),'height':im.get_height(),'layers':len(ls),'text_layers':sum(1 for x in ls if x.is_text_layer())};im.delete()
assert len(r)==25 and min(x['layers'] for x in r.values())>1
(base/'交付标准复核/XCF重开核验.json').write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding='utf8')
