"""Phép thử phần Python rìa của V3.2_Di T6: gio_cau, luoi_di, doc_soat.
Chạy: python -I -X utf8 tools/v32di/thu/thu_ria.py  (thoát 0 = đạt)"""
import json
import os
import subprocess
import sys
import tempfile

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GOC)

from PIL import Image  # noqa: E402

import gio_cau  # noqa: E402
import luoi_di  # noqa: E402


def tao_mp3(duong):
    """3 đoạn tiếng 1 s, cách nhau 0,5 s lặng."""
    loc = ("[0:a]apad=pad_dur=0.5[a0];[1:a]apad=pad_dur=0.5[a1];[2:a]anull[a2];"
           "[a0][a1][a2]concat=n=3:v=0:a=1")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
                    "-f", "lavfi", "-i", "sine=frequency=440:duration=1",
                    "-f", "lavfi", "-i", "anoisesrc=duration=1:amplitude=0.5",
                    "-f", "lavfi", "-i", "sine=frequency=660:duration=1",
                    "-filter_complex", loc, duong], check=True)


def thu_gio_cau(tmp):
    loi = []
    mp3 = os.path.join(tmp, "t.mp3")
    ra = os.path.join(tmp, "cau.json")
    tao_mp3(mp3)
    gio_cau.chay(mp3, ra)
    kq = json.load(open(ra, encoding="utf-8"))
    mong = [(0.0, 1.0), (1.5, 2.5), (3.0, 4.0)]
    if len(kq) != 3:
        return ["gio_cau: ra %d câu, cần 3: %s" % (len(kq), kq)]
    for i, (c, (a, b)) in enumerate(zip(kq, mong), 1):
        if c["cau"] != i:
            loi.append("gio_cau: số câu %s != %d" % (c["cau"], i))
        # mp3 có đệm bộ mã hóa nên nới nhẹ ở đầu câu 1; tiêu chí đề: lệch <= 0,05 s
        if abs(c["t0"] - a) > 0.05 or abs(c["t1"] - b) > 0.05:
            loi.append("gio_cau: câu %d (%s,%s) lệch quá 0,05 s so với (%s,%s)"
                       % (i, c["t0"], c["t1"], a, b))
    return loi


def tao_anh(thu_muc):
    from PIL import ImageDraw
    ten = []
    for shot in ("S01", "S02"):
        for g in ("0.50", "1.00", "1.50", "2.00", "2.50"):
            im = Image.new("RGB", (640, 360), (40, 60, 90))
            ImageDraw.Draw(im).rectangle([100, 100, 300, 250], fill=(200, 180, 60))
            n = "%s_%s.jpg" % (shot, g)
            im.save(os.path.join(thu_muc, n), quality=90)
            ten.append(n)
    return ten


def thu_luoi(tmp):
    loi = []
    anh = os.path.join(tmp, "anh")
    os.makedirs(anh)
    ten = tao_anh(anh)
    co = os.path.join(tmp, "co.json")
    json.dump(["S02_1.00.jpg"], open(co, "w"))
    ra = os.path.join(tmp, "luoi.jpg")
    luoi_di.chay(anh, ra, co)
    if not os.path.isfile(ra):
        return ["luoi: không ra file jpg"]
    rong = Image.open(ra).size[0]
    if not 700 <= rong <= 900:
        loi.append("luoi: rộng %d ngoài 700-900" % rong)
    ma_o = json.load(open(os.path.join(tmp, "ma_o.json"), encoding="utf-8"))
    # 2 shot x 3 khung = 6, S02_1.00 có thể trùng khung giữa; cờ thêm nếu chưa có
    if len(ma_o) < 6:
        loi.append("luoi: chỉ %d ô, cần >=6" % len(ma_o))
    for ma, v in ma_o.items():
        if len(ma) != 4:
            loi.append("luoi: mã %r không đủ 4 ký tự" % ma)
        for k in ("shot", "giay", "anh"):
            if k not in v:
                loi.append("luoi: ô %s thiếu %s" % (ma, k))
        if v.get("anh") not in ten:
            loi.append("luoi: ô %s ảnh lạ %s" % (ma, v.get("anh")))
    if len(set(ma_o)) != len(ma_o):
        loi.append("luoi: mã trùng")
    if {v["shot"] for v in ma_o.values()} != {"S01", "S02"}:
        loi.append("luoi: thiếu shot")
    if not any(v["anh"] == "S02_1.00.jpg" for v in ma_o.values()):
        loi.append("luoi: ảnh có cờ không vào lưới")
    # ma_o.json cạnh ra.jpg đã kiểm; thử doc_soat trên dữ liệu thật
    ma = next(m for m, v in ma_o.items() if v["shot"] == "S01")
    mb = next(m for m, v in ma_o.items() if v["shot"] == "S02")
    if not luoi_di.doc_soat("S01 | 3 | NẶNG | " + ma, ma_o):
        loi.append("doc_soat: dòng đúng bị từ chối")
    if luoi_di.doc_soat("S01 | 3 | NẶNG | " + mb, ma_o):
        loi.append("doc_soat: mã thuộc shot khác vẫn nhận")
    return loi


