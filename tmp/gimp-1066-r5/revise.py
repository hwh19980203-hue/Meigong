from pathlib import Path
import traceback
import json
from gi.repository import Gio, Gegl

root = Path("D:/黑伞美工/output")
original = root / "GIMP-1063与1066-R4" / "1066"
revised = root / "GIMP-1066-R5"
revised.mkdir(exist_ok=True)
changes = []

def file(path):
    return Gio.File.new_for_path(str(path))

def layer_at(image, offsets):
    matches = [l for l in image.get_layers() if tuple(l.get_offsets()[1:]) == offsets]
    assert len(matches) == 1, (offsets, [l.get_name() for l in matches])
    return matches[0]

def set_type(image, old, new, x, y, size, font, color, center=False):
    matches = [l for l in image.get_layers() if l.is_text_layer() and l.get_text() == old]
    assert len(matches) == 1, old
    layer = matches[0]
    assert layer.set_text(new)
    assert layer.set_font(Gimp.Font.get_by_name(font))
    assert layer.set_font_size(size, Gimp.Unit.pixel())
    assert layer.set_color(Gegl.Color.new(color))
    left = x - layer.get_width() // 2 if center else x
    assert layer.set_offsets(left, y)
    layer.set_name(new)
    assert left >= 0 and left + layer.get_width() < 1600, new
    changes.append((new, left, y, layer.get_width(), layer.get_height()))

def revise(num):
    src = next(original.glob(num + "-*.xcf"))
    im = Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, file(src))
    im.undo_disable()
    bold, sans, serif = "Calibri Bold", "Calibri Regular", "Georgia Regular"
    dark, wine = "#47273a", "#7c294f"
    def label(old, new, x, y, size, font=sans, color=dark, center=False):
        set_type(im, old, new, x, y, size, font, color, center)
    if num == "02":
        assert im.remove_layer(layer_at(im, (0, 1463)))
        panel = layer_at(im, (1000, 223))
        assert panel.scale(549, 1200, False)
        assert panel.set_offsets(1000, 223)
        label("Styling idea  /  Greeting card not included", "Greeting card not included", 80, 218, 76, bold)
        label("Unfilled bag", "Unfilled bag", 1039, 745, 61, serif, wine)
        label("Side gusset", "Side gusset depth", 1039, 1230, 57, sans, wine)
        label("8 cm / 3.15 in deep", "8 cm / 3.15 in", 1039, 1298, 76, bold)
    else:
        label("16 × 18 × 8 cm", "16 × 18 × 8 cm", 373, 826, 68, bold, dark, True)
        label("6.30 × 7.09 × 3.15 in", "6.30 × 7.09 × 3.15 in", 373, 903, 64, sans, dark, True)
        label("Width × height × depth", "Width × height × depth", 373, 981, 46, sans, wine, True)
        label("Ribbon roll", "Ribbon roll", 1047, 233, 62, serif, wine)
        label("1 roll   /   Ø 6 cm", "1 roll  /  Ø 6 cm", 1047, 313, 62, bold)
        label("2.36 in diameter", "2.36 in diameter", 1047, 392, 60)
        assert layer_at(im, (764, 692)).set_offsets(764, 550)
        assert layer_at(im, (746, 805)).set_offsets(746, 663)
        label("Paper filler", "Paper filler", 1047, 534, 62, serif, wine)
        label("200 g   /   1 pack", "200 g  /  1 pack", 1047, 615, 62, bold)
        label("24 × 18 × 6.5 cm", "24 × 18 × 6.5 cm", 787, 742, 79, bold)
        label("9.45 × 7.09 × 2.56 in", "9.45 × 7.09 × 2.56 in", 787, 855, 79, bold)
    im.undo_enable()
    dst = revised / src.name
    assert Gimp.file_save(Gimp.RunMode.NONINTERACTIVE, im, file(dst))
    layer_count = len(im.get_layers())
    im.delete()
    im = Gimp.file_load(Gimp.RunMode.NONINTERACTIVE, file(dst))
    assert len(im.get_layers()) == layer_count
    proc = Gimp.get_pdb().lookup_procedure("file-jpeg-export")
    cfg = proc.create_config()
    for key, value in {"image": im, "run-mode": Gimp.RunMode.NONINTERACTIVE, "file": file(dst.with_suffix(".jpg")), "quality": 0.965, "include-color-profile": True}.items():
        cfg.set_property(key, value)
    assert proc.run(cfg).index(0) == Gimp.PDBStatusType.SUCCESS
    im.delete()

try:
    for n in ("02", "03"):
        revise(n)
    (revised / "文字位置.json").write_text(json.dumps(changes, ensure_ascii=False, indent=2), encoding="utf8")
except Exception:
    print(traceback.format_exc())
    raise
