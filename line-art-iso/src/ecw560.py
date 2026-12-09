"""ECW560：戶外 AP，直立長方形機身（圓角小），上下各 2 支較粗的天線，標誌很小。
參考 product-icons/ecw560_iso.png、_front.png 與 line-art/ecw560.svg。icon 上看不到防水接頭，不畫。厚度是估的。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _outdoor import outdoor


def draw(d):
    ax = [((35.8 - 31) / 34, 0.6), ((60.2 - 31) / 34, 0.6)]
    p, f = outdoor(d, x0=31, y0=25, x1=65, y1=75, r=2, depth=0.24, ups=ax, downs=ax,
                   top_len=0.4, bottom_len=0.36, aw=(6.2, 2.8))
    if d.big:
        p.bevel(3)
    f.cloud(48.1, 46, 8.1 if d.big else 10)
