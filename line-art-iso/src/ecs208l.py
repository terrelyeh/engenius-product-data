"""ECS208L：桌上型交換器（短機身），8 RJ45 一組，沒有 Console、沒有 SFP。參考 product-icons/ecs208l_iso.png、_front.png（正面圖 1465 寬，正面上緣 y=96、下緣 310）。
比例：斜角圖量深約寬的 0.51（照 ECS2510FP 的量法換算 0.542）；正面高 214/1465≈0.146。"""

PORTS = [[377, 499, 621, 743, 865, 987, 1109, 1231]]


def draw(d):
    b = d.box(w=1, depth=0.542, h=0.146)
    f = b.front(px_w=1465, px_top=96)
    f.dash(33, 160, 142)                                     # 字樣
    if d.big:
        f.dash(196, 288, 142)                                # 型號字
        f.led(110, 138, 242, on=True)                        # Power
        f.dot(216, 242, r=.5)                                # Reset 孔
        f.ports(PORTS, 174, 256, 98, group="pad")
    else:
        f.dot(124, 242, r=.6, on=True)
        f.dot(216, 242, r=.5)
        f.ports(PORTS, 170, 258, 90, group="pad")
