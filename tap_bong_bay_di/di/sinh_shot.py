"""T14 (thử 5: S=VxT — S01 A/B quãng, S05 Ken/Su chạy; máy bố cục t14/may_bo_cuc.json) · T11 (thử 4: clip tương tác S01,S02,S06,S07,S08; lùi máy S07-08) · trước: T10 v2 (v3/sinh_shot_t10v2.py) · sinh tap_bong_bay_di/di/shot.luau (K1, phiếu 8 ô) cho Bóng bay 30 s (câu 1–8), dựng từ đầu.
Toạ độ: sân trường tâm C = (-9000, 0, 0), mặt sân y = 0; cổng ở x = -8950; dãy lớp ở z = -38.
yaw (DV.dung): mặt nhìn (-sin yaw, 0, -cos yaw): 0 = -Z, pi/2 = -X, -pi/2 = +X, pi = +Z.
Ngoài 4 trường của khuôn, thêm: bong (bóng bay), day (dây dắt), do (đạo cụ) cho tap_bong_bay_di/di/bong.luau.
Dùng: python -I -X utf8 tap_bong_bay_di/di/sinh_shot.py
"""
import json, math, pathlib

DI = pathlib.Path(__file__).resolve().parent
M = "mixamo42:"
PI = math.pi
X0 = -9000.0


def yaw_toi(a, b):
    dx, dz = b[0] - a[0], b[1] - a[1]
    return math.atan2(-dx, -dz)


def di(t0, t1, a, b, n=4):
    y = yaw_toi(a, b)
    return [[t0 + (t1 - t0) * i / n, a[0] + (b[0] - a[0]) * i / n, a[1] + (b[1] - a[1]) * i / n, y] for i in range(n + 1)]


def dung(t0, t1, p, y):
    return [[t0, p[0], p[1], y], [t1, p[0], p[1], y]]


def may(*k):
    return [{"t": t, "pos": list(p), "nhin": list(n), "fov": f} for t, p, n, f in k]


def P(x, z):
    return (X0 + x, z)


def ph(y_do, cam, hd, vat, truc, co, sang, noi):
    return {"y_do": y_do, "cam_xuc": cam, "hanh_dong": hd, "vat_chung": vat, "phia_truc": truc,
            "co_canh": co, "anh_sang": sang, "noi_sau": noi}


SH = []


def shot(id_, t0, t1, phieu, vai, mayk, tt=None):
    d = {"id": id_, "t0": t0, "t1": t1, "phieu": phieu, "vai": vai, "may": mayk}
    if tt: d["tt"] = tt  # clip tương tác hai vai (tools/v32di/tuong_tac.luau)
    SH.append(d)


def v(dt, duong, mat, moc=None):
    return {"dt": [[a, b] for a, b in dt], "moc": moc or sorted({round(b, 2) for _, b in dt[1:]}),
            "duong": duong, "mat": [[a, b] for a, b in mat]}


# ---------- c1 0–3,68 "Ở thị trấn này, mỗi lời hứa mọc thành một quả bóng ..." ----------
shot("S01", 0.0, 4.12,
     ph("mở luật: toàn cảnh sân, người mang bóng", "tò mò", "A đi dạo mang bóng trắng, B khom dưới chùm bóng xám",
        "bóng trắng, bóng xám", "máy cẩu phía nam", "toàn", "nắng sáng", "cắt sang hứa"),
     {"A": v([("walk", 0.0)], di(0, 4.12, P(-16, 8), P(-5, 8)), [(0, "42")]),
      "B": v([("khom_let", 0.0)], di(0, 4.12, P(7.8, 13.0), P(5.2, 10.4)), [(0, "13")]),
      "Ken": v([(M + "talking", 0.0)], dung(0, 4.12, P(17, -14), PI / 2), [(0, "02")]),
      "Su": v([("looking_around", 0.0), ("nghieng_dau", 2.2)], dung(0, 4.12, P(14, -14), -PI / 2), [(0, "42")])},
     may((0, (-9028, 22, 40), (-8999, 3, 4), 50), (4.12, (-9019, 15, 32), (-8999, 4, 6), 50)))

