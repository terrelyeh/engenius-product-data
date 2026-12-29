#!/usr/bin/env python3
"""檢查 data/*.json：必填欄位、數值範圍、引用的圖檔存在、檔名小寫。只用標準函式庫。"""
import json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
errors = []

def need(cond, msg):
    if not cond:
        errors.append(msg)

data = json.loads((ROOT / "data/cameras.json").read_text(encoding="utf-8"))
need(data.get("schema") == 1, "cameras.json: schema 要是 1")
need(re.fullmatch(r"\d{4}-\d{2}-\d{2}", str(data.get("updated", ""))), "cameras.json: updated 要是 YYYY-MM-DD")
seen = set()
for c in data.get("cameras", []):
    m = c.get("model", "?")
    need(m not in seen, f"{m}: 型號重複"); seen.add(m)
    for k in ("name", "type", "fov", "resolution", "stream", "images"):
        need(k in c, f"{m}: 缺 {k}")
    need(c.get("type") in {"dome", "bullet", "turret", "fisheye", "ptz", "other"}, f"{m}: type 不認得")
    h = (c.get("fov") or {}).get("h") or []
    need(1 <= len(h) <= 2 and all(isinstance(x, (int, float)) and 1 <= x <= 360 for x in h), f"{m}: fov.h 要是 1–2 個 1–360 的數字")
    for k in ("resolution", "stream"):
        need(re.fullmatch(r"\d{3,5}x\d{3,5}", str(c.get(k, ""))), f"{m}: {k} 要寫成 寬x高")
    imgs = c.get("images") or {}
    for p in [imgs.get("icon_iso"), imgs.get("icon_front"), imgs.get("line"), *imgs.get("photos", [])]:
        if p:
            need((ROOT / p).is_file(), f"{m}: 找不到圖檔 {p}")

for p in ROOT.rglob("*"):
    if p.is_file() and ".git" not in p.parts and p.suffix.lower() in {".png", ".svg", ".jpg", ".webp"}:
        need(p.name == p.name.lower(), f"檔名要小寫：{p.relative_to(ROOT)}")

import subprocess
r = subprocess.run([sys.executable, str(ROOT / "tools/build_overview.py"), "--check"], capture_output=True, text=True)
need(r.returncode == 0, (r.stdout.strip() or r.stderr.strip()).removeprefix("✗ "))
r = subprocess.run([sys.executable, str(ROOT / ".claude/skills/line-art/scripts/iso.py"), "--all", "--check"], capture_output=True, text=True)
need(r.returncode == 0, (r.stdout.strip() or r.stderr.strip()).removeprefix("✗ "))
r = subprocess.run([sys.executable, str(ROOT / "tools/build_iso_exports.py"), "--check"], capture_output=True, text=True)
need(r.returncode == 0, (r.stdout.strip() or r.stderr.strip()).removeprefix("✗ "))

r = subprocess.run([sys.executable, str(ROOT / "tools/build_icon_overview.py"), "--check"], capture_output=True, text=True)
need(r.returncode == 0, (r.stdout.strip() or r.stderr.strip()).removeprefix("✗ "))

if errors:
    print("\n".join("✗ " + e for e in errors)); sys.exit(1)
print(f"✓ {len(seen)} 台攝影機，圖檔都在")
