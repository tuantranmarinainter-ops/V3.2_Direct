"""Kho template bố cục nhân vật trong khung dọc 9:16 (I.1.2.t, 05/12) — CODE CHUNG mọi tập, không đọc dữ liệu tập nào.

  nap_kho()                          -> dict kho (kho_bo_cuc.json cùng thư mục)
  doan_tuong_tac(chu)                -> mã tương tác đoán từ chữ câu/ý (TU_KHOA trong kho), None nếu không khớp
  chon(kho, so_nguoi, co, tuong_tac) -> [mẫu] xếp theo điểm, mẫu đầu là mẫu nên dùng
  dat_cho(mau, neo, huong_may)       -> dict(may={p,t,fov}, nguoi=[{vai, dau, mat, chu_the, tien_canh}]) toạ độ thế giới
  kiem_khung(may, nguoi, co, ...)    -> [lỗi BC*]   (luật đo gần / xa / che, xem LUAT; v2 05/12: lệch tầng, che_y, BC6 dải chữ)
  mau_theo_ma(ma) / kho['truc']      -> mẫu theo mã; 4 trục vượt Rô (cỡ C1–C8, góc G1–G5, chuyển động -> mẫu máy SM-210)
  so_do(mau)                         -> số đo của mẫu sau khi đặt (cự ly stud, khoảng ngang %W, cỡ đầu %H, % mặt bị che)

Hệ toạ độ như layout.json: y lên, máy {p, t, fov}, fov là góc DỌC, bề ngang = dọc × 9/16 (SM-144).
Khung chuẩn hoá: x, y trong −1..1 (x = −1 mép trái, y = 1 mép trên). Khoảng ngang tính theo phần bề ngang khung W (= |Δx| / 2).
Người R6: tâm đầu cao H_DAU, đầu 1,2 stud (± 0,6); thân từ đất tới vai (đáy đầu), nửa bề ngang theo hướng mặt:
0,6 (nghiêng hẳn) … 2,0 (nhìn thẳng / quay lưng: thân 2 + hai tay 1 + 1)."""
import json, math, pathlib, re

THU_MUC = pathlib.Path(__file__).resolve().parent
H_DAU = 4.35          # tâm đầu Gà R6 đứng (thu_vai.dang đo 4,33)
NUA_DAU = .6
LUAT = dict(
    # khoảng ngang tâm đầu hai chủ thể, phần bề ngang khung W: (tối thiểu, tối đa). Nguồn: tra cứu 05/12 + SM-031/034/045/046.
    khoang_ngang=dict(dac_ta=(.30, .80), can=(.30, .80), trung=(.22, .70), toan=(.12, .75), rong=(0., 1.)),
    cu_ly_min=1.6,    # stud tâm–tâm trên mặt đất: dưới mức này tay lồng (phan_vai.gian_cach); mẫu chạm cố ý ghi cu_ly riêng
    cu_ly_max=dict(dac_ta=5., can=5., trung=8., toan=14., rong=1e9),
    che_mat=.25,      # mặt chủ thể bị thân người gần máy hơn che quá 25 % diện tích là NẶNG
    che_than=.75,     # thân bị che quá 75 % là VỪA (lệch sâu thì thân chồng một phần là bình thường)
    che_la=.50,       # người KHÔNG ghi trong khung lọt vào che thân chủ thể quá 50 % là NẶNG (shot 74 tập Cây)
    thang_hang=20.,   # độ: đường nối hai chủ thể lệch trục máy dưới mức này là thẳng hàng trước–sau (SM-031)
    ots_rong=1 / 3,   # người tiền cảnh OTS chiếm tối đa 1/3 bề ngang (SM-045)
    le_dau=.95,       # tâm đầu chủ thể ngoài |x| này là ra khỏi khung (M10 dùng 0,95)
    nang_he_so=.7,    # gần/xa: vượt ngưỡng quá 30 % là NẶNG, ít hơn là VỪA
    lech_tang=.3,     # v2: hai đầu lệch dọc ≥ 0,3 (15 % chiều cao khung) là chồng tầng cố ý, BC4/BC2 không phạt (hội đồng 05/12)
    che_y=.45,        # v2: mẫu che cố ý (che_y: qua vai, an ủi, quyền lực, vây) nới ngưỡng che mặt từ 25 % lên 45 %
    dai_chu=(-.7, -.3),  # v2: dải chữ đè hình 65–85 % chiều cao tính từ trên (Rô): tâm mặt chủ thể trong dải này là BC6 (VỪA)
)


