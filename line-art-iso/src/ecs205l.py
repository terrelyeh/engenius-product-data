"""ECS205L：桌上型交換器（短機身），5 RJ45 一組，沒有 Console、沒有 SFP。參考 product-icons/ecs205l_iso.png、_front.png（正面圖 1363 寬，正面上緣 y=96、下緣 310）。
比例：斜角圖量深約寬的 0.54（照 ECS2510FP 的量法換算 0.575）；正面高 214/1363≈0.157。"""

PORTS = [[562, 685, 808, 930, 1051]]


def draw(d):
    b = d.box(w=1, depth=0.575, h=0.157)
    f = b.front(px_w=1363, px_top=96)
    f.dash(33, 160, 142)                                     # 字樣
    if d.big:
        f.dash(196, 288, 142)                                # 型號字
        f.led(82, 110, 242, on=True)                         # Power
        f.dot(216, 242, r=.5)                                # Reset 孔
        f.ports(PORTS, 174, 256, 98, group="pad")
    else:
        f.dot(96, 242, r=.6, on=True)
        f.dot(216, 242, r=.5)
        f.ports(PORTS, 170, 258, 90, group="pad")
