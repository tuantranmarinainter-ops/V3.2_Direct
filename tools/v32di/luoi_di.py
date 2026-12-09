"""Lưới ảnh soát mắt có mã ô ngẫu nhiên (chống làm khống).
Dùng: python -I -X utf8 tools/v32di/luoi_di.py <thư mục ảnh> <ra.jpg> [--co <co.json>]
Tên ảnh: <shot>_<giây>.jpg (vd S01_0.50.jpg). Mỗi shot lấy 3 khung (đầu/giữa/cuối
theo giây) + mọi ảnh có cờ. Ghi ma_o.json cạnh ra.jpg: {ma: {shot, giay, anh, o:[x,y,rộng,cao]}}.
Ô giữ đúng tỉ lệ ảnh ĐẦU TIÊN (ảnh dọc 9:16 không bị ép thành 16:9); ảnh khác tỉ lệ vào ô theo hộp thư, không méo.
Cột: 3 cho ảnh ngang, 3 cho ảnh dọc (09/12: 4 cột làm ô dọc chỉ ~190 px, soát mắt bỏ sót cắt mép).
Viền ngoài BIEN chừa chỗ cho 4 ô mốc tím: mốc không bao giờ đè nhãn hay mép ảnh (09/12: mốc 26 px đè nhãn ô đầu + mép trái ảnh)."""
import json
import os
import re
import secrets
import sys

from PIL import Image, ImageDraw, ImageFont, ImageOps

RONG = 800
LE = 6
BIEN = 30  # viền ngoài, > MOC
CHU_CAO = 22
MOC = 26
MAU_MOC = (255, 0, 255)
_TEN = re.compile(r"^(?P<shot>.+)_(?P<giay>\d+(?:\.\d+)?)\.(?:jpg|jpeg|png)$", re.I)
_MUC = {"NẶNG", "VỪA", "NHẸ"}


def _font(co):
    for f in ("VnArial-Bold.TTF", "arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, co)
        except OSError:
            pass
    return ImageFont.load_default()


def doc_anh(thu_muc):
    ds = []
    for ten in os.listdir(thu_muc):
        m = _TEN.match(ten)
        if m:
            ds.append((m.group("shot"), float(m.group("giay")), ten))
    return sorted(ds)


def chon(ds, co):
    theo_shot = {}
    for s, g, t in ds:
        theo_shot.setdefault(s, []).append((g, t))
    chon_ = set()
    for s, l in theo_shot.items():
        l.sort()
        for i in sorted({0, len(l) // 2, len(l) - 1}):
            chon_.add(l[i][1])
    chon_ |= set(co)
    return [(s, g, t) for s, g, t in ds if t in chon_]


def sinh_ma(da_co):
    while True:
        m = secrets.token_hex(2)
        if m not in da_co:
            return m


def kich_o(rong_anh, cao_anh):
    """(cột, rộng ô, cao ô) theo tỉ lệ ảnh: ngang 3 cột, dọc 4 cột."""
    cot = 3
    o_rong = (RONG - 2 * BIEN - LE * (cot - 1)) // cot
    return cot, o_rong, max(1, round(o_rong * cao_anh / rong_anh))


def chay(thu_muc, ra, co_json=None):
    co = json.load(open(co_json, encoding="utf-8")) if co_json else []
    muc = chon(doc_anh(thu_muc), co)
    if not muc:
        raise SystemExit("không có ảnh dạng <shot>_<giây>.jpg trong " + thu_muc)
    with Image.open(os.path.join(thu_muc, muc[0][2])) as im0:
        COT, O_RONG, O_CAO = kich_o(*im0.size)
    hang = (len(muc) + COT - 1) // COT
    cao_o = O_CAO + CHU_CAO
    cao = 2 * BIEN + hang * cao_o + (hang - 1) * LE
    lg = Image.new("RGB", (RONG, cao), (24, 24, 28))
    d = ImageDraw.Draw(lg)
    f = _font(15)
    ma_o = {}
    for i, (s, g, t) in enumerate(muc):
        ma = sinh_ma(ma_o)
        x = BIEN + (i % COT) * (O_RONG + LE)
        y = BIEN + (i // COT) * (cao_o + LE)
        im = Image.open(os.path.join(thu_muc, t)).convert("RGB")
        im = ImageOps.contain(im, (O_RONG, O_CAO), Image.LANCZOS)
        ox, oy = x + (O_RONG - im.size[0]) // 2, y + CHU_CAO + (O_CAO - im.size[1]) // 2
        lg.paste(im, (ox, oy))
        d.text((x + 2, y + 2), "%s  %ss  [%s]" % (s, ("%g" % g), ma), font=f,
               fill=(255, 235, 90))
        ma_o[ma] = {"shot": s, "giay": g, "anh": t, "o": [ox, oy, im.size[0], im.size[1]]}
    for cx, cy in ((0, 0), (RONG - MOC, 0), (0, cao - MOC), (RONG - MOC, cao - MOC)):
        d.rectangle([cx, cy, cx + MOC - 1, cy + MOC - 1], fill=MAU_MOC)
    lg.save(ra, quality=90)
    ma_json = os.path.join(os.path.dirname(os.path.abspath(ra)), "ma_o.json")
    with open(ma_json, "w", encoding="utf-8") as fo:
        json.dump(ma_o, fo, ensure_ascii=False, indent=1)
    return ma_o


def doc_soat(dong, ma_o):
    """True chỉ khi dòng 'shot | mục | NẶNG/VỪA/NHẸ | mã ô' đủ 4 cột, mã có trong
    ma_o và shot của mã khớp cột shot."""
    if not isinstance(dong, str):
        return False
    cot = [c.strip() for c in dong.split("|")]
    if len(cot) != 4 or not all(cot):
        return False
    shot, _muc, mucdo, ma = cot
    if mucdo not in _MUC:
        return False
    o = ma_o.get(ma.lower())
    return bool(o) and o.get("shot") == shot


if __name__ == "__main__":
    a = sys.argv[1:]
    co_json = None
    if "--co" in a:
        i = a.index("--co")
        co_json = a[i + 1]
        del a[i:i + 2]
    if len(a) != 2:
        sys.exit("Dùng: luoi_di.py <thư mục ảnh> <ra.jpg> [--co <co.json>]")
    r = chay(a[0], a[1], co_json)
    print("%d ô -> %s" % (len(r), a[1]))
