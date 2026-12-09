"""V3.2_Di T10 · kiểm mã mặt → ảnh trên VAI THẬT, gắn trước K4 (cổng: k4 xong chặn nếu chưa qua).
Gốc lỗi T9: DV.mat gọi TFE.ma (TFE chung không có) -> lỗi bị pcall nuốt -> mặt không bao giờ đặt, ra mặt mặc định
(đã sửa ở direct/dien.luau). Bước này chứng minh từng cặp (vai, mã) trong shot.luau ra đúng biểu cảm.

Dùng:
  1) python -I -X utf8 tools/v32di/kiem_mat.py <tập> ds      -> <tập>/di/kiem_mat/ds.json + mong_doi.md (mã -> tên, cảm xúc)
  2) bật chup_nhanh vào <tập>/di/kiem_mat/anh, rồi Studio:
       _G.DF_NAP("tools/v32di/kiem_mat.luau").chup(vai_models, "<tập>", 8895)
     ảnh: <vai>-<mã>_0.60.jpg (cận mặt, máy đặt trước đầu)
  3) python -I -X utf8 tools/v32di/luoi_di.py <tập>/di/kiem_mat/anh <tập>/di/kiem_mat/to.jpg
     (mỗi "shot" của lưới là một cặp vai-mã: luoi_di lấy đủ vì mỗi cặp chỉ 1 ảnh)
  4) agent cham-ab đọc to.jpg + mong_doi.md, ghi <tập>/di/kiem_mat/phieu.jsonl, mỗi dòng
       {"cap": "B-06", "ma_o": "ab12", "khop": true|false, "thay": "mặt buồn rưng rưng"}
  5) python -I -X utf8 tools/v32di/kiem_mat.py <tập> xong    -> thoát 0 khi mọi cặp có dòng, khop=true, mã ô đúng
"""
import json, pathlib, re, sys

GOC = pathlib.Path(__file__).resolve().parents[2]
BANG = GOC / "tools" / "mat_dong" / "tfe_chung" / "bang_mat_ngan.md"


def bang_mat():
    r = {}
    for l in BANG.read_text(encoding="utf8").splitlines():
        m = re.match(r"\|\s*(\d\d)\s*\|\s*([^|]+)\|\s*(\d)\s*\|\s*([^|]+)\|", l)
        if m:
            r[m.group(1)] = {"ten": m.group(2).strip(), "muc": int(m.group(3)), "cam_xuc": m.group(4).strip()}
    return r


def doc_cap(shot_luau):
    """-> [(vai, mã)] theo thứ tự xuất hiện trong mọi khối mat = {{t, "mã"}, ...} của shot.luau"""
    s = shot_luau.read_text(encoding="utf8")
    cap = []
    # vai: ["A"] = { ... } hoặc A = { dt = ...
    for m in re.finditer(r"""(?:\[\s*["'](\w+)["']\s*\]|\b(\w+))\s*=\s*\{\s*dt\s*=""", s):
        ten = m.group(1) or m.group(2)
        k = s.find("mat =", m.end())
        if k < 0:
            continue
        d, j = 0, s.find("{", k)
        st = j
        while j < len(s):
            if s[j] == "{": d += 1
            elif s[j] == "}":
                d -= 1
                if d == 0: break
            j += 1
        for x in re.finditer(r"""\{\s*[\d.]+\s*,\s*["'](\d+)["']\s*\}""", s[st:j + 1]):
            c = (ten, x.group(1).zfill(2))
            if c not in cap:
                cap.append(c)
    return cap


def ds(tap):
    di = tap / "di"
    cap = doc_cap(di / "shot.luau")
    b = bang_mat()
    km = di / "kiem_mat"
    (km / "anh").mkdir(parents=True, exist_ok=True)
    (km / "ds.json").write_text(json.dumps([{"vai": v, "ma": m} for v, m in cap], ensure_ascii=False, indent=1), encoding="utf8")
    L = ["# Mặt mong đợi (kiểm mã → ảnh trên vai thật)", "",
         "Mỗi ô lưới tên `<vai>-<mã>`. Ô KHỚP khi biểu cảm thấy được đúng cột Cảm xúc; mặt cười/mặc định cho mã buồn/mệt là SAI; mặt trống (không mắt) là SAI.", "",
         "| Ô | Tên mã | Cảm xúc phải thấy |", "|---|---|---|"]
    for v, m in cap:
        x = b.get(m, {"ten": "?", "cam_xuc": "mã không có trong bảng"})
        L.append("| %s-%s | %s | %s |" % (v, m, x["ten"], x["cam_xuc"]))
    (km / "mong_doi.md").write_text("\n".join(L) + "\n", encoding="utf8")
    lo = [m for _, m in cap if m not in b]
    print("kiem_mat ds: %d cặp vai-mã -> %s" % (len(cap), km / "ds.json"))
    for m in lo:
        print("  LỖI mã %s không có trong bảng 105 mặt" % m)
    return 1 if lo else 0


def xong(tap, in_ra=True):
    km = tap / "di" / "kiem_mat"
    try:
        cap = ["%s-%s" % (x["vai"], x["ma"]) for x in json.loads((km / "ds.json").read_text(encoding="utf8"))]
    except FileNotFoundError:
        if in_ra: print("kiem_mat: chưa có ds.json (chạy kiem_mat.py <tập> ds)")
        return 1
    try:
        ma_o = json.loads((km / "ma_o.json").read_text(encoding="utf8"))
    except FileNotFoundError:
        ma_o = {}
    ph = {}
    p = km / "phieu.jsonl"
    if p.exists():
        for l in p.read_text(encoding="utf8").splitlines():
            l = l.strip()
            if l:
                d = json.loads(l)
                ph[d.get("cap")] = d
    loi = []
    for c in cap:
        d = ph.get(c)
        if not d:
            loi.append("%s chưa soát" % c); continue
        o = ma_o.get(str(d.get("ma_o", "")).lower())
        if not o or o.get("shot") != c:
            loi.append("%s mã ô %s không khớp lưới" % (c, d.get("ma_o"))); continue
        if not d.get("khop"):
            loi.append("%s SAI: thấy %s" % (c, d.get("thay")))
    if in_ra:
        print("kiem_mat xong: %d cặp, %d lỗi -> %s" % (len(cap), len(loi), "ĐẠT" if not loi else "CHƯA ĐẠT"))
        for l in loi: print("  " + l)
    return 1 if loi else 0


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[2] not in ("ds", "xong"):
        sys.exit(__doc__)
    t = pathlib.Path(sys.argv[1])
    if not t.exists(): t = GOC / t
    sys.exit(ds(t) if sys.argv[2] == "ds" else xong(t))
