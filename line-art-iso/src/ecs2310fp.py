"""ECS2310FP：桌上型交換器，8 RJ45（4＋4）、2 SFP+，沒有 Console。參考 product-icons/ecs2310fp_iso.png、_front.png（正面圖 1878 寬，正面上緣 y=113、下緣 379）。
比例：斜角圖量深約寬的 0.46（照 ECS2510FP 的量法換算 0.47）；正面高 266/1878≈0.142。"""

GROUPS = [[637, 738, 836, 933], [1043, 1140, 1237, 1333]]


def draw(d):
    b = d.box(w=1, depth=0.47, h=0.142)
    f = b.front(px_w=1878, px_top=113)
    if d.big:
        f.rect(26, 133, 1852, 355, "panel", r=14)           # 凹槽面板
        f.dash(55, 180, 170)                                # 字樣
        for i, (x, y) in enumerate([(76, 244), (76, 280), (76, 313), (226, 280), (226, 313)]):
            f.led(x, x + 14, y, on=i == 0)
        f.circle(375, 302, 13)                              # LED Mode 鍵
        f.dot(494, 302, r=.5)                               # Reset 孔
        f.ports(GROUPS, 240, 304, 60, group="pad")
        for x0, xl in ((1474, 1432), (1670, 1633)):
            f.sfp(x0, 258, x0 + 117, 314, tab_y=236)
            f.dot(xl, 262, on=x0 == 1474)
            f.dot(xl, 302)
    else:
        f.dash(55, 190, 170)
        f.dot(83, 250, r=.6, on=True)
        f.dot(83, 305, r=.6)
        f.ports(GROUPS, 236, 308, 48, group="pad")
        for x0 in (1468, 1664):
            f.sfp(x0, 254, x0 + 129, 312)
