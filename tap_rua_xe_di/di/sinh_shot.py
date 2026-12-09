"""T8 · sinh tap_rua_xe_di/di/shot.luau (K1 phiếu 8 ô) từ:
  - r_bake.json  : vị trí/hướng vai + máy của tập R nướng mỗi 0,1 s (RX_Dien.dat + RX_May.may trong place_phim.rbxl)
  - dope_sheet.json tập R (chỉ đọc): ranh shot, mặt (khoa), lý do máy
  - BANG_DT dưới đây: động tác V3.2_Di chọn lại theo lời (Lua 128 + mixamo42)
Dùng: python -I -X utf8 tap_rua_xe_di/di/sinh_shot.py
"""
import json, pathlib, math

GOC = pathlib.Path(__file__).resolve().parents[2]
DI = GOC / "tap_rua_xe_di" / "di"
R = GOC / "29.11 BAO TEST V3.2 RUA XE MOI"
BAKE = json.loads((DI / "r_bake.json").read_text(encoding="utf8"))
DOPE = json.loads((R / "b6" / "dope_sheet.json").read_text(encoding="utf8"))
DAI = 30.0
TEN = {"Tôi": "Toi", "Nó": "No", "Bạn gái": "BanGai", "Cô Mì": "CoMi"}
M = "mixamo42:"

