"""ECW160：戶外 AP，直立圓角機身＋上下各 2 支天線（裝在背殼上）＋底部防水接頭。
參考 product-icons/ecw160_iso.png、_front.png 與 line-art/ecw160.svg（座標用正面線稿的單位）。厚度是估的（約寬的 0.26）。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _outdoor import outdoor


def draw(d):
    ax = [(0.19, 0.62), (0.81, 0.62)]                    # 天線在寬度 19%、81%，厚度靠後（背殼）
    p, f = outdoor(d, x0=31, y0=24, x1=65, y1=76, r=5, depth=0.26, ups=ax, downs=ax,
                   top_len=0.4, bottom_len=0.36,
                   blocks=[(0.5, 0.45, 0.235, 0.235, -0.155, -0.06),    # 接頭本體（寬）
                           (0.5, 0.45, 0.206, 0.206, -0.065, 0.02)])     # 螺帽（窄，貼著機身）
    if d.big:
        p.bevel(3)
    f.cloud(48, 46, 10 if d.big else 12)
