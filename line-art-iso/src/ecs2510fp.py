"""ECS2510FP：桌上型交換器，8 RJ45（4＋4）、2 SFP、1 Console。參考 product-icons/ecs2510fp_iso.png、_front.png（正面圖 2500 寬，正面上緣 y=205）。"""

GROUPS = [[918, 1040, 1160, 1280], [1440, 1562, 1682, 1802]]


def draw(d):
    b = d.box(w=1, depth=0.52, h=0.132)
    f = b.front(px_w=2500, px_top=205)
    if d.big:
        f.rect(28, 233, 2468, 506, "panel", r=18)           # 凹槽面板
        f.dash(66, 218, 276)                                # 字樣
        f.rect(893, 298, 1836, 322, "hole")                 # PoE 標籤條
        f.console(63, 358, 180, 472)
        for i, (x, y) in enumerate([(290, 377), (290, 413), (290, 451), (415, 414), (415, 451)]):
            f.led(x, x + 16, y, on=i == 0)
        f.circle(560, 440, 17)                              # LED Mode 鍵
        f.dot(712, 440, r=.5)                               # Reset 孔
        f.ports(GROUPS, 383, 455, 82, group="pad")
        for x in (2087, 2298):
            f.sfp(x, 397, x + 109, 468, tab_y=366)
            f.dot(x - 43, 408, on=True)
            f.dot(x - 43, 447)
    else:
        f.dash(66, 230, 276)
        f.console(75, 370, 168, 462)
        f.dot(300, 380, r=.6, on=True)
        f.dot(300, 445, r=.6)
        f.ports(GROUPS, 372, 462, 69, group="pad")
        for x in (2075, 2300):
            f.sfp(x, 400, x + 125, 462)
        f.dot(2010, 410, on=True)
