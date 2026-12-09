"""ECS8830F：機架型光纖交換器，24 SFP+（兩組，各 8×2）、6 QSFP（3×2）、左邊直立疊放 Console／MGMT／USB／MGMT2、5 顆燈。
參考 product-icons/ecs8830f_front.png（正面圖 2140 寬；正面左緣 x=19、寬 2101，上緣 y=236、下緣 498）。
斜角圖是照片，量不到深度：深度估 0.75。兩組 SFP+ 實機只隔 24 像素，這裡拉開到 48 好留縫。"""

GROUPS = [(549, 1085), (1133, 1669)]
QSFP = (1767, 2078)


def draw(d):
    b = d.rack(w=1, depth=0.75, h=0.125)
    f = b.front(px_w=2101, px_top=236, px_left=19)
    f.dash(209, 352, 327)                                   # 字樣
    if d.big:
        f.dash(209, 300, 361)                               # 型號字
        f.grid(94, 266, 158, 456, cols=1, rows=4)           # Console／MGMT／USB／MGMT2
        for i, x in enumerate((245, 300, 370, 425, 483)):
            f.dot(x, 451, r=.45, on=i == 0)                 # SYS／MST／STACK／FAN／PSU
        for x0, x1 in GROUPS:
            f.grid(x0, 311, x1, 441, cols=8, bar=(362, 390))
        f.grid(QSFP[0], 304, QSFP[1], 442, cols=3, bar=(362, 386))
    else:
        f.grid(94, 266, 158, 456, cols=1, small=1)
        f.dot(245, 451, on=True)
        for x0, x1 in ((549, 1063), (1155, 1669)):
            f.grid(x0, 311, x1, 441, cols=8, small=4)
        f.grid(QSFP[0], 304, QSFP[1], 442, cols=3, small=3)
