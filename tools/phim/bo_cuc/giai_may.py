"""Giải lại máy cho shot có lỗi bố cục NẶNG (khâu 4.3, I.1.2.t v2 05/12). Giữ chỗ đứng (3.1), chỉ đổi máy p/t (fov giữ nguyên).
  python -I -X utf8 -B tools/phim/bo_cuc/giai_may.py --tap <tập> [--shot 52,62] [--ghi] [--dien-bo-cuc]
--dien-bo-cuc: điền ô bo_cuc còn trống (shot có người) theo mẫu câu ở b3/bo_cuc_cau.json, ô ghi tay giữ nguyên.
--ghi kiểm thật: chạy dung_may (shot có mẫu máy chạy thì dời goc lùi nửa quãng để mốc giữa = máy giải), chạy luat_may đầy đủ trước/sau;
  shot tổng NẶNG không giảm (kể cả lỗi mới M1/M6/M7/M10) thì thử ứng viên kế, vẫn không thì trả bản cũ. Không bao giờ làm tập xấu đi.
Không --shot: lấy các shot còn NẶNG của kiem_bo_cuc. Không --ghi: chỉ in đề xuất. --ghi: ghi vào <tập>/layout.json những shot mà máy mới ÍT NẶNG hơn máy cũ
  (may.goc = máy mới để dung_may.py dựng lại vận kính từ đó; shot không có ô mau_may thì bỏ keys/p1/t1 cũ, máy đứng yên).
Hai cách (hội đồng 05/12, Opus B thử trên tập Cây: 9/12 shot hết lỗi chỉ bằng máy):
  K1 Toric: máy trên mặt xuyến sao cho đầu hai chủ thể rơi đúng vị trí đích trong khung (Lino & Christie 2012), bỏ roll, chỉnh yaw/pitch.
  K2 khung nhóm: quét hướng/cao/cự ly quanh nhóm chủ thể, chấm điểm.
Vị trí đích: theo mẫu của shot (ô bo_cuc hoặc b3/bo_cuc_cau.json) nếu có, không thì bảng DICH (lệch tầng 9:16).
Điểm phạt: lỗi kiem_khung (NẶNG 100, VỪA 20) + máy quá thấp/cao, lọt vào người, chủ thể quay lưng, cỡ đầu lệch cỡ cảnh, đổi bên trục 180°, lệch đích, đổi hướng so với máy cũ.
Còn NẶNG sau khi giải: phải dời chỗ đứng ở 3.1 (theo cự ly của mẫu, goi_y_cho.py) rồi chạy lại. Thoát 1 khi còn shot NẶNG chưa giải được."""
import json, math, pathlib, sys
_DAY = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(_DAY), str(_DAY.parent)]
import bo_cuc as B
import kiem_bo_cuc as KB


class _MN:   # may_nhap nạp trễ: tap.py (được may_nhap nạp) rút --tap khỏi sys.argv, main() phải đọc --tap trước
    def __getattr__(self, ten):
        import may_nhap; return getattr(may_nhap, ten)


MN = _MN()

DICH = dict(can=((-.30, .42), (.30, .30)), dac_ta=((-.30, .42), (.30, .30)), trung=((-.34, .38), (.30, .30)), toan=((-.30, .20), (.25, .15)), rong=((-.25, .10), (.2, .05)))
GAN_XA = dict(can=((-.15, .45), (.42, .05)), dac_ta=((-.15, .45), (.42, .05)), trung=((-.12, .42), (.40, .10)), toan=((-.15, .25), (.35, .05)), rong=((-.1, .1), (.25, 0.)))
CO_DAU = dict(dac_ta=(.30, .60), can=(.18, .32), trung=(.10, .20), toan=(.05, .11), rong=(.0, .06))
CO_CAO = dict(dac_ta=.9, can=.75, trung=.55, toan=.35, rong=.2)


_KT = dict(hop=None)   # khối bối cảnh của shot đang giải (cỡ rộng, M14); giai() đặt, diem() đọc


