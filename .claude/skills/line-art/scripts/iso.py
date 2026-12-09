#!/usr/bin/env python3
"""iso 線稿（等角斜視）的畫圖工具。只用標準函式庫。畫法規則在 ../references/iso.md。

每個型號寫一個描述檔 line-art-iso/src/<型號>.py，裡面一個 draw(d) 函式；同一份描述畫大圖和小圖，
用 d.big 決定細節等級。這支程式把描述算成 SVG：

  python3 .claude/skills/line-art/scripts/iso.py line-art-iso/src/ecw536.py ...   產生 line-art-iso/{large,small}/<型號>.svg
  python3 .claude/skills/line-art/scripts/iso.py --all                            line-art-iso/src/ 全部重產
  python3 .claude/skills/line-art/scripts/iso.py --all --check                    只檢查 SVG 是不是最新的，不寫檔
  python3 .claude/skills/line-art/scripts/iso.py <描述檔> --out /tmp/line-art-work 試畫時寫到暫存資料夾（底下一樣分 large、small）

描述檔範例（完整說明見 iso.md 第 8 節）：

    def draw(d):
        b = d.box(w=1, depth=0.66, h=0.17)        # 實機比例：寬 1、深、 高；自動縮放置中
        f = b.front(px_w=1245, px_top=168)       # 正面用正面圖的像素座標（圖寬、正面上緣的 y）
        f.dash(47, 143, 222)                     # 字樣短線
        f.led(188, 203, 219, on=True)            # 指示燈
        f.ports([[719, 821, 923, 1025]], 226, 318, 80, group="slot")   # 一排埠，會檢查留縫

座標系：寬 x 往右上 30°、深 d 往左上 30°、高 z 往上。螢幕 X = ox + (x − d)·cos30，Y = oy − (x + d)·0.5 − z。
"""
import argparse, importlib.util, math, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[4]
C, S = math.cos(math.radians(30)), 0.5

LINE = "var(--ill-line, #4a5568)"
FILL = "var(--ill-fill, #ffffff)"
TOP = "var(--ill-top, #efe9dc)"
DET = "var(--ill-detail, #8a94a3)"
LED = "var(--ill-led, #0277BD)"

OUTLINE, EDGE, DETAIL, FINE, LEDW = 1.6, 1.1, 1.1, 0.8, 1.4
GAP = 1.2  # 相鄰兩條線之間看得到的空隙


def need(a, b):
    """兩個形狀（線寬 a、b；實心無線給 0）的座標間距至少要多少，才留得出 GAP 的縫。"""
    return GAP + (a + b) / 2


# ---------------- 輸出 ----------------
def num(v):
    s = f"{v:.1f}".rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def pt(p):
    return f"{num(p[0])} {num(p[1])}"


def el(tag, **a):
    return "<" + tag + "".join(f' {k.replace("_", "-")}="{v}"' for k, v in a.items()) + "/>"


# ---------------- 曲線（本地座標，換算後仍是貝茲曲線）----------------
def arc_bez(c, r, a0, a1):
    a0, a1 = math.radians(a0), math.radians(a1)
    k = 4 / 3 * math.tan((a1 - a0) / 4)
    p0 = (c[0] + r * math.cos(a0), c[1] + r * math.sin(a0))
    p3 = (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1))
    return [("C", (p0[0] - k * r * math.sin(a0), p0[1] + k * r * math.cos(a0)),
             (p3[0] + k * r * math.sin(a1), p3[1] - k * r * math.cos(a1)), p3)]


def rrect_segs(x0, y0, x1, y1, r):
    w, h = x1 - x0, y1 - y0
    r = max(0, min(r, w / 2, h / 2))
    if r == 0:
        return [("M", (x0, y0)), ("L", (x1, y0)), ("L", (x1, y1)), ("L", (x0, y1)), ("Z",)]
    cs = {"TL": (x0 + r, y0 + r), "TR": (x1 - r, y0 + r), "BR": (x1 - r, y1 - r), "BL": (x0 + r, y1 - r)}
    s = [("M", (x0 + r, y0)), ("L", (x1 - r, y0))] + arc_bez(cs["TR"], r, -90, 0)
    s += [("L", (x1, y1 - r))] + arc_bez(cs["BR"], r, 0, 90)
    s += [("L", (x0 + r, y1))] + arc_bez(cs["BL"], r, 90, 180)
    s += [("L", (x0, y0 + r))] + arc_bez(cs["TL"], r, 180, 270) + [("Z",)]
    return s


def to_d(segs, T):
    out = []
    for s in segs:
        if s[0] == "Z":
            out.append("Z")
        elif s[0] in "ML":
            out.append(s[0] + pt(T(s[1])))
        else:
            out.append("C" + " ".join(pt(T(q)) for q in s[1:]))
    return "".join(out)


def _arc_pts(p0, r, sweep, p1, n):
    (x1, y1), (x2, y2) = p0, p1
    dx, dy = (x1 - x2) / 2, (y1 - y2) / 2
    d2 = dx * dx + dy * dy
    r = max(r, math.sqrt(d2))
    co = (1 if sweep == 0 else -1) * math.sqrt(max(0, (r * r - d2) / d2))
    cx, cy = co * dy + (x1 + x2) / 2, -co * dx + (y1 + y2) / 2
    a0, a1 = math.atan2(y1 - cy, x1 - cx), math.atan2(y2 - cy, x2 - cx)
    da = a1 - a0
    if sweep and da < 0:
        da += 2 * math.pi
    if not sweep and da > 0:
        da -= 2 * math.pi
    return [(cx + r * math.cos(a0 + da * i / n), cy + r * math.sin(a0 + da * i / n)) for i in range(1, n + 1)]


def cloud_pts(cx, cy, width):
    """style.md 的大雲（16 寬）放大到 width，回傳點列（之後再換算）。"""
    k = width / 16
    P = lambda x, y: (cx + x * k, cy + y * k)
    pts = [P(-6.5, 4), P(6.5, 4)]
    pts += _arc_pts(P(6.5, 4), 3.5 * k, 0, P(6.9, -3), 8)
    pts += _arc_pts(P(6.9, -3), 5.7 * k, 0, P(-3.7, -4.4), 12)
    pts += _arc_pts(P(-3.7, -4.4), 4.6 * k, 0, P(-6.5, 4), 10)
    return pts


def jack_pts(x0, y0, x1, y1, down=False, tab=0.46):
    """RJ45 開口：兩肩＋中間卡榫缺口（down=True 缺口朝下，例如 Gateway 的 Console）。"""
    w, h = x1 - x0, y1 - y0
    sh, tw = h * 0.24, w * tab
    a, b = x0 + (w - tw) / 2, x0 + (w + tw) / 2
    if not down:
        return [(x0, y0 + sh), (a, y0 + sh), (a, y0), (b, y0), (b, y0 + sh), (x1, y0 + sh), (x1, y1), (x0, y1)]
    return [(x0, y0), (x1, y0), (x1, y1 - sh), (b, y1 - sh), (b, y1), (a, y1), (a, y1 - sh), (x0, y1 - sh)]


# ---------------- 畫布 ----------------
class Drawing:
    """一張圖。d.big：大圖（240）為 True、小圖（96）為 False。d.n：畫布邊長。"""

    def __init__(self, big):
        self.big = big
        self.n = 240 if big else 96
        self.items = []

    def add(self, s):
        self.items.append(s)

    def box(self, w, depth, h, fit=0.9, dy=0, top=0, bottom=0):
        """盒子（交換器、Gateway、NVS）：寬 w、深 depth、高 h 是實機比例，自動縮放到畫布的 fit 倍並置中。
        top、bottom：機身上下多出來的高度（天線、接頭，同一套比例），縮放置中時一起算進去。"""
        return Box(self, w, depth, h, fit, dy, top, bottom)

    def plate(self, w, h, depth, r, fit=0.9, dy=-1, top=0, bottom=0):
        """直立的圓角板（吸頂 AP 掛牆的樣子）：正面 w×h、厚度 depth、圓角 r，皆為比例（以 w 為 1 也行）。
        top、bottom：同 box()。"""
        return Plate(self, w, h, depth, r, fit, dy, top, bottom)

    def dome(self, height=0.62, rim=0.9, bubble=0.72, fit=0.84):
        """吸頂半球攝影機（從斜下方看）：以頂座半徑為 1，外殼高 height、外殼下緣半徑 rim、透明罩半徑 bubble。"""
        return Dome(self, height, rim, bubble, fit)

    def svg(self):
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.n} {self.n}" width="{self.n}" height="{self.n}" '
                f'fill="none" stroke="{LINE}" stroke-width="{OUTLINE}" stroke-linecap="round" stroke-linejoin="round">')
        return head + "\n" + "\n".join(self.items) + "\n</svg>\n"


