#!/usr/bin/env python3
"""線稿預覽。只用標準函式庫。

  python3 preview.py sheet <型號>... --out sheet.png [--dir line-art]
      對照圖（PNG，給畫的人自己看）：每列一個型號：產品 icon 斜角、正面、線稿（淺色、深色放大）、縮到 48 px。
      macOS 用 qlmanage 轉成 PNG；沒有 qlmanage 就只輸出同名 .svg。

  python3 preview.py page [<型號>...] --out preview.html [--dir line-art]
      給人看的頁面：可以切換色調（scripts/palettes.json），每張旁邊放產品 icon。不給型號就放全部。

  python3 preview.py icons <型號開頭>... --out icons.png
      挑範圍、列特徵前用：把產品 icon（斜角＋正面）拼成對照圖，並列出 icon 完全相同的型號。
      --per 4 一張只放 4 個、每個放大（細長的戶外設備看得比較清楚）。

<型號> 用小寫檔名（例如 ecw536）。--dir 指線稿所在資料夾（預設 repo 的 line-art/，試畫時可以指到暫存資料夾）。
"""
import argparse, base64, html, json, re, shutil, subprocess, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[3]
PAL = json.loads((HERE / "palettes.json").read_text(encoding="utf-8"))
PAL.pop("_note", None)


def icon(model, view):
    p = ROOT / "product-icons" / f"{model}_{view}.png"
    return "data:image/png;base64," + base64.b64encode(p.read_bytes()).decode() if p.is_file() else ""


def line(d, model):
    """先找 --dir，沒有再找 repo 的 line-art/（方便新畫的跟既有的並排比）。"""
    for p in (d / f"{model}.svg", ROOT / "line-art" / f"{model}.svg"):
        if p.is_file():
            return p.read_text(encoding="utf-8")
    return ""


def inner(svg):
    """取出 <svg> 裡面的內容與根節點屬性，好放進對照圖。"""
    m = re.search(r"<svg([^>]*)>(.*)</svg>", svg, re.S)
    attrs = dict(re.findall(r'([\w:-]+)="([^"]*)"', m.group(1)))
    return attrs, m.group(2)


def resolve(body, pal):
    """把 var(--ill-x, #fallback) 換成色調的實際顏色（對照圖的轉檔器不一定支援 CSS 變數）。"""
    return re.sub(r"var\(--ill-([a-z]+),\s*(#[0-9a-fA-F]{3,6})\)", lambda m: pal.get(m.group(1), m.group(2)), body)


def placed(svg, x, y, size, pal):
    a, body = inner(svg)
    keep = " ".join(f'{k}="{resolve(v, pal)}"' for k, v in a.items() if k in ("fill", "stroke", "stroke-width", "stroke-linecap", "stroke-linejoin"))
    return f'<svg x="{x}" y="{y}" width="{size}" height="{size}" viewBox="0 0 96 96" {keep}>{resolve(body, pal)}</svg>'


def sheet(models, d, out):
    """一張最多 4 個型號；多的拆成 out-2.png、out-3.png…（qlmanage 只輸出正方形，所以畫布做成正方形）。"""
    if len(models) > 4:
        out = Path(out)
        for i in range(0, len(models), 4):
            o = out if i == 0 else out.with_name(f"{out.stem}-{i // 4 + 1}{out.suffix}")
            sheet(models[i:i + 4], d, o)
        return
    W, RH = 1000, 230
    cells = []
    H = W
    cells.append(f'<rect width="{W}" height="{H}" fill="#ffffff"/>')
    heads = ["產品 icon 斜角", "正面", "線稿", "深色", "48 px"]
    for i, h in enumerate(heads):
        cells.append(f'<text x="{20 + i * 200}" y="26" font-size="14" font-family="sans-serif" fill="#6b7385">{h}</text>')
    for r, m in enumerate(models):
        y = 40 + r * RH
        cells.append(f'<text x="20" y="{y + 215}" font-size="13" font-family="sans-serif" fill="#2c3345">{html.escape(m)}</text>')
        for c, view in enumerate(("iso", "front")):
            src = icon(m, view)
            if src:
                cells.append(f'<image x="{20 + c * 200}" y="{y + 10}" width="180" height="180" href="{src}" preserveAspectRatio="xMidYMid meet"/>')
        svg = line(d, m)
        if not svg:
            cells.append(f'<text x="420" y="{y + 100}" font-size="14" fill="#c0392b">沒有 {m}.svg</text>')
            continue
        cells.append(f'<rect x="410" y="{y + 5}" width="190" height="190" rx="10" fill="{PAL["default"]["bg"]}" stroke="#e3e6ec"/>')
        cells.append(placed(svg, 415, y + 10, 180, PAL["default"]))
        cells.append(f'<rect x="610" y="{y + 5}" width="190" height="190" rx="10" fill="{PAL["dark"]["bg"]}"/>')
        cells.append(placed(svg, 615, y + 10, 180, PAL["dark"]))
        cells.append(placed(svg, 876, y + 76, 48, PAL["default"]))
    doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">{"".join(cells)}</svg>'
    to_png(doc, W, Path(out))


