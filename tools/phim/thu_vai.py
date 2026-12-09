"""Thử vai mọi câu có vai trên người R6, three.js r128; các câu khó (tap_thu_vai.json CAU_KHO) đo kỹ thêm (lồng thể tích, chạm cố ý) và có thẻ con riêng. Chạy: python -I -X utf8 -B thu_vai.py
Đọc tap/nguon/phan_vai_day.json, canh.json, ho_so.json; dáng lấy từ máy động tác có sẵn (quy_trinh_v42/tools/ban_ve).
Ghi: the/thu-vai.html, thu_vai_anh/_xem.html (trang chụp lưới), thu_vai_anh/ket_qua.json. Không sửa file khâu khác."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu as _dl, luat_tap as _lt, tep_loi   # code chung: dữ liệu ở thư mục tập TAP
# --- HD-013 + HD-008 (06/12/2026): chạy tay `thu_vai.py` chỉ chạy lại khi nguồn đổi. Ghi lại file THẬT SỰ được mở để đọc trong lần chạy (kể cả lúc nạp mô-đun) + mã nguồn đã nạp,
# băm chúng vào thu_vai_anh/.bam_nguon.json; lần sau băm lại đúng danh sách đó, giống hệt và kết quả còn nguyên thì bỏ qua. `--ep` ép chạy lại. Chỉ áp khi chạy như lệnh (__main__), import làm thư viện không đổi.
def _bn_bam(ds):
    import hashlib; h = hashlib.sha1()
    for f in sorted(ds):
        try: h.update(f.encode() + b'\x00' + _pl.Path(f).read_bytes())
        except OSError: h.update(f.encode() + b'\x00?')
    return h.hexdigest()


def _bn_giong():
    import json as _j
    f = TAP / 'thu_vai_anh/.bam_nguon.json'
    try: b = _j.loads(f.read_text(encoding='utf8'))
    except Exception: return None
    ra = [TAP / 'the/thu-vai.html', TAP / 'thu_vai_anh/ket_qua.json']
    return b if all(x.exists() for x in ra) and _bn_bam(b['tep']) == b['bam'] else None


_BN_GHI = None
if __name__ == '__main__':
    _bn = None if '--ep' in _sy.argv else _bn_giong()
    if _bn:
        print(f'thu_vai: nguồn không đổi từ lần chạy {_bn["lan"]} ({len(_bn["tep"])} tệp đã băm), bỏ qua; kết quả cũ: {_bn["tom_tat"]}. Thêm --ep để chạy lại.'); _sy.exit(0)
    import builtins as _bi, io as _io
    _BN_GHI = dict(doc=set(), ghi=set()); _mo_goc = _bi.open

    def _mo_ghi(f, mode='r', *a, **k):
        try:
            if isinstance(f, (str, bytes, _pl.Path)): _BN_GHI['ghi' if any(c in str(mode) for c in 'wax+') else 'doc'].add(str(_pl.Path(f.decode() if isinstance(f, bytes) else f).resolve()))
        except Exception: pass
        return _mo_goc(f, mode, *a, **k)
    _bi.open = _mo_ghi; _io.open = _mo_ghi

import html, json, math, pathlib, re, sys
O = TAP
GOC = _GOC
J = _dl('thu_vai', {}); LT = _lt('thu_vai')   # J: bảng riêng tập (tap_thu_vai.json); LT: luật riêng tập (luat_tap_thu_vai.py) hoặc None
sys.path[:0] = [str(O), str(GOC / 'quy_trinh_v42/tools/ban_ve')]
import importlib.util as IU
import numpy as np
import nguoi as NG
import mat_anh as MA   # ảnh mặt Tuan Emotion Face (Task 4)
sys.path.insert(0, str(GOC / 'tools/kit')); import ga_r6 as GA   # người Gà R6 (04/12)
e = html.escape
A = np.array
FPS, CHU = 10, 4.9
FPS_DI = 30   # khung/s của câu có người đi/chạy
PV = json.loads((O / 'tap/nguon/phan_vai_day.json').read_text(encoding='utf8'))
CANH = json.loads((O / 'tap/nguon/canh.json').read_text(encoding='utf8'))
HS = {x['ma']: x for x in json.loads((O / 'nguon/ho_so.json').read_text(encoding='utf8'))}
KH = {(b['cau'], b['vai']): b for b in PV['khoi']}
LOI = {int(m[1]): m[2].replace('[LẬT] ', '') for m in re.finditer(r'^(\d+)\|[^|]*\|[^|]*\|[^|]*\|(.*)$', (O / J.get('DAU_CAU_DAI', str(tep_loi()))).read_text(encoding='utf8'), re.M)}
VI = dict(J.get('VI') or {x['ma']: x.get('ten', x['ma']) for x in HS.values() if any(m == x['ma'] for _, m in KH)})   # mã vai (mặc định: các vai có trong Phân vai, tên theo ho_so) -> tên hiện trên thẻ (tap_thu_vai.json)
CAU = tuple(J.get('CAU') or sorted({c for c, _ in KH}))   # CAU: các câu đem thử vai (mặc định: mọi câu)
NGOI = {tuple(x) for x in J.get('NGOI', [])}   # (vai, câu) đang ngồi
DI = {'walk': .35, 'chay': .25, 'step_backward': .7}  # giây một bước
BUOC_TOI = {'walk': 1.2, 'chay': 2.6, 'step_backward': 1.2}  # bước dài nhất = hệ số × chân; chạy theo chuẩn Roblox (WalkSpeed 16, chu kỳ chạy 0,67 s ≈ 2,7 chân/bước), 01/12
sp = IU.spec_from_file_location('may_dt', GOC / 'quy_trinh_v42/tools/ban_ve/dong_tac.py'); DT = IU.module_from_spec(sp); sp.loader.exec_module(DT)
import proxy as _PX   # D1: luau thật thiếu (trước khoá nhịp) thì dùng proxy/_dong_tac_ghep.luau chép từ kho chung
MAY = DT.DongTac(_PX.nguon(O, 'dong_tac_ghep'))
an = lambda n: n['anim'].split(' ')[0]
vais = lambda c: [v for v in VI if (c, v) in KH]
_GHIM = {}   # ap_dope(): giờ đầu/cuối câu ghim theo Phân vai dày gốc ({'T0': {câu: giây}, 'T1': {...}}); rỗng thì tính trực tiếp từ nhịp
T0 = lambda c: _GHIM['T0'][c] if c in _GHIM.get('T0', {}) else min(KH[c, v]['nhip'][0]['t'] for v in vais(c))
T1 = lambda c: _GHIM['T1'][c] if c in _GHIM.get('T1', {}) else T0(c + 1) if vais(c + 1) else max(KH[c, v]['nhip'][-1]['t'] for v in vais(c)) + 1.5   # câu cuối: hết nhịp cuối + 1,5 s
td = lambda n: [float(x) for x in n['toa_do'].split(';')]
rx, ry, rz = NG.rx, NG.ry, NG.rz


def tu_chu(c):
    w = re.findall(r'\w+', LOI[c]); return [(T0(c) + i / CHU, x) for i, x in enumerate(w)]


def gio_chu(c, chu):
    return T0(c) + len(re.findall(r'\w+', LOI[c][:LOI[c].lower().find(chu.lower())])) / CHU


def canh_cua(c):
    x = td(KH[c, vais(c)[0]]['nhip'][0])[0]
    return next(v for v in CANH.values() if v['hop'][0] <= x <= v['hop'][1])


def moc_o(c, x, z):
    for m in canh_cua(c)['mark'].values():
        if abs(m[0] - x) < .06 and abs(m[1] - z) < .06: return m
    # vai đứng lệch mốc (phan_vai.gian_cach dời tối đa ~2 stud): giữ hướng của mốc gần nhất trong 2,5 stud, không rơi về hướng mặc định +z
    g = min(canh_cua(c)['mark'].values(), key=lambda m: (m[0] - x) ** 2 + (m[1] - z) ** 2, default=None)
    return g if g is not None and (g[0] - x) ** 2 + (g[1] - z) ** 2 < 2.5 ** 2 else None


def _cl(n): return (n.get('clip_tu'), n.get('clip_toc'))   # cửa sổ clip bobj của nhịp: (giây bắt đầu trong clip, tốc độ); Lua = (None, None)


def chuoi(c, v):
    """chuỗi động tác (tên, giờ bắt đầu thật, tron, tu_clip, tốc độ); động tác đầu câu nối từ câu trước thì lấy giờ bắt đầu cũ.
    Hai nhịp cùng anim chỉ gộp khi cùng cửa sổ clip (G2: nhịp có ô clip khác nhau là hai đoạn phát khác nhau)."""
    ds = []
    for n in KH[c, v]['nhip']:
        if not ds or ds[-1][0] != an(n) or ds[-1][3:] != _cl(n): ds.append((an(n), n['t'], n.get('tron')) + _cl(n))
    k = c - 1
    while (k, v) in KH and c - k < 4:
        L = KH[k, v]['nhip']; i = len(L)
        while i and an(L[i - 1]) == ds[0][0] and _cl(L[i - 1]) == ds[0][3:]: i -= 1
        if i == len(L): break
        ds[0] = (ds[0][0], L[i]['t'], ds[0][2]) + ds[0][3:]
        if i: break
        k -= 1
    return ds


T_QUAY = 0.3    # giây: sang nhịp mới mà hướng thân đổi thì quay dần trong chừng này (02/12 I.1.2.e: trước đây bật tức thì 80–178°/khung = giật)
_VT = {}
_CAT = {}   # {câu: [giờ dáng của chỗ cắt shot]} do ap_dope ghi


def vi_tri(c, v, t, tv=None):
    """(x, y, z), hướng thân (đã quay dần qua chỗ đổi nhịp). tv = thành viên nhóm nền (mốc riêng)."""
    k = (c, v, round(t, 4), tv)
    if k not in _VT:
        p, h = _vi_tri_tho(c, v, t, tv); p = ra_khoi_cung(c, p); L = KH[c, v]['nhip']; i = max([j for j, n in enumerate(L) if n['t'] <= t + 1e-6] or [0]); tb = L[i]['t']
        TQ = L[i].get('tron') or T_QUAY
        if i > 0 and not tv and 0 <= t - tb < TQ and (c, v) not in _XOAY and not _co_nguoi_sat(c, v, t, p) and not any(tb - .05 <= x <= tb + TQ + .05 for x in _CAT.get(c, ())):
            hp = vi_tri(c, v, tb - 1e-3, tv)[1]
            a0, a1 = math.atan2(hp[1], hp[0]), math.atan2(h[1], h[0]); d = (a1 - a0 + math.pi) % (2 * math.pi) - math.pi
            if abs(d) > 1e-3:
                x = min(1.0, (t - tb) / TQ); x = x * x * (3 - 2 * x); a = a0 + d * x; h = (math.cos(a), math.sin(a))
        _VT[k] = (p, h)
    return _VT[k]


KHOI_LE = 1.6   # stud: người đứng lọt trong khối cứng (nhà, trụ cổng) thì đẩy ra mặt gần nhất, cách mặt khối chừng này (03/12 I.1.2.e: shot 9 96 đồ lồng)


def ra_khoi_cung(c, p):
    for b in canh_cua(c).get('khoi', []):
        if len(b) < 8 or b[1] != 'cung' or b[5] < 2 or b[4] > 1: continue
        x0, x1, z0, z1 = b[2] - KHOI_LE, b[3] + KHOI_LE, b[6] - KHOI_LE, b[7] + KHOI_LE
        if x0 < p[0] < x1 and z0 < p[2] < z1:
            d = {(x0, None): p[0] - x0, (x1, None): x1 - p[0], (None, z0): p[2] - z0, (None, z1): z1 - p[2]}; (gx, gz), _ = min(d.items(), key=lambda kv: kv[1])
            p = A((gx if gx is not None else p[0], p[1], gz if gz is not None else p[2]))
    return p


SAT_QUAY = 2.2  # stud: có người khác gần hơn thì không quay dần (tay quét vào người bên cạnh, câu 57 TOI–ME 1,68 stud)


def _co_nguoi_sat(c, v, t, p):
    for w in vais(c):
        if w == v: continue
        q = A(td(nhip_luc(c, w, t)[1]))
        if math.hypot(q[0] - p[0], q[2] - p[2]) < SAT_QUAY: return True
    return False


_DI = {}   # {(câu, vai): [(giờ dáng đầu, giờ dáng cuối, ô chân)]} cửa sổ dời chỗ theo dope `di` (t0..t1), ap_dope nạp


def cua_so_di(c, v, t):
    """cửa sổ dời (g0, g1, chân) của dope đang chứa giờ dáng t, hoặc None."""
    return next((w for w in _DI.get((c, v), ()) if w[0] <= t <= w[1]), None)


def _p_nhip(c, v, t):
    """vị trí nội suy thẳng giữa hai nhịp Phân vai liền nhau (chưa theo cửa sổ dope); nhớ theo giờ (ap_dope xoá _P)."""
    k = ('pn', c, v, round(t, 4))
    if k not in _P:
        L = KH[c, v]['nhip']; i = max([j for j, n in enumerate(L) if n['t'] <= t + 1e-6] or [0]); a = A(td(L[i])); q = a
        if i + 1 < len(L):
            b = A(td(L[i + 1]))
            if np.abs(b - a).max() > .01: q = a + (b - a) * ((t - L[i]['t']) / (L[i + 1]['t'] - L[i]['t']))
        _P[k] = q
    return _P[k]


def _vi_tri_tho(c, v, t, tv=None, chi_p=False):
    L = KH[c, v]['nhip']; i = max([k for k, n in enumerate(L) if n['t'] <= t + 1e-6] or [0]); a = A(td(L[i])); ha = moc_o(c, a[0], a[2])
    p, h = a, ha
    if i + 1 < len(L):
        b = A(td(L[i + 1]))
        if np.abs(b - a).max() > .01:
            u = (t - L[i]['t']) / (L[i + 1]['t'] - L[i]['t']); p = a + (b - a) * u; hb = moc_o(c, b[0], b[2])
            if ha and hb: h = [0, 0, ha[2] + (hb[2] - ha[2]) * u, ha[3] + (hb[3] - ha[3]) * u]
    w = None if tv else cua_so_di(c, v, t)
    if w and w[1] - w[0] > 1e-3:   # H11 (04/12 I.1.2.e, TT02): dope cho thân đi đều suốt t0..t1 (Roblox phát vậy); Phân vai dồn quãng vào 1 khoảng nhịp ngắn -> thân 10 st/s
        p0, p1 = _p_nhip(c, v, w[0]), _p_nhip(c, v, w[1]); u = (t - w[0]) / (w[1] - w[0]); q = p0 + (p1 - p0) * u; p = A((q[0], p[1], q[2]))
    if chi_p and not tv: return p, None   # quang_di chỉ cần vị trí: khỏi tính hướng (xoay_than/than_theo_duong đệ quy)
    if tv:
        m = canh_cua(c)['mark'][tv]; g = td(L[0]); p = p + (m[0] - g[0], 0, m[1] - g[2]); h = m
    h = (h[2], h[3]) if h else (0, 1)
    if not tv and cam_tay(L[i])['P'] == 'xe_rac':   # đẩy xe: thân quay theo hướng đi (xe ở trước); nhịp đứng thì lấy hướng đi gần nhất trong đoạn cầm xe
        hd = huong_di(L, i)
        if hd is not None: return p, hd
    if not tv and (c, v) not in _XOAY and (c, v) not in CHAM_TAY and not ngoi(c, v, t): h = xoay_than(c, v, t, p, h)   # đang ngồi: thân giữ hướng mốc, chỉ đầu quay (xoay thân thì chân ngồi chĩa vào người nằm cạnh, câu 17/19)   # vai đang chạm bằng tay (DUOC_CHAM) giữ hướng mốc: xoay thân làm rời tay (câu 52 nắm tay)
    if not tv and (c, v) not in CHAM_TAY and (c, v) not in GIU_HUONG and not ngoi(c, v, t): h = than_theo_duong(c, v, t, p, h)
    return p, h


T_QUAY_DI = .3   # giây: quay thân vào/ra hướng đi
CO_DI, LECH_DI = 55.0, 60.0   # độ: đang đi, cổ quay tới CO_DI về đích nhìn; thân lệch hướng đi tối đa LECH_DI


def than_theo_duong(c, v, t, p, h):
    """Đang đi/chạy (doan_di) thì thân quay theo hướng dời chỗ, step_backward thì lưng về hướng đi (03/12, lỗi 'đi trượt':
    thân nhìn đích còn chân bước theo thân nên người trượt ngang/lùi, câu 11/21/44). Đầu vẫn quay về đích nhìn."""
    doan = next((x for x in doan_di(c, v) if x[0] <= t <= x[1]), None)
    if not doan: return h
    L = KH[c, v]['nhip']; i = max([k for k, n in enumerate(L) if n['t'] <= t + 1e-6] or [0])
    w = cua_so_di(c, v, t)
    if w: d = _p_nhip(c, v, w[1]) - _p_nhip(c, v, w[0])
    elif i + 1 >= len(L): return h
    else: d = A(td(L[i + 1])) - A(td(L[i]))
    l = math.hypot(d[0], d[2])
    if l <= .2: return h
    d = A((d[0] / l, d[2] / l), float)
    if doan[2] == 'step_backward': d = -d
    g = xoay_than(c, v, t, p, (float(d[0]), float(d[1])))   # đích nhìn: cổ quay tối đa CO_DI, phần còn lại thân lệch khỏi hướng đi (tối đa LECH_DI)
    if g is not None:
        e = A(g, float); e /= (np.linalg.norm(e) or 1); ga = math.degrees(math.atan2(d[0] * e[1] - d[1] * e[0], float(d @ e)))
        x = max(-LECH_DI, min(LECH_DI, ga - max(-CO_DI, min(CO_DI, ga)))); r = math.radians(x)
        d = A((d[0] * math.cos(r) - d[1] * math.sin(r), d[0] * math.sin(r) + d[1] * math.cos(r)), float)
    w = min(1.0, (t - doan[0]) / T_QUAY_DI, (doan[1] - t) / T_QUAY_DI); f = A(h, float) * (1 - w) + d * w; n = float(np.linalg.norm(f))
    return (float(f[0] / n), float(f[1] / n)) if n > 1e-3 else (float(d[0]), float(d[1]))


def huong_di(L, i):
    """hướng đi (x, z) của nhịp i, nhịp đứng yên thì tìm nhịp đi gần nhất cùng đoạn cầm xe; None = cả đoạn không đi."""
    def mot(j):
        if j + 1 >= len(L): return None
        d = A(td(L[j + 1])) - A(td(L[j])); l = math.hypot(d[0], d[2]); return (d[0] / l, d[2] / l) if l > .3 else None
    for k in sorted(range(len(L)), key=lambda j: abs(j - i)):
        if any(cam_tay(L[j])['P'] != 'xe_rac' for j in range(min(i, k), max(i, k) + 1)): continue
        h = mot(k)
        if h: return h
    return None


CHAM_TAY = {(x[0], x[1]) for x in J.get('DUOC_CHAM', [])}
GIU_HUONG = {tuple(x[:2]) for x in J.get('THAN_GIU_HUONG_KHI_DI', [])}   # [câu, vai] đi mà thân giữ hướng nhìn (chạy sát người khác: quay theo đường thì tay lồng, câu 20)
_XOAY = set()   # (câu, vai) đang tính hướng thân: chặn gọi vòng vi_tri -> dich -> vi_tri
XOAY_TU = 35    # đích nhìn lệch hướng mốc quá chừng này (độ) thì thân xoay theo đích


_GIAN = {}   # {(câu, vai): [(giờ đầu, giờ cuối, w, điểm máy)]} nhìn gian từ dope vai.nhin_gian (I.1.2.m, 03/12): ap_dope nạp


def gian(c, v, t, q):
    """điểm nhìn sau nhìn gian: trong giờ shot có nhin_gian, đích q lệch về điểm máy theo tỉ lệ w (mẹo cheat: mở mặt về máy). Không có thì trả q."""
    for ta, tb, w, d in _GIAN.get((c, v), ()):
        if ta <= t < tb and q is not None: return A(q, float) + w * (A(d, float) - A(q, float))
    return q


def co_gian(c, v, t): return any(ta <= t < tb for ta, tb, _, _ in _GIAN.get((c, v), ()))


def xoay_than(c, v, t, p, h):
    """Thân xoay về đích nhìn khi đích lệch hướng mốc > XOAY_TU độ (người thật xoay người chứ không vặn cổ quá 40°).
    Hướng mốc dùng chung nhiều câu nên không sửa mốc; hướng này tính theo từng nhịp từ ô nhìn (01/12, lỗi 'mắt' máy thử vai).
    Shot có nhìn gian: thân luôn quay về đích đã lệch (không xét ngưỡng XOAY_TU)."""
    i, n = nhip_luc(c, v, t); ten = n['nhin'].lstrip('@'); q = None
    if ten in VI and (c, ten) in KH and ten != v: q = A(td(nhip_luc(c, ten, t)[1]))
    else:
        _XOAY.add((c, v))
        try: q = dich(c, v, n['nhin'], t)
        except Exception: q = None
        finally: _XOAY.discard((c, v))
    g = co_gian(c, v, t)
    if g: q = gian(c, v, t, q if q is not None else A((p[0] + h[0] * 3, p[1], p[2] + h[1] * 3)))
    if q is None: return h
    d = A((q[0] - p[0], q[2] - p[2]), float); l = float(np.linalg.norm(d))
    if l < .3: return h
    d /= l; f = A(h, float); f /= (np.linalg.norm(f) or 1)
    return (float(d[0]), float(d[1])) if g or math.degrees(math.acos(max(-1, min(1, float(f @ d))))) > XOAY_TU else h


def cho_ngoi(c, x, z):
    for b in canh_cua(c)['khoi']:
        if b[1] == 'vat' and b[2] - .3 <= x <= b[3] + .3 and b[6] - .3 <= z <= b[7] + .3: return b[5]
    return 0


_P = {}


# ---------- với tay chạm (02/12): ở nhịp chạm cố ý, bàn tay tự giải IK tới một điểm trên người kia ----------
# tap_thu_vai.json VOI_TAY: [{cau, vai, tay 'P'|'T', tu, den (chỉ số nhịp của vai: từ nhịp tu tới hết nhịp den), toi (vai được chạm),
#   khoi (0 đầu,1 thân,2 chân T,3 chân P,4 tay T,5 tay P; 'tay' = gặp tay kia ở giữa), o [phải, lên, trước] stud so với tâm khối theo hướng người được chạm, ly}]
# Dáng gốc của người được chạm (không với) làm mốc; vào/ra mượt 0,25 s. Dope ghi lại các lần với này để dựng bên Roblox giống hệt.
VOI = [dict(x) for x in J.get('VOI_TAY', [])]
_VG = [0]
_H = {}   # lời giải IK khung trước của từng lần với (khởi đầu ấm)


XE_TAY = ((-.8, 2.6, -1.75), (.8, 2.6, -1.75))   # chỗ nắm tay đẩy xe_rac trong hệ của xe (dao_cu_3d.js: thanh ngang z -1,75, cao 2,6; mặt +z của xe quay về hướng đi)
XE_TRUOC = 2.95   # gốc xe cách chân người theo hướng nhìn: tay nắm ở 1,2 stud trước thân (02/12 I.1.2.e: xe trước đây đứng yên, tay không đẩy)
_XE = {}


def xe_dat(p, f):
    """chỗ đặt + ma trận xoay của xe_rac khi người ở p, nhìn f đẩy."""
    return A((p[0], p[1], p[2])) + f * XE_TRUOC, huong_y(f)


def xe_chay(c, v):
    """các đoạn [a, b) người v cầm xe_rac (cột cam P/T = xe_rac), ghép nhịp liền nhau."""
    k = (c, v)
    if k not in _XE:
        L = KH[c, v]['nhip']; ds = []
        for i, n in enumerate(L):
            if cam_tay(n)['P'] != 'xe_rac': continue
            b = L[i + 1]['t'] if i + 1 < len(L) else T1(c)
            if ds and abs(ds[-1][1] - n['t']) < 1e-6: ds[-1][1] = b
            else: ds.append([n['t'], b])
        _XE[k] = [(a, b, [dict(cau=c, vai=v, tay=ben, xe=j) for j, ben in enumerate('TP')]) for a, b in ds]
    return _XE[k]


def voi_dang_chay(c, v, t):
    ra = []
    for a, b, xs in xe_chay(c, v) if (c, v) in KH else ():
        w = max(0., min(1., (t - a + .25) / .25 if a > T0(c) + .05 else 1, (b - t) / .25 if b < T1(c) - .05 else 1))
        if w > 0: ra += [(x, w) for x in xs]
    for x in VOI:
        if x['cau'] != c or x['vai'] != v: continue
        L = KH[c, v]['nhip']; a = L[x.get('tu', 0)]['t']; j = x.get('den', len(L) - 1); b = L[j + 1]['t'] if j + 1 < len(L) else T1(c)
        w = max(0., min(1., (t - a + .25) / .25 if a > T0(c) + .05 else 1, (b - t) / .25))   # vào trước nhịp tu 0,25 s, rời xong lúc nhịp sau den bắt đầu
        if w > 0: ra.append((x, w))
    return ra


def diem_voi(c, x, t):
    if 'xe' in x:   # tay nắm tay đẩy xe: xe đặt theo chỗ đứng + hướng người lúc t (không cần dáng, tránh vòng lặp)
        p, h = vi_tri(c, x['vai'], t); f = A((h[0], 0, h[1]), float); f /= np.linalg.norm(f); o, R = xe_dat(p, f); return o + R @ A(XE_TAY[x['xe']])
    d = dang(c, x['toi'], t, None, dich_mat(c, x['toi'], t), 2, voi=False); o = A(x.get('o', (0, 0, 0)), float); f = d['f']; ph_ = A((-f[2], 0, f[0]))   # dáng thật có hướng nhìn (02/12 I.1.2.A: trước đây lấy dáng không nhìn nên đích lệch)
    if x['khoi'] == 'tay':   # nắm tay: gặp nhau ở giữa hai bàn tay gốc, lệch ra theo o
        e = dang(c, x['vai'], t, None, dich_mat(c, x['vai'], t), 2, voi=False); q = (tay(d, 'P' if x.get('tay_toi', 'P') == 'P' else 'T')[0] + tay(e, x['tay'])[0]) / 2
    else: q = d['dau'] if x['khoi'] == 0 else d['ph'][x['khoi']][0]
    return q + o[0] * ph_ + o[1] * A((0., 1, 0)) + o[2] * f


NGOI_ANIM = re.compile(r'^sitting_idle$')   # nhịp ngồi: ngồi theo từng nhịp (02/12 I.1.2.e: Mẹ câu 17, 19 lúc ngồi lúc đứng kéo mền; ngoi_nhin câu 19 ở mép giường thì chân vướng con nên giữ đứng)


def ngoi(c, v, t):
    """đang ngồi lúc t: cả câu trong NGOI (tap_thu_vai.json), hoặc nhịp lúc t có động tác ngồi."""
    if (v, c) in NGOI: return True
    L = KH[c, v]['nhip']; i, n = nhip_luc(c, v, t)
    if not NGOI_ANIM.match(an(n)): return False
    p = td(n); dung_yen = i + 1 >= len(L) or math.hypot(*(np.subtract(td(L[i + 1]), p)[[0, 2]])) <= .2
    return dung_yen   # đang dời chỗ thì đứng lên đi; không có ghế thì ngồi bệt (cho_ngoi = 0, như câu 18)


def _dung(c, v, t, tv, nhin, S):
    tu = 'ngoi' if ngoi(c, v, t) else 'dung'
    p, h = vi_tri(c, v, t, tv); dg = HS[v]['dang'][0]
    that = {n: dict(s=NG.SD[dg][n][:3], m=(0, 0, 0)) for n in NG.BP if n != 'Head'}
    y = p[1] + (cho_ngoi(c, p[0], p[2]) if tu == 'ngoi' else 0)
    return NG.dung_nguoi('X', that, (0, 0, 0), (p[0], p[2]), y, h, tu, nhin, S), p, h, y


def _ban_tay(r, ben):
    b = r['khoi'][5 if ben == 'P' else 4]; R = A(b['R']).reshape(3, 3); return A(b['p']) - R @ (0, b['s'][1] / 2, 0)


def giai_voi(c, v, t, tv, S, nhin=None):
    """trả S mới: mỗi tay đang với có đích IK hR/hL sao cho bàn tay tới điểm chạm (Gauss-Newton, sai số < 0,03 stud)."""
    for x, w in voi_dang_chay(c, v, t):
        n = 'R' if x['tay'] == 'P' else 'L'; q = diem_voi(c, x, t); goc_h = S.get('h' + n)
        S2 = dict(S); S2['v' + n] = 1

        def sai(h_):
            S2['h' + n] = h_; return q - _ban_tay(_dung(c, v, t, tv, nhin, S2)[0], x['tay'])   # giải cùng hướng nhìn với dáng cuối (02/12 I.1.2.A)
        # điểm xuất phát: lời giải khung trước + lưới thô (đích IK ngoài tầm với thì đạo hàm bằng 0, Gauss-Newton kẹt); chỉ nhận bước làm sai giảm
        g_ = [-1.6, -.8, 0, .8, 1.6]; ung = [A((a_, b_, c_)) for a_ in g_ for b_ in g_ for c_ in (-.8, 0, .8, 1.6)] + ([_H[id(x)]] if id(x) in _H else [])
        h = min(ung, key=lambda h_: float(np.linalg.norm(sai(h_)))); e = sai(h); buoc = .3
        for _ in range(25):
            if np.linalg.norm(e) < .03: break
            Jc = np.zeros((3, 3))
            for i in range(3):
                h2 = h.copy(); h2[i] += .02; Jc[:, i] = (e - sai(h2)) / .02
            dh = np.linalg.lstsq(Jc.T @ Jc + buoc * np.eye(3), Jc.T @ e, rcond=None)[0]; e2 = sai(h + dh)
            if np.linalg.norm(e2) < np.linalg.norm(e): h, e, buoc = h + dh, e2, max(buoc / 3, 1e-4)
            else: buoc *= 4
        _H[id(x)] = h
        S = dict(S)
        v0 = min(S.get('v' + n, 1), 1) if goc_h is not None else 0   # động tác gốc đã có đích IK (trọng số v0): trộn đích, trọng số lên dần tới 1
        S['h' + n] = (A(goc_h) * (1 - w) + h * w) if goc_h is not None and v0 > 0 else h; S['v' + n] = v0 + (1 - v0) * w
    return S


def dang(c, v, t, tv=None, nhin=None, lan=1, voi=True):
    voi = voi and not _VG[0]   # đang tính đích với tay thì không với lồng nhau (tránh đệ quy hai người cùng với)
    k = (c, v, round(t, 3), tv, lan, voi)
    if k in _P: return _P[k]
    ds = chuoi(c, v); goc = min(ds[0][1], T0(c))
    S = MAY.tai('ngoi' if ngoi(c, v, t) else 'dung', False, [(a, s - goc, w, tc, toc) for a, s, w, tc, toc in ds], t - goc)
    S0 = S; S = lop_chan(c, v, t, S)
    if voi and VOI:
        _VG[0] = 1
        try: S = giai_voi(c, v, t, tv, S, nhin)
        finally: _VG[0] = 0
    r, p, h, y = _dung(c, v, t, tv, nhin, S)
    if S0 is not S and any(S.get(j) is not S0.get(j) for j in CHAN_KHOP):   # lớp chân không nâng thân (tay nhô lên lồng người bên cạnh, câu 23); hạ tối đa CHAN_HA
        r0 = _dung(c, v, t, tv, nhin, dict(S, **{j: S0[j] for j in CHAN_KHOP if j in S0}))[0]
        dy = max(-CHAN_HA, min(0.0, r0['khoi'][1]['p'][1] - r['khoi'][1]['p'][1]))
        if dy:
            for b in r['khoi']: b['p'] = list(A(b['p']) + (0, dy, 0))
            r['dau'] = list(A(r['dau']) + (0, dy, 0)); r['mat'] = list(A(r['mat']) + (0, dy, 0))
    if not ngoi(c, v, t): r = chan_bam(c, v, t, r)   # root motion (I.1.2.l.4): bàn chân trụ đứng yên trên đất, gốc dời đúng nhịp bước
    ph = []
    for i, b in enumerate(r['khoi'][:6]):
        R = A(b['R']).reshape(3, 3); s = b['s']
        if i == 0: R = R @ NG.DUNG.T; s = (s[1], s[0], s[2])
        ph.append((A(b['p']), R, A(s)))
    f = A((h[0], 0, h[1]), float); f /= np.linalg.norm(f)
    _P[k] = dict(ph=ph, dau=A(r['dau']), mat=A(r['mat']), p=A((p[0], y, p[2])), f=f, S=S)
    return _P[k]


CHAN_KHOP = ('hipL', 'hipR', 'kneeL', 'kneeR')   # không lấy xoay hông: làm lệch thân trên, tay lồng người bên cạnh (câu 19, 23)
CHAN_HA = .15   # stud: hạ thân tối đa khi bù độ cao lớp chân
T_CHAN = .15   # giây: vào/ra lớp chân dần
import chan as CH   # một nguồn lớp chân (04/12 I.1.2.e): chọn dáng theo tốc độ, biên sải, tư thế không đi
KHONG_DI = CH.KHONG_DI   # trước 04/12 'nam_' bắt nhầm 'nam_tay' (nắm tay) là nằm → không có chân, lướt
CHAN_YEN = {'day_xe_rac'}   # động tác có chân bước sẵn: không dời chỗ thì chân đứng (03/12 duyệt shot 23: mẹ đứng yên mà chân vẫn chạy)
V_CHAY = CH.V_CHAY   # stud/s: nhanh hơn thì chân chạy


def doan_di(c, v):
    """các đoạn [t_a, t_b, kiểu chân] vai dời chỗ (nhịp liền nhau lệch > 0,2 stud); kiểu = ô chan của nhịp, hoặc anim nếu là đi, hoặc theo tốc độ."""
    k = ('di', c, v)
    if k not in _P:
        L = KH[c, v]['nhip']; ra = []
        for i in range(len(L) - 1):
            a, b = L[i], L[i + 1]; dd = math.hypot(*(np.subtract(td(b), td(a))[[0, 2]])); dt = b['t'] - a['t']
            if dd <= .2 or dt <= 0 or KHONG_DI.match(an(a)): continue   # đang nằm/ngồi mà dời chỗ = đổi tư thế, không phải đi (câu 19 Tôi nằm giường)
            m = CH.chon(a.get('chan') or (an(a) if an(a) in DI else ''), dd / dt)   # dáng theo tốc độ thật (ô chan Phân vai chỉ gợi ý; cùng luật với dope_sheet → Roblox)
            if any(a['t'] < w[1] and b['t'] > w[0] for w in _DI.get((c, v), ())): continue   # khoảng nhịp nằm trong cửa sổ dời của dope: dùng cửa sổ (dưới)
            if ra and abs(ra[-1][1] - a['t']) < 1e-6 and ra[-1][2] == m: ra[-1][1] = b['t']; ra[-1][3] += dd
            else: ra.append([a['t'], b['t'], m, dd])
        for g0, g1, ch in _DI.get((c, v), ()):
            dd = math.hypot(*(_p_nhip(c, v, g1) - _p_nhip(c, v, g0))[[0, 2]])
            if dd > .2 and g1 > g0: ra.append([g0, g1, CH.chon(ch or '', dd / (g1 - g0)), dd])
        ra.sort(key=lambda x: x[0])
        _P[k] = ra
    return _P[k]


CHAN_DAI = 2.0   # stud: hông → bàn chân R6


def nhip_buoc(m):
    """(chu kỳ s, tốc độ tự nhiên stud/s) của anim chân m, đo từ dao động hipL; không có chu kỳ thì None."""
    k = ('buoc', m)
    if k not in _P:
        h = np.array([MAY.tai('dung', False, [(m, 0.0)], i / 100).get('hipL', 0.0) for i in range(300)], float); x = h - h.mean()
        z = [i for i in range(1, 300) if x[i - 1] < 0 <= x[i]]; A = (h.max() - h.min()) / 2
        _P[k] = (float(np.diff(z).mean()) / 100, 2 * 2 * CHAN_DAI * math.sin(A) / (float(np.diff(z).mean()) / 100)) if len(z) > 1 and A > .1 else None
    return _P[k]


def quang_di(c, v, a, t, dt=.04):
    """quãng (x, z) thân vai v đã đi từ giây a tới t (lấy mẫu dt, nhớ theo từng bước)."""
    k = ('qd', c, v, round(a, 4)); L = _P.setdefault(k, [(a, 0.0, _vi_tri_tho(c, v, a, None, True)[0])])
    while L[-1][0] < t - 1e-9:
        t1 = a + len(L) * dt; q = _vi_tri_tho(c, v, t1, None, True)[0]; L.append((t1, L[-1][1] + math.hypot(q[0] - L[-1][2][0], q[2] - L[-1][2][2]), q))
    i = min(len(L) - 1, max(1, int((t - a) / dt) + 1)); t0_, s0, _ = L[i - 1]; t1_, s1, _ = L[i]
    return s0 + (s1 - s0) * min(1.0, max(0.0, (t - t0_) / max(t1_ - t0_, 1e-9)))


T_DUNG = .35   # giây: đi xong thì hai chân dừng dần về đứng (Task 18d: trước đây cắt ngay về anim thân -> chân còn vung khi thân đã đứng = TT03 'chạy tại chỗ')
T_NHA = .1     # giây cuối của T_DUNG trả chân cho anim thân


def trong_so_chan(t, a, b, r):
    """(w, u) của lớp chân quanh đoạn đi [a, b]: trong đoạn w vào dần trong r và KHÔNG ra dần ở cuối (u = 0); sau đoạn T_DUNG giây tư thế chân trôi từ chân đi sang đứng (u 0->1 mượt),
    w giữ 1 rồi nhả về anim thân trong T_NHA cuối. Ngoài ra None."""
    if a <= t <= b: return (min(1.0, (t - a) / r) if r > 0 else 1.0), 0.0
    if b < t <= b + T_DUNG:
        x = (t - b) / T_DUNG; return min(1.0, (b + T_DUNG - t) / T_NHA), x * x * (3 - 2 * x)
    return None


def lop_chan(c, v, t, S):
    """Lớp chân dưới động tác thân (02/12 I.1.2.e, lỗi 'lướt'/'chạy tại chỗ'): đang dời chỗ thì chân đi/chạy theo ô chan
    (phan_vai.di_bang_chan ghi nhưng trước đây máy dựng dáng bỏ qua); anim đi/chạy mà đứng yên thì chân đứng."""
    if ngoi(c, v, t): return S
    g = 'dung'; ds = doan_di(c, v); doan = next((x for x in ds if x[0] <= t <= x[1]), None); dung = None if doan else next((x for x in ds if x[1] < t <= x[1] + T_DUNG), None)

    def chan_doan(a, b, m, dd, tt):   # tư thế chân trong đoạn đi tại giây tt
        nb = nhip_buoc(m); bd = 1.0; ta = max(0.0, tt - a)
        if nb:   # bước theo tốc độ (03/12, lỗi 'đi trượt' người duyệt): sải × nhịp ≈ tốc độ dời chỗ thật
            k = (dd / max(b - a, 1e-3)) / nb[1]; bd = min(CH.SAI_KEP[1], max(CH.SAI_KEP[0], math.sqrt(k))); ta = quang_di(c, v, a, tt) / (nb[1] * bd)   # pha bước theo QUÃNG ĐÃ ĐI (thân nhanh/chậm dần theo nội suy thì chân cũng vậy, 03/12 duyệt: còn trượt 9 22 23 97 110 111 130)
        C = MAY.tai(g, False, [(m, 0.0)], ta)
        return {j: x * bd if j in CHAN_KHOP else x for j, x in C.items()} if bd != 1.0 else C
    if doan or dung:
        a, b, m, dd = doan or dung; r = min(T_CHAN, (b - a) / 3); w, u = trong_so_chan(t, a, b, r)   # vào dần NẰM TRONG đoạn đi; ra: dừng dần sau đoạn (không lấn ra làm chân còn vung)
        C = chan_doan(a, b, m, dd, min(t, b))
        if u > 0: C0 = MAY.tai(g, False, [('standing_idle', 0.0)], 0.0); C = {j: x + (C0[j] - x) * u if j in C0 else x for j, x in C.items()}
    else:
        i, n = nhip_luc(c, v, t)
        if an(n) not in DI and an(n) not in CHAN_YEN: return S
        w = 1.0; C = MAY.tai(g, False, [('standing_idle', 0.0)], t - n['t'])
    if w <= 0: return S
    S = dict(S)
    for j in CHAN_KHOP:
        if j in S and j in C: S[j] = S[j] + (C[j] - S[j]) * w
    return S


BETA = dict(chay=.4)   # phần quãng một chu kỳ mà bàn chân trụ chạm đất (đi .6, chạy .4)


def pha_chan(s, S, be, lech):
    """độ lệch d (stud, + = trước hông) của bàn chân theo QUÃNG đã đi s, sải S, phần trụ be, lệch pha lech (0 trái / .5 phải).
    Chân trái bắt đầu ở giữa nhịp trụ (d = 0), chân phải lệch nửa chu kỳ; chan_bam hoà dần trong T_CHAN đầu và cuối đoạn; lúc trụ d giảm đúng 1 stud cho mỗi stud thân đi -> bàn chân đứng yên trên đất."""
    ph = (s / S + be / 2 + lech) % 1.0
    if ph < be: return be * S / 2 - ph * S
    return -be * S / 2 + be * S * (1 - math.cos(math.pi * (ph - be) / (1 - be))) / 2


def _diem_quang(c, v, a, sq):
    """vị trí (x, z) thân trên đường đi ở quãng sq (tính từ giây a; dùng bảng quang_di đã nhớ), kẹp trong đoạn đã lấy mẫu."""
    L = _P[('qd', c, v, round(a, 4))]; S_ = [x[1] for x in L]; i = int(np.searchsorted(S_, sq))
    if i <= 0: return A((L[0][2][0], L[0][2][2]))
    if i >= len(L): return A((L[-1][2][0], L[-1][2][2]))
    (_, s0, q0), (_, s1, q1) = L[i - 1], L[i]; u = (sq - s0) / max(s1 - s0, 1e-9)
    return A((q0[0] + (q1[0] - q0[0]) * u, q0[2] + (q1[2] - q0[2]) * u))


def _ngang(c, v, a, sq, e=.15):
    """véc-tơ (x, z) đơn vị vuông góc (bên trái) với hướng đường đi ở quãng sq."""
    d = _diem_quang(c, v, a, sq + e) - _diem_quang(c, v, a, sq - e); n = float(np.linalg.norm(d))
    return A((0.0, 0.0)) if n < 1e-6 else A((-d[1], d[0])) / n


def chan_bam(c, v, t, r):
    """Root motion (H7 hội đồng I.1.2.l, 04/12): trong đoạn đi/chạy, đặt lại 2 khối chân R6 (cứng, xoay quanh hông) theo pha QUÃNG đã đi:
    sải S = 2·quãng / n (n nửa chu kỳ gần sải tự nhiên của chan.py/nhip_buoc), nên đầu và cuối đoạn hai chân thẳng dưới hông.
    Lúc trụ bàn chân ĐẶT CỐ ĐỊNH ở điểm đường đi nơi hông đi qua nó (quãng (k - lệch)·S), cả khi đường cong; lúc vung đi từ điểm trụ này
    sang điểm trụ sau theo pha_chan. Ngoài đoạn đi (đứng, ngồi) không đụng: gốc không dời thì chân không bước."""
    ds = doan_di(c, v); doan = next((x for x in ds if x[0] <= t <= x[1]), None) or next((x for x in ds if x[1] < t <= x[1] + T_DUNG), None)   # sau đoạn đi T_DUNG giây: hai chân giữ thẳng dưới hông (quãng cuối), nhả dần cho anim thân
    if not doan: return r
    a, b, m, _ = doan; nb = nhip_buoc(m) or nhip_buoc('walk')
    dd = quang_di(c, v, a, b)
    if not nb or dd < .05: return r
    s = quang_di(c, v, a, min(t, b)); n = max(1, round(2 * dd / (nb[0] * nb[1]))); S = 2 * dd / n; be = BETA.get(m, .6)
    P = _diem_quang(c, v, a, s); u_ = _ngang(c, v, a, s); u_ = A((u_[1], -u_[0])); rr = min(T_CHAN / 3, (b - a) / 3); w = trong_so_chan(t, a, b, rr)[0]
    K = list(r['khoi'])
    for j, lech in ((2, 0.0), (3, .5)):   # khối 2 = chân trái, 3 = chân phải (thứ tự BP của nguoi.py)
        B = K[j]; R0 = A(B['R'], float).reshape(3, 3); Lg = float(B['s'][1])
        hip = A(B['p'], float) + R0 @ A((0, Lg / 2, 0)); f0 = hip - R0 @ A((0, Lg, 0))
        k = math.floor(s / S + be / 2 + lech); s0 = (k - lech) * S; h = (s + pha_chan(s, S, be, lech) - s0) / S   # 0 = điểm trụ k, 1 = điểm trụ k+1
        oh = A((hip[0], hip[2])) - P; ben = oh @ A((-u_[1], u_[0])); dat = lambda sq: _diem_quang(c, v, a, sq) + _ngang(c, v, a, sq) * ben   # điểm đặt chân: đường đi + lệch ngang của hông, cố định trong thế giới (thân xoay lúc trụ không kéo bàn chân)
        Q0 = dat(s0); Q = Q0 + (dat(s0 + S) - Q0) * h if h > 1e-9 else Q0
        o = Q - A((hip[0], hip[2]))
        if t > b: o = o * max(0.0, 1.0 - (t - b) / T_DUNG)   # sau đoạn đi: bàn chân về thẳng dưới hông (đều, chậm hơn ngưỡng 'vung')
        dn = float(np.linalg.norm(o))
        if dn > .8 * Lg: o = o * (.8 * Lg / dn); dn = .8 * Lg
        f1 = A((hip[0] + o[0], hip[1] - math.sqrt(Lg * Lg - dn * dn), hip[2] + o[1]))
        ft = f0 + (f1 - f0) * w; y = hip - ft; y = y / np.linalg.norm(y)
        x = R0[:, 0] - (R0[:, 0] @ y) * y; x = x / np.linalg.norm(x); z = np.cross(x, y)
        K[j] = dict(B, p=list(hip - y * Lg / 2), R=list(np.stack([x, y, z], 1).reshape(-1)))
    return dict(r, khoi=K)


def tay(d, ben):
    p, R, s = d['ph'][5 if ben == 'P' else 4]; return p - R @ (0, s[1] / 2, 0), -R[:, 1]


def nhip_luc(c, v, t):
    L = KH[c, v]['nhip']; i = max([k for k, n in enumerate(L) if n['t'] <= t + 1e-6] or [0]); return i, L[i]


def cam_tay(n):
    m = re.match(r'P (.+?), T (.+)', n['cam']); return {'P': m[1].strip(), 'T': m[2].strip()}


def quay(truc, g):
    k = A(truc, float); k /= np.linalg.norm(k); K = A([[0, -k[2], k[1]], [k[2], 0, -k[0]], [-k[1], k[0], 0]]); return np.eye(3) + math.sin(g) * K + (1 - math.cos(g)) * K @ K


def huong_y(f): return A([[f[2], 0, f[0]], [0, 1, 0], [-f[0], 0, f[2]]])  # mặt +z của món quay về f


GIA = {int(k): A(v) for k, v in J.get('GIA', {}).items()}  # giá mic tự đặt (cảnh chưa có): câu -> chỗ, cao GIA_CAO
GIA_CAO = J.get('GIA_CAO', 3.0)
ROI = A(J.get('ROI', (0, 0, 1)))  # hướng đồ rơi: Phân vai chưa ghi, tự chọn


def do_vat(c, t, lan):
    """đồ đang động ở giây t: mã riêng -> (món, trạng thái, tuỳ chọn, chỗ đặt, ma trận xoay)."""
    k = ('do', c, round(t, 3), lan)
    if k in _P: return _P[k]
    gx = canh_cua(c)['goc'][0]; ra = {}
    for v in vais(c):
        if KH[c, v]['nen']: continue
        i, n = nhip_luc(c, v, t); d = dang(c, v, t, None, dich_mat(c, v, t) if lan == 2 else None, lan); cm = cam_tay(n)
        for ben in 'PT':
            m = cm[ben]; q, u = tay(d, ben); f = d['f']
            if m == 'choi': ra['choi'] = ('choi', 'nguyen', {'vai': 'du'}, A((q[0], d['p'][1], q[2])), np.eye(3))
            elif m == 'giay': ra['giay'] = ('giay_moi', 'phang', None, q + (0, -.3, 0) + f * .14, huong_y(f))
            elif m == 'so':
                mo = an(n) == 'ghi_so'; ra['so_mo' if mo else 'so_dong'] = ('so_co', 'mo' if mo else 'dong', None, q + (0, -.25, 0) + f * (.45 if mo else .3), huong_y(f) @ rx(-.9 if mo else -.15))
            elif m == 'but': ra['but'] = ('but_co', 'cam', None, q + (0, -.1, 0) + f * .1, huong_y(f) @ rx(-.6))
            elif m == 'mic': x = np.cross(u, (0, 0, 1.)); x /= np.linalg.norm(x); ra['mic'] = ('mic', 'cam', None, q - u * .25, np.stack([x, u, np.cross(x, u)], 1))
            elif m == 'xe_rac' and ben == 'P': ra['xe_rac'] = ('xe_rac', '', None) + xe_dat(*vi_tri_f(c, v, t))
        if LT: LT.do_vat_vai(globals(), c, v, d, ra)
    if LT: LT.do_vat_cuoi(globals(), c, t, ra, gx)
    _P[k] = ra; return ra


from vat_lieu_mac_dinh import VL_MAC_DINH


GIUA = dict(choi=2.6, giay=.5, so_mo=.7, so_dong=.7, mic=.5)


def vi_tri_f(c, v, t):
    p, h = vi_tri(c, v, t); f = A((h[0], 0, h[1]), float); return p, f / np.linalg.norm(f)


def dich(c, v, ten, t, tv=None):
    """điểm mắt phải tới của đích @ten; None = không biết đích."""
    ten = ten.lstrip('@'); cq = canh_cua(c); gx = cq['goc'][0]; p, h = vi_tri(c, v, t, tv)
    if ten in VI and (c, ten) in KH: return dang(c, ten, t)['dau']
    DJ = J.get('DICH', {})
    if ten in DJ.get('vai', {}): return dang(c, DJ['vai'][ten], t)['dau']
    if ten in DJ.get('co_dinh', {}): return A((gx, 0, 0)) + A(DJ['co_dinh'][ten])
    dv = do_vat(c, t, 1)
    for a, b in (('CHOI', 'choi'), ('GIAY', 'giay'), ('SO', 'so')):
        if ten == a:
            k = next((x for x in dv if x.startswith(b)), None)
            return dv[k][3] + dv[k][4] @ (0, GIUA[k], 0) if k else None
    if ten in DJ.get('khoi', []): b = next(b for b in cq['khoi'] if b[0] == ten); return A(((b[2] + b[3]) / 2, b[5], (b[6] + b[7]) / 2))
    if ten == 'đất': return A((p[0] + h[0] * 3.5, p[1], p[2] + h[1] * 3.5))
    if ten in DJ.get('dau_vai', {}): w, o = DJ['dau_vai'][ten]; return dang(c, w, t)['dau'] + tuple(o)
    if ten in DJ.get('chan_vai', {}): w, o = DJ['chan_vai'][ten]; q = dang(c, w, t)['p']; return q + tuple(o)
    return None


def dich_mat(c, v, t, tv=None):
    i, n = nhip_luc(c, v, t); a = dich(c, v, n['nhin'], t, tv)
    if a is not None and i and t - n['t'] < .25:
        b = dich(c, v, KH[c, v]['nhip'][i - 1]['nhin'], t, tv)
        if b is not None: u = (t - n['t']) / .25; a = b + (a - b) * u
    return gian(c, v, t, a)


def that(c, v, t, tv=None): return dang(c, v, t, tv, dich_mat(c, v, t, tv), 2)


CHOI_TREN_XE, CHOI_XE_NGA = A((.75, .55, 1.25)), -.3   # chỗ cắm chổi trong thùng xe (toạ độ riêng của xe, +z = phía trước) + độ ngả về người đẩy
import dao_cu_chuyen as DCC   # VX-102: khoá chuyển động trạng thái đạo cụ (bay_len, trieu_xuong, theo_vai)
import do_khung as DK   # kieu_cho: một nguồn đọc ô "chỗ" đạo cụ (do_khung.TT04 kiểm cùng luật)
SO_CHO = json.loads((O / 'dao_cu/so_trang_thai.json').read_text(encoding='utf8')) if (O / 'dao_cu/so_trang_thai.json').exists() else {}   # {vật: [{cau, tu_chu, cho}]}
TEN_VAT = dict({x: '' for x in SO_CHO}, **DK.ten_vat(O))
# chỗ gắn sẵn (vật, vật đỡ) -> (vị trí trong hệ vật đỡ, xoay thêm): không có thì giữ nguyên tư thế tương đối lúc bắt đầu dựa. Tập thêm bằng tap_thu_vai.json GAN.
GAN = {('choi', 'xe_rac'): (CHOI_TREN_XE, rx(CHOI_XE_NGA) @ quay((0, 0, 1), -.15))}
GAN.update({tuple(k.split('@')): (A(x['p']), NG.ry(x.get('ry', 0)) @ rx(x.get('rx', 0)) @ NG.rz(x.get('rz', 0))) for k, x in J.get('GAN', {}).items()})


def kieu_cho_luc(vat, c, t):
    """kiểu ô chỗ (do_khung.kieu_cho) của vật ở giờ dáng t trong câu c: mục sổ gần nhất có (câu, từ) ≤ (c, từ đang nói).
    Sổ ghi tu_chu = vị trí KÝ TỰ trong lời (dao_cu.py); đổi ra số từ đứng trước rồi so với giờ theo tu_chu(c) (CHU từ/giây)."""
    k = None; tc = (t - T0(c)) * CHU
    for x in sorted(SO_CHO.get(vat) or [], key=lambda x: (x['cau'], x.get('tu_chu', 0))):
        if (x['cau'], _tu_so(x)) <= (c, tc + 1e-6): k = x.get('cho', '')
    return DK.kieu_cho(k, TEN_VAT, set(VI), J.get('CHO_VAT_TU')) if k is not None else dict(loai='khong_ro')


def _tu_so(x): return len(re.findall(r'\w+', LOI.get(x['cau'], '')[:x.get('tu_chu', 0)])) if x.get('tu_chu') else 0   # vị trí ký tự của dòng sổ -> số từ đứng trước


def chuyen_luc(vat, c, t):
    """VX-102: khoá chuyển động của vật ở giờ dáng t câu c -> (khoá dict | None, u giây từ mốc chữ mở trạng thái, ẩn theo sổ).
    Món không có ô chuyen -> (None, 0, False): giữ cách cũ. Món có: dòng nơi NGOAI / chỗ "ngoài khung, chưa có" thì ẩn (bay_len tự ẩn khi bay xong)."""
    if not DCC.co_chuyen(SO_CHO.get(vat)): return None, 0.0, False
    S = sorted(SO_CHO[vat], key=lambda x: (x['cau'], x.get('tu_chu', 0)))
    tc = (t - T0(c)) * CHU; k = None
    for i, x in enumerate(S):
        if (x['cau'], _tu_so(x)) <= (c, tc + 1e-6): k = i
    if k is None: return None, 0.0, True
    x = S[k]; an = x.get('noi') == 'NGOAI' or DK.kieu_cho(x.get('cho'), TEN_VAT, set(VI), J.get('CHO_VAT_TU'))['loai'] == 'ngoai'
    if not x.get('chuyen'): return None, 0.0, an
    ch = DCC.doc(x['chuyen']); m = DCC.mo_trang_thai(S, k)
    u = DCC.DA_XONG if m['cau'] < c else max(0.0, t - (T0(c) + _tu_so(m) / CHU))
    return ch, u, an and ch['kieu'] != 'bay_len'


def theo_vat_do(c, ts, ids, tinh, G):
    """Vật mà sổ ghi chỗ = vat:Y với Y đang động trong câu: mỗi khung đi theo Y (vị trí + xoay), không bỏ lại.
    Lúc vật còn trong tay (ids có khung) thì giữ tay; tĩnh trước lúc dựa thì giữ chỗ tĩnh. -> các mục ids mới, các mã tĩnh phải bỏ."""
    them, bo = {}, set()
    for X in sorted(set(SO_CHO) & ({x['ma'] for x in tinh} | {v[0] for v in ids.values()})):
        ks = [kieu_cho_luc(X, c, t) for t in ts]; Ys = {k['vat'] for k in ks if k['loai'] == 'vat' and k.get('vat') != X}
        for Y in Ys:
            ky = next((q for q, v in ids.items() if q == Y or v[0] == Y), None)
            if ky is None: continue
            fy = ids[ky][3]; tx = next((x for x in tinh if x['ma'] == X), None); kx = next((q for q, v in ids.items() if v[0] == X and q != ky), None)
            fx = ids[kx][3] if kx else {}; fc, rel, co = {}, None, False
            Rt = NG.ry(tx.get('ry', 0)) @ NG.rz(tx.get('rz', 0)) if tx is not None else np.eye(3)   # vật tĩnh: toạ độ đã theo gốc cảnh (boi_canh)
            for i, k in enumerate(ks):
                dung = k['loai'] == 'vat' and k.get('vat') == Y and i in fy and i not in fx
                if not dung:
                    if tx is not None and i not in fx and rel is None: fc[i] = lam(A(tx['p'])) + lam(quat(Rt), 4) + [1.0]   # chưa dựa: đứng chỗ tĩnh
                    continue
                y = fy[i]; Ry = mat_q(y[3:7]); py = A(y[:3])
                if rel is None:
                    if (X, Y) in GAN: rel = GAN[X, Y]
                    else:
                        tr = max([j for j in fx if j < i], default=None)
                        px, Rx = (A(fx[tr][:3]), mat_q(fx[tr][3:7])) if tr is not None else ((A(tx['p']), Rt) if tx is not None else (py, np.eye(3)))
                        rel = (Ry.T @ (px - py), Ry.T @ Rx)
                fc[i] = lam(py + Ry @ rel[0]) + lam(quat(Ry @ rel[1]), 4) + [1.0]; co = True
            if co:
                src = ids[kx] if kx else (X, (tx or {}).get('tt', ''), (tx or {}).get('o'))
                them[f'{X}_theo_{Y}'] = (src[0], src[1], src[2], fc)
                if tx is not None: bo.add(X)
    return them, bo


def moc_nguoi(v, i, k):
    """mốc bám trên người (dữ liệu ra['vai'] đã lọc giật, đúng như trình phát vẽ) ở khung i: điểm (thân; tay_*/tay:V.phai = bàn tay)
    + hệ quay chỉ theo hướng thân quanh trục đứng (vật treo/lơ lửng không lắc theo độ nghiêng người) + tâm tay bên ben (vai_trai -> tay trái; không bên -> thân)."""
    f = v['f'][i]; pt, Rt = A(f[7:10]), mat_q(f[10:14]); ben = str(k.get('ben') or ''); j = 5 if 'phai' in ben else 4 if 'trai' in ben else None
    ct = A(f[7 * j:7 * j + 3]) if j else pt
    if k['loai'] == 'tay' or ben.startswith('tay'):
        j = j or 5; o = 7 * j; R = mat_q(f[o + 3:o + 7]); p = A(f[o:o + 3]) - R @ (0, v['sz'][j][1] / 2, 0)
    else: p = pt
    h = A((Rt[0, 2], 0, Rt[2, 2]))
    if np.linalg.norm(h) < 1e-6: h = A((Rt[0, 0], 0, Rt[2, 0]))
    h = h / np.linalg.norm(h); up = A((0, 1.0, 0)); return p, np.column_stack((np.cross(up, h), up, h)), ct


XA_BAM = 2.0   # stud ngang: khối mặt bằng xa mốc hơn thế lúc bắt đầu bám thì dời về chỗ bám (trên tay bên ben / vào bàn tay), giữ độ cao khối


def theo_nguoi(c, ts, ra, ids, cq=None):
    """N3-7: khối mặt bằng (K <TÊN> | vat …, mã vật = tên khối viết thường) mà sổ chỗ ghi nguoi:V.ben / tay:V.ben ở giờ t: mỗi khung đi
    theo vai V (giữ độ lệch so với mốc lúc bắt đầu bám — xa quá XA_BAM thì về chỗ bám —, quay theo hướng thân V), không đứng yên trong ra['hop'].
    Trước lúc bám đứng chỗ mặt bằng; thôi bám thì đứng chỗ cuối. Khối chưa có mẫu 3D đi thành khung động hộp (o.hop = [rộng, cao, sâu, màu],
    dao_cu_3d.js dựng hộp) nên thử vai, storyboard (chup_3d/mau_gn/luat_sb) và phát thử cùng thấy. Vật đã có khung động (do_vat) thì bỏ qua.
    -> {khoá: (ma, tt, o, khung)} để gộp vào ids; hộp tĩnh tương ứng bị bỏ khỏi ra['hop']."""
    cq = cq or canh_cua(c); gx = cq['goc'][0]; them = {}
    vf = {x['ma']: x for x in ra['vai'] if x.get('ten') == VI.get(x['ma'])}
    if not vf: return them
    co = {v[0] for v in ids.values()} | set(ids)
    for b in cq['khoi']:
        X = str(b[0]).lower()
        if X not in SO_CHO or X in co: continue
        hop = lam((b[2] - gx, b[3] - gx, b[4], b[5], b[6], z_hop(b))) + [b[8] if len(b) > 8 else '2a3a44']
        ks = [kieu_cho_luc(X, c, t) for t in ts]; cs = [chuyen_luc(X, c, t) for t in ts]   # VX-102: khoá chuyển động theo trạng thái
        for i, (ch, _, _) in enumerate(cs):
            if ch and ch['kieu'] == 'theo_vai': ks[i] = DK.kieu_cho(DCC.cho_theo_vai(ch), TEN_VAT, set(VI))
        bam = [k['loai'] in ('nguoi', 'tay') and k.get('vai') in vf for k in ks]
        if not any(bam) and not any(ch or an for ch, _, an in cs): continue
        p0 = A(((hop[0] + hop[1]) / 2, (hop[2] + hop[3]) / 2, (hop[4] + hop[5]) / 2)); fc, rel, ai, cuoi = {}, None, None, None
        for i, k in enumerate(ks):
            if bam[i]:
                if (k['vai'], k.get('ben', '')) != ai: rel, ai = None, (k['vai'], k.get('ben', ''))   # đổi người/bên: lấy lại độ lệch
                pa, Ra, ct = moc_nguoi(vf[k['vai']], i, k)
                if rel is None:
                    q, Rq = cuoi if cuoi else (p0, np.eye(3)); l = Ra.T @ (q - pa)
                    if math.hypot(l[0], l[2]) > XA_BAM:   # mặt bằng đặt khối ở chỗ khác (VD chỗ cuối câu): về chỗ bám, không treo lơ lửng cách người
                        tay_ = k['loai'] == 'tay' or str(k.get('ben') or '').startswith('tay'); m = Ra.T @ (ct - pa)
                        l = A((0.0, 0.0, 0.0)) if tay_ else A((m[0], l[1], m[2]))
                    rel = (l, Ra.T @ Rq)
                cuoi = (pa + Ra @ rel[0], Ra @ rel[1])
            else: rel = ai = None
            q, Rq = cuoi if cuoi else (p0, np.eye(3)); ch, u, an = cs[i]
            if ch and ch['kieu'] != 'theo_vai':   # bay_len: rời chỗ cuối cùng đang ở (cuoi) bay lên; trieu_xuong: trĩu xuống chỗ đang bám
                dc = DCC.dich(ch, u); ngoai = dc.get('ngoai', 0.0)
                if ch['kieu'] == 'trieu_xuong' and bam[i]:   # trĩu đè lên vai người đang bám, ra phía ngoài (hướng thân -> vật), không đè mặt
                    v_ = vf[ks[i]['vai']]; hh, hw = (hop[3] - hop[2]) / 2, max(hop[1] - hop[0], hop[5] - hop[4]) / 2
                    h = q - pa; h[1] = 0; nh = float(np.linalg.norm(h)); h = h / nh if nh > 1e-6 else Ra[:, 0]
                    if ch['ha'] < 0:   # ha=-1: tự tính theo dáng — đáy vật tới đỉnh vai rồi ép ep; lệch ngang đủ né đầu
                        dinh = pa[1] + v_['sz'][1][1] / 2 - ch['ep']
                        q = q + A((0.0, -max(0.0, q[1] - hh - dinh) * dc['ti'], 0.0))
                        ngoai += max(0.0, v_['sz'][0][0] / 2 + hw + 0.1 - nh) * dc['e']
                    q = q + h * ngoai
                q = q + Rq @ A(dc['d']); Rq = Rq @ rz(math.radians(dc['lac'])); an = an or not dc['hien']
            if not an: fc[i] = lam(q) + lam(quat(Rq), 4) + [1.0]   # khung thiếu = ẩn (trình phát: f = 0 -> visible false)
        ra['hop'][:] = [h for h in ra['hop'] if h[:7] != hop]   # dòng hộp của boi_canh có thêm tên khối ở cuối (h[7]): so 7 ô đầu. khối ngoài ±22 quanh gốc (boi_canh không vẽ) vẫn đi theo người: người ở đâu vật ở đó
        them[X] = (X, '', dict(hop=[round(hop[1] - hop[0], 3), round(hop[3] - hop[2], 3), round(hop[5] - hop[4], 3), hop[6]]), fc)
    return them


def mat_q(q):
    x, y, z, w = q; return A([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def quat(R):
    m = R; tr = m[0, 0] + m[1, 1] + m[2, 2]
    if tr > 0: s = math.sqrt(tr + 1) * 2; q = ((m[2, 1] - m[1, 2]) / s, (m[0, 2] - m[2, 0]) / s, (m[1, 0] - m[0, 1]) / s, .25 * s)
    elif m[0, 0] > m[1, 1] and m[0, 0] > m[2, 2]: s = math.sqrt(1 + m[0, 0] - m[1, 1] - m[2, 2]) * 2; q = (.25 * s, (m[0, 1] + m[1, 0]) / s, (m[0, 2] + m[2, 0]) / s, (m[2, 1] - m[1, 2]) / s)
    elif m[1, 1] > m[2, 2]: s = math.sqrt(1 + m[1, 1] - m[0, 0] - m[2, 2]) * 2; q = ((m[0, 1] + m[1, 0]) / s, .25 * s, (m[1, 2] + m[2, 1]) / s, (m[0, 2] - m[2, 0]) / s)
    else: s = math.sqrt(1 + m[2, 2] - m[0, 0] - m[1, 1]) * 2; q = ((m[0, 2] + m[2, 0]) / s, (m[1, 2] + m[2, 1]) / s, .25 * s, (m[1, 0] - m[0, 1]) / s)
    return q


# ---------- soát bằng số ----------
KQ = {}
so = lambda x: f'{x:.2f}'.replace('.', ',')
kc = lambda a, b: float(np.linalg.norm(A(a) - A(b)))


def ghi(c, v, ok, muc, ly): KQ.setdefault(c, {}).setdefault(v, []).append((bool(ok), muc, ly))


def gio_soat(c, v):
    L = KH[c, v]['nhip']; return [(n, min(n['t'] + .45, n['t'] + .8 * ((L[i + 1]['t'] if i + 1 < len(L) else T1(c)) - n['t']))) for i, n in enumerate(L)]


def kc_khoi(q, d, i):
    """khoảng cách có dấu từ điểm q tới khối thứ i của người d (âm = nằm trong). Đầu là trụ, còn lại là hộp."""
    p, R, s = d['ph'][i]; l = R.T @ (q - p)
    a = A((math.hypot(l[0], l[2]) - s[0] / 2, abs(l[1]) - s[1] / 2)) if i == 0 else np.abs(l) - s / 2
    return float(np.linalg.norm(np.maximum(a, 0)) + min(a.max(), 0))


TEN_KHOI = ('đầu', 'thân', 'chân trái', 'chân phải', 'tay trái', 'tay phải')
rong_tay = lambda d: float(d['ph'][5][2][0]) / 2
DUOC_CHAM = {tuple(x) for x in J.get('DUOC_CHAM', [])}  # tay được phép chạm người kia (tap_thu_vai.json)
CHAM_SAU = {tuple(x[:5]): (x[5], x[6]) for x in J.get('CHAM_SAU', [])}   # chạm cố ý theo kịch bản, đúng bộ phận: [câu, vai, khối mình, vai kia, khối kia, sâu tối đa stud, lý do] (02/12)


def soat_chung(c):
    nguoi = [(v, None) for v in vais(c) if not KH[c, v]['nen']] + [(v, g['moc']) for v in vais(c) if KH[c, v]['nen'] for g in KH[c, v].get('nhom', [{'moc': None}])]
    chinh = [v for v in vais(c) if not KH[c, v]['nen']]
    for v in vais(c):
        tv = KH[c, v]['nhom'][0]['moc'] if 'nhom' in KH[c, v] else None; lech, lun, la, ghi_chu = [], [], set(), []
        for n, te in gio_soat(c, v):
            d = that(c, v, te, tv); m = dich_mat(c, v, te, tv)
            if m is None: la.add(n['nhin'])
            else:
                u = m - d['dau']; g = math.degrees(math.acos(max(-1, min(1, float(u @ d['mat']) / np.linalg.norm(u)))))
                if g > 40:
                    mc = next((z[3] for z in J.get('MAT_CHUA_DO', []) if (c, v, n['nhin']) == tuple(z[:3])), None)
                    if mc: ghi_chu.append(f'“{n["chu"]}” {n["nhin"]} lệch {g:.0f}° nhưng {mc}: CHƯA ĐO')
                    else: lech.append(f'“{n["chu"]}” {n["nhin"]} lệch {g:.0f}°')
            for ben, i in (('P', 5), ('T', 4)):
                q, _ = tay(d, ben); xd = kc_khoi(q, d, 0); x = min(kc_khoi(q, d, 1), 0 if (c, v, i, v, 0) in CHAM_SAU and xd >= -CHAM_SAU[c, v, i, v, 0][0] else xd)   # tự chạm đầu cố ý (gãi đầu): CHAM_SAU [câu, vai, khối, chính vai đó, 0, ...]
                if x < -.25: lun.append(f'{TEN_KHOI[i]} lún người mình {so(-x)} stud ở “{n["chu"]}”')
        ghi(c, v, not lech, 'mắt', ('đầu quay hết cỡ vẫn chưa tới đích: ' + '; '.join(lech[:3])) if lech else 'mắt tới đúng đích ở mọi nhịp (lệch dưới 40°)')
        for x in ghi_chu: ghi(c, v, True, 'mắt', x)
        if la: ghi(c, v, True, 'mắt', 'CHƯA ĐO đích: ' + ', '.join(sorted(la)))
        ghi(c, v, not lun, 'tay', '; '.join(dict.fromkeys(lun)) if lun else 'tay không lún thân mình')
        L = KH[c, v]['nhip']; chan = HS[v]['dang'][0]; chan = NG.SD[chan]['Left Leg'][1]
        for a, b in zip(L, L[1:]):
            dd = kc(td(a), td(b))
            if dd < .2: continue
            dt = b['t'] - a['t']; buoc = DI.get(a.get('chan') or an(a))   # ô chan: lớp chân đi riêng dưới động tác thân (phan_vai.di_bang_chan)
            if not buoc: ghi(c, v, False, 'đi', f'trượt {so(dd)} stud ở “{a["chu"]}” mà động tác {an(a)} không phải đi'); continue
            sb = max(1, round(dt / buoc)); sai = dd / sb
            toi = BUOC_TOI.get(a.get('chan') or an(a), 1.2) * chan
            ghi(c, v, sai <= toi, 'đi', f'“{a["chu"]}”: đi {so(dd)} stud trong {so(dt)} s bằng {sb} bước {a.get('chan') or an(a)}, mỗi bước {so(sai)} stud (chân dài {so(chan)})' + ('' if sai <= toi else ': bước quá dài, chân sẽ trượt'))
    # lồng nhau: tâm khối của người này nằm trong khối của người kia
    te = sorted({round(t, 2) for v in vais(c) for _, t in gio_soat(c, v)}); long = {}
    for t in te:
        for v, tv in nguoi:
            a = that(c, v, t, tv)
            for w, tw in nguoi:
                if v == w or (KH[c, v]['nen'] and KH[c, w]['nen']): continue
                b = that(c, w, t, tw)
                for i in range(6):
                    if (c, v, i, w) in DUOC_CHAM: continue
                    q = tay(a, 'PT'[5 - i])[0] if i > 3 else a['ph'][i][0]
                    for j in range(6):
                        x = kc_khoi(q, b, j) - (rong_tay(a) if i > 3 else 0)
                        if (c, v, i, w, j) in CHAM_SAU and x >= -CHAM_SAU[c, v, i, w, j][0]: x = 0   # chạm cố ý, trong trần sâu
                        if x < -.3 and x < long.get((v, i, w, j), (0, 0))[0]: long[v, i, w, j] = (x, t)
    for v in vais(c):
        ds = sorted(((x, t, i, w, j) for (a, i, w, j), (x, t) in long.items() if a == v), key=lambda z: z[0]); da = set()
        for x, t, i, w, j in ds:
            if (i, w) in da: continue
            da.add((i, w)); ghi(c, v, False, 'lồng', f'{TEN_KHOI[i]} lồng vào {TEN_KHOI[j]} của {VI[w]}, sâu {so(-x)} stud ở {so(t)} s')
        if not ds: ghi(c, v, True, 'lồng', 'không khối nào của mình lồng vào người khác')
    # với tay chạm (VOI_TAY): lúc với đủ (trọng số 1) bàn tay phải tới chỗ chạm, không thì dời người ra xa đã làm hỏng cái chạm
    for x in VOI:
        if x['cau'] != c or x['vai'] not in vais(c): continue
        xa = max(((float(np.linalg.norm(tay(that(c, x['vai'], t), x['tay'])[0] - diem_voi(c, x, t))), t) for t in te if any(w == 1 and y is x for y, w in voi_dang_chay(c, x['vai'], t))), default=None)
        if xa: ghi(c, x['vai'], xa[0] <= .2, 'chạm', f'với tay {x["ly"]}: bàn tay ' + (f'cách chỗ chạm {so(xa[0])} stud ở {so(xa[1])} s (ngoài tầm với: đứng gần lại)' if xa[0] > .2 else f'tới chỗ chạm (lệch nhiều nhất {so(xa[0])} stud)'))
    # đồ cầm: tay nằm trên cán chổi, cán chổi không xuyên người khác
    for v in chinh:
        for n, t in gio_soat(c, v):
            cm = cam_tay(n)
            for ben in 'PT':
                if cm[ben] == 'choi' and an(n) not in J.get('DONG_TAC_NHAT', []):   # động tác nhặt đồ dưới đất (tap_thu_vai.json): chổi còn nằm, không đo tay trên cán đứng (02/12)
                    d = that(c, v, t); q = tay(d, ben)[0]; h = q[1] - d['p'][1]
                    if not 1.25 <= h <= 4.4: ghi(c, v, False, 'đồ', f'tay cầm chổi cao {so(h)} stud ở “{n["chu"]}”, ngoài cán (1,25–4,4)')
                    for w in chinh:
                        if w == v: continue
                        o = that(c, w, t)['ph'][1]; l = o[1].T @ (A((q[0], o[0][1], q[2])) - o[0]); x = float(np.max(np.abs(l[[0, 2]]) - o[2][[0, 2]] / 2))
                        if x < .05 and not any(m == 'đồ' and 'xuyên' in s_ for _, m, s_ in KQ[c][v]): ghi(c, v, False, 'đồ', f'cán chổi trong tay {VI[v]} xuyên qua thân {VI[w]} ở “{n["chu"]}”')
    for v, mon, ben in thieu_cam_dope(c, chinh):   # VD-263: sổ đạo cụ ghi món ở tay mà dope để tay đó rỗng -> không chấm đạt
        ghi(c, v, False, 'đồ', f'sổ đạo cụ ghi {mon} ở tay:{v}.{ben} câu {c} mà dope tay {"phải" if ben == "phai" else "trái"} rỗng (ô cam "P …, T …"): thêm CAM ở Phân vai (VD-263)')
    for v in chinh:
        k = KH.get((c - 1, v))
        if k:
            a, b = k['nhip'][-1]['cam'], KH[c, v]['nhip'][0]['cam']
            ghi(c, v, True, 'đồ', f'đồ cầm đầu câu “{b}” ' + ('giống' if a == b else f'KHÁC cuối câu {c - 1} “{a}”'))


def thieu_cam_dope(c, chinh):
    """VD-263 phía thử vai: (vai, món, tay) mà sổ đạo cụ ghi tay:VAI.phai|trai ở câu c còn mọi nhịp dope của vai đó để tay ấy rỗng ('-').
    Dùng chung phan_vai.thieu_so_cam (cùng luật với sổ CAM của Phân vai); sổ cam ở đây = ô cam "P …, T …" của nhịp đã áp dope."""
    import phan_vai as _PV
    so = {m: [x for x in d if x.get('cau') == c] for m, d in SO_CHO.items()}
    cam = {v: {c: [(n.get('chu', ''), cam_tay(n)['P'], cam_tay(n)['T']) for n in KH[c, v]['nhip']]} for v in chinh if (c, v) in KH}
    return [(v, mon, ben) for _, v, mon, ben in _PV.thieu_so_cam(so, cam) if v in cam]


def z_hop(b):
    """z1 của hộp khối cảnh: cắt ở 12 (bỏ phần xa sau máy) nhưng không để z1 < z0 (khối nằm hẳn sau 12 thì boi_canh bỏ, không vẽ hộp ngược)."""
    return max(b[6], min(b[7], 12))


def ho(q, w, d, i): return kc_khoi(q, d, i) - w  # khe hở giữa bàn tay (nửa bề rộng w) và khối


# ---------- luật câu khó trên R6 (02/12, I.1.2.A) ----------
# Lồng cũ chỉ đo tâm khối, nên hai đầu R6 (trụ rộng 1,52) đè nhau nửa đầu vẫn qua. Câu khó (tap_thu_vai.json CAU_KHO) đo cả thể tích:
# lấy mẫu 5×5×5 điểm trong mỗi khối (đầu: chỉ điểm trong trụ), điểm nào nằm sâu trong khối người kia quá NG_KHO stud là lồng.
# Chạm cố ý: CHAM_SAU (trần sâu) như luật lồng cũ; CHAM_KHO [{cau, vai, tay 'P'|'T', toi, khoi (0..5 | 'tay' = tay cùng tên của người kia), tu, den (chỉ số nhịp của vai, mặc định tới hết), khe, ly}]
# là chỗ tay PHẢI chạm (khe hở ≤ khe stud ở mọi nhịp từ tu); cặp tay đó với khối đó được lún tới 0,25.
CAU_KHO = tuple(J.get('CAU_KHO', ()))
NG_KHO = J.get('NG_KHO', .2)
CHAM_KHO = [dict(x) for x in J.get('CHAM_KHO', [])]
_G5 = np.linspace(-.5, .5, 5)
_MAU = {i: [A((a, b, c_)) for a in _G5 for b in _G5 for c_ in _G5 if i or a * a + c_ * c_ <= .25 + 1e-9] for i in (0, 1)}


def diem_khoi(d, i):
    p, R, s = d['ph'][i]; return [p + R @ (u * s) for u in _MAU[min(i, 1)]]


def soat_kho(c):
    if c not in CAU_KHO: return
    ng = [v for v in vais(c) if not KH[c, v]['nen']]
    te = sorted({round(t, 2) for v in ng for _, t in gio_soat(c, v)})
    cho = {(x['vai'], 5 if x['tay'] == 'P' else 4, x['toi'], (5 if x['tay'] == 'P' else 4) if x['khoi'] == 'tay' else x['khoi']) for x in CHAM_KHO if x['cau'] == c}
    cho |= {(w, j, v, i) for v, i, w, j in cho}
    long = {}
    for t in te:
        ds = {v: that(c, v, t) for v in ng}
        for v in ng:
            for w in ng:
                if v == w: continue
                for i in range(6):
                    if (c, v, i, w) in DUOC_CHAM: continue
                    P = diem_khoi(ds[v], i)
                    for j in range(6):
                        x = min(kc_khoi(q, ds[w], j) for q in P)
                        cs = CHAM_SAU.get((c, v, i, w, j)) or CHAM_SAU.get((c, w, j, v, i))
                        tran = max(NG_KHO, cs[0] if cs else 0, .25 if (v, i, w, j) in cho else 0)
                        if -x > tran and -x > long.get((v, w, i, j), (0, 0))[0]: long[v, w, i, j] = (-x, t)
    for v in ng:
        L = sorted(((x, t, w, i, j) for (a, w, i, j), (x, t) in long.items() if a == v), reverse=True)
        for x, t, w, i, j in L[:3]: ghi(c, v, False, 'R6 khó', f'{TEN_KHOI[i]} lồng vào {TEN_KHOI[j]} của {VI[w]} sâu {so(x)} stud ở {so(t)} s (đo cả thể tích khối R6, ngưỡng {so(NG_KHO)})')
        if not L: ghi(c, v, True, 'R6 khó', f'không khối nào lồng người khác quá {so(NG_KHO)} stud (đo cả thể tích khối R6)')
    for x in CHAM_KHO:
        if x['cau'] != c: continue
        v, ben = x['vai'], x['tay']; L = KH[c, v]['nhip']; nh = {id(n) for n in L[x.get('tu', 0):x.get('den', len(L) - 1) + 1]}; xa = (0, 0)
        for n, t in gio_soat(c, v):
            if id(n) not in nh: continue
            a, b = that(c, v, t), that(c, x['toi'], t); q = tay(a, ben)[0]
            k = float(np.linalg.norm(q - tay(b, ben)[0])) - 2 * rong_tay(a) if x['khoi'] == 'tay' else kc_khoi(q, b, x['khoi']) - rong_tay(a)
            if k > xa[0]: xa = (k, t)
        ghi(c, v, xa[0] <= x.get('khe', .2), 'R6 khó', f'{x["ly"]}: bàn tay ' + (f'hở {so(xa[0])} stud ở {so(xa[1])} s (cần ≤ {so(x.get("khe", .2))})' if xa[0] > x.get('khe', .2) else 'tới chỗ chạm ở mọi nhịp'))



# ---------- nhịp theo dope cuối (phát thử) ----------
_KH_GOC = {}   # nhịp Phân vai dày gốc của từng (câu, vai), chép một lần trước khi áp dope


_TAY_VAT = {'choi', 'giay', 'but', 'xe_rac', 'mic', 'dep', 'men', 'soi_vai', 'so'}   # tên vật mà ô cam của nhịp biết ('P <vật>, T <vật>')
_VAT_DOPE = {'giay_moi': 'giay'}   # mã vật trong dope -> tên ô cam


def _pos_dope(vd, t):
    """vị trí (x, z) mà dope CHỐT cho vai tại t (giây từ đầu shot): đúng mốc của duong_di (lệch ≤ 0,05 s), hoặc dich khi vai không có đường đi. Giữa hai mốc không nội suy: Phân vai và dope nội suy khác nhau, ép theo dope làm vai lùi tới 4 stud (đo 03/12)."""
    d = vd.get('duong_di') or []
    if d:
        m = min(d, key=lambda a: abs(a['t'] - t))
        return (m['pos'][0], m['pos'][2]) if abs(m['t'] - t) <= .05 else None
    q = vd.get('dich')
    return (q[0], q[2]) if isinstance(q, list) and len(q) == 3 else None


def _nap_dope(n, x, vd, t, ra):
    """Cho phát thử LÁI bằng dữ liệu dope mới: vị trí (dich/duong_di), đoạn chuyển tron (quay thân), @vật ở ô tay. Cùng một dope sinh từ Phân vai thì không đổi gì; dope sửa (chỗ đứng, đường đi, vật) thì hình đổi theo."""
    q = _pos_dope(vd, t)
    if q:
        a = td(n)
        if math.hypot(a[0] - q[0], a[2] - q[1]) > .05:
            n['toa_do'] = f'{q[0]:.3f};{a[1]:.3f};{q[1]:.3f}'
            if vd.get('giu_cho'): ra['giu_cho'] = ra.get('giu_cho', 0) + 1   # dope_sheet.sua_chan giữ chỗ người nằm/ngồi (DS01): đổi cố ý, không tính lệch
            else: ra['doi_vi_tri'] += 1
    if x.get('tron'): n['tron'] = float(x['tron']); ra['tron'] += 1
    m = re.match(r'P (.+?), T (.+)', n['cam']); P, T_ = m[1].strip(), m[2].strip(); dd = False
    for ben, mt in re.findall(r'(trái|phải):[^/]*?@(\w+)', x.get('tay', '')):
        ten = _VAT_DOPE.get(mt, mt)
        if ten not in _TAY_VAT: continue
        if ben == 'phải' and P == '-': P = ten; dd = True
        if ben == 'trái' and T_ == '-': T_ = ten; dd = True
    if dd: n['cam'] = f'P {P}, T {T_}'; ra['at_vat'] += 1


def ap_dope(DS):
    """Cho phim đọc nhịp từ dope CUỐI (dope_sheet.can_chinh có thể dời nhịp, đổi mặt): thay giờ, mã mặt, động tác của nhịp Phân vai dày bằng nhịp cùng chữ trong dope.
    Giờ dope (đầu shot + t) đổi về giờ dáng theo đúng phép dãn của phát thử (đầu/cuối câu trong dope -> T0..T1 gốc của câu). Gọi lại nhiều lần được: luôn làm từ nhịp gốc.
    Nhịp dope lặp lại ở đầu shot sau (nhịp đang giữ chép sang) bỏ qua. Nhịp Phân vai không có nhịp cùng chữ trong dope giữ nguyên. -> dict(khop=số nhịp theo dope, khong_khop=[(câu, vai, chữ)])."""
    import copy
    _P.clear(); _H.clear(); _VT.clear(); _CAT.clear(); _GIAN.clear(); _DI.clear()   # dáng đã tính (khoá theo giờ) không còn đúng khi nhịp đổi
    for k, v in KH.items(): _KH_GOC.setdefault(k, copy.deepcopy(v['nhip']))
    _GHIM.clear()
    for k, v in KH.items(): v['nhip'] = copy.deepcopy(_KH_GOC[k])
    for x in [x for x in (json.loads((O / 'sua_dope_duyet.json').read_text(encoding='utf8')) if (O / 'sua_dope_duyet.json').exists() else []) if 'cau' in x]:   # dời vai theo phiếu duyệt (sua_dope_duyet.py cũng dời dope y vậy)
        for n in KH.get((x['cau'], x['vai']), {}).get('nhip', []):
            a = td(n); a = (x['dat'][0], a[1], x['dat'][1]) if 'dat' in x else (a[0] + float(x.get('dx', 0)), a[1], a[2] + float(x.get('dz', 0)))
            n['toa_do'] = f"{a[0]:.3f};{a[1]:.3f};{a[2]:.3f}"
    cs = sorted({c for c, _ in KH})
    _GHIM['T0'] = {c: T0(c) for c in cs}
    _GHIM['T1'] = {c: T1(c) for c in cs}   # ghim giờ gốc: dời nhịp trong dope không làm đổi khung giờ của câu
    ra = dict(khop=0, khong_khop=[], doi_vi_tri=0, tron=0, at_vat=0); theo = {}
    for s in sorted(DS['shot'], key=lambda s: s['shot']): theo.setdefault(s['cau'], []).append(s)
    for c, ss in theo.items():
        if not vais(c): continue
        a0, a1 = ss[0]['start'], ss[-1]['end']; b0, b1 = _GHIM['T0'][c], _GHIM['T1'][c]
        _CAT[c] = [b0 + (s['start'] - a0) / max(a1 - a0, 1e-3) * (b1 - b0) for s in ss[1:]]   # chỗ cắt shot theo giờ dáng: không quay dần vắt qua chỗ cắt
        for s in ss:   # nhìn gian theo shot (giờ dope -> giờ dáng như chỗ cắt)
            for v_, vd in (s.get('vai') or {}).items():
                if (vd or {}).get('nhin_gian'):
                    g_ = lambda x: b0 + (x - a0) / max(a1 - a0, 1e-3) * (b1 - b0)
                    _GIAN.setdefault((c, v_), []).append((g_(s['start']), g_(s['end']), float(vd['nhin_gian']['w']), list(vd['nhin_gian']['diem'])))
                di_ = (vd or {}).get('di') or {}
                if isinstance(di_.get('t0'), (int, float)) and isinstance(di_.get('t1'), (int, float)) and di_['t1'] > di_['t0']:   # H11: cửa sổ dời theo dope
                    g_ = lambda x: b0 + (x - a0) / max(a1 - a0, 1e-3) * (b1 - b0)
                    _DI.setdefault((c, v_), []).append((g_(s['start'] + di_['t0']), g_(s['start'] + di_['t1']), di_.get('chan') or ''))
        for v in vais(c):
            cand = []   # [(giờ dope, nhịp dope)], bỏ nhịp chép sang đầu shot sau
            for j, s in enumerate(ss):
                for x in (s.get('vai', {}).get(v) or {}).get('nhip', []):
                    chep = bool(j and x.get('t') == 0 and cand and cand[-1][2] != j and cand[-1][1].get('chu') == x.get('chu'))
                    if not chep: cand.append((s['start'] + x['t'], x, j))
                    for g in x.get('gop_nhip', []): cand.append((s['start'] + g['t'], dict(chu=g['chu']), j))   # nhịp "giữ" lặp đã gộp vào nhịp này (dope_chuan): vẫn giữ giờ dope của nó để giờ dáng không lệch
            L = KH[c, v]['nhip']; i = 0
            for n in sorted(L, key=lambda n: n['t']):
                j_ = next((q for q in range(i, len(cand)) if str(cand[q][1].get('chu', '')).strip() == str(n.get('chu') or '').strip()), None)   # tìm nhịp cùng chữ phía sau; không thấy thì không nuốt các nhịp còn lại
                if j_ is None: ra['khong_khop'].append((c, v, n.get('chu'))); continue
                i = j_; D, x, _ = cand[i]; i += 1; ra['khop'] += 1
                vd_ = ss[cand[j_][2]].get('vai', {}).get(v) or {}; s_ = ss[cand[j_][2]]
                _nap_dope(n, x, vd_, D - s_['start'], ra)   # vị trí, tron, @vật từ dope (I.1.2.h mục A bước 2)
                n['t'] = round(max(b0, b0 + (D - a0) / max(a1 - a0, 1e-3) * (b1 - b0)), 4)
                if x.get('mat') and x['mat'] != 'thiếu': n['mat'] = x['mat']
                n.pop('clip_tu', None); n.pop('clip_toc', None)
                if isinstance(x.get('clip'), dict) and all(isinstance(x['clip'].get(q), (int, float)) for q in ('tu', 'den')):   # G2: cửa sổ trong clip bobj; tốc độ = độ dài cửa sổ / độ dài nhịp (đổi về giờ dáng bằng phép dãn của câu)
                    dd = (x.get('den', 0) - x.get('tu', 0)) * (b1 - b0) / max(a1 - a0, 1e-3) if all(isinstance(x.get(q), (int, float)) for q in ('tu', 'den')) else 0
                    n['clip_tu'] = float(x['clip']['tu']); n['clip_toc'] = round((x['clip']['den'] - x['clip']['tu']) / dd, 4) if dd > 1e-6 else 1.0
                an_ = re.sub(r'\s*\(.*', '', str(n.get('anim', ''))).strip()
                if x.get('anim') and x['anim'] != 'thiếu' and x['anim'] != an_: n['anim'] = x['anim']
            L.sort(key=lambda n: n['t'])
    return ra


# ---------- nướng dữ liệu cho trang ----------
_LAYOUT = {}   # {câu: [May]} đọc một lần từ layout.json (layout.py)
LUOI = {int(k): [tuple(x) for x in v] for k, v in J.get('LUOI', {}).items()}   # giây chụp lưới + lời chú từng câu


def _tam(c):
    d = [dang(c, v, T0(c) + .2)['dau'] for v in vais(c)]; n = max(1, len(d))
    return [sum(float(x[i]) for x in d) / n for i in range(3)] if d else [0., 3., 0.]


MAY_THU_VAI = 'máy thử vai, không phải layout (tập chưa có layout.json, 6L chưa làm)'


def may_thu_vai(c):
    """MÁY THỬ VAI (không phải máy phim, không phải layout 6L): rộng/gần quanh tâm đầu các vai ở đầu câu, chỉ để xem dáng ở khâu 5F trước khi có layout.json."""
    gx = canh_cua(c)['goc'][0]; t = _tam(c); x, y, z = t[0] - gx, t[1], t[2]
    return {'rong': lam([x, y + 2.5, z + 16, x, y - 1, z]), 'gan': lam([x + 1.5, y + 1, z + 7, x, y - .5, z])}


def may_quay(c, thu_vai=False):
    """máy rộng/gần của câu c, lấy từ layout.json (một nguồn máy, SM-022; layout.py): rộng = shot FOV lớn nhất của câu, gần = shot FOV nhỏ nhất; trừ gốc cảnh để ra toạ độ địa phương.
    Thiếu layout.json hoặc câu không có shot thì dừng ("thiếu layout.json (6L)"), không tự tính máy.
    NGOẠI LỆ: thu_vai=True (chỉ trang thử vai 5F, chạy trước 6L), hoặc đang ở proxy (chưa khoá nhịp, proxy.dang_proxy: storyboard nháp), mà tập CHƯA CÓ file layout.json thì dùng may_thu_vai (có nhãn). Đã khoá nhịp thì thiếu layout.json vẫn dừng."""
    import layout as LY, proxy as PX
    if (thu_vai or PX.dang_proxy(TAP)) and not LY.duong_dan(TAP).exists(): return may_thu_vai(c)   # trước khoá nhịp (proxy, storyboard nháp) chưa có layout.json thì dùng máy nháp của thử vai
    if 'x' not in _LAYOUT:
        import layout as LY; _LAYOUT['x'] = LY.theo_cau(LY.doc_hoac_dung(TAP))
    ms = _LAYOUT['x'].get(c)
    if not ms: sys.exit(f'layout.json không có câu {c} (6L): đạo diễn viết máy cho mọi câu; công cụ không tự tính máy')
    gx = canh_cua(c)['goc'][0]; la = lambda m: lam([m.p[0] - gx, m.p[1], m.p[2], m.t[0] - gx, m.t[1], m.t[2]])
    return {'rong': la(max(ms, key=lambda m: m.fov)), 'gan': la(min(ms, key=lambda m: m.fov))}


def luoi_chu(c):
    """giây chụp lưới của câu c: bảng riêng tập (LUOI) nếu có; không thì đầu câu (rộng) và giữa câu (gần)."""
    if c in LUOI: return LUOI[c]
    return [(T0(c) + .1, 'rong', 'đầu câu'), ((T0(c) + T1(c)) / 2, 'gan', 'giữa câu')]
NHAT = ('95a58c', 'c9b79a', '8a9aa6', 'd8c9a8', '9a9a96', '9db8c9', '8e8e98', '8a8f62')
lam = lambda x, n=3: [round(float(v), n) for v in x]


def khoa_mat_nhip(L, tuoi):
    """Khoá ảnh mặt 'nhóm-mã' cho từng nhịp. Mã = 2–3 số đầu của ô mat ('72·1' -> 72, '100·1' -> 100). Nhịp không có mã thì giữ mã nhịp trước; nhịp đầu không có thì mã 00 (bình thường) của nhóm tuổi, không để rỗng."""
    ra, ma = [], '00'
    for n in L:
        m = re.match(r'\s*(\d{2,3})(?!\d)', n.get('mat') or ''); ma = m[1] if m else ma; ra.append(f'{tuoi}-{ma}')
    return ra


def khoa_mat_khung(c, v, ts):
    """Khoá ảnh mặt theo từng khung giờ ts của vai v ở câu c (lấy mã mặt của nhịp chứa khung đó)."""
    ks = khoa_mat_nhip(KH[c, v]['nhip'], (MA.VAI.get(v) or ['trung-nien'])[0]); return [ks[nhip_luc(c, v, t)[0]] for t in ts]


_TEX = {}


def tex_vai(v):
    """Texture áo/quần vẽ bằng tool V3.2 (tools/kit/ve_texture_vai.py --tap) ở <tập>/nguon/texture/<vai>/: dict(ao, quan = khoá ảnh trong MAT,
    vung = {mặt khối: [u, v, rộng, cao] trong atlas}) hoặc None (chưa vẽ -> nguoi_3d.js tô màu phẳng)."""
    if v not in _TEX:
        d = O / 'nguon/texture' / v; _TEX[v] = None
        if all((d / f).exists() for f in ('ao_atlas.png', 'quan_atlas.png', 'vung_atlas.json')):
            g = json.loads((d / 'vung_atlas.json').read_text(encoding='utf8'))
            _TEX[v] = dict(ao=f'tex:{v}:ao', quan=f'tex:{v}:quan', vung={k: [round(x, 5) for x in u] for a in ('ao_atlas', 'quan_atlas') for k, u in g[a].items()})
    return _TEX[v]


def js_nguoi():
    """JS dựng người cho trang: dữ liệu lưới Gà R6 (tools/kit/ga_r6.py, GA_R6) + tools/phim/nguoi_3d.js."""
    return GA.js_du_lieu() + (_MA / 'nguoi_3d.js').read_text(encoding='utf8')


def mat_trong(t, ma):
    """Ảnh mặt Tuan Emotion Face nền TRONG SUỐT (128 px) để dán lên trụ đầu Gà; cùng lớp, cùng chỗ như mat_anh.mat (nền da)."""
    from PIL import Image
    a = MA.D['ages'][t]; nen = Image.new('RGBA', (256, 256), (0, 0, 0, 0))
    for lop in ('fx', 'brow', 'eyes', 'mouth'):
        if lop not in a['expressions'][ma]: continue
        pg, x, y, w, h, px, py = a['rects'][f'{ma}-{lop}']
        o = MA.trang(t, pg).crop((x, y, x + w, y + h))
        assert o.getchannel('A').getextrema()[1] > 100, (t, ma, lop, 'lớp trống')
        nen.alpha_composite(o, (px, py))
    return nen.resize((128, 128), Image.LANCZOS)


def bang_mat(cau):
    """{khoá: dataURI webp} đúng các khoá mặt mà các câu dùng (cau = danh sách kết quả nuong; nền trong suốt) + 'ga:nen' (ga.png bỏ mặt cười,
    1024×512, có alpha; chỉ khi có vai Gà) + atlas áo/quần của vai có texture (khoá 'tex:<vai>:ao|quan', 512², chỗ trong suốt = da của vai)."""
    import base64, io
    from PIL import Image
    u = lambda im, q: (lambda b: (im.save(b, 'WEBP', quality=q), 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode())[1])(io.BytesIO())
    ra = {k: u(mat_trong(*k.rsplit('-', 1)), 85) for k in sorted({k for c in cau for v in c['vai'] for k in v['mat']})}
    if any(v.get('ga') for c in cau for v in c['vai']): ra['ga:nen'] = u(GA.nen().resize((1024, 512), Image.LANCZOS), 90)   # chỉ vai Gà dùng đầu Gà
    for k in sorted({v['tex'][x] for c in cau for v in c['vai'] if v.get('tex') for x in ('ao', 'quan')}):
        _, v, x = k.split(':')
        im = Image.open(O / 'nguon/texture' / v / f'{x}_atlas.png').convert('RGBA'); nen = Image.new('RGBA', im.size, tuple(int(GA.da_vai(HS.get(v, {}))[j:j + 2], 16) for j in (0, 2, 4)) + (255,))   # chỗ trong suốt (tay, chân trần) = màu da của vai
        nen.alpha_composite(im); ra[k] = u(nen.convert('RGB').resize((512, 512), Image.LANCZOS), 80)
    return ra


def boi_canh(c, ra, cq=None):
    """khối cảnh của câu c vào ra['hop'], đạo cụ có mẫu 3D vào ra['tinh'] (dùng chung cho câu có vai và câu chỉ có lời kể)."""
    cq = cq or canh_cua(c); gx = cq["goc"][0]
    for b in cq['khoi']:
        t = b[0]; x0, x1 = b[2] - gx, b[3] - gx; cx, cz = (x0 + x1) / 2, (b[6] + b[7]) / 2
        if x1 < -22 or x0 > 22: continue
        n_t, n_h = len(ra['tinh']), len(ra['hop'])
        if t.startswith('COT_LOA'): ra['tinh'].append(dict(ma='cot_loa', tt='', p=[cx, 0, cz]))
        elif t.startswith('LOA'): ra['tinh'].append(dict(ma='loa', tt=J.get('LOA_TT', {}).get(str(c), 'im'), p=[cx, 8.4, cz + .2]))
        elif t.startswith('XE_RAC'):
            dx_, dz_ = J.get('XE_RAC_DOI', {}).get(f'{t}@{c}', J.get('XE_RAC_DOI', {}).get(t, (0, 0)))   # khoá 'XE_RAC@27' = riêng câu; dời xe theo khối (phiếu duyệt: xe lồng người), dữ liệu tập
            ra['tinh'].append(dict(ma='xe_rac', tt=J.get('XE_RAC_TT', {}).get(str(c), ''), p=[cx + dx_, 0, cz - .3 + dz_]))
        elif t.startswith('LA_XE') and J.get('XE_RAC_TT', {}).get(str(c)) == 'mo': continue   # thùng mở đã có rác + lá trong mẫu 3D
        elif t.startswith('GHE_ME'): ra['tinh'].append(dict(ma='ghe_me', tt='', p=[cx, 0, cz], ry=math.pi))   # mặt ngồi quay về sân khấu như hàng ghế khán giả
        elif t.startswith('SOI_VAI'): ra['tinh'].append(dict(ma='soi_vai', tt='', p=[cx, b[4] - .1, cz]))   # sợi vải sọc đỏ cùng vải quấn cán chổi (03/12 duyệt shot 104), không phải khối đỏ trơn
        elif t.startswith('CHOI_DUNG'): ra['tinh'].append(dict(ma='choi', tt='nguyen', o={'vai': 'du'}, p=[cx, 0, cz], rz=-.14))
        elif b[6] >= 12: continue   # khối nằm hẳn sau z 12 (phần bị cắt): bỏ, không thành hộp ngược z0 > z1 làm máy soát che báo sai (Bóng bay shot 6, 10)
        else: ra['hop'].append(lam((x0, x1, b[4], b[5], b[6], z_hop(b))) + [b[8] if len(b) > 8 else '2a3a44'])
        for x in ra['tinh'][n_t:]: x['ten'] = t   # tên khối cảnh: layout `an` (SM-026) ẩn khối theo tên trong phát thử
        for x in ra['hop'][n_h:]: x.append(t)
    for x in J.get('THEM_TINH', {}).get(str(c), []): ra['tinh'].append(dict(x))   # đồ thêm theo phiếu duyệt (toạ độ theo gốc cảnh): hàng khán giả, xe rác làm chứng...


GIAT_DO, GIAT_X, GIAT_DOI = 50.0, 3.0, 0.9   # GIAT_DOI: stud chi dời so thân/khung; độ/khung: một khối xoay quá ngưỡng này và gấp GIAT_X lần khung kề là giật (02/12 I.1.2.e)


def _qn(q): return q / np.linalg.norm(q, axis=-1, keepdims=True)
def _qc(q): return q * A((-1, -1, -1, 1.0))
def _qm(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return A((w1 * x2 + x1 * w2 + y1 * z2 - z1 * y2, w1 * y2 - x1 * z2 + y1 * w2 + z1 * x2, w1 * z2 + x1 * y2 - y1 * x2 + z1 * w2, w1 * w2 - x1 * x2 - y1 * y2 - z1 * z2))
def _qv(q, v):
    u = A(q[:3]); w = q[3]; t = 2 * np.cross(u, v); return v + w * t + np.cross(u, t)
def _slerp(a, b, x):
    d = float(np.dot(a, b))
    if d < 0: b, d = -b, -d
    if d > .9995: return _qn(a + (b - a) * x)
    th = math.acos(d); return (math.sin((1 - x) * th) * a + math.sin(x * th) * b) / math.sin(th)
def _goc(a, b): return math.degrees(2 * math.acos(min(1.0, abs(float(np.dot(a, b))))))


def _rai(G, a, b, B):
    """nội suy khung a+1..b-1 giữa khung a và b theo hệ thân (khối 1)."""
    P0, Q0 = G[a, 1, :3].copy(), G[a, 1, 3:].copy(); P1, Q1 = G[b, 1, :3].copy(), G[b, 1, 3:].copy()
    r0 = [(_qv(_qc(Q0), G[a, j, :3] - P0), _qm(_qc(Q0), G[a, j, 3:])) for j in range(B)]
    r1 = [(_qv(_qc(Q1), G[b, j, :3] - P1), _qm(_qc(Q1), G[b, j, 3:])) for j in range(B)]
    for i in range(a + 1, b):
        x = (i - a) / (b - a); x = x * x * (3 - 2 * x); Pt = P0 + (P1 - P0) * x; Qt = _slerp(Q0, Q1, x)
        for j in range(B):
            if j == 1: G[i, j, :3], G[i, j, 3:] = Pt, Qt; continue
            rp = r0[j][0] + (r1[j][0] - r0[j][0]) * x; rq = _slerp(r0[j][1], r1[j][1], x)
            G[i, j, :3] = Pt + _qv(Qt, rp); G[i, j, 3:] = _qm(Qt, rq)


def loc_giat(fs, ts, cat=()):
    """Lọc giật cuối: khung k→k+1 có khối xoay vọt (> GIAT_DO°, gấp GIAT_X lần khung kề) thì rải lại trong 3–4 khung,
    nội suy theo hệ toạ độ thân (thân: lerp vị trí + slerp hướng; tay chân/đầu: slerp so với thân) để tay chân không cắt qua người.
    Không lọc cú giật nằm đúng chỗ cắt shot (người xem không thấy); cửa sổ không vắt qua chỗ cắt shot (đầu shot giữ dáng gốc)."""
    N = len(fs)
    if N < 4: return fs
    F = A(fs, float).reshape(N, -1, 7); B = F.shape[1]
    def dq(k): return max(_goc(F[k, j, 3:], F[k + 1, j, 3:]) for j in range(B))
    def ben_cat(k):   # chỉ số chỗ cắt nằm giữa khung k và k+1
        return any(ts[k] < x <= ts[k + 1] for x in cat)
    def dr(k):   # chi dời so với thân giữa khung k và k+1 (stud)
        return max(float(np.linalg.norm((F[k + 1, j, :3] - F[k + 1, 1, :3]) - (F[k, j, :3] - F[k, 1, :3]))) for j in range(B))
    D = [dq(k) for k in range(N - 1)]; R = [dr(k) for k in range(N - 1)]; sua = []; truoc = []
    for k in range(N - 1):
        nb = [D[j] for j in (k - 1, k + 1) if 0 <= j < N - 1]; nr = [R[j] for j in (k - 1, k + 1) if 0 <= j < N - 1]
        if ((D[k] > GIAT_DO and D[k] > GIAT_X * max(nb + [5.0])) or (R[k] > GIAT_DOI and R[k] > GIAT_X * max(nr + [.1]))):
            if not ben_cat(k): sua.append(k)
            elif k >= 3 and any(ts[k] < x < (ts[k] + ts[k + 1]) / 2 for x in cat): truoc.append(k)
    G = F.copy()
    for k in truoc:   # chỗ cắt rơi nửa đầu khung: shot mới vẫn thấy nửa cú quay → quay xong trước chỗ cắt (cuối shot trước)
        G[k] = G[k + 1]; a = k - (4 if D[k] > 120 else 3)
        while a < k - 1 and any(ben_cat(j) for j in range(a, k)): a += 1
        if k - a < 2: continue
        _rai(G, a, k, B)
    for k in sua:
        a, b = k - 1, k + (3 if D[k] > 120 else 2)
        while a < k and any(ben_cat(j) for j in range(a, k)): a += 1        # không vắt qua chỗ cắt phía trước
        while b > k + 1 and any(ben_cat(j) for j in range(k + 1, b)): b -= 1  # và phía sau
        rong = 4 if D[k] > 120 else 3
        if b - a < rong:   # một phía bị chỗ cắt chặn: nới sang phía kia để cú quay xong trước / bắt đầu sau chỗ cắt
            if b < k + (3 if D[k] > 120 else 2):
                while b - a < rong and a > 0 and not ben_cat(a - 1): a -= 1
            else:
                while b - a < rong and b < N - 1 and not ben_cat(b): b += 1
        a = max(a, 0); b = min(b, N - 1)
        if b - a < 2: continue
        _rai(G, a, b, B)
    if not sua and not truoc: return fs
    return [[round(float(u), 4 if (m % 7) >= 3 else 3) for m, u in enumerate(row)] for row in G.reshape(N, -1)]


def fps_tap():
    """khung/s dùng chung cho MỌI câu của tập (06/12): một câu có đi/chạy thì cả tập 30, nếu không thì 10; trước đây chỉ câu có đi lên 30 làm câu 3 lệch fps các câu khác."""
    if 'fps_tap' not in _P:
        _P['fps_tap'] = FPS_DI if any(doan_di(c, v) for c, v in KH if not KH[c, v]['nen']) else FPS
    return _P['fps_tap']


def nuong(c, thu_vai=False):
    cq = canh_cua(c); gx = cq['goc'][0]; fps = fps_tap()   # MỘT fps cho cả tập (06/12): có câu đi/chạy thì mọi câu 30 khung/s (10 khung/s nội suy làm bàn chân chạy lướt, 03/12 duyệt), không thì 10
    N = math.ceil((T1(c) - T0(c)) * fps); ts = [min(T0(c) + i / fps, T1(c) - .001) for i in range(N + 1)]; G = A((gx, 0, 0))
    ra = dict(n=c, loi=LOI[c], t0=round(T0(c), 3), t1=round(T1(c), 3), fps=fps, chu=[[round(t, 3), w] for t, w in tu_chu(c)], hop=[], tinh=[], vai=[], dong=[], cam=may_quay(c, thu_vai), luoi=[[max(T0(c), min(t, T1(c) - .02)), k, s] for t, k, s in luoi_chu(c)])
    if thu_vai and ra['cam'] == may_thu_vai(c): ra['may_nhan'] = MAY_THU_VAI
    boi_canh(c, ra)
    if c in GIA: ra['tinh'].append(dict(ma='_gia', tt='', p=lam(GIA[c]), cao=GIA_CAO))
    for v in vais(c):
        hs = HS[v]; tvs = [g['moc'] for g in KH[c, v]['nhom']] if 'nhom' in KH[c, v] else [None]
        for i, tv in enumerate(tvs):
            fs = []
            for t in ts:
                d = that(c, v, t, tv); f = []
                for p, R, s in d['ph']: f += lam(p - G) + lam(quat(R), 4)
                fs.append(f)
            fs = loc_giat(fs, ts, _CAT.get(c, ()))
            ra['vai'].append(dict(ma=v, ten=VI[v] if tv is None else f'{v} {tv}', sz=[lam(s) for _, _, s in d['ph']], mau=[GA.da_vai(hs), NHAT[i] if tv else hs['ao'], hs['quan'], hs['toc']], mat=khoa_mat_khung(c, v, ts), f=fs, **({'tex': tex_vai(v)} if tex_vai(v) else {}), **({'ga': 1} if GA.la_ga(hs) else {}), **({'mu': hs['mu']} if hs.get('mu') else {})))   # da theo hồ sơ (04/12), chỉ vai Gà giữ đầu Gà
    ids = {}
    for i, t in enumerate(ts):
        for k, x in do_vat(c, t, 2).items(): ids.setdefault(k, (x[0], x[1], x[2], {}))[3][i] = lam(x[3] - G) + lam(quat(x[4] / np.cbrt(np.linalg.det(x[4]))), 4) + [round(float(np.cbrt(np.linalg.det(x[4]))), 2)]
    if 'xe_rac' in ids:   # xe được đẩy trong câu: bỏ xe đứng yên của mặt bằng, khung không đẩy thì xe đứng ở chỗ gần nhất lúc đẩy
        ra['tinh'] = [x for x in ra['tinh'] if x['ma'] != 'xe_rac']; fr = ids['xe_rac'][3]; co = sorted(fr)
        for i in range(len(ts)):
            if i not in fr: fr[i] = fr[min(co, key=lambda j: abs(j - i))]
    them, bo = theo_vat_do(c, ts, ids, ra['tinh'], G)   # ô chỗ có kiểu (I.1.2.l.4, BB-07/TT04): vật dựa vào vật động đi theo nó (trước: luật riêng chổi/xe, shot 48 50 68 70)
    ra['tinh'] = [x for x in ra['tinh'] if x['ma'] not in bo]; ids.update(them)
    ids.update(theo_nguoi(c, ts, ra, ids, cq))   # N3-7: khối gắn người (nguoi:V.ben / tay:V.ben) đi theo người, không bỏ lại trong ra['hop']
    for k, (ma, tt, o, fr) in ids.items(): ra['dong'].append(dict(ma=ma, tt=tt, o=o, f=[fr.get(i, 0) for i in range(len(ts))]))
    return ra


def bang(c):
    r = ''; dem = [0, 0]
    for v in vais(c):
        L = KQ[c][v]; loi = [l for ok, _, l in L if not ok]; dem[bool(loi)] += 1
        dt = ' → '.join(dict.fromkeys(an(n) for n in KH[c, v]['nhip'])); mat = ' → '.join(dict.fromkeys(n['mat'] for n in KH[c, v]['nhip']))
        tom = ' · '.join(loi[:2]) + (f' (+{len(loi) - 2} lỗi nữa)' if len(loi) > 2 else '') if loi else 'tay, mắt, chỗ đứng, đồ cầm đều qua máy soát số'
        ct = ''.join(f'<li class="{"l" if not ok else "d"}">{"LỖI" if not ok else "đạt"} · {e(m)}: {e(l)}</li>' for ok, m, l in L)
        r += f'<tr><td><b>{e(VI[v])}</b></td><td>{e(dt)}</td><td>{e(mat)}</td><td><b class="{"l" if loi else "d"}">{"LỖI" if loi else "ĐẠT"}</b> {e(tom)}<details><summary>Từng mục đo</summary><ul>{ct}</ul></details></td></tr>'
    return r, dem


JS = r'''(function(){
var D=__DL__,VL=__VL__,MAT=__MAT__,B=document.getElementById('tv-goc'),R,K,W=800,H=450,C={};
function bao(x){document.getElementById('tv-bao').textContent=x}
function nap(f){if(window.THREE)return f();var s=document.createElement('script');s.src='https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js';s.onload=f;s.onerror=function(){bao('Chưa tải được three.js. Mở trang khi có mạng.')};document.head.appendChild(s)}
function mau(h){return new THREE.MeshLambertMaterial({color:parseInt(h,16)})}
function hop(w,h,d,m){return new THREE.Mesh(new THREE.BoxGeometry(w,h,d),m)}
function dung(c){var S=new THREE.Scene();S.background=new THREE.Color(0x141c22);S.add(new THREE.HemisphereLight(0xffffff,0x55606a,.75));var den=new THREE.DirectionalLight(0xfff3dd,.85);den.position.set(8,18,14);S.add(den);
c.hop.forEach(function(b){var m=hop(b[1]-b[0],b[3]-b[2],b[5]-b[4],mau(b[6]));m.position.set((b[0]+b[1])/2,(b[2]+b[3])/2,(b[4]+b[5])/2);S.add(m)});
c.tinh.forEach(function(m){var G;if(m.ma==='_gia'){G=new THREE.Group();var a=new THREE.Mesh(new THREE.CylinderGeometry(.05,.05,m.cao,10),mau('e0a030'));a.position.y=m.cao/2;G.add(a);a=new THREE.Mesh(new THREE.CylinderGeometry(.45,.5,.08,20),mau('e0a030'));a.position.y=.04;G.add(a)}else G=K.dung(m.ma,m.tt||undefined,m.o||undefined);G.position.set(m.p[0],m.p[1],m.p[2]);if(m.rz)G.rotation.z=m.rz;S.add(G)});
c.P=c.vai.map(function(v){return NGUOI_3D(THREE,S,v,MAT)});c.Q=c.dong.map(function(d){var G=K.dung(d.ma,d.tt||undefined,d.o||undefined);S.add(G);return G});
c.S=S;c.cam=new THREE.PerspectiveCamera(32,W/H,.1,400);c.t=c.t0;dat(c,'rong')}
function dat(c,k){var a=c.cam_[k];c.tam=new THREE.Vector3(a[3],a[4],a[5]);var d=new THREE.Vector3(a[0]-a[3],a[1]-a[4],a[2]-a[5]);c.xa=d.length();c.gx=Math.atan2(d.x,d.z);c.gz=Math.asin(d.y/c.xa)}
var q0,q1;
function khung(c,t){var u=Math.max(0,Math.min(c.vai[0].f.length-1.0001,(t-c.t0)*c.fps)),i=Math.floor(u),a=u-i;
c.vai.forEach(function(v,k){var f=v.f[i],g=v.f[i+1];doi_mat(c.P[k],v.mat[i]);c.P[k].forEach(function(G,j){var o=j*7;G.position.set(f[o]+(g[o]-f[o])*a,f[o+1]+(g[o+1]-f[o+1])*a,f[o+2]+(g[o+2]-f[o+2])*a);q0.set(f[o+3],f[o+4],f[o+5],f[o+6]);q1.set(g[o+3],g[o+4],g[o+5],g[o+6]);G.quaternion.copy(q0).slerp(q1,a)})});
c.dong.forEach(function(d,k){var f=d.f[i],g=d.f[i+1],G=c.Q[k];if(!f){G.visible=false;return}if(!g)g=f;G.visible=true;G.position.set(f[0]+(g[0]-f[0])*a,f[1]+(g[1]-f[1])*a,f[2]+(g[2]-f[2])*a);q0.set(f[3],f[4],f[5],f[6]);q1.set(g[3],g[4],g[5],g[6]);G.quaternion.copy(q0).slerp(q1,a);G.scale.setScalar(f[7])})}
function ve(c,cv){khung(c,c.t);var k=Math.cos(c.gz);c.cam.position.set(c.tam.x+c.xa*k*Math.sin(c.gx),c.tam.y+c.xa*Math.sin(c.gz),c.tam.z+c.xa*k*Math.cos(c.gx));c.cam.lookAt(c.tam);R.render(c.S,c.cam);if(cv)cv.getContext('2d').drawImage(R.domElement,0,0,cv.width,cv.height)}
function chu(c,t){var w='';c.chu.forEach(function(x){if(x[0]<=t+.001)w=x[1]});return w}
function so(x){return x.toFixed(2).replace('.',',')}
nap(function(){if(!window.DAO_CU_3D)return bao('Thiếu mã đạo cụ 3D.');try{R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true})}catch(e){return bao('Máy này không bật được WebGL.')}
R.outputEncoding=THREE.LinearEncoding;R.setSize(W,H,false);K=DAO_CU_3D(THREE,VL);q0=new THREE.Quaternion();q1=new THREE.Quaternion();D.forEach(function(c){c.cam_=c.cam;C[c.n]=c});
var m=/luoi=(\d+)/.exec(location.hash);
if(m){var c=C[m[1]];dung(c);var cv=document.createElement('canvas');cv.width=800;cv.height=2*(225+26);var g=cv.getContext('2d');g.fillStyle='#10171c';g.fillRect(0,0,800,cv.height);var o=document.createElement('canvas');o.width=W;o.height=H;function lv(){c.luoi.forEach(function(l,i){c.t=l[0];dat(c,l[1]);ve(c,o);var x=(i%2)*400,y=Math.floor(i/2)*251;g.drawImage(o,x,y,400,225);g.fillStyle='#e6edf2';g.font='13px Segoe UI,sans-serif';g.fillText('Câu '+c.n+' · '+so(l[0])+' s · '+l[2],x+6,y+243,388)})}lv();cho_mat().then(function(){lv();document.body.innerHTML='';document.body.style.cssText='margin:0;background:#10171c';document.body.appendChild(cv);document.title='xong'});return}
B.querySelectorAll('.tv-cau').forEach(function(E){var c=Object.assign({},C[E.dataset.n]),k=c.am||1,cv=E.querySelector('canvas'),th=E.querySelector('input'),nut=E.querySelector('.tv-phat'),gio=E.querySelector('.tv-gio'),chay=false,truoc=0,da=false,au=new Audio('giong/c'+('0'+c.n).slice(-2)+'.mp3');au.preload='none';function tieng(){try{au.currentTime=Math.max(0,(c.t-c.t0)*k);var p=au.play();if(p&&p.catch)p.catch(function(){})}catch(e){}}
function hien(){if(!da){dung(c);da=true}ve(c,cv);th.value=c.t;gio.textContent=so(c.t)+' s · chữ “'+chu(c,c.t)+'”'}
function vong(n){if(!chay)return;c.t+=Math.min(.1,(n-truoc)/1000)/k;truoc=n;if(c.t>=c.t1-.01){c.t=c.t1-.01;chay=false;nut.textContent='▶ Phát'}hien();if(chay)requestAnimationFrame(vong)}
th.min=c.t0;th.max=c.t1-.01;th.step=.01;th.value=c.t0;th.oninput=function(){if(!da)hien();c.t=+th.value;hien();if(chay)tieng()};
E.dung=function(){chay=false;nut.textContent='▶ Phát';au.pause()};nut.onclick=function(){if(!da)hien();chay=!chay;nut.textContent=chay?'⏸ Dừng':'▶ Phát';if(chay){if(c.t>=c.t1-.02)c.t=c.t0;tieng();truoc=performance.now();requestAnimationFrame(vong)}else au.pause()};
E.querySelectorAll('.tv-may').forEach(function(b){b.onclick=function(){if(!da)hien();dat(c,b.dataset.k);hien()}});
E.querySelectorAll('.tv-moc').forEach(function(b){b.onclick=function(){if(!da)hien();c.t=+b.dataset.t;dat(c,b.dataset.k);hien();if(chay)tieng()}});
var p;cv.onpointerdown=function(e){p=[e.clientX,e.clientY];cv.setPointerCapture(e.pointerId)};cv.onpointermove=function(e){if(!p||!da)return;c.gx-=(e.clientX-p[0])*.01;c.gz=Math.max(.02,Math.min(1.4,c.gz+(e.clientY-p[1])*.008));p=[e.clientX,e.clientY];hien()};cv.onpointerup=cv.onpointercancel=function(){p=null};
new IntersectionObserver(function(L,io){if(L[0].isIntersecting){hien();io.disconnect()}}).observe(cv)});
bao('Người R6 dạng khối, dáng lấy từ máy động tác. Kéo trên hình để xoay máy.');
var T=B.querySelectorAll('.tv-tab'),P=B.querySelectorAll('.tv-pan');T.forEach(function(b){b.onclick=function(){B.querySelectorAll('.tv-cau').forEach(function(E){if(E.dung)E.dung()});T.forEach(function(x){x.setAttribute('aria-selected',x===b?'true':'false')});P.forEach(function(p){p.hidden=p.id!=='tv-p-'+b.dataset.p})}})})})();'''
CSS = '''.tv{color:#e6edf2}.tv .tv-cau{background:#10171c;border:1px solid #2c3b45;border-radius:8px;padding:12px;margin:14px 0}.tv canvas{width:100%;max-width:800px;height:auto;display:block;background:#141c22;border-radius:6px;touch-action:none;cursor:grab}.tv .tv-dk{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin:8px 0}.tv .tv-dk button{font:inherit;background:#1d2a33;color:#e6edf2;border:1px solid #3a4b57;border-radius:5px;padding:6px 12px;min-height:38px;cursor:pointer}.tv .tv-dk input{flex:1;min-width:180px}.tv table{border-collapse:collapse;width:100%}.tv td,.tv th{vertical-align:top;text-align:left;padding:6px 8px;border-bottom:1px solid #2c3b45;overflow-wrap:anywhere}.tv .cuon{overflow-x:auto}.tv .cuon table{min-width:640px}.tv b.l,.tv li.l{color:#ff8f8f}.tv b.d{color:#7bd88f}.tv li.d{color:#a9bac6}.tv summary{cursor:pointer}.tv .tv-loi{font-size:1.05rem;margin:0 0 6px}.tv .tv-nho{color:#a9bac6;font-size:.9rem}.tv .tv-tabs{display:flex;gap:6px;margin:12px 0 0;border-bottom:1px solid #2c3b45}.tv .tv-tab{font:inherit;background:#141c22;color:#a9bac6;border:1px solid #2c3b45;border-bottom:0;border-radius:6px 6px 0 0;padding:8px 14px;min-height:40px;cursor:pointer}.tv .tv-tab[aria-selected=true]{background:#1d2a33;color:#e6edf2;border-color:#3a4b57}.tv .tv-pan[hidden]{display:none}.tv .tv-kho h4{margin:12px 0 4px}.tv .tv-kho img{width:100%;max-width:800px;height:auto;border-radius:6px;display:block}'''


def giong_dope():
    """{câu: (đầu, cuối)} giây trong dope_sheet.json (shot đầu .start .. shot cuối .end); tiếng cNN.mp3 bắt đầu ở đầu câu. Không có dope thì rỗng."""
    f = O / 'dope_sheet.json'
    if not f.exists(): return {}
    st = {}
    for x in sorted(json.loads(f.read_text(encoding='utf8'))['shot'], key=lambda x: x['shot']): st.setdefault(x['cau'], [x['start'], x['end']])[1] = x['end']
    return {c: tuple(v) for c, v in st.items()}


def cham_anh():
    """{câu: [(khung, ĐẠT|LỖI, mức, lý do)]} từ thu_vai_anh/cham_anh_cau_kho.md (bảng chấm ảnh); không có file thì rỗng."""
    f = O / 'thu_vai_anh/cham_anh_cau_kho.md'; r = {}
    if f.exists():
        for m in re.finditer(r'^\|\s*(\d+)\s*\|\s*([^|]*?)\s*\|\s*(ĐẠT|LỖI)\s*\|\s*([^|]*?)\s*\|\s*(.*?)\s*\|\s*$', f.read_text(encoding='utf8'), re.M): r.setdefault(int(m[1]), []).append((m[2], m[3], m[4], m[5]))
    return r


def nhan_may(c, DL):
    """dòng nhãn máy quay của câu c trên trang thử vai: chỉ hiện khi dùng máy thử vai (chưa có layout.json)."""
    n = next(d for d in DL if d['n'] == c).get('may_nhan')
    return f'<p class="tv-nho"><b>Máy quay: {e(n)}.</b></p>' if n else ''


def main():
    for c in CAU: soat_chung(c); soat_kho(c)
    if LT: LT.soat_rieng(globals())
    import mien as _MI
    for cn in _MI.chi_hop_le(_dl('chap_nhan_thu_vai', []), TAP, 'chap_nhan_thu_vai'):   # tap.json: lỗi đã chấp nhận (cau, vai, muc, ly_do) -> hạ thành đạt, ghi rõ CHẤP NHẬN
        L = KQ.get(cn['cau'], {}).get(cn['vai'], [])
        for i, (ok, m, l) in enumerate(L):
            if not ok and m == cn['muc']: L[i] = (True, m, f"CHẤP NHẬN ({cn.get('ngay', '')}): {l} — {cn.get('ly_do', '')}")
    import chup_3d as _C3; _nd = _C3.nuong_nhieu({c: None for c in CAU}, thu_vai=True); DL = [_nd[c] for c in CAU]; tong = {}   # HD-009: nướng song song theo câu (≈ 4 lần nhanh hơn); tuần tự khi ≤ 3 câu
    gd = giong_dope()
    for d in DL: d['am'] = round((gd[d['n']][1] - gd[d['n']][0]) / max(d['t1'] - d['t0'], 1e-3), 4) if d['n'] in gd else 1   # giây tiếng chạy trong 1 giây giờ thử vai (tiếng cNN.mp3 bắt đầu ở đầu câu trong dope)
    cham = cham_anh()
    def the_cau(c, kho=False):
        b, dem = bang(c); tong.setdefault(c, dem); cq = canh_cua(c)
        moc = ''.join(f'<button class="tv-moc" data-t="{t}" data-k="{k}">{so(t)} s</button>' for t, k, _ in next(d for d in DL if d['n'] == c)['luoi'])
        them = ''
        if kho:
            do = ''.join(f'<li class="{"d" if ok else "l"}">{e(VI[v])} · {"đạt" if ok else "LỖI"} · {e(l)}</li>' for v in vais(c) for ok, m, l in KQ[c][v] if m == 'R6 khó')
            them += f'<h4>Số đo kỹ (đo cả thể tích khối R6, chạm cố ý)</h4><ul>{do or "<li>không có phép đo kỹ</li>"}</ul>'
            if (O / f'thu_vai_anh/cau_{c}.png').exists(): them += f'<h4>Ảnh chụp lưới</h4><img src="thu_vai_anh/cau_{c}.png" alt="Lưới ảnh thử vai câu {c}" loading="lazy">'
            if cham.get(c): them += '<h4>Chấm ảnh</h4><div class="cuon"><table><thead><tr><th>Khung</th><th>Kết quả</th><th>Mức</th><th>Lý do</th></tr></thead><tbody>' + ''.join(f'<tr><td>{e(f)}</td><td><b class="{"d" if k == "ĐẠT" else "l"}">{e(k)}</b></td><td>{e(m)}</td><td>{e(l)}</td></tr>' for f, k, m, l in cham[c]) + '</tbody></table></div>'
        return f'''<section class="tv-cau{" tv-kho" if kho else ""}" data-n="{c}"><h3>Câu {c} · {e(cq["ten"])} · {dem[0]} ĐẠT, {dem[1]} LỖI</h3><p class="tv-loi">“{e(LOI[c])}”</p>{nhan_may(c, DL)}<canvas width="800" height="450" aria-label="Thử vai câu {c}"></canvas>
<div class="tv-dk"><button class="tv-phat">▶ Phát</button><input type="range" aria-label="Thanh giờ câu {c}"><span class="tv-gio"></span></div><div class="tv-dk"><button class="tv-may" data-k="rong">Máy rộng</button><button class="tv-may" data-k="gan">Máy gần</button><span class="tv-nho">Nhịp chính:</span>{moc}</div>
<div class="cuon"><table><thead><tr><th>Vai</th><th>Động tác</th><th>Mặt (mã)</th><th>Máy soát</th></tr></thead><tbody>{b}</tbody></table></div>{them}</section>'''
    than = ''.join(the_cau(c) for c in CAU)
    kho = [c for c in CAU if c in CAU_KHO]
    VL = {**VL_MAC_DINH, **{k: {a: b for a, b in v.items() if a != 'ta'} for k, v in json.loads((O / 'dao_cu/vat_lieu.json').read_text(encoding='utf8')).items()}}   # đồ cầm tay có sẵn của do_vat: tập không khai thì dùng mặc định
    js = JS.replace('__DL__', json.dumps(DL, ensure_ascii=False, separators=(',', ':'))).replace('__VL__', json.dumps(VL, ensure_ascii=False, separators=(',', ':'))).replace('__MAT__', json.dumps(bang_mat(DL), separators=(',', ':')))
    dau = f'''<p><b>Máy tự soát, chưa ai duyệt.</b> {len(CAU)} câu có vai chạy trên người R6 dạng khối. Tổng: {sum(d[0] for d in tong.values())} vai ĐẠT, {sum(d[1] for d in tong.values())} vai LỖI. Lỗi là lỗi của bản Phân vai, trả về Phân vai sửa; thẻ này không tự sửa.</p>
<p class="tv-nho">Đo được: chỗ đứng, hướng thân (theo mốc), động tác, mắt nhìn đích, tay chạm đích, tay lún thân, hai vai lồng nhau, đồ ở tay nào, bước đi. CHƯA ĐO: nét mặt (chỉ ghi mã), ngón tay, chữ tả tay không có trong động tác, tóc, áo, ánh sáng, máy quay thật. {J.get('TU_CHON', '')}</p><p id="tv-bao" role="status" class="tv-nho"></p>
<div class="tv-tabs" role="tablist"><button class="tv-tab" role="tab" data-p="all" aria-selected="true">Tất cả câu ({len(CAU)})</button>{f'<button class="tv-tab" role="tab" data-p="kho" aria-selected="false">{len(kho)} câu khó</button>' if kho else ''}</div>
<div class="tv-pan" id="tv-p-all" role="tabpanel">{than}</div>'''
    if kho:
        dau += f'<div class="tv-pan" id="tv-p-kho" role="tabpanel" hidden><p class="tv-nho">Câu khó: {", ".join(map(str, kho))}. Đo kỹ thêm: lồng theo thể tích khối, chạm cố ý; kèm ảnh lưới và chấm ảnh.</p>{"".join(the_cau(c, True) for c in kho)}</div>'
    manh = f'<style>{CSS}</style><div class="tv" id="tv-goc">{dau}</div><script>{next(d / "dao_cu_3d.js" for d in (O, O / "nguon", _MA) if (d / "dao_cu_3d.js").exists()).read_text(encoding="utf8")}</script><script>{js_nguoi()}</script><script>{js}</script>'
    (O / 'the').mkdir(exist_ok=True); (O / 'the/thu-vai.html').write_text(manh, encoding='utf8', newline='\n')
    A_ = O / 'thu_vai_anh'; A_.mkdir(exist_ok=True)
    (A_ / '_xem.html').write_text(f'<!doctype html><html lang="vi"><meta charset="utf-8"><title>Thử vai</title><body style="margin:0;background:#0c1216;font-family:Segoe UI,sans-serif">{manh}</body></html>', encoding='utf8', newline='\n')
    (A_ / 'ket_qua.json').write_text(json.dumps({str(c): {v: [dict(dat=ok, muc=m, ly_do=l) for ok, m, l in L] for v, L in KQ[c].items()} for c in CAU}, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    for c in CAU:
        print(f'Câu {c}: {tong[c][0]} ĐẠT, {tong[c][1]} LỖI')
        for v in vais(c):
            for ok, m, l in KQ[c][v]:
                if not ok: print(f'  LỖI {VI[v]} · {m}: {l}')
    print(f'the/thu-vai.html {len(manh) // 1024} KB')


if __name__ == '__main__':
    main()
    if _BN_GHI is not None:   # HD-013: ghi băm nguồn (tệp đọc, trừ tệp chính lần chạy này ghi + mô-đun mã đã nạp) cho lần sau
        import time as _tm
        _bi.open = _mo_goc; _io.open = _mo_goc
        _gc = str(_GOC.resolve()).lower(); _mo = {str(_pl.Path(m.__file__).resolve()) for m in list(sys.modules.values()) if getattr(m, '__file__', None) and m.__file__.endswith('.py') and str(_pl.Path(m.__file__).resolve()).lower().startswith(_gc)}
        _tep = sorted((_BN_GHI['doc'] | _mo) - _BN_GHI['ghi']); _kq = json.loads((O / 'thu_vai_anh/ket_qua.json').read_text(encoding='utf8')); _loi = sum(1 for v in _kq.values() for L in v.values() for x in L if not x['dat'])
        (O / 'thu_vai_anh/.bam_nguon.json').write_text(json.dumps(dict(lan=_tm.strftime('%Y-%m-%dT%H:%M:%S'), bam=_bn_bam(_tep), tep=_tep, tom_tat=f'{len(_kq)} câu, {_loi} LỖI'), ensure_ascii=False), encoding='utf8')

