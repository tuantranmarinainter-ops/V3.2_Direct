"""Máy quay NHÁP cho từng shot, tính từ dòng S ở Phân vai (cỡ, chủ thể, góc, cao) và chỗ đứng ở canh.json.
Chưa biết dáng thật: máy chốt làm sau Thử vai. phan_vai_the.py gọi; file này không ghi gì.
python -I -X utf8 -B may_nhap.py   chạy đối chứng."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu as _dl   # code chung: dữ liệu ở thư mục tập TAP
import json, math, re
XA = dict(dac_ta=3.4, can=4.7, trung=6.5, toan=9.0, rong=10); FOV = 40   # XA: khoảng cách gốc cho VẬT / nhóm; chủ thể người tính theo cỡ đầu (DAU_DICH)
FOV_CO = dict(dac_ta=20, can=30, trung=45, toan=45, rong=65)   # khung dọc 9:16, góc dọc theo lens kit V4.2 SM-023; ngang = dọc x 9/16
DAU_CAO = 1.2                               # đầu R6 nhìn thấy cao 1,2 stud
DAU_DICH = dict(can=.24, trung=.14, toan=.08)   # cỡ đầu đích / chiều cao khung dọc: giữa dải SM-154 (cận 18–30%, trung 10–18%); toàn ~8%
NGUOI_XA_NHAT = 5.0                         # người là chủ thể: máy cách đầu >= 5 stud (V3.2 "không siêu cận")
_H = json.loads((TAP / 'nguon/ho_so.json').read_text(encoding='utf8')) if (TAP / 'nguon/ho_so.json').exists() else []
CAO = {v['ma']: 3.6 for v in (_H['vai'] if isinstance(_H, dict) else _H) if (v.get('dang') or [''])[0] == 'tre_em'} | _dl('may_nhap', {}).get('CAO', {})   # vai dáng trẻ em cao 3,6 stud; khoá CAO trong tap_may_nhap.json đè nếu có


TRONG_TOI_DA = .30                          # khung 9:16 cỡ rộng: phần trên hoặc dưới khung không có khối nào quá 30% chiều cao khung là NẶNG (M14, luat_may)
TRONG_MUC_TIEU = .28                        # máy nháp cỡ rộng nhắm tổng trống trên + dưới <= 28% (lấp >= 72% cao khung)


def _tru(a, b): return [a[i] - b[i] for i in range(3)]
def _don(a): n = math.sqrt(sum(x * x for x in a)) or 1e-9; return [x / n for x in a]


def khung_trong(p, t, fov, hop, nguoi=()):
    """phần chiều cao khung dọc 9:16 (fov là góc dọc) KHÔNG có khối nào: -> (tren, duoi) trong 0..1 (1 = trống hết).
    hop = [(x0,x1,y0,y1,z0,z1)] khối bối cảnh (không tính nền: đất không phải nội dung), nguoi = [(x, z, y_chan, y_dinh)] người (hộp 1x1 stud).
    Chiếu 8 đỉnh + 12 cạnh (cắt ở mặt phẳng gần) vào khung; khối chỉ tính khi bề ngang chạm khung (|x| <= 1). Hợp các đoạn dọc [y thấp, y cao] bị cắt vào [-1, 1]."""
    f = _don(_tru(t, p)); r = _don([-f[2], 0., f[0]]); u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]
    tv = math.tan(math.radians(float(fov) / 2)); gan = .05
    def coord(P): d = _tru(P, p); return sum(a * b for a, b in zip(d, f)), sum(a * b for a, b in zip(d, r)), sum(a * b for a, b in zip(d, u))
    KE = [(0, 1), (2, 3), (4, 5), (6, 7), (0, 2), (1, 3), (4, 6), (5, 7), (0, 4), (1, 5), (2, 6), (3, 7)]
    cao, thap, co = -9., 9., False; ds = []
    boxes = [tuple(b) for b in hop] + [(x - .5, x + .5, yc, yd, z - .5, z + .5) for x, z, yc, yd in nguoi]
    for b in boxes:
        V = [coord((b[a], b[2 + c], b[4 + e])) for a in (0, 1) for c in (0, 1) for e in (0, 1)]; Q = []
        for i, j in KE:
            A, B = V[i], V[j]
            if A[0] < gan and B[0] < gan: continue
            if A[0] < gan: A = tuple(A[k] + (B[k] - A[k]) * (gan - A[0]) / (B[0] - A[0]) for k in range(3))
            if B[0] < gan: B = tuple(B[k] + (A[k] - B[k]) * (gan - B[0]) / (A[0] - B[0]) for k in range(3))
            Q += [A, B]
        if not Q: continue
        xs = [q[1] / (q[0] * tv * 9 / 16) for q in Q]; ys = [q[2] / (q[0] * tv) for q in Q]
        if max(xs) < -1 or min(xs) > 1 or max(ys) < -1 or min(ys) > 1: continue
        ds.append((max(-1., min(ys)), min(1., max(ys))))
    if not ds: return 1., 1.
    return max(0., (1 - max(d[1] for d in ds)) / 2), max(0., (min(d[0] for d in ds) + 1) / 2)


def _trong_khung(p, t, fov, P):
    """điểm P (chủ thể) nằm trong khung 9:16 của máy p→t (|x| <= .9, |y| <= .95)."""
    f = _don(_tru(t, p)); r = _don([-f[2], 0., f[0]]); u = [r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0]]; d = _tru(P, p)
    z = sum(a * b for a, b in zip(d, f)); tv = math.tan(math.radians(float(fov) / 2))
    return z > .05 and abs(sum(a * b for a, b in zip(d, r)) / (z * tv * 9 / 16)) <= .9 and abs(sum(a * b for a, b in zip(d, u)) / (z * tv)) <= .95


def noi_dung_rong(c, cau, s, o, ct, t=None):
    """(hop, nguoi) tính độ trống khung: khối bối cảnh không phải nền + khối chủ thể vật (kể cả nền) + mọi người trong cảnh."""
    bo = {q[4] for q in ct if q[4]}; hop = [tuple(b[2:8]) for b in c['khoi'] if b[1] != 'nen' or b[0] in bo]; ng = []
    for v in cau['vai']:
        try: x, z, _ = o(v, s['t0'] + .01 if t is None else t)
        except Exception: continue
        h = CAO.get(v['ma'], 5); ng.append((x, z, 0., h))
    return hop, ng


def lap_khung_rong(c, cau, s, o, ct, tx, ty0, tz, g, fv, cao_cao=False):
    """cỡ rộng cho khung dọc: chọn (d, y máy, y ngắm) sao cho chủ thể trong khung và tổng trống trên + dưới <= TRONG_MUC_TIEU (lấp >= 70% cao khung); không đạt thì lấy trống ít nhất. -> (d, cy, ty, (tren, duoi))."""
    hop, ng = noi_dung_rong(c, cau, s, o, ct); sin_g, cos_g = math.sin(g), math.cos(g); tot = None
    ks = (.35, .5, .7, .9) if cao_cao else (0., .1, .2, .35, .5, .7)
    for i in range(46):
        d = 5. * 1.07 ** i
        for dy in (-8, -5, -3, -1.5, 0, 1.5, 3, 5, 8):
            ty = ty0 + dy
            for k in ks:
                cx, cz, cy = tx + d * sin_g, tz + d * cos_g, ty + d * k; tr, du = khung_trong((cx, cy, cz), (tx, ty, tz), fv, hop, ng)
                q = tr + du; ok = q <= TRONG_MUC_TIEU and max(tr, du) <= TRONG_TOI_DA
                if not _trong_khung((cx, cy, cz), (tx, ty, tz), fv, (tx, ty0, tz)): continue
                bi = (not ok, q if not ok else -d, q)
                if tot is None or bi < tot[0]: tot = (bi, d, cy, ty, (tr, du))
    return tot[1], tot[2], tot[3], tot[4]


def chu_the(c, cau, s, o, NHOM):
    """-> [(tên, x, y đỉnh, z, mã khối hoặc None)] của các chủ thể trong shot s."""
    ra = []
    for p in s['chu'].split('+'):
        if p.startswith('vat:'):
            k = next((b for b in c['khoi'] if b[0] == p[4:] or re.sub(r'_[VDCGS]$', '', b[0]) == p[4:]), None)
            if k: ra.append((p, (k[2] + k[3]) / 2, (k[4] + k[5]) / 2 + .5, (k[6] + k[7]) / 2, k[0]))   # vật: ngắm giữa khối
        elif p in NHOM:
            m = [c['mark'][g[0]] for g in NHOM[p] if g[0] in c['mark']]
            if m: ra.append((p, sum(q[0] for q in m) / len(m), 5, sum(q[1] for q in m) / len(m), None))
        else:
            v = next((v for v in cau['vai'] if v['ma'] == p), None)
            if v: x, z, _ = o(v, s['t0'] + .01); ra.append((p, x, CAO.get(p, 5), z, None))
    return ra


def khoang_dau(co, fov):
    """khoảng cách máy→đầu để đầu chiếm DAU_DICH[co] chiều cao khung dọc ở FOV fov: khung = 1,2/tỉ_lệ, d = khung / (2 tan(fov/2))."""
    return DAU_CAO / DAU_DICH[co] / (2 * math.tan(math.radians(fov / 2)))


def tam_dich(co, dau):
    """điểm ngắm của chủ thể người (trung bình đầu - độ hạ theo cỡ). MỘT cách ngắm cho phát thử (phat_thu) và luật máy M5 (luat_may)."""
    n = len(dau); return tuple(sum(q[i] for q in dau) / n - ((0, {'dac_ta': .1, 'can': .7, 'trung': 1.6}.get(co, 1.2), 0)[i]) for i in range(3))


def tam_vat(b):
    """điểm ngắm của khối vật b = [tên, loại, x0, x1, y0, y1, z0, z1, ...] (cùng hệ toạ độ với b)."""
    return ((b[2] + b[3]) / 2, (b[4] + b[5]) / 2 if b[5] - b[4] < 6 else b[4] + 4.5, (b[6] + b[7]) / 2)


def che_chung(A, B, hop, dau_khac, ban_kinh=.75):
    """MỘT hàm đo che cho phát thử và luật máy M5 (SM-030). A máy, B điểm ngắm, hop = [(x0,x1,y0,y1,z0,z1)] khối cứng (cùng hệ toạ độ),
    dau_khac = [(tên, (x,y,z) đầu)] người KHÔNG thuộc chủ thể. Bỏ khối nền (đỉnh <= 0,05) và khối chứa B. -> ['khối cảnh'] nếu có khối chắn, ngược lại danh sách tên người chắn.
    Người chắn: đầu hoặc điểm thấp hơn đầu 1,6 stud nằm cách tia < ban_kinh (mặc định 0,75) stud, trong khoảng (0,5 .. L-0,6) dọc tia."""
    for b in hop:
        if b[3] <= .05 or all(b[2 * i] - .05 < B[i] < b[2 * i + 1] + .05 for i in range(3)): continue
        if cat(A, B, b): return ['khối cảnh']
    ra = []; u = [B[i] - A[i] for i in range(3)]; L = math.sqrt(sum(x * x for x in u)) or 1e-9; u = [x / L for x in u]
    for ten, p in dau_khac:
        for q in (p, (p[0], p[1] - 1.6, p[2])):
            w = [q[i] - A[i] for i in range(3)]; sv = sum(a * b for a, b in zip(w, u))
            if .5 < sv < L - .6 and math.dist([A[i] + u[i] * sv for i in range(3)], q) < ban_kinh: ra.append(ten); break
    return ra


def cat(a, b, hop):
    """đoạn a→b có xuyên hộp (x0,x1,y0,y1,z0,z1) không; bỏ đoạn sát chủ thể."""
    t0, t1 = 0, 1
    for i in range(3):
        d = b[i] - a[i]; lo, hi = hop[2 * i], hop[2 * i + 1]
        if abs(d) < 1e-9:
            if not lo <= a[i] <= hi: return False
            continue
        u, w = (lo - a[i]) / d, (hi - a[i]) / d; t0, t1 = max(t0, min(u, w)), min(t1, max(u, w))
    return t0 < t1 - 1e-6 and t0 < .93


def che(c, cau, s, o, NHOM, ten_khoi, A, B, ct, t=None):
    """ống trống (V4.2 SM-030): -> ['bị che: tên', ...] các khối cứng / người khác nằm giữa máy A và điểm ngắm B (khối và người của chủ thể ct không tính).
    t = giờ đo vị trí người (mặc định đầu shot + 0,01 s)."""
    L = []; bo = {q[4] for q in ct}; ten = {q[0] for q in ct}
    for b in c['khoi']:
        if b[1] != 'nen' and b[0] not in bo and cat(A, B, (b[2], b[3], b[4], b[5], b[6], b[7])): L.append('bị che: ' + ten_khoi(b[0]))
    for v in cau['vai']:
        if v['ma'] in ten or v['ma'] in NHOM: continue
        x, z, _ = o(v, s['t0'] + .01 if t is None else t)
        if cat(A, B, (x - .5, x + .5, 0, CAO.get(v['ma'], 5), z - .5, z + .5)): L.append('bị che: ' + v['ma'])
    return list(dict.fromkeys(L))


def may(c, cau, s, o, NHOM, ten_khoi=str, ep=None, tranh=False, nhap=True):
    """-> dict máy nháp của shot s; loi: danh sách chữ. ep=(x,y,z) ép vị trí máy (đối chứng).
    tranh=True (storyboard): bị che thì thử xoay góc ±15..75° rồi lấy góc sạch đầu tiên.
    nhap=False (đã có layout.json, storyboard.dung ghi đè máy bằng layout): bỏ dò khung rộng lap_khung_rong (46×9×6 khung, ~96% giờ dope),
    chỉ giữ chủ thể / kiểu chạy; xa, ly_may của cỡ rộng là giá trị giữ chỗ không ai đọc (HĐ7 07/12, giai đoạn 1 việc 1.1)."""
    k = may(c, cau, s, o, NHOM, ten_khoi, ep, nhap=nhap) if tranh else None
    if k and not ep and any(x.startswith('bị che') for x in k['loi']):
        for dg in (15, -15, 30, -30, 45, -45, 60, -60, 75, -75):
            m = may(c, cau, dict(s, goc=float(s['goc']) + dg), o, NHOM, ten_khoi, nhap=nhap)
            if 'x' in m and not any(x.startswith('bị che') or 'trục' in x for x in m['loi']): m['ly'] = (m['ly'] + '; ' if m['ly'] else '') + f'máy xoay {dg:+d}° để tránh vật che'; m['goc'] = s['goc']; return m
    if k: return k
    ct = chu_the(c, cau, s, o, NHOM)
    if not ct: return dict(loi=['không tìm thấy chủ thể ' + s['chu']], ct=[], co=s['co'])
    tx, tz = sum(q[1] for q in ct) / len(ct), sum(q[3] for q in ct) / len(ct); h = max(q[2] for q in ct)
    ty = ct[0][2] - .5 if all(q[4] for q in ct) else h * dict(can=.85, dac_ta=.65).get(s['co'], .6)
    g = math.radians(float(s['goc'])); co = s['co']; la_nguoi = any(not q[4] for q in ct) and not any(p.startswith('vat:') for p in s['chu'].split('+'))
    nhom = any(q[0] in NHOM for q in ct); lech = max(math.hypot(q[1] - tx, q[3] - tz) for q in ct); ly_may = ''
    fv = FOV_CO.get(co, FOV)
    if la_nguoi and co in DAU_DICH and not nhom:   # chủ thể người: cỡ đầu đích -> khoảng cách theo FOV kit (V4.2 SM-154, SM-023)
        def can(fv_): return max(khoang_dau(co, fv_), (2 * lech + 1.4) / (2 * math.tan(math.radians(fv_ / 2)) * 9 / 16) / .85 if len(ct) > 1 else 0, NGUOI_XA_NHAT)   # nhiều người: vừa bề ngang hẹp 9:16 (SM-144)
        d = can(fv)
        if co == 'toan':   # toàn: FOV 45; bề ngang nhóm không chứa nổi (đầu < 6,4%) thì lên FOV 65
            if d > khoang_dau(co, fv) * 1.25: fv = 65; d = can(65); ly_may = 'toàn FOV 65 vì bề ngang nhóm vượt khung FOV 45'
            else: ly_may = 'toàn FOV 45 đủ chứa'
    else: d = XA[co] + 1.5 * lech   # vật, nhóm đông, đặc tả, rộng
    th = math.tan(math.radians(fv / 2)) * 9 / 16   # nửa góc ngang của khung dọc 9:16
    if len(ct) > 1: d = max(d, (2 * lech + 1.4) / (2 * th) / .85)   # nhiều người: vừa bề ngang hẹp (SM-144)
    hv = [b for b in c['khoi'] if b[0] in {q[4] for q in ct if q[4]}]
    if hv and all(q[4] for q in ct) and co != 'rong':   # vật: lùi đủ xa để khối chiếm ~70% khung, không phủ kín (khung trắng); cỡ rộng đo theo độ trống khung (lap_khung_rong), không theo bề ngang (khối dài như phố làm máy lùi 100 stud, người chỉ còn dải mỏng)
        r = max(max(b[3] - b[2], b[5] - b[4], b[7] - b[6]) for b in hv) / 2; d = max(d, r / th / .7)
    cy_rong = None
    if co == 'rong' and 'khoi' in c and not nhap: cy_rong = ty + 2.; d = 12.; ly_may = 'rộng: bỏ dò khung (máy lấy từ layout)'
    elif co == 'rong' and 'khoi' in c:   # rộng (khung dọc 9:16): chủ thể + bối cảnh lấp >= 70% chiều cao khung (tổng trống trên + dưới <= 28%, chọn máy XA NHẤT còn đạt để thấy nhiều bối cảnh nhất), không lùi xa làm dải mỏng giữa khung
        d, cy_rong, ty, trong = lap_khung_rong(c, cau, s, o, ct, tx, ty, tz, g, fv, bool(float(s['cao']))); ly_may = f'rộng lấp khung: trống trên {trong[0]:.0%} dưới {trong[1]:.0%}'
    cx, cz, cy = tx + d * math.sin(g), tz + d * math.cos(g), (cy_rong if cy_rong is not None else ty + (d * .35 if float(s['cao']) else 0))
    fov = fv; L = []
    if ep: cx, cy, cz = ep
    elif cz <= c['phia_z'] + .5 and cz - tz > 1e-6:   # chủ thể ở sâu: lùi máy về sau vạch trục, bóp ống kính cho giữ nguyên khung (kiểu tele)
        k = (c['phia_z'] + .5 - tz) / (cz - tz); cx, cy, cz, d = tx + (cx - tx) * k, ty + (cy - ty) * k, c['phia_z'] + .5, d * k; fov = math.degrees(2 * math.atan(math.tan(math.radians(fv / 2)) / k))
        if fov < 8: L.append(f'ống kính quá hẹp {fov:.0f}°')
    if cz <= c['phia_z']: L.append('máy qua trục 180°')
    L += che(c, cau, s, o, NHOM, ten_khoi, (cx, cy, cz), (tx, ty, tz), ct)
    return dict(x=cx, y=cy, z=cz, tx=tx, ty=ty, tz=tz, xa=d, fov=fov, loi=list(dict.fromkeys(L)), ct=[q[0] for q in ct], co=s['co'], goc=s['goc'], cao=float(s['cao']), cd=s['cd'], ly=s.get('ly_do', ''), ly_may=ly_may)


def doi_chung():
    c = dict(phia_z=2.5, khoi=[['SAN', 'nen', -20, 20, -1, 0, -14, 30], ['NHA', 'cung', -2, 2, 0, 9, 4, 6]], mark={})
    cau = dict(vai=[dict(ma='TOI'), dict(ma='ME')]); o = lambda v, t: (0, 0, 0) if v['ma'] == 'TOI' else (0, 3, 0)
    s = dict(chu='TOI', co='can', goc=0, cao=0, cd='dung', t0=0)
    return [('nhà che', any('NHA' in x for x in may(c, cau, s, o, {}, ep=(0, 3, 10))['loi'])), ('người che', any('ME' in x for x in may(c, cau, s, o, {})['loi'])),
            ('qua trục', 'máy qua trục 180°' in may(c, cau, s, o, {}, ep=(3, 3, -6))['loi']), ('sạch thì im', not may(c, cau, dict(s, goc=40), o, {})['loi']), ('mất chủ thể', bool(may(c, cau, dict(s, chu='BAN'), o, {})['loi'])),
            ('cận cách đầu >= 5 stud, đầu ~24%', may(c, cau, s, o, {})['xa'] >= NGUOI_XA_NHAT and abs(khoang_dau('can', 30) - may(c, cau, s, o, {})['xa']) < .01), ('toàn có lý do FOV', may(c, cau, dict(s, co='toan'), o, {})['ly_may'].startswith('toàn FOV'))]


if __name__ == '__main__':
    r = doi_chung(); print('đối chứng máy nháp', sum(b for _, b in r), '/', len(r), [t for t, b in r if not b])
