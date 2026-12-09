"""V3.2_Di T23.2 · phép thử kiem_k1 (luật cấu trúc). Chạy: python -I -X utf8 tools/v32di/thu/thu_kiem_k1.py
Thoát 0 khi đạt, 1 khi có ca hỏng."""
import copy, pathlib, sys

GOC = pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0, str(GOC / "tools" / "v32di"))
loi = []


def ca(ten):
    def dec(f):
        try:
            f()
            print("DAT  ", ten)
        except Exception as e:  # noqa
            loi.append(ten)
            print("HONG ", ten, "->", type(e).__name__, str(e)[:300])
        return f
    return dec


import kiem_k1 as K  # noqa: E402

NG = {"k1_dung_sai": 0.05}
O = ["y_do", "cam_xuc", "hanh_dong", "vat_chung", "phia_truc", "co_canh", "anh_sang", "noi_sau"]


def tot():
    return {"vai_dung": {"A": {}, "B": {}}, "shot": [
        {"id": "S01", "t0": 0, "t1": 4.0, "phieu": {o: "x" for o in O},
         "vai": {"A": {"dt": [["walk", 0], ["idle", 2.0]]}}},
        {"id": "S02", "t0": 4.0, "t1": 8.0, "phieu": {o: "x" for o in O},
         "vai": {"A": {"dt": [["walk", 3.97]]}, "B": {"dt": [["idle", 4.0]]}}},
    ]}


def ma(b):
    return [(l["ma"], l["shot"]) for l in K.kiem_cau_truc(b, NG)]


@ca("bang_tot")
def _():
    assert K.kiem_cau_truc(tot(), NG) == []


@ca("k1_01")
def _():
    assert ("K1-01", "") in ma({"shot": []}) and ("K1-01", "") in ma({"vai_dung": {}})


@ca("k1_02")
def _():
    b = tot(); b["shot"][1]["id"] = "S01"
    assert ("K1-02", "S01") in ma(b)


@ca("k1_03")
def _():
    b = tot(); b["shot"][0]["t1"] = 0
    assert ("K1-03", "S01") in ma(b)


@ca("k1_04")
def _():
    b = tot(); b["shot"][0]["phieu"]["noi_sau"] = "  "
    del b["shot"][1]["phieu"]["anh_sang"]
    r = K.kiem_cau_truc(b, NG)
    assert any(l["ma"] == "K1-04" and l["shot"] == "S01" and "noi_sau" in l["mo_ta"] for l in r)
    assert any(l["ma"] == "K1-04" and l["shot"] == "S02" and "anh_sang" in l["mo_ta"] for l in r)


@ca("k1_05")
def _():
    b = tot(); b["shot"][0]["vai"]["Z"] = {"dt": []}
    assert ("K1-05", "S01") in ma(b)
    del b["vai_dung"]
    assert not [x for x in ma(b) if x[0] == "K1-05"]


@ca("k1_06")
def _():
    b = tot(); b["shot"][0]["vai"]["A"]["dt"].append(["run", 4.5])
    assert ("K1-06", "S01") in ma(b)
    b = tot(); b["shot"][1]["vai"]["A"]["dt"] = [["walk", 3.9]]
    assert ("K1-06", "S02") in ma(b)


@ca("muc_chan_mo_ta")
def _():
    b = tot(); b["shot"][0]["t1"] = 0
    for l in K.kiem_cau_truc(b, NG):
        assert l["muc"] == "CHAN" and set(l) == {"ma", "muc", "shot", "mo_ta"} and l["mo_ta"]


@ca("ng_mac_dinh_tu_file")
def _():
    assert K.kiem_cau_truc(tot()) == []


@ca("sai_kieu")
def _():
    for b in (["x"], {"shot": {"a": 1}}, {"shot": "x"}):
        assert [l["ma"] for l in K.kiem_cau_truc(b, NG)] == ["K1-01"], b
    for sh in (None, "x"):
        r = K.kiem_cau_truc({"shot": [sh]}, NG)
        assert r and r[0]["ma"] == "K1-04" and r[0]["shot"] == "" and "shot thứ 1 sai kiểu" in r[0]["mo_ta"]
    b = tot(); b["shot"][0]["phieu"] = ["a"]
    assert ("K1-04", "S01") in ma(b)
    b = tot(); b["shot"][0]["vai"] = ["A"]
    assert ("K1-05", "S01") in ma(b)
    b = tot(); b["shot"][0]["vai"]["A"]["dt"] = [5]
    assert ("K1-06", "S01") in ma(b)
    b = tot(); b["shot"][0]["vai"]["A"]["dt"] = [["walk"]]
    assert ("K1-06", "S01") in ma(b)
    b = tot(); b["shot"][0]["vai"]["A"]["dt"] = 7
    assert ("K1-06", "S01") in ma(b)


