"""EXT1105P：PoE 延伸器，深色桌上盒。左邊 PRW＋4 顆 PoE 燈、Reset、1 個 PoE In、右邊 4 RJ45 一組。
參考 product-icons/ext1105p_iso.png、_front.png（正面圖 1363 寬，正面上緣 y=96、下緣 310；圖的尺寸與 ECS205L 相同）。
比例：斜角圖量深約寬的 0.565（照 ECS208L 的量法換算約 0.575，與 ECS205L 相同）；正面高 214/1363≈0.157。"""

GROUPS = [[444], [629, 752, 875, 998]]          # PoE In 單獨一組、4 RJ45 一組


def draw(d):
    b = d.box(w=1, depth=0.575, h=0.157)
    f = b.front(px_w=1363, px_top=96)
    f.dash(33, 160, 142)                                     # 字樣
    if d.big:
        f.dash(182, 290, 142)                                # 型號字
        f.led(70, 100, 248, on=True)                         # PRW
        for x in (137, 207):
            for y in (202, 248):
                f.led(x, x + 30, y)                          # PoE 燈 2×2
        f.dot(308, 242, r=.5)                                # Reset 孔
        f.ports(GROUPS, 182, 262, 96, group="slot")
    else:
        f.dot(85, 248, r=.6, on=True)
        f.dot(187, 225, r=.6)
        f.ports(GROUPS, 178, 266, 84, group="pad")
