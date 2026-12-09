"""ECW526：icon 與正面線稿都跟 ECW536 相同，iso 畫成一樣（內容照抄 line-art-iso/src/ecw536.py）。"""


def draw(d):
    p = d.plate(w=1, h=1, depth=0.14, r=0.19)      # 厚度約邊長 0.14、圓角 0.19
    f = p.front(px_w=844)
    if d.big:
        p.bevel(4)                                  # 正面周圍的導角
    f.cloud(422, 371, 134 if d.big else 155)        # 雲在中間偏上，下方字樣短線
    f.bar(422, 755, 802)                            # 下緣正中的直條燈
