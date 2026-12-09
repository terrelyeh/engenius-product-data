"""ESG320：Gateway，4 LAN、1 SFP、Console、USB。參考 product-icons/esg320_iso.png、_front.png（正面圖 1245 寬，正面上緣 y=168）。"""


def draw(d):
    b = d.box(w=1, depth=0.66, h=0.17)
    f = b.front(px_w=1245, px_top=168)
    if d.big:
        f.rect(22, 188, 1222, 350, "panel", r=12)
        f.dash(47, 143, 222)
        for i, y in enumerate((219, 250, 280, 311)):
            f.led(188, 203, y, on=i == 0)
        f.dot(262, 299, r=.6)                               # Reset
        f.console(307, 228, 413, 333, down=True)            # Console 的卡榫缺口朝下
        f.usb(433, 233, 473, 325)
        f.dot(508, 289, on=True)
        f.dot(508, 318)
        f.sfp(553, 285, 640, 330)
        f.ports([[719, 821, 923, 1025]], 228, 312, 80, group="slot")
    else:
        f.dash(47, 150, 222)
        f.dot(196, 222, on=True)
        f.dot(196, 300)
        f.console(312, 236, 408, 326)
        f.usb(440, 236, 466, 322)
        f.sfp(553, 285, 640, 326)
        f.ports([[719, 821, 923, 1025]], 240, 314, 66, group="pad")