# ------------------------------------------------------------------ hình học
def _sub(a, b): return [a[i] - b[i] for i in range(3)]
def _dot(a, b): return sum(a[i] * b[i] for i in range(3))
def _unit(a): n = math.sqrt(_dot(a, a)) or 1e-9; return [x / n for x in a]
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]


def truc(may):
    """(máy, f trước, r phải, u lên, tan nửa góc dọc)."""
    c = list(map(float, may['p'])); f = _unit(_sub(list(map(float, may['t'])), c)); r = _unit(_cross(f, [0, 1, 0])); u = _cross(r, f)
    return c, f, r, u, math.tan(math.radians(float(may['fov']) / 2))


def chieu(may, P, T=None):
    """điểm P -> (x, y, sâu) khung chuẩn hoá; None nếu sau máy."""
    c, f, r, u, tv = T or truc(may); d = _sub(P, c); z = _dot(d, f)
    if z <= .1: return None
    return _dot(d, r) / (z * tv * 9 / 16), _dot(d, u) / (z * tv), z


def nua_ngang(mat, dau, c):
    """nửa bề ngang thân (stud) theo góc giữa hướng mặt và hướng tới máy: nhìn thẳng/quay lưng 2,0, nghiêng hẳn 0,6."""
    v = _unit([c[0] - dau[0], 0, c[2] - dau[2]]); m = _unit([mat[0], 0, mat[2]]); return .6 + 1.4 * abs(_dot(v, m))


def goc_may(mat, dau, c):
    """độ giữa hướng mặt và hướng từ đầu tới máy (0 = nhìn thẳng máy, 180 = quay lưng)."""
    v = _unit(_sub(c, dau)); m = _unit(mat); return math.degrees(math.acos(max(-1, min(1, _dot(v, m)))))


def hop(may, n, T=None):
    """hộp mặt và hộp thân trong khung: dict(mat=(x0,x1,y0,y1), than=..., x, y, z) hoặc None (sau máy)."""
    T = T or truc(may); c, f, r, u, tv = T; d = n['dau']
    tam = chieu(may, d, T)
    if tam is None: return None
    hw = nua_ngang(n.get('mat', [0, 0, 1]), d, c)
    def rect(w, y0, y1):
        pts = [chieu(may, [d[0] + s * w * r[0], y, d[2] + s * w * r[2]], T) for s in (-1, 1) for y in (y0, y1)]
        if any(p is None for p in pts): return None
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]; return (min(xs), max(xs), min(ys), max(ys))
    return dict(mat=rect(NUA_DAU, d[1] - NUA_DAU, d[1] + NUA_DAU), than=rect(hw, d[1] - H_DAU, d[1] - NUA_DAU), x=tam[0], y=tam[1], z=tam[2])


def _giao(a, b):
    if not a or not b: return 0.
    w = min(a[1], b[1]) - max(a[0], b[0]); h = min(a[3], b[3]) - max(a[2], b[2]); return max(0., w) * max(0., h)


def _dt(a): return (a[1] - a[0]) * (a[3] - a[2]) if a else 0.


def _cat_khung(a):
    """phần hộp nằm trong khung −1..1."""
    if not a: return None
    b = (max(a[0], -1), min(a[1], 1), max(a[2], -1), min(a[3], 1)); return b if b[1] > b[0] and b[3] > b[2] else None