def hop_canh(h):
    """khối bối cảnh không phải nền của cảnh shot h (để đo khung trống, M14); None nếu không đọc được canh."""
    try:
        import phan_vai_the as T
        return [tuple(b[2:8]) for b in T.CANH[h['noi']]['khoi'] if b[1] != 'nen']
    except Exception: return None


def trong_may(may, ng, hop):
    """(trên, dưới) phần khung 9:16 không có khối nào với máy may, người ng (chỉ người trong khung), khối hop. Cùng hàm với luat_may M14."""
    nguoi = [(n['dau'][0], n['dau'][2], n['dau'][1] - 4.4, n['dau'][1] + .6) for n in ng if n.get('trong') or n.get('chu_the')]
    return MN.khung_trong(may['p'], may['t'], may['fov'], hop, nguoi)


def sub(a, b): return [a[i] - b[i] for i in range(3)]
def add(a, b, s=1.): return [a[i] + s * b[i] for i in range(3)]
def unit(a): n = math.sqrt(sum(x * x for x in a)) or 1e-9; return [x / n for x in a]
def dot(a, b): return B._dot(a, b)
def cross(a, b): return B._cross(a, b)


def diem(may, ng, co, may0, nhom, dich=None, mau=None):
    mau = mau or {}
    R = B.kiem_khung(may, ng, co, mau.get('cu_ly'), cham=mau.get('cham', False), che_y=mau.get('che_y', False)); T = B.truc(may); c = T[0]; p = 0.
    p += sum(100 if x['muc'] == 'NANG' else 20 for x in R if x['ma'] != 'BC6_dai_chu') + sum(8 for x in R if x['ma'] == 'BC6_dai_chu')
    y0 = min(n['dau'][1] for n in ng) - B.H_DAU
    if not (y0 + 1.2 <= c[1] <= y0 + 9): p += 50
    for n in ng:
        if math.dist([c[0], 0, c[2]], [n['dau'][0], 0, n['dau'][2]]) < 2.5: p += 80
    lo, hi = CO_DAU.get(co, (0, 1))
    for n in nhom:
        g = B.goc_may(n['mat'], n['dau'], c)
        if n.get('chu_the') and g > 100: p += 30 * (g - 100) / 80
        if n.get('chu_the') and g > 75: p += 10 * (min(g, 100) - 75) / 25
        h = B.hop(may, n, T)
        if h and h.get('mat') and n is nhom[0]:   # mặt khuất (mat None) thì không chấm cỡ mặt
            dd = (h['mat'][3] - h['mat'][2]) / 2
            if dd < lo: p += 60 * (lo - dd) / max(lo, 1e-3)
            if dd > hi: p += 60 * (dd - hi) / hi
    if len(nhom) >= 2:   # luật 180°
        a, b = nhom[0]['dau'], nhom[1]['dau']; ab = [b[0] - a[0], b[2] - a[2]]
        s0 = ab[0] * (may0['p'][2] - a[2]) - ab[1] * (may0['p'][0] - a[0]); s1 = ab[0] * (c[2] - a[2]) - ab[1] * (c[0] - a[0])
        if s0 * s1 < 0: p += 25
    if dich:
        for n, (x, y) in zip(nhom, dich):
            q = B.chieu(may, n['dau'], T)
            if q: p += 20 * math.hypot(q[0] - x, q[1] - y)
    f0 = unit([may0['t'][0] - may0['p'][0], 0, may0['t'][2] - may0['p'][2]]); f1 = unit([T[1][0], 0, T[1][2]])
    p += 4 * math.degrees(math.acos(max(-1, min(1, dot(f0, f1))))) / 45
    if co == 'rong' and _KT['hop'] is not None:   # cỡ rộng khung dọc: phải lấp chiều cao khung (M14)
        tr, du = trong_may(may, ng, _KT['hop']); p += 300 * max(0, max(tr, du) - MN.TRONG_TOI_DA) + 60 * max(0, tr + du - MN.TRONG_MUC_TIEU)
    return p, R


