"""ECW212L：吸頂 AP，跟 ECW220 同外型（圓角 0.22），上緣長橫條燈＋下緣正中直條燈（照正面線稿）。
參考 product-icons/ecw212l_iso.png、_front.png（正面圖 847 寬）。ECW516L 的 icon 與正面線稿相同，畫成一樣。"""


def draw(d):
    p = d.plate(w=1, h=1, depth=0.14, r=0.22)
    f = p.front(px_w=847)
    if d.big:
        p.bevel(4)
    f.cloud(423, 391, 134 if d.big else 155)
    f.hbar(291, 555, 91)                            # 上緣長橫條燈
    f.bar(423, 755, 802)                            # 下緣正中直條燈（位置同 ECW536）
