# -*- coding: utf-8 -*-
"""Phần seek của chup_nhanh.py (V3.2_Di viết mới: gói Direct 08/12 thiếu file này, chup_nhanh.py import nó).

Giao diện suy từ cách chup_nhanh.py gọi:
  parse_chup(path) -> (ten, ma)   '/chup/<tên>?ma=<số khung>' ; không có ?ma thì ma = None
  bam(b: bytes) -> str            băm ảnh (sha1 hex 16 ký tự)
  la_cu(h, h_cu, ma, ma_cu) -> bool
      True khi ảnh vừa chụp trùng băm ảnh tốt trước đó mà Studio đã sang khung khác (ma != ma_cu):
      nghĩa là Studio chưa vẽ khung mới, phải chụp lại. Cùng mã (gọi lại) hoặc lần đầu thì không cũ.
"""
import hashlib
import urllib.parse


def parse_chup(path):
    u = urllib.parse.urlsplit(path)
    phan = urllib.parse.unquote(u.path).strip("/").split("/", 1)
    ten = phan[1] if len(phan) > 1 else ""
    q = urllib.parse.parse_qs(u.query)
    ma = q.get("ma", [None])[0]
    if ma is not None:
        try:
            ma = int(ma)
        except ValueError:
            pass
    return ten, ma


def bam(b):
    return hashlib.sha1(b).hexdigest()[:16]


def la_cu(h, h_cu, ma, ma_cu):
    if h_cu is None or ma is None or ma == ma_cu:
        return False
    return h == h_cu
