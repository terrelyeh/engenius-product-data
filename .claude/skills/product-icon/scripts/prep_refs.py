"""把照片和參考 icon 放到白底、長邊 1024、四周留 6%，存進 <工作資料夾>/refs/<名稱>.png。

用法：prep_refs.py <工作資料夾> 名稱=圖檔 [名稱=圖檔 ...]
透明 PNG 直接給 genimg，背景會被讀成黑色，所以一律先放到白底。
"""
import os
import sys
from PIL import Image

work, pairs = sys.argv[1], sys.argv[2:]
if not pairs:
    sys.exit(__doc__)
os.makedirs(os.path.join(work, "refs"), exist_ok=True)
for pair in pairs:
    name, path = pair.split("=", 1)
    im = Image.open(path).convert("RGBA")
    im.thumbnail((1024, 1024))
    w, h = im.size
    pad = int(max(w, h) * 0.06)
    canvas = Image.new("RGBA", (w + 2 * pad, h + 2 * pad), "white")
    canvas.alpha_composite(im, (pad, pad))
    out = os.path.join(work, "refs", f"{name}.png")
    canvas.convert("RGB").save(out)
    print(out)