@ca("id_rong_khong_k1_02")
def _():
    b = tot(); b["shot"][0]["id"] = ""; b["shot"][1]["id"] = ""
    assert not [l for l in K.kiem_cau_truc(b, NG) if l["ma"] == "K1-02"]


@ca("id_va_vai_dung_sai_kieu")
def _():
    for bad in (["x"], {"a": 1}, 5):
        b = tot(); b["shot"][0]["id"] = bad
        r = K.kiem_cau_truc(b, NG)
        assert any(l["ma"] == "K1-04" and l["shot"] == "" and "id shot thứ 1 sai kiểu" in l["mo_ta"] for l in r), bad
    b = tot(); b["vai_dung"] = 5; b["shot"][0]["vai"]["Z"] = {"dt": []}
    r = K.kiem_cau_truc(b, NG)
    assert [(l["ma"], l["shot"]) for l in r] == [("K1-05", "")], r


# ---- T23.3: nhịp theo cau.json + sinh_khung + CLI ----
import json, os, shutil, subprocess, tempfile  # noqa: E402
import doc_luau  # noqa: E402

NG3 = {"k1_dung_sai": 0.05, "k1_giay_moi_shot": 1.7, "k1_shot_min": 0.6, "k1_shot_max": 3.5, "k1_shot_dau_max": 1.5}
TAP = GOC / "tap_bong_bay_di"
CAU_BB = json.load(open(TAP / "di" / "cau.json", encoding="utf-8"))
BANG_BB = doc_luau.doc_file(str(TAP / "di" / "shot.luau"))


def nhip(b, cau=None, dai=30):
    return K.kiem_nhip(b, CAU_BB if cau is None else cau, dai, NG3)


def dem(r, m):
    return len([l for l in r if l["ma"] == m])


@ca("nhip_bong_bay_that")
def _():
    r = nhip(BANG_BB)
    assert not [l for l in r if l["muc"] == "CHAN"], r
    assert dem(r, "K1-11") == 5 and sorted(l["cau"] for l in r if l["ma"] == "K1-11") == [1, 3, 5, 7, 8], r
    assert sorted(l["shot"] for l in r if l["ma"] == "K1-12") == ["S01", "S07", "S12"], r
    assert dem(r, "K1-13") == 1 and len(r) == 9, r


@ca("nhip_ho_k1_07")
def _():
    b = copy.deepcopy(BANG_BB)
    b["shot"][0]["t1"] -= 0.3
    r = nhip(b)
    assert any(l["ma"] == "K1-07" and l["muc"] == "CHAN" and l["shot"] == b["shot"][1]["id"] for l in r), r


@ca("nhip_chong_k1_07")
def _():
    b = copy.deepcopy(BANG_BB)
    b["shot"][0]["t1"] += 0.3
    assert dem(nhip(b), "K1-07") == 1


@ca("nhip_k1_08")
def _():
    b = copy.deepcopy(BANG_BB)
    b["shot"][-1]["t1"] -= 1
    assert dem(nhip(b), "K1-08") == 1
    b = copy.deepcopy(BANG_BB)
    b["shot"][0]["t0"] = 0.5
    assert dem(nhip(b), "K1-08") == 1


@ca("nhip_k1_09")
def _():
    # 1 shot duy nhất phủ 0..30: các câu sau không có shot nào
    b = {"shot": [{"id": "S01", "t0": 0, "t1": 30}]}
    r = nhip(b)
    assert dem(r, "K1-09") == 7 and all(l["muc"] == "CHAN" for l in r if l["ma"] == "K1-09"), r


@ca("nhip_k1_10")
def _():
    for c in ([], None, "x", [1, "a"], [{"cau": 1}], [{"cau": 1, "t0": "a", "t1": 2}]):
        r = K.kiem_nhip(BANG_BB, c, 30, NG3)
        assert [l["ma"] for l in r] == ["K1-10"] and r[0]["muc"] == "CHAN", (c, r)


@ca("nhip_du_lieu_la_khong_vang")
def _():
    for b in (None, 5, [], {}, {"shot": 5}, {"shot": [None, 3, "x"]}, {"shot": [{"id": 1, "t0": "a", "t1": None}]}):
        K.kiem_nhip(b, CAU_BB, 30, NG3)
    K.kiem_nhip(BANG_BB, CAU_BB, "x", NG3)
    K.kiem_nhip(BANG_BB, CAU_BB, 30, {})


