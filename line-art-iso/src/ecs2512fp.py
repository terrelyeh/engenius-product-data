"""ECS2512FP：跟 ECS2512 同一個面板，多 PoE 標籤條與三顆燈。ECS5512FP 共用這份。"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("iso_ecs2512", Path(__file__).with_name("ecs2512.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def draw(d):
    _m.draw(d, fp=True)
