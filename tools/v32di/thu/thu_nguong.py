# Phép thử thẻ luật + ngưỡng của V3.2_Di (Task 1).
# Chạy: python -I -X utf8 tools/v32di/thu/thu_nguong.py   (thoát 0 = đạt)
import json, sys, pathlib

GOC = pathlib.Path(__file__).resolve().parent.parent
NGUONG = GOC / "nguong.json"
THE = GOC / "THE_LUAT_DI.md"

MA_BAT_BUOC = """q3_mat_noi_ti_le q3_che_can q3_che_trung q3_che_toan q3_dau_x q3_vat_thay q3_vat_che
q3_dung_do_s q3_khop_do q3_chan_san q3_bam_tay q3_sub_vung q2_dong_phang_cach q2_dong_phang_dt
q2_xuyen q2_cua_cao q2_cua_rong q2_tren_dau q2_loi q1_phu_kien_cao q1_phu_kien_rong q1_co_lech
q4_mat_lech_s q4_mieng_mo q4_cau1_s q5_lech q6_moc_px q6_fps q6_am_ms q6_sang_min q6_sang_max
q7_bat_toi_thieu q7_bao_nham luoi_tia vong_sua_toi_da
a1_dung_yen_s a2_chan_truot_stud a2_chan_lo_lung_stud a3_buoc_goc_do a4_goi_nguoc_do f1_sang_min
a5_bam_tay_stud a6_lech_moc_s f2_lung_do tron_s tuong_duong_do""".split()

loi = []
def hong(m): loi.append(m)

for f in (NGUONG, THE):
    if not f.exists():
        hong(f"thiếu file: {f}")

if NGUONG.exists():
    d = json.loads(NGUONG.read_text(encoding="utf-8"))
    for ma in MA_BAT_BUOC:
        if ma not in d:
            hong(f"thiếu mã ngưỡng: {ma}")
    for ma, v in d.items():
        for k in ("gia_tri", "muc", "bo", "nguon"):
            if k not in v:
                hong(f"{ma}: thiếu trường {k}")
        if not isinstance(v.get("gia_tri"), (int, float)) or isinstance(v.get("gia_tri"), bool):
            hong(f"{ma}: gia_tri không phải số")
        if not str(v.get("nguon", "")).strip():
            hong(f"{ma}: nguon rỗng")
        if v.get("muc") not in ("C", "B"):
            hong(f"{ma}: muc phải là C hoặc B")
        if ma[:3] in ("q1_", "q2_", "q4_", "q5_") and v.get("khong_dung") is not True:
            hong(f"{ma}: thiếu khong_dung=true (bản 2 không dùng)")
        if v.get("bo") not in [f"Q{i}" for i in range(1, 8)] + ["A", "F"]:
            hong(f"{ma}: bo ngoài Q1..Q7, A, F")

    if d.get("vong_sua_toi_da", {}).get("gia_tri") != 1:
        hong("vong_sua_toi_da phải = 1 (bản 2)")
    if d.get("f1_sang_min", {}).get("gia_tri") != d.get("q6_sang_min", {}).get("gia_tri"):
        hong("f1_sang_min phải bằng q6_sang_min")
    for ma, mc in (("a1_dung_yen_s","C"),("a2_chan_truot_stud","B"),("a2_chan_lo_lung_stud","C"),("a3_buoc_goc_do","C"),("a4_goi_nguoc_do","C"),("f1_sang_min","C"),("a5_bam_tay_stud","B"),("a6_lech_moc_s","B"),("f2_lung_do","B")):
        if d.get(ma, {}).get("muc") != mc:
            hong(f"{ma}: muc phải là {mc}")

if THE.exists():
    b = THE.read_bytes()
    t = b.decode("utf-8")
    if len(b) > 6000 * 3:
        hong(f"thẻ luật {len(b)} byte > 18000")
    if len(t) > 6000:
        hong(f"thẻ luật {len(t)} ký tự > 6000")
    tieu_de = [l for l in t.splitlines() if l.startswith("#") and "vùng sub" in l]
    if not tieu_de:
        hong("thẻ luật thiếu tiêu đề chứa 'vùng sub'")
    for s in ("KM:38", "B8.014"):
        if s not in t:
            hong(f"thẻ luật thiếu chuỗi {s}")
    if "Động tác" not in t:
        hong("thẻ luật thiếu mục Động tác")
    if "khong dung o ban 2" not in t.replace("không dùng ở bản 2", "khong dung o ban 2"):
        hong("thẻ luật thiếu ghi 'không dùng ở bản 2'")
    if "LUAT_K1_V42.md" not in t or not (GOC / "LUAT_K1_V42.md").is_file():
        hong("thẻ luật phải trỏ tới LUAT_K1_V42.md và file đó phải có")
    else:
        k = (GOC / "LUAT_K1_V42.md").read_text(encoding="utf-8")
        for ma in ["K1-00"] + [f"K1-{n}" for n in range(14, 24)]:
            if ma not in k:
                hong(f"LUAT_K1_V42.md thiếu mã {ma}")
    for i in range(1, 15):
        if f"N{i} " not in t and f"N{i}." not in t and f"N{i}:" not in t:
            hong(f"thẻ luật thiếu luật N{i}")

if loi:
    print("HỎNG:")
    for m in loi: print(" -", m)
    sys.exit(1)
print(f"ĐẠT: {len(d)} ngưỡng, thẻ luật {len(t)} ký tự")
