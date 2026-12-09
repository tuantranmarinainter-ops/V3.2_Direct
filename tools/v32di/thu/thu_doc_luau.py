"""V3.2_Di T23.1/T26.2 · phép thử doc_luau (lune). Chạy: python -I -X utf8 tools/v32di/thu/thu_doc_luau.py
Thoát 0 khi đạt, 1 khi có ca hỏng."""
import pathlib, sys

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


import doc_luau as D  # noqa: E402  (HỎNG ở bước 2 vì chưa có)


@ca("bang_co_ban")
def _():
    assert D.doc_bang('return { a = 1, b = { 2, 3 }, c = "x, }" }') == {"a": 1, "b": [2, 3], "c": "x, }"}


@ca("so")
def _():
    assert D.doc_bang('return { -9016, 1.571, .5 }') == [-9016, 1.571, 0.5]


@ca("chu_thich")
def _():
    v = '--[[ đầu\nfile { } ]]\nlocal x = 1 -- cuối dòng\nreturn { a = 1, -- c\n b = 2 --[[ x ]], }'
    assert D.doc_bang(v) == {"a": 1, "b": 2}


@ca("khoa_chuoi_va_logic")
def _():
    r = D.doc_bang('return { ["S01"] = true, k = false, n = nil }')
    assert r == {"S01": True, "k": False}, r  # lune: gán nil = khoá vắng


@ca("lan_mang_khoa")
def _():
    try:
        D.doc_bang('return { 5, 6, x = 1 }')
    except D.LoiLuau as e:
        assert "hỗn hợp" in str(e), str(e)
        return
    raise AssertionError("khoá lẫn mảng+chữ phải là LoiLuau")


@ca("thoat_chuoi")
def _():
    assert D.doc_bang(r'return { "a\"b\n", ' + r"'c\'d' }") == ['a"b\n', "c'd"]


@ca("phieu_va_local_function")
def _():
    van = 'local function phieu(h)\n  return { y_do = "", hanh_dong = h }\nend\nreturn { p = phieu("quét"), q = 1; r = 2 }'
    assert D.doc_bang(van) == {"p": {"y_do": "", "hanh_dong": "quét"}, "q": 1, "r": 2}


@ca("khuon_shot")
def _():
    d = D.doc_file("tools/v32di/khuon/shot.luau") if False else D.doc_file(str(GOC / "tools/v32di/khuon/shot.luau"))
    p = d["shot"][0]["phieu"]
    assert d["shot"][1]["phieu"]["hanh_dong"] == "quét"
    assert len(p) == 8 and set(p) == {"y_do", "cam_xuc", "hanh_dong", "vat_chung", "phia_truc", "co_canh", "anh_sang", "noi_sau"}


@ca("tap_bong_bay")
def _():
    d = D.doc_file(str(GOC / "tap_bong_bay_di/di/shot.luau"))
    assert len(d["shot"]) == 12, len(d["shot"])
    assert d["shot"][0]["t1"] == 4.12, d["shot"][0]["t1"]


@ca("loi_cu_phap")
def _():
    try:
        D.doc_bang("return { a = }")
    except D.LoiLuau as e:
        assert isinstance(e, ValueError) and "dòng" in str(e), str(e)
        return
    raise AssertionError("không ném LoiLuau")


@ca("khoa_bang_khong_hashable_la_loi_luau")
def _():
    for van in ("return { [{}] = 1 }", "return { [{1}] = 1 }", "return { shot = { [{ a = 1 }] = 2 } }"):
        try:
            D.doc_bang(van)
        except D.LoiLuau as e:
            assert "dòng" in str(e), str(e)
        else:
            raise AssertionError("không ném LoiLuau: " + van)


print("THU doc_luau", "DAT" if not loi else "HONG", len(loi))
sys.exit(0 if not loi else 1)
