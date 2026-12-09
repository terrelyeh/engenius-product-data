"""EOC610：戶外橋接，圓盤（碟形天線罩）＋背後內縮的圓形底座，正面只有 EnGenius 字樣（沒有雲）。
參考 product-icons/eoc610_iso.png、_front.png（正面圖的圓 x 60–960、y 65–965）。盤厚、底座大小與厚度是從斜角圖估的。"""


def draw(d):
    p = d.shell(w=1, h=1, depth=0.09, r=0.5, base=(0.26, 0.34))  # 底座直徑約盤的 0.48、厚約 0.34
    f = p.front(px_w=900, px_left=60, px_top=65)
    if d.big:
        p.bevel(4)
    f.dash(392, 612, 516)
