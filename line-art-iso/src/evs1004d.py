"""EVS1004D：4 槽 NVS。沒有產品 icon，參考 product-photos/nvs/evs1004d_front.png（1600 寬，正面上緣 y=0）、_angle.png。
深度量不到，取寬度的 0.75（讓正面比左側面大）。"""

TRAYS = (405, 677, 945, 1213)   # 托盤左緣，寬 228


def draw(d):
    b = d.box(w=1, depth=0.75, h=0.84)
    f = b.front(px_w=1600)
    f.dash(1290, 1480, 135)                                  # 字樣
    if d.big:
        for y in (147, 237, 325, 413):                        # 硬碟燈
            f.led(150, 182, y)
        f.led(150, 182, 592, on=True)                         # Power
        f.led(150, 182, 681)                                  # Status
        f.circle(165, 818, 52)
        f.dot(165, 818, r=.5)
        f.circle(165, 958, 52)                                # 電源鍵
        f.usb(130, 1075, 200, 1210)
        f.rect(322, 245, 1530, 1260, "recess", r=40)          # 硬碟槽
        for x in TRAYS:
            f.rect(x, 300, x + 228, 1222, "frame", r=10)
            f.line(x, 380, x + 228, 380)                      # 鉸鏈
            f.line(x + 30, 530, x + 30, 860)                  # 把手
            f.line(x + 198, 530, x + 198, 860)
            f.rect(x + 30, 1010, x + 198, 1185, "hole")       # 通風口
    else:
        for y in (147, 260, 373, 486):
            f.dot(165, y, r=.45)
        f.dot(165, 620, on=True)
        f.circle(165, 830, 38, "fine")
        f.usb(140, 1060, 190, 1210)
        f.rect(322, 245, 1530, 1260, "slot", r=30)
        for x in TRAYS:
            x0 = x + 19
            f.rect(x0, 310, x0 + 190, 1210, "card")
            f.rect(x0, 1000, x0 + 190, 1210, "block")
