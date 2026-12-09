"""EOC600：戶外橋接，直立的長柱，正面兩條直立稜線是大圓角（頂面前緣是圓弧），正面只有 EnGenius 字樣（沒有雲）。
參考 product-icons/eoc600_iso.png、_front.png（正面圖 401 寬、1251 高）。寬：深：高 ≈ 1 : 0.49 : 3.1、前圓角約寬的 0.22，都是從斜角圖量的。"""


def draw(d):
    b = d.column(w=1, depth=0.49, h=3.1, r=0.22)
    f = b.front(px_w=401)
    f.dash(92, 308, 606)                             # EnGenius 字樣
