# -*- coding: utf-8 -*-
"""Phép thử chup_seek.py (V3.2_Di).  python -I -X utf8 tools/v32di/direct/test_chup_seek.py"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import chup_seek as SK  # noqa: E402

assert SK.parse_chup("/chup/S01_0012?ma=12") == ("S01_0012", 12)
assert SK.parse_chup("/chup/a%20b") == ("a b", None)
h = SK.bam(b"abc"); assert h == SK.bam(b"abc") and h != SK.bam(b"abd") and len(h) == 16
assert SK.la_cu(h, None, 1, None) is False          # lần đầu
assert SK.la_cu(h, h, 2, 1) is True                 # khung mới mà ảnh y hệt → cũ
assert SK.la_cu(h, h, 1, 1) is False                # gọi lại cùng mã
assert SK.la_cu(SK.bam(b"x"), h, 2, 1) is False     # ảnh đổi
print("ĐẠT test_chup_seek")
