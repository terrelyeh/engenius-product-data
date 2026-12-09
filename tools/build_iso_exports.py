#!/usr/bin/env python3
"""把 iso 線稿（line-art-iso/large、small）的 CSS 變數換成色值，輸出顏色寫死的版本，給 PowerPoint、Figma 這類不吃 CSS 變數的地方用。
只用標準函式庫。

  python3 tools/build_iso_exports.py          產生 line-art-iso/export/{light,dark}/{large,small}/<型號>.svg（改了原稿後跑一次）
  python3 tools/build_iso_exports.py --check  只檢查輸出是不是最新的，不寫檔（tools/check.py 會呼叫）

色值來自 .claude/skills/line-art/scripts/palettes.json：light 用 default，dark 用 dark。
"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "line-art-iso"
OUT = SRC / "export"
PALETTES = ROOT / ".claude/skills/line-art/scripts/palettes.json"
THEMES = {"light": "default", "dark": "dark"}
SIZES = ("large", "small")
VAR = re.compile(r"var\(--ill-([a-z0-9-]+),\s*(#[0-9a-fA-F]{3,8})\)")
NOTE = "<!-- 由 tools/build_iso_exports.py 從 line-art-iso/{size}/{name} 產生（{theme}），不要手改 -->\n"


def resolve(text, pal, where):
    missing = set()

    def sub(m):
        if m.group(1) not in pal:
            missing.add(m.group(1))
            return m.group(2)
        return pal[m.group(1)]

    out = VAR.sub(sub, text)
    if missing:
        sys.exit(f"✗ palettes.json 缺 {', '.join(sorted(missing))}（{where}）：新的顏色角色要在每組色調都加上")
    if "var(" in out:
        sys.exit(f"✗ {where} 有沒辦法換掉的 var(…)：顏色一律寫成 var(--ill-…, #hex)")
    return out


def build():
    pals = json.loads(PALETTES.read_text(encoding="utf-8"))
    files = {}
    for size in SIZES:
        for src in sorted((SRC / size).glob("*.svg")):
            text = src.read_text(encoding="utf-8")
            for theme, key in THEMES.items():
                body = resolve(text, pals[key], f"{size}/{src.name}")
                body = body.replace(">", ">\n" + NOTE.format(size=size, name=src.name, theme=theme).rstrip("\n"), 1)
                files[OUT / theme / size / src.name] = body
    return files


def main():
    files = build()
    stale = [p for p, t in files.items() if not p.is_file() or p.read_text(encoding="utf-8") != t]
    extra = [p for p in OUT.rglob("*.svg") if p not in files] if OUT.is_dir() else []
    if "--check" in sys.argv:
        for p in stale:
            print(f"✗ iso 匯出檔不是最新的：{p.relative_to(ROOT)}（跑 python3 tools/build_iso_exports.py）")
        for p in extra:
            print(f"✗ 多出來的 iso 匯出檔：{p.relative_to(ROOT)}（跑 python3 tools/build_iso_exports.py）")
        sys.exit(1 if stale or extra else 0)
    for p in extra:
        p.unlink()
    for p, t in files.items():
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_text(t, encoding="utf-8")
    print(f"✓ {len(files)} 個匯出檔（{len(files) // (len(THEMES) or 1)} 張原稿 × {len(THEMES)} 種顏色）")


if __name__ == "__main__":
    main()
