"""V3.2_Di T4 · phép thử chọn động tác (Python). Chạy: python -I -X utf8 tools/v32di/thu/thu_chon_dt.py
Thoát 0 khi đạt, 1 khi có ca hỏng. Mỗi ca in "DAT"/"HONG <lý do>".
Ca: id_lua, id_mixamo, id_khong_co, id_bi_bo, khoa_tu_the, khong_ghi_kho."""
import hashlib, json, os, pathlib, re, subprocess, sys, tempfile

GOC = pathlib.Path(__file__).resolve().parents[3]
V32 = GOC / "tools" / "v32di"
sys.path.insert(0, str(V32))
KHO = GOC / "quy_trinh_v42" / "kho" / "dong_tac.json"
CLI = V32 / "chon_dong_tac.py"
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


def sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def tap_tam(ten, ids):
    """Tạo <tmp>/<ten>/di/shot.luau theo khuôn T3 với các id cho trước."""
    tmp = pathlib.Path(tempfile.mkdtemp(prefix="t4_", dir=os.environ.get("T4_TMP") or None))
    d = tmp / ten / "di"
    d.mkdir(parents=True)
    dt = ", ".join('{ "%s", %s }' % (i, k * 1.0) for k, i in enumerate(ids))
    (d / "shot.luau").write_text(
        'return { fps = 24, dai_s = 4, shot = { { id = "S01", t0 = 0, t1 = 4, phieu = {}, '
        'vai = { ga = { dt = { %s }, moc = { 1 } } }, may = {} } } }\n' % dt, encoding="utf8")
    return tmp / ten


def chay_cli(tap):
    return subprocess.run([sys.executable, "-I", "-X", "utf8", str(CLI), str(tap)], capture_output=True, text=True, encoding="utf8")


def id_mixamo_that():
    d = json.loads(KHO.read_text(encoding="utf8"))
    for m in d["muc"]:
        if m["id"].startswith("mixamo42:") and not m.get("co_loi"):
            return m["id"]
    raise RuntimeError("không có mục mixamo42 không co_loi")


sha_truoc = sha(KHO)
import chon_dong_tac as C  # noqa: E402  (HỎNG ở bước 2 vì chưa có)


@ca("id_lua")
def _():
    r = C.chon(["standing_idle"], set())
    assert r["standing_idle"]["loai"] == "lua", r


@ca("id_mixamo")
def _():
    i = id_mixamo_that()
    r = C.chon([i], set())
    assert r[i]["loai"] == "mixamo42", r
    tap = tap_tam("tap_thu_mixamo", [i])
    p = chay_cli(tap)
    assert p.returncode == 0, (p.returncode, p.stdout[-300:], p.stderr[-300:])
    kho = (tap / "di" / "kho_tap_thu_mixamo.luau").read_text(encoding="utf8")
    n = len(re.findall(r'^\["[^"]+"\] = \{', kho, re.M))
    assert n == 1, "số clip trong kho_*.luau = %d, cần 1" % n
    cd = json.loads((tap / "di" / "chon_dt.json").read_text(encoding="utf8"))
    assert cd[i]["loai"] == "mixamo42", cd
    for dong in kho.splitlines():
        assert len(dong.encode("utf8")) < 200_000, "dòng quá 200 KB"


@ca("id_khong_co")
def _():
    r = C.chon(["khoc_nuc_no_xyz"], set())
    assert r["khoc_nuc_no_xyz"]["loai"] == "khong_co", r
    assert len(r["khoc_nuc_no_xyz"]["goi_y"]) == 3, r
    tap = tap_tam("tap_thu_khong_co", ["standing_idle", "khoc_nuc_no_xyz"])
    p = chay_cli(tap)
    assert p.returncode == 1, (p.returncode, p.stdout[-300:], p.stderr[-300:])
    cd = json.loads((tap / "di" / "chon_dt.json").read_text(encoding="utf8"))
    assert cd["khoc_nuc_no_xyz"]["loai"] == "khong_co" and len(cd["khoc_nuc_no_xyz"]["goi_y"]) == 3, cd


@ca("id_bi_bo")
def _():
    i = id_mixamo_that()
    r = C.chon([i], {i})
    assert r[i]["loai"] == "bi_bo", r
    tap = tap_tam("tap_thu_bi_bo", [i])
    # CLI --bo <id,id>: ép phiếu bỏ để thử thoát 1
    p = subprocess.run([sys.executable, "-I", "-X", "utf8", str(CLI), str(tap), "--bo", i], capture_output=True, text=True, encoding="utf8")
    assert p.returncode == 1, (p.returncode, p.stdout[-300:], p.stderr[-300:])


@ca("khoa_tu_the")
def _():
    i = id_mixamo_that()
    tap = tap_tam("tap_thu_khoa", [i])
    assert chay_cli(tap).returncode == 0
    kho = (tap / "di" / "kho_tap_thu_khoa.luau").read_text(encoding="utf8")
    dt = (V32 / "direct" / "DongTac.luau").read_text(encoding="utf8")
    tap_khoa = set(re.findall(r"\b([A-Za-z_]\w*)\s*=", dt))
    # twAL/twAR/twHL/twHR: bậc xoắn dọc trục T4 thêm vào dien.luau (DongTac.luau chưa liệt kê vì chỉ là khoá đọc của dien)
    tap_khoa |= {"twAL", "twAR", "twHL", "twHR"}
    m = re.search(r"khoa\s*=\s*\{([^}]*)\}", kho)
    assert m, "kho không có danh sách khoa"
    ks = re.findall(r'"(\w+)"', m.group(1))
    assert len(ks) >= 12, ks
    thieu = [k for k in ks if k not in tap_khoa]
    assert not thieu, "khoá không thuộc DongTac.luau: %s" % thieu
    for k in ("shL", "shR", "abL", "abR", "elL", "elR", "hipL", "hipR", "kneeL", "kneeR", "spine", "nod"):
        assert k in ks, "thiếu khoá %s" % k
    # mỗi khung có đúng len(khoa) giá trị
    khung = re.findall(r"^\{([-\d.e]+),\{([^}]*)\}\},?$", kho, re.M)
    assert khung, "không đọc được khung nào"
    assert all(len(v.split(",")) == len(ks) for _, v in khung), "số giá trị mỗi khung lệch khoa"


@ca("khong_ghi_kho")
def _():
    assert sha(KHO) == sha_truoc, "dong_tac.json đã bị đổi"


print("THU chon_dt", "DAT" if not loi else "HONG", len(loi))
sys.exit(0 if not loi else 1)
