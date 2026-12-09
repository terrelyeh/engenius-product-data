"""ECS6824F：機架型光纖交換器，24 SFP+（兩組，各 6×2）、Console＋USB、MGMT RJ45。
參考 product-icons/ecs6824f_front.png（正面圖 1840 寬；正面左緣 x=33、寬 1773，上緣 y=66、下緣 300）。
斜角圖是近乎正面的照片，量不到深度：深度估 0.58。icon 左組畫成 7 欄是圖的錯（標號只有 1–12），兩組都畫 6 欄。"""

GROUPS = [(357, 783), (821, 1246)]


def draw(d):
    b = d.rack(w=1, depth=0.58, h=0.132)
    f = b.front(px_w=1773, px_top=66, px_left=33)
    f.dash(68, 163, 123)                                    # 字樣
    if d.big:
        f.dash(1673, 1768, 126)                             # 型號字（右上）
        f.dot(214, 176, r=.45, on=True)                     # Power
        f.dot(214, 199, r=.45)                              # Fault
        f.dot(226, 250, r=.5)                               # Reset 孔
        f.console(261, 145, 328, 206)
        f.usb(261, 233, 328, 257)
        for x0, x1 in GROUPS:
            f.grid(x0, 130, x1, 247, cols=6, bar=(176, 200))
        f.console(1263, 200, 1324, 253)                     # MGMT
    else:
        f.dot(214, 180, on=True)
        f.console(261, 145, 328, 200)
        f.usb(261, 235, 328, 257)
        for x0, x1 in ((357, 768), (835, 1246)):
            f.grid(x0, 130, x1, 247, cols=6, small=3)
        f.console(1263, 200, 1324, 253)