class Face:
    """一個平面上的畫筆。座標用參考圖的像素（px），自動換到畫布。T：本地（畫布單位）→ 螢幕。"""

    def __init__(self, d, T, k, x_off=0, y_off=0):
        self.d, self.T, self.k, self.x_off, self.y_off = d, T, k, x_off, y_off

    def L(self, x, y):
        """像素 → 本地座標（畫布單位）。"""
        return ((x - self.x_off) * self.k, (y - self.y_off) * self.k)

    def S(self, x, y):
        """像素 → 螢幕座標。"""
        return self.T(self.L(x, y))

    def u(self, px):
        """像素長度 → 畫布長度。"""
        return px * self.k

    def _poly(self, pts_px, close=True):
        return "M" + "L".join(pt(self.S(*p)) for p in pts_px) + ("Z" if close else "")

    def _rr(self, x0, y0, x1, y1, r_px):
        a, b = self.L(x0, y0), self.L(x1, y1)
        return to_d(rrect_segs(a[0], a[1], b[0], b[1], self.u(r_px)), self.T)

    # ---- 基本形狀：role 決定顏色與線寬，畫的人不用記 ----
    ROLES = {
        "frame": dict(stroke=DET, stroke_width=DETAIL, fill=FILL),   # 埠框、Console 框、按鈕、托盤
        "hole": dict(stroke=DET, stroke_width=FINE, fill=TOP),       # 開口、內槽、標籤條
        "panel": dict(stroke=DET, stroke_width=DETAIL),              # 凹槽面板、導角（只有線）
        "recess": dict(stroke=DET, stroke_width=DETAIL, fill=TOP),   # 凹進去的槽（NVS 硬碟槽）
        "slot": dict(stroke=DET, stroke_width=FINE, fill=TOP),       # 埠槽
        "fine": dict(stroke=DET, stroke_width=FINE),                 # 細線框
        "card": dict(stroke=DET, stroke_width=FINE, fill=FILL),      # 小圖的托盤、白框（細線）
        "block": dict(fill=DET, stroke="none"),                      # 小圖的實心埠
        "pad": dict(fill=TOP, stroke="none"),                        # 小圖的埠槽底色
    }
    WIDTH = {"frame": DETAIL, "hole": FINE, "panel": DETAIL, "recess": DETAIL, "slot": FINE, "fine": FINE, "card": FINE, "block": 0, "pad": 0}

    def rect(self, x0, y0, x1, y1, role="frame", r=0):
        """長方形（正面上會變平行四邊形）。r 是圓角（像素）。"""
        d = self._rr(x0, y0, x1, y1, r) if r else self._poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)])
        self.d.add(el("path", d=d, **self.ROLES[role]))

    def circle(self, cx, cy, r, role="frame"):
        """平面上的圓（按鈕）；換算後是斜橢圓。"""
        self.rect(cx - r, cy - r, cx + r, cy + r, role, r)

    def jack(self, x0, y0, x1, y1, down=False, fill=TOP):
        self.d.add(el("path", d=self._poly(jack_pts(x0, y0, x1, y1, down)), stroke=DET, stroke_width=FINE, fill=fill))

    def line(self, x0, y0, x1, y1, w=FINE):
        self.d.add(el("path", d=f"M{pt(self.S(x0, y0))}L{pt(self.S(x1, y1))}", stroke=DET, stroke_width=num(w)))

    def dash(self, x0, x1, y):
        """字樣短線（Logo、型號字一律用短線表示）。"""
        self.line(x0, y, x1, y, DETAIL)

    def led(self, x0, x1, y, on=False):
        """短橫條的燈。on=True 用 --ill-led（一張一兩處）。"""
        self.d.add(el("path", d=f"M{pt(self.S(x0, y))}L{pt(self.S(x1, y))}", stroke=LED if on else DET, stroke_width=num(LEDW)))

    def bar(self, x, y0, y1, on=True, w=None):
        """直條的燈（AP 下緣那種）。"""
        w = w or (2.6 if self.d.big else 2)
        self.d.add(el("path", d=f"M{pt(self.S(x, y0))}L{pt(self.S(x, y1))}", stroke=LED if on else DET, stroke_width=num(w)))

    def dot(self, x, y, r=None, on=False):
        """圓點的燈或 Reset 孔；r 是畫布單位，預設大圖 .55、小圖 .5。"""
        r = r or (.55 if self.d.big else .5)
        X, Y = self.S(x, y)
        self.d.add(el("circle", cx=num(X), cy=num(Y), r=num(r), fill=LED if on else DET, stroke="none"))

    def cloud(self, cx, cy, width, wordmark=True):
        """雲標誌（中心 cx, cy，寬 width，都用像素）；wordmark=True 在下方加字樣短線。"""
        pts = cloud_pts(cx, cy, width)
        self.d.add(el("path", d=self._poly(pts), stroke=DET, stroke_width=num(DETAIL)))
        if wordmark:
            k = width / 16
            self.dash(cx - 6.5 * k, cx + 6.5 * k, cy + 9.8 * k)

    # ---- 元件：外框＋裡面的開口，開口會自動縮到留得出縫，放不下就不畫 ----
    def _inner(self, x0, y0, x1, y1, min_px=1.0):
        p = need(DETAIL, FINE) / self.k
        if (x1 - x0) - 2 * p < min_px / self.k or (y1 - y0) - 2 * p < min_px / self.k:
            return None
        return x0 + p, y0 + p, x1 - p, y1 - p

    def console(self, x0, y0, x1, y1, down=False):
        """Console（RJ45）：白框＋開口。小圖改成實心塊。"""
        if not self.d.big:
            return self.rect(x0, y0, x1, y1, "block")
        self.rect(x0, y0, x1, y1, "frame", r=4)
        i = self._inner(x0, y0, x1, y1)
        if i:
            self.jack(*i, down=down)

    def sfp(self, x0, y0, x1, y1, tab_y=None):
        """SFP：籠子＋內槽（放得下才畫）＋上方拉環（tab_y，只有大圖）。小圖改成實心塊。"""
        if not self.d.big:
            return self.rect(x0, y0, x1, y1, "block")
        self.rect(x0, y0, x1, y1, "frame")
        i = self._inner(x0, y0, x1, y1)
        if i:
            self.rect(*i, "hole")
        if tab_y is not None:
            w = x1 - x0
            self.dash(x0 + w * .3, x1 - w * .3, tab_y)

    def usb(self, x0, y0, x1, y1):
        """USB：框＋舌片（放得下才畫）。小圖改成實心塊。"""
        if not self.d.big:
            return self.rect(x0, y0, x1, y1, "block")
        self.rect(x0, y0, x1, y1, "frame", r=3)
        i = self._inner(x0, y0, x1, y1, .4)
        if i:
            self.rect(*i, "hole")

    def ports(self, groups, y0, y1, w, group=None, shape=None, pad=None):
        """一排或幾組同樣大小的埠。groups：每組埠中心的 x（像素）列表，例如 [[918, 1040, 1160, 1280], [1440, ...]]。
        y0、y1：埠的上下緣；w：埠寬（像素）。
        shape：jack（RJ45 開口，大圖預設）、hole（方開口）、block（實心塊，小圖預設）。
        group：每組外面的框 —— None、"frame"（白框 0.8 線）、"slot"（--ill-top 底 0.8 線）、"pad"（--ill-top 底、無線，小圖用）。
        pad：埠到組框的距離（畫布單位），不給就用最小值。留縫不夠會丟 ValueError，訊息會說差多少。"""
        shape = shape or ("jack" if self.d.big else "block")
        sw = {"jack": FINE, "hole": FINE, "block": 0}[shape]
        gw = {None: None, "frame": FINE, "slot": FINE, "pad": 0}[group]
        k = self.k
        for g in groups:
            for a, b in zip(g, g[1:]):
                gap = (b - a - w) * k
                if gap < need(sw, sw) - 1e-6:
                    raise ValueError(f"埠 {a}→{b} 的間距 {gap:.2f} 小於 {need(sw, sw):.2f}：把 w 改小，或少畫幾格")
        boxes = []
        if gw is not None:
            p = pad if pad is not None else (0.5 if (sw == 0 and gw == 0) else need(sw, gw))
            if pad is not None and sw + gw > 0 and pad < need(sw, gw) - 1e-6:
                raise ValueError(f"pad {pad} 小於 {need(sw, gw):.2f}")
            pp = p / k
            boxes = [(g[0] - w / 2 - pp, y0 - pp, g[-1] + w / 2 + pp, y1 + pp) for g in groups]
            for a, b in zip(boxes, boxes[1:]):
                gap = (b[0] - a[2]) * k
                if gap < need(gw, gw) - 1e-6:
                    raise ValueError(f"兩組埠框之間只有 {gap:.2f}，要 {need(gw, gw):.2f}：把 w 改小")
            for bx in boxes:
                self.rect(*bx, group, r=0 if group == "pad" else 6)
        inner_fill = FILL if group in ("slot", "pad") else TOP
        for g in groups:
            for c in g:
                x0, x1 = c - w / 2, c + w / 2
                if shape == "jack":
                    self.jack(x0, y0, x1, y1, fill=inner_fill)
                elif shape == "hole":
                    self.d.add(el("path", d=self._poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), stroke=DET, stroke_width=FINE, fill=inner_fill))
                else:
                    self.rect(x0, y0, x1, y1, "block")
        return boxes


