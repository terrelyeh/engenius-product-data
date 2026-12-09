"""ECW130：吸頂 AP，枕形板（四邊微鼓），沒有指示燈。參考 product-icons/ecw130_iso.png、_front.png（正面圖 972 寬）。
外型照正面線稿 line-art/ecw130.svg：轉角 11/60、四邊外鼓 1.6/60。厚度從斜角圖估（比 ECW536 薄）。"""


def draw(d):
    p = d.shell(w=1, h=1, depth=0.11, r=0.183, bulge=0.027)
    f = p.front(px_w=972)
    if d.big:
        p.bevel(4)
    f.cloud(486, 451, 137 if d.big else 158)
