"""ESG610：外觀跟 ESG510 相同（正面線稿也畫成一樣），直接用 esg510 的描述。"""
import importlib.util
from pathlib import Path

_spec = importlib.util.spec_from_file_location("iso_desc_esg510_shared", Path(__file__).with_name("esg510.py"))
_mod = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(_mod)
draw = _mod.draw
