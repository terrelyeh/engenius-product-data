"""ECS1552：版面跟 ECS1552P 一樣（48 RJ45、4 SFP、Console），只差在 2 顆燈、沒有 LED Mode 鍵。
正面圖 2048 寬，各元件的位置比例跟 1552P 相同，所以直接用 1552P 的描述。"""
import runpy
from pathlib import Path

draw = runpy.run_path(str(Path(__file__).with_name("ecs1552p.py")))["make"](leds=2, mode_key=False)
