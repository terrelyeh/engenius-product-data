#!/usr/bin/env python3
"""把 line-art/ 的線稿按產品線排成總覽圖：line-art/overview/<產品線>.svg。只用標準函式庫。

  python3 tools/build_overview.py          產生（新增或修改線稿後跑一次）
  python3 tools/build_overview.py --check  只檢查總覽圖是不是最新的，不寫檔（tools/check.py 會呼叫）
"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "line-art"
OUT = SRC / "overview"

# 型號開頭 → 產品線（檔名, 標題）。沒列到的開頭歸到 other。
LINES = [
    ("ecw", "ap", "AP"),
    ("ecs", "switch", "交換器"),
    ("esg", "gateway", "Gateway"),
    ("ecc", "camera", "攝影機"),
    ("evs", "nvs", "NVS"),
    ("eoc", "bridge", "戶外橋接"),
    ("enh", "bridge", "戶外橋接"),
    ("ens", "bridge", "戶外橋接"),
]
COLS, CELL_W, PAD, TITLE_H, LABEL_H = 6, 120, 16, 40, 30
# 扁長的產品線只取畫布中間這一段（y 起點, 高度），省掉上下的空白
CROP = {"switch": (28, 40), "gateway": (28, 40)}


def line_of(model):
    for prefix, key, title in LINES:
        if model.startswith(prefix):
            return key, title
    return "other", "其他"


def natural(model):
    return [int(t) if t.isdigit() else t for t in re.split(r"(\d+)", model)]


def embed(svg_text, x, y, crop):
    """把一張 96×96 線稿放到 (x, y)：保留它自己的根屬性（線色、線寬、CSS 變數）。"""
    body = re.sub(r"<\?xml[^>]*>", "", svg_text).strip()
    y0, h = crop
    body = re.sub(r'viewBox="[^"]*"', f'viewBox="0 {y0} 96 {h}"', body, count=1)
    body = re.sub(r'(<svg\b[^>]*?)\sheight="96"', rf'\1 height="{h}"', body, count=1)
    return re.sub(r"<svg\b", f'<svg x="{x}" y="{y}"', body, count=1)


def build():
    groups = {}
    for p in sorted(SRC.glob("*.svg"), key=lambda p: natural(p.stem)):
        model = p.stem
        if "--" in model:  # 變形（例如 ecc500--ceiling）不放進總覽
            continue
        key, title = line_of(model)
        groups.setdefault(key, (title, []))[1].append(p)
    pages = {}
    for key, (title, files) in groups.items():
        crop = CROP.get(key, (0, 96))
        cell_h = crop[1] + LABEL_H + 8
        rows = (len(files) + COLS - 1) // COLS
        cols = min(COLS, len(files))
        w = PAD * 2 + cols * CELL_W
        h = PAD * 2 + TITLE_H + rows * cell_h
        parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            'font-family="-apple-system, \'Segoe UI\', \'Noto Sans TC\', sans-serif">',
            f'<!-- 由 tools/build_overview.py 產生，不要手改 -->',
            f'<text x="{PAD}" y="{PAD + 22}" font-size="18" font-weight="600" fill="var(--ill-line, #4a5568)">'
            f'{title}・{len(files)} 款</text>',
        ]
        for i, p in enumerate(files):
            cx = PAD + (i % COLS) * CELL_W
            cy = PAD + TITLE_H + (i // COLS) * cell_h
            parts.append(embed(p.read_text(encoding="utf-8"), cx + (CELL_W - 96) // 2, cy, crop))
            parts.append(
                f'<text x="{cx + CELL_W / 2:g}" y="{cy + crop[1] + 20}" font-size="12" text-anchor="middle" '
                f'fill="var(--ill-line, #4a5568)">{p.stem.upper()}</text>'
            )
        parts.append("</svg>\n")
        pages[OUT / f"{key}.svg"] = "\n".join(parts)
    return pages


def main():
    pages = build()
    stale = [p for p, text in pages.items() if not p.is_file() or p.read_text(encoding="utf-8") != text]
    extra = [p for p in OUT.glob("*.svg") if p not in pages] if OUT.is_dir() else []
    if "--check" in sys.argv:
        for p in stale:
            print(f"✗ 總覽圖不是最新的：{p.relative_to(ROOT)}（跑 python3 tools/build_overview.py）")
        for p in extra:
            print(f"✗ 多出來的總覽圖：{p.relative_to(ROOT)}（跑 python3 tools/build_overview.py）")
        sys.exit(1 if stale or extra else 0)
    OUT.mkdir(exist_ok=True)
    for p in extra:
        p.unlink()
    for p, text in pages.items():
        p.write_text(text, encoding="utf-8")
    print(f"✓ {len(pages)} 張總覽圖：" + "、".join(p.stem for p in pages))


if __name__ == "__main__":
    main()