def tia(x, y, fov):
    tv = math.tan(math.radians(fov / 2)); return unit([x * tv * 9 / 16, y * tv, 1.])


def toric(A, B_, dA, dB, fov, beta, phi):
    alpha = math.acos(max(-1, min(1, dot(dA, dB)))); ab = sub(B_, A); L = math.sqrt(dot(ab, ab)); u = unit(ab)
    gB = math.pi - alpha - beta
    if gB <= .02 or alpha < 1e-3: return None
    AC = L * math.sin(gB) / math.sin(alpha)
    n0 = unit(cross(u, [0, 1, 0])) if abs(u[1]) < .99 else [1, 0, 0]; v0 = cross(n0, u)
    w = [math.cos(phi) * n0[i] + math.sin(phi) * v0[i] for i in range(3)]
    C = add(A, [math.cos(beta) * u[i] + math.sin(beta) * w[i] for i in range(3)], AC)
    wa, wb = unit(sub(A, C)), unit(sub(B_, C))
    def khung(p, q): e1 = unit(add(p, q)); e2 = unit(sub(p, q)); return e1, e2, cross(e1, e2)
    D = khung(dA, dB); W = khung(wa, wb)
    R = [[sum(W[k][i] * D[k][j] for k in range(3)) for j in range(3)] for i in range(3)]
    return C, R


def nhin_khong_roll(C, f0, pts, dich, fov):
    yaw0 = math.atan2(f0[2], f0[0]); pit0 = math.asin(max(-1, min(1, f0[1]))); best = None
    def thu(y, p):
        f = [math.cos(p) * math.cos(y), math.sin(p), math.cos(p) * math.sin(y)]; may = dict(p=C, t=add(C, f, 10), fov=fov); T = B.truc(may); e = 0
        for P, (x, yy) in zip(pts, dich):
            q = B.chieu(may, P, T)
            if not q: return 1e9, may
            e += math.hypot(q[0] - x, q[1] - yy)
        return e, may
    for buoc, tam in ((2., 8), (.5, 2)):
        y0, p0 = (yaw0, pit0) if best is None else best[2]
        for i in range(-int(tam / buoc), int(tam / buoc) + 1):
            for j in range(-int(tam / buoc), int(tam / buoc) + 1):
                y, p = y0 + math.radians(i * buoc), p0 + math.radians(j * buoc); e, may = thu(y, p)
                if best is None or e < best[0]: best = (e, may, (y, p))
    return best[1]


def dich_mau(mau, co):
    """vị trí đích (x, y) trong khung của hai chủ thể đầu theo mẫu kho; None nếu mẫu không đủ hai chủ thể."""
    if not mau: return None
    m = B.mau_theo_ma(mau['ma'])
    if not m: return None
    D = B.dat_cho(m); T = B.truc(D['may']); ct = [n for n in D['nguoi'] if n['chu_the'] and not n['tien_canh']]
    if len(ct) < 2: return None
    q = [B.chieu(D['may'], n['dau'], T) for n in ct[:2]]
    return tuple((round(a[0], 3), round(a[1], 3)) for a in q) if all(q) else None


def k1_toric(ng, may0, co, nhom, mau=None):
    if len(nhom) < 2: return None
    fov = float(may0['fov']); A, Bd = nhom[0]['dau'], nhom[1]['dau']; tot = None
    bang = [('mau', {co: d})] if (d := dich_mau(mau, co)) else []
    for kieu, bg in bang + [('lech_tang', DICH), ('gan_xa', GAN_XA)]:
        g = bg.get(co, bg.get('trung') or next(iter(bg.values())))
        for dich in (g, tuple((-x, y) for x, y in g)):
            dA, dB = tia(*dich[0], fov), tia(*dich[1], fov)
            for bi in range(1, 30):
                for ph in range(-80, 81, 10):
                    r = toric(A, Bd, dA, dB, fov, math.radians(bi * 6), math.radians(ph))
                    if not r: continue
                    C, R = r
                    if not (min(A[1], Bd[1]) - B.H_DAU + 1.2 <= C[1] <= min(A[1], Bd[1]) - B.H_DAU + 9): continue
                    may = nhin_khong_roll(C, [R[i][2] for i in range(3)], [A, Bd], dich, fov)
                    p, loi = diem(may, ng, co, may0, nhom, dich, mau)
                    if tot is None or p < tot[0]: tot = (p, may, loi, dict(cach='K1', kieu=kieu))
    return tot


