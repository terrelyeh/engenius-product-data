"""EOC655-C18：產品 icon 跟 EOC655 完全相同，畫成一樣（載入 eoc655.py）。"""
import importlib.util, pathlib

_spec = importlib.util.spec_from_file_location("eoc655_desc", pathlib.Path(__file__).with_name("eoc655.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
draw = _mod.draw
