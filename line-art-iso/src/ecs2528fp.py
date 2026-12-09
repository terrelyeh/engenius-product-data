"""ECS2528FP：機架型交換器，24 RJ45（三組，各 4×2）、4 SFP、1 Console。
參考 product-icons/ecs2528fp_iso.png（量深度）、_front.png（正面圖 2048 寬，正面上緣 y=145、下緣 353）。"""

GROUPS = [(738, 1031), (1067, 1360), (1396, 1689)]   # 組距照實機平均分，留得出縫
SMALL = [(738, 999), (1083, 1344), (1428, 1689)]
SFP = (1722, 1983)


def draw(d):
    b = d.rack(w=1, depth=0.65, h=0.1)
    f = b.front(px_w=2048, px_top=145)
    f.dash(37, 140, 193)                                    # 字樣
    if d.big:
        f.dash(158, 250, 198)                               # 型號字
        f.console(40, 245, 112, 314)
        for i, y in enumerate((252, 279, 306)):
            f.dot(181, y, r=.4, on=i == 0)                  # Power / Fault / PoE max
        for y in (279, 306):
            f.dot(257, y, r=.4)                             # LAN Mode / PoE Mode
        f.circle(344, 295, 12)                              # LED Mode 鍵
        f.dot(437, 295, r=.5)                               # Reset 孔
        for x0, x1 in GROUPS:
            f.grid(x0, 184, x1, 311, cols=4, bar=(236, 260))
        f.grid(SFP[0], 263, SFP[1], 307, cols=4)
        for x in (1762, 1829, 1896, 1961):
            f.dot(x, 244, r=.4)
    else:
        f.console(40, 245, 112, 314)
        f.dot(181, 256, on=True)
        f.dot(257, 302)
        for x0, x1 in SMALL:
            f.grid(x0, 184, x1, 311, cols=4, small=2)
        f.grid(1750, 250, SFP[1], 311, cols=4, small=2)