def k2_group(ng, may0, co, nhom, mau=None):
    fov = float(may0['fov']); tv = math.tan(math.radians(fov / 2))
    cx = sum(n['dau'][0] for n in nhom) / len(nhom); cz = sum(n['dau'][2] for n in nhom) / len(nhom); hy = max(n['dau'][1] for n in nhom)
    yaw0 = math.atan2(may0['p'][2] - cz, may0['p'][0] - cx); tot = None
    rong = max([math.dist([a['dau'][0], a['dau'][2]], [b['dau'][0], b['dau'][2]]) for a in nhom for b in nhom] + [0])
    cao_nguoi = {'dac_ta': 1.4, 'can': 2.4, 'trung': 3.4, 'toan': 6., 'rong': 12.}.get(co, 3.4)
    if co == 'rong' and _KT['hop'] is not None:   # cỡ rộng: quét cự ly theo độ lấp khung (không chặn 40 stud, không theo cao người)
        for dy in range(-90, 91, 15):
            yaw = yaw0 + math.radians(dy)
            for cao in (.5, 2., 4., 7., 11.):
                for i in range(26):
                    d = 5. * 1.1 ** i; C = [cx + d * math.cos(yaw), hy - .3 + cao, cz + d * math.sin(yaw)]
                    for ty in (hy - 2.5, hy - .3, hy + 2., hy + 5.):
                        may = dict(p=C, t=[cx, ty, cz], fov=fov); p, loi = diem(may, ng, co, may0, nhom, None, mau)
                        if tot is None or p < tot[0]: tot = (p, may, loi, dict(cach='K2', yaw_doi=dy, cao=cao, d=round(d, 2)))
        return tot
    for dy in range(-90, 91, 5):
        yaw = yaw0 + math.radians(dy)
        for cao in (.5, 1.5, 3., 5.):
            for fs in (.8, 1., 1.25):
                d_h = cao_nguoi / (2 * tv * CO_CAO.get(co, .55)) * fs
                d_w = (rong + 2.) / (2 * tv * 9 / 16 * .8) * fs
                d = min(40., max(d_h, d_w if len(nhom) > 1 else 0))
                C = [cx + d * math.cos(yaw), hy - .3 + cao, cz + d * math.sin(yaw)]
                ty = hy - .3 - (.33 * 2 * tv * d) * .5
                may = dict(p=C, t=[cx, ty, cz], fov=fov)
                p, loi = diem(may, ng, co, may0, nhom, None, mau)
                if tot is None or p < tot[0]: tot = (p, may, loi, dict(cach='K2', yaw_doi=dy, cao=cao, d=round(d, 2)))
    return tot


def hop_vat(h):
    """khối bối cảnh không phải nền + khối chủ thể vật (cùng cách luat_may.khung_trong_shot) của shot layout h; None nếu không đọc được canh."""
    import re
    try:
        import phan_vai_the as T
        kh = T.CANH[h['noi']]['khoi']
    except Exception: return None
    ct = [str(v) for v in h.get('chu_the', []) if str(v).startswith('vat:')]
    bo = {b[0] for m in ct for b in kh if b[0] == m[4:] or re.sub(r'_[VDCGS]$', '', b[0]) == m[4:]}
    return [tuple(b[2:8]) for b in kh if b[1] != 'nen' or b[0] in bo]


