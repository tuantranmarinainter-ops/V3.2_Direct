"""V3.2_Di T23.2 · K1: luật máy rẻ cho shot.luau (cấu trúc K1-01..06).
T23.3 thêm luật nhịp (K1-07..13), sinh_khung và CLI."""
import math, os, sys

O_PHIEU = ["y_do", "cam_xuc", "hanh_dong", "vat_chung", "phia_truc", "co_canh", "anh_sang", "noi_sau"]


def _loi(ma, shot, mo_ta):
    return {"ma": ma, "muc": "CHAN", "shot": shot, "mo_ta": mo_ta}


def kiem_cau_truc(bang, ng=None):
    """bang: dict từ doc_luau.doc_file. ng: {"k1_dung_sai": ...} (None thì đọc nguong.json)."""
    if ng is None:
        import chay_di
        ng = {"k1_dung_sai": chay_di._ng("k1_dung_sai", 0.05)}
    ds = ng.get("k1_dung_sai", 0.05)
    ra = []
    if not isinstance(bang, dict):
        return [_loi("K1-01", "", "sai kiểu: bảng shot.luau không phải dict (%s)" % type(bang).__name__)]
    ds_shot = bang.get("shot")
    if ds_shot is None or ds_shot == []:
        return [_loi("K1-01", "", "shot.luau không có shot nào")]
    if not isinstance(ds_shot, list):
        return [_loi("K1-01", "", "sai kiểu: 'shot' không phải danh sách (%s)" % type(ds_shot).__name__)]
    vai_dung = bang.get("vai_dung")
    if vai_dung is not None and not isinstance(vai_dung, (dict, list, tuple)):
        ra.append(_loi("K1-05", "", "vai_dung sai kiểu (%s)" % type(vai_dung).__name__))
        vai_dung = None
    thay = set()
    for i, s in enumerate(ds_shot):
        if not isinstance(s, dict):
            ra.append(_loi("K1-04", "", "shot thứ %d sai kiểu (%s), cần dict" % (i + 1, type(s).__name__)))
            continue
        sid = s.get("id")
        if sid is None or sid == "":
            ra.append(_loi("K1-04", "", "thiếu id shot thứ %d" % (i + 1)))
            sid = ""
        elif not isinstance(sid, str):
            ra.append(_loi("K1-04", "", "id shot thứ %d sai kiểu (%s)" % (i + 1, type(sid).__name__)))
            sid = ""
        ten = sid or "#%d" % (i + 1)
        if sid:
            if sid in thay:
                ra.append(_loi("K1-02", sid, "id shot trùng: %s" % sid))
            thay.add(sid)
        t0, t1 = s.get("t0"), s.get("t1")
        if not isinstance(t0, (int, float)) or not isinstance(t1, (int, float)) or t1 <= t0:
            ra.append(_loi("K1-03", sid, "shot %s có t1 (%s) <= t0 (%s)" % (ten, t1, t0)))
            t0 = t1 = None
        phieu = s.get("phieu")
        if phieu is None:
            phieu = {}
        if not isinstance(phieu, dict):
            ra.append(_loi("K1-04", sid, "shot %s: phieu sai kiểu (%s), cần dict" % (ten, type(phieu).__name__)))
        else:
            for o in O_PHIEU:
                v = phieu.get(o)
                if not isinstance(v, str) or not v.strip():
                    ra.append(_loi("K1-04", sid, "shot %s: ô phiếu '%s' rỗng hoặc thiếu" % (ten, o)))
        vais = s.get("vai")
        if vais is None or vais == []:  # doc_luau đọc `{}` rỗng thành list
            vais = {}
        if not isinstance(vais, dict):
            ra.append(_loi("K1-05", sid, "shot %s: vai sai kiểu (%s), cần dict" % (ten, type(vais).__name__)))
            continue
        for vai, d in vais.items():
            if vai_dung is not None and vai not in vai_dung:
                ra.append(_loi("K1-05", sid, "shot %s: vai '%s' không có trong vai_dung" % (ten, vai)))
            if t0 is None or not isinstance(d, dict):
                continue
            dt = d.get("dt") or []
            if not isinstance(dt, (list, tuple)):
                ra.append(_loi("K1-06", sid, "shot %s: vai %s, dt sai kiểu (%s)" % (ten, vai, type(dt).__name__)))
                continue
            for cap in dt:
                if not isinstance(cap, (list, tuple)) or len(cap) < 2 or not isinstance(cap[1], (int, float)):
                    ra.append(_loi("K1-06", sid, "shot %s: vai %s, cặp dt sai dạng: %r" % (ten, vai, cap)))
                    continue
                tv = cap[1]
                if not (t0 - ds <= tv <= t1):
                    ra.append(_loi("K1-06", sid, "shot %s: vai %s, dt '%s' vào lúc %s ngoài [%s, %s]"
                                   % (ten, vai, cap[0], tv, round(t0 - ds, 3), t1)))
    return ra