@ca("nhip_k1_12_k1_13_rieng")
def _():
    b = {"shot": [{"id": "S01", "t0": 0, "t1": 0.5}, {"id": "S02", "t0": 0.5, "t1": 4.5}]}
    r = K.kiem_nhip(b, [{"cau": 1, "t0": 0, "t1": 3}], 4.5, NG3)
    assert dem(r, "K1-12") == 2 and dem(r, "K1-13") == 0, r
    b = {"shot": [{"id": "S01", "t0": 0, "t1": 1.6}, {"id": "S02", "t0": 1.6, "t1": 3.2}]}
    r = K.kiem_nhip(b, [{"cau": 1, "t0": 0, "t1": 3}], 3.2, NG3)
    assert [(l["ma"], l["shot"]) for l in r] == [("K1-13", "S01")], r


@ca("sinh_khung_bong_bay")
def _():
    van = K.sinh_khung(CAU_BB, 30, NG3)
    assert van.lstrip().startswith("--[[") and "khuôn shot" in van
    b = doc_luau.doc_bang(van)
    assert len(b["shot"]) == 21 and b["shot"][0]["id"] == "S01" and b["shot"][-1]["id"] == "S21"
    assert all(len(s["phieu"]) == 8 and not s["vai"] and not s["may"] for s in b["shot"])
    r = K.kiem_nhip(b, CAU_BB, 30, NG3)
    assert not [l for l in r if l["muc"] == "CHAN"] and dem(r, "K1-11") == 0, r
    assert not [l for l in K.kiem_cau_truc(b, NG3) if l["ma"] != "K1-04"]  # K1-04 = phiếu rỗng, đúng ý khung


@ca("cau_dau_t0_lech_khung_sinh_ra_khong_chan")
def _():
    cau = [{"cau": 1, "t0": 0.4, "t1": 1.5}, {"cau": 2, "t0": 2, "t1": 5}]
    b = doc_luau.doc_bang(K.sinh_khung(cau, 6, NG3))
    r = K.kiem_nhip(b, cau, 6, NG3)
    assert not [l for l in r if l["muc"] == "CHAN"], r


@ca("cau_dau_van_bat_shot_dau_k1_09_cau_sau_khong")
def _():
    cau = [{"cau": 1, "t0": 0.4, "t1": 1.5}, {"cau": 2, "t0": 2, "t1": 5}]
    b = {"shot": [{"id": "S01", "t0": 0, "t1": 6}]}
    r = K.kiem_nhip(b, cau, 6, NG3)
    assert [l.get("cau") for l in r if l["ma"] == "K1-09"] == [2], r


@ca("sinh_khung_dai_s_nho_hon_cau_cuoi")
def _():
    cau = [{"cau": 1, "t0": 0, "t1": 2}, {"cau": 2, "t0": 5, "t1": 7}]
    for dai in (5, 4, 0):
        try:
            K.sinh_khung(cau, dai, NG3)
        except ValueError as e:
            assert "dai_s" in str(e), e
        else:
            raise AssertionError("không ném ValueError với dai_s=%s" % dai)
    K.sinh_khung(cau, 8, NG3)


@ca("shot_thieu_id_hoac_id_rong_k1_04")
def _():
    for sid in (None, ""):
        b = tot(); b["shot"][1].pop("id")
        if sid is not None:
            b["shot"][1]["id"] = sid
        r = K.kiem_cau_truc(b, NG)
        assert any(l["ma"] == "K1-04" and l["muc"] == "CHAN" and "thiếu id shot thứ 2" in l["mo_ta"] for l in r), (sid, r)
    for bad in (0, [], {}, False):
        b = tot(); b["shot"][0]["id"] = bad
        assert any(l["ma"] == "K1-04" and "id shot thứ 1" in l["mo_ta"] for l in K.kiem_cau_truc(b, NG)), bad


@ca("dai_s_khong_vang_khi_shot_hay_cau_sai_dang")
def _():
    d = tempfile.mkdtemp()
    try:
        assert K._dai_s(d, 5, 5) == 0.0
        assert K._dai_s(d, "x", [1, None]) == 0.0
        assert K._dai_s(d, [3, {"t1": 2}], None) == 2.0
    finally:
        shutil.rmtree(d, ignore_errors=True)


def chay_cli(thu_muc):
    p = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "tools" / "v32di" / "kiem_k1.py"), str(thu_muc)],
                       capture_output=True, text=True, encoding="utf-8")
    return p


def chep_tap():
    d = pathlib.Path(tempfile.mkdtemp())
    t = d / "tap"
    shutil.copytree(TAP, t, ignore=shutil.ignore_patterns("*.mp3", "*.mp4", "*.wav"))
    return d, t


@ca("cli_bong_bay")
def _():
    d, t = chep_tap()
    try:
        p = chay_cli(t)
        assert p.returncode == 0, p.stdout + p.stderr
        assert p.stdout.count("BÁO") == 9 and "CHẶN" not in p.stdout, p.stdout
        j = json.load(open(t / "di" / "k1_kiem.json", encoding="utf-8"))
        assert j["dat"] is True and len(j["loi"]) == 9
    finally:
        shutil.rmtree(d, ignore_errors=True)


