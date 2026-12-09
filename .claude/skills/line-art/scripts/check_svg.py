#!/usr/bin/env python3
"""檢查大線稿 SVG 是否照畫法：用法 python3 check_svg.py <檔案或資料夾>...（不給就檢查 line-art/）
只用標準函式庫。有錯回傳 1。"""
import re, sys
from pathlib import Path
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[4]
NS = "{http://www.w3.org/2000/svg}"
VARS = {"--ill-line", "--ill-top", "--ill-fill", "--ill-detail", "--ill-led"}
ALLOWED = {"svg", "path", "rect", "circle", "ellipse", "line", "polyline", "polygon", "g"}
COLOR_ATTRS = ("fill", "stroke")


def check(p: Path):
    errs, warns = [], []
    txt = p.read_text(encoding="utf-8")
    if p.name != p.name.lower() or not re.fullmatch(r"[a-z0-9][a-z0-9-]*\.svg", p.name):
        errs.append("檔名要是小寫型號：<型號>.svg")
    if len(txt.encode()) > 6000:
        warns.append(f"檔案 {len(txt.encode())} bytes，超過 6 KB：細節可能畫太多")
    try:
        root = ET.fromstring(txt)
    except ET.ParseError as e:
        return [f"不是合法的 SVG：{e}"], warns
    if root.get("viewBox") != "0 0 96 96":
        errs.append("viewBox 要是 0 0 96 96")
    if root.get("width") != "96" or root.get("height") != "96":
        errs.append('width、height 要是 96')
    if root.get("stroke-width") != "1.6":
        errs.append("根節點 stroke-width 要是 1.6")
    if root.get("stroke-linecap") != "round" or root.get("stroke-linejoin") != "round":
        errs.append("根節點要有 stroke-linecap、stroke-linejoin = round")
    if root.get("fill") != "none":
        errs.append('根節點 fill 要是 none（填色寫在各個形狀上）')
    n = 0
    for el in root.iter():
        tag = el.tag.replace(NS, "")
        if tag not in ALLOWED:
            errs.append(f"不用 <{tag}>（文字、圖片、漸層、濾鏡都不畫）")
        if tag != "svg":
            n += 1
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
    if n > 45:
        warns.append(f"{n} 個形狀，偏多：大線稿通常 6–30 個")
    nums = [float(x) for x in re.findall(r"(?<![a-zA-Z#-])-?\d+\.?\d*", " ".join(
        el.get(k, "") for el in root.iter() for k in ("x", "y", "cx", "cy") if el.get(k)))]
    if nums and (min(nums) < 0 or max(nums) > 96):
        errs.append("有形狀的座標在 0–96 外面")
    return errs, warns


def main():
    args = [Path(a) for a in sys.argv[1:]] or [ROOT / "line-art"]
    files = []
    for a in args:
        files += sorted(a.glob("*.svg")) if a.is_dir() else [a]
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