# Động tác theo shot: {vai: [(id, t_vao tuyệt đối), ...]}. Lời câu ở chú thích.
BANG_DT = {
    # c1 0–4,28 "Tôi đang rửa con siêu xe trước nhà, thì một thằng đeo dây chuyền vàng ... đi ngang qua."
    "1": {"Toi": [("lau_xe", 0)]},
    "2": {"Toi": [("lau_xe", 1.49)], "No": [("walk", 1.49)], "BanGai": [("walk", 1.49)]},
    "3": {"Toi": [("lau_xe", 2.95), ("standing_idle", 3.46)], "No": [("walk", 2.95)], "BanGai": [("walk", 2.95)]},
    "3b": {"Toi": [("looking_around", 3.9)], "No": [("walk", 3.9)], "BanGai": [("walk", 3.9)]},
    # c2 5,10–9,30 "Nó nhìn tôi, nhếch mép, yê, ông chủ mày có biết ông ấy thuê một thằng ngố không?"
    "4": {"Toi": [("standing_idle", 5.1), ("cui_nhin_vai", 5.8)], "No": [("standing_idle", 5.1), ("walk", 5.96)],
          "BanGai": [("standing_idle", 5.1), ("walk", 6.2)]},
    "5": {"Toi": [("standing_idle", 6.7), ("nghieng_dau", 7.6)], "No": [("standing_idle", 6.7), (M + "talking", 7.0), ("chi_tay", 8.3)],
          "BanGai": [("standing_idle", 6.7), ("tay_vao_tui", 7.4)]},
    "6": {"Toi": [("thinking", 9.14)], "No": [(M + "talking_v2", 9.14)], "BanGai": [("standing_idle", 9.14)]},
    # c3 10,10–11,42 "Bạn gái nó cười khúc khích."
    "7": {"Toi": [("standing_idle", 10.1)], "No": [("cuoi_dung", 10.1)], "BanGai": [(M + "bbs_emote_laughing", 10.1)],
          "CoMi": [("standing_idle", 10.1), ("nghieng_dau", 10.9)]},
    # c4 12,14–13,66 "Tôi bảo, yê không biết."
    "8": {"Toi": [(M + "shaking_head_no", 12.14)], "No": [("khoanh_tay", 12.4)],
          "BanGai": [("standing_idle", 12.14)]},
    # c5 14,36–16,68 "Nhưng nếu anh cần rửa xe, em rửa nhanh lắm."
    "9": {"Toi": [(M + "happy_hand_gesture", 14.36)], "No": [("khoanh_tay", 14.36)],
          "BanGai": [("standing_idle", 14.36)]},
    "10": {"Toi": [(M + "happy_hand_gesture", 15.9), ("bung_tay", 16.5)], "No": [("khoanh_tay", 15.9)],
           "BanGai": [("nghieng_dau", 15.9)]},
    # c6 17,56–19,52 "Nó cười sặc sụa, yê xe tao á."
    "11": {"Toi": [("standing_idle", 17.56)], "No": [(M + "bbs_emote_laughing", 17.56)], "BanGai": [("cuoi_dung", 17.56)],
           "CoMi": [("standing_idle", 17.56)]},
    "12": {"Toi": [("standing_idle", 18.7)], "No": [("cuoi_ngua_dung", 18.7), ("chi_nguc", 19.2)], "BanGai": [("che_mieng_cuoi", 18.7)],
           "CoMi": [("thoughtful_head_shake", 19.0)]},
    # c7 20,32–22,74 "Mày rửa cả đời cũng không mua nổi cái bánh xe của tao."
    "13": {"Toi": [("standing_idle", 20.32)], "No": [("walk", 21.0), (M + "angry_point", 21.75)],
           "BanGai": [("standing_idle", 20.32), ("walk", 21.5)]},
    "14": {"Toi": [("standing_idle", 22.36)], "No": [(M + "dismissing_gesture", 22.36)], "BanGai": [("thoughtful_head_shake", 22.36)]},
    "14b": {"Toi": [("thoughtful_head_nod", 22.96)], "No": [(M + "dismissing_gesture", 22.96)], "BanGai": [("thoughtful_head_shake", 22.96)]},
    # c8 23,56–25,40 "Tôi hỏi, lề thế xe anh đâu?"
    "15": {"Toi": [("standing_idle", 23.56), (M + "talking", 23.9), ("nghieng_dau", 24.8)], "No": [("standing_idle", 23.56)],
           "BanGai": [("standing_idle", 23.56)]},
    # c9 26,32–27,46 "Nó chỉ ra đầu ngõ."
    "16": {"Toi": [("standing_idle", 25.6)], "No": [("standing_idle", 25.6), ("chi_tay", 26.0)],
           "BanGai": [("standing_idle", 25.6)]},
    "16b": {"Toi": [("looking_around", 27.06)], "No": [(M + "pointing_forward", 27.06)], "BanGai": [("looking_around", 27.1)],
            "CoMi": [("standing_idle", 27.06)]},
    # c10 27,46–30,66 "Ngõ? Một chiếc xe máy, dán đầy càng Lamborghini."
    "17": {"Toi": [("looking_around", 27.72)], "No": [("looking_around", 27.72)], "BanGai": [("standing_idle", 27.72)],
           "CoMi": [("standing_idle", 27.72)]},
    "19": {"Toi": [("gai_dau", 28.9)], "No": [("standing_idle", 28.46)], "BanGai": [("standing_idle", 28.46)]},
}
PHIEU = {  # hành động chữ (ô 3) theo shot; các ô khác lấy từ dope R
    "1": "Tôi miết bọt trên capo", "2": "Nó và bạn gái đi tới", "3": "Nó đi ngang qua nhà",
    "3b": "Tôi đứng quay lưng nhìn theo", "4": "Nó dừng lại, cười đắc ý", "5": "Nó nói khích, chỉ tay", "6": "Tôi nghe, nghĩ ngợi",
    "7": "Bạn gái cười khúc khích", "8": "Tôi lắc đầu: không biết", "9": "Tôi vui vẻ mời rửa xe",
    "10": "Tôi khoe rửa nhanh", "11": "Nó cười sặc", "12": "Nó chỉ ngực: xe tao á", "13": "Nó bước tới chỉ tay",
    "14": "Nó xua tay khinh, Tôi đứng nghe", "14b": "Nó hất tay khinh, bạn gái lắc đầu", "15": "Tôi hỏi: thế xe anh đâu?", "16": "Nó chỉ ra đầu ngõ",
    "16b": "Cả nhóm nhìn theo", "17": "Tôi và Nó ngó quanh", "19": "Xe máy lộ ra, Tôi gãi đầu, tem LAMBORGHINI",
}

# K4 vòng sửa 1: mặt mạnh hơn (soát: mặt trơn) · máy: tiến về điểm nhìn (khối che / quá xa), nắn nấc tem S19
MAT_SUA = {("4", "No"): [[5.1, "97"], [5.7, "18"]], ("11", "No"): [[17.56, "03"]]}
MAY_TIEN = {}  # vòng 1 thử dời S6 (0,35) + S14 (0,45): soát ra NẶNG (máy vào trong khối, cắt mặt) -> trả về máy V3.2
TEM = [-3032.6, 2.2, -13.5]  # PHIM_B6.TEM.TEM_HONG_*: bake V3.2 nhìn ngược (+x) ở nấc 3


