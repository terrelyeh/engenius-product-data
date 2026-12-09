"""EOC655：戶外橋接，圓角方形機身（前框＋後殼）、正面上下兩塊直條散熱格柵、中間一條橫帶放 EnGenius 字樣（沒有雲）、
底部兩個防水接頭。參考 product-icons/eoc655_iso.png、_front.png（正面圖 1173 寬，機身 y 0–988，接頭到 1106）。
前框與後殼厚度各約寬的 0.12（斜角圖量），接頭在厚度上的位置是估的。格柵 29 條只畫幾條代表。"""


def draw(d):
    p = d.housing(w=1, h=988 / 1173, depth=0.12, r=0.094, base=(0.012, 0.12))
    for fx in (440 / 1173, 740 / 1173):
        p.block(fx, 0.5, 0.12, 0.12, -0.11, -0.022)     # 接頭螺帽（寬）
        p.block(fx, 0.5, 0.092, 0.092, -0.025, 0.02)    # 接頭頸（窄，貼著機身）
    f = p.front(px_w=1173)
    f.rect(108, 408, 1063, 572, "pad")                   # 中間橫帶
    if d.big:
        f.rect(45, 45, 1128, 943, "panel", r=92)          # 前框內緣
        xs = [108 + 106 * i for i in range(10)]
        f.vlines(xs, 92, 380)
        f.vlines(xs, 600, 896)
    else:
        xs = [108 + 191 * i for i in range(6)]
        f.vlines(xs, 100, 372)
        f.vlines(xs, 608, 888)
    f.dash(480, 690, 490)