@ca("cli_thieu_cau_json")
def _():
    d, t = chep_tap()
    try:
        os.remove(t / "di" / "cau.json")
        p = chay_cli(t)
        assert p.returncode == 1 and "K1-10" in p.stdout and "Traceback" not in p.stderr, p.stdout + p.stderr
        j = json.load(open(t / "di" / "k1_kiem.json", encoding="utf-8"))
        assert j["dat"] is False and any(l["ma"] == "K1-10" for l in j["loi"])
        open(t / "di" / "cau.json", "w").write("{hong")
        p = chay_cli(t)
        assert p.returncode == 1 and "K1-10" in p.stdout and "Traceback" not in p.stderr
        open(t / "di" / "cau.json", "w").write("[]")
        p = chay_cli(t)
        assert p.returncode == 1 and "K1-10" in p.stdout
    finally:
        shutil.rmtree(d, ignore_errors=True)


@ca("cli_shot_luau_hong")
def _():
    d, t = chep_tap()
    try:
        open(t / "di" / "shot.luau", "w", encoding="utf-8").write("return { shot = {")
        p = chay_cli(t)
        assert p.returncode == 1 and "K1-01" in p.stdout and "Traceback" not in p.stderr, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)


def _k1_cu_dat(t):
    json.dump({"dat": True, "loi": []}, open(t / "di" / "k1_kiem.json", "w", encoding="utf-8"))


def _k1_hong(t, p):
    assert p.returncode == 1 and "Traceback" not in p.stderr, p.stdout + p.stderr
    j = json.load(open(t / "di" / "k1_kiem.json", encoding="utf-8"))
    assert j["dat"] is False, j


@ca("cli_dau_vao_sai_dang_khong_traceback")
def _():
    d, t = chep_tap()
    try:
        goc = open(t / "di" / "shot.luau", "rb").read()
        for noi_dung in (b"return { shot = 5 }", b"return { shot = { [{}] = 1 } }", b"return { [{}] = 1 }"):
            _k1_cu_dat(t)
            open(t / "di" / "shot.luau", "wb").write(noi_dung)
            p = chay_cli(t)
            _k1_hong(t, p)
            assert "K1-01" in p.stdout, (noi_dung, p.stdout)
        open(t / "di" / "shot.luau", "wb").write(goc)
        for cau in ("5", '"x"', "[5]", '{"a": 1}'):
            _k1_cu_dat(t)
            open(t / "di" / "cau.json", "w").write(cau)
            p = chay_cli(t)
            _k1_hong(t, p)
            assert "K1-10" in p.stdout, (cau, p.stdout)
    finally:
        shutil.rmtree(d, ignore_errors=True)


@ca("cli_shot_thieu_id")
def _():
    d, t = chep_tap()
    try:
        open(t / "di" / "shot.luau", "w", encoding="utf-8").write(
            'return { shot = { { t0 = 0, t1 = 30, phieu = {}, vai = {} } } }')
        p = chay_cli(t)
        assert p.returncode == 1 and "K1-04" in p.stdout and "thiếu id shot thứ 1" in p.stdout and "Traceback" not in p.stderr, p.stdout + p.stderr
    finally:
        shutil.rmtree(d, ignore_errors=True)


# ---------------- T24.2: luật mã K1-14..18, K1-20 ----------------
KHO = {"may": {"dolly_in": {}, "front-medium": {}}, "can_vai": {"front-medium"},
       "khoi": {"tre_em": {}, "hoc_sinh": {}, "chuan": {}, "nguoi_gia": {}},
       "vfx": {"p1.may_mua": {}, "h1.mat_troi": {}, "z9.chua_noi": {}, "p3.khung_x": {"neo": "khung"}}, "vfx_du": {"p1.may_mua": {}, "h1.chua_duyet": {}}}


def tm():
    b = tot()
    b["vai_dung"] = {"A": {"dang": "chuan"}, "B": {"dang": "hoc_sinh"}}
    return b


def mm(b):
    return [(l["ma"], l["muc"], l["shot"]) for l in K.kiem_ma(b, KHO, NG)]


@ca("ma_sach_khong_loi")
def _():
    b = tm()
    b["shot"][0]["may_mau"] = {"id": "dolly_in", "p": {"tg": 1.5}}
    b["shot"][0]["vai"]["A"]["duong"] = [[0, 0, 0, 0]]  # I2: sinh_may cần vai có duong để đặt máy mặc định
    b["shot"][0]["vfx"] = [{"ma": "p1.may_mua", "vai": "A", "tu": 0.5, "den": 3.0}]
    b["shot"][1]["may_mau"] = {"id": "front-medium", "vai": "A"}
    b["shot"][1]["vai"]["A"]["duong"] = [[4, 0, 0, 0]]
    b["shot"][1]["may"] = []
    assert mm(b) == [], mm(b)
    assert mm(tot()) == []  # shot cũ, không ô mới, không dang


