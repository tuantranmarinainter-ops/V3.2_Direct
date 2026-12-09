# Chép TFE gốc vào tập + kiểm md5 (lệch = thoát 1).
#   python -I -X utf8 tools/mat_dong/tfe_chung/chep_mat.py chep --phim "<thư mục tập>"   (hoặc --ra <thư mục src>)
#   python -I -X utf8 tools/mat_dong/tfe_chung/chep_mat.py kiem --phim "<thư mục tập>"
# kiem: TuanFaceEmoticon.luau trong tập phải trùng md5 với bản gốc; mat_cam.luau (nếu có) phải khớp mat_cam.json hiện tại.
import argparse, hashlib, sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_mat

GOC = HERE / "TuanFaceEmoticon.luau"


def md5(p):
    return hashlib.md5(Path(p).read_bytes()).hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("lenh", choices=("chep", "kiem"))
    ap.add_argument("--ra")
    ap.add_argument("--phim")
    a = ap.parse_args()
    if bool(a.ra) == bool(a.phim):
        sys.exit("LỖI: cần đúng một trong --ra | --phim")
    d = Path(a.ra) if a.ra else Path(a.phim) / "b5" / "src"
    dich = d / "TuanFaceEmoticon.luau"
    if a.lenh == "chep":
        d.mkdir(parents=True, exist_ok=True)
        dich.write_bytes(GOC.read_bytes())
        print("đã chép", dich, md5(dich))
        return
    loi = []
    if not dich.exists():
        loi.append(f"thiếu {dich}")
    elif md5(dich) != md5(GOC):
        loi.append(f"LỆCH md5 {dich}: {md5(dich)} ≠ gốc {md5(GOC)}")
    for n, ct in gen_mat.sinh()[0].items():  # đủ 105 mã × 4 tuổi, không cắt
        if n != "mat_cam.luau" and (not (d / n).exists() or (d / n).read_text(encoding="utf8") != ct):
            loi.append(f"{d / n} thiếu hoặc không phải bản đủ 105 mã × 4 tuổi (chạy lại gen_mat.py)")
    cam = d / "mat_cam.luau"
    if cam.exists():
        ma_cam = gen_mat.doc_cam()
        if cam.read_text(encoding="utf8") != gen_mat.mat_cam_text(ma_cam):
            loi.append(f"{cam} không khớp mat_cam.json (chạy lại gen_mat.py)")
    else:
        loi.append(f"thiếu {cam} (chạy gen_mat.py)")
    for x in loi:
        print("LỖI:", x)
    if loi:
        sys.exit(1)
    print("ĐẠT: TFE trùng md5 gốc", md5(GOC), "| mat_cam khớp mat_cam.json")


if __name__ == "__main__":
    main()
