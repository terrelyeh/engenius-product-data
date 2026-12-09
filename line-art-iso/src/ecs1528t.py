"""ECS1528T：機架型交換器，24 RJ45（兩組，各 6×2）、4 SFP、1 Console（Console 在字樣右下，跟 1528P 不同）。
參考 product-icons/ecs1528t_iso.png（量深度）、_front.png（正面圖 2048 寬，正面上緣 y=184、下緣 448）。"""

GROUPS = [(500, 1009), (1055, 1564)]       # 實機兩組只隔 26 像素，拉開到留得出縫
SMALL = [(500, 988), (1076, 1564)]
SFP = (1621, 1962)


def draw(d):
    b = d.rack(w=1, depth=0.75, h=0.129)
    f = b.front(px_w=2048, px_top=184)
    f.dash(47, 178, 246 if d.big else 262)                  # 字樣
    if d.big:
        f.dash(226, 336, 252)                               # 型號字
        f.console(236, 311, 328, 399)
        f.dot(382, 325, r=.45, on=True)                     # Power
        f.dot(382, 354, r=.45)                              # Fault
        f.dot(424, 377, r=.5)                               # Reset 孔
        for x0, x1 in GROUPS:
            f.grid(x0, 247, x1, 397, cols=6, bar=(310, 334))
        f.grid(SFP[0], 333, SFP[1], 391, cols=4)
        for x in (1679, 1763, 1848, 1932):
            f.dot(x, 310, r=.4)
    else:
        f.console(236, 311, 328, 399)
        f.dot(390, 330, on=True)
        for x0, x1 in SMALL:
            f.grid(x0, 247, x1, 397, cols=6, small=3)
        f.grid(SFP[0], 320, SFP[1], 395, cols=4, small=2)
