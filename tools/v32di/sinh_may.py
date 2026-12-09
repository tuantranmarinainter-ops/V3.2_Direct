"""V3.2_Di T24.4 · sinh key máy quay từ 50 mẫu SM-210 (tools/phim/mau_may.py) ra <tập>/di/may_sinh.luau.
  python -I -X utf8 tools/v32di/sinh_may.py <thư mục tập>   -> thoát 0; in số shot đã sinh + cảnh báo shot bị bỏ qua
shot.may_mau = { id, vai, p } (id là MỘT mẫu: cơ vị hoặc vận kính; p = tham số mẫu). Shot có `may` (>=1 khoá) thì may tay thắng (None).
Không có shot nào sinh được thì KHÔNG tạo may_sinh.luau (và xoá bản sinh cũ nếu có). Dữ liệu hỏng -> bỏ qua shot + cảnh báo, không văng.
Hướng vai từ yaw theo Roblox: CFrame.Angles(0, yaw, 0) quay mặt (0,0,-1) thành (-sin yaw, -cos yaw) (khớp duong của Bóng bay: yaw -1,571 đi về +x)."""
import codecs
import math
import os
import sys

_GOC = os.path.dirname(os.path.abspath(__file__))
if _GOC not in sys.path:
    sys.path.insert(0, _GOC)

CAO_MAY = 4.5  # stud TRÊN sàn của vai (y0 + CAO_MAY), không phải độ cao tuyệt đối
XA_MAY = 12.0
FOV_MAC = 50.0
DAU_STUD = 1.6
MARKER = "-- SINH bởi tools/v32di/sinh_may.py"


def _so(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool) and math.isfinite(x)


def _ds_dict(x):
    return {} if x == [] or x is None else x


def _duong(dg):
    """-> [(t, x, z, yaw)] sắp theo t, hoặc None nếu thiếu/rỗng/sai dạng."""
    if not isinstance(dg, (list, tuple)) or not dg:
        return None
    ra = []
    for p in dg:
        if not isinstance(p, (list, tuple)) or len(p) < 3 or not all(_so(v) for v in p[:3]):
            return None
        yaw = p[3] if len(p) > 3 and _so(p[3]) else 0.0
        ra.append((float(p[0]), float(p[1]), float(p[2]), float(yaw)))
    ra.sort(key=lambda a: a[0])
    return ra


def _noi_suy(dg, t):
    """(x, z, yaw) tại t, tuyến tính giữa khoá (yaw theo cung ngắn), kẹp hai đầu."""
    if t <= dg[0][0] or len(dg) == 1:
        return dg[0][1], dg[0][2], dg[0][3]
    if t >= dg[-1][0]:
        return dg[-1][1], dg[-1][2], dg[-1][3]
    for a, b in zip(dg, dg[1:]):
        if a[0] <= t <= b[0]:
            k = 0.0 if b[0] == a[0] else (t - a[0]) / (b[0] - a[0])
            dy = (b[3] - a[3] + math.pi) % (2 * math.pi) - math.pi
            return a[1] + (b[1] - a[1]) * k, a[2] + (b[2] - a[2]) * k, a[3] + dy * k
    return dg[-1][1], dg[-1][2], dg[-1][3]


def _y_san(vi_tri, ten):
    v = vi_tri.get(ten) if isinstance(vi_tri, dict) else None
    if isinstance(v, (list, tuple)) and len(v) >= 2 and _so(v[1]):
        return float(v[1])
    return 0.0


def _g(x):
    s = ("%.3f" % x).rstrip("0").rstrip(".")
    return "0" if s in ("-0", "") else s


