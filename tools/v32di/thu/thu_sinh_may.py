"""V3.2_Di T24.4 · phép thử sinh_may.py. Chạy: python -I -X utf8 tools/v32di/thu/thu_sinh_may.py (thoát 0 = đạt)."""
import math, os, pathlib, shutil, subprocess, sys, tempfile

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


import doc_luau, kho_v42, sinh_may as SM  # noqa: E402

FIX = GOC / "tools" / "v32di" / "thu" / "tap_sinh_may"
BANG = doc_luau.doc_file(str(FIX / "di" / "shot.luau"))
KHOI = kho_v42.khoi_mau()
SHOT = {s["id"]: s for s in BANG["shot"]}
VD = BANG["vai_dung"]
VT = BANG["vi_tri"]


def sinh(sid, **kw):
    return SM.sinh_shot(SHOT[sid], VD, KHOI, vi_tri=VT, **kw)


@ca("dolly_in: >= 2 key, key cuoi t == t1, dang khuon shot.may")
def _():
    ks = sinh("S06")
    s = SHOT["S06"]
    assert ks and len(ks) >= 2, ks
    assert ks[-1]["t"] == s["t1"], ks[-1]
    assert abs(ks[0]["t"] - s["t0"]) < 1e-6, ks[0]
    for k in ks:
        assert set(k) == {"t", "pos", "nhin", "fov"} and len(k["pos"]) == 3 and len(k["nhin"]) == 3, k
    assert any(math.dist(ks[0]["pos"], k["pos"]) > 0.5 for k in ks[1:]), "dolly_in phai di chuyen"


@ca("front-medium: nhin cach dau vai < 1 stud")
def _():
    ks = sinh("S03")
    assert ks, ks
    s = SHOT["S03"]
    dg = s["vai"]["A"]["duong"]
    x, z = dg[0][1], dg[0][2]
    cao = KHOI[VD["A"]["dang"]]["cao"]
    dau = (x, VT["A"][1] + cao - 0.8, z)
    d = math.dist(ks[0]["nhin"], dau)
    assert d < 1.0, d


@ca("shot co may tay -> None (may tay thang)")
def _():
    assert len(SHOT["S02"]["may"]) > 0 and "may_mau" in SHOT["S02"]
    assert sinh("S02") is None


@ca("shot khong co may_mau -> None")
def _():
    assert sinh("S01") is None


@ca("id la / thieu vai / vai khong co -> None, khong van, co canh bao")
def _():
    for sid in ("S09", "S08", "S07"):
        cb = []
        assert sinh(sid, canh_bao=cb) is None, sid
        assert cb and sid in cb[0], (sid, cb)


@ca("vai thieu duong -> None khong van")
def _():
    s = dict(SHOT["S03"])
    s["vai"] = {"A": {k: v for k, v in SHOT["S03"]["vai"]["A"].items() if k != "duong"}, "B": SHOT["S03"]["vai"]["B"]}
    cb = []
    assert SM.sinh_shot(s, VD, KHOI, vi_tri=VT, canh_bao=cb) is None and cb, cb


@ca("du lieu hong (vai_dung thieu dang, duong sai dang) -> None khong van")
def _():
    cb = []
    assert SM.sinh_shot(SHOT["S03"], {"A": {}}, KHOI, vi_tri=VT, canh_bao=cb) is None and cb
    s = dict(SHOT["S03"])
    s["vai"] = {"A": {"duong": [["x"]]}}
    assert SM.sinh_shot(s, VD, KHOI, vi_tri=VT, canh_bao=[]) is None
    assert SM.sinh_shot("rac", VD, KHOI) is None


@ca("CLI: ghi may_sinh.luau chi cho S03 + S06, doc lai duoc")
def _():
    tmp = tempfile.mkdtemp()
    try:
        tap = os.path.join(tmp, "tap")
        shutil.copytree(str(FIX), tap)
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "tools" / "v32di" / "sinh_may.py"), tap],
                           capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
        b = doc_luau.doc_file(os.path.join(tap, "di", "may_sinh.luau"))
        assert set(b) == {"S03", "S06"}, set(b)
        k = b["S06"]
        assert len(k) >= 2 and k[-1]["t"] == SHOT["S06"]["t1"] and "pos" in k[0] and "nhin" in k[0] and "fov" in k[0]
        assert "2" in r.stdout and "S09" in (r.stdout + r.stderr), r.stdout + r.stderr
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@ca("CLI: Bong bay that (khong may_mau) -> khong tao may_sinh.luau, thoat 0")
def _():
    tap = str(GOC / "tap_bong_bay_di")
    p = os.path.join(tap, "di", "may_sinh.luau")
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "tools" / "v32di" / "sinh_may.py"), tap],
                       capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, (r.stdout, r.stderr)
    assert not os.path.exists(p), "khong duoc tao may_sinh.luau"


