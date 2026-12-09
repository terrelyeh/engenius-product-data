"""ECS1008P：桌上型交換器，8 RJ45（4＋4），沒有 Console、沒有 SFP。參考 product-icons/ecs1008p_iso.png、_front.png（正面圖 2500 寬，正面上緣 y=205、下緣 489）。
比例：深度照斜角圖（跟 ECS2510FP 同一個機殼，取 0.52）；正面高照正面圖 284/2500≈0.114，比 ECS2510FP 扁。"""

GROUPS = [[552, 718, 879, 1044], [1262, 1428, 1589, 1754]]


def draw(d):
    b = d.box(w=1, depth=0.52, h=0.114)
    f = b.front(px_w=2500, px_top=205)
    f.dash(24, 188, 258)                                     # 字樣
    if d.big:
        for i, (x, y) in enumerate([(100, 305), (100, 356), (100, 407), (177, 356), (177, 407)]):
            f.dot(x, y, r=.75, on=i == 0)                    # 圓形燈
        f.circle(289, 392, 18)                               # LED Mode 鍵
        f.dot(393, 400, r=.5)                                # Reset 孔
        f.ports(GROUPS, 308, 418, 126, group="pad")
    else:
        f.dot(60, 370, r=.5, on=True)                        # 燈縮成兩顆、橫排（直排會擠到字樣）
        f.dot(150, 370, r=.5)
        f.ports(GROUPS, 306, 420, 108, group="pad")
