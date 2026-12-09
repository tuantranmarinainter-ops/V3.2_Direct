"""V3.2_Di T25.1 · phép thử nap_kich_ban (fixture mau_v42: 3 câu, 2 vai). Chạy: python -I -X utf8 tools/v32di/thu/thu_nap_kich_ban.py
Thoát 0 khi đạt, 1 khi có ca hỏng."""
import json, os, pathlib, shutil, subprocess, sys, tempfile

GOC = pathlib.Path(__file__).resolve().parents[3]
V32DI = GOC / "tools" / "v32di"
MAU = V32DI / "thu" / "mau_v42"
sys.path.insert(0, str(V32DI))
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


import nap_kich_ban as N  # noqa: E402
import doc_luau  # noqa: E402

TMP = pathlib.Path(tempfile.mkdtemp(prefix="thu nap "))  # có dấu cách
V42 = TMP / "tập V4.2 thử"
shutil.copytree(MAU, V42)


def moi(ten):
    d = TMP / ten
    return d


def dai_mp3(p):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                       capture_output=True, text=True)
    return float(r.stdout.strip())


def gan(a, b, dung=0.01):
    assert abs(a - b) <= dung, "%s != %s" % (a, b)


@ca("doc_giong_gio")
def _():
    g = N.doc_giong(V42 / "giong_ghep" / "giong.json", V42 / "giong_ghep" / "ca_bai.mp3")
    assert [x["cau"] for x in g] == [1, 2, 3], g
    for x, (a, b) in zip(g, [(0, 1.0), (1.25, 2.75), (3.0, 4.2)]):
        gan(x["t0"], a); gan(x["t1"], b)
    assert g[0]["loi"] == "Chào buổi sáng."


@ca("doc_vai_cau")
def _():
    assert N.doc_vai_cau(V42 / "nguon" / "loi.txt") == {1: "K", 2: "SU", 3: "K"}


@ca("vai_dung_mac_dinh")
def _():
    ho = json.loads((V42 / "nguon" / "ho_so.json").read_text(encoding="utf8"))
    tr = json.loads((V42 / "tap" / "nguon" / "truyen.json").read_text(encoding="utf8"))
    v = N.vai_dung(ho, tr)
    assert v["K"] == dict(dang="hoc_sinh", ao="1fb5a3", quan="4a5f78", da="ffe000", toc="2b2320", tuoi="tre-em", dau="toc_ngan"), v["K"]
    assert v["SU"]["dang"] == "chuan" and v["SU"]["da"] == "e3b48c", v["SU"]  # dang lạ -> chuan; thiếu da -> mặc định


@ca("nap_day_du_ba_cau")
def _():
    di = moi("di1")
    r = N.nap(di, V42)
    assert not r["bo_qua"] and r["ghi"], r
    cj = json.loads((di / "di" / "cau.json").read_text(encoding="utf8"))
    assert [c["cau"] for c in cj] == [1, 2, 3]
    for c, (a, b) in zip(cj, [(0, 1.0), (1.25, 2.75), (3.0, 4.2)]):
        gan(c["t0"], a); gan(c["t1"], b)
    assert (di / "di" / "loi.txt").read_text(encoding="utf8").splitlines() == ["Chào buổi sáng.", "Hôm nay mình đi học.", "Tạm biệt nhé!"]
    gan(dai_mp3(di / "di" / "giong.mp3"), dai_mp3(V42 / "giong_ghep" / "ca_bai.mp3"), 0.1)
    v = doc_luau.doc_file(di / "di" / "vai_dung_mau.luau")
    assert sorted(v) == ["K", "SU"], v
    assert v["K"]["ao"] == "1fb5a3"
    t = json.loads((di / "tap.json").read_text(encoding="utf8"))
    assert t["quy_trinh"] == "v32di" and t["cat_s"][0] == 0
    assert t["giong"].endswith("di/giong.mp3") and t["giong_goc"].endswith("ca_bai.mp3") and t["dai_s"] > 4