class Box:
    def __init__(self, d, w, depth, h, fit, dy, top=0, bottom=0):
        n = d.n
        xs, ys = (w + depth) * C, (w + depth) * S + h
        s = min(fit * n / xs, fit * n / (ys + top + bottom))
        self.d, self.s = d, s
        self.W, self.D, self.H = w * s, depth * s, h * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + (ys + top - bottom) * s / 2 + dy
        self._body()

    def P(self, x, d, z):
        """產品座標（畫布單位）→ 螢幕。"""
        return (self.ox + (x - d) * C, self.oy - (x + d) * S - z)

    def T(self, q):
        """正面本地座標（p 往右、q 從上緣往下）→ 螢幕。"""
        return (self.ox + q[0] * C, self.oy - self.H + q[1] - q[0] * S)

    def front(self, px_w, px_top=0, px_left=0):
        """正面的畫筆：參考正面圖的寬 px_w，正面上緣在圖上的 y＝px_top、左緣 x＝px_left。"""
        return Face(self.d, self.T, self.W / px_w, px_left, px_top)

    def _body(self):
        P, W, D, H = self.P, self.W, self.D, self.H
        A, B, Cc, Dd = P(0, 0, 0), P(W, 0, 0), P(W, 0, H), P(0, 0, H)
        TB, TL, SB = P(W, D, H), P(0, D, H), P(0, D, 0)
        d = lambda *ps: "M" + "L".join(pt(p) for p in ps) + "Z"
        for s in (el("path", d=d(Dd, Cc, TB, TL), fill=TOP, stroke="none"),
                  el("path", d=d(A, Dd, TL, SB), fill=TOP, stroke="none"),
                  el("path", d=d(A, B, Cc, Dd), fill=FILL, stroke="none"),
                  el("path", d=f"M{pt(TL)}L{pt(Dd)}L{pt(Cc)}M{pt(Dd)}L{pt(A)}", stroke_width=num(EDGE)),
                  el("path", d=d(A, B, Cc, TB, TL, SB))):
            self.d.add(s)


class Plate:
    """直立圓角板。剪影＝前後兩個圓角方形＋兩條切線（切點在右上、左下圓角的 45° 處）。"""

    def __init__(self, d, w, h, depth, r, fit, dy, top=0, bottom=0):
        n = d.n
        xs, ys = (w + depth) * C, (w + depth) * S + h
        s = min(fit * n / xs, fit * n / (ys + top + bottom))
        self.d, self.s = d, s
        self.W, self.H, self.D, self.R = w * s, h * s, depth * s, r * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + (ys + top - bottom) * s / 2 + dy
        self._body()

    def T(self, q, back=0):
        return (self.ox + (q[0] - back) * C, self.oy - self.H + q[1] - q[0] * S - back * S)

    def front(self, px_w, px_top=0, px_left=0):
        return Face(self.d, self.T, self.W / px_w, px_left, px_top)

    def _body(self):
        W, H, r = self.W, self.H, self.R
        F, Fb = self.T, (lambda q: self.T(q, self.D))
        cs = {"TL": (r, r), "TR": (W - r, r), "BR": (W - r, H - r), "BL": (r, H - r)}
        R = lambda c, a: (cs[c][0] + r * math.cos(math.radians(a)), cs[c][1] + r * math.sin(math.radians(a)))
        tr, bl = R("TR", -45), R("BL", 135)
        far = arc_bez(cs["TR"], r, -45, -90) + [("L", R("TL", -90))] + arc_bez(cs["TL"], r, -90, -180) + [("L", R("BL", 180))] + arc_bez(cs["BL"], r, 180, 135)
        near = arc_bez(cs["BL"], r, 135, 90) + [("L", R("BR", 90))] + arc_bez(cs["BR"], r, 90, 0) + [("L", R("TR", 0))] + arc_bez(cs["TR"], r, 0, -45)
        rev = arc_bez(cs["BL"], r, 135, 180) + [("L", R("TL", 180))] + arc_bez(cs["TL"], r, 180, 270) + [("L", R("TR", -90))] + arc_bez(cs["TR"], r, -90, -45)
        self.d.add(el("path", d="M" + pt(F(bl)) + to_d(rev, F) + "L" + pt(Fb(tr)) + to_d(far, Fb) + "Z", fill=TOP, stroke="none"))
        self.d.add(el("path", d=to_d(rrect_segs(0, 0, W, H, r), F), fill=FILL, stroke="none"))
        self.d.add(el("path", d="M" + pt(Fb(tr)) + to_d(far, Fb) + "L" + pt(F(bl)) + to_d(near, F) + "Z"))
        self.d.add(el("path", d="M" + pt(F(tr)) + to_d(far, F), stroke_width=num(EDGE)))

    def bevel(self, inset=4):
        """正面周圍的導角細線（大圖用）。inset 是畫布單位。"""
        self.d.add(el("path", d=to_d(rrect_segs(inset, inset, self.W - inset, self.H - inset, self.R - inset), self.T),
                      stroke=DET, stroke_width=num(FINE)))


