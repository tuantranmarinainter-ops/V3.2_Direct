# V3.2_Di T27.1 · máy kiểm "đủ 774 mã có đường phát": mỗi mã trong muc_luc_giu.json phải (1) thuộc bộ có nhánh phát trong phat_vfx.luau,
# (2) có mặt trong module kho của bộ (đọc file đã tách logs/v32di/kho_vfx_luau/ bằng phân tích bảng, không cần Studio).
# Chạy: python -I -X utf8 tools/v32di/thu/thu_phat_du.py   (in `du N/774`; thiếu thì liệt kê và thoát 1)
import json, pathlib, re, sys

GOC = pathlib.Path(__file__).resolve().parents[3]
KHO = GOC / "logs/v32di/kho_vfx_luau"
PHAT = GOC / "tools/v32di/phat_vfx.luau"
sys.path.insert(0, str(GOC / "tools" / "v32di"))


def doc(ten):
    p = KHO / (ten + ".luau")
    if not p.is_file():
        sys.exit("thiếu %s (sinh lại: python -I -X utf8 tools/v32di/tach_kho_vfx.py)" % p)
    with open(p, encoding="utf8", newline="") as f:
        return f.read()


def json_chuoi(tien, n):
    s = ""
    for i in range(1, n + 1):
        m = re.search(r"\[==\[\r?\n?(.*)\]==\]", doc("%s_%d" % (tien, i)), re.S)
        s += m.group(1)
    return json.loads(s, strict=False)


def tap_ma():
    kq = {}
    p1 = json_chuoi("p1_kho", 5)["hieu_ung"]
    p3 = json_chuoi("p3_kho", 4)["hieu_ung"]
    p2 = json_chuoi("p2_kho", 3)["hieu_ung"]
    h3 = json_chuoi("h3_kho", 1)
    kq["p1"] = set(p1) if isinstance(p1, dict) else {x["ma"] for x in p1}
    kq["p3"] = set(p3) if isinstance(p3, dict) else {x["ma"] for x in p3}
    kq["p2"] = set(p2)
    kq["h3"] = set(h3) | {k[:-2] for k in h3 if k.endswith("_0")}  # flipbook: ma hoặc ma_0
    kq["h1"] = set(re.findall(r'^T\("(\w+)"', doc("h1_bang"), re.M))
    kq["h2"] = set(re.findall(r'^D\("(\w+)"', doc("h2_kho"), re.M))
    return kq


def bo_phat_luau():
    s = PHAT.read_text(encoding="utf8")
    m = re.search(r"local BO_PHAT = \{([^}]*)\}", s)
    bo = set(re.findall(r"(\w+) = true", m.group(1))) if m else set()
    # mỗi bộ phải có nhánh phát thật (nhom.<bộ>)
    return {b for b in bo if re.search(r"nhom\.%s\b" % b, s)}


def main():
    ds = json.loads((GOC / "logs/kho_vfx/muc_luc_giu.json").read_text(encoding="utf8"))
    ma = tap_ma()
    bo_ok = bo_phat_luau()
    import kiem_k1
    thieu = []
    for x in ds:
        if x["b"] not in bo_ok:
            thieu.append("%s: bộ %s chưa có nhánh phát trong phat_vfx.luau" % (x["id"], x["b"]))
        elif x["b"] not in kiem_k1.BO_PHAT:
            thieu.append("%s: bộ %s chưa có trong BO_PHAT của kiem_k1.py" % (x["id"], x["b"]))
        elif x["ma"] not in ma.get(x["b"], set()):
            thieu.append("%s: không có trong module kho %s" % (x["id"], x["b"]))
    du = len(ds) - len(thieu)
    print("du %d/%d" % (du, len(ds)))
    if thieu:
        print("\n".join(thieu))
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
