"""ESG510：Gateway，4 LAN、Console、橫的 USB（WWAN），沒有 SFP。參考 product-icons/esg510_iso.png、_front.png
（正面圖 1245 寬，正面上緣 y=168）。斜角圖量的比例跟 ESG320 一樣（1 : 0.66 : 0.17）。ESG610 外觀相同，共用這份。"""


def draw(d):
    b = d.box(w=1, depth=0.66, h=0.17)
    f = b.front(px_w=1245, px_top=168)
    if d.big:
        f.rect(22, 188, 1222, 350, "panel", r=12)
        f.dash(36, 128, 220)                                # Logo 字樣
        for i, y in enumerate((219, 249, 280, 311)):        # Power、WWAN、Test、PoE
            f.led(141, 156, y, on=i == 0)
        f.dot(260, 299, r=.6)                               # Reset
        f.console(307, 228, 413, 333, down=True)            # Console 的卡榫缺口朝下
        f.usb(458, 292, 540, 327)                           # WWAN：橫的 USB
        f.ports([[719, 821, 923, 1025]], 238, 322, 80, group="slot")
    else:
        f.dash(36, 140, 220)
        f.dot(148, 222, on=True)
        f.dot(148, 300)
        f.console(312, 236, 408, 326)
        f.usb(458, 292, 540, 326)
        f.ports([[719, 821, 923, 1025]], 246, 324, 66, group="pad")