@ca("k1_14_id_la")
def _():
    b = tm(); b["shot"][0]["may_mau"] = {"id": "khong_co"}
    assert mm(b) == [("K1-14", "CHAN", "S01")], mm(b)
    b["shot"][0]["may_mau"] = 5
    assert mm(b) == [("K1-14", "CHAN", "S01")], mm(b)


@ca("k1_15_can_vai")
def _():
    b = tm(); b["shot"][0]["may_mau"] = {"id": "front-medium"}
    assert mm(b) == [("K1-15", "CHAN", "S01")], mm(b)
    b["shot"][0]["may_mau"] = {"id": "front-medium", "vai": "Z"}
    assert mm(b) == [("K1-15", "CHAN", "S01")], mm(b)
    b["shot"][0]["may_mau"] = {"id": "front-medium", "vai": "A"}
    b["shot"][0]["vai"]["A"]["duong"] = [[0, 0, 0, 0]]
    assert mm(b) == [], mm(b)


@ca("k1_16_vfx_ma")
def _():
    b = tm(); b["shot"][0]["vfx"] = [{"ma": "h1.chua_duyet", "vai": "A", "tu": 0, "den": 1}]
    r = K.kiem_ma(b, KHO, NG)
    assert [(l["ma"], l["muc"]) for l in r] == [("K1-16", "CHAN")] and "chưa duyệt" in r[0]["mo_ta"], r
    b["shot"][0]["vfx"] = [{"ma": "zzz", "vai": "A", "tu": 0, "den": 1}]
    r = K.kiem_ma(b, KHO, NG)
    assert [l["ma"] for l in r] == ["K1-16"] and "chưa duyệt" not in r[0]["mo_ta"], r
    b["shot"][0]["vfx"] = "x"
    assert [l["ma"] for l in K.kiem_ma(b, KHO, NG)] == ["K1-16"]
    b["shot"][0]["vfx"] = [{"ma": "p1.may_mua", "vai": "A", "tu": 0, "den": 1}]
    assert mm(b) == []


@ca("k1_17_vfx_ngoai_gio")
def _():
    b = tm(); b["shot"][0]["vfx"] = [{"ma": "p1.may_mua", "vai": "A", "tu": 3.0, "den": 4.2}]
    assert mm(b) == [("K1-17", "BAO", "S01")], mm(b)
    b["shot"][0]["vfx"] = [{"ma": "p1.may_mua", "vai": "A", "tu": -0.04, "den": 4.04}]  # trong dung sai
    assert mm(b) == [], mm(b)
    b["shot"][0]["vfx"] = [{"ma": "p1.may_mua", "vai": "A", "tu": -0.5, "den": 1}]
    assert mm(b) == [("K1-17", "BAO", "S01")], mm(b)


@ca("k1_18_dang")
def _():
    b = tm(); b["vai_dung"]["A"]["dang"] = "chuan "
    r = K.kiem_ma(b, KHO, NG)
    assert [(l["ma"], l["muc"]) for l in r] == [("K1-18", "CHAN")] and "chuan" in r[0]["mo_ta"], r
    b["vai_dung"]["A"]["dang"] = "Chuan"
    assert [l["ma"] for l in K.kiem_ma(b, KHO, NG)] == ["K1-18"]
    b["vai_dung"]["A"]["dang"] = 7
    assert [l["ma"] for l in K.kiem_ma(b, KHO, NG)] == ["K1-18"]
    b["vai_dung"]["A"]["dang"] = "nguoi_gia"
    assert mm(b) == []


@ca("k1_20_may_va_may_mau")
def _():
    b = tm(); b["shot"][0]["may_mau"] = {"id": "dolly_in"}
    b["shot"][0]["vai"]["A"]["duong"] = [[0, 0, 0, 0]]
    b["shot"][0]["may"] = [{"t": 0, "pos": [0, 0, 0], "nhin": [0, 0, 1], "fov": 60}]
    assert mm(b) == [("K1-20", "BAO", "S01")], mm(b)
    b["shot"][0]["may"] = []  # doc_luau đọc {} thành list rỗng: không tính là có may
    assert mm(b) == [], mm(b)
    b["shot"][0]["may"] = {}
    assert mm(b) == [], mm(b)


@ca("k1_15_thieu_duong")
def _():
    b = tm(); b["shot"][0]["may_mau"] = {"id": "front-medium", "vai": "A"}
    for d in (None, [], {}, 5, "x"):
        if d is None:
            b["shot"][0]["vai"]["A"].pop("duong", None)
        else:
            b["shot"][0]["vai"]["A"]["duong"] = d
        r = K.kiem_ma(b, KHO, NG)
        assert [(l["ma"], l["muc"]) for l in r] == [("K1-15", "CHAN")] and "cần đường" in r[0]["mo_ta"], (d, r)
    b["shot"][0]["vai"]["A"]["duong"] = [[0, 0, 0, 0]]
    assert mm(b) == [], mm(b)


