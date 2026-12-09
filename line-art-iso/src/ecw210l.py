"""ECW210L：吸頂 AP，微鼓的枕形板（轉角比 ECW130 大、外鼓比較小），上緣正中一顆小燈。
參考 product-icons/ecw210l_iso.png、_front.png（正面圖 896 寬）。外型照正面線稿 line-art/ecw210l.svg：轉角 12/60、外鼓 1.2/60。"""


def draw(d):
    p = d.shell(w=1, h=1, depth=0.14, r=0.2, bulge=0.02)
    f = p.front(px_w=896)
    if d.big:
        p.bevel(4)
        f.hbar(440, 455, 121, w=2.4)                 # 上緣正中的小燈
    else:
        f.hbar(434, 461, 121, w=2)
    f.cloud(448, 431, 137 if d.big else 158)