class Dome:
    """吸頂半球：等角座標上下翻轉（從斜下方看）。水平圓 → 橢圓 rx=1.2247R、ry=0.7071R；球的輪廓是半徑 1.2247R 的圓。"""

    def __init__(self, d, height, rim, bubble, fit):
        n = d.n
        tot_w, tot_h = 2 * 1.2247, .7071 + height + 1.2247 * bubble
        s = min(fit * n / tot_w, fit * n / tot_h)
        self.d, self.s = d, s
        self.X0 = n / 2
        self.Y0 = n / 2 - tot_h * s / 2 + .7071 * s
        self.yb = self.Y0 + height * s
        ex, ey = 1.2247 * s, .7071 * s
        X0, Y0, yb = self.X0, self.Y0, self.yb
        rr, rry = 1.2247 * bubble * s, .7071 * bubble * s
        d.add(el("path", d=f"M{num(X0 - ex)} {num(Y0)}A{num(ex)} {num(ey)} 0 0 1 {num(X0 + ex)} {num(Y0)}"
                          f"L{num(X0 + ex * rim)} {num(yb)}A{num(ex * rim)} {num(ey * rim)} 0 0 1 {num(X0 - ex * rim)} {num(yb)}Z", fill=FILL))
        d.add(el("ellipse", cx=num(X0), cy=num(yb), rx=num(ex * rim), ry=num(ey * rim), fill=TOP, stroke_width=num(EDGE)))
        d.add(el("path", d=f"M{num(X0 - rr)} {num(yb)}A{num(rr)} {num(rry)} 0 0 1 {num(X0 + rr)} {num(yb)}"
                          f"A{num(rr)} {num(rr)} 0 0 1 {num(X0 - rr)} {num(yb)}Z", fill=FILL, stroke="none"))
        d.add(el("path", d=f"M{num(X0 + rr)} {num(yb)}A{num(rr)} {num(rr)} 0 0 1 {num(X0 - rr)} {num(yb)}"))
        d.add(el("path", d=f"M{num(X0 - rr)} {num(yb)}A{num(rr)} {num(rry)} 0 0 1 {num(X0 + rr)} {num(yb)}", stroke_width=num(EDGE)))
        d.add(el("path", d=f"M{num(X0 + ex * rim)} {num(yb)}L{num(X0 + ex)} {num(Y0)}A{num(ex)} {num(ey)} 0 0 0 {num(X0 - ex)} {num(Y0)}L{num(X0 - ex * rim)} {num(yb)}"))

    def lens(self, dx=.12, dy=.44, ring=.34, lens=.19, center=.07):
        """鏡頭朝觀看者：外圈＋鏡頭＋實心中心點（不加其他線）。位置與半徑以頂座半徑為 1，相對透明罩底圓的中心。"""
        s, x, y = self.s, self.X0 + dx * self.s, self.yb + dy * self.s
        self.d.add(el("circle", cx=num(x), cy=num(y), r=num(ring * s), stroke=DET, stroke_width=num(DETAIL), fill=TOP))
        self.d.add(el("circle", cx=num(x), cy=num(y), r=num(lens * s), fill=FILL))
        self.d.add(el("circle", cx=num(x), cy=num(y), r=num(center * s), fill=LINE, stroke="none"))

    def cloud(self, dx=.66, dy=-.12, width=None):
        """外殼上的雲標誌；dx、dy 以頂座半徑為 1、相對頂座中心；width 是畫布單位（預設大圖 16.8、小圖 8）。"""
        width = width or (16.8 if self.d.big else 8)
        pts = cloud_pts(self.X0 + dx * self.s, self.Y0 + dy * self.s, width)
        self.d.add(el("path", d="M" + "L".join(pt(p) for p in pts) + "Z", stroke=DET, stroke_width=num(DETAIL)))


# ---------------- 戶外 AP：天線、防水接頭；桌上型：圓角扁盒（2026-12 iso-ap2 新增）----------------
def _iso_P(body, x, dd, z):
    """機身（Box、Plate、Slab）的產品座標（畫布單位）→ 螢幕。"""
    return (body.ox + (x - dd) * C, body.oy - (x + dd) * S - z)


def _under(d, s):
    """畫在機身之前（被機身擋住的東西：往下的天線、底部接頭）。照呼叫的順序排，先叫的在最底。"""
    i = getattr(d, "_under_i", 0)
    d.items.insert(i, s)
    d._under_i = i + 1


def antenna(body, fx, fd, length, up=True, w=None, sw=None):
    """外接天線（直立的圓柱）。fx：在機身寬度上的位置（0–1，正面左→右）；fd：在厚度上的位置（0 正面、1 背面）；
    length：天線長度，以機身高度為 1（iso 規則：可縮成機身高度的 1/3–1/2）。
    up=True 從頂面往上（畫在機身之後）；up=False 從底部往下（畫在機身之前，上段被機身擋住）。
    w：天線粗細（畫布單位，預設大圖 5、小圖 2.4）；sw：外框線寬（預設大圖 1.6、小圖 1.1）。"""
    d = body.d
    w = w or (5 if d.big else 2.4)
    sw = sw or (OUTLINE if d.big else EDGE)
    hw = w / 2
    x, dd, L = fx * body.W, fd * body.D, length * body.H
    if up:
        cx, yb = _iso_P(body, x, dd, body.H)
        yt = yb - L
        ry = hw * 0.577
        path = (f"M{num(cx - hw)} {num(yb)}L{num(cx - hw)} {num(yt + hw)}A{num(hw)} {num(hw)} 0 0 1 {num(cx + hw)} {num(yt + hw)}"
                f"L{num(cx + hw)} {num(yb)}A{num(hw)} {num(ry)} 0 0 1 {num(cx - hw)} {num(yb)}Z")
        d.add(el("path", d=path, fill=FILL, stroke_width=num(sw)))
    else:
        cx, y0 = _iso_P(body, x, dd, body.H * 0.15)   # 上端藏在機身後面
        yt = _iso_P(body, x, dd, -L)[1]
        path = (f"M{num(cx - hw)} {num(y0)}L{num(cx - hw)} {num(yt - hw)}A{num(hw)} {num(hw)} 0 0 0 {num(cx + hw)} {num(yt - hw)}"
                f"L{num(cx + hw)} {num(y0)}Z")
        _under(d, el("path", d=path, fill=FILL, stroke_width=num(sw)))


def iso_block(body, fx, fd, wx, wd, z0, z1, under=True, sw=None):
    """小方塊（防水接頭、螺帽）：中心在機身寬度 fx、厚度 fd（0–1）；寬 wx、深 wd 以機身寬為 1；
    z0、z1 是上下緣的高度，以機身高度為 1（機身底面＝0，往下是負的）。
    三面都填 --ill-top。under=True 畫在機身之前（底部接頭被機身擋住的部分自然藏起來）。"""
    d = body.d
    sw = sw or (OUTLINE if d.big else EDGE)
    W, D, H = body.W, body.D, body.H
    x0, x1 = fx * W - wx * W / 2, fx * W + wx * W / 2
    d0, d1 = fd * D - wd * W / 2, fd * D + wd * W / 2
    za, zb = z0 * H, z1 * H
    P = lambda x, dd, z: _iso_P(body, x, dd, z)
    A, B, Cc, Dd = P(x0, d0, za), P(x1, d0, za), P(x1, d0, zb), P(x0, d0, zb)
    TB, TL, SB = P(x1, d1, zb), P(x0, d1, zb), P(x0, d1, za)
    poly = lambda *ps: "M" + "L".join(pt(p) for p in ps) + "Z"
    out = [el("path", d=poly(A, B, Cc, TB, TL, SB), fill=TOP, stroke="none"),
           el("path", d=f"M{pt(TL)}L{pt(Dd)}L{pt(Cc)}M{pt(Dd)}L{pt(A)}", stroke_width=num(EDGE if d.big else FINE)),
           el("path", d=poly(A, B, Cc, TB, TL, SB), stroke_width=num(sw))]
    for s in out:
        _under(d, s) if under else d.add(s)


def _hull(pts):
    """凸包（monotone chain），回傳逆時針點列。"""
    pts = sorted(set((round(p[0], 3), round(p[1], 3)) for p in pts))
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in pts:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(pts):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


class Slab:
    """平放的圓角扁盒（桌上型 AP，例 ECW215）：頂面是圓角長方形，四個直角都是圓的、側面連成一圈沒有稜線。
    頂面是產品的主面（Logo、燈），填 --ill-fill；側面一圈填 --ill-top。正面（d=0 那一端）的平直段可以畫埠。"""

    def __init__(self, d, w, depth, h, r, fit, dy, n_arc=10):
        n = d.n
        xs, ys = (w + depth) * C, (w + depth) * S + h
        s = min(fit * n / xs, fit * n / ys)
        self.d, self.s = d, s
        self.W, self.D, self.H, self.R = w * s, depth * s, h * s, r * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + ys * s / 2 + dy
        W, D, R = self.W, self.D, self.R
        loc = []
        for (cx, cd, a0) in ((W - R, R, 270), (W - R, D - R, 0), (R, D - R, 90), (R, R, 180)):
            for i in range(n_arc + 1):
                a = math.radians(a0 + 90 * i / n_arc)
                loc.append((cx + R * math.cos(a), cd + R * math.sin(a)))
        top = [_iso_P(self, x, dd, self.H) for x, dd in loc]
        bot = [_iso_P(self, x, dd, 0) for x, dd in loc]
        hull = _hull(top + bot)
        poly = lambda ps: "M" + "L".join(pt(p) for p in ps) + "Z"
        d.add(el("path", d=poly(hull), fill=TOP, stroke="none"))
        d.add(el("path", d=poly(top), fill=FILL, stroke="none"))
        d.add(el("path", d=poly(top), stroke_width=num(EDGE)))
        d.add(el("path", d=poly(hull)))

    def top(self, px_w, px_top=0, px_left=0):
        """頂面的畫筆：參考圖是俯視圖（正面圖），寬 px_w；圖的上緣在最遠端（d=D），下緣靠正面。"""
        T = lambda q: _iso_P(self, q[0], self.D - q[1], self.H)
        return Face(self.d, T, self.W / px_w, px_left, px_top)

    def front(self, px_w, px_top=0, px_left=0):
        """正面（d=0 那一端，埠所在）的畫筆：寬 px_w 對應整個機身寬（兩側圓角那段不平，東西放中間）。"""
        T = lambda q: _iso_P(self, q[0], 0, self.H - q[1])
        return Face(self.d, T, self.W / px_w, px_left, px_top)


