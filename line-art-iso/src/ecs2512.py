"""ECS2512：桌上型交換器，8 RJ45（每個埠各自一格）、4 SFP+（一個四格的籠子）、1 Console。
參考 product-icons/ecs2512_iso.png、_front.png（正面圖 2500 寬，正面上緣 y=205、下緣 541）。ECS5512 正面線稿跟它一樣，iso 也共用這份。
比例：斜角圖量深約寬的 0.455（照 ECS2510FP 的量法換算 0.484）；正面高 336/2500≈0.134。
fp=True 是 ECS2512FP／ECS5512FP：多 PoE 標籤條與三顆燈（PoE Max、LAN Mode、PoE Mode）。"""

PORTS = [694, 854, 1016, 1177, 1338, 1498, 1659, 1820]
CAGE = (1960, 2394)          # SFP+ 籠子左右緣
CELLS = 4


def draw(d, fp=False):
    b = d.box(w=1, depth=0.484, h=0.134)
    f = b.front(px_w=2500, px_top=205)
    x0, x1 = CAGE
    cw = (x1 - x0) / CELLS
    if d.big:
        f.rect(30, 240, 2468, 505, "panel", r=18)           # 凹槽面板
        f.dash(64, 215, 283)                                # 字樣
        if fp:
            f.rect(655, 320, 1862, 347, "hole")             # PoE 標籤條
        f.console(66, 368, 182, 478)
        leds = [(274, 387), (274, 423)] + ([(274, 461), (350, 424), (350, 461)] if fp else [])
        for i, (x, y) in enumerate(leds):
            f.led(x, x + 14, y, on=i == 0)
        f.circle(472, 452, 15)                              # LED Mode 鍵
        f.dot(546, 450, r=.5)                               # Reset 孔
        f.ports([[c] for c in PORTS], 386, 466, 92, group="pad")   # 每個埠各自一格
        f.rect(x0, 405, x1, 478, "frame")                   # SFP+ 籠子
        for i in range(1, CELLS):
            f.line(x0 + cw * i, 405, x0 + cw * i, 478, w=1.1)
        for i in range(CELLS):                              # 每格上方兩顆燈
            cx = x0 + cw * (i + .5)
            f.dot(cx - 23, 368, on=i == 0)
            f.dot(cx + 23, 368)
    else:
        f.dash(64, 230, 283)
        f.console(75, 378, 172, 470)
        f.dot(281, 392, r=.6, on=True)
        f.dot(281, 455, r=.6)
        f.ports([[c] for c in PORTS], 382, 470, 78, group="pad")
        for i in range(CELLS):
            m = 24
            f.rect(x0 + cw * i + m, 408, x0 + cw * (i + 1) - m, 476, "block")