def giai_vat(may, hop, ng=()):
    """Shot cỡ rộng chỉ có vật (không người) mà khung trống > TRONG_TOI_DA (M14): kéo máy lại gần theo trục ngắm (giữ điểm ngắm, hướng, fov)
    d giảm dần tới khi trống trên/dưới <= TRONG_TOI_DA và tổng <= TRONG_MUC_TIEU (lấy cự ly xa nhất đạt); không đạt mục tiêu thì lấy cự ly ít trống nhất đạt trần.
    -> dict(truoc, sau, may, cach) hoặc None nếu máy đã đạt hoặc không có cự ly nào đạt trần."""
    mx = lambda m: max(trong_may(m, ng, hop))
    if mx(may) <= MN.TRONG_TOI_DA: return None
    t = may['t']; v = sub(may['p'], t); tot = None
    for i in range(1, 120):
        k = 1. - i * .008 if i < 100 else .2 * (.95 ** (i - 99))
        if k <= .02: break
        p = [round(t[j] + v[j] * k, 3) for j in range(3)]; m = dict(may, p=p); tr, du = trong_may(m, ng, hop)
        if max(tr, du) > MN.TRONG_TOI_DA: continue
        if tr + du <= MN.TRONG_MUC_TIEU: tot = (k, m, tr, du); break
        if tot is None or tr + du < tot[2] + tot[3]: tot = (k, m, tr, du)
    if tot is None: return None
    return dict(truoc=['M14_khung_trong'], sau=[], may=dict(p=tot[1]['p'], t=[round(x, 3) for x in t], fov=may['fov']),
                cach=dict(cach='K3', keo=round(tot[0], 3), trong=[round(tot[2], 3), round(tot[3], 3)]))


def giai_vat_tap(tap, doan=None, chi=None, da_co=()):
    """quét layout: shot cỡ rộng chỉ có chủ thể vật mà M14 (3 mốc) -> giai_vat. -> [kết quả giống giai()] (shot, cau, co, truoc, sau, may, cach)."""
    ra = []; trong = None
    import gio_shot as GS; trong = GS.shot_doan(tap, doan)
    for s in KB.doc_layout(tap):
        n = int(s['shot'])
        if n in da_co or (chi and n not in chi) or (trong is not None and n not in trong): continue
        if s.get('co') != 'rong' or not s.get('chu_the') or not all(str(v).startswith('vat:') for v in s['chu_the'] + s.get('trong_khung', [])): continue
        hop = hop_vat(s)
        if not hop: continue
        m = dict(s['may'], fov=s['may'].get('fov', s.get('fov', 45)))
        if all(max(trong_may(KB.may_luc(m, r), [], hop)) <= MN.TRONG_TOI_DA for r in (0, .5, 1)): continue
        k = giai_vat(KB.may_luc(m, .5), hop)
        if k: ra.append(dict(k, shot=n, cau=s['cau'], co='rong', khac=[]))
    return ra