# ---------- c2 4,12–8,11 "Vừa hứa xong, bóng trắng mọc trên vai, rồi dây vòng sang người kia ..." ----------
shot("S02", 4.12, 6.15,
     ph("bắt tay = hứa, bóng mọc", "hớn hở", "A bắt tay B, bóng trắng mọc trên vai A", "bóng trắng",
        "trục A-B, máy chéo phải", "cận đôi", "nắng sáng", "dây vòng sang B"),
     {"A": v([("standing_idle", 4.12)], dung(4.12, 6.15, P(-2.2, 4), -PI / 2), [(4.12, "02")]),
      "B": v([("standing_idle", 4.12)], dung(4.12, 6.15, P(0.6, 4), PI / 2), [(4.12, "42")])},
     may((4.12, (-9000.9, 3.9, 16), (-9000.9, 3.6, 5.5), 50), (6.15, (-9000.9, 4.2, 16.4), (-9000.9, 5.4, 5.5), 54)),
     tt=[{"loai": "bat_tay", "a": "A", "b": "B", "tu": 4.12, "den": 6.15}])
shot("S03", 6.15, 8.3,
     ph("dây dắt như dắt chó", "buồn cười", "A đi, B bị dây kéo theo sau", "dây bóng",
        "giữ trục, máy lia theo", "trung toàn", "nắng sáng", "cắt sang Ken"),
     {"A": v([("walk", 6.15)], di(6.15, 8.3, P(-3, 4), P(-11, 6.5)), [(6.15, "02")]),
      "B": v([("standing_idle", 6.15), ("walk", 6.45)], di(6.15, 8.3, P(2, 4), P(-6, 5.5)), [(6.15, "17")])},
     may((6.15, (-9002, 5, 18), (-9002, 3.6, 5), 50), (8.3, (-9007, 5, 18.5), (-9007, 3.6, 5.5), 50)))

# ---------- c3 8,47–12,35 "Sáng nay Ken hứa trả bút cho Su ... Su bị Ken dắt đi khắp sân." ----------
shot("S04", 8.3, 10.45,
     ph("Ken hứa trả bút", "hăng hái", "Ken cầm bút nói với Su, bóng trắng mọc trên vai Ken", "bút, bóng trắng",
        "trục Ken-Su, máy phía nam", "trung đôi", "nắng sáng", "Ken kéo Su đi"),
     {"Ken": v([(M + "talking", 8.3)], dung(8.3, 10.45, P(13, -10), -PI * 2 / 3), [(8.3, "02")]),
      "Su": v([("khoanh_tay", 8.3), ("nghieng_dau", 9.0), ("khoanh_tay", 9.8)], dung(8.3, 10.45, P(17, -10), PI * 2 / 3), [(8.3, "19")])},
     may((8.3, (-8985, 4.4, 1.5), (-8985, 4.8, -10), 52), (10.45, (-8985, 4.6, 0.8), (-8985, 5.4, -10), 52)))
shot("S05", 10.45, 12.7,
     ph("Su bị dắt khắp sân", "bực", "Ken chạy, Su bị dây kéo chạy theo", "dây bóng",
        "giữ trục, máy cao", "toàn", "nắng sáng", "cắt sang trả lời hứa"),
     {"Ken": v([("chay", 10.45)], di(10.45, 12.7, P(13, -10), P(1, -4)), [(10.45, "02")]),
      "Su": v([("chay", 10.45)], di(10.45, 12.7, P(17, -10), P(4, -5.5)), [(10.45, "17")])},
     may((10.45, (-8988, 4.0, 2), (-8987, 3.0, -8), 50), (12.7, (-8995, 4.0, 3.5), (-8996, 3.0, -5), 50)))

