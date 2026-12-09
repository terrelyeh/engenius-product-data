"""ECS1528P：機架型交換器，24 RJ45（兩組，各 6×2）、4 SFP、1 Console。ECS1528FP 畫成一樣。
參考 product-icons/ecs1528p_iso.png（量深度）、_front.png（正面圖 2500 寬，正面上緣 y=178、下緣 429）。"""

GROUPS = [(996, 1484), (1528, 2017)]       # 兩組 RJ45 的左右緣（各 6 欄 × 2 列）；實機兩組只隔 24 像素，拉開到留得出縫
SMALL = [(996, 1456), (1558, 2017)]        # 小圖組與組再拉開，分得出兩組
SFP = (2092, 2420)                         # 4 個 SFP 並排


def draw(d):
    b = d.rack(w=1, depth=0.65, h=0.1)
    f = b.front(px_w=2500, px_top=178)
    f.dash(45, 170, 234 if d.big else 238)                  # 字樣
    if d.big:
        f.dash(216, 318, 240)                               # 型號字
        f.console(49, 297, 138, 382)
        for i, y in enumerate((303, 340, 377)):
            f.dot(220, y, r=.45, on=i == 0)                 # Power / Fault / PoE max
        for y in (340, 377):
            f.dot(312, y, r=.45)                            # LAN Mode / PoE Mode
        f.circle(421, 359, 15)                              # LED Mode 鍵
        f.dot(535, 359, r=.5)                               # Reset 孔
        for x0, x1 in GROUPS:
            f.grid(x0, 235, x1, 380, cols=6, bar=(296, 320))
        f.grid(SFP[0], 319, SFP[1], 375, cols=4)
        for x in (2148, 2230, 2310, 2391):
            f.dot(x, 296, r=.4)                             # SFP 燈
    else:
        f.console(49, 297, 138, 382)
        f.dot(215, 305, on=True)
        f.dot(300, 375)
        for x0, x1 in SMALL:
            f.grid(x0, 235, x1, 380, cols=6, small=3)
        f.grid(SFP[0], 300, SFP[1], 378, cols=4, small=2)