@ca("rf3_cat_giua_cau_giu_neu_ge_50")
def _():
    di = moi("di_cat")  # cat 0..3.7: câu 3 (3.0-4.2) nằm 0,7/1,2 = 58% -> giữ + báo cắt
    r = N.nap(di, V42, cat=(0, 3.7))
    cj = json.loads((di / "di" / "cau.json").read_text(encoding="utf8"))
    assert [c["cau"] for c in cj] == [1, 2, 3], cj
    assert cj[2]["t1"] <= 3.7 + 0.01, cj
    assert any("cắt" in b and "3" in b for b in r["bao"]), r["bao"]
    gan(dai_mp3(di / "di" / "giong.mp3"), 3.7, 0.1)


@ca("rf3_cat_giua_cau_bo_neu_duoi_50")
def _():
    di = moi("di_cat2")  # cat 0..3.4: 0,4/1,2 = 33% -> bỏ câu 3 + báo
    r = N.nap(di, V42, cat=(0, 3.4))
    cj = json.loads((di / "di" / "cau.json").read_text(encoding="utf8"))
    assert [c["cau"] for c in cj] == [1, 2], cj
    assert (di / "di" / "loi.txt").read_text(encoding="utf8").count("\n") == 2
    assert any("câu 3 " in b or "câu 3," in b or "câu 3 (" in b for b in r["bao"]), r["bao"]


@ca("cat_bat_dau_sau_doi_ve_0")
def _():
    di = moi("di_cat3")  # cat 1.0..: câu 1 bỏ; câu 2 t0 = 0,25 sau khi dời
    N.nap(di, V42, cat=(1.0, None))
    cj = json.loads((di / "di" / "cau.json").read_text(encoding="utf8"))
    assert [c["cau"] for c in cj] == [2, 3], cj
    gan(cj[0]["t0"], 0.25)


@ca("rf1_giong_json_xau_khong_van")
def _():
    v = TMP / "v42xau"
    shutil.copytree(MAU, v)
    (v / "giong_ghep" / "giong.json").write_text(json.dumps({
        "1": {"loi": "ok", "dai": 1.0, "o": 1.0},
        "2": {"loi": "thiếu dai", "o": 1.0},
        "x": {"loi": "khoá chữ", "dai": 1.0, "o": 1.0},
        "3": {"loi": "dai chữ", "dai": "abc", "o": 1.0},
        "4": {"loi": "ok4", "dai": 1.2, "o": 1.2}}, ensure_ascii=False), encoding="utf8")
    bao = []
    g = N.doc_giong(v / "giong_ghep" / "giong.json", None, bao)
    assert [x["cau"] for x in g] == [1, 4], g
    assert len(bao) >= 3, bao
    di = moi("di_xau")
    r = N.nap(di, v)
    assert r["bao"], r


@ca("rf2_vai_la_van_sinh_mau_mac_dinh")
def _():
    v = TMP / "v42vai"
    shutil.copytree(MAU, v)
    (v / "nguon" / "loi.txt").write_text("BAI\n1|1|1|K|a\n2|1|2|LA|b\n3|2|1|K|c\n", encoding="utf8")
    di = moi("di_vai")
    r = N.nap(di, v)
    t = doc_luau.doc_file(di / "di" / "vai_dung_mau.luau")
    assert "LA" in t and t["LA"]["dang"] == "chuan", t
    assert any("LA" in b for b in r["bao"]), r["bao"]


@ca("rf5_chay_lan_2_khong_doi_gi_thoat_0")
def _():
    di = moi("di_cli")
    cmd = [sys.executable, "-I", "-X", "utf8", str(V32DI / "nap_kich_ban.py"), str(di), str(V42)]
    p1 = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8")
    assert p1.returncode == 0, p1.stdout + p1.stderr
    snap = {f.name: f.read_bytes() for f in (di / "di").iterdir()}
    snap["tap.json"] = (di / "tap.json").read_bytes()
    (di / "di" / "cau.json").write_text("[]", encoding="utf8")  # người dùng sửa tay
    snap["cau.json"] = b"[]"
    p2 = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8")
    assert p2.returncode == 0, p2.stdout + p2.stderr
    for f in (di / "di").iterdir():
        assert f.read_bytes() == snap[f.name], f.name
    assert (di / "tap.json").read_bytes() == snap["tap.json"]
    assert "cau.json" in p2.stdout, p2.stdout  # in danh sách bỏ qua
    p3 = subprocess.run(cmd + ["--ghi_de"], capture_output=True, text=True, encoding="utf8")
    assert p3.returncode == 0 and (di / "di" / "cau.json").read_text(encoding="utf8") != "[]"


