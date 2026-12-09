# Sinh ten_mat.json: 105 mã chính thức của Tuan Emotion Face (tên đã áp doi_ten, trừ mã "bo"). CHỈ ĐỌC S:/3JS Studio/output/tuan-emotion.
#   python -I -X utf8 tools/mat_dong/tfe_chung/sinh_ten.py          ghi ten_mat.json
#   python -I -X utf8 tools/mat_dong/tfe_chung/sinh_ten.py --bang   in bảng "mã · tên · bộ" để dán vào b0/nang_luc_dien.md (không cần ổ 3JS)
import json, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
import os
NGUON = Path(os.environ.get("TFE_NGUON", "3JS Studio/output/tuan-emotion"))  # nguồn ngoài gói (ổ 3JS Studio): đặt biến TFE_NGUON; thiếu thì chỉ --kiem/--bang chạy được
RA = HERE / "ten_mat.json"


def sinh():
    doc = lambda f: json.loads((NGUON / f).read_text(encoding="utf8"))
    q, ten = doc("quyet-dinh.json"), dict(doc("data.json")["catalog"])
    pd = doc("phan-dien/pd18-data.json")["titles"]
    ten.update(pd)
    ten.update(q["doi_ten"])
    ma = {c: {"ten": ten[c], "bo": "phan-dien" if c in pd else "anime"} for c in sorted(ten, key=int) if c not in q["bo"]}
    return {"nguon": "Tuan Emotion Face: data.json + phan-dien/pd18-data.json, áp quyet-dinh.json (24/11/2026)", "bo": q["bo"],
            "tuoi": ["tre-em", "nguoi-tre", "trung-nien", "cao-tuoi"], "ma": ma}


if __name__ == "__main__":
    if "--bang" in sys.argv:
        d = json.loads(RA.read_text(encoding="utf8"))
        print(f"{len(d['ma'])} mã, mỗi mã đủ 4 tuổi: {', '.join(d['tuoi'])}\n\n| Mã | Tên | Bộ |\n|---|---|---|")
        for c, v in d["ma"].items():
            print(f"| {c} | {v['ten']} | {v['bo']} |")
    else:
        d = sinh()
        RA.write_text(json.dumps(d, ensure_ascii=False, indent=1) + "\n", encoding="utf8", newline="\n")
        print("đã ghi", RA.name, len(d["ma"]), "mã, bỏ", d["bo"])
