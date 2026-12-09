"""V3.2_Di T4 · chon_dong_tac.py — cầu kho động tác Mixamo V4.2 sang Studio.

CLI:  python -I -X utf8 tools/v32di/chon_dong_tac.py <thư mục tập> [--bo id,id]
  đọc mọi id trong vai[*].dt của <tập>/di/shot.luau; phân loại lua | mixamo42 | khong_co | bi_bo;
  ghi <tập>/di/kho_<tập>.luau (chỉ clip mixamo42 có dùng) và <tập>/di/chon_dt.json {id: {loai, goi_y}};
  thoát 1 nếu còn khong_co hoặc bi_bo.
Phép thử tương đương (T4 bước 5):  python -I -X utf8 tools/v32di/chon_dong_tac.py --thu
  sinh tools/v32di/thu/kho_thu.luau + mau_tuong_duong.json (3 clip mẫu).
Hàm:  chon(ids, phieu_bo) -> {id: {loai, goi_y}}.

Nguồn dữ liệu (CHỈ ĐỌC): quy_trinh_v42/kho/dong_tac.json (mục mixamo42:<tên>, id_viet) và khối của trang duyệt
  logs/kho/toan_kho_v42/khoi/<id_viet>.json  = ghi(raw, vs, 'khop') của tools/kho/thu10_khop.py (20/30 khung/s)
  logs/kho/toan_kho_v42/trang/c<i>.js        = ghi(raw, vs, 'cung') (12 khung/s, ≤8 s) khi không có bản 'khop'.
Khối = 6 phần theo thứ tự đầu, thân, chân T, chân P, tay T, tay P, mỗi phần [p*2,5 (stud), q*1000], q = R_xương·(0,1,0,0).

Phép đổi khối → khoá tư thế của DongTac.luau / dien.luau (khớp từng dòng của DV.dat, tính nghịch):
  gọi Rb = quay của khối; R rel (tay/chân/đầu so với thân, trong khung thân) = Rb_than^-1 · Rb_phần  (= chính R mà dien.xoay đặt vào C0).
  Thân so với HRP (Rg) = Y·Rb_than, Y = quay 180° quanh Y (khung xương +Z trước, +X trái → khung Roblox -Z trước, +X phải).
  Thân  Rg = Ry(yaw)·Rz(-spineSide)·Rx(-spine)                 → tách Euler YZX  (anchorRx = 0)
  Đầu   R  = Ry(turn)·Rx(-nod)·Rz(tilt)                         → tách Euler YXZ
  Tay   (twA = xoắn dọc, mới thêm vào dien) hướng d = R·(0,-1,0) = (cos sh·sin φ, -cos sh·cos φ, -sin sh), φ = ben·ab (ben: L = -1, R = +1); el = 0.
        dien.huong_tay dùng quay(XUONG, d) = xoay tối thiểu, KHÔNG có xoắn dọc tay → phần xoắn của Mixamo bỏ (đo ở phép thử).
  Chân  R = Rz(ben·abd)·Rx(hip + spine) (dien.dat cộng cui = spine vào hông) → cùng công thức hướng như tay, hip = sh - spine; knee = 0.
Ghi chú: (φ, sh) và (φ+π, π-sh) cho cùng hướng; chọn nghiệm liên tục theo khung trước để nội suy tuyến tính không bị gãy.
"""
import difflib, json, math, pathlib, re, sys
import numpy as np
from scipy.optimize import least_squares as _lsq
from scipy.spatial.transform import Rotation as _Rot

GOC = pathlib.Path(__file__).resolve().parents[2]
V32 = GOC / "tools" / "v32di"
KHO_JSON = GOC / "quy_trinh_v42" / "kho" / "dong_tac.json"
KHOI_DIR = GOC / "logs" / "kho" / "toan_kho_v42" / "khoi"
TRANG_DIR = GOC / "logs" / "kho" / "toan_kho_v42" / "trang"
DONG_TAC = [V32 / "direct" / "DongTac.luau", V32 / "dt" / "dong_tac_moi.luau"]
TIEN_TO = "mixamo42:"