def sinh_shot(shot, vai_dung, khoi, vi_tri=None, canh_bao=None, mm=None, bo_qua=None):
    """-> list[{t, pos, nhin, fov}] hoặc None (không có may_mau / đã có may tay / dữ liệu hỏng; hỏng thì thêm 1 câu vào canh_bao)."""
    if not isinstance(shot, dict):
        return None
    ten = shot.get("id") if isinstance(shot.get("id"), str) else "?"
    may = shot.get("may")
    if isinstance(may, dict) or (isinstance(may, (list, tuple)) and len(may) > 0):
        return None
    mmau = shot.get("may_mau")
    if mmau is None:
        return None

    def bo(ly_do):
        if bo_qua is not None:
            bo_qua.append((ten, ly_do))
        if canh_bao is not None:
            canh_bao.append("shot %s: bỏ qua may_mau (%s)" % (ten, ly_do))
        return None

    try:
        if mm is None:
            import kho_v42
            mm = kho_v42
        ds = mm.mau_may()
        can = mm.can_vai()
        loi_mau = mm._mm().MauMayLoi
        if not isinstance(mmau, dict) or not isinstance(mmau.get("id"), str):
            return bo("may_mau sai dạng, cần {id, vai, p}")
        mid = mmau["id"]
        if mid not in ds:
            return bo("id %r không có trong 50 mẫu" % mid)
        t0, t1 = shot.get("t0"), shot.get("t1")
        if not _so(t0) or not _so(t1) or t1 <= t0:
            return bo("t0/t1 sai")
        dai = float(t1) - float(t0)
        vais = _ds_dict(shot.get("vai"))
        vais = vais if isinstance(vais, dict) else {}
        vd = _ds_dict(vai_dung)
        vd = vd if isinstance(vd, dict) else {}
        ten_vai = mmau.get("vai")
        if ten_vai is None:
            if mid in can:
                return bo("mẫu %s cần vai nhưng may_mau không có vai" % mid)
            ung = sorted(v for v, d in vais.items() if isinstance(d, dict) and _duong(d.get("duong")))
            if not ung:
                return bo("không có vai nào có duong để đặt máy mặc định")
            ten_vai = ung[0]
        if not isinstance(ten_vai, str) or ten_vai not in vais or not isinstance(vais[ten_vai], dict):
            return bo("vai %r không có trong shot" % (ten_vai,))
        dg = _duong(vais[ten_vai].get("duong"))
        if dg is None:
            return bo("vai %s thiếu duong" % ten_vai)
        vv = vd.get(ten_vai)
        dang = vv.get("dang") if isinstance(vv, dict) else None
        kh = khoi.get(dang) if isinstance(dang, str) and isinstance(khoi, dict) else None
        if not isinstance(kh, dict) or not _so(kh.get("cao")):
            return bo("vai %s không có dang thuộc 4 khối mẫu" % ten_vai)
        cao = float(kh["cao"])
        y0 = _y_san(vi_tri, ten_vai)

        def vai_luc(r):
            x, z, yaw = _noi_suy(dg, float(t0) + min(1.0, max(0.0, r)) * dai)
            return {"p": [x, y0 + cao / 2.0, z], "huong": (-math.sin(yaw), -math.cos(yaw)), "cao": cao}

        v0 = vai_luc(0.0)
        px, _, pz = v0["p"]
        fx, fz = v0["huong"]
        may0 = ((px + fx * XA_MAY, y0 + CAO_MAY, pz + fz * XA_MAY), (px, y0 + cao * 0.7, pz), FOV_MAC)  # p của vai_luc là TÂM người (cao/2 trên chân)
        tham = mmau.get("p")
        mau = {"tham_so": tham if isinstance(tham, dict) else {}}
        mau["co_vi" if ds[mid]["nhom"] == "co_vi" else "van_kinh"] = mid
        try:
            keys, _gc = mm._mm().sinh(mau, may0, dai, vai_luc)
        except loi_mau as e:
            return bo(str(e))
        if not keys:
            return bo("mẫu không ra key")
        ra = []
        for k in keys:
            r = float(k["r"])
            t = float(t1) if r >= 1.0 - 1e-9 else round(float(t0) + r * dai, 4)
            ra.append({"t": t, "pos": [float(c) for c in k["p"]], "nhin": [float(c) for c in k["t"]], "fov": float(k["fov"])})
        return ra
    except Exception as e:  # noqa: dữ liệu hỏng bất kỳ: bỏ qua shot, không văng
        return bo("lỗi %s: %s" % (type(e).__name__, e))


