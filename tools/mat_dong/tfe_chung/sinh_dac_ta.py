# Đặc tả 105 biểu cảm Tuan Emotion Face cho người viết kịch bản. CHỈ ĐỌC S:/3JS Studio/output/tuan-emotion; ra dac_ta_mat.json (máy đọc) + dac_ta_mat.md (đọc ở 1B).
#   python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py          sinh lại (cần ổ 3JS)
#   python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --kiem   kiểm file đã sinh khớp ten_mat.json (không cần ổ 3JS); thoát 1 nếu lệch
#   python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --tim "nói dối bị lộ"   tìm mã hợp theo từ
#   python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --ma 22 100              in đủ đặc tả của mã
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import os
NGUON = Path(os.environ.get("TFE_NGUON", "3JS Studio/output/tuan-emotion"))  # nguồn ngoài gói (ổ 3JS Studio): đặt biến TFE_NGUON; thiếu thì chỉ --kiem/--bang chạy được
JS, MD = HERE / "dac_ta_mat.json", HERE / "dac_ta_mat.md"; NGAN = HERE / "bang_mat_ngan.md"
doc = lambda p: json.loads(Path(p).read_text(encoding="utf8"))
TEN = doc(HERE / "ten_mat.json")["ma"]
BAT = ("cam_xuc", "muc_do", "nhin_thay", "nhip", "dung_khi", "khong_dung_khi")


def kiem(d):
    loi = [f"thiếu {c}" for c in TEN if c not in d] + [f"thừa {c}" for c in d if c not in TEN]
    for c, x in d.items():
        loi += [f"{c} rỗng {k}" for k in BAT if not x.get(k)]
        if c in TEN and x.get("ten") != TEN[c]["ten"]: loi.append(f"{c} lệch tên: {x.get('ten')} / {TEN[c]['ten']}")
        loi += [f"{c}: mức {x['muc_do']} ngoài 1–3"] * (x.get("muc_do") not in (1, 2, 3))
        loi += [f"{c} gợi ý mã không có: {m}" for v in x.get("thay_the", {}).values() for m in v if m not in TEN]
    return loi


def bang(d):
    o = lambda s: " ".join(str(s).split()).replace("|", "/")
    r = ["# Đặc tả 105 biểu cảm Tuan Emotion Face", "", "SINH TỰ ĐỘNG bởi `sinh_dac_ta.py`, không sửa tay. Đọc ở 1B, trước khi gán mặt cho câu. Mỗi mã có đủ 4 tuổi. Mức: 1 nhẹ, 2 vừa, 3 mạnh.", ""]
    for bo, ten in (("anime", "Mặt thường"), ("phan-dien", "Mặt phản diện")):
        r += [f"## {ten}", "", "| Mã | Tên | Mức | Cảm xúc | Nhìn thấy | Nhịp | Dùng khi | Không dùng khi | Nhẹ hơn · mạnh hơn · gần nghĩa |", "|---|---|---|---|---|---|---|---|---|"]
        for c, x in d.items():
            if TEN[c]["bo"] != bo: continue
            n, t = x["nhin_thay"], x.get("thay_the", {})
            see = " ".join(f"{k}: {n[v]}" for k, v in (("Mắt", "mat"), ("Mày", "may"), ("Miệng", "mieng"), ("Ký hiệu", "ky_hieu")) if n.get(v))
            tt = " · ".join(", ".join(t.get(k, [])) or "–" for k in ("nhe_hon", "manh_hon", "gan_nghia"))
            r.append("| " + " | ".join(map(o, (c, x["ten"], x["muc_do"], x["cam_xuc"], see, x["nhip"], " / ".join(x["dung_khi"]), " / ".join(x["khong_dung_khi"]), tt))) + " |")
        r.append("")
    return "\n".join(r)


def bang_ngan(d):
    """H18: 1B đọc bảng này (một dòng mỗi mã), mã định dùng mới xem --ma."""
    o = lambda s: " ".join(str(s).split()).replace("|", "/")
    return "\n".join(["# 105 mặt, mỗi mã một dòng", "", "SINH TỰ ĐỘNG bởi `sinh_dac_ta.py`. Chi tiết một mã: `python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --ma 22`.", "", "| Mã | Tên | Mức | Cảm xúc |", "|---|---|---|---|"]
                     + ["| %s | %s | %s | %s |" % (c, o(x["ten"]), x["muc_do"], o(x["cam_xuc"]).rstrip(".")) for c, x in d.items()]) + "\n"


def sinh():
    d = {}
    for f in ("mo-ta/mo-ta.json", "phan-dien/mo-ta-pd.json", "phan-dien/mo-ta-pd2.json"):
        for x in doc(NGUON / f):
            d[x.pop("code")] = x
    return {c: dict(d[c]) for c in sorted(d, key=int) if c in TEN}


if __name__ == "__main__":
    a = sys.argv[1:]
    if a[:1] == ["--tim"]:
        tu = [w.lower() for w in " ".join(a[1:]).split()]
        diem = lambda x: sum(w in json.dumps(x, ensure_ascii=False).lower() for w in tu) + 2 * sum(w in (x["ten"] + " " + x["cam_xuc"] + " " + " ".join(x.get("tu_khoa", []))).lower() for w in tu)
        for c, x in sorted(doc(JS).items(), key=lambda i: -diem(i[1]))[:8]:
            print(c, x["ten"], f"(mức {x['muc_do']}):", x["cam_xuc"])
    elif a[:1] == ["--ma"]:
        for c in a[1:]: print(c, json.dumps(doc(JS)[c], ensure_ascii=False, indent=1))
    else:
        d = doc(JS) if a == ["--kiem"] else sinh()
        loi = kiem(d)
        if a != ["--kiem"] and not loi:
            JS.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n"); MD.write_text(bang(d), encoding="utf8", newline="\n"); NGAN.write_text(bang_ngan(d), encoding="utf8", newline="\n")
        elif a == ["--kiem"] and not (NGAN.exists() and NGAN.read_text(encoding="utf8") == bang_ngan(d)): loi.append("bang_mat_ngan.md lệch dac_ta_mat.json")
        elif a == ["--kiem"] and MD.read_text(encoding="utf8") != bang(d): loi.append("dac_ta_mat.md lệch dac_ta_mat.json")
        print(f"{len(d)} mã, {len(loi)} LỖI", *loi[:40], sep="\n"); sys.exit(bool(loi))