# ---------- c4 12,70–15,61 "Khi làm xong lời hứa, dây kêu tách, và quả bóng bay vút lên trời." ----------
shot("S06", 12.7, 15.7,
     ph("trả lời hứa: tách, bóng bay", "nhẹ nhõm", "A trao sách cho B, dây đứt, bóng bay vút lên", "sách, bóng trắng",
        "trục A-B, máy phía nam, ngửa theo bóng", "trung rồi ngửa", "nắng sáng", "cắt sang quá hạn"),
     {"A": v([(M + "talking", 12.7), ("standing_idle", 12.9), (M + "clapping", 14.0)], dung(12.7, 15.7, P(-11.4, -14), -PI / 2),
             [(12.7, "42"), (14.0, "03")]),
      "B": v([("standing_idle", 12.7), (M + "agreeing", 14.0)], dung(12.7, 15.7, P(-8.6, -14), PI / 2),
             [(12.7, "42")])},
     may((12.7, (-9009.6, 3.9, -2.2), (-9009.6, 3.3, -12.6), 50), (14.0, (-9009.6, 3.9, -2.2), (-9009.6, 4.0, -12.6), 50),
         (15.7, (-9009.6, 3.2, -3), (-9009.6, 15, -12.6), 58)),
     tt=[{"loai": "trao", "a": "A", "b": "B", "tu": 12.9, "den": 14.2, "ra": True}])

# ---------- c5 15,96–19,44 "Nếu quá hạn mà chưa làm, bóng hoá xám, nặng như bao cát ..." ----------
shot("S07", 15.7, 19.6,
     ph("quá hạn: bóng hoá xám, ghì người", "nặng nề", "bóng trên vai B hoá xám, tụt xuống, B khom người", "bóng hoá xám",
        "máy phía nam, đẩy vào", "trung", "nắng sáng", "B kéo dây"),
     {"B": v([("nghieng_dau", 15.7), ("looking_around", 16.0), ("khom_dung", 16.6)], dung(15.7, 19.6, P(5, 12), PI),
             [(15.7, "42"), (16.3, "06"), (17.6, "13")])},
     may((15.7, (-8987.5, 4.4, 20.5), (-8995, 3.8, 11.5), 50), (19.6, (-8988.2, 4.2, 19.8), (-8995, 3.6, 11.5), 50)))

# ---------- c6 19,84–22,22 "Dây không cắt, không tháo được, còn bóng mới thì nhẹ tênh." ----------
shot("S08", 19.6, 21.0,
     ph("dây không tháo được", "bất lực", "B ra sức kéo dây, dây không rời", "dây bóng xám",
        "máy chéo trái gần", "cận trung", "nắng sáng", "đối lại bóng mới"),
     {"B": v([("keo_day_2tay", 19.6)], dung(19.6, 21.0, P(5, 12), PI), [(19.6, "13")])},
     may((19.6, (-8990, 5.0, 19.8), (-8995.8, 4.6, 11), 55), (21.0, (-8990.3, 5.0, 19.4), (-8995.8, 4.8, 11), 55)))
shot("S09", 21.0, 22.4,
     ph("bóng mới nhẹ tênh", "vui", "A vẫy tay, bóng trắng mới nảy cao nhẹ tênh", "bóng trắng mới",
        "máy thấp hất lên", "trung, góc thấp", "nắng sáng", "về Ken quên"),
     {"A": v([("the_tay", 21.0)], dung(21.0, 22.4, P(0, 8), PI), [(21.0, "42")])},
     may((21.0, (-9000, 3.2, 18.5), (-9000, 4.6, 8), 56), (22.4, (-9000, 3.2, 18), (-9000, 5.4, 8), 56)))

