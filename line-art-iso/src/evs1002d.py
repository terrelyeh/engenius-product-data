"""EVS1002D：2 槽 NVS。沒有產品 icon，參考 product-photos/nvs/evs1002d_front.png（1207 寬，正面上緣 y=0，機身到 y≈1555，
不含腳墊）、_angle.png。照 EVS1004D 畫：正面高度相同，寬度照照片的長寬比（1004D 寬為 1 時約 0.65），深度跟 1004D 一樣（0.75，估的）。"""

TRAYS = (462, 770)   # 托盤左緣，寬 258


def draw(d):
    b = d.box(w=0.652, depth=0.75, h=0.84)
    f = b.front(px_w=1207)
    f.dash(865, 1085, 152)                                    # 字樣
    if d.big:
        for y in (371, 472):                                  # 硬碟燈
            f.led(170, 206, y)
        f.led(170, 206, 675, on=True)                         # Power
        f.led(170, 206, 775)                                  # Status
        f.circle(190, 933, 60)
        f.dot(190, 933, r=.5)
        f.circle(190, 1100, 60)                               # 電源鍵
        f.usb(150, 1232, 230, 1380)
        f.rect(368, 278, 1103, 1452, "recess", r=45)          # 硬碟槽
        for x in TRAYS:
            f.rect(x, 330, x + 258, 1405, "frame", r=10)
            f.line(x, 425, x + 258, 425)                      # 鉸鏈
            f.line(x + 34, 600, x + 34, 990)                  # 把手
            f.line(x + 224, 600, x + 224, 990)
            f.rect(x + 34, 1150, x + 224, 1365, "hole")       # 通風口
    else:
        for y in (371, 500):
            f.dot(188, y, r=.45)
        f.dot(188, 690, on=True)
        f.circle(190, 950, 44, "fine")
        f.usb(160, 1215, 220, 1380)
        f.rect(368, 278, 1103, 1452, "slot", r=34)
        for x in TRAYS:
            x0 = x + 22
            f.rect(x0, 342, x0 + 214, 1392, "card")
            f.rect(x0, 1150, x0 + 214, 1392, "block")
