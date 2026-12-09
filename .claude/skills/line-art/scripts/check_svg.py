#!/usr/bin/env python3
"""檢查大線稿 SVG 是否照畫法：用法 python3 check_svg.py <檔案或資料夾>...（不給就檢查 line-art/ 和 line-art-iso/ 的 large、small）
iso 大圖（放在名為 large 的資料夾）畫布是 240×240，其他都是 96×96。
只用標準函式庫。有錯回傳 1。"""
import re, sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[4]
NS = "{http://www.w3.org/2000/svg}"
VARS = {"--ill-line", "--ill-top", "--ill-fill", "--ill-detail", "--ill-led"}
ALLOWED = {"svg", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "g"}
COLOR_ATTRS = ("fill", "stroke")


def canvas(p: Path):
    """iso 大圖（放在名為 large 的資料夾：line-art-iso/large/，或試畫時 iso.py --out 的 <暫存>/large/）是 240，其他 96。"""
    return 240 if p.resolve().parent.name == "large" else 96


def check(p: Path):
    errs, warns = [], []
    txt = p.read_text(encoding="utf-8")
    n = canvas(p)
    limit = 9000 if n == 240 else 6000
    if p.name != p.name.lower() or not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.svg", p.name):
        errs.append("檔名要是小寫型號：<型號>.svg")
    if len(txt.encode()) > limit:
        warns.append(f"檔案 {len(txt.encode())} bytes，超過 {limit // 1000} KB：細節可能畫太多")
    try:
        root = ET.fromstring(txt)
    except ET.ParseError as e:
        return [f"不是合法的 SVG：{e}"], warns
    if root.get("viewBox") != f"0 0 {n} {n}":
        errs.append(f"viewBox 要是 0 0 {n} {n}")
    if root.get("width") != str(n) or root.get("height") != str(n):
        errs.append(f"width、height 要是 {n}")
    if root.get("stroke-width") != "1.6":
        errs.append("根節點 stroke-width 要是 1.6")
    if root.get("stroke-linecap") != "round" or root.get("stroke-linejoin") != "round":
        errs.append("根節點要有 stroke-linecap、stroke-linejoin = round")
    if root.get("fill") != "none":
        errs.append('根節點 fill 要是 none（填色寫在各個形狀上）')
    count = 0
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag not in ALLOWED:
            errs.append(f"不用 <{tag}>（文字、圖片、漸層、濾鏡都不畫）")
        if tag != "svg":
            count += 1
        for a in COLOR_ATTRS:
            v = el.get(a)
            if v and v not in ("none", "currentColor"):
                m = re.fullmatch(r"var\((--ill-[a-z]+),\s*#[0-9a-fA-F]{3,6}\)", v)
                if not m or m.group(1) not in VARS:
                    errs.append(f"<{tag}> {a}=\"{v}\"：顏色只能用 var(--ill-…, 備用色)")
        sw = el.get("stroke-width")
        if sw and tag != "svg":
            try:
                if not 0.8 <= float(sw) <= 3.2:
                    warns.append(f"<{tag}> stroke-width {sw} 超出 0.8–3.2")
            except ValueError:
                errs.append(f"stroke-width {sw} 不是數字")
        if el.get("style") or el.get("class") or el.get("transform", "").startswith("matrix"):
            warns.append(f"<{tag}> 用了 style／class／matrix：盡量直接寫屬性")
    if count > (60 if n == 240 else 45):
        warns.append(f"{count} 個形狀，偏多：大線稿通常 6–30 個")
    out = []
    f = lambda el, k: float(el.get(k, 0) or 0)
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag == "rect":
            box = (f(el, "x"), f(el, "y"), f(el, "x") + f(el, "width"), f(el, "y") + f(el, "height"))
        elif tag == "circle":
            r = f(el, "r"); box = (f(el, "cx") - r, f(el, "cy") - r, f(el, "cx") + r, f(el, "cy") + r)
        elif tag == "ellipse":
            box = (f(el, "cx") - f(el, "rx"), f(el, "cy") - f(el, "ry"), f(el, "cx") + f(el, "rx"), f(el, "cy") + f(el, "ry"))
        elif tag == "line":
            box = (min(f(el, "x1"), f(el, "x2")), min(f(el, "y1"), f(el, "y2")), max(f(el, "x1"), f(el, "x2")), max(f(el, "y1"), f(el, "y2")))
        elif tag == "path":
            # 只看絕對座標的指令（M、L、H、V 的大寫）；相對座標交給預覽圖檢查
            pts = [float(v) for c, args in re.findall(r"([MLHV])([^A-Za-z]*)", el.get("d", "")) for v in re.findall(r"-?\d*\.?\d+", args)]
            box = (min(pts), min(pts), max(pts), max(pts)) if pts else None
        else:
            continue
        if box and (box[0] < 0 or box[1] < 0 or box[2] > n or box[3] > n):
            out.append(tag)
    if out:
        errs.append(f"有形狀超出 0–{n} 的畫布：{'、'.join(sorted(set(out)))}")
    return errs, warns


def main():
    args = [Path(a) for a in sys.argv[1:]] or [d for d in (ROOT / "line-art", ROOT / "line-art-iso/large", ROOT / "line-art-iso/small") if d.is_dir()]
    files = []
    for a in args:
        files += sorted(x for x in a.glob("*.svg") if ".sheet" not in x.name) if a.is_dir() else [a]
    bad = 0
    for f in files:
        errs, warns = check(f)
        if errs:
            bad += 1
        for e in errs:
            print(f"✗ {f.name}: {e}")
        for w in warns:
            print(f"! {f.name}: {w}")
    print(f"{'✗' if bad else '✓'} 檢查 {len(files)} 張，{bad} 張有錯")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
