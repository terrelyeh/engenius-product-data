"""ECS5512FP：正面線稿跟 ECS2512FP 一樣，iso 也畫成一樣（共用 ecs2512.py 的 fp 版）。"""
import importlib.util
from pathlib import Path

_s = importlib.util.spec_from_file_location("iso_ecs2512", Path(__file__).with_name("ecs2512.py"))
_m = importlib.util.module_from_spec(_s)
_s.loader.exec_module(_m)


def draw(d):
    _m.draw(d, fp=True)