# 12 khoá của brief (đúng thứ tự) + khoá bổ sung có trong DongTac.luau
KHOA = ["shL", "shR", "abL", "abR", "elL", "elR", "hipL", "hipR", "kneeL", "kneeR", "spine", "nod",
        "abdL", "abdR", "turn", "tilt", "yaw", "spineSide", "twAL", "twAR", "twHL", "twHR"]
IDX = {k: i for i, k in enumerate(KHOA)}
KHOI_TEN = ["dau", "than", "chan_t", "chan_p", "tay_t", "tay_p"]
Y = np.diag([-1.0, 1.0, -1.0])
DT_MAU = 0.1            # giây giữa hai mẫu tương đương
MAU_3 = ["mixamo42:standard_walk", "mixamo42:talking_v4", "mixamo42:sitting_and_pointing"]


# ===================== kho + phân loại =====================
_cache = {}


def nap_kho():
    if "kho" not in _cache:
        d = json.loads(KHO_JSON.read_text(encoding="utf8"))
        mx = [m for m in d["muc"] if m["id"].startswith(TIEN_TO)]
        _cache["kho"] = dict(
            theo_id={m["id"]: m for m in mx},
            theo_viet={m["id_viet"]: m for m in mx if m.get("id_viet")})
    return _cache["kho"]


def ten_lua():
    if "lua" not in _cache:
        r = set()
        for f in DONG_TAC:
            s = f.read_text(encoding="utf8")
            r |= set(re.findall(r"^D\.(\w+)\s*=", s, re.M))
            r |= set(re.findall(r"""^D\[["'](\w+)["']\]\s*=""", s, re.M))
        _cache["lua"] = r
    return _cache["lua"]


def phieu_bo_mac_dinh():
    """Phiếu đã áp bằng doc_duyet (trang_thai == 'bo'); chưa áp phiếu nào thì loại mục có co_loi không rỗng."""
    k = nap_kho()["theo_id"]
    bo = {i for i, m in k.items() if m.get("trang_thai") == "bo"}
    co_phieu = any(m.get("trang_thai") in ("da_duyet", "bo") for m in k.values())
    if not co_phieu:
        bo |= {i for i, m in k.items() if m.get("co_loi")}
    return bo


def tim_mixamo(i):
    """id (mixamo42:<tên> hoặc id_viet trần) -> mục kho hoặc None"""
    k = nap_kho()
    if i in k["theo_id"]:
        return k["theo_id"][i]
    if i.startswith(TIEN_TO):
        return None
    return k["theo_viet"].get(i)


def _tokens(s):
    return set(t for t in re.split(r"[_\W]+", s.lower()) if t)


def goi_y(i, bo, so=3):
    q = i[len(TIEN_TO):] if i.startswith(TIEN_TO) else i
    qt = _tokens(q)
    ket = []
    for ten in ten_lua():
        ket.append((_diem(q, qt, [ten]), ten))
    for mid, m in nap_kho()["theo_id"].items():
        if mid in bo:
            continue
        ket.append((_diem(q, qt, [m["ten"], m.get("id_viet") or ""]), mid))
    ket.sort(key=lambda x: (-x[0], x[1]))
    return [t for _, t in ket[:so]]


def _diem(q, qt, ds):
    best = 0.0
    for c in ds:
        if not c:
            continue
        ct = _tokens(c)
        jac = len(qt & ct) / max(1, len(qt | ct))
        best = max(best, jac + 0.5 * difflib.SequenceMatcher(None, q, c).ratio())
    return best


def chon(ids, phieu_bo):
    """-> {id: {loai: lua|mixamo42|khong_co|bi_bo, goi_y: [...]}}"""
    ra = {}
    for i in ids:
        # Tên Lua (DongTac/dong_tac_moi) xét trước: clip mixamo42 trùng tên bị cờ không được chặn bản Lua (T8: looking_around, thinking)
        if not i.startswith(TIEN_TO) and i in ten_lua() and i not in phieu_bo:
            ra[i] = {"loai": "lua", "goi_y": []}
            continue
        m = tim_mixamo(i)
        canon = m["id"] if m else None
        if i in phieu_bo or (canon and canon in phieu_bo):
            ra[i] = {"loai": "bi_bo", "goi_y": goi_y(i, phieu_bo)}
        elif m:
            ra[i] = {"loai": "mixamo42", "goi_y": [], "nguon": canon}
        else:
            ra[i] = {"loai": "khong_co", "goi_y": goi_y(i, phieu_bo)}
    return ra