def giai(h):
    """h: một mục của kiem_bo_cuc.hinh_tap -> dict(shot, truoc, sau, may, cach). Ứng viên tìm ở mốc giữa, chọn theo số NẶNG ở cả 3 mốc rồi điểm phạt (máy tĩnh)."""
    mc = next(m for m in h['moc'] if m['r'] == .5); ng, may0, co, mau = mc['nguoi'], mc['may'], h['co'], h.get('mau')
    _KT['hop'] = hop_canh(h) if co == 'rong' else None
    nhom = [n for n in ng if n['chu_the']] + [n for n in ng if n.get('trong') and not n['chu_the']]
    if not nhom: return None
    p0, l0 = diem(may0, ng, co, may0, nhom, None, mau)
    ung = [r for r in (k1_toric(ng, may0, co, nhom, mau), k2_group(ng, may0, co, nhom, mau)) if r]
    if not ung: return None
    # chấm lại ở cả 3 mốc (đầu, giữa, cuối) như kiem_bo_cuc: máy giải là máy tĩnh suốt shot
    def ca3(m):
        L = KB.kiem_hinh([dict(h, moc=[dict(mc_, may=m) for mc_ in h['moc']])])
        if _KT['hop'] is not None:   # M14 như luat_may: trống trên hoặc dưới > 30% ở đầu / giữa / cuối shot là NẶNG
            xau = max((max(trong_may(m, mc_['nguoi'], _KT['hop'])) for mc_ in h['moc']), default=0)
            if xau > MN.TRONG_TOI_DA: L = L + [dict(ma='M14_khung_trong', muc='NANG', loi=f'khung trống {xau:.0%}')]
        return L
    nang = lambda L: [x['ma'] for x in L if x['muc'] == 'NANG']
    l0 = ca3(may0) if _KT['hop'] is not None else KB.kiem_hinh([h]); ung = [(len(nang(L := ca3(r[1]))), r[0], r[1], L, r[3]) for r in ung]
    ung.sort(key=lambda r: (r[0], r[1])); _, p, may, loi, ghi = ung[0]
    r3 = lambda m: dict(p=[round(x, 3) for x in m['p']], t=[round(x, 3) for x in m['t']], fov=m['fov'])
    khac = [dict(sau=nang(r[3]), may=r3(r[2]), cach=r[4]) for r in ung[1:]]
    return dict(khac=khac, shot=h['shot'], cau=h['cau'], co=co, truoc=nang(l0), sau=nang(loi), sau_vua=[x['ma'] for x in loi if x['muc'] != 'NANG'],
                may=dict(p=[round(x, 3) for x in may['p']], t=[round(x, 3) for x in may['t']], fov=may['fov']), cach=ghi, diem=(round(p0, 1), round(p, 1)))


def ghi_layout(tap, KQ):
    f = pathlib.Path(tap) / 'layout.json'; L = json.loads(f.read_text(encoding='utf8')); S = L['shots'] if isinstance(L, dict) else L
    by = {k['shot']: k for k in KQ if len(k['sau']) < len(k['truoc'])}; n = 0
    for s in S:
        k = by.get(s['shot'])
        if not k: continue
        m = s['may']; m['goc'] = dict(p=k['may']['p'], t=k['may']['t'], fov=s.get('fov', k['may']['fov'])); m['p'], m['t'] = k['may']['p'], k['may']['t']
        if not isinstance(s.get('mau_may'), dict):
            for x in ('keys', 'p1', 't1'): m.pop(x, None)
        s.setdefault('ly_do', ''); s['ly_do'] = (s['ly_do'] + f" | máy giải lại theo bố cục ({k['cach']['cach']}): {', '.join(k['truoc'])} → {', '.join(k['sau']) or 'hết NẶNG'}").strip(' |')
        n += 1
    f.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    import layout as LY   # HD-079: ghi thêm vào bảng sửa layout_sua/<shot>.json (viết lại layout.json không mất sửa); khoá bị bỏ ghi null
    for s in S:
        if s['shot'] in by:
            m = s['may']; sua = {'may': {a: m[a] for a in ('goc', 'p', 't') if a in m}, 'ly_do': s['ly_do']}
            if not isinstance(s.get('mau_may'), dict): sua['may'].update(keys=None, p1=None, t1=None)
            LY.ghi_sua(tap, s['shot'], sua)
    return n


def _chay(tool, tap, *them):
    import subprocess
    return subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(_DAY.parent / tool), '--tap', str(tap), *them], capture_output=True, text=True, encoding='utf8')


def _nang_luat_may(tap, shots=None):
    """{shot: số NẶNG} theo luat_may đầy đủ (M1..M13) trên layout hiện tại; shots: chỉ đo các shot đó (luat_may --shot, HD-077: cùng hàm kiem_shot)."""
    import re
    d = {}
    for m in re.finditer(r'NANG shot (\d+) ', _chay('luat_may.py', tap, *(['--shot', ','.join(map(str, sorted(shots)))] if shots else [])).stdout): d[int(m[1])] = d.get(int(m[1]), 0) + 1
    return d