@ca("ma_thoat_2_va_3")
def _():
    di = moi("di_thoat")
    trong = TMP / "v42trong"
    trong.mkdir()
    cmd = [sys.executable, "-I", "-X", "utf8", str(V32DI / "nap_kich_ban.py"), str(di), str(trong)]
    assert subprocess.run(cmd, capture_output=True, text=True, encoding="utf8").returncode == 3
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8")
    assert "dev giong" in p.stdout + p.stderr
    le = TMP / "v42le"
    shutil.copytree(MAU, le)
    (le / "giong_ghep" / "ca_bai.mp3").unlink()
    cmd[-1] = str(le)
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf8")
    assert p.returncode == 2 and "Traceback" not in p.stderr, p.stderr


def cli(di, v42, *them, **env):
    e = dict(os.environ)
    e.update({k: str(v) for k, v in env.items()})
    return subprocess.run([sys.executable, "-I", "-X", "utf8", str(V32DI / "nap_kich_ban.py"), str(di), str(v42), *them],
                          capture_output=True, text=True, encoding="utf8", env=e)


def sao(ten, sua=None):
    v = TMP / ten
    shutil.copytree(MAU, v)
    if sua:
        sua(v)
    return v


def khong_ghi(di):
    d = pathlib.Path(di) / "di"
    return not (pathlib.Path(di) / "tap.json").exists() and not (d.exists() and any(d.iterdir()))


@ca("thieu_ffmpeg_khong_traceback_va_khong_ghi_file_khac")
def _():
    di = moi("di_khong_ffmpeg")
    p = cli(di, V42, DI_FFMPEG=TMP / "khong_co" / "ffmpeg.exe")
    assert p.returncode == 2 and "Traceback" not in p.stderr, (p.returncode, p.stderr[-300:])
    assert "ffmpeg" in p.stdout, p.stdout
    assert khong_ghi(di), list((di / "di").iterdir()) if (di / "di").exists() else "tap.json"


@ca("ffmpeg_loi_returncode_khac_0_khong_ghi_file_khac")
def _():
    gia = TMP / "ffmpeg_hong.py"
    gia.write_text("import sys\nsys.stderr.write('hong')\nsys.exit(1)\n", encoding="utf8")
    di = moi("di_ffmpeg_hong")
    p = cli(di, V42, DI_FFMPEG=gia)
    assert p.returncode == 2 and khong_ghi(di), (p.returncode, p.stdout)


@ca("cat_a_lon_hon_0_dai_s_va_mp3")
def _():
    if not shutil.which("ffmpeg"):
        print("BO QUA cat a>0: không có ffmpeg"); return
    di = moi("di_cat_a")
    N.nap(di, V42, cat=(1.0, 3.0))
    t = json.loads((di / "tap.json").read_text(encoding="utf8"))
    gan(t["dai_s"], 2.0); assert t["cat_s"] == [1.0, 3.0], t
    gan(dai_mp3(di / "di" / "giong.mp3"), 2.0, 0.15)
    cj = json.loads((di / "di" / "cau.json").read_text(encoding="utf8"))
    assert [c["cau"] for c in cj] == [2], cj
    di2 = moi("di_cat_vuot")  # b > độ dài mp3 gốc -> dai_s = D - a
    N.nap(di2, V42, cat=(1.0, 99.0))
    gan(json.loads((di2 / "tap.json").read_text(encoding="utf8"))["dai_s"], dai_mp3(V42 / "giong_ghep" / "ca_bai.mp3") - 1.0, 0.1)


@ca("thieu_ffprobe_bao_nghi_mac_dinh")
def _():
    di = moi("di_khong_ffprobe")
    bao = []
    os.environ["DI_FFPROBE"] = str(TMP / "khong_co_ffprobe.exe")
    try:
        r = N.nap(di, V42)
    finally:
        del os.environ["DI_FFPROBE"]
    assert any("nghỉ mặc định" in b for b in r["bao"]), r["bao"]