def _drawing_slab(self, w, depth, h, r, fit=0.9, dy=0):
    """平放的圓角扁盒（桌上型 AP）：寬 w、長 depth（往左上）、厚 h、圓角 r，皆為比例。"""
    return Slab(self, w, depth, h, r, fit, dy)


Drawing.slab = _drawing_slab
for _cls in (Box, Plate, Slab):
    _cls.antenna = antenna
    _cls.block = iso_block


# ---------------- 新增（iso-mix 批：ESG620 兩列埠、ECC500 變焦鏡頭、ECC120 槍型攝影機）----------------
def _port_rows(self, xs, rows, w, group="slot", shape=None, pad=None):
    """多列埠共用一個埠槽（例如 ESG620 的 4×2）。xs：每欄埠中心 x（像素）；rows：[(y0, y1, down), ...]，
    down=True 那列的卡榫缺口朝下；w：埠寬。group 同 ports()（"slot"、"pad"、"frame"、None）。
    大圖預設 jack、小圖預設 block。會檢查欄與欄、列與列、埠與槽之間的留縫。"""
    shape = shape or ("jack" if self.d.big else "block")
    sw = {"jack": FINE, "hole": FINE, "block": 0}[shape]
    gw = {None: None, "frame": FINE, "slot": FINE, "pad": 0}[group]
    k = self.k
    for a, b in zip(xs, xs[1:]):
        gap = (b - a - w) * k
        if gap < need(sw, sw) - 1e-6:
            raise ValueError(f"埠 {a}→{b} 的間距 {gap:.2f} 小於 {need(sw, sw):.2f}：把 w 改小")
    rs = sorted(rows)
    for r0, r1 in zip(rs, rs[1:]):
        gap = (r1[0] - r0[1]) * k
        if gap < need(sw, sw) - 1e-6:
            raise ValueError(f"兩列埠之間只有 {gap:.2f}，要 {need(sw, sw):.2f}：把埠改矮")
    if gw is not None:
        p = pad if pad is not None else (0.5 if (sw == 0 and gw == 0) else need(sw, gw))
        if pad is not None and sw + gw > 0 and pad < need(sw, gw) - 1e-6:
            raise ValueError(f"pad {pad} 小於 {need(sw, gw):.2f}")
        pp = p / k
        self.rect(xs[0] - w / 2 - pp, rs[0][0] - pp, xs[-1] + w / 2 + pp, rs[-1][1] + pp, group, r=0 if group == "pad" else 6)
    fill = FILL if group in ("slot", "pad") else TOP
    for y0, y1, down in rows:
        for c in xs:
            x0, x1 = c - w / 2, c + w / 2
            if shape == "jack":
                self.jack(x0, y0, x1, y1, down=down, fill=fill)
            elif shape == "hole":
                self.d.add(el("path", d=self._poly([(x0, y0), (x1, y0), (x1, y1), (x0, y1)]), stroke=DET, stroke_width=FINE, fill=fill))
            else:
                self.rect(x0, y0, x1, y1, "block")


Face.port_rows = _port_rows


def _lens_zoom(self, dx=.1, dy=.42, half=.3, cut=.3, lens=.19, center=.07):
    """變焦機種的鏡頭（ECC500）：外圈畫成切角方框（--ill-detail、填 --ill-top）＋鏡頭＋實心中心點。
    half 是方框半寬、cut 是切角占半寬的比例；其他同 lens()。"""
    s, x, y = self.s, self.X0 + dx * self.s, self.yb + dy * self.s
    h, c = half * s, half * cut * s
    pts = [(x - h + c, y - h), (x + h - c, y - h), (x + h, y - h + c), (x + h, y + h - c),
           (x + h - c, y + h), (x - h + c, y + h), (x - h, y + h - c), (x - h, y - h + c)]
    self.d.add(el("path", d="M" + "L".join(pt(p) for p in pts) + "Z", stroke=DET, stroke_width=num(DETAIL), fill=TOP))
    self.d.add(el("circle", cx=num(x), cy=num(y), r=num(lens * s), fill=FILL))
    self.d.add(el("circle", cx=num(x), cy=num(y), r=num(center * s), fill=LINE, stroke="none"))


Dome.lens_zoom = _lens_zoom


def _hull_cam(ps):
    ps = sorted(set((round(x, 3), round(y, 3)) for x, y in ps))
    if len(ps) < 3:
        return ps
    cross = lambda o, a, b: (a[0] - o[0]) * (b[1] - o[1]) - (a[1] - o[1]) * (b[0] - o[0])
    lo, hi = [], []
    for p in ps:
        while len(lo) >= 2 and cross(lo[-2], lo[-1], p) <= 0:
            lo.pop()
        lo.append(p)
    for p in reversed(ps):
        while len(hi) >= 2 and cross(hi[-2], hi[-1], p) <= 0:
            hi.pop()
        hi.append(p)
    return lo[:-1] + hi[:-1]


def _rr_pts(a, b, r, n=10):
    """中心在 0 的圓角長方形（半寬 a、半高 b、圓角 r）取樣點（本地 x、z）。"""
    r = min(r, a, b)
    out = []
    for cx, cz, a0 in ((a - r, b - r, 0), (-a + r, b - r, 90), (-a + r, -b + r, 180), (a - r, -b + r, 270)):
        for i in range(n + 1):
            t = math.radians(a0 + 90 * i / n)
            out.append((cx + r * math.cos(t), cz + r * math.sin(t)))
    return out