@ca("cli_ma_bong_bay_khong_loi_moi")
def _():
    import json as _j
    import kho_v42
    b = __import__("doc_luau").doc_file(str(GOC / "tap_bong_bay_di" / "di" / "shot.luau"))
    kho = {"may": kho_v42.mau_may(), "can_vai": kho_v42.can_vai(), "khoi": kho_v42.khoi_mau(),
           "vfx": kho_v42.kho_vfx(), "vfx_du": kho_v42.kho_vfx_du()}
    assert len(kho["vfx_du"]) > len(kho["vfx"]) == 774
    assert K.kiem_ma(b, kho, NG) == [], K.kiem_ma(b, kho, NG)


# ---------------- T24.3: xếp vai theo khối mẫu K1-19, K1-21 ----------------
KHOI = {"tre_em": {"cao": 3.98, "rong": 1.55, "sau": 0.95}, "hoc_sinh": {"cao": 5.0, "rong": 1.75, "sau": 1.0},
        "chuan": {"cao": 5.48, "rong": 2.0, "sau": 1.1}, "nguoi_gia": {"cao": 4.9, "rong": 1.95, "sau": 1.1}}
NGX = {"k1_cach_ngang_dau": 1.2, "k1_dau_stud": 1.36}
MAY_Z = [{"t": 0, "pos": [0, 4, 20], "nhin": [0, 3, 0], "fov": 50}]  # máy ở z=20 nhìn về -z; phải của máy = -x... xem phép thử


def xv(duong_a, duong_b, may=MAY_Z, dang="chuan"):
    b = {"vai_dung": {"A": {"dang": dang}, "B": {"dang": dang}}, "shot": [
        {"id": "S01", "t0": 0, "t1": 2.0, "vai": {"A": {"duong": duong_a}, "B": {"duong": duong_b}}, "may": may}]}
    return [(l["ma"], l["muc"], l["shot"]) for l in K.kiem_xep_vai(b, KHOI, NGX)]


@ca("k1_19_cung_diem")
def _():
    assert xv([[0, 5, 5, 0], [2, 5, 5, 0]], [[0, 5, 5, 0], [2, 5, 5, 0]], may=[]) == [("K1-19", "CHAN", "S01")]


@ca("k1_19_duong_1_diem")
def _():
    assert xv([[0, 5, 5, 0]], [[0, 5.5, 5, 0]], may=[]) == [("K1-19", "CHAN", "S01")]


@ca("k1_19_chi_mot_loi_moi_cap")
def _():
    # chồng suốt shot: vẫn chỉ 1 lỗi
    assert len(xv([[0, 5, 5, 0], [2, 5, 5, 0]], [[0, 5.5, 5, 0], [2, 5.5, 5, 0]], may=[])) == 1


@ca("k1_19_chong_o_giua_shot")
def _():
    # đầu và cuối xa nhau, giữa shot đi ngang qua nhau
    r = K.kiem_xep_vai({"vai_dung": {"A": {"dang": "chuan"}, "B": {"dang": "chuan"}}, "shot": [
        {"id": "S01", "t0": 0, "t1": 2.0, "vai": {"A": {"duong": [[0, 0, 0, 0], [2, 10, 0, 0]]}, "B": {"duong": [[0, 10, 0, 0], [2, 0, 0, 0]]}}, "may": []}]}, KHOI, NGX)
    assert [l["ma"] for l in r] == ["K1-19"] and "1" in r[0]["mo_ta"], r


@ca("k1_cach_3_stud_canh_nhau_khong_loi")
def _():
    # máy z=20 nhìn -z, hai vai cùng z, cách 3 stud theo x: không chồng, cùng độ sâu
    assert xv([[0, 0, 0, 0]], [[0, 3, 0, 0]]) == []


@ca("k1_21_vai_sau_vai")
def _():
    r = K.kiem_xep_vai({"vai_dung": {"A": {"dang": "chuan"}, "B": {"dang": "chuan"}}, "shot": [
        {"id": "S01", "t0": 0, "t1": 2.0, "vai": {"A": {"duong": [[0, 0, 5, 0]]}, "B": {"duong": [[0, 0.5, -5, 0]]}}, "may": MAY_Z}]}, KHOI, NGX)
    assert [(l["ma"], l["muc"]) for l in r] == [("K1-21", "BAO")], r
    assert "đầu B bị A che" in r[0]["mo_ta"] and "1,2" in r[0]["mo_ta"], r  # B xa hơn (z=-5), A gần máy