# ------------------------------------------------------------------ kiểm
def kiem_khung(may, nguoi, co, cu_ly=None, luat=None, cham=False, che_y=False):
    """may {p, t, fov}; nguoi [{vai, dau, mat, chu_the, trong?, phu?, tien_canh?}] (chu_the: phải thấy mặt + đầu trong khung; trong: có ghi lọt khung, chỉ đòi không bị che mặt; phu: người nền cố ý của mẫu); co: dac_ta|can|trung|toan|rong; cu_ly (min, max) stud riêng của mẫu/câu.
    -> [dict(ma, muc, vai, gia_tri, loi)]. Mã:
    BC1_che_mat (NẶNG) mặt chủ thể bị thân người gần máy hơn che > che_mat · BC1b_che_than (VỪA) thân bị che > che_than · BC1c_nguoi_la_che (NẶNG) người không ghi trong khung che thân chủ thể > che_la
    BC2_gan_khung khoảng ngang hai chủ thể < tối thiểu theo cỡ · BC2b_gan_that cự ly thật < cu_ly_min (tay lồng)
    BC3_xa_khung khoảng ngang > tối đa (dạt hai mép) · BC3b_xa_that cự ly thật > cu_ly_max theo cỡ · BC3c_ngoai_khung tâm đầu chủ thể ngoài khung
    BC4_thang_hang hai chủ thể sát nhau trong khung VÌ máy đứng dọc đường nối (lệch trục < thang_hang, SM-031) · BC5_ots_rong người tiền cảnh chiếm > 1/3 bề ngang (SM-045)
    · v2: BC6_dai_chu (VỪA) tâm mặt chủ thể trong dải chữ 65–85 % H · hai đầu lệch tầng ≥ lech_tang thì không phạt BC4/BC2 · che_y=True (mẫu che cố ý) nới che_mat lên LUAT che_y."""
    L = dict(LUAT, **(luat or {})); T = truc(may); c = T[0]; R = []
    add = lambda ma, muc, vai, g, l: R.append(dict(ma=ma, muc=muc, vai=vai, gia_tri=round(g, 3), loi=l))
    H = {n['vai']: hop(may, n, T) for n in nguoi}
    cu_min = (cu_ly or (None, None))[0] or L['cu_ly_min']; cu_max = (cu_ly or (None, None))[1] or L['cu_ly_max'].get(co, 1e9)
    for n in nguoi:   # che
        h = H[n['vai']]
        if not h or not (n.get('chu_the') or n.get('trong')) or n.get('tien_canh'): continue
        mat, than = _cat_khung(h['mat']), _cat_khung(h['than'])
        gan = [(m['vai'], H[m['vai']]) for m in nguoi if m is not n and H[m['vai']] and H[m['vai']]['z'] < h['z'] - .3]
        if mat:   # người gần máy hơn che bằng thân (tới vai) và đầu
            g_ = lambda g: _giao(mat, g['than']) + _giao(mat, g['mat'])
            che = min(1., sum(g_(g) for _, g in gan) / _dt(mat))
            nguong = L['che_y'] if che_y else L['che_mat']
            if che > nguong: add('BC1_che_mat', 'NANG', n['vai'], che, f"mặt {n['vai']} bị {', '.join(v for v, g in gan if g_(g) > 0)} che {che:.0%} (≤ {nguong:.0%})")
        if than and not cham:   # mẫu/câu chạm cố ý (an ủi, ôm): thân chồng là đúng ý
            che = min(1., sum(_giao(than, g['than']) for _, g in gan) / _dt(than))
            la = [v for v, g in gan if _giao(than, g['than']) > 0 and not any(m['vai'] == v and (m.get('chu_the') or m.get('trong') or m.get('phu') or m.get('tien_canh')) for m in nguoi)]
            if la and n.get('chu_the') and che > L['che_la']: add('BC1c_nguoi_la_che', 'NANG', n['vai'], che, f"người không có trong khung ({', '.join(la)}) lọt vào che thân {n['vai']} {che:.0%} (≤ {L['che_la']:.0%})")
            elif che > L['che_than']: add('BC1b_che_than', 'VUA', n['vai'], che, f"thân {n['vai']} bị che {che:.0%} (≤ {L['che_than']:.0%})")
        if n.get('chu_the') and abs(h['x']) <= 1 and L['dai_chu'][0] <= h['y'] <= L['dai_chu'][1]: add('BC6_dai_chu', 'VUA', n['vai'], h['y'], f"mặt {n['vai']} nằm trong dải chữ 65–85 % chiều cao (y {h['y']:+.2f}): chữ đè lên mặt")
        if n.get('chu_the') and (abs(h['x']) > L['le_dau'] or abs(h['y']) > L['le_dau']): add('BC3c_ngoai_khung', 'NANG', n['vai'], max(abs(h['x']), abs(h['y'])), f"tâm đầu {n['vai']} ra ngoài khung (x {h['x']:+.2f}, y {h['y']:+.2f})")
    for n in nguoi:   # tiền cảnh OTS
        h = H[n['vai']]
        if n.get('tien_canh') and h and (b := _cat_khung(h['than'])):
            w = (b[1] - b[0]) / 2
            if w > L['ots_rong'] + .02: add('BC5_ots_rong', 'VUA', n['vai'], w, f"người tiền cảnh {n['vai']} chiếm {w:.0%} bề ngang (≤ 1/3, SM-045)")
    ct = [n for n in nguoi if n.get('chu_the') and not n.get('tien_canh') and H[n['vai']] and abs(H[n['vai']]['x']) <= 1.2]
    if len(ct) < 2:   # chủ thể chưa đủ đôi: xét thêm người lọt khung có ghi trong_khung (đầu trong khung)
        ct += [n for n in nguoi if n.get('trong') and n not in ct and not n.get('tien_canh') and H[n['vai']] and abs(H[n['vai']]['x']) <= 1 and abs(H[n['vai']]['y']) <= 1]
    lo, hi = L['khoang_ngang'].get(co, (0., 1.)); k = L['nang_he_so']
    fx, fz = T[1][0], T[1][2]; fn = math.hypot(fx, fz) or 1
    for i, a in enumerate(ct):
        for b in ct[i + 1:]:
            ha, hb = H[a['vai']], H[b['vai']]; dx = abs(ha['x'] - hb['x']) / 2; cap = f"{a['vai']}–{b['vai']}"
            if dx > hi: add('BC3_xa_khung', 'NANG' if dx > hi / k else 'VUA', cap, dx, f"{cap} dạt hai mép: cách ngang {dx:.0%} W (cỡ {co} ≤ {hi:.0%})")
            d = math.hypot(a['dau'][0] - b['dau'][0], a['dau'][2] - b['dau'][2])
            if d < cu_min: add('BC2b_gan_that', 'NANG' if d < cu_min * k else 'VUA', cap, d, f"{cap} đứng cách {d:.2f} stud (≥ {cu_min:g}, dưới mức này tay lồng)")
            if d > cu_max: add('BC3b_xa_that', 'NANG' if d > cu_max / k else 'VUA', cap, d, f"{cap} đứng cách {d:.2f} stud (cỡ {co} ≤ {cu_max:g})")
            g = math.degrees(math.acos(min(1, abs((a['dau'][0] - b['dau'][0]) * fx + (a['dau'][2] - b['dau'][2]) * fz) / max(d, 1e-6) / fn))) if d > .3 else 90.
            if dx < lo and abs(ha['y'] - hb['y']) < L['lech_tang']:   # sát nhau trong khung (cùng tầng; lệch tầng là chồng dọc cố ý của khung 9:16): thẳng hàng trước–sau với máy (máy đứng dọc đường nối, SM-031) hay đứng dính ngang
                if g < L['thang_hang']: add('BC4_thang_hang', 'NANG' if dx < lo * k else 'VUA', cap, g, f"{cap} thẳng hàng trước–sau với máy: lệch trục {g:.0f}° (≥ {L['thang_hang']:g}°), cách ngang {dx:.0%} W (SM-031)")
                elif not any(x['ma'] == 'BC1_che_mat' for x in R): add('BC2_gan_khung', 'NANG' if dx < lo * k else 'VUA', cap, dx, f"{cap} cách ngang {dx:.0%} W (cỡ {co} cần ≥ {lo:.0%})")
    return R