class Bullet:
    """槍型攝影機：鏡頭朝右下（正面），機身往左上（深度方向）一路接到支臂、壁座。
    以前遮罩的寬為 1；截面是中心在軸上的圓角長方形，每一段用前後兩個截面的凸包畫。
    由後往前：壁座（--ill-top 圓盤）→ 支臂（圓柱）→ 機身（可往後收窄）→ 前遮罩（--ill-top）＋鏡頭面。"""

    def __init__(self, d, hood=(1, 1, .24), hood_len=.24, body=(.94, .94, .26), body_len=1.15, taper=.86,
                 arm_r=.14, arm_len=.34, mount_r=.38, mount_len=.08, fit=.86):
        self.d = d
        ha, hb, hr = hood[0] / 2, hood[1] / 2, hood[2]
        ba, bb, br = body[0] / 2, body[1] / 2, body[2]
        d1 = hood_len
        d2 = d1 + body_len
        d3 = d2 + arm_len
        d4 = d3 + mount_len
        circ = lambda r: _rr_pts(r, r, r, 8)
        self.parts = [
            ("mount", [(p, d3) for p in circ(mount_r)], [(p, d4) for p in circ(mount_r)]),
            ("arm", [(p, d2 - .05) for p in circ(arm_r)], [(p, d3) for p in circ(arm_r)]),
            ("body", [(p, d1) for p in _rr_pts(ba, bb, br, 6)],
             [(p, d2) for p in _rr_pts(ba * taper, bb * taper, br * taper, 6)]),
            ("hood", [(p, 0) for p in _rr_pts(ha, hb, hr, 6)], [(p, d1) for p in _rr_pts(ha, hb, hr, 6)]),
        ]
        raw = lambda x, dd, z: ((x - dd) * C, -(x + dd) * S - z)
        allp = [raw(p[0], dd, p[1]) for _, f, b in self.parts for p, dd in f + b]
        x0, x1 = min(p[0] for p in allp), max(p[0] for p in allp)
        y0, y1 = min(p[1] for p in allp), max(p[1] for p in allp)
        n = d.n
        s = min(fit * n / (x1 - x0), fit * n / (y1 - y0))
        self.s, self.ha, self.hb = s, ha, hb
        self.ba, self.bb, self.taper, self.d1, self.d2, self.d3 = ba, bb, taper, d1, d2, d3
        self.mount_r = mount_r
        self.ox = n / 2 - (x0 + x1) / 2 * s
        self.oy = n / 2 - (y0 + y1) / 2 * s
        self._body()

    def P(self, x, dd, z):
        """產品座標（以前遮罩寬為 1；x 往右上、dd 往左上、z 往上，原點在鏡頭面中心）→ 螢幕。"""
        return (self.ox + (x - dd) * C * self.s, self.oy + (-(x + dd) * S - z) * self.s)

    def _outline(self, pts):
        return "M" + "L".join(pt(p) for p in pts) + "Z"

    def _body(self):
        fills = {"mount": TOP, "arm": FILL, "body": FILL, "hood": TOP}
        for name, f, b in self.parts:
            hull = _hull_cam([self.P(p[0], dd, p[1]) for p, dd in f + b])
            self.d.add(el("path", d=self._outline(hull), fill=fills[name], stroke="none"))
            if name in ("mount", "hood"):   # 看得到的前面（朝觀看者）
                face = [self.P(p[0], dd, p[1]) for p, dd in f]
                self.d.add(el("path", d=self._outline(face), fill=TOP, stroke_width=num(EDGE)))
            self.d.add(el("path", d=self._outline(hull)))

    def front(self, px_w, px_top=0, px_left=0):
        """鏡頭面的畫筆（像素座標用正面圖，px_w＝前遮罩在圖上的寬）。"""
        s = self.s

        def T(q):
            x, z = q[0] / s - self.ha, self.hb - q[1] / s
            return self.P(x, 0, z)
        return Face(self.d, T, 2 * self.ha * s / px_w, px_left, px_top)

    def side(self, t, z):
        """機身左側面上的點：t 是從前遮罩後緣（0）到機身後緣（1）的位置，z 以前遮罩寬為 1、0 是軸心。"""
        a = self.ba * (1 - (1 - self.taper) * t)
        return self.P(-a, self.d1 + (self.d2 - self.d1) * t, z)

    def side_dash(self, t0, t1, z):
        """機身側面的字樣短線（沿著機身方向）。"""
        self.d.add(el("path", d=f"M{pt(self.side(t0, z))}L{pt(self.side(t1, z))}", stroke=DET, stroke_width=num(DETAIL)))

    def side_dot(self, t, z, r=None, on=False):
        r = r or (.9 if self.d.big else .5)
        X, Y = self.side(t, z)
        self.d.add(el("circle", cx=num(X), cy=num(Y), r=num(r), fill=LED if on else DET, stroke="none"))


Drawing.bullet = lambda self, **kw: Bullet(self, **kw)


# ---------------- 機架型：耳朵、兩列埠格（2026-12 新增）----------------
class RackBox(Box):
    """機架型交換器：盒子左右各加一片跟正面同高的耳朵（--ill-top，在正面那個平面上）。
    ear 是耳朵寬（比例，跟 w 同單位；19 吋機架約 0.045）。fit 已把耳朵算進去，正面畫筆跟 Box 一樣用 .front()。"""

    def __init__(self, d, w, depth, h, ear, fit, dy, holes):
        n = d.n
        xs, ys = (w + ear + depth) * C, (w + depth + ear) * S + h
        s = min(fit * n / xs, fit * n / ys)
        self.d, self.s = d, s
        self.W, self.D, self.H, self.E = w * s, depth * s, h * s, ear * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + ys * s / 2 - self.E * S + dy
        self._body()
        self._ears(holes)

    def _ears(self, holes):
        W, H, E = self.W, self.H, self.E
        r = min(E * .18, 1.2)
        for x0, x1 in ((-E, 0), (W, W + E)):
            self.d.add(el("path", d=to_d(rrect_segs(x0, 0, x1, H, r), self.T), fill=TOP))
            if holes and self.d.big:
                cx = (x0 + x1) / 2
                for q in (H * .28, H * .72):
                    X, Y = self.T((cx, q))
                    self.d.add(el("circle", cx=num(X), cy=num(Y), r=num(min(E * .14, .9)), fill=DET, stroke="none"))


def _rack(self, w, depth, h, ear=0.045, fit=0.9, dy=0, holes=True):
    """機架型交換器（盒子＋左右耳朵）。ear：耳朵寬（比例）；holes：大圖在耳朵上畫兩個螺絲孔。"""
    return RackBox(self, w, depth, h, ear, fit, dy, holes)


Drawing.rack = _rack


def _grid(self, x0, y0, x1, y1, cols, rows=1, bar=None, small=None, r=0):
    """一整格埠（正面線稿的畫法）：外框＋直的分隔線；兩列的埠加 bar=(y0, y1) 畫中間 --ill-top 的燈條。
    埠很多時 cols 可以比實機少（比例照實機）。rows：沒有 bar 時橫的分隔（例如直立疊放的 Console／MGMT／USB）。
    小圖畫成一排實心塊（--ill-detail）、塊與塊留 1.2 的縫：small＝小圖的格數（預設同 cols）；small=1 就是整組一塊。
    留縫不夠會丟 ValueError（格寬、燈條、同一面上組與組之間）。"""
    k = self.k
    gw = DETAIL if self.d.big else 0
    done = self.__dict__.setdefault("_grids", [])           # 同一面上已畫的格：檢查組與組之間的縫
    for a0, b0, a1, b1, w2 in done:
        if y0 < b1 and b0 < y1:
            gap = max(x0 - a1, a0 - x1) * k
            if 0 <= gap < need(gw, w2) - 1e-6 or gap < 0:
                raise ValueError(f"兩組埠格之間只有 {gap:.2f}，要 {need(gw, w2):.2f}：把組與組拉開")
    done.append((x0, y0, x1, y1, gw))
    if not self.d.big:
        n = small or cols
        gp = GAP / k
        cw = ((x1 - x0) - (n - 1) * gp) / n
        if cw * k < .8 - 1e-6:
            raise ValueError(f"小圖每格只剩 {cw * k:.2f}（{n} 格）：把 small 改小")
        for i in range(n):
            a = x0 + i * (cw + gp)
            self.rect(a, y0, a + cw, y1, "block")
        return
    pitch = (x1 - x0) / cols * k
    if pitch < need(DETAIL, DETAIL) - 1e-6:
        raise ValueError(f"每格寬 {pitch:.2f} 小於 {need(DETAIL, DETAIL):.2f}：少畫幾格")
    self.rect(x0, y0, x1, y1, "frame", r=r)
    lines = [((x0 + (x1 - x0) * i / cols, y0), (x0 + (x1 - x0) * i / cols, y1)) for i in range(1, cols)]
    if bar:
        b0, b1 = bar
        for g in ((b0 - y0) * k, (y1 - b1) * k):
            if g < need(DETAIL, DETAIL) - 1e-6:
                raise ValueError(f"燈條跟外框只隔 {g:.2f}，要 {need(DETAIL, DETAIL):.2f}")
        self.d.add(el("path", d=self._poly([(x0, b0), (x1, b0), (x1, b1), (x0, b1)]), stroke=DET, stroke_width=num(DETAIL), fill=TOP))
    elif rows > 1:
        rh = (y1 - y0) / rows * k
        if rh < need(DETAIL, DETAIL) - 1e-6:
            raise ValueError(f"每列高 {rh:.2f} 小於 {need(DETAIL, DETAIL):.2f}")
        lines += [((x0, y0 + (y1 - y0) * j / rows), (x1, y0 + (y1 - y0) * j / rows)) for j in range(1, rows)]
    if lines:
        self.d.add(el("path", d="".join(f"M{pt(self.S(*a))}L{pt(self.S(*b))}" for a, b in lines), stroke=DET, stroke_width=num(DETAIL)))


Face.grid = _grid