# ===================== đọc id trong shot.luau =====================
def doc_ids(shot_luau):
    s = shot_luau.read_text(encoding="utf8")
    ids = []
    for m in re.finditer(r"\bdt\s*=\s*\{", s):
        d, j, kq = 1, m.end(), None
        while j < len(s) and d:
            c = s[j]
            if c == "{": d += 1
            elif c == "}": d -= 1
            j += 1
        for x in re.finditer(r"""\{\s*["']([^"']+)["']\s*,""", s[m.end():j]):
            if x.group(1) not in ids:
                ids.append(x.group(1))
    return ids


# ===================== T10: luật cỡ khung cho động tác chính =====================
# Động tác Lua nhỏ của hành động chính trong truyện (bắt tay, trao, khom nặng) không đọc được ở cỡ trung/xa
# (T8 mục 2, T9 chấm mù t1 5,06): chỉ dùng khi co_canh của phiếu có chữ "cận". Ở cỡ khác: đổi sang clip Mixamo
# biên độ lớn (GOI_Y_LON, đều không có co_loi trong kho) hoặc đổi máy sang cận.
LUA_CHINH = {"nam_tay", "duoc_nam_tay", "cui_sau", "cui_di_theo", "hands_forward_gesture", "chi_tay", "chap_tay"}
GOI_Y_LON = {
    "nam_tay": ["(đổi máy sang cận)", TIEN_TO + "agreeing"], "duoc_nam_tay": ["(đổi máy sang cận)", TIEN_TO + "agreeing"],
    "cui_sau": [TIEN_TO + "defeat", TIEN_TO + "disappointed"], "cui_di_theo": [TIEN_TO + "sneaking_forward"],
    "hands_forward_gesture": [TIEN_TO + "hands_forward_gesture"], "chi_tay": [TIEN_TO + "pointing_forward"],
    "chap_tay": [TIEN_TO + "bbs_emote_clapping"],
}


def kiem_co(shot_luau):
    """-> [(shot, id, co_canh)] cho id thuộc LUA_CHINH ở shot có co_canh không chứa 'cận'."""
    s = shot_luau.read_text(encoding="utf8")
    moc = [m for m in re.finditer(r"""\bid\s*=\s*["'](S\w+)["']""", s)]
    ra = []
    for k, m in enumerate(moc):
        doan = s[m.end(): moc[k + 1].start() if k + 1 < len(moc) else len(s)]
        c = re.search(r"""co_canh\s*=\s*["']([^"']*)["']""", doan)
        co = c.group(1) if c else ""
        if "cận" in co:
            continue
        ids = set(re.findall(r"""\{\s*["']([\w:]+)["']\s*,\s*[\d.]+\s*\}""", doan))
        for i in sorted(ids & LUA_CHINH):
            ra.append((m.group(1), i, co))
    return ra


# ===================== đọc khối của trang duyệt =====================
def doc_khoi(m):
    """-> dict(che_do 'khop'|'cung', fps, n, gi, q: (n,6,4) quaternion đã chuẩn hoá, p: (n,6,3) stud)"""
    f = KHOI_DIR / ((m.get("id_viet") or m["ten"]) + ".json")
    if f.exists():
        r = json.loads(f.read_text(encoding="utf8"))
        che, fps = "khop", None
        n, gi, d = r["n"], r["gi"], r["d"]
        fps = round((n - 1) / gi) if gi > 0 else 20
    else:
        ix = json.loads((TRANG_DIR / "index.json").read_text(encoding="utf8"))
        k = m.get("id_viet")
        if k not in ix:
            raise FileNotFoundError("không có khối cho " + m["id"])
        c = ix[k][0]
        s = (TRANG_DIR / ("c%d.js" % c)).read_text(encoding="utf8")
        r = json.loads(s[s.index("=", s.index("]")) + 1:].rstrip().rstrip(";"))[k]
        che, fps = "cung", 12
        gi, d = r["gi"], r["d"]
        n = len(d) // 42
    a = np.array(d, dtype=float).reshape(n, 6, 7)
    q = a[:, :, 3:] / 1000.0
    q /= np.linalg.norm(q, axis=2, keepdims=True)
    return dict(che_do=che, fps=fps, n=n, gi=gi, q=q, p=a[:, :, :3] / 1000.0)


