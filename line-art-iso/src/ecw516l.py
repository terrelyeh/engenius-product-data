"""ECW516L：icon 與正面線稿都跟 ECW212L 相同，iso 畫成一樣。"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("ecw212l_desc", Path(__file__).with_name("ecw212l.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
draw = _mod.draw