# ---------------- 橋接 EOC 批新增（2026-12）：圓角直立柱、帶接頭的直立板、散熱格柵 ----------------
class Column:
    """直立的柱子，橫切面是前兩角圓角的長方形（EOC600 那種：正面兩條直立稜線是圓的，頂面前緣是圓弧）。
    左側平面填 --ill-top、頂面填 --ill-top；圓角＋正面＋右前圓角看得到的部分連成一片填 --ill-fill，
    左側平面與圓角的交界畫一條 1.1 的直線。正面（d=0）用 .front() 畫。"""

    def __init__(self, d, w, depth, h, r, fit, dy, n_arc=10):
        n = d.n
        xs, ys = (w + depth) * C, (w + depth) * S + h
        s = min(fit * n / xs, fit * n / ys)
        self.d, self.s = d, s
        self.W, self.D, self.H, self.R = w * s, depth * s, h * s, r * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + ys * s / 2 + dy
        W, D, H, R = self.W, self.D, self.H, self.R
        arc = lambda cx, cd, a0, a1: [(cx + R * math.cos(math.radians(a0 + (a1 - a0) * i / n_arc)),
                                       cd + R * math.sin(math.radians(a0 + (a1 - a0) * i / n_arc))) for i in range(n_arc + 1)]
        left = arc(R, R, 180, 270)                       # (0,R) → (R,0)
        right = arc(W - R, R, 270, 360)                  # (W-R,0) → (W,R)
        plan = [(0, D)] + left + right + [(W, D)]
        vis = left + arc(W - R, R, 270, 315)             # 看得到的直立面：左前圓角＋正面＋右前圓角到 45° 切點
        P = lambda x, dd, z: _iso_P(self, x, dd, z)
        top = [P(x, dd, H) for x, dd in plan]
        hull = _hull(top + [P(x, dd, 0) for x, dd in plan])
        poly = lambda ps: "M" + "L".join(pt(p) for p in ps) + "Z"
        face = [P(x, dd, H) for x, dd in vis] + [P(x, dd, 0) for x, dd in reversed(vis)]
        d.add(el("path", d=poly(hull), fill=TOP, stroke="none"))
        d.add(el("path", d=poly(face), fill=FILL, stroke="none"))
        d.add(el("path", d=poly(top) + f"M{pt(P(0, R, H))}L{pt(P(0, R, 0))}", stroke_width=num(EDGE)))
        d.add(el("path", d=poly(hull)))

    def front(self, px_w, px_top=0, px_left=0):
        """正面（d=0）的畫筆：px_w 對應整個機身寬（兩側圓角那段會往後彎，東西放中間）。"""
        T = lambda q: _iso_P(self, q[0], 0, self.H - q[1])
        return Face(self.d, T, self.W / px_w, px_left, px_top)


def _drawing_column(self, w, depth, h, r, fit=0.9, dy=0):
    """圓角直立柱（EOC600）：寬 w、深 depth、高 h、前兩角圓角 r（比例，r ≤ min(w, depth)/2）。"""
    return Column(self, w, depth, h, r, fit, dy)


def _drawing_housing(self, w, h, depth, r, bulge=0, base=None, fit=0.9, dy=-1, top=0, bottom=0):
    """d.shell 加上 top、bottom（機身上下多出來的高度，例如底部防水接頭），縮放置中時一起算進去；
    回傳的板子可以用 .block()、.antenna()（跟 plate 一樣）。EOC655 這種前框＋後殼、底下有接頭的機身用這個。"""
    n = self.n
    tot = depth + (base[1] if base else 0)
    xs, ys = (w + tot) * C, (w + tot) * S + h
    s = min(fit * n / xs, fit * n / (ys + top + bottom))
    sh = Shell(self, w, h, depth, r, bulge, base, s * max(xs, ys) / n, dy + (top - bottom) * s / 2)
    sh.block = iso_block.__get__(sh)
    sh.antenna = antenna.__get__(sh)
    return sh


def _face_vlines(self, xs, y0, y1, w=FINE):
    """幾條直的細線（散熱格柵用幾條代表，不必每條都畫）。xs：每條線的 x（像素）。相鄰兩條不夠留縫會丟錯。"""
    for a, b in zip(xs, xs[1:]):
        gap = (b - a) * self.k * C          # 正面往右上斜 30°，直線之間的垂直距離要乘 cos30
        if gap < need(w, w) - 1e-6:
            raise ValueError(f"格柵線 {a}→{b} 的間距 {gap:.2f} 小於 {need(w, w):.2f}：少畫幾條")
    self.d.add(el("path", d="".join(f"M{pt(self.S(x, y0))}L{pt(self.S(x, y1))}" for x in xs), stroke=DET, stroke_width=num(w)))


Drawing.column = _drawing_column
Drawing.housing = _drawing_housing
Face.vlines = _face_vlines


# ---------------- 執行描述檔 ----------------
def render(desc: Path):
    sys.dont_write_bytecode = True   # 不在 line-art-iso/src/ 留 __pycache__
    spec = importlib.util.spec_from_file_location(f"iso_desc_{desc.stem}", desc)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    out = {}
    for big, sub in ((True, "large"), (False, "small")):
        d = Drawing(big)
        mod.draw(d)
        out[sub] = d.svg()
    return out


def main():
    ap = argparse.ArgumentParser(description="把 iso 描述檔算成 SVG（line-art-iso/{large,small}/<型號>.svg）")
    ap.add_argument("desc", nargs="*", help="描述檔 line-art-iso/src/<型號>.py")
    ap.add_argument("--all", action="store_true", help="line-art-iso/src/ 全部")
    ap.add_argument("--out", default=str(ROOT / "line-art-iso"), help="輸出資料夾（底下分 large、small）")
    ap.add_argument("--check", action="store_true", help="只檢查 SVG 是不是最新的，不寫檔")
    a = ap.parse_args()
    descs = [Path(p) for p in a.desc]
    if a.all:
        descs += sorted(p for p in (ROOT / "line-art-iso/src").glob("*.py") if not p.name.startswith("_"))  # _ 開頭是共用模組
    if not descs:
        ap.error("要給描述檔或 --all")
    out, stale = Path(a.out), []
    for desc in descs:
        try:
            svgs = render(desc)
        except ValueError as e:
            sys.exit(f"✗ {desc.name}: {e}")
        for sub, text in svgs.items():
            p = out / sub / f"{desc.stem}.svg"
            if a.check:
                if not p.is_file() or p.read_text(encoding="utf-8") != text:
                    stale.append(p)
            else:
                p.parent.mkdir(parents=True, exist_ok=True)
                p.write_text(text, encoding="utf-8")
                print(p)
    if a.check:
        for p in stale:
            print(f"✗ iso 線稿不是最新的：{p}（跑 python3 .claude/skills/line-art/scripts/iso.py --all）")
        sys.exit(1 if stale else 0)


# ---------------- 2026-12 AP 批新增：枕形／任意凸外型的直立板、橫條燈 ----------------
def _quad_cubic(p0, q, p3):
    """二次貝茲 → 三次（控制點換算）。"""
    return (p0, (p0[0] + 2 / 3 * (q[0] - p0[0]), p0[1] + 2 / 3 * (q[1] - p0[1])),
            (p3[0] + 2 / 3 * (q[0] - p3[0]), p3[1] + 2 / 3 * (q[1] - p3[1])), p3)


def _cross_pt(a, da, b, db):
    """直線 a + s·da 與 b + u·db 的交點。"""
    det = da[0] * (-db[1]) - da[1] * (-db[0])
    if abs(det) < 1e-12:
        return ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    s = ((b[0] - a[0]) * (-db[1]) - (b[1] - a[1]) * (-db[0])) / det
    return (a[0] + s * da[0], a[1] + s * da[1])


def shape_cubics(x0, y0, x1, y1, r, bulge=0):
    """順時針（螢幕 y 往下）的封閉外型，回傳三次貝茲段列表 [(P0, P1, P2, P3), ...]，從上緣左端開始。
    bulge=0：圓角方形（圓弧，跟 rrect_segs 一樣；r＝邊長一半就是圓形）。
    bulge>0：枕形——四邊往外鼓 bulge（邊的中點剛好碰到外框），轉角是接順兩邊切線的二次曲線，r 是轉角從外框角量起的長度。"""
    if bulge <= 0:
        segs, cur, out = rrect_segs(x0, y0, x1, y1, r), None, []
        for s in segs:
            if s[0] == "M":
                cur = start = s[1]
            elif s[0] == "L":
                p = s[1]
                out.append((cur, (cur[0] + (p[0] - cur[0]) / 3, cur[1] + (p[1] - cur[1]) / 3),
                            (cur[0] + 2 * (p[0] - cur[0]) / 3, cur[1] + 2 * (p[1] - cur[1]) / 3), p))
                cur = p
            elif s[0] == "C":
                out.append((cur, s[1], s[2], s[3]))
                cur = s[3]
            elif s[0] == "Z" and (abs(cur[0] - start[0]) > 1e-9 or abs(cur[1] - start[1]) > 1e-9):
                out.append((cur, cur, start, start))
        return out
    b, mx, my = bulge, (x0 + x1) / 2, (y0 + y1) / 2
    edges = [((x0 + r, y0 + b), (mx, y0 - b), (x1 - r, y0 + b)),      # 上
             ((x1 - b, y0 + r), (x1 + b, my), (x1 - b, y1 - r)),      # 右
             ((x1 - r, y1 - b), (mx, y1 + b), (x0 + r, y1 - b)),      # 下
             ((x0 + b, y1 - r), (x0 - b, my), (x0 + b, y0 + r))]      # 左
    out = []
    for i, (s, q, e) in enumerate(edges):
        out.append(_quad_cubic(s, q, e))
        ns, nq, _ = edges[(i + 1) % 4]
        c = _cross_pt(e, (e[0] - q[0], e[1] - q[1]), ns, (ns[0] - nq[0], ns[1] - nq[1]))
        out.append(_quad_cubic(e, c, ns))
    return out