@ca("k1_21_may_rong_hoac_chi_may_mau")
def _():
    for may in ([], {}, None):
        assert xv([[0, 0, 5, 0]], [[0, 0.5, -5, 0]], may=may) == [], may
    b = {"vai_dung": {"A": {"dang": "chuan"}, "B": {"dang": "chuan"}}, "shot": [
        {"id": "S01", "t0": 0, "t1": 2.0, "may_mau": {"id": "dolly_in"}, "may": [], "vai": {"A": {"duong": [[0, 0, 5, 0]]}, "B": {"duong": [[0, 0.5, -5, 0]]}}}]}
    assert K.kiem_xep_vai(b, KHOI, NGX) == []


@ca("k1_21_xa_ngang_khong_loi")
def _():
    assert xv([[0, 0, 5, 0]], [[0, 2.0, -5, 0]]) == []  # ngang 2.0 >= 1.632


@ca("xep_vai_bo_qua_vai_hong")
def _():
    base = [[0, 0, 0, 0]]
    for hong in (None, [], "x", 5, [[0, "a", 1, 0]], [[0]]):
        assert xv(base, hong, may=[]) == [], hong
    assert xv(base, base, may=[], dang="la") == []  # dang ngoài 4 khối: K1-18 lo
    for b in (None, 5, [], {}, {"shot": 5}, {"shot": [None, {"vai": 5}, {"t0": 0, "t1": 1, "vai": {"A": 5}}]}):
        K.kiem_xep_vai(b, KHOI, NGX)
    K.kiem_xep_vai({"shot": []}, KHOI, None)


@ca("k1_21_dung_sai_do_sau_0_05_stud")
def _():
    # hai vai gần như cùng độ sâu (lệch 0,03 stud < dung sai 0,05), ngang 0,5: coi là cùng độ sâu, không báo
    k21 = lambda r: [(m, mc) for m, mc, _ in r if m == "K1-21"]  # K1-19 (chồng) báo riêng
    assert k21(xv([[0, 0, 0, 0]], [[0, 0.5, -0.03, 0]])) == []
    # lệch 0,2 stud (> dung sai), ngang 0,5: vẫn báo
    assert k21(xv([[0, 0, 0, 0]], [[0, 0.5, -0.2, 0]])) == [("K1-21", "BAO")]


MAY_CHEO = [{"t": 0, "pos": [20, 4, 20], "nhin": [0, 3, 0], "fov": 50}]  # máy nhìn theo hướng (-1,-1)/căn2


@ca("k1_21_may_cheo_45_do_co_che")
def _():
    # B ngay sau A trên đường ngắm 45 độ: đầu B bị che
    r = xv([[0, 5, 5, 0]], [[0, -5, -5, 0]], may=MAY_CHEO)
    assert [(m, mc) for m, mc, _ in r] == [("K1-21", "BAO")], r


@ca("k1_21_may_cheo_45_khong_che")
def _():
    # B lệch ngang ~7 stud khỏi đường ngắm: không báo
    assert xv([[0, 5, 5, 0]], [[0, 0, -10, 0]], may=MAY_CHEO) == []


@ca("k1_21_vai_sau_lung_may_khong_bao")
def _():
    # cả hai vai ở phía sau máy (z > 20, máy nhìn về -z): độ sâu <= 0, không báo
    assert xv([[0, 0, 30, 0]], [[0, 0.5, 40, 0]]) == []
    # một vai sau lưng máy, một vai trước máy: cũng không báo
    assert xv([[0, 0, 30, 0]], [[0, 0.5, -5, 0]]) == []


@ca("xep_vai_bong_bay_that")
def _():
    r = K.kiem_xep_vai(BANG_BB, KHOI, NGX)
    assert all(l["ma"] in ("K1-19", "K1-21") and l["mo_ta"] for l in r), r
    print("     Bóng bay thật:", [(l["ma"], l["muc"], l["shot"]) for l in r])


# ---------------- T24.7: sửa sau rà cuối ----------------
def _vfx_b(ma="p1.may_mua", vai="A"):
    b = tm()
    b["shot"][0]["vfx"] = [{"ma": ma, "vai": vai, "tu": 0.5, "den": 3.0}]
    return b


@ca("i1_kho_hong_bang_cu_chi_bao")
def _():
    l = K.loi_doc_kho(tot(), "x hỏng")
    assert (l["ma"], l["muc"]) == ("K1-00", "BAO") and "bỏ kiểm kho V4.2" in l["mo_ta"] and "x hỏng" in l["mo_ta"], l


