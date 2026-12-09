"""ECW201L-AC：壁插 AP，嵌在牆面面板裡：深的背盒＋正面兩側卡榫導軌（--ill-top）＋中間面板。
面板上方指示燈窗（5 顆燈＋USB）、中間字樣短線、下方大的 RJ45。
參考 product-icons/ecw201l-ac_iso.png、_front.png 與 line-art/ecw201l-ac.svg（座標用正面線稿的單位）。厚度是估的。"""


def draw(d):
    b = d.box(w=1, depth=0.42, h=78 / 50)
    f = b.front(px_w=50, px_left=24, px_top=9)
    e = 0.8 / f.k
    f.rect(24 + e, 9 + e, 33, 87 - e, "pad")                 # 兩側導軌
    f.rect(65, 9 + e, 74 - e, 87 - e, "pad")
    f.line(33, 9 + e, 33, 87 - e, 1.1)
    f.line(65, 9 + e, 65, 87 - e, 1.1)
    f.dash(43, 55, 56)                                       # 字樣
    if d.big:
        for x, y0, y1 in ((28.5, 18, 26), (28.5, 70, 78), (69.5, 18, 26), (69.5, 70, 78), (26.5, 36, 60), (71.5, 36, 60)):
            f.line(x, y0, x, y1, 1.1)                        # 導軌上的卡榫
        f.rect(37.5, 13, 60.5, 40, "panel", r=2.5)           # 指示燈窗
        for x0, y in ((43, 18), (52, 18), (43, 22.5), (52, 22.5), (47.5, 27)):
            f.led(x0, x0 + 3, y, on=True)
        f.rect(45, 31, 53, 35.4, "frame", r=1)               # USB
        f.rect(38, 66, 60, 84, "frame", r=1)                 # RJ45
        f.jack(42, 70.5, 56, 80, down=True)
    else:
        f.rect(37.5, 13, 60.5, 40, "fine", r=2.5)
        f.dot(44.5, 19, on=True)
        f.dot(53.5, 19, on=True)
        f.rect(45, 30.5, 53, 35.4, "block")
        f.rect(39, 67, 59, 83, "block")
