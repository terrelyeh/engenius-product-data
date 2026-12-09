"""ECW536：吸頂 AP，直立圓角方形板。參考 product-icons/ecw536_iso.png、_front.png（正面圖 844 寬）。"""


def draw(d):
    p = d.plate(w=1, h=1, depth=0.14, r=0.19)      # 厚度約邊長 0.14、圓角 0.19
    f = p.front(px_w=844)
    if d.big:
        p.bevel(4)                                  # 正面周圍的導角
    f.cloud(422, 371, 134 if d.big else 155)        # 雲在中間偏上，下方字樣短線
    f.bar(422, 755, 802)                            # 下緣正中的直條燈