@ca("i1_kho_hong_co_o_moi_hoac_dang_thi_chan")
def _():
    b = tot(); b["shot"][0]["vfx"] = [{"ma": "p1.may_mua", "vai": "A", "tu": 0, "den": 1}]
    assert K.loi_doc_kho(b, "x")["muc"] == "CHAN"
    b = tot(); b["shot"][0]["may_mau"] = {"id": "dolly_in"}
    assert K.loi_doc_kho(b, "x")["muc"] == "CHAN"
    assert K.loi_doc_kho(tm(), "x")["muc"] == "CHAN"  # vai_dung có dang: cần khối mẫu cho K1-18/19/21
    b = tot(); b["shot"][0]["vfx"] = []; b["shot"][0]["may_mau"] = []
    assert K.loi_doc_kho(b, "x")["muc"] == "BAO"  # ô rỗng = chưa dùng
    assert K.loi_doc_kho(None, "x")["muc"] == "BAO"


def _mmb(ten_vai_dung=None, duong=True, p=None, vai=None, mid="dolly_in"):
    b = tm()
    if ten_vai_dung is not None:
        b["vai_dung"] = ten_vai_dung
    s0 = b["shot"][0]
    s0["may_mau"] = {"id": mid}
    if vai is not None:
        s0["may_mau"]["vai"] = vai
    if p is not None:
        s0["may_mau"]["p"] = p
    if duong:
        s0["vai"]["A"]["duong"] = [[0, 0, 0, 0]]
    return b


@ca("i2_may_mau_sinh_may_se_bo_thi_chan_k1_15")
def _():
    assert mm(_mmb()) == [], mm(_mmb())
    assert mm(_mmb(duong=False)) == [("K1-15", "CHAN", "S01")], mm(_mmb(duong=False))  # không vai nào có duong
    assert [m for m in mm(_mmb(ten_vai_dung={"A": {}, "B": {}})) if m[0] == "K1-15"] == [("K1-15", "CHAN", "S01")]  # vai thiếu dang
    assert [m for m in mm(_mmb(ten_vai_dung={"A": {"dang": "la"}, "B": {}})) if m[0] == "K1-15"] == [("K1-15", "CHAN", "S01")]
    assert mm(_mmb(p=5)) == [("K1-15", "CHAN", "S01")], mm(_mmb(p=5))
    assert mm(_mmb(p={"tg": 1})) == []
    assert mm(_mmb(vai="Z")) == [("K1-15", "CHAN", "S01")], mm(_mmb(vai="Z"))  # vai chỉ định không có trong shot
    b = _mmb(); b["shot"][0]["vai"]["A"]["duong"] = [[0, "a", 0, 0]]
    assert mm(b) == [("K1-15", "CHAN", "S01")], mm(b)


@ca("i4_vfx_bo_chua_noi_bao_k1_22")
def _():
    r = K.kiem_ma(_vfx_b("z9.chua_noi"), KHO, NG)
    assert [(l["ma"], l["muc"]) for l in r] == [("K1-22", "BAO")], r
    assert "mã z9.chua_noi đã duyệt nhưng bộ z9 chưa nối phat_vfx" in r[0]["mo_ta"], r
    assert K.BO_PHAT == {"p1", "p2", "p3", "h1", "h2", "h3"}  # T27.1: đủ 6 bộ = 774 mã
    assert mm(_vfx_b("p1.may_mua")) == []
    assert mm(_vfx_b("h1.mat_troi")) == []  # bộ h1 đã nối: không còn K1-22


@ca("m3_vfx_vai_phai_co_trong_vai_dung")
def _():
    r = mm(_vfx_b(vai="Z"))
    assert r == [("K1-16", "CHAN", "S01")], r
    assert mm(_vfx_b("p3.khung_x", vai=None)) == [], mm(_vfx_b("p3.khung_x", vai=None))  # neo khung không cần vai
    assert mm(_vfx_b(vai=None)) == [("K1-16", "CHAN", "S01")]  # neo thường mà thiếu vai


@ca("m3_vfx_thieu_tien_to_bo_goi_y")
def _():
    r = K.kiem_ma(_vfx_b("may_mua"), KHO, NG)
    assert [(l["ma"], l["muc"]) for l in r] == [("K1-16", "CHAN")], r
    assert "p1.may_mua" in r[0]["mo_ta"], r


@ca("m4_k1_19_lay_mau_tai_khoa_duong")
def _():
    b = {"vai_dung": {"A": {"dang": "chuan"}, "B": {"dang": "chuan"}}, "shot": [
        {"id": "S01", "t0": 0, "t1": 5.0, "may": [], "vai": {
            "A": {"duong": [[0, 0, 0, 0]]},
            "B": {"duong": [[0, 10, 0, 0], [1, 0, 0, 0], [5, 10, 0, 0]]}}}]}
    r = K.kiem_xep_vai(b, KHOI, NGX)
    assert [l["ma"] for l in r] == ["K1-19"] and "1 s" in r[0]["mo_ta"], r


print("TONG", "HONG %d: %s" % (len(loi), loi) if loi else "DAT het")
sys.exit(1 if loi else 0)
