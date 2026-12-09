"""ESG620：長的 Gateway，8 LAN（4×2，上列缺口朝上、下列朝下）、兩個上下疊的 SFP（WAN1）、Console、橫的 USB、
兩排燈（Power／WWAN／Test 3 顆、PoE1–4 4 顆）。參考 product-icons/esg620_iso.png、_front.png（正面圖 1602 寬，
正面上緣 y=165）。斜角圖量的比例 ≈ 1 : 0.51 : 0.13（深度跟 ESG510 的實際深度差不多）。"""

COLS = [729, 809, 889, 969]


def draw(d):
    b = d.box(w=1, depth=0.51, h=0.13)
    f = b.front(px_w=1602, px_top=165)
    if d.big:
        f.rect(15, 185, 1585, 358, "panel", r=12)
        f.dash(45, 150, 207)                                # Logo 字樣
        for i, y in enumerate((255, 278, 301)):             # Power、WWAN、Test
            f.led(50, 62, y, on=i == 0)
        for y in (256, 280, 304, 328):                      # PoE1–4
            f.led(111, 123, y)
        f.dot(188, 322, r=.6)                               # Reset
        f.console(248, 263, 332, 343, down=True)
        f.usb(386, 310, 448, 334)                           # WWAN：橫的 USB
        f.sfp(500, 213, 573, 270)                           # WAN1：上下兩個 SFP
        f.sfp(500, 286, 573, 343)
        f.port_rows(COLS, [(226, 261, False), (281, 316, True)], 54, group="slot")
    else:
        f.dash(45, 160, 207)
        f.dot(56, 258, on=True)
        f.dot(56, 310)
        f.dot(117, 258)
        f.dot(117, 310)
        f.console(252, 268, 328, 340)
        f.usb(386, 312, 448, 334)
        f.sfp(503, 216, 570, 266)
        f.sfp(503, 293, 570, 343)
        f.port_rows(COLS, [(212, 264, False), (296, 348, True)], 46, group="pad")