def _dung_may_giua(tap, by):
    """chạy dung_may; shot trong by có mẫu máy chạy thì dời may.goc lùi nửa quãng chạy (mốc giữa = máy đã giải) rồi chạy lại."""
    f = pathlib.Path(tap) / 'layout.json'; _chay('dung_may.py', tap); L = json.loads(f.read_text(encoding='utf8')); doi = 0
    for s in (L['shots'] if isinstance(L, dict) else L):
        k = by.get(s['shot']); m = s['may']
        if not k or not m.get('keys'): continue
        g = m['goc']; mid = KB.may_luc(m, .5); doi += 1
        m['goc'] = dict(g, p=[round(k['may']['p'][i] - (mid['p'][i] - g['p'][i]), 3) for i in range(3)], t=[round(k['may']['t'][i] - (mid['t'][i] - g['t'][i]), 3) for i in range(3)])
    if doi: f.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); _chay('dung_may.py', tap)


def ghi_va_kiem(tap, KQ):
    """Ghi máy giải vào layout rồi kiểm thật: dung_may sinh keys từ may.goc = điểm ĐẦU, nên shot có mẫu máy chạy (pan, tilt, dolly…)
    dời goc lùi nửa quãng chạy để mốc giữa shot trùng máy đã giải; chạy luat_may đầy đủ trước/sau, shot nào tổng NẶNG không giảm
    (kể cả lỗi mới ở M1 trục, M6, M7, M10) thì trả về bản cũ. -> (giữ, trả, {shot: (NẶNG trước, NẶNG sau)})."""
    f = pathlib.Path(tap) / 'layout.json'; goc_txt = f.read_text(encoding='utf8')
    doc = lambda: json.loads(f.read_text(encoding='utf8')); ds = lambda L: L['shots'] if isinstance(L, dict) else L
    viet = lambda L: f.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    by = {k['shot']: k for k in KQ if len(k['sau']) < len(k['truoc'])}
    if not by: return [], [], {}
    truoc = _nang_luat_may(tap, by)
    ghi_layout(tap, KQ); _dung_may_giua(tap, by)
    sau = _nang_luat_may(tap, by); so = {n: (truoc.get(n, 0), sau.get(n, 0)) for n in by}
    tra = sorted(n for n, (a, b) in so.items() if b >= a)
    for vong in range(max((len(by[n].get('khac', [])) for n in tra), default=0)):   # shot bị trả: thử ứng viên kế (K1 <-> K2)
        thu = {n: dict(by[n], **by[n]['khac'][vong]) for n in tra if len(by[n].get('khac', [])) > vong and len(by[n]['khac'][vong]['sau']) < len(by[n]['truoc'])}
        if not thu: break
        cu = {s['shot']: s for s in ds(json.loads(goc_txt))}; L = doc(); S = ds(L)
        for i, s in enumerate(S):
            if s['shot'] in thu: S[i] = json.loads(json.dumps(cu[s['shot']]))
        viet(L); ghi_layout(tap, list(thu.values())); _dung_may_giua(tap, thu)
        sau = _nang_luat_may(tap, thu)
        for n in thu:
            so[n] = (so[n][0], sau.get(n, 0))
            if sau.get(n, 0) < so[n][0]: tra.remove(n); by[n] = thu[n]
    if tra:
        cu = {s['shot']: s for s in ds(json.loads(goc_txt))}; L = doc(); S = ds(L)
        for i, s in enumerate(S):
            if s['shot'] in tra: S[i] = cu[s['shot']]
        viet(L)
    return sorted(set(by) - set(tra)), tra, so


