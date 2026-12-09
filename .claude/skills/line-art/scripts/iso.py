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

    def box(self, w, depth, h, fit=0.9, dy=0):
        """盒子（交換器、Gateway、NVS）：寬 w、深 depth、高 h 是實機比例，自動縮放到畫布的 fit 倍並置中。"""
        return Box(self, w, depth, h, fit, dy)

    def plate(self, w, h, depth, r, fit=0.9, dy=-1):
        """直立的圓角板（吸頂 AP 掛牆的樣子）：正面 w×h、厚度 depth、圓角 r，皆為比例（以 w 為 1 也行）。"""
        return Plate(self, w, h, depth, r, fit, dy)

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
    def __init__(self, d, w, depth, h, fit, dy):
        n = d.n
        xs, ys = (w + depth) * C, (w + depth) * S + h
        s = min(fit * n / xs, fit * n / ys)
        self.d, self.s = d, s
        self.W, self.D, self.H = w * s, depth * s, h * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + ys * s / 2 + dy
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

    def __init__(self, d, w, h, depth, r, fit, dy):
        n = d.n
        xs, ys = (w + depth) * C, (w + depth) * S + h
        s = min(fit * n / xs, fit * n / ys)
        self.d = d
        self.W, self.H, self.D, self.R = w * s, h * s, depth * s, r * s
        self.ox = (n - xs * s) / 2 + self.D * C
        self.oy = n / 2 + ys * s / 2 + dy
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
        descs += sorted((ROOT / "line-art-iso/src").glob("*.py"))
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


if __name__ == "__main__":
    main()