@ca("CAO_MAY tuong doi: pos.y tang theo y san cua vai")
def _():
    a = sinh("S06")
    vt = dict(VT)
    x = list(VT["A"])
    x[1] = x[1] + 10.0
    vt["A"] = x
    b = SM.sinh_shot(SHOT["S06"], VD, KHOI, vi_tri=vt)
    assert a and b, (a, b)
    assert abs((b[0]["pos"][1] - a[0]["pos"][1]) - 10.0) < 1e-6, (a[0]["pos"], b[0]["pos"])


def _chay_cli(tap):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "tools" / "v32di" / "sinh_may.py"), tap],
                          capture_output=True, text=True, encoding="utf-8")


@ca("CLI: may_sinh.luau la file tay (khong MARKER) -> khong ghi de, BAO")
def _():
    tmp = tempfile.mkdtemp()
    try:
        tap = os.path.join(tmp, "tap")
        shutil.copytree(str(FIX), tap)
        p = os.path.join(tap, "di", "may_sinh.luau")
        tay = "-- file tay cua nguoi dung\nreturn { S03 = {} }\n"
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(tay)
        r = _chay_cli(tap)
        assert r.returncode == 0, (r.returncode, r.stdout, r.stderr)
        assert open(p, encoding="utf-8").read() == tay, "da ghi de file tay"
        assert "may_sinh.luau là file tay" in r.stdout, r.stdout
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@ca("CLI: may_sinh.luau do tool sinh (co MARKER) -> ghi de binh thuong")
def _():
    tmp = tempfile.mkdtemp()
    try:
        tap = os.path.join(tmp, "tap")
        shutil.copytree(str(FIX), tap)
        p = os.path.join(tap, "di", "may_sinh.luau")
        with open(p, "w", encoding="utf-8", newline="\n") as f:
            f.write(SM.MARKER + " cu\nreturn {}\n")
        r = _chay_cli(tap)
        assert r.returncode == 0 and "file tay" not in r.stdout, (r.stdout, r.stderr)
        assert set(doc_luau.doc_file(p)) == {"S03", "S06"}
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@ca("CLI: file cu khong phai UTF-8 -> khong van (coi la file tay), thoat 0")
def _():
    tmp = tempfile.mkdtemp()
    try:
        for ten_goc in ("tap", "tap_khong_may"):
            tap = os.path.join(tmp, ten_goc)
            shutil.copytree(str(FIX), tap)
            p = os.path.join(tap, "di", "may_sinh.luau")
            with open(p, "wb") as f:
                f.write(b"\xff\xfe\x80 khong phai utf8\n")
            if ten_goc == "tap_khong_may":  # bỏ may_mau: không shot nào sinh được
                sl = os.path.join(tap, "di", "shot.luau")
                t = open(sl, encoding="utf-8").read().replace("may_mau", "may_mau_x")
                open(sl, "w", encoding="utf-8").write(t)
            r = _chay_cli(tap)
            assert r.returncode == 0, (ten_goc, r.returncode, r.stdout, r.stderr)
            assert open(p, "rb").read().startswith(b"\xff\xfe"), "da xoa/ghi de file tay"
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


@ca("sinh_tap tra danh sach shot bi bo + ly do; CLI --bo-qua ghi json")
def _():
    import json
    tmp = tempfile.mkdtemp()
    try:
        tap = os.path.join(tmp, "tap")
        shutil.copytree(str(FIX), tap)
        n, cb, out, bo = SM.sinh_tap(tap)
        ids = sorted(b[0] for b in bo)
        assert n == 2 and {"S07", "S08", "S09"} <= set(ids), (n, bo)
        assert all(isinstance(b[1], str) and b[1] for b in bo), bo
        f = os.path.join(tmp, "bo.json")
        r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "tools" / "v32di" / "sinh_may.py"), tap, "--bo-qua", f],
                           capture_output=True, text=True, encoding="utf-8")
        assert r.returncode == 0, (r.stdout, r.stderr)
        d = json.load(open(f, encoding="utf-8"))
        assert {"S07", "S08", "S09"} <= {x["shot"] for x in d} and all(x["ly_do"] for x in d), d
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


sys.exit(1 if loi else 0)
