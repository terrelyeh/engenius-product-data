"""EXT1109P：PoE 延伸器，長的桌上盒。Power 燈、Reset、8 RJ45 一組、Link 燈、1 SFP。
參考 product-icons/ext1109p_iso.png、_front.png（正面圖 2015 寬，正面上緣 y=96、下緣 310）。icon 上印的是 ECS208L（素材有誤），形狀照 icon 畫、不畫字。
左半（字樣、燈、Reset、8 埠）跟 ECS208L 的 icon 一樣，但機身較長、右邊多 Link 燈與 SFP，所以不共用 ecs208l 的描述。
比例：斜角圖的側面長度跟 ECS208L 相同（405 px），深度取 ECS208L 的絕對深度 0.542×1465/2015≈0.40；正面高 214/2015≈0.106。"""

PORTS = [[448, 572, 693, 815, 936, 1057, 1178, 1301]]


def draw(d):
    b = d.box(w=1, depth=0.40, h=0.106)
    f = b.front(px_w=2015, px_top=96)
    f.dash(33, 160, 142)                                     # 字樣
    if d.big:
        f.dash(196, 288, 142)                                # 型號字
        f.led(110, 138, 242, on=True)                        # Power
        f.dot(327, 242, r=.5)                                # Reset 孔
        f.ports(PORTS, 174, 256, 98, group="pad")
        f.dot(1762, 242)                                     # Link Act
        f.sfp(1810, 182, 1942, 268)
    else:
        f.dot(124, 242, r=.6, on=True)
        f.ports(PORTS, 170, 258, 84, group="pad")
        f.sfp(1810, 190, 1942, 262)