def _split_cubic(c, t):
    (a, b, cc, d), L = c, lambda p, q: (p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t)
    ab, bc, cd = L(a, b), L(b, cc), L(cc, d)
    abc, bcd = L(ab, bc), L(bc, cd)
    m = L(abc, bcd)
    return (a, ab, abc, m), (m, bcd, cd, d)


def _diag_tangents(segs):
    """找外型上切線平行於 (1,1) 的兩點（正面本地座標的 45°，就是厚度方向在螢幕上的切點）。
    回傳 [(段號, t, 'tr' 或 'bl')]：tr＝右上（往右下走），bl＝左下（往左上走）。"""
    found = []
    for i, (p0, p1, p2, p3) in enumerate(segs):
        g = lambda u, v: (v[0] - u[0]) - (v[1] - u[1])
        ga, gb, gc = g(p0, p1), g(p1, p2), g(p2, p3)
        A, B, Cq = ga - 2 * gb + gc, 2 * (gb - ga), ga
        roots = []
        if abs(A) < 1e-12:
            if abs(B) > 1e-12:
                roots = [-Cq / B]
        else:
            disc = B * B - 4 * A * Cq
            if disc >= 0:
                sq = math.sqrt(disc)
                roots = [(-B - sq) / (2 * A), (-B + sq) / (2 * A)]
        for t in roots:
            if -1e-9 <= t < 1 - 1e-9:
                t = max(0.0, t)
                dx = 3 * ((1 - t) ** 2 * (p1[0] - p0[0]) + 2 * (1 - t) * t * (p2[0] - p1[0]) + t * t * (p3[0] - p2[0]))
                kind = "tr" if dx > 0 else "bl"
                if not any(k == kind for _, _, k in found):
                    found.append((i, t, kind))
    return found


def _chains(segs):
    """把外型從兩個切點切開：near＝右上切點 → 右邊 → 下緣 → 左下切點；far＝左下 → 左邊 → 上緣 → 右上。"""
    tg = {k: (i, t) for i, t, k in _diag_tangents(segs)}
    pieces = []                       # 依序的段，切點處插入標記
    for i, c in enumerate(segs):
        cuts = sorted((t, k) for k, (j, t) in tg.items() if j == i)
        rest, t0 = c, 0.0
        for t, k in cuts:
            if t > 1e-9:
                tt = (t - t0) / (1 - t0)
                left, rest = _split_cubic(rest, tt)
                pieces.append(left)
                t0 = t
            pieces.append(k)
        pieces.append(rest)
    n = len(pieces)
    a = pieces.index("tr")
    seq = pieces[a + 1:] + pieces[:a]  # 從右上切點出發繞一圈
    b = seq.index("bl")
    near, far = seq[:b], seq[b + 1:]
    return near, far


def _rev(chain):
    return [(c[3], c[2], c[1], c[0]) for c in reversed(chain)]


def _straight(c):
    """三次段其實是直線（控制點在三等分點）就輸出 L，SVG 比較短。"""
    (a, b, cc, d) = c
    t1 = (a[0] + (d[0] - a[0]) / 3, a[1] + (d[1] - a[1]) / 3)
    t2 = (a[0] + 2 * (d[0] - a[0]) / 3, a[1] + 2 * (d[1] - a[1]) / 3)
    return max(abs(b[0] - t1[0]), abs(b[1] - t1[1]), abs(cc[0] - t2[0]), abs(cc[1] - t2[1])) < 1e-6


def _cd(chain, T):
    return "".join(("L" + pt(T(c[3]))) if _straight(c) else ("C" + " ".join(pt(T(q)) for q in c[1:])) for c in chain)


class Shell:
    """直立板的通用版（任意凸外型）：圓角方形、圓形（r＝0.5）、枕形（bulge>0）。
    剪影＝前後兩個外型＋兩條切線，切點自動找（外型切線平行 45° 的地方）。
    base=(inset, depth)：板子背後再接一塊內縮 inset、厚 depth 的底座（ECW120 那種前板＋後座的階梯），比例同 w。"""

    def __init__(self, d, w, h, depth, r, bulge, base, fit, dy):
        n = d.n
        tot = depth + (base[1] if base else 0)
        xs, ys = (w + tot) * C, (w + tot) * S + h
        s = min(fit * n / xs, fit * n / ys)
        self.d, self.s = d, s
        self.W, self.H, self.D, self.R, self.B = w * s, h * s, depth * s, r * s, bulge * s
        self.ox = (n - xs * s) / 2 + tot * s * C
        self.oy = n / 2 + ys * s / 2 + dy
        if base:
            i = base[0] * s
            self._solid(shape_cubics(i, i, self.W - i, self.H - i, max(0, self.R - i), self.B), self.D, self.D + base[1] * s, front=False)
        self._solid(shape_cubics(0, 0, self.W, self.H, self.R, self.B), 0, self.D, front=True)

    def T(self, q, back=0):
        return (self.ox + (q[0] - back) * C, self.oy - self.H + q[1] - q[0] * S - back * S)

    def front(self, px_w, px_top=0, px_left=0):
        return Face(self.d, self.T, self.W / px_w, px_left, px_top)

    def _solid(self, segs, z0, z1, front):
        F, Fb = (lambda q: self.T(q, z0)), (lambda q: self.T(q, z1))
        near, far = _chains(segs)
        tr, bl = near[0][0], far[0][0]
        rf = _rev(far)
        self.d.add(el("path", d="M" + pt(F(bl)) + _cd(far, F) + "L" + pt(Fb(tr)) + _cd(rf, Fb) + "Z", fill=TOP, stroke="none"))
        if front:
            self.d.add(el("path", d="M" + pt(F(segs[0][0])) + _cd(segs, F) + "Z", fill=FILL, stroke="none"))
        self.d.add(el("path", d="M" + pt(Fb(tr)) + _cd(rf, Fb) + "L" + pt(F(bl)) + _cd(_rev(near), F) + "Z"))
        if front:
            self.d.add(el("path", d="M" + pt(F(tr)) + _cd(rf, F), stroke_width=num(EDGE)))

    def bevel(self, inset=4):
        """正面周圍的導角細線（大圖用）。inset 是畫布單位。"""
        segs = shape_cubics(inset, inset, self.W - inset, self.H - inset, max(0, self.R - inset), self.B)
        self.d.add(el("path", d="M" + pt(self.T(segs[0][0])) + _cd(segs, self.T) + "Z", stroke=DET, stroke_width=num(FINE)))


def _drawing_shell(self, w, h, depth, r, bulge=0, base=None, fit=0.9, dy=-1):
    """直立板（吸頂 AP）的通用版：d.plate 畫不出的枕形（bulge>0）、加底座（base）都用這個；用法同 d.plate。"""
    return Shell(self, w, h, depth, r, bulge, base, fit, dy)


def _face_hbar(self, x0, x1, y, on=True, w=None):
    """橫條的燈（AP 上緣那種長燈條，比 led() 粗）。w 預設大圖 2、小圖 1.6。"""
    w = w or (2 if self.d.big else 1.6)
    self.d.add(el("path", d=f"M{pt(self.S(x0, y))}L{pt(self.S(x1, y))}", stroke=LED if on else DET, stroke_width=num(w)))


Drawing.shell = _drawing_shell
Face.hbar = _face_hbar


if __name__ == "__main__":
    main()
