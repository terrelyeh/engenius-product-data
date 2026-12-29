#!/usr/bin/env python3
"""產生小圖示總覽 icons/overview.svg（依用途分組）。--check 只檢查有沒有過期、有沒有漏列。只用標準函式庫。"""
import re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SMALL, OUT = ROOT / "icons/small", ROOT / "icons/overview.svg"
GROUPS = [
    ("EnGenius 設備", "ap switch gateway camera nvs pdu bridge extender device camera-dome camera-bullet camera-fisheye camera-generic"),
    ("網路與連線", "internet cloud network wifi ethernet fiber poe poe-off firewall vpn"),
    ("伺服器與儲存", "server rack database storage"),
    ("使用者端設備", "desktop laptop phone tablet printer voip-phone tv pos sensor"),
    ("人與場所", "user users org home shop factory"),
    ("安全、狀態與資料", "lock shield alert license serial email"),
]
COLS, CW, CH = 8, 112, 84

def build():
    names = [n for _, g in GROUPS for n in g.split()]
    files = {p.stem for p in SMALL.glob("*.svg")}
    if set(names) != files or len(names) != len(set(names)):
        sys.exit(f"✗ 小圖示總覽的分組對不上：{sorted(set(names) ^ files)}")
    out, y = [], 24
    for title, g in GROUPS:
        out.append(f'<text x="24" y="{y + 12}" font-size="13" font-weight="600" fill="#142339">{title}</text>')
        y += 28
        items = g.split()
        for i, n in enumerate(items):
            x, cy = 24 + i % COLS * CW, y + i // COLS * CH
            body = re.search(r"<svg[^>]*>(.*)</svg>", (SMALL / f"{n}.svg").read_text(encoding="utf-8"), re.S).group(1).strip()
            out.append(f'<g transform="translate({x + CW / 2 - 20:g},{cy + 8}) scale(1.6667)" fill="none" color="#142339" stroke="#142339" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{body}</g>')
            out.append(f'<text x="{x + CW / 2:g}" y="{cy + 66}" font-size="11" text-anchor="middle" fill="#53677b">{n}</text>')
        y += ((len(items) - 1) // COLS + 1) * CH + 12
    w = 48 + COLS * CW
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {y}" width="{w}" height="{y}" font-family="Manrope, PingFang TC, Noto Sans TC, sans-serif">\n'
            f'<rect width="100%" height="100%" fill="#ffffff"/>\n' + "\n".join(out) + "\n</svg>\n")

svg = build()
if "--check" in sys.argv:
    if not OUT.is_file() or OUT.read_text(encoding="utf-8") != svg:
        sys.exit("✗ icons/overview.svg 過期，跑 python3 tools/build_icon_overview.py")
else:
    OUT.write_text(svg, encoding="utf-8")
