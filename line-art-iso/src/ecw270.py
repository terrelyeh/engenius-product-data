"""ECW270：戶外 AP，大的圓角方形機身，上方 5 支天線、下方 3 支，天線之間 2 個防水接頭。
參考 product-icons/ecw270_iso.png、_front.png 與 line-art/ecw270.svg。厚度是估的（約寬的 0.16）。"""
import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).parent))
from _outdoor import outdoor


def draw(d):
    xs = [(c - 23) / 50 for c in (32.3, 40.1, 48, 55.9, 63.7)]
    fd = 0.6
    ups = [(x, fd) for x in xs]
    downs = [(xs[0], fd), (xs[2], fd), (xs[4], fd)]
    blk = lambda fx: (fx, 0.42, 0.11, 0.11, -0.075, 0.02)
    p, f = outdoor(d, x0=23, y0=22, x1=73, y1=78, r=6, depth=0.16, ups=ups, downs=downs,
                   top_len=0.34, bottom_len=0.3, blocks=[blk(xs[1]), blk(xs[3])],
                   aw=(4.6, 2.2))
    if d.big:
        p.bevel(3)
    f.cloud(48, 48, 10 if d.big else 12)