def dien_bo_cuc(tap):
    """điền ô bo_cuc còn trống cho shot có người, lấy mẫu theo câu ở b3/bo_cuc_cau.json (ô đã ghi tay giữ nguyên). -> số shot điền."""
    f = pathlib.Path(tap) / 'layout.json'; L = json.loads(f.read_text(encoding='utf8')); tc = KB.bo_cuc_cau(tap); n = 0
    for s in (L['shots'] if isinstance(L, dict) else L):
        nguoi = [v for v in s.get('chu_the', []) + s.get('trong_khung', []) if not str(v).startswith('vat:')]
        if s.get('bo_cuc') or not nguoi or not (tc.get(s['cau']) or {}).get('mau'): continue
        s['bo_cuc'] = tc[s['cau']]['mau']; n += 1
    if n: f.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    return n


def main():
    a = sys.argv; chi = None; doan_s = None
    if '--doan' in a: i = a.index('--doan'); doan_s = a[i + 1]; del a[i:i + 2]   # Task 18b A1: chỉ shot trong đoạn (mặc định: đoạn khoá nhịp nếu có)
    if '--shot' in a: i = a.index('--shot'); chi = {int(x) for x in a[i + 1].split(',')}; del a[i:i + 2]
    if '--tap' not in a: sys.exit('thiếu --tap <thư mục tập>')
    tap = pathlib.Path(a[a.index('--tap') + 1]).resolve()
    if not (tap / 'layout.json').exists(): print(f'thiếu {tap / "layout.json"}'); sys.exit(2)
    if '--dien-bo-cuc' in a: print(f'điền ô bo_cuc cho {dien_bo_cuc(tap)} shot (mẫu theo câu, b3/bo_cuc_cau.json)')
    H = KB.hinh_tap(tap, chi)
    if not chi:
        loi = {x['shot'] for x in KB.kiem_hinh(H) if x['muc'] == 'NANG'}
        for h in H:   # M14: cỡ rộng trống khung > 30% cũng cần giải (luat_may M14)
            hp = hop_canh(h) if h['co'] == 'rong' else None
            if hp is not None and any(max(trong_may(mc_['may'], mc_['nguoi'], hp)) > MN.TRONG_TOI_DA for mc_ in h['moc']): loi.add(h['shot'])
        H = [h for h in H if h['shot'] in loi]
    import gio_shot as GS; trong = GS.shot_doan(tap, doan_s)
    if trong is not None: H = [h for h in H if int(h['shot']) in trong]; print(f'Chỉ đoạn đã khoá: {len(trong)} shot')
    KQ = [k for k in (giai(h) for h in H) if k]
    KQ += giai_vat_tap(tap, doan_s, chi, {h['shot'] for h in H})   # Task 18c A1: shot cỡ rộng chỉ có vật bị M14 (hinh_tap bỏ vì không người)
    for k in KQ: print(f"shot {k['shot']:3} câu {k['cau']:2} {k['co']:6} {k['cach']['cach']}: {', '.join(k['truoc']) or '-'} → {', '.join(k['sau']) or 'hết NẶNG'}  máy p {k['may']['p']} t {k['may']['t']}")
    con = [k for k in KQ if k['sau']]
    if '--ghi' in a:
        giu, tra, so = ghi_va_kiem(tap, KQ)
        for n, (x, y) in sorted(so.items()): print(f"  shot {n:3}: luat_may NẶNG {x} → {y}" + ('  TRẢ BẢN CŨ' if n in tra else '  GIỮ'))
        print(f'ghi {len(giu)} shot vào {tap / "layout.json"} (đã chạy dung_may; shot luat_may không bớt NẶNG thì trả bản cũ: {tra or "không"}); chạy tiếp layout.py → luat_may.py')
        con = [k for k in KQ if k['sau'] or k['shot'] in tra]
    print(f'== {len(KQ)} shot giải, {len(KQ) - len(con)} hết NẶNG, {len(con)} còn NẶNG' + (' (dời chỗ đứng ở 3.1 theo cự ly mẫu: goi_y_cho.py)' if con else ''))
    sys.exit(1 if con else 0)


if __name__ == '__main__':
    main()
