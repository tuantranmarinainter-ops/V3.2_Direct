# -*- coding: utf-8 -*-
"""Test ca biết trước cho ghep.py và tra_asset.py.  python -I -X utf8 tools/v32di/direct/test_ghep.py  (không cần pytest)"""
import json, subprocess, sys
from pathlib import Path

D = Path(__file__).resolve().parent
sys.path.insert(0, str(D))
import ghep  # noqa: E402

GOC = D.parents[1]


def test_fnv_bien_biet_truoc():
    # FNV-1a 32 chuẩn: "" = 811c9dc5, "a" = e40c292c; nap.luau dùng cùng thuật toán (đối chiếu Studio 08/12: dien.luau 00278984 cả hai bên)
    assert ghep.fnv(b"") == "811c9dc5"
    assert ghep.fnv(b"a") == "e40c292c"


def test_chia_cum_phu_de():
    cum = ghep.chia_cum([[0.0, 1.0, "aaa / *bbb*"], [2.0, 2.5, "cc"]], 3.0)
    assert len(cum) == 3
    assert cum[0][0] == 0.0 and abs(cum[1][1] - 1.45) < 1e-6  # cụm cuối câu giữ thêm 0,45 s
    assert cum[2][1] <= 3.0
    assert "\\c&H2F3BFF&" in ghep.ass(cum)


def _mf(tmp, nguon, xong=True, loi=(), so_khung=3):
    k = tmp / "khung"; k.mkdir()
    for i in range(so_khung):
        (k / f"k{i:04d}.jpg").write_bytes(b"x")
    (k / "manifest.json").write_text(json.dumps(dict(fps=24, khung_dau=0, khung_cuoi=2, ten="k%04d", nguon=nguon, xong=xong, loi=list(loi))), encoding="utf-8")
    return k


def test_manifest_khop(tmp_path):
    (tmp_path / "a.luau").write_bytes(b"return 1")
    k = _mf(tmp_path, {"a.luau": {"fnv": ghep.fnv(b"return 1"), "luc": "x"}})
    loi, _ = ghep.kiem_manifest(k, tmp_path)
    assert loi == []


def test_manifest_bat_ban_sua_khong_chay(tmp_path):
    # đúng lỗi 02C 15:29: file trên đĩa đã sửa, Studio vẫn quay bản cũ
    (tmp_path / "a.luau").write_bytes(b"return 2")
    k = _mf(tmp_path, {"a.luau": {"fnv": ghep.fnv(b"return 1"), "luc": "x"}})
    loi, _ = ghep.kiem_manifest(k, tmp_path)
    assert any("KHÔNG phản ánh" in x for x in loi)


def test_manifest_thieu_khung_va_dung_giua(tmp_path):
    (tmp_path / "a.luau").write_bytes(b"r")
    k = _mf(tmp_path, {"a.luau": {"fnv": ghep.fnv(b"r")}}, xong=False, loi=[1], so_khung=2)
    loi, _ = ghep.kiem_manifest(k, tmp_path)
    assert len(loi) == 3


def test_khong_manifest(tmp_path):
    loi, mf = ghep.kiem_manifest(tmp_path, tmp_path)
    assert mf is None and loi


def test_tra_asset_tra_ve_mon_da_duyet_dau_tien():
    if not (GOC / "kit2/tra_asset.py").exists():  # v32di: máy này không có Kit (character_kit, kit2) → bỏ qua, xem NGUON.md
        print("BỎ QUA test_tra_asset: không có kit2/tra_asset.py"); return
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "kit2/tra_asset.py"), "sofa", "--n", "2"], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0
    assert "duyet" in r.stdout and "layMon" in r.stdout
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "kit2/tra_asset.py"), "khongcomonnayxyz"], capture_output=True, text=True, encoding="utf-8")
    assert "không thấy" in r.stdout


if __name__ == "__main__":
    import inspect, tempfile, traceback
    hong = 0
    for ten, f in list(globals().items()):
        if ten.startswith("test_") and callable(f):
            try:
                if "tmp_path" in inspect.signature(f).parameters:
                    with tempfile.TemporaryDirectory() as d:
                        f(Path(d))
                else:
                    f()
                print("ĐẠT ", ten)
            except Exception:
                hong += 1; print("HỎNG", ten); traceback.print_exc()
    print(f"{hong} hỏng"); sys.exit(1 if hong else 0)
