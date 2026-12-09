"""ECS1552P：機架型交換器，48 RJ45（四組，各 6×2）、4 SFP（2×2）、1 Console、5 顆燈。
ECS1552FP、ECS2552FP 畫成一樣；ECS1552 也用這份，只換燈數、沒有 LED Mode 鍵（make(leds=2, mode_key=False)）。
參考 product-icons/ecs1552p_iso.png（量深度）、_front.png（正面圖 2500 寬，正面上緣 y=178、下緣 430）。
實機兩組埠共用一個框；這裡照正面線稿分成四組，組間拉開到留得出縫（大圖 45、小圖 113 像素，小圖才分得出組）。"""

BIG = [(255, 725), (770, 1240), (1285, 1755), (1800, 2270)]
SMALL = [(255, 674), (787, 1206), (1319, 1738), (1851, 2270)]


def make(leds=5, mode_key=True):
    def draw(d):
        b = d.rack(w=1, depth=0.75, h=0.1)
        f = b.front(px_w=2500, px_top=178)
        f.dash(47, 150, 231 if d.big else 240)              # 字樣
        if d.big:
            f.dash(47, 125, 254)                            # 型號字
            ys = (227, 250, 274, 299, 323) if leds == 5 else (227, 252)
            for i, y in enumerate(ys):
                f.dot(186, y, r=.38, on=i == 0)
            f.console(50, 296, 138, 381)
            if mode_key:
                f.circle(186, 356, 14)                      # LED Mode 鍵
            f.dot(228, 366, r=.5)                           # Reset 孔
            for x0, x1 in BIG:
                f.grid(x0, 236, x1, 380, cols=6, bar=(296, 320))
            f.grid(2314, 234, 2462, 377, cols=2, bar=(296, 318))   # SFP 2×2
        else:
            f.dot(186, 232, on=True)
            f.console(50, 296, 138, 381)
            for x0, x1 in SMALL:
                f.grid(x0, 236, x1, 380, cols=6, small=3)
            f.grid(2383, 236, 2462, 380, cols=2, small=1)
    return draw


draw = make()