# ------------------------------------------------------------------ kho
def nap_kho(f=None):
    return json.loads(pathlib.Path(f or THU_MUC / 'kho_bo_cuc.json').read_text(encoding='utf8'))


def mau_theo_ma(ma, kho=None):
    """mẫu theo mã BC-xxx (hoặc mã thẻ B01–B14 của đề xuất vượt Rô); None nếu không có."""
    kho = kho or nap_kho(); ma = kho.get('truc', {}).get('the_b', {}).get(ma, ma)
    return next((m for m in kho['mau'] if m['ma'] == ma), None)


def doan_tuong_tac(chu, kho=None):
    """chữ (ý diễn, dòng shot, lời) -> mã tương tác đầu tiên khớp TU_KHOA; None nếu không khớp."""
    kho = kho or nap_kho(); s = (chu or '').lower()
    for ma, tu in kho['tu_khoa'].items():
        if any(re.search(r'(?<!\w)' + re.escape(t) + r'(?!\w)', s) for t in tu): return ma
    return None


def chon(kho, so_nguoi, co, tuong_tac=None):
    """mẫu hợp số người (3 nghĩa là 3+) và cỡ, xếp theo: khớp tương tác > mẫu mặc định của cỡ > thứ tự kho."""
    sn = min(int(so_nguoi), 3)
    M = [m for m in kho['mau'] if min(m['so_nguoi'], 3) == sn and co in m['co']]
    if not M: M = [m for m in kho['mau'] if min(m['so_nguoi'], 3) == sn]
    return sorted(M, key=lambda m: (-(tuong_tac in m['tuong_tac']) * 2 - ('mac_dinh' in m['tuong_tac']), kho['mau'].index(m)))


