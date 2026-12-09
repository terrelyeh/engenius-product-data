"""戶外 AP 的共用寫法（給 ecw160、260、270、560 import）：機身＋上下天線＋底部防水接頭。
座標用 line-art/<型號>.svg（96 畫布）的單位當像素。"""


def extents(h, depth, ups, downs, top_len, bottom_len):
    """天線伸出機身剪影上下多少（同一套比例，寬＝1）：給 plate(top=, bottom=) 縮放置中用。"""
    top = max(0, max(top_len * h - ((1 - fx) + (1 - fd) * depth) / 2 for fx, fd in ups)) if ups else 0
    bot = max(0, max(bottom_len * h - (fx + fd * depth) / 2 for fx, fd in downs)) if downs else 0
    return top + 0.03, bot + 0.03


def outdoor(d, *, x0, y0, x1, y1, r, depth, ups, downs, top_len, bottom_len, blocks=(), aw=None):
    """x0..x1、y0..y1：正面線稿裡機身的框；r：圓角（同單位）；depth：厚度（以寬為 1）。
    ups、downs：天線位置 [(fx, fd)]；top_len、bottom_len：天線長度（以機身高為 1）。
    blocks：底部接頭 [(fx, fd, 寬, 深, 上緣, 下緣)]，寬深以機身寬為 1、高度以機身高為 1。
    aw：天線粗細（(大圖, 小圖)，畫布單位）。"""
    w, h = x1 - x0, y1 - y0
    hr = h / w
    top, bot = extents(hr, depth, ups, downs, top_len, bottom_len)
    if blocks:
        bot = max(bot, max(-b[5] * hr - (b[0] + b[1] * depth) / 2 for b in blocks) + 0.03)
    p = d.plate(w=1, h=hr, depth=depth, r=r / w, top=top, bottom=bot)
    aw = aw[0 if d.big else 1] if aw else None
    for fx, fd in downs:
        p.antenna(fx, fd, bottom_len, up=False, w=aw)
    for b in blocks:
        p.block(*b)
    for fx, fd in ups:
        p.antenna(fx, fd, top_len, w=aw)
    return p, p.front(px_w=w, px_left=x0, px_top=y0)
