"""ECW220：吸頂 AP，直立圓角方形板（圓角比 ECW536 大）。參考 product-icons/ecw220_iso.png、_front.png（正面圖 847 寬）。
ECW220、220S、230、230S、336 的 icon 與正面線稿相同，iso 畫成一樣（其他檔 import 這份）。"""


def draw(d):
    p = d.plate(w=1, h=1, depth=0.14, r=0.22)      # 厚度同 ECW536；圓角 0.22（正面線稿 rx14，ECW536 是 12）
    f = p.front(px_w=847)
    if d.big:
        p.bevel(4)
    f.cloud(423, 391, 134 if d.big else 155)        # 雲在中間偏上，下方字樣短線
    f.hbar(291, 555, 91)                            # 上緣正中的長橫條燈