def dat_cho(mau, neo=(0., 0.), huong_may=(0., -1.), y_dat=0.):
    """đặt mẫu vào cảnh: chủ thể chính (vai đầu) đứng ở neo (x, z); huong_may = hướng máy nhìn trên mặt đất (x, z).
    Mỗi vai của mẫu: x (khung, tâm đầu), sau (stud dọc trục máy), goc (độ, 0 = mặt nhìn máy, + = quay về phía phải khung, 180 = lưng), cao (tâm đầu, mặc định H_DAU).
    -> dict(may={p, t, fov}, nguoi=[{vai, dau, mat, chu_the, tien_canh}])."""
    fx, fz = huong_may; n = math.hypot(fx, fz) or 1; fx, fz = fx / n, fz / n; rx, rz = -fz, fx   # phải = f × lên
    M = mau['may']; tv = math.tan(math.radians(M['fov'] / 2)) * 9 / 16
    loc = [(v['x'] * v['sau'] * tv, v['sau']) for v in mau['vai']]
    cx, cz = neo[0] - fx * loc[0][1] - rx * loc[0][0], neo[1] - fz * loc[0][1] - rz * loc[0][0]
    ra = []
    for v, (lat, s) in zip(mau['vai'], loc):
        g = math.radians(v.get('goc', 0)); mx, mz = -fx * math.cos(g) + rx * math.sin(g), -fz * math.cos(g) + rz * math.sin(g)
        ra.append(dict(vai=v['ma'], dau=[cx + fx * s + rx * lat, y_dat + v.get('cao', H_DAU), cz + fz * s + rz * lat], mat=[mx, 0., mz],
                       chu_the=v.get('chu_the', True), phu=not v.get('chu_the', True), tien_canh=v.get('tien_canh', False)))
    s0 = mau['vai'][0]['sau']; ng = M.get('ngam_y', H_DAU - .3)
    return dict(may=dict(p=[cx, y_dat + M['cao'], cz], t=[cx + fx * s0, y_dat + ng, cz + fz * s0], fov=M['fov']), nguoi=ra)


def so_do(mau):
    """số đo thật của mẫu sau khi đặt (để ghi vào kho và test): cự ly, khoảng ngang, cỡ đầu, che, lỗi."""
    D = dat_cho(mau); may, ng = D['may'], D['nguoi']; T = truc(may); H = {n['vai']: hop(may, n, T) for n in ng}
    ct = [n for n in ng if n['chu_the'] and not n['tien_canh']]
    cap = [(a['vai'], b['vai'], round(math.hypot(a['dau'][0] - b['dau'][0], a['dau'][2] - b['dau'][2]), 2), round(abs(H[a['vai']]['x'] - H[b['vai']]['x']) / 2, 3))
           for i, a in enumerate(ng) for b in ng[i + 1:]]
    dau = {n['vai']: round((H[n['vai']]['mat'][3] - H[n['vai']]['mat'][2]) / 2, 3) for n in ng if H[n['vai']]}
    loi = kiem_khung(may, ng, mau['co'][0], mau.get('cu_ly'), cham='an_ui' in mau['tuong_tac'], che_y=mau.get('che_y', False))
    return dict(cu_ly_stud={f'{a}-{b}': d for a, b, d, _ in cap}, khoang_ngang_W={f'{a}-{b}': w for a, b, _, w in cap},
                co_dau_H=dau, may_cach_chu_the=round(math.dist(may['p'], ng[0]['dau']), 2), so_chu_the=len(ct), loi=[x['ma'] for x in loi])
