"""ECW215：桌上型 AP，平放的圓角扁盒。頂面（主面）有雲標誌、字樣短線與上端的橫條燈；網路埠在靠觀看者的短端面：2 個 RJ45＋Reset 孔。
參考 product-icons/ecw215_iso.png、_front.png（俯視）與 line-art/ecw215.svg（座標用正面線稿的單位）。厚度是估的（約寬的 0.3）。"""


def draw(d):
    s = d.slab(w=1, depth=64.4 / 40.4, h=0.3, r=0.2)
    t = s.top(px_w=40.4, px_left=27.8, px_top=9.8)          # 頂面：上端是遠的那頭
    t.led(42, 54, 27, on=True)
    t.cloud(48, 41, 16 if d.big else 14)
    f = s.front(px_w=40.4, px_left=27.8)                     # 端面高約 12
    if d.big:
        f.ports([[45.2, 52.4]], 3.2, 9, 5.6, shape="jack")
        f.circle(59.5, 6.1, 1, "fine")
    else:
        f.ports([[45.2, 52.4]], 3.2, 9, 5.4)
        f.dot(59.5, 6.1)
