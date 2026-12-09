"""ECW260：戶外 AP，直立機身（圓角很小）兩側各一條斜切面，上下各 2 支天線＋底部防水接頭。
參考 product-icons/ecw260_iso.png、_front.png、product-photos/ap/ecw260_*.png 與 line-art/ecw260.svg。厚度是估的。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _outdoor import outdoor


def draw(d):
    ax = [(0.19, 0.62), (0.81, 0.62)]
    p, f = outdoor(d, x0=31, y0=24, x1=65, y1=76, r=1.2, depth=0.26, ups=ax, downs=ax,
                   top_len=0.4, bottom_len=0.36,
                   blocks=[(0.5, 0.45, 0.235, 0.235, -0.155, -0.06),
                           (0.5, 0.45, 0.206, 0.206, -0.065, 0.02)])
    e = 0.8 / f.k                                        # 讓開外框線的一半
    f.rect(31 + e, 24 + e, 38.5, 76 - e, "pad")          # 兩側的斜切面（跟正面線稿一樣用 --ill-top 帶）
    f.rect(57.5, 24 + e, 65 - e, 76 - e, "pad")
    f.line(38.5, 24 + e, 38.5, 76 - e, 1.1)
    f.line(57.5, 24 + e, 57.5, 76 - e, 1.1)
    f.cloud(48, 46, 10 if d.big else 12)