# ---------- c7 22,58–26,06 "Hết giờ ra chơi Ken quên trả, nên quả bóng hoá xám, Ken đi khom như ông cụ." ----------
shot("S10", 22.4, 24.2,
     ph("Ken quên: bóng hoá xám", "chột dạ", "bóng của Ken hoá xám, Ken gãi đầu", "bóng hoá xám",
        "trục Ken-Su, máy phía nam", "trung đôi", "nắng sáng", "Ken đi khom"),
     {"Ken": v([("looking_around", 22.4), ("gai_dau", 23.2)], dung(22.4, 24.2, P(1, -4), PI * 0.85), [(22.4, "02"), (23.1, "09")]),
      "Su": v([("khoanh_tay", 22.4)], dung(22.4, 24.2, P(4, -5.5), PI * 0.7), [(22.4, "19")])},
     may((22.4, (-8998.6, 4.4, 5.5), (-8998.4, 4.6, -4.5), 50), (24.2, (-8998.8, 4.6, 4.6), (-8998.8, 5.0, -4.2), 50)))
shot("S11", 24.2, 26.4,
     ph("Ken đi khom như ông cụ", "khổ sở", "Ken lết khom dưới bóng xám, Su bị kéo chậm theo", "bóng xám, dây",
        "máy phía tây", "trung toàn", "nắng sáng", "cắt sang bảo vệ"),
     {"Ken": v([(M + "sneaking_forward", 24.2)], di(24.2, 26.4, P(1, -4), P(-3, 1)), [(24.2, "21")]),
      "Su": v([("walk", 24.4)], di(24.2, 26.4, P(4, -5.5), P(0.5, -1)), [(24.2, "17")])},
     may((24.2, (-9008, 3.8, 10), (-9000, 3.4, -2.5), 50), (26.4, (-9008.5, 3.8, 10.5), (-9001, 3.4, -1), 50)))

# ---------- c8 26,40–29,11 "Chú bảo vệ hứa suông 12 lời, lết từng bước từ cổng vào sân." ----------
shot("S12", 26.4, 30.0,
     ph("12 lời suông: lết từ cổng", "nặng nề, hài", "chú bảo vệ lết từng bước qua cổng dưới 12 quả xám", "12 bóng xám, cổng",
        "máy trong sân nhìn ra cổng", "toàn rồi trung", "nắng sáng", "hết đoạn"),
     {"BaoVe": v([(M + "sneaking_forward", 26.4)], di(26.4, 30.0, (-8949, 0.5), (-8956, 1.2)), [(26.4, "21")])},
     may((26.4, (-8970, 4.5, 8), (-8950, 6.5, 0), 55), (30.0, (-8971, 3.6, 9.5), (-8955, 5.6, 0.8), 58)))

# ---------- bóng, dây, đạo cụ ----------
# bong: {vai, tu, den, ben="P"(trắng, vai phải)|"T"(xám, vai trái), xam_tu?, bay?, nhe?, so?}
BONG = [
    {"vai": "A", "tu": 0.0, "den": 4.12, "ben": "P"},
    {"vai": "B", "tu": 0.0, "den": 4.12, "ben": "T", "xam_tu": -9, "so": 3},
    {"vai": "A", "tu": 4.5, "den": 8.3, "ben": "P", "moc": True},
    {"vai": "A", "tu": 12.7, "den": 15.7, "ben": "P", "bay": 13.9},
    {"vai": "B", "tu": 15.7, "den": 21.0, "ben": "P", "xam_tu": 16.3, "keo": [19.6, 21.0], "cao_xam": 4.4},
    {"vai": "A", "tu": 21.0, "den": 22.4, "ben": "P", "nhe": True, "moc": True},
    {"vai": "Ken", "tu": 9.4, "den": 30.0, "ben": "P", "moc": True, "xam_tu": 22.9},
    {"vai": "BaoVe", "tu": 26.4, "den": 30.0, "ben": "T", "xam_tu": -9, "so": 12},
]
# day: dây dắt từ bóng (chỉ số trong BONG) sang người kia
DAY = [
    {"bong": 3, "toi": "B", "tu": 5.6, "den": 8.3},
    {"bong": 4, "toi": "B", "tu": 12.7, "den": 12.9},
    {"bong": 7, "toi": "Su", "tu": 10.0, "den": 30.0},
]
DO = [
    {"ten": "but", "vai": "Ken", "tu": 8.3, "den": 30.0, "loai": "but"},
    {"ten": "sach", "vai": "A", "tu": 12.7, "den": 13.9, "loai": "sach", "trao": ["B", 12.9]},
    {"ten": "sach", "vai": "B", "tu": 13.9, "den": 15.7, "loai": "sach"},
]

