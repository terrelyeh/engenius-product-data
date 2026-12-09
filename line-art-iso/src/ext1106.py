"""EXT1106：PoE 延伸器，淺色、四角圓的小盒。Power 鍵、Reset、PoE In＋4 RJ45（同一個白框，中間一條分隔線）、Link 燈、1 SFP。
參考 product-icons/ext1106_iso.png、_front.png（正面圖 993 寬，正面上緣約 y=97、下緣 265）。
外型用 d.slab（平放的圓角扁盒）：四個直角是圓的；頂面填 --ill-fill、側面一圈 --ill-top，埠畫在靠觀看者那一端。
比例：斜角圖量深約寬的 0.64；高約 0.18（正面圖 168/993≈0.17，加上頂面的圓邊）；頂面圓角估 0.05。"""

PORTS = [[205, 334, 461, 589, 717]]                        # PoE In＋4 RJ45，同一個白框


def draw(d):
    s = d.slab(w=1, depth=0.64, h=0.18, r=0.05)
    f = s.front(px_w=993, px_top=90)
    if d.big:
        t = s.top(px_w=993, px_top=0)
        t.rect(40, 40, 953, 0.64 * 993 - 40, "fine", r=30)  # 頂面內緣
        f.circle(96, 140, 14)                                # Power 鍵
        f.dot(96, 205, r=.55)                                # Reset 孔
        box = f.ports(PORTS, 142, 228, 92, group="frame")[0]
        f.line(270, box[1], 270, box[3])                     # PoE In 與其他埠之間的分隔線
        f.dot(838, 125, on=True)                             # Link Act
        f.sfp(800, 160, 915, 245)
    else:
        f.dot(96, 175, r=.6, on=True)
        f.ports(PORTS, 146, 224, 84, group="frame")          # 白框留著，跟側面分得開
        f.sfp(815, 172, 925, 232)                            # 比 RJ45 扁寬；跟白框留 1.6 以上的縫
