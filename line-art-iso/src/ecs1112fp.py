"""ECS1112FP：桌上型交換器，8 RJ45（4＋4）、2 組 Combo（RJ45 上下各一＋2 SFP 上下疊）、1 Console。
參考 product-icons/ecs1112fp_iso.png、_front.png（正面圖 2500 寬，正面上緣 y=205、下緣 533）。
比例：斜角圖量深約寬的 0.456（照 ECS2510FP 的量法換算 0.485）；正面高 328/2500≈0.131。"""

GROUPS = [[1049, 1169, 1289, 1408], [1570, 1690, 1810, 1930]]


def draw(d):
    b = d.box(w=1, depth=0.485, h=0.131)
    f = b.front(px_w=2500, px_top=205)
    if d.big:
        f.rect(28, 233, 2468, 500, "panel", r=18)           # 凹槽面板
        f.dash(66, 220, 275)                                # 字樣
        f.rect(1022, 306, 1965, 333, "hole")                # PoE 標籤條
        f.console(64, 360, 181, 470)
        for i, (x, y) in enumerate([(291, 377), (291, 413), (291, 452), (416, 414), (416, 452)]):
            f.led(x, x + 16, y, on=i == 0)
        f.circle(562, 439, 17)                              # LED Mode 鍵
        f.dot(712, 440, r=.5)                               # Reset 孔
        f.ports(GROUPS, 380, 458, 84, group="pad")
        f.jack(2100, 290, 2187, 356)                        # Combo RJ45（上：缺口朝上；框放不下開口，只畫開口）
        f.jack(2100, 398, 2187, 464, down=True)             # Combo RJ45（下：缺口朝下）
        for y in (338, 376, 412, 452):
            f.dot(2250, y, on=y == 338)                     # Speed／Link 燈
        f.sfp(2297, 286, 2407, 352)                         # SFP 上下疊
        f.sfp(2297, 402, 2407, 468)
    else:
        f.dash(66, 230, 275)
        f.console(75, 370, 168, 462)
        f.dot(300, 380, r=.6, on=True)
        f.dot(300, 445, r=.6)
        f.ports(GROUPS, 372, 462, 72, group="pad")
        f.rect(2100, 290, 2187, 356, "block")                # Combo RJ45
        f.rect(2100, 400, 2187, 466, "block")
        f.rect(2290, 290, 2414, 350, "block")                # SFP
        f.rect(2290, 406, 2414, 466, "block")