VAI = {  # dựng ở dung.luau: dang (rbxm), màu áo, quần, da, tóc, tuổi mặt, phụ kiện đầu
    "A": {"dang": "chuan", "ao": "6f8f72", "quan": "5b5f66", "da": "e3b48c", "toc": "33302c", "tuoi": "trung-nien", "dau": "toc_ngan"},
    "B": {"dang": "chuan", "ao": "c9a227", "quan": "3d3d46", "da": "c98f65", "toc": "1c1c1c", "tuoi": "trung-nien", "dau": "toc_ngan"},
    "Ken": {"dang": "hoc_sinh", "ao": "f2a33a", "quan": "3b4a6b", "da": "d9a67a", "toc": "3a2518", "tuoi": "nguoi-tre", "dau": "toc_ngan"},
    "Su": {"dang": "hoc_sinh", "ao": "d6457a", "quan": "2f3b5a", "da": "e8b890", "toc": "1c1c1c", "tuoi": "nguoi-tre", "dau": "duoi_ngua"},
    "BaoVe": {"dang": "chuan", "ao": "2f4f7f", "quan": "2b2f38", "da": "c98f65", "toc": "1c1c1c", "tuoi": "trung-nien", "dau": "mu_bao_ve"},
}


def fnum(x):
    return f"{x:.3f}".rstrip("0").rstrip(".")


def luau(x):
    if isinstance(x, bool): return "true" if x else "false"
    if isinstance(x, (int, float)): return fnum(float(x))
    if isinstance(x, str): return json.dumps(x, ensure_ascii=False)
    if isinstance(x, (list, tuple)): return "{" + ", ".join(luau(i) for i in x) + "}"
    if isinstance(x, dict):
        return "{ " + ", ".join(f"{k} = {luau(i)}" if k.isidentifier() else f'["{k}"] = {luau(i)}' for k, i in x.items()) + " }"
    raise TypeError(type(x))


vi_tri = {}
# T14 (thử 5): máy đã chỉnh theo bố cục 9:16 (tools/v32di/do_khung.luau DK.sua_may: mặt 1/3 trên, cỡ đầu theo cỡ cảnh,
# chừa khoảng phía mặt nhìn, FOV ≤ 62° thì lùi máy). Số tay ở trên là bản gốc; bỏ file này thì về máy gốc.
_MB = DI / "t14" / "may_bo_cuc.json"
if _MB.exists():
    _mb = json.loads(_MB.read_text(encoding="utf8"))
    for s in SH:
        if s["id"] in _mb and len(_mb[s["id"]]) == len(s["may"]):
            s["may"] = [{"t": k["t"], "pos": k["pos"], "nhin": k["nhin"], "fov": k["fov"]} for k in _mb[s["id"]]]
for s in SH:
    for ten, x in s["vai"].items():
        if ten not in vi_tri:
            vi_tri[ten] = [x["duong"][0][1], 0, x["duong"][0][2]]

src = ["-- SINH bởi tap_bong_bay_di/di/sinh_shot.py (T11 V3.2_Di). Không sửa tay: sửa rồi sinh lại.",
       "return {", "\tfps = 24, dai_s = 30,",
       "\tvi_tri = " + luau(vi_tri) + ",",
       "\tvai_dung = " + luau(VAI) + ",",
       "\tbong = " + luau(BONG) + ",",
       "\tday = " + luau(DAY) + ",",
       "\tdo_cu = " + luau(DO) + ",",
       "\tshot = {"]
for s in SH:
    src.append("\t\t" + luau(s) + ",")
src += ["\t},", "}", ""]
(DI / "shot.luau").write_text("\n".join(src), encoding="utf8")
ids = sorted({d for s in SH for x in s["vai"].values() for d, _ in x["dt"]})
print(len(SH), "shot;", len(ids), "id:", " ".join(ids))