def to_png(doc, size, out):
    """SVG 文件轉 PNG。中間檔放暫存資料夾，不留在線稿旁邊（免得被 check_svg 當成線稿）。"""
    if not shutil.which("qlmanage"):
        alt = out.with_name(out.stem + ".sheet.svg")
        alt.write_text(doc, encoding="utf-8")
        print(f"沒有 qlmanage，只輸出 {alt}（用瀏覽器開）")
        return
    with tempfile.TemporaryDirectory() as t:
        src = Path(t) / "sheet.svg"
        src.write_text(doc, encoding="utf-8")
        subprocess.run(["qlmanage", "-t", "-s", str(size), "-o", t, str(src)], capture_output=True, timeout=60)
        pngs = list(Path(t).glob("*.png"))
        if not pngs:
            alt = out.with_name(out.stem + ".sheet.svg")
            alt.write_text(doc, encoding="utf-8")
            print(f"轉 PNG 失敗，請用瀏覽器開 {alt}")
            return
        shutil.move(str(pngs[0]), out)
    print(out)


def icons(prefixes, out, per=12):
    """看產品 icon 用：把型號開頭符合的 icon（斜角＋正面）拼成對照圖，一張最多 12 個型號；
    並找出 icon 檔案完全相同的型號（畫成同一個樣子就好）。"""
    import hashlib
    d = ROOT / "product-icons"
    models = sorted({p.name.rsplit("_", 1)[0] for p in d.glob("*_iso.png")
                     if any(p.name.startswith(x) for x in prefixes)})
    if not models:
        sys.exit("找不到符合的型號")
    groups = {}
    for m in models:
        h = hashlib.sha1(b"".join((d / f"{m}_{v}.png").read_bytes() for v in ("iso", "front") if (d / f"{m}_{v}.png").is_file())).hexdigest()
        groups.setdefault(h, []).append(m)
    same = [g for g in groups.values() if len(g) > 1]
    print("icon 完全相同的型號：" + ("；".join("、".join(g) for g in same) if same else "沒有"))
    out = Path(out)
    cols = 4 if per > 4 else 2
    for i in range(0, len(models), per):
        part = models[i:i + per]
        W = 1200; cw = ch = W // cols
        cells = [f'<rect width="{W}" height="{W}" fill="#ffffff"/>']
        for k, m in enumerate(part):
            x, y = (k % cols) * cw, (k // cols) * ch
            iw, ih = cw // 2 - 15, ch - 80
            for j, v in enumerate(("iso", "front")):
                src = icon(m, v)
                if src:
                    cells.append(f'<image x="{x + 10 + j * (iw + 5)}" y="{y + 20}" width="{iw}" height="{ih}" href="{src}" preserveAspectRatio="xMidYMid meet"/>')
            cells.append(f'<text x="{x + 12}" y="{y + ch - 30}" font-size="18" font-family="sans-serif" fill="#2c3345">{m}</text>')
        doc = f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{W}" viewBox="0 0 {W} {W}">{"".join(cells)}</svg>'
        o = out if i == 0 else out.with_name(f"{out.stem}-{i // per + 1}{out.suffix}")
        to_png(doc, W, o)


def page(models, d, out):
    if not models:
        models = sorted(p.stem for p in d.glob("*.svg"))
    cards = []
    for m in models:
        svg = line(d, m)
        if not svg:
            continue
        ims = "".join(f'<span class=ic><img src="{s}" alt=""></span>' for s in (icon(m, "iso"), icon(m, "front")) if s)
        cards.append(f'<figure><div class=row>{ims}<span class=ln>{svg}</span></div><figcaption>{html.escape(m.upper())}</figcaption></figure>')
    btns = "".join(f'<button data-p="{k}"{" aria-pressed=true" if k == "default" else ""}>{html.escape(v["name"])}</button>' for k, v in PAL.items())
    css_pal = "".join(
        f'body[data-p="{k}"] .ln{{background:{v["bg"]};--ill-line:{v["line"]};--ill-top:{v["top"]};--ill-fill:{v["fill"]};--ill-detail:{v["detail"]};--ill-led:{v["led"]}}}'
        for k, v in PAL.items())
    doc = f"""<!doctype html><html lang=zh-Hant><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><title>線稿預覽</title>
<style>:root{{--bg:#f6f7f9;--card:#fff;--ink:#2c3345;--sub:#6b7385;--line:#e3e6ec}}
@media (prefers-color-scheme:dark){{:root{{--bg:#151923;--card:#1e2430;--ink:#e6e9ef;--sub:#9aa3b5;--line:#2e3646}}}}
body{{margin:0;background:var(--bg);color:var(--ink);font:14px/1.5 Inter,"Noto Sans TC",system-ui,sans-serif;padding:24px 16px}}
h1{{font-size:20px;margin:0 0 12px}} .bar{{display:flex;gap:8px;flex-wrap:wrap;margin-bottom:16px}}
button{{font:inherit;border:1px solid var(--line);background:var(--card);color:var(--ink);border-radius:8px;padding:6px 12px;cursor:pointer}} button[aria-pressed=true]{{border-color:#1f6feb;color:#1f6feb}}
.grid{{display:grid;grid-template-columns:repeat(auto-fill,minmax(320px,1fr));gap:12px}}
figure{{margin:0;background:var(--card);border:1px solid var(--line);border-radius:12px;padding:10px}} figcaption{{margin-top:6px;font-weight:600;font-size:13px}}
.row{{display:flex;gap:8px}} .row span{{flex:1;display:grid;place-items:center;border-radius:8px;height:110px}} .ic{{background:#fbfbfc}} .ic img{{max-width:80px;max-height:88px}} .ln svg{{width:96px;height:96px}}
{css_pal}</style>
<body data-p=default><h1>線稿預覽（{len(cards)} 張）</h1><div class=bar>{btns}</div><div class=grid>{"".join(cards)}</div>
<script>document.querySelectorAll('button[data-p]').forEach(b=>b.onclick=()=>{{document.body.dataset.p=b.dataset.p;document.querySelectorAll('button[data-p]').forEach(x=>x.setAttribute('aria-pressed',x===b))}})</script></body></html>"""
    Path(out).write_text(doc, encoding="utf-8")
    print(Path(out).resolve())


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["sheet", "page", "icons"])
    ap.add_argument("models", nargs="*")
    ap.add_argument("--out", required=True)
    ap.add_argument("--dir", default=str(ROOT / "line-art"))
    ap.add_argument("--per", type=int, default=12, help="icons 模式一張放幾個型號；細長的設備用 4 看得比較清楚")
    a = ap.parse_args()
    models = [m.lower().removesuffix(".svg") for m in a.models]
    d = Path(a.dir)
    if a.mode == "icons":
        if not models:
            sys.exit("icons 要給型號開頭，例如 ecw")
        icons(models, a.out, max(1, a.per))
    elif a.mode == "sheet":
        if not models:
            sys.exit("sheet 要給型號")
        sheet(models, d, a.out)
    else:
        page(models, d, a.out)


if __name__ == "__main__":
    main()