def q2R(q):
    x, y, z, w = q[..., 0], q[..., 1], q[..., 2], q[..., 3]
    R = np.empty(q.shape[:-1] + (3, 3))
    R[..., 0, 0] = 1 - 2 * (y * y + z * z); R[..., 0, 1] = 2 * (x * y - z * w); R[..., 0, 2] = 2 * (x * z + y * w)
    R[..., 1, 0] = 2 * (x * y + z * w); R[..., 1, 1] = 1 - 2 * (x * x + z * z); R[..., 1, 2] = 2 * (y * z - x * w)
    R[..., 2, 0] = 2 * (x * z - y * w); R[..., 2, 1] = 2 * (y * z + x * w); R[..., 2, 2] = 1 - 2 * (x * x + y * y)
    return R


def R2q(R):
    tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0:
        s = math.sqrt(tr + 1) * 2; q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, .25 * s]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]:
        s = math.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2; q = [.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s]
    elif R[1, 1] > R[2, 2]:
        s = math.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2; q = [(R[0, 1] + R[1, 0]) / s, .25 * s, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s]
    else:
        s = math.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2; q = [(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, .25 * s, (R[1, 0] - R[0, 1]) / s]
    q = np.array(q)
    return q / np.linalg.norm(q)


def goc_xoay(Ra, Rb):
    """góc (độ) của phép xoay Ra^-1·Rb"""
    c = (np.trace(Ra.T @ Rb) - 1) / 2
    return math.degrees(math.acos(max(-1.0, min(1.0, c))))


def rel_khoi(q):
    """q: (n,6,4) -> R_rel (n,6,3,3): phần 0,2..5 so với thân (khung thân); phần 1 = thân so với HRP (Y·Rb_thân)"""
    R = q2R(q)
    Rt = R[:, 1]
    rel = np.einsum("nji,nkjl->nkil", Rt, R)       # Rt^T @ R_k
    rel[:, 1] = Y @ Rt
    return rel


# ===================== rel -> khoá tư thế =====================
def _lien_tuc(v, truoc):
    """dịch v (rad) bội 2π cho gần truoc nhất"""
    return v + 2 * math.pi * round((truoc - v) / (2 * math.pi))


def _huong(R, truoc):
    """hướng (0,-1,0) sau xoay R -> (φ, sh) liên tục theo truoc = (φ, sh) khung trước (hoặc None)"""
    d = -R[:, 1]
    dx, dy, dz = float(d[0]), float(d[1]), float(d[2])
    sh1 = math.asin(max(-1.0, min(1.0, -dz)))
    phi1 = math.atan2(dx, -dy) if math.hypot(dx, dy) > 1e-3 else (truoc[0] if truoc else 0.0)
    ung = [(phi1, sh1), (phi1 + math.pi, math.pi - sh1)]
    if truoc is None:
        return min(((_lien_tuc(a, 0.0), _lien_tuc(b, 0.0)) for a, b in ung), key=lambda x: abs(x[0]) + abs(x[1]))
    kq = [(_lien_tuc(a, truoc[0]), _lien_tuc(b, truoc[1])) for a, b in ung]
    return min(kq, key=lambda x: abs(x[0] - truoc[0]) + abs(x[1] - truoc[1]))


def _tay_R(phi, th):
    d = np.array([math.cos(th) * math.sin(phi), -math.cos(th) * math.cos(phi), -math.sin(th)])
    return _quay(np.array([0, -1.0, 0]), d)


def _chan_R(phi, th):
    return _Rz(phi) @ _Rx(th)


def _rotvec(M):
    return _Rot.from_matrix(M).as_rotvec()


def _tinh(R, truoc, kieu):
    """(φ, θ, ψ): hướng trục (nghiệm liên tục) + xoắn dọc ψ = quanh Y của (R_hướng^T · R); khớp đúng 3 bậc."""
    ham = _tay_R if kieu == "tay" else _chan_R
    phi, th = _huong(R, truoc if truoc is None else truoc[:2])
    M = ham(phi, th).T @ R
    psi = math.atan2(M[0, 2], M[0, 0])
    return phi, th, psi


def sang_khoa(rel):
    """rel (n,6,3,3) -> mảng (n, len(KHOA)) rad"""
    n = rel.shape[0]
    out = np.zeros((n, len(KHOA)))
    pt = {"L": None, "R": None, "cL": None, "cR": None}
    for f in range(n):
        T = rel[f, 1]
        b = math.asin(max(-1.0, min(1.0, T[1, 0])))                   # Ry(a)Rz(b)Rx(c)
        a = math.atan2(-T[2, 0], T[0, 0])
        c = math.atan2(-T[1, 2], T[1, 1])
        yaw, side, cui = a, -b, -c
        Hd = rel[f, 0]                                                   # Ry(a)Rx(b)Rz(c)
        bh = math.asin(max(-1.0, min(1.0, -Hd[1, 2])))
        ah = math.atan2(Hd[0, 2], Hd[2, 2])
        ch = math.atan2(Hd[1, 0], Hd[1, 1])
        k = out[f]
        k[IDX["yaw"]], k[IDX["spineSide"]], k[IDX["spine"]] = yaw, side, cui
        k[IDX["turn"]], k[IDX["nod"]], k[IDX["tilt"]] = ah, -bh, ch
        for ben, ten, ib, ia in ((-1, "L", 4, "L"), (1, "R", 5, "R")):     # tay: khối 4 = tay T, 5 = tay P
            phi, sh, ps = _tinh(rel[f, ib], pt[ten], "tay")
            pt[ten] = (phi, sh)
            k[IDX["twA" + ten]] = ps
            k[IDX["sh" + ten]] = sh
            k[IDX["ab" + ten]] = ben * phi
        for ben, ten, ib in ((-1, "L", 2), (1, "R", 3)):                    # chân: khối 2 = chân T, 3 = chân P
            phi, th, ps = _tinh(rel[f, ib], pt["c" + ten], "chan")
            pt["c" + ten] = (phi, th)
            k[IDX["twH" + ten]] = ps
            k[IDX["hip" + ten]] = th - cui
            k[IDX["abd" + ten]] = ben * phi
    # góc quay mở tuần hoàn: làm liên tục yaw, turn, tilt
    for nm in ("yaw", "spineSide", "turn", "tilt", "spine", "nod", "twAL", "twAR", "twHL", "twHR"):
        out[:, IDX[nm]] = np.unwrap(out[:, IDX[nm]])
    return out


# ===================== mô phỏng ngược: khoá -> rel (đúng dien.dat) =====================
def _Rx(t): c, s = math.cos(t), math.sin(t); return np.array([[1, 0, 0], [0, c, -s], [0, s, c]])
def _Ry(t): c, s = math.cos(t), math.sin(t); return np.array([[c, 0, s], [0, 1, 0], [-s, 0, c]])
def _Rz(t): c, s = math.cos(t), math.sin(t); return np.array([[c, -s, 0], [s, c, 0], [0, 0, 1]])


def _quay(a, b):
    tr = np.cross(a, b)
    n = np.linalg.norm(tr)
    if n < 1e-5:
        return np.eye(3) if b @ a > 0 else _Rx(math.pi)
    u = tr / n; ang = math.atan2(n, a @ b)
    K = np.array([[0, -u[2], u[1]], [u[2], 0, -u[0]], [-u[1], u[0], 0]])
    return np.eye(3) + math.sin(ang) * K + (1 - math.cos(ang)) * (K @ K)


def phat_lai(k):
    """k: một hàng khoá (len(KHOA)) -> rel (6,3,3) như Studio dựng (thứ tự khối của rel_khoi)"""
    g = lambda n: k[IDX[n]]
    cui = g("spine")
    r = np.zeros((6, 3, 3))
    r[1] = _Ry(g("yaw")) @ _Rz(-g("spineSide")) @ _Rx(-cui)
    r[0] = _Ry(g("turn")) @ _Rx(-g("nod")) @ _Rz(g("tilt"))
    for ben, ten, ib in ((-1, "L", 4), (1, "R", 5)):
        R = _Rz(ben * g("ab" + ten)) @ _Rx(g("sh" + ten))
        d = R @ (np.array([0, -1.0, 0]) * .5 + _Rx(g("el" + ten)) @ np.array([0, -1.0, 0]) * .5)
        r[ib] = _quay(np.array([0, -1.0, 0]), d / np.linalg.norm(d)) @ _Ry(g("twA" + ten))
    for ben, ten, ib in ((-1, "L", 2), (1, "R", 3)):
        r[ib] = _Rz(ben * g("abd" + ten)) @ _Rx(g("hip" + ten) + cui) @ _Ry(g("twH" + ten))
    return r


def lech_py(rel, khoa):
    """độ lệch dự đoán (độ) mỗi khối: {khối: (max, tb)} theo từng khung"""
    ra = {k: [] for k in KHOI_TEN}
    for f in range(rel.shape[0]):
        pl = phat_lai(khoa[f])
        for i, k in enumerate(KHOI_TEN):
            ra[k].append(goc_xoay(rel[f, i], pl[i]))
    return {k: (max(v), sum(v) / len(v)) for k, v in ra.items()}


# ===================== ghi kho_<tập>.luau =====================
def _so(x, nd=3):
    s = ("%." + str(nd) + "f") % x
    s = s.rstrip("0").rstrip(".")
    return "0" if s in ("", "-0") else s


def clip_luau(i, m, bd):
    rel = rel_khoi(bd["q"])
    khoa = np.round(sang_khoa(rel), 3)
    dur = (bd["n"] - 1) / bd["fps"]
    dong = ['["%s"] = { dur = %s, lap = %s, fps = %d, nguon = "%s", khoa = {%s}, k = {' % (
        i, _so(dur, 4), "true" if m.get("lap") else "false", bd["fps"], bd["che_do"], ",".join('"%s"' % k for k in KHOA))]
    for f in range(bd["n"]):
        dong.append("{%s,{%s}}," % (_so(f / bd["fps"], 4), ",".join(_so(v) for v in khoa[f])))
    dong.append("} },")
    return "\n".join(dong), rel, khoa


def ghi_kho(duong, clip_ids, tieu_de):
    """clip_ids: [(id gõ trong shot, mục kho)] -> ghi file Luau"""
    phan = ["-- %s\n-- Sinh bởi tools/v32di/chon_dong_tac.py; khoá tư thế của DongTac.luau (rad), tuyệt đối so với nghỉ R6; PM.dang_ky ghi đè lên B.\nreturn {" % tieu_de]
    thong_ke = {}
    for i, m in clip_ids:
        bd = doc_khoi(m)
        s, rel, khoa = clip_luau(i, m, bd)
        phan.append(s)
        thong_ke[i] = dict(che_do=bd["che_do"], fps=bd["fps"], dur=(bd["n"] - 1) / bd["fps"], du_doan=lech_py(rel, khoa), bd=bd, rel=rel)
    phan.append("}\n")
    duong.write_text("\n".join(phan), encoding="utf8", newline="\n")
    return thong_ke


# ===================== CLI =====================
def chay_tap(tap, bo_them):
    tap = pathlib.Path(tap)
    if not tap.exists():
        tap = GOC / tap
    ten = tap.name
    ids = doc_ids(tap / "di" / "shot.luau")
    bo = phieu_bo_mac_dinh() | set(bo_them)
    r = chon(ids, bo)
    (tap / "di" / "chon_dt.json").write_text(json.dumps({i: {k: v for k, v in x.items() if k != "nguon"} for i, x in r.items()}, ensure_ascii=False, indent=1), encoding="utf8")
    co = [(i, tim_mixamo(i)) for i, x in r.items() if x["loai"] == "mixamo42"]
    ghi_kho(tap / "di" / ("kho_%s.luau" % ten), co, "kho_%s.luau · %d clip Mixamo V4.2" % (ten, len(co)))
    xau = {i: x for i, x in r.items() if x["loai"] in ("khong_co", "bi_bo")}
    dem = {}
    for x in r.values(): dem[x["loai"]] = dem.get(x["loai"], 0) + 1
    print("chon_dong_tac %s: %s" % (ten, dem))
    for i, x in xau.items():
        print("  %s %s -> gợi ý %s" % (x["loai"].upper(), i, x["goi_y"]))
    co_sai = kiem_co(tap / "di" / "shot.luau")
    for sh, i, co in co_sai:
        print("  CỠ_KHUNG %s %s ở cỡ '%s' (động tác chính Lua nhỏ chỉ cho cận) -> gợi ý %s" % (sh, i, co, GOI_Y_LON.get(i)))
    return 1 if (xau or co_sai) else 0


def sinh_thu():
    """kho_thu.luau (3 clip) + mau_tuong_duong.json (xoay 6 khối theo khối của trang duyệt, mỗi 0,1 s)"""
    thu = V32 / "thu"
    co = [(i, tim_mixamo(i)) for i in MAU_3]
    tk = ghi_kho(thu / "kho_thu.luau", co, "kho_thu.luau · 3 clip mẫu cho thu_tuong_duong.luau (đi / nói có tay / ngồi)")
    mau = {"ghi_chu": "Xoay 6 khối lấy THẲNG từ khối của trang duyệt (không đi qua phép đổi khoá). dau/chan_t/chan_p/tay_t/tay_p = quaternion (x,y,z,w) của khối so với thân, trong khung thân Roblox; than = thân so với HRP. Lấy mỗi %s s." % DT_MAU,
           "thu_tu": ["dau", "chan_t", "chan_p", "tay_t", "tay_p", "than"], "clip": {}}
    for i, s in tk.items():
        bd, rel = s["bd"], s["rel"]
        mm = []
        t = 0.0
        while t < s["dur"] - 1e-6:
            fi = t * bd["fps"]
            f0 = int(round(fi))
            assert abs(fi - f0) < 1e-6, "mẫu không trùng khung (%s fps)" % bd["fps"]
            row = [round(t, 4)]
            for k in (0, 2, 3, 4, 5, 1):
                row += [round(float(v), 5) for v in R2q(rel[f0, k])]
            mm.append(row)
            t = round(t + DT_MAU, 6)
        mau["clip"][i] = dict(loai=s["che_do"], fps=s["fps"], dur=round(s["dur"], 4), mau=mm,
                              du_doan_py={k: [round(a, 3), round(b, 3)] for k, (a, b) in s["du_doan"].items()})
        print(i, s["che_do"], s["fps"], "fps", round(s["dur"], 2), "s", "dự đoán Python (max,tb độ):", {k: (round(a, 2), round(b, 2)) for k, (a, b) in s["du_doan"].items()})
    (thu / "mau_tuong_duong.json").write_text(json.dumps(mau, ensure_ascii=False, separators=(",", ":")), encoding="utf8")
    return 0


def main(argv):
    if len(argv) >= 2 and argv[1] == "--thu":
        return sinh_thu()
    if len(argv) < 2:
        print(__doc__.split("\n\n")[0]); return 2
    bo = []
    if "--bo" in argv:
        bo = [x for x in argv[argv.index("--bo") + 1].split(",") if x]
    return chay_tap(argv[1], bo)


if __name__ == "__main__":
    sys.exit(main(sys.argv))