def thu_luoi_doc(tmp):
    """I5: ảnh dọc 9:16 vào ô không méo (tỉ lệ ô lệch <= 2%); ô tính theo ảnh đầu tiên; lưới rộng ~800."""
    loi = []
    anh = os.path.join(tmp, "doc")
    os.makedirs(anh)
    for shot in ("S01", "S02"):
        for g in ("0.50", "1.00", "1.50"):
            Image.new("RGB", (360, 640), (90, 40, 40)).save(os.path.join(anh, "%s_%s.jpg" % (shot, g)))
    ra = os.path.join(tmp, "luoi_doc.jpg")
    ma_o = luoi_di.chay(anh, ra)
    im = Image.open(ra)
    if not 700 <= im.size[0] <= 900:
        loi.append("luoi_doc: rộng %d ngoài 700-900" % im.size[0])
    for ma, v in ma_o.items():
        o = v.get("o")
        if not o:
            loi.append("luoi_doc: ô %s thiếu khung 'o' [x,y,rộng,cao]" % ma)
            continue
        ti_le = o[2] / o[3]
        if abs(ti_le - 360 / 640) / (360 / 640) > 0.02:
            loi.append("luoi_doc: ô %s tỉ lệ %.3f lệch quá 2%% so với 0,5625" % (ma, ti_le))
            break
    # ảnh khác tỉ lệ với ảnh đầu: không méo, vào ô theo hộp thư (letterbox)
    Image.new("RGB", (640, 360), (40, 90, 40)).save(os.path.join(anh, "S03_0.50.jpg"))
    ma_o = luoi_di.chay(anh, ra)
    for ma, v in ma_o.items():
        if v["shot"] == "S03" and v.get("o") and abs(v["o"][2] / v["o"][3] - 640 / 360) > 0.05:
            loi.append("luoi_doc: ảnh ngang trong lưới dọc bị méo: %r" % v["o"])
    return loi


def thu_soat_sai_ma():
    loi = []
    ma_o = {"ab12": {"shot": "S01", "giay": 0.5, "anh": "S01_0.50.jpg"}}
    ca = [
        ("S01 | 1 | VỪA | ab12", True),
        ("S01 | 1 | VỪA | zz99", False),
        ("S01 | 1 | VỪA | ", False),
        ("S01 | 1 | VỪA", False),
        ("S02 | 1 | VỪA | ab12", False),
        ("S01 | 1 | TỆ | ab12", False),
        ("", False),
    ]
    for dong, mong in ca:
        if luoi_di.doc_soat(dong, ma_o) != mong:
            loi.append("soat_sai_ma: %r phải ra %s" % (dong, mong))
    return loi


def main():
    tat_ca = []
    with tempfile.TemporaryDirectory() as tmp:
        for ten, f in (("gio_cau", lambda: thu_gio_cau(os.path.join(tmp, "a"))),
                       ("luoi_ma_o", lambda: thu_luoi(os.path.join(tmp, "b"))),
                       ("luoi_doc", lambda: thu_luoi_doc(os.path.join(tmp, "c"))),
                       ("soat_sai_ma", thu_soat_sai_ma)):
            for sub in ("a", "b", "c"):
                os.makedirs(os.path.join(tmp, sub), exist_ok=True)
            try:
                loi = f()
            except Exception as e:  # noqa: BLE001
                loi = ["%s: ngoại lệ %r" % (ten, e)]
            print("THU %s %s %d" % (ten, "DAT" if not loi else "HONG", len(loi)))
            for l in loi:
                print("  -", l)
            tat_ca += loi
    sys.exit(1 if tat_ca else 0)


if __name__ == "__main__":
    main()
