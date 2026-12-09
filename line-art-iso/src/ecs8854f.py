"""ECS8854F：機架型光纖交換器，48 SFP+（四組，各 6×2）、6 QSFP（3×2）、左邊 Console／USB／MGMT、5 顆燈。
參考 product-icons/ecs8854f_front.png（正面圖 1754 寬；正面左緣 x=10、寬 1732，上緣 y=332、下緣 572）。
斜角圖是照片，量不到深度：深度估 0.75。組與組、Console／USB／MGMT 之間實機很擠，這裡拉開到留得出縫。"""

BIG = [(255, 553), (585, 884), (916, 1214), (1246, 1545)]
SMALL = [(255, 522), (597, 865), (940, 1208), (1283, 1545)]


def draw(d):
    b = d.rack(w=1, depth=0.75, h=0.139)
    f = b.front(px_w=1732, px_top=332, px_left=10)
    f.dash(35, 115, 357 if d.big else 365)                  # 字樣
    if d.big:
        f.dash(35, 88, 376)                                 # 型號字
        f.console(49, 392, 103, 428)                        # Console
        f.usb(50, 457, 101, 475)
        f.console(49, 504, 103, 540)                        # MGMT
        for i, y in enumerate((429, 449, 470, 491, 512)):
            f.dot(151, y, r=.38, on=i == 0)                 # SYS／MST／STACK／FAN／PSU
        for x0, x1 in BIG:
            f.grid(x0, 421, x1, 521, cols=6, bar=(458, 482))
        f.grid(1577, 421, 1720, 521, cols=3, bar=(458, 482))   # QSFP
    else:
        f.console(49, 402, 103, 438)
        f.console(49, 504, 103, 540)
        f.dot(151, 429, on=True)
        for x0, x1 in SMALL:
            f.grid(x0, 421, x1, 521, cols=6, small=3)
        f.grid(1620, 421, 1720, 521, cols=3, small=1)
