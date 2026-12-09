"""ECW201L-POE：跟 ECW201L-AC 外型完全相同（product-icons 兩張 icon 一樣、正面線稿也一樣），直接沿用 ecw201l-ac.py。"""
import pathlib

exec((pathlib.Path(__file__).with_name("ecw201l-ac.py")).read_text(encoding="utf-8"))
