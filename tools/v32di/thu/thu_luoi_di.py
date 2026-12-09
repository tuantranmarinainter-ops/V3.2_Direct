"""Phép thử luoi_di (T10): ảnh giả 633x1126 có sọc đỏ 3 px ở mép trái + sọc xanh ở mép phải;
đạt khi: mọi ô còn đủ sọc trái/phải trong lưới, 4 mốc tím không giao nhãn hay ảnh nào, ô rộng >= 240 px.
Dùng: python -I -X utf8 tools/v32di/thu/thu_luoi_di.py"""
import json, os, sys, tempfile
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import luoi_di as L

d = tempfile.mkdtemp()
for s in range(1, 5):
    for g in (0.0, 1.0, 2.0):
        im = Image.new("RGB", (633, 1126), (120, 160, 120))
        dr = ImageDraw.Draw(im)
        dr.rectangle([0, 0, 8, 1125], fill=(255, 0, 0)); dr.rectangle([624, 0, 632, 1125], fill=(0, 0, 255))
        im.save(os.path.join(d, "S%02d_%.2f.jpg" % (s, g)))
ra = os.path.join(d, "to.jpg")
mo = L.chay(d, ra)
lg = Image.open(ra).convert("RGB")
W, H = lg.size
loi = []
moc = [(0, 0), (W - L.MOC, 0), (0, H - L.MOC), (W - L.MOC, H - L.MOC)]
def giao(a, b):
    return a[0] < b[0] + b[2] and b[0] < a[0] + a[2] and a[1] < b[1] + b[3] and b[1] < a[1] + a[3]
for ma, o in mo.items():
    x, y, w, h = o["o"]
    if w < 240: loi.append("%s ô hẹp %d px" % (ma, w))
    r, g_, b = lg.getpixel((x + 1, y + h // 2))
    if not (r > 180 and g_ < 90): loi.append("%s mất sọc trái %s" % (ma, (r, g_, b)))
    r, g_, b = lg.getpixel((x + w - 2, y + h // 2))
    if not (b > 180 and r < 90): loi.append("%s mất sọc phải %s" % (ma, (r, g_, b)))
    nhan = (x, y - L.CHU_CAO, w, L.CHU_CAO)
    for m in moc:
        mr = (m[0], m[1], L.MOC, L.MOC)
        if giao(mr, (x, y, w, h)) or giao(mr, nhan): loi.append("%s bị mốc %s đè" % (ma, m))
print("thu_luoi_di: %d ô, lưới %dx%d, %d lỗi" % (len(mo), W, H, len(loi)))
for l in loi: print("  LỖI", l)
sys.exit(1 if loi else 0)
