"""ECC120：槍型攝影機（壁掛），鏡頭朝右下（正面），機身往左上接支臂、壁座。參考 product-icons/ecc120_iso.png、
_front.png（鏡頭面 553 寬）、line-art/ecc120.svg。實機側面只有 EnGenius 字樣、沒有雲：畫字樣短線，照正面線稿加一顆燈。
長度比例是從斜角圖估的。"""


def draw(d):
    c = d.bullet()
    f = c.front(px_w=553)
    if d.big:
        f.rect(85, 85, 468, 462, "frame", r=40)        # 內框（玻璃）
        f.circle(277, 275, 117, "recess")              # 鏡頭外圈
        f.d.add(f'<path d="{f._rr(189, 187, 365, 363, 88)}" fill="var(--ill-fill, #ffffff)"/>')   # 鏡頭
        f.d.add(f'<path d="{f._rr(252, 250, 302, 300, 25)}" fill="var(--ill-line, #4a5568)" stroke="none"/>')
        c.side_dash(0.35, 0.72, -0.02)                  # 側面字樣
        c.side_dot(0.12, 0.28, on=True)                 # 燈
    else:
        f.rect(85, 85, 468, 462, "card", r=40)
        f.circle(277, 275, 117, "recess")
        f.d.add(f'<path d="{f._rr(189, 187, 365, 363, 88)}" fill="var(--ill-fill, #ffffff)"/>')
        f.d.add(f'<path d="{f._rr(247, 245, 307, 305, 30)}" fill="var(--ill-line, #4a5568)" stroke="none"/>')
        c.side_dash(0.35, 0.75, -0.02)