def bake_trong(ds, t0, t1, buoc=0.2):
    out, nxt = [], t0
    for r in ds:
        if r[0] + 1e-6 >= nxt and r[0] <= t1 + 1e-6:
            out.append(r); nxt = r[0] + buoc
    return out


def chan_y(ten):
    ys = sorted(r[2] for r in BAKE["vai"][ten] if r[5])
    return ys[len(ys) // 2] - 3.0


def fnum(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def luau(v):
    if isinstance(v, bool): return "true" if v else "false"
    if isinstance(v, (int, float)): return fnum(float(v))
    if isinstance(v, str): return json.dumps(v, ensure_ascii=False)
    if isinstance(v, list): return "{" + ", ".join(luau(x) for x in v) + "}"
    if isinstance(v, dict):
        return "{ " + ", ".join(f'{k} = {luau(x)}' if k.isidentifier() else f'["{k}"] = {luau(x)}' for k, x in v.items()) + " }"
    raise TypeError(type(v))


shots, ids_dt = [], set()
dope = [s for s in DOPE if s["start"] < DAI]
for i, s in enumerate(dope):
    sid, t0 = s["id"], s["start"]
    t1 = min(s["end"], DAI) if i + 1 < len(dope) else DAI
    vai = {}
    for vn, x in s["vai"].items():
        ten = TEN.get(vn)
        if not ten: continue
        dt = BANG_DT.get(sid, {}).get(ten) or [("standing_idle", t0)]
        for d, _ in dt: ids_dt.add(d)
        # DV.dung: yaw = atan2(-lv.X, -lv.Z) (PrimaryPart = HRP); trải liên tục để nội suy không quay vòng
        duong, truoc = [], None
        for r in bake_trong(BAKE["vai"][ten], t0, t1):
            y = r[4]
            if truoc is not None:
                while y - truoc > math.pi: y -= 2 * math.pi
                while y - truoc < -math.pi: y += 2 * math.pi
            truoc = y
            duong.append([r[0], r[1], r[3], y])
        mat = MAT_SUA.get((sid, ten)) or [[t0 + m["t"], m["khoa"]] for m in x.get("mat", [])]
        moc = sorted({round(t, 2) for _, t in dt if t > t0 + 0.05})
        vai[ten] = {"dt": [[d, t] for d, t in dt], "moc": moc, "duong": duong, "mat": mat}
    may = []
    for r in bake_trong(BAKE["may"], t0, t1, 0.1):
        pos, nhin = list(r[1:4]), list(r[4:7])
        k = MAY_TIEN.get(sid, 0)
        if k: pos = [p + (q - p) * k for p, q in zip(pos, nhin)]
        if sid == "19" and r[0] >= 29.35: nhin = TEM
        may.append({"t": r[0], "pos": pos, "nhin": nhin, "fov": r[7]})
    phieu = {"y_do": s.get("ly_do_may", ""), "cam_xuc": "", "hanh_dong": PHIEU.get(sid, ""), "vat_chung": "xe, xe máy",
             "phia_truc": "giữ trục máy V3.2", "co_canh": s.get("co", "") or "", "anh_sang": s.get("preset", ""), "noi_sau": s.get("cat", "")}
    shots.append({"id": "S" + sid, "t0": t0, "t1": t1, "phieu": phieu, "vai": vai, "may": may})

vi_tri = {}
for ten in ["Toi", "No", "BanGai", "CoMi"]:
    r0 = BAKE["vai"][ten][0]
    vi_tri[ten] = [r0[1], chan_y(ten), r0[3]]

src = ["-- SINH bởi tap_rua_xe_di/di/sinh_shot.py (T8 V3.2_Di). Không sửa tay: sửa BANG_DT rồi sinh lại.",
       "return {", "\tfps = 24, dai_s = 30,",
       "\tvi_tri = " + luau(vi_tri) + ",", "\tshot = {"]
for sh in shots:
    src.append("\t\t" + luau(sh) + ",")
src += ["\t},", "}", ""]
(DI / "shot.luau").write_text("\n".join(src), encoding="utf8")
print(len(shots), "shot;", len(ids_dt), "id động tác:", " ".join(sorted(ids_dt)))
