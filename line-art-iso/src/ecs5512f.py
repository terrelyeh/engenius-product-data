"""ECS5512F：桌上型交換器（機身較高），12 SFP+（六欄兩列，中間一條標示帶）、1 Console，沒有 RJ45。
參考 product-icons/ecs5512f_iso.png、_front.png（正面圖 1392 寬，正面上緣 y=210、下緣 501）。
比例：斜角圖量深約寬的 0.624（照 ECS2510FP 的量法換算 0.664）；正面高 291/1392≈0.209。正面上緣一排通風孔沒畫（正面線稿也沒畫）。"""

X0, X1, COLS = 597, 1167, 6
TOP, MID0, MID1, BOT = 278, 342, 385, 447


def draw(d):
    b = d.box(w=1, depth=0.664, h=0.209)
    f = b.front(px_w=1392, px_top=210)
    cw = (X1 - X0) / COLS
    f.dash(52, 170, 281)                                    # 字樣
    if d.big:
        f.rect(25, 245, 1362, 472, "panel", r=14)           # 凹槽面板
        f.console(183, 353, 284, 450)
        f.led(366, 380, 400, on=True)                       # Power
        f.led(366, 380, 432)                                # Fault
        f.dot(476, 423, r=.5)                               # Reset 孔
        f.rect(X0, TOP, X1, BOT, "frame")                   # SFP+ 籠子
        f.rect(X0, MID0, X1, MID1, "slot")                  # 中間標示帶
        for i in range(1, COLS):                            # 分隔線只在上下兩列，標示帶不切開
            f.line(X0 + cw * i, TOP, X0 + cw * i, MID0, w=1.1)
            f.line(X0 + cw * i, MID1, X0 + cw * i, BOT, w=1.1)
        for i in range(COLS):                               # 每格的內槽
            a, b2 = X0 + cw * i + 22, X0 + cw * (i + 1) - 22
            f.rect(a, TOP + 22, b2, MID0 - 22, "hole")
            f.rect(a, MID1 + 22, b2, BOT - 22, "hole")
    else:
        f.console(190, 360, 277, 444)
        f.dot(373, 400, r=.6, on=True)
        f.dot(373, 432, r=.6)
        f.rect(X0, TOP, X1, BOT, "pad")
        for i in range(COLS):
            a, b2 = X0 + cw * i + 14, X0 + cw * (i + 1) - 14
            f.rect(a, TOP + 10, b2, MID0 - 6, "block")
            f.rect(a, MID1 + 6, b2, BOT - 10, "block")