@ca("tap_json_co_san_gop_khoa")
def _():
    di = moi("di_tapjson")
    di.mkdir()
    (di / "tap.json").write_text(json.dumps({"ten": "x", "giong": "khac.mp3", "khoa_la": 1, "cat_s": [5, 6]}), encoding="utf8")
    r = N.nap(di, V42)
    t = json.loads((di / "tap.json").read_text(encoding="utf8"))
    assert t["khoa_la"] == 1 and t["giong"] == "khac.mp3" and t["cat_s"] == [5, 6] and t["ten"] == "x", t
    assert t["quy_trinh"] == "v32di" and t["giong_goc"].endswith("ca_bai.mp3") and "dai_s" in t, t
    assert any("cat_s" in b for b in r["bao"]), r["bao"]
    N.nap(di, V42, ghi_de=True)
    t = json.loads((di / "tap.json").read_text(encoding="utf8"))
    assert t["khoa_la"] == 1 and t["ten"] == "x" and t["giong"].endswith("di/giong.mp3") and t["cat_s"][0] == 0, t


@ca("giong_json_hong_het_thoat_2_khong_ghi")
def _():
    v = sao("v42hong", lambda v: (v / "giong_ghep" / "giong.json").write_text("{khong phai json", encoding="utf8"))
    di = moi("di_hong")
    p = cli(di, v)
    assert p.returncode == 2 and "Traceback" not in p.stderr and khong_ghi(di), (p.returncode, p.stdout, p.stderr[-200:])
    di2 = moi("di_cat_het")
    p = cli(di2, V42, "--cat", "100", "200")
    assert p.returncode == 2 and khong_ghi(di2), (p.returncode, p.stdout)


@ca("chu_do_tu_truyen_json")
def _():
    def sua(v):
        t = json.loads((v / "tap" / "nguon" / "truyen.json").read_text(encoding="utf8"))
        t["cau"] = [[1, 1, 1, "Chào *buổi sáng*."], [2, 1, 2, "Khác hẳn *lời*."]]
        (v / "tap" / "nguon" / "truyen.json").write_text(json.dumps(t, ensure_ascii=False), encoding="utf8")
    v = sao("v42do", sua)
    di = moi("di_do")
    r = N.nap(di, v)
    d = (di / "di" / "loi.txt").read_text(encoding="utf8").splitlines()
    assert d == ["Chào *buổi sáng*.", "Hôm nay mình đi học.", "Tạm biệt nhé!"], d
    assert any("câu 2" in b and "truyen.json" in b for b in r["bao"]), r["bao"]
    r0 = N.nap(moi("di_do0"), V42)  # truyen.json không có `cau`
    assert any("chữ đỏ" in b for b in r0["bao"]), r0["bao"]


@ca("nhanh_B_loi_tu_tap_json_va_t0_that")
def _():
    def sua(v):
        g = json.loads((v / "giong_ghep" / "giong.json").read_text(encoding="utf8"))
        g["1"]["t0"] = 0.5
        (v / "giong_ghep" / "giong.json").write_text(json.dumps(g, ensure_ascii=False), encoding="utf8")
        (v / "nguon" / "loi_khac.txt").write_text("BAI\n1|1|1|SU|a\n2|1|2|SU|b\n3|1|3|SU|c\n", encoding="utf8")
        (v / "tap.json").write_text(json.dumps({"loi": "nguon/loi_khac.txt"}), encoding="utf8")
    v = sao("v42B", sua)
    g = N.doc_giong(v / "giong_ghep" / "giong.json")
    gan(g[0]["t0"], 0.5); gan(g[0]["t1"], 1.5)
    di = moi("di_B")
    N.nap(di, v)
    assert sorted(doc_luau.doc_file(di / "di" / "vai_dung_mau.luau")) == ["SU"]


shutil.rmtree(TMP, ignore_errors=True)
print("thu_nap_kich_ban: %d lỗi" % len(loi))
sys.exit(1 if loi else 0)
