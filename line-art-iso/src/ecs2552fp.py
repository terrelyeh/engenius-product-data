"""ECS2552FP：跟 ECS1552P 畫成一樣（正面線稿也一樣）。"""
import runpy
from pathlib import Path

draw = runpy.run_path(str(Path(__file__).with_name("ecs1552p.py")))["draw"]
