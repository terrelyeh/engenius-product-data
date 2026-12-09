"""ECW120：吸頂 AP，大圓角方形的前板＋背後內縮的底座（側面看是階梯），沒有指示燈。
參考 product-icons/ecw120_iso.png、_front.png（正面圖 881 寬）。前板厚、底座內縮與厚度是從斜角圖估的。"""


def draw(d):
    p = d.shell(w=1, h=1, depth=0.08, r=0.33, base=(0.1, 0.2))  # 圓角 0.33（正面線稿 rx20）；底座內縮 0.1、厚 0.2
    f = p.front(px_w=881)
    if d.big:
        p.bevel(4)
    f.cloud(450, 391, 137 if d.big else 158)
