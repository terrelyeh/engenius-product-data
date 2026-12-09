"""EOC655-C23：外接天線板，圓角方形的薄板，正面中間一個大圓（天線罩），沒有接頭、沒有字樣。
參考 product-icons/eoc655-c23_iso.png、_front.png（正面圖 828 見方，圓心 (413, 413)、半徑 303）。厚度約寬的 0.06（斜角圖量）。"""


def draw(d):
    p = d.shell(w=1, h=1, depth=0.06, r=0.06)
    f = p.front(px_w=828)
    f.circle(413, 413, 303, "panel")