# ---------------- T23.3: luật nhịp theo cau.json ----------------
NG_MAC_DINH = {"k1_dung_sai": 0.05, "k1_giay_moi_shot": 1.7, "k1_shot_min": 0.6, "k1_shot_max": 3.5, "k1_shot_dau_max": 1.5,
               "k1_cach_ngang_dau": 1.2, "k1_dau_stud": 1.36}
_EPS = 1e-9
BO_PHAT = frozenset({"p1", "p2", "p3", "h1", "h2", "h3"})  # bộ hiệu ứng phat_vfx.luau phát được (khớp KHO_SO_KHUC trong phat_vfx.luau)
NEO_KHONG_VAI = frozenset({"khung", "man"})  # neo của mục lục không cần vai
_DUNG_SAI_SAU = 0.05  # stud: hai vai lệch độ sâu ≤ mức này coi là cùng độ sâu (K1-21)


def _so(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _ngv(ng, khoa):
    v = ng.get(khoa) if isinstance(ng, dict) else None
    return v if _so(v) else NG_MAC_DINH[khoa]


def _bao(ma, shot, mo_ta, cau=None, muc="BAO"):
    d = {"ma": ma, "muc": muc, "shot": shot, "mo_ta": mo_ta}
    if cau is not None:
        d["cau"] = cau
    return d


def _cau_hop_le(cau):
    """-> list [(so_cau, t0, t1)] sắp theo t0, hoặc None nếu thiếu/rỗng/sai dạng."""
    if not isinstance(cau, list) or not cau:
        return None
    ra = []
    for i, c in enumerate(cau):
        if not isinstance(c, dict) or not _so(c.get("t0")) or not _so(c.get("t1")) or c["t1"] < c["t0"]:
            return None
        n = c.get("cau")
        ra.append((n if _so(n) else i + 1, float(c["t0"]), float(c["t1"])))
    ra.sort(key=lambda x: x[1])
    return ra


def kiem_nhip(bang, cau, dai_s, ng):
    """Luật nhịp K1-07..13. cau: list [{cau,t0,t1}] đọc từ cau.json; dai_s: độ dài phim (giây)."""
    ds = _ngv(ng, "k1_dung_sai")
    gm = _ngv(ng, "k1_giay_moi_shot")
    smin, smax, sdau = _ngv(ng, "k1_shot_min"), _ngv(ng, "k1_shot_max"), _ngv(ng, "k1_shot_dau_max")
    cs = _cau_hop_le(cau)
    if cs is None:
        return [_loi("K1-10", "", "thiếu cau.json (hoặc rỗng/sai dạng), chạy giọng trước")]
    if not _so(dai_s) or dai_s <= 0:
        return [_loi("K1-08", "", "độ dài phim dai_s không hợp lệ: %r" % (dai_s,))]
    ds_shot = bang.get("shot") if isinstance(bang, dict) else None
    if not isinstance(ds_shot, list):
        return []  # K1-01 của kiem_cau_truc đã báo
    ra, sh = [], []
    for i, s in enumerate(ds_shot):
        if isinstance(s, dict) and _so(s.get("t0")) and _so(s.get("t1")) and s["t1"] > s["t0"]:
            sid = s.get("id")
            sh.append((float(s["t0"]), float(s["t1"]), sid if isinstance(sid, str) and sid else "#%d" % (i + 1)))
    if not sh:
        return []
    sh.sort(key=lambda x: x[0])
    for a, b in zip(sh, sh[1:]):
        d = b[0] - a[1]
        if abs(d) > ds + _EPS:
            ra.append(_loi("K1-07", b[2], "%s giữa %s và %s: %.3f s (dung sai %.3f)"
                           % ("hở" if d > 0 else "chồng", a[2], b[2], abs(d), ds)))
    if abs(sh[0][0]) > ds + _EPS:
        ra.append(_loi("K1-08", sh[0][2], "phim không phủ đầu: shot đầu %s bắt đầu %.3f s, cần 0" % (sh[0][2], sh[0][0])))
    if abs(sh[-1][1] - dai_s) > ds + _EPS:
        ra.append(_loi("K1-08", sh[-1][2], "phim không phủ tới cuối: shot cuối %s kết thúc %.3f s, cần %.3f" % (sh[-1][2], sh[-1][1], dai_s)))
    for k, (n, t0, t1) in enumerate(cs):
        w1 = cs[k + 1][1] if k + 1 < len(cs) else float(dai_s)
        lo = -math.inf if k == 0 else t0 - ds - _EPS  # câu đầu: nhận mọi shot bắt đầu trước nó (phim phủ từ 0)
        co = [x for x in sh if lo <= x[0] < w1 - ds - _EPS]
        can = math.ceil((t1 - t0) / gm - 1e-9)
        if not co:
            ra.append(_loi("K1-09", "", "câu %s [%.3f, %.3f) không có shot nào" % (n, t0, w1)))
            ra[-1]["cau"] = n
        elif len(co) < can:
            ra.append(_bao("K1-11", "", "câu %s nói %.2f s cần ít nhất %d shot (mỗi %.1f s), đang có %d" % (n, t1 - t0, can, gm, len(co)), n))
    for t0, t1, sid in sh:
        d = t1 - t0
        if d < smin - _EPS or d > smax + _EPS:
            ra.append(_bao("K1-12", sid, "shot %s dài %.3f s, ngoài khoảng %.1f-%.1f s" % (sid, d, smin, smax)))
    d0 = sh[0][1] - sh[0][0]
    if d0 > sdau + _EPS:
        ra.append(_bao("K1-13", sh[0][2], "shot đầu %s dài %.3f s, quá %.1f s (cần móc mở sớm)" % (sh[0][2], d0, sdau)))
    return ra


# ---------------- T24.2: luật mã (mẫu máy, vfx, dạng khối mẫu) K1-14..18, K1-20 ----------------
def _ds_dict(x):
    """doc_luau đọc `{}` rỗng thành list rỗng: coi như dict rỗng."""
    return {} if x == [] or x is None else x


def _gan(ten, ds):
    """Gợi ý tên gần đúng nếu strip/lower trùng một tên trong ds."""
    if not isinstance(ten, str):
        return ""
    k = ten.strip().lower()
    for d in sorted(ds):
        if d.lower() == k:
            return " (ý là '%s'?)" % d
    return ""


def _kiem_dung_duoc_may(s, sid, ten, mid, mm, vais, vd, khoi, kho):
    """Các điều kiện sinh_may.py cần để dựng máy từ may_mau; thiếu thì shot bị bỏ -> K1-15 CHẶN."""
    ra = []

    def hong(ly):
        ra.append(_loi("K1-15", sid, "shot %s: mẫu máy '%s' không dựng được: %s" % (ten, mid, ly)))

    v = mm.get("vai")
    if v is None and mid not in kho.get("can_vai", ()):
        ung = sorted(k for k, d in vais.items() if isinstance(d, dict) and _duong_hop_le(d.get("duong")))
        if not ung:
            hong("không vai nào trong shot có duong hợp lệ để đặt máy mặc định")
            return ra
        v = ung[0]
    elif not isinstance(v, str) or v not in vais:
        ra.append(_loi("K1-15", sid, "shot %s: mẫu máy '%s' cần vai, nhưng vai %r không có trong shot.vai (%s)"
                       % (ten, mid, v, ", ".join(sorted(vais)) or "rỗng")))
        return ra
    elif not _duong_hop_le(vais[v].get("duong") if isinstance(vais[v], dict) else None):
        ra.append(_loi("K1-15", sid, "shot %s: mẫu %s cần đường của vai %s (vai.duong thiếu, rỗng hoặc sai kiểu)" % (ten, mid, v)))
        return ra
    vv = vd.get(v)
    g = vv.get("dang") if isinstance(vv, dict) else None
    if not isinstance(g, str) or g not in khoi:
        hong("vai %s thiếu dang hoặc dang ngoài 4 khối mẫu (cần chiều cao khối)" % v)
    p = mm.get("p")
    if p is not None and p != [] and not isinstance(p, dict):
        hong("p phải là dict tham số mẫu, gặp %s" % type(p).__name__)
    return ra


def kiem_ma(bang, kho, ng=None):
    """kho = {"may": id->mẫu, "can_vai": set, "khoi": {dạng: ...}, "vfx": id->mục (bản giữ), "vfx_du": id->mục (tuỳ chọn, bản đủ)}."""
    ds = _ngv(ng or {}, "k1_dung_sai")
    ra = []
    if not isinstance(bang, dict):
        return ra
    khoi = kho.get("khoi") or {}
    vd = _ds_dict(bang.get("vai_dung"))
    if isinstance(vd, dict):
        for ten, d in vd.items():
            if not isinstance(d, dict) or "dang" not in d:
                continue
            g = d["dang"]
            if not isinstance(g, str) or g not in khoi:
                ra.append(_loi("K1-18", "", "vai_dung[%s].dang %r không thuộc 4 khối mẫu (%s)%s"
                               % (ten, g, ", ".join(sorted(khoi)), _gan(g, khoi))))
    ds_shot = bang.get("shot")
    if not isinstance(ds_shot, list):
        return ra
    for i, s in enumerate(ds_shot):
        if not isinstance(s, dict):
            continue
        sid = s.get("id") if isinstance(s.get("id"), str) and s.get("id") else ""
        ten = sid or "#%d" % (i + 1)
        t0, t1 = s.get("t0"), s.get("t1")
        vais = _ds_dict(s.get("vai"))
        vais = vais if isinstance(vais, dict) else {}
        mm = s.get("may_mau")
        if mm is not None:
            if not isinstance(mm, dict):
                ra.append(_loi("K1-14", sid, "shot %s: may_mau sai kiểu (%s), cần dict {id, vai, p}" % (ten, type(mm).__name__)))
            else:
                mid = mm.get("id")
                if not isinstance(mid, str) or mid not in kho.get("may", {}):
                    ra.append(_loi("K1-14", sid, "shot %s: may_mau.id %r không có trong 50 mẫu máy%s" % (ten, mid, _gan(mid, kho.get("may", {})))))
                elif not (isinstance(s.get("may"), (dict, list, tuple)) and len(s.get("may")) >= 1):  # có may tay thì sinh_may không dùng
                    ra += _kiem_dung_duoc_may(s, sid, ten, mid, mm, vais, vd if isinstance(vd, dict) else {}, khoi, kho)
            may = s.get("may")
            if isinstance(may, (dict, list, tuple)) and len(may) >= 1:
                ra.append(_bao("K1-20", sid, "shot %s có cả may và may_mau: may tay thắng, bỏ may_mau" % ten))
        vf = s.get("vfx")
        if vf is None:
            continue
        if not isinstance(vf, (list, tuple)):
            ra.append(_loi("K1-16", sid, "shot %s: vfx sai kiểu (%s), cần danh sách" % (ten, type(vf).__name__)))
            continue
        for e in vf:
            if not isinstance(e, dict):
                ra.append(_loi("K1-16", sid, "shot %s: mục vfx sai kiểu (%s), cần dict {ma, vai, tu, den}" % (ten, type(e).__name__)))
                continue
            ma = e.get("ma")
            if not isinstance(ma, str) or ma not in kho.get("vfx", {}):
                chua = isinstance(ma, str) and ma in (kho.get("vfx_du") or {})
                goi_y = ""
                if isinstance(ma, str) and "." not in ma:
                    kq = sorted(k for k in kho.get("vfx", {}) if k.split(".", 1)[-1] == ma)
                    goi_y = " (thiếu tiền tố bộ, ý là %s?)" % ", ".join("'%s'" % k for k in kq) if kq else ""
                ra.append(_loi("K1-16", sid, "shot %s: vfx '%s' %s%s" % (ten, ma, "chưa duyệt (có trong mục lục đủ, không có trong kho giữ)" if chua else "không có trong kho hiệu ứng đã duyệt", goi_y)))
            else:
                bo = ma.split(".", 1)[0]
                if bo not in BO_PHAT:
                    ra.append(_bao("K1-22", sid, "shot %s: mã %s đã duyệt nhưng bộ %s chưa nối phat_vfx (chỉ phát được %s)" % (ten, ma, bo, ", ".join(sorted(BO_PHAT)))))
                neo = (kho["vfx"][ma] or {}).get("neo") if isinstance(kho["vfx"][ma], dict) else None
                vv = e.get("vai")
                if neo not in NEO_KHONG_VAI:
                    if not isinstance(vv, str) or not isinstance(vd, dict) or vv not in vd:
                        ra.append(_loi("K1-16", sid, "shot %s: vfx '%s' vai %r không có trong vai_dung (neo %s cần vai)" % (ten, ma, vv, neo)))
            if _so(t0) and _so(t1):
                for k in ("tu", "den"):
                    v = e.get(k)
                    if _so(v) and not (t0 - ds - _EPS <= v <= t1 + ds + _EPS):
                        ra.append(_bao("K1-17", sid, "shot %s: vfx '%s' %s=%s ngoài [%s, %s]" % (ten, ma, k, v, round(t0 - ds, 3), round(t1 + ds, 3))))
    return ra


# ---------------- T24.3: xếp vai theo 4 khối mẫu K1-19 (chồng), K1-21 (che/lệch đầu) ----------------
def _duong_hop_le(dg):
    """-> list [(t, x, z)] sắp theo t, hoặc None nếu thiếu/rỗng/sai dạng (K1-15 đã lo)."""
    if not isinstance(dg, (list, tuple)) or not dg:
        return None
    ra = []
    for p in dg:
        if not isinstance(p, (list, tuple)) or len(p) < 3 or not all(_so(v) for v in p[:3]):
            return None
        ra.append((float(p[0]), float(p[1]), float(p[2])))
    ra.sort(key=lambda a: a[0])
    return ra


def _vi_tri(dg, t):
    """Nội suy tuyến tính (x, z) theo t, kẹp hai đầu."""
    if t <= dg[0][0] or len(dg) == 1:
        return dg[0][1], dg[0][2]
    if t >= dg[-1][0]:
        return dg[-1][1], dg[-1][2]
    for a, b in zip(dg, dg[1:]):
        if a[0] <= t <= b[0]:
            k = 0.0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k
    return dg[-1][1], dg[-1][2]


def _xyz(v):
    if isinstance(v, dict):
        v = [v.get("x"), v.get("y"), v.get("z")]
    if isinstance(v, (list, tuple)) and len(v) >= 3 and all(_so(c) for c in v[:3]):
        return float(v[0]), float(v[1]), float(v[2])
    return None


def _may_dau(s):
    """(pos, nhin) của key đầu shot.may, hoặc None (rỗng, chỉ may_mau, sai dạng)."""
    may = s.get("may")
    if isinstance(may, dict):
        may = [may]
    if not isinstance(may, (list, tuple)) or not may or not isinstance(may[0], dict):
        return None
    pos, nhin = _xyz(may[0].get("pos")), _xyz(may[0].get("nhin"))
    return (pos, nhin) if pos and nhin else None


def kiem_xep_vai(bang, khoi, ng=None):
    """K1-19 CHAN: hai vai chồng nhau (tâm cách < r1 + r2, r = max(rong, sau)/2 của khối mẫu).
    K1-21 BAO: đầu vai xa bị vai gần che/lệch dưới k1_cach_ngang_dau x k1_dau_stud theo phương ngang khung máy.
    Mẫu tại t0, giữa, t1 của shot; mỗi cặp vai báo 1 lần mỗi mã (thời điểm đầu tiên)."""
    ng = ng or {}
    cach = _ngv(ng, "k1_cach_ngang_dau")
    dau = _ngv(ng, "k1_dau_stud")
    ra = []
    if not isinstance(bang, dict) or not isinstance(khoi, dict):
        return ra
    vd = _ds_dict(bang.get("vai_dung"))
    vd = vd if isinstance(vd, dict) else {}
    ds_shot = bang.get("shot")
    if not isinstance(ds_shot, list):
        return ra
    for i, s in enumerate(ds_shot):
        if not isinstance(s, dict):
            continue
        sid = s.get("id") if isinstance(s.get("id"), str) and s.get("id") else ""
        ten = sid or "#%d" % (i + 1)
        t0, t1 = s.get("t0"), s.get("t1")
        if not _so(t0) or not _so(t1) or t1 <= t0:
            continue
        ts0 = [float(t0), (t0 + t1) / 2.0, float(t1)]
        vais = _ds_dict(s.get("vai"))
        vais = vais if isinstance(vais, dict) else {}
        co = {}
        for v, d in vais.items():
            if not isinstance(d, dict):
                continue
            dg = _duong_hop_le(d.get("duong"))
            vv = vd.get(v)
            g = vv.get("dang") if isinstance(vv, dict) else None
            kh = khoi.get(g) if isinstance(g, str) else None
            if dg is None or not isinstance(kh, dict) or not _so(kh.get("cao")) or not _so(kh.get("rong")) or not _so(kh.get("sau")):
                continue
            co[v] = (dg, kh)
        if len(co) < 2:
            continue
        cam = _may_dau(s)
        for a, b in ((x, y) for k, x in enumerate(sorted(co)) for y in sorted(co)[k + 1:]):
            (da, ka), (db, kb) = co[a], co[b]
            ra_, rb_ = max(ka["rong"], ka["sau"]) / 2.0, max(kb["rong"], kb["sau"]) / 2.0
            da19 = da21 = False
            ts = sorted(set(ts0 + [p[0] for p in da + db if t0 <= p[0] <= t1]))  # M4: thêm mọi t khoá duong của hai vai
            mau_t = [_g(t) for t in ts]
            for ti, t in enumerate(ts):
                xa, za = _vi_tri(da, t)
                xb, zb = _vi_tri(db, t)
                if not da19:
                    d = math.hypot(xa - xb, za - zb)
                    if d < ra_ + rb_ - _EPS:
                        da19 = True
                        ra.append(_loi("K1-19", sid, "shot %s: vai %s và %s chồng nhau lúc %s s (tâm cách %.2f stud < %.2f)"
                                       % (ten, a, b, mau_t[ti], d, ra_ + rb_)))
                if cam is not None and not da21:
                    (px, _py, pz), (nx, _ny, nz) = cam
                    fx, fz = nx - px, nz - pz
                    n = math.hypot(fx, fz)
                    if n <= _EPS:
                        continue
                    fx, fz = fx / n, fz / n
                    rx, rz = -fz, fx  # vector phải của máy trên mặt ngang (x phải, z ra trước)
                    sa = ((xa - px) * fx + (za - pz) * fz, (xa - px) * rx + (za - pz) * rz)
                    sb = ((xb - px) * fx + (zb - pz) * fz, (xb - px) * rx + (zb - pz) * rz)
                    if sa[0] <= 0 or sb[0] <= 0 or abs(sa[0] - sb[0]) <= _DUNG_SAI_SAU:
                        continue  # ngoài tầm nhìn, hoặc cùng độ sâu (không có vai nào ở sau)
                    ngang = abs(sa[1] - sb[1])
                    if ngang < cach * dau - _EPS:
                        xa_sau = sa[0] > sb[0]
                        xa_ten, gan_ten = (a, b) if xa_sau else (b, a)
                        da21 = True
                        ra.append(_bao("K1-21", sid, "shot %s: đầu %s bị %s che/lệch dưới %s đầu lúc %s s (cách ngang %.2f stud < %.2f)"
                                       % (ten, xa_ten, gan_ten, ("%g" % cach).replace(".", ","), mau_t[ti], ngang, cach * dau)))
    return ra


def _co_o_moi(bang):
    """True nếu bảng dùng ô mới (may_mau/vfx khác rỗng ở ít nhất 1 shot) hoặc vai_dung có dang (cần khối mẫu)."""
    if not isinstance(bang, dict):
        return False
    vd = bang.get("vai_dung")
    if isinstance(vd, dict) and any(isinstance(d, dict) and "dang" in d for d in vd.values()):
        return True
    ds = bang.get("shot")
    for s in ds if isinstance(ds, list) else []:
        if isinstance(s, dict) and (s.get("may_mau") not in (None, [], {}) or s.get("vfx") not in (None, [], {})):
            return True
    return False


def loi_doc_kho(bang, e):
    """Không đọc được kho V4.2: CHẶN chỉ khi bảng cần kho (ô mới hoặc dang), không thì BÁO bỏ kiểm."""
    if _co_o_moi(bang):
        return _loi("K1-00", "", "không đọc được kho V4.2: %s" % e)
    return _bao("K1-00", "", "bỏ kiểm kho V4.2: %s (bảng không dùng may_mau/vfx/dang)" % e)


def _chu_thich_khuon():
    f = os.path.join(os.path.dirname(os.path.abspath(__file__)), "khuon", "shot.luau")
    with open(f, encoding="utf-8") as fh:
        van = fh.read().replace("\r\n", "\n")
    i = van.index("]]")
    return van[:i + 2]


def _g(x):
    return ("%.3f" % x).rstrip("0").rstrip(".") if x != int(x) else str(int(x))


def sinh_khung(cau, dai_s, ng):
    """Văn bản Luau shot.luau khung: mỗi câu chia đều cửa sổ của nó thành ceil(giây/1,7) shot, phiếu rỗng, vai/may rỗng."""
    gm = _ngv(ng, "k1_giay_moi_shot")
    cs = _cau_hop_le(cau)
    if cs is None:
        raise ValueError("cau.json thiếu hoặc sai dạng, không sinh được khung (chạy giọng trước)")
    if not _so(dai_s) or dai_s <= cs[-1][1]:
        raise ValueError("dai_s (%r) phải lớn hơn thời điểm bắt đầu câu cuối (%s), không sinh được khung" % (dai_s, _g(cs[-1][1])))
    dong, n_shot = [], 0
    for k, (n, t0, t1) in enumerate(cs):
        w0 = 0.0 if k == 0 else t0
        w1 = cs[k + 1][1] if k + 1 < len(cs) else float(dai_s)
        m = max(1, math.ceil((t1 - t0) / gm - 1e-9))
        mốc = [round(w0 + (w1 - w0) * j / m, 3) for j in range(m)] + [round(w1, 3)]
        for j in range(m):
            n_shot += 1
            dong.append('\t\t{ id = "S%02d", t0 = %s, t1 = %s, phieu = phieu(""), vai = {}, may = {} },' % (n_shot, _g(mốc[j]), _g(mốc[j + 1])))
    return (_chu_thich_khuon() + "\nlocal function phieu(hanh_dong)\n"
            "\treturn { y_do = \"\", cam_xuc = \"\", hanh_dong = hanh_dong or \"\", vat_chung = \"\", phia_truc = \"\", co_canh = \"\", anh_sang = \"\", noi_sau = \"\" }\n"
            "end\nreturn {\n\tfps = 24, dai_s = %s,\n\tshot = {\n%s\n\t},\n}\n" % (_g(float(dai_s)), "\n".join(dong)))


def _dong_in(l):
    muc = "CHẶN" if l["muc"] == "CHAN" else "BÁO"
    cho = ("câu %s" % l["cau"]) if l.get("cau") is not None else (l.get("shot") or "-")
    return "%s %s %s: %s" % (muc, l["ma"], cho, l["mo_ta"])


def _dai_s(tap, shots, cau):
    """dai_s: tap.json khoá dai_s nếu là số > 0; không thì t1 lớn nhất của shot, không có shot thì của câu."""
    import json
    try:
        with open(os.path.join(tap, "tap.json"), encoding="utf-8") as f:
            v = json.load(f).get("dai_s")
        if _so(v) and v > 0:
            return float(v)
    except Exception:  # noqa
        pass
    shots = shots if isinstance(shots, list) else []
    cau = cau if isinstance(cau, list) else []
    t = [s["t1"] for s in shots if isinstance(s, dict) and _so(s.get("t1"))]
    if not t:
        t = [c["t1"] for c in cau if isinstance(c, dict) and _so(c.get("t1"))]
    return float(max(t)) if t else 0.0


def main(argv=None):
    import json
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) != 1:
        print("cách dùng: python -I -X utf8 tools/v32di/kiem_k1.py <thư mục tập>")
        return 2
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import chay_di, doc_luau
    tap = argv[0]
    di = os.path.join(tap, "di")
    ng = {k: chay_di._ng(k, v) for k, v in NG_MAC_DINH.items()}
    loi, bang = [], None
    try:
        bang = doc_luau.doc_file(os.path.join(di, "shot.luau"))
    except FileNotFoundError as e:
        if "lune" not in str(e):
            loi.append(_loi("K1-01", "", "không đọc được shot.luau: %s" % e))
        else:
            print("THIẾU LUNE: %s. Đặt biến LUNE hoặc cài lune 0.11.1 (tools/v32/kiem_luau/README.md)." % e)
            return 3
    except (doc_luau.LoiLuau, OSError, UnicodeDecodeError, ValueError, RecursionError, TypeError) as e:
        loi.append(_loi("K1-01", "", "không đọc được shot.luau: %s" % e))
    cau = None
    try:
        with open(os.path.join(di, "cau.json"), encoding="utf-8") as f:
            cau = json.load(f)
    except (OSError, ValueError):
        cau = None
    if bang is not None:
        loi += kiem_cau_truc(bang, ng)
        dai = _dai_s(tap, bang.get("shot") if isinstance(bang, dict) else None, cau)
        loi += kiem_nhip(bang, cau, dai, ng)
        try:
            import kho_v42
            kho = {"may": kho_v42.mau_may(), "can_vai": kho_v42.can_vai(), "khoi": kho_v42.khoi_mau(), "vfx": kho_v42.kho_vfx()}
            try:
                kho["vfx_du"] = kho_v42.kho_vfx_du()
            except (OSError, ValueError, KeyError):
                pass  # thiếu muc_luc.json: chỉ mất chữ "chưa duyệt"
            loi += kiem_ma(bang, kho, ng)
            loi += kiem_xep_vai(bang, kho["khoi"], ng)
        except (OSError, ValueError, KeyError, AttributeError, ImportError, SyntaxError) as e:
            loi.append(loi_doc_kho(bang, e))
    elif _cau_hop_le(cau) is None:
        loi.append(_loi("K1-10", "", "thiếu cau.json (hoặc rỗng/sai dạng), chạy giọng trước"))
    dat = not any(l["muc"] == "CHAN" for l in loi)
    with open(os.path.join(di, "k1_kiem.json"), "w", encoding="utf-8") as f:
        json.dump({"dat": dat, "loi": loi}, f, ensure_ascii=False, indent=1)
    for l in loi:
        print(_dong_in(l))
    print("K1 %s: %d lỗi (%d chặn)" % ("ĐẠT" if dat else "KHÔNG ĐẠT", len(loi), sum(1 for l in loi if l["muc"] == "CHAN")))
    return 0 if dat else 1


if __name__ == "__main__":
    sys.exit(main())
