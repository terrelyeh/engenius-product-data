#!/usr/bin/env python3
"""把線稿按產品線排成總覽圖。只用標準函式庫。

  line-art/*.svg            → line-art/overview/<產品線>.svg
  line-art-iso/large/*.svg  → line-art-iso/overview/<產品線>.svg（等角斜視，用大圖縮成 120）

  python3 tools/build_overview.py          產生（新增或修改線稿後跑一次）
  python3 tools/build_overview.py --check  只檢查總覽圖是不是最新的，不寫檔（tools/check.py 會呼叫）
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# (來源, 輸出, 原圖畫布, 總覽裡的顯示寬, 格寬, 依產品線裁切, 標題後綴)
SETS = [
    (ROOT / "line-art", ROOT / "line-art/overview", 96, 96, 120,
     {"switch": (28, 40), "gateway": (28, 40), "extender": (28, 40)}, ""),
    (ROOT / "line-art-iso/large", ROOT / "line-art-iso/overview", 240, 120, 140, {}, "・等角斜視"),
]

# 型號開頭 → 產品線（檔名, 標題）。沒列到的開頭歸到 other。
LINES = [
    ("ecw", "ap", "AP"),
    ("ecs", "switch", "交換器"),
    ("esg", "gateway", "Gateway"),
    ("ecc", "camera", "攝影機"),
    ("evs", "nvs", "NVS"),
    ("ext", "extender", "PoE 延伸器"),
    ("eoc", "bridge", "戶外橋接"),
    ("enh", "bridge", "戶外橋接"),
    ("ens", "bridge", "戶外橋接"),
]
COLS, PAD, TITLE_H, LABEL_H = 6, 16, 40, 30
# 扁長的產品線只取畫布中間這一段（y 起點, 高度），省掉上下的空白：寫在 SETS 的裁切欄


def line_of(model):
    for prefix, key, title in LINES:
        if model.startswith(prefix):
            return key, title
    return "other", "其他"


def natural(model):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", model)]


def embed(svg_text, x, y, crop, native, disp):
    """把一張線稿放到 (x, y)，縮成 disp 寬：保留它自己的根屬性（線色、線寬、CSS 變數）。"""
    body = re.sub(r"<\?xml[^>]*>", "", svg_text).strip()
    y0, h = crop
    dh = h * disp / native
    body = re.sub(r'viewBox="[^"]*"', f'viewBox="0 {y0} {native} {h}"', body, count=1)
    body = re.sub(rf'(<svg\b[^>]*?)\swidth="{native}"', rf'\1 width="{disp}"', body, count=1)
    body = re.sub(rf'(<svg\b[^>]*?)\sheight="{native}"', rf'\1 height="{dh:g}"', body, count=1)
    return re.sub(r"<svg\b", f'<svg x="{x}" y="{y}"', body, count=1)


def build(src, out, native, disp, cell_w, crops, suffix):
    groups = {}
    for p in sorted(src.glob("*.svg"), key=lambda p: natural(p.stem)):
        model = p.stem
        if "--" in model:  # 變形（例如 ecc500--ceiling）不放進總覽
            continue
        key, title = line_of(model)
        groups.setdefault(key, (title, []))[1].append(p)
    pages = {}
    for key, (title, files) in groups.items():
        crop = crops.get(key, (0, native))
        dh = crop[1] * disp / native
        cell_h = dh + LABEL_H + 8
        rows = (len(files) + COLS - 1) // COLS
        cols = min(COLS, len(files))
        w = PAD * 2 + cols * cell_w
        h = PAD * 2 + TITLE_H + rows * cell_h
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h:g}" width="{w}" height="{h:g}" '
            'font-family="-apple-system, \'Segoe UI\', \'Noto Sans TC\', sans-serif">',
            f'<!-- 由 tools/build_overview.py 產生，不要手改 -->',
            f'<text x="{PAD}" y="{PAD + 22}" font-size="18" font-weight="600" fill="var(--ill-line, #4a5568)">'
            f'{title}{suffix}・{len(files)} 款</text>',
        ]
        for i, p in enumerate(files):
            cx = PAD + (i % COLS) * cell_w
            cy = PAD + TITLE_H + (i // COLS) * cell_h
            parts.append(embed(p.read_text(encoding="utf-8"), cx + (cell_w - disp) // 2, f"{cy:g}", crop, native, disp))
            parts.append(
                f'<text x="{cx + cell_w / 2:g}" y="{cy + dh + 20:g}" font-size="12" text-anchor="middle" '
                f'fill="var(--ill-line, #4a5568)">{p.stem.upper()}</text>'
            )
        parts.append("</svg>\n")
        pages[out / f"{key}.svg"] = "\n".join(parts)
    return pages


def main():
    check = "--check" in sys.argv
    bad, total = False, []
    for src, out, *rest in SETS:
        if not src.is_dir():
            continue
        pages = build(src, out, *rest)
        stale = [p for p, text in pages.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
        extra = [p for p in out.glob("*.svg") if p not in pages] if out.is_dir() else []
        if check:
            for p in stale:
                print(f"✗ 總覽圖不是最新的：{p.relative_to(ROOT)}（跑 python3 tools/build_overview.py）")
            for p in extra:
                print(f"✗ 多出來的總覽圖：{p.relative_to(ROOT)}（跑 python3 tools/build_overview.py）")
            bad = bad or bool(stale or extra)
            continue
        out.mkdir(exist_ok=True)
        for p in extra:
            p.unlink()
        for p, text in pages.items():
            p.write_text(text, encoding="utf-8")
        total += [f"{out.parent.name}/{p.stem}" for p in pages]
    if check:
        sys.exit(1 if bad else 0)
    print(f"✓ {len(total)} 張總覽圖：" + "、".join(total))


if __name__ == "__main__":
    main()
