"""V3.2_Di T26.1 · phép thử doc_file (lune). Chạy: python -I -X utf8 tools/v32di/thu/thu_lune_doc.py
Thoát 0 khi đạt, 1 khi có ca hỏng."""
import os
import pathlib
import subprocess
import sys
import tempfile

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
            print("HONG ", ten, "->", type(e).__name__, str(e)[:400])
        return f
    return dec


import doc_luau as D  # noqa: E402
import lune_chay  # noqa: E402


def tam(noi_dung):
    d = tempfile.mkdtemp()
    p = os.path.join(d, "t.luau")
    with open(p, "w", encoding="utf8", newline="\n") as f:
        f.write(noi_dung)
    return p


def phai_loi(noi_dung, *chua, timeout=60):
    try:
        D.doc_file(tam(noi_dung), timeout=timeout)
    except D.LoiLuau as e:
        for c in chua:
            assert c in str(e), "thiếu %r trong %r" % (c, str(e))
        return
    raise AssertionError("không ném LoiLuau")


@ca("loi_dong_2")
def _():
    phai_loi("return {a = 1,\n b = }", "dòng 2")


@ca("loi_dong_phieu_that")
def _():
    phai_loi("local function phieu(x) return {y = x} end\n\nreturn {\n  phieu(,\n}", "dòng 4")


@ca("chan_game")
def _():
    phai_loi("return {x = game.Workspace}", "dòng 1")


@ca("chan_os_execute")
def _():
    phai_loi("local x = os.execute('x')\nreturn {}", "dòng 1")


@ca("chan_require")
def _():
    phai_loi("local m = require('x')\nreturn {}", "dòng 1")


@ca("sandbox_kin")
def _():
    for x in ('require("@lune/fs")', 'require("@lune/process")', "getfenv()", 'loadstring("return 1")',
              "debug.info(1, 'l')", "os.clock()", "print(1)", "pcall(error)", "_G.x", "coroutine.create(print)",
              "newproxy()", "buffer.create(1)"):
        phai_loi("local x = 0\nlocal y = %s" % x + "\nreturn {}", "dòng 2")


@ca("vong_lap_vo_han_timeout")
def _():
    phai_loi("while true do end\nreturn {}", "quá", timeout=3)


@ca("bang_vong")
def _():
    phai_loi("local t = {}\nt.self = t\nreturn {a = t}", "shot.a.self", "vòng")


@ca("bang_dung_lai_khong_phai_vong")
def _():
    assert D.doc_file(tam("local c = {1}\nreturn {a = c, b = c}")) == {"a": [1], "b": [1]}


@ca("ham_lam_gia_tri")
def _():
    phai_loi("return {f = function() end}", "f")
    phai_loi("local function h() end\nreturn {a = {b = {1, {g = h}}}}", "shot.a.b[2].g")


@ca("khoa_hon_hop")
def _():
    phai_loi("return {1, 2, x = 3}")


@ca("khoa_so_le")
def _():
    phai_loi("return {[1] = 'a', [3] = 'c'}")


@ca("khong_return_bang")
def _():
    phai_loi("return 5")


@ca("bang_rong_la_list")
def _():
    assert D.doc_file(tam("return {may = {}, vai = {}}")) == {"may": [], "vai": []}


@ca("duong_dau_cach_chu_viet")
def _():
    d = tempfile.mkdtemp(prefix="thư mục có dấu ")
    p = os.path.join(d, "bối cảnh thử.luau")
    with open(p, "w", encoding="utf8", newline="\n") as f:
        f.write('return { ten = "Gà đẹp", n = 3, f = 1.571 }')
    assert D.doc_file(p) == {"ten": "Gà đẹp", "n": 3, "f": 1.571}


@ca("thieu_lune")
def _():
    code = ("import sys; sys.path.insert(0, %r); import lune_chay\n"
            "try:\n lune_chay.tim()\nexcept FileNotFoundError as e:\n print(e)\n sys.exit(0)\nsys.exit(3)\n") % str(GOC / "tools" / "v32di")
    env = {"LUNE": "Z:/khong_co.exe", "PATH": "", "LOCALAPPDATA": "Z:/gia", "SYSTEMROOT": os.environ.get("SYSTEMROOT", "")}
    r = subprocess.run([sys.executable, "-I", "-X", "utf8", "-c", code], env=env, capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout + r.stderr
    for c in ("LUNE", "PATH", "Z:/gia"):
        assert c in r.stdout, "thiếu %r trong %r" % (c, r.stdout)


if loi:
    print("\nHỎNG %d ca: %s" % (len(loi), ", ".join(loi)))
    sys.exit(1)
print("\nĐẠT hết")