def _luau(sinh_ra):
    d = ["%s (T24.4). Không sửa tay: sửa may_mau trong shot.luau rồi chạy lại." % MARKER, "return {"]
    for sid in sorted(sinh_ra):
        d.append("\t%s = {" % (sid if sid.isidentifier() else '["%s"]' % sid))
        for k in sinh_ra[sid]:
            d.append("\t\t{ t = %s, pos = { %s }, nhin = { %s }, fov = %s }," % (
                _g(k["t"]), ", ".join(_g(c) for c in k["pos"]), ", ".join(_g(c) for c in k["nhin"]), _g(k["fov"])))
        d.append("\t},")
    d.append("}")
    return "\n".join(d) + "\n"


def _la_file_sinh(duong):
    """None nếu chưa có file; True nếu bắt đầu bằng MARKER (do tool này sinh); False nếu là file tay (kể cả không đọc được/không phải UTF-8)."""
    try:
        with open(duong, "rb") as f:
            dau = f.read(len(MARKER.encode("utf-8")) + 8)
    except FileNotFoundError:
        return None
    except OSError:
        return False
    if dau.startswith(codecs.BOM_UTF8):
        dau = dau[len(codecs.BOM_UTF8):]
    return dau.decode("utf-8", "replace").startswith(MARKER)  # byte lạ -> U+FFFD, không văng UnicodeDecodeError


def sinh_tap(tap):
    """-> (so_shot, canh_bao list, duong file hoặc None, bo_qua list[(shot, ly_do)])."""
    import doc_luau, kho_v42
    di = os.path.join(tap, "di")
    out = os.path.join(di, "may_sinh.luau")
    bang = doc_luau.doc_file(os.path.join(di, "shot.luau"))
    khoi = kho_v42.khoi_mau()
    ds = bang.get("shot") if isinstance(bang, dict) else None
    cb, sinh_ra, bo = [], {}, []
    for s in ds if isinstance(ds, list) else []:
        k = sinh_shot(s, bang.get("vai_dung"), khoi, vi_tri=bang.get("vi_tri"), canh_bao=cb, bo_qua=bo)
        if k and isinstance(s.get("id"), str):
            sinh_ra[s["id"]] = k
    cu = _la_file_sinh(out)  # None: chưa có file; True: do tool này sinh; False: file tay
    if not sinh_ra:
        if cu:  # chỉ xoá bản do chính tool này sinh
            try:
                os.remove(out)
            except OSError:
                pass
        return 0, cb, None, bo
    if cu is False:
        cb.append("may_sinh.luau là file tay (không bắt đầu bằng dấu SINH), không ghi đè: %s" % out)
        return 0, cb, None, bo
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(_luau(sinh_ra))
    return len(sinh_ra), cb, out, bo


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    if len(argv) not in (1, 3) or (len(argv) == 3 and argv[1] != "--bo-qua"):
        print("cách dùng: python -I -X utf8 tools/v32di/sinh_may.py <thư mục tập> [--bo-qua <file.json>]")
        return 2
    try:
        n, cb, out, bo = sinh_tap(argv[0])
    except Exception as e:  # noqa
        print("sinh_may: không đọc được shot.luau (%s: %s)" % (type(e).__name__, e), file=sys.stderr)
        return 1
    if len(argv) == 3:  # chay_di đọc để ghi K1-23 vào k1_kiem.json
        import json
        with open(argv[2], "w", encoding="utf-8") as f:
            json.dump([{"shot": a, "ly_do": b} for a, b in bo], f, ensure_ascii=False)
    for c in cb:
        print("BÁO " + c)
    print("sinh_may: %d shot có máy sinh%s" % (n, " -> " + out if out else " (không tạo may_sinh.luau)"))
    return 0


if __name__ == "__main__":
    sys.exit(main())
