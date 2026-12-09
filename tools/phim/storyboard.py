"""Storyboard NHÁP: mỗi shot một khung nhìn từ máy quay nháp (may_nhap.py), người là Gà R6 (ảnh chụp three.js, chup_3d.py), vật là khối.
python -I -X utf8 -B storyboard.py   → the/storyboard.html. Chạy SAU phan_vai.py.
Máy quay: MỘT nguồn là layout.json của tập (layout.py, SM-022, 6L). Thiếu file thì dừng ("thiếu layout.json (6L)"), không tự tính máy.
Chỉ khi thêm --nhap (hoặc PHIM_MAY_NHAP=1), hoặc khi chưa khoá nhịp (khoa/nhip.json) mà chưa có layout.json, mới dựng máy nháp, để đạo diễn lấy máy khởi đầu viết layout.json."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu   # code chung: dữ liệu ở thư mục tập TAP
import html, json, math, os, pathlib, re, sys
sys.path.insert(0, str(TAP))
import layout as LY
import phan_vai_the as T, may_nhap as MN, phan_vai_truc as TR, luat_sb as LS
import numpy as np, thu_vai as TV   # người R6: dáng từ máy động tác (chỉ đọc thu_vai.py)
A = np.array
# đạo cụ cầm tay (món của TV.do_vat): [(tâm theo trục món, cỡ, màu)]; trục y của món là trục dài
_SB = du_lieu('storyboard', {}); DC = _SB.get('dc', {})   # đạo cụ cầm tay riêng tập: tap_storyboard.json
def _la(x0, x1, y0, y1, z0, z1):   # vài chiếc lá mỏng chồng lệch nhau + cuống
    cx, cz, y = (x0 + x1) / 2, (z0 + z1) / 2, y1; w = (x1 - x0) * .45
    return [((cx - w + dx, cx + dx, y, y + .025, cz - w * .6 + dz, cz + w * .6 + dz), mu) for dx, dz, mu in ((-.12, 0, 'c9962f'), (.1, .12, 'a8772a'), (.02, -.14, 'd6a640'))] + [((cx - .02, cx + .02, y, y + .02, cz - w, cz), '6b4a20')]
def _dong(x0, x1, y0, y1, z0, z1):   # gò lá: nhiều khối nhỏ hai màu, cao giữa
    r, n = [], 4; dx, dz = (x1 - x0) / n, (z1 - z0) / n
    for i in range(n):
        for j in range(n):
            h = (y1 - y0) * (1 - (abs(i - 1.5) + abs(j - 1.5)) / 4); r.append(((x0 + i * dx, x0 + (i + .9) * dx, y0, y0 + max(.08, h), z0 + j * dz, z0 + (j + .9) * dz), ('b8862f', 'c9a03a', '8a6a24')[(i + j) % 3]))
    return r
def _soi(x0, x1, y0, y1, z0, z1):   # sợi vải mảnh vắt qua thanh rào: hai dải buông
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2
    return [((cx - .03, cx + .03, y0 - .5, y1, cz - .02, cz + .02), 'd23a30'), ((cx + .04, cx + .1, y0 - .3, y1, cz - .02, cz + .02), 'b02a24')]
def _dep(x0, x1, y0, y1, z0, z1):   # đôi dép: đế + quai
    cx, cz = (x0 + x1) / 2, (z0 + z1) / 2; r = []
    for dx in (-.22, .22):   # đế nâu dày, mũi hẹp gót rộng; quai trắng cao nổi rõ trên nền (vòng 2 Sonnet: dép phẳng xanh trông như gạch)
        r += [((cx + dx - .15, cx + dx + .15, y0, y0 + .1, cz - .05, cz + .4), '7a4a26'), ((cx + dx - .11, cx + dx + .11, y0, y0 + .1, cz - .4, cz - .05), '7a4a26'),
              ((cx + dx - .15, cx + dx + .15, y0 + .1, y0 + .26, cz - .16, cz - .06), 'f2efe6'), ((cx + dx - .025, cx + dx + .025, y0 + .1, y0 + .22, cz - .34, cz - .16), 'f2efe6')]
    return r
HINH = dict(LA_XE=_la, DONG_LA=_dong, SOI_VAI=_soi, DEP_COT=_dep, DEP_THEM=_dep, DEP_ROI=_dep)
e = html.escape; W, H = 180, 320   # khung dọc 9:16 (V4.2 SM-023/SM-144)
CC = dict(dung='máy đứng yên', day='máy đẩy vào', lia='máy lia', theo='máy đi theo')


def tru(a, b): return tuple(x - y for x, y in zip(a, b))
def cham(a, b): return sum(x * y for x, y in zip(a, b))
def dv(a): l = math.sqrt(cham(a, a)) or 1; return tuple(x / l for x in a)


def he(k):
    """máy k -> hàm chiếu điểm 3D ra (sx, sy, sâu) và tiêu cự."""
    C = (k['x'], k['y'], k['z']); f = dv(tru((k['tx'], k['ty'], k['tz']), C)); r = dv((-f[2], 0, f[0])); u = (r[1] * f[2] - r[2] * f[1], r[2] * f[0] - r[0] * f[2], r[0] * f[1] - r[1] * f[0])
    F = H / 2 / math.tan(math.radians(k['fov'] / 2))   # fov là góc dọc
    def chieu(p):
        q = tru(p, C); d = cham(q, f)
        return (W / 2 + cham(q, r) / d * F, H / 2 - cham(q, u) / d * F, d) if d > .2 else None
    chieu.f = f; xa = chieu((C[0] + f[0] * 1e4, C[1], C[2] + f[2] * 1e4)); return C, chieu, xa[1] if xa else H / 2


def cat_gan(ds, C, f, g=.25):
    """cắt đa giác 3D theo mặt phẳng gần (sâu > g) thay vì bỏ cả mặt khi có đỉnh sau máy."""
    sau = [cham(tru(p, C), f) - g for p in ds]; ra = []
    for i, p in enumerate(ds):
        q, a, b = ds[i - 1], sau[i - 1], sau[i]
        if (a > 0) != (b > 0): u = a / (a - b); ra.append(tuple(q[j] + (p[j] - q[j]) * u for j in range(3)))
        if b > 0: ra.append(p)
    return ra


def mat_hop(hop, C):
    """các mặt của hộp quay về phía máy: [(4 đỉnh, độ sáng)]."""
    x0, x1, y0, y1, z0, z1 = hop; ra = []
    M = [((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1), (0, 1, 0), 1.15), ((x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1), (0, 0, 1), .9), ((x0, y0, z0), (x1, y0, z0), (x1, y1, z0), (x0, y1, z0), (0, 0, -1), .9),
         ((x0, y0, z0), (x0, y0, z1), (x0, y1, z1), (x0, y1, z0), (-1, 0, 0), .65), ((x1, y0, z0), (x1, y0, z1), (x1, y1, z1), (x1, y1, z0), (1, 0, 0), .65)]
    for a, b, c, d, n, s in M:
        g = tuple(sum(p[i] for p in (a, b, c, d)) / 4 for i in range(3))
        if cham(tru(C, g), n) > 0: ra.append(((a, b, c, d), s))
    return ra


def mat_xoay(p, R, s, C):
    """các mặt của hộp xoay (tâm p, ma trận R, cỡ s) quay về máy."""
    ra = []; C = A(C, float)
    for i in range(3):
        j, k = [a for a in range(3) if a != i]
        for sg in (1, -1):
            n = R[:, i] * sg; g = p + n * s[i] / 2
            if np.dot(C - g, n) <= 0: continue
            a, b = R[:, j] * s[j] / 2, R[:, k] * s[k] / 2; nn = n / (np.linalg.norm(n) or 1)
            ra.append(([tuple(g + a + b), tuple(g - a + b), tuple(g - a - b), tuple(g + a - b)], 1.15 if nn[1] > .7 else (.5 if nn[1] < -.7 else .65 + .25 * abs(nn[2]))))
    return ra


GA_DAU = A((1.602 / 1.523, 1.826 / 1.456, 1.74 / 1.523))   # bao lưới đầu Gà (ga_r6: x ±0,801, y ±0,913, z ±0,87) / khối đầu chuẩn CHUAN[0]


def r6(cn, m, t, tv=None, i=0, cheat=None):
    """-> [(tâm, R, cỡ, màu)] người Gà R6 (luật 95f1470, 04/12) để đo lọt khung / bị che: 6 khối, đầu phóng theo bao lưới đầu Gà (GA_DAU), không tóc,
    dải mắt trên mặt Gà; ảnh hiện ở thẻ là chup_3d (NGUOI_3D). None nếu không có dữ liệu dáng. cheat = [dx, dy, dz] (stud, SM-025, bậc 1): dời cả người."""
    if (cn, m) not in TV.KH: return None
    try: d = TV.dang(cn, m, t, tv)
    except Exception: return None
    hs = TV.HS.get(m, {}); mau = [TV.GA.da_vai(hs), TV.NHAT[i % 8] if tv else hs.get('ao', '888888'), hs.get('quan', '555555'), hs.get('toc', '2a2320')]
    ra = [(p, R, s * (GA_DAU if j == 0 else 1), mau[0] if j == 0 else (mau[1] if j in (1, 4, 5) else mau[2]), 'dau' if j == 0 else ('tay' if j in (4, 5) else '')) for j, (p, R, s) in enumerate(d['ph'])]
    p, R, s = d['ph'][0]
    ra.append((p + R @ A((0, -.12 * s[1], -s[2] * GA_DAU[2] / 2 - .03)), R, A((s[0] * .5, s[1] * .12, .05)), '141414', 'dau'))   # dải mắt trên mặt Gà (dưới băng đô)
    for j, ben in ((5, 'P'), (4, 'T')):   # bàn tay màu da ở đầu tay áo: cận/đặc tả đọc ra bàn tay (vòng 1 Sonnet: 129, 132 không thấy bàn tay)
        q, u = TV.tay(d, ben); Rt = d['ph'][j][1]; ra.append((q + u * .12, Rt, A((.3, .3, .3)), mau[0], 'tay'))
    if cheat is not None and any(cheat): dv = A(cheat, float); ra = [(x[0] + dv,) + tuple(x[1:]) for x in ra]
    return ra


def an_khoi(k, ten):
    """khối cảnh `ten` có bị layout ẩn (`an`, SM-026) trong shot của k không; khớp tên đầy đủ hoặc tên bỏ hậu tố cảnh _V/_D/_C/_G/_S."""
    an = k.get('an') or ()
    return bool(an) and (ten in an or re.sub(r'_[VDCGS]$', '', ten) in an)


def vat_tay(cn, t):
    """đạo cụ đang cầm / đang động ở giây t -> [(tâm, R, cỡ, màu)]."""
    ra = []
    try: dv = TV.do_vat(cn, t, 1)
    except Exception: dv = {}
    for k, x in dv.items():
        ma, p, R = x[0], A(x[3], float), A(x[4], float)
        for o, sz, mu in DC.get(ma, []): ra.append((p + R @ A(o), R, A(sz), mu))
    for v in _SB.get('vai_cam_tay') or sorted({m for c, m in TV.KH if c == cn}):   # món cầm tay không có trong do_vat (dép, sợi vải): đặt vào tay phải
        if (cn, v) not in TV.KH: continue
        try: i, n = TV.nhip_luc(cn, v, t); cm = TV.cam_tay(n)
        except Exception: continue
        for ben in 'PT':
            ma = _SB.get('mon_tay', {}).get(cm[ben])
            if ma and ma in DC:
                q, u = TV.tay(TV.dang(cn, v, t), ben); R = np.eye(3)
                for o, sz, mu in DC[ma]: ra.append((q + A(o) - (0, .3, 0), R, A(sz), mu))
    return ra


def nhin_thay(F):
    """vẽ các mặt theo thứ tự (xa trước) bằng mã màu riêng -> {vai: số điểm ảnh còn thấy}."""
    from PIL import Image, ImageDraw
    im = Image.new('I', (W, H), 0); g = ImageDraw.Draw(im); nh = {}
    for i, q in enumerate(F):
        if q[3]: continue
        g.polygon([tuple(map(float, x.split(','))) for x in q[1].split()], fill=i + 1); nh[i + 1] = q[4]
    dem = {}
    for v in im.getdata():
        m = nh.get(v)
        if m:
            dem[m] = dem.get(m, 0) + 1
            if '#' in m: dem[m.split('#')[0]] = dem.get(m.split('#')[0], 0) + 1
    return dem


def toan_phan(F, nhan):
    """số điểm ảnh của từng nhãn khi vẽ một mình (không bị gì che) — để biết bị che bao nhiêu phần."""
    from PIL import Image, ImageDraw
    r = {}
    for m in nhan:
        im = Image.new('1', (W, H), 0); g = ImageDraw.Draw(im)
        for q in F:
            if not q[3] and q[4] and q[4].split('#')[0] == m: g.polygon([tuple(map(float, x.split(','))) for x in q[1].split()], fill=1)
        r[m] = sum(im.getdata())
    return r


LOI_R6 = []


def khung(c, cau, k, o):
    """-> (svg, {vai: có trong khung})."""
    C, chieu, chan = he(k); F = []; trong = {}; VE = []
    def them(hop, mau, nhan=None, nen=False):
        for ds, s in mat_hop(hop, C):
            p = [chieu(q) for q in cat_gan(ds, C, chieu.f)]
            if len(p) < 3: continue
            if all(p) and min(x for x, _, _ in p) < W and max(x for x, _, _ in p) > 0 and min(y for _, y, _ in p) < H and max(y for _, y, _ in p) > 0: F.append((1e9 if nen else sum(q[2] for q in p) / len(p), ' '.join(f'{max(-999, min(1999, x)):.0f},{max(-999, min(1999, y)):.0f}' for x, y, _ in p), TR.toi(mau, s), 0, nhan))
    for b in c['khoi']:
        if b[0] == 'SAN_XA':   # sân khấu nháp: bục, phông đỏ, 3 đèn
            x0, x1, y0, y1, z0, z1 = b[2:8]; them((x0 - .3, x1 + .3, y0 - .6, y0, z0 - .2, z1 + .4), '6b4a2e'); them((x0, x1, y0 + .9, y1 + .8, z0 - .25, z0 - .05), 'a8323a')
            for i in range(3): xm = x0 + (x1 - x0) * (i + .5) / 3; them((xm - .15, xm + .15, y1 + .9, y1 + 1.2, z1, z1 + .3), 'ffd25a')
        nv = next((a for a in k['ct'] if a.startswith('vat:') and (b[0] == a[4:] or re.sub(r'_[VDCGS]$', '', b[0]) == a[4:])), None)
        if nv: trong.setdefault(nv, False)
        if an_khoi(k, b[0]): continue   # `an` của layout (SM-026, bậc 2): vật che ẩn riêng trong shot này
        hinh = HINH.get(re.sub(r'_[VDCGS]$', '', b[0]))
        if hinh and b[1] != 'nen':
            for hp, mu in hinh(*b[2:8]): them(hp, mu, nv or 'khoi:' + b[0])
        else: them((b[2], b[3], b[4], b[5], b[6], b[7]), (b[8] if len(b) > 8 else '55636d') if b[1] != 'nen' else '26333c', nv or (None if b[1] == 'nen' else 'khoi:' + b[0]), nen=b[1] == 'nen')
    def them_xoay(ds, nhan=None, mo=False):
        n0 = len(F)
        for x in ds:
            p, R, sz, mau = x[:4]; nb = (nhan + '#' + x[4]) if nhan and len(x) > 4 and x[4] else nhan
            for mt, sg in mat_xoay(p, R, sz, C):
                pp = [chieu(q) for q in cat_gan(mt, C, chieu.f)]
                if len(pp) < 3 or not all(pp): continue
                if min(x for x, _, _ in pp) < W and max(x for x, _, _ in pp) > 0 and min(y for _, y, _ in pp) < H and max(y for _, y, _ in pp) > 0:
                    F.append((sum(q[2] for q in pp) / len(pp), ' '.join(f'{max(-999, min(1999, x)):.0f},{max(-999, min(1999, y)):.0f}' for x, y, _ in pp), TR.toi(mau, sg), 1 if mo else 0, None if mo else nb))
    cn = cau['n']
    for v in cau['vai']:
        m = v['ma']; h = MN.CAO.get(m, 5); mau = TR.MAU[m].lstrip('#')
        tvs = [g['moc'] for g in TV.KH[cn, m]['nhom']] if (cn, m) in TV.KH and 'nhom' in TV.KH[cn, m] else [None]
        ds = [c['mark'][g[0]][:2] for g in T.PV.NHOM[m] if g[0] in c['mark']] if m in T.PV.NHOM else [o(v, k['t'])[:2]]
        ch = (k.get('cheat') or {}).get(m); nguoi = [r6(cn, m, k['t'], tv, i, ch) for i, tv in enumerate(tvs)]
        if all(nguoi):
            for ng in nguoi: them_xoay(ng, m)
        else:   # không có dáng: hộp cũ (ghi lỗi)
            for x, z in ds: them((x - .55, x + .55, 0, h * .78, z - .3, z + .3), mau, m); them((x - .4, x + .4, h * .8, h, z - .4, z + .4), 'e8c9a4', m)
            LOI_R6.append(f'câu {cn}: {m} chưa có dáng R6, vẽ tạm khối')
        trong.setdefault(m, False)
        if 't1' in k and m not in T.PV.NHOM:   # vai đi trong shot: vẽ chỗ tới (R6 mờ, viền đứt) + vệt đường đi
            x0, z0 = ds[0]; x1, z1 = o(v, k['t1'] - .01)[:2]
            if math.hypot(x1 - x0, z1 - z0) > .5:
                a0, a1 = chieu((x0, .05, z0)), chieu((x1, .05, z1)); ng = r6(cn, m, k['t1'] - .01, cheat=ch)
                if ng: them_xoay(ng, mo=True)
                if a0 and a1: VE.append(f'<line x1="{a0[0]:.0f}" y1="{a0[1]:.0f}" x2="{a1[0]:.0f}" y2="{a1[1]:.0f}" stroke="#ffd166" stroke-width="1.5" stroke-dasharray="4 3" marker-end="url(#mui)"/>')
    them_xoay(vat_tay(cn, k['t']), 'cam')
    thay = nhin_thay(sorted(F, key=lambda q: -q[0]))   # đo điểm ảnh thật: người bị che hết thì không tính là trong khung
    k['_toan'] = toan_phan(F, [m for m in k['ct'] if m in trong])
    k['_dau'], k['_cao'] = {}, {}
    for m in k['ct']:
        if (cn, m) in TV.KH and 'nhom' not in TV.KH[cn, m]:
            try: k['_dau'][m] = float(TV.dang(cn, m, k['t'])['dau'][1]); k['_cao'][m] = MN.CAO.get(m, 5); k.setdefault('_anim', {})[m] = str(TV.nhip_luc(cn, m, k['t'])[1].get('anim', ''))
            except Exception: pass
    for m in trong: trong[m] = thay.get(m, 0) >= .004 * W * H
    k['_thay'] = thay
    chan = max(0, min(H, chan)); s = f'<svg class="sb" viewBox="0 0 {W} {H}" role="img" aria-label="Khung nháp"><rect width="{W}" height="{H}" fill="#2a3a46"/><rect y="{chan:.0f}" width="{W}" height="{H - chan:.0f}" fill="#1c262d"/>'
    s += '<defs><marker id="mui" viewBox="0 0 6 6" refX="5" refY="3" markerWidth="5" markerHeight="5" orient="auto"><path d="M0,0L6,3L0,6z" fill="#ffd166"/></marker></defs>' if VE else ''
    s += ''.join(f'<polygon points="{q[1]}" fill="{q[2]}" fill-opacity=".35" stroke="#ffd166" stroke-width=".7" stroke-dasharray="2 2"/>' if q[3] else f'<polygon points="{q[1]}" fill="{q[2]}" stroke="#10181d" stroke-width=".5"/>' for q in sorted(F, key=lambda q: -q[0])) + ''.join(VE)
    return s + f'<rect x=".5" y=".5" width="{W - 1}" height="{H - 1}" fill="none" stroke="#a3b4be"/></svg>', trong


def bam_dau(cn, k):
    """cỡ gần (cận, đặc tả, trung) mà chủ thể là người: dời máy + điểm ngắm theo đầu R6 thật (cúi, ngồi, nghiêng)."""
    if not k['ct']: return
    if all(m.startswith('vat:') for m in k['ct']):   # vật: máy nhìn chếch xuống 30°, không nhìn ngang (lá, sợi vải, dép mỏng)
        if k['co'] in ('dac_ta', 'can'): D = math.hypot(k['x'] - k['tx'], k['z'] - k['tz']); k['y'] = k['ty'] + D * .58; k['ly'] += '; máy chếch xuống'
        return
    if k['co'] not in ('can', 'dac_ta', 'trung') or not all((cn, m) in TV.KH and 'nhom' not in TV.KH[cn, m] for m in k['ct']): return
    if k['co'] == 'dac_ta':   # đặc tả người = đặc tả bàn tay / món cầm: ngắm bàn tay, không ngắm thân
        m = k['ct'][0]
        try:
            d = TV.dang(cn, m, k['t']); i, n = TV.nhip_luc(cn, m, k['t']); cm = TV.cam_tay(n); ben = 'P' if cm['P'] != '-' or cm['T'] == '-' else 'T'; q, _ = TV.tay(d, ben)
        except Exception: return
        ux, uz = k['x'] - k['tx'], k['z'] - k['tz']; l = math.hypot(ux, uz) or 1; D = 5.0   # fov dọc 20° (SM-023): khung cao ~1,8 stud quanh bàn tay
        k.update(tx=q[0], ty=q[1], tz=q[2], x=q[0] + ux / l * D, y=q[1] + .9, z=q[2] + uz / l * D); k['ly'] += '; máy ngắm bàn tay'
        return
    try: dd = [TV.dang(cn, m, k['t'])['dau'] for m in k['ct']]
    except Exception: return
    h = sum(dd) / len(dd); dy = h[1] - (max(MN.CAO.get(m, 5) for m in k['ct']) - .2)
    dx, dz = h[0] - k['tx'], h[2] - k['tz']
    if abs(dy) < .3 and math.hypot(dx, dz) < .5: return
    for a, b in (('x', dx), ('tx', dx), ('y', dy), ('ty', dy), ('z', dz), ('tz', dz)): k[a] += b
    k['ly'] = (k['ly'] + '; ' if k['ly'] else '') + 'máy theo đầu R6'


def sua_may(k, m):
    """chỉnh máy k theo m: xoay (độ, quanh điểm ngắm), D (nhân khoảng cách), y (cộng cao máy), ty (cộng cao điểm ngắm), fov."""
    ux, uz = (k['x'] - k['tx']) * m.get('D', 1), (k['z'] - k['tz']) * m.get('D', 1); g = math.radians(m.get('xoay', 0)); dy = (k['y'] - k['ty']) * m.get('D', 1)
    k['ty'] += m.get('ty', 0); k.update(x=k['tx'] + ux * math.cos(g) - uz * math.sin(g), z=k['tz'] + ux * math.sin(g) + uz * math.cos(g), y=k['ty'] + dy + m.get('y', 0))
    if 'dat' in m: k.update(zip(('x', 'y', 'z', 'tx', 'ty', 'tz'), m['dat']))   # đặt tuyệt đối [x, y, z, tx, ty, tz] khi xoay quanh điểm ngắm không ra (vd. máy trên bục nhìn ra khán giả)
    if 'fov' in m: k['fov'] = m['fov']


def goc_mat(cn, m, t, k):
    """góc (độ) giữa hướng mặt R6 của m lúc t và hướng từ đầu m tới máy k; None nếu không đo được (luật 6L M3, SM-039)."""
    try: d = TV.dang(cn, m, t)
    except Exception: return None
    u = np.array([k['x'], k['y'], k['z']], float) - d['dau']; f = d['mat']
    return math.degrees(math.acos(max(-1, min(1, float(u @ f) / (np.linalg.norm(u) * np.linalg.norm(f) or 1)))))


def chinh_cua(k):
    """chủ thể chính là người (không vật, không nhóm) của máy k, hoặc None."""
    return next((m for m in k['ct'] if not m.startswith('vat:') and m not in T.PV.NHOM), None)


def huong_mat(q, m, t):
    """góc phương vị (độ) hướng mặt R6 của m lúc t, None nếu không đo được."""
    try: f = TV.dang(q['n'], m, t)['mat']
    except Exception: return None
    return math.degrees(math.atan2(float(f[0]), float(f[2])))


def xoay_trong_shot(q, s, m):
    """độ người quay mặt giữa đầu và cuối shot."""
    a, b = huong_mat(q, m, s['t0'] + .01), huong_mat(q, m, s['t1'] - .05)
    return 0 if a is None or b is None else abs((b - a + 180) % 360 - 180)


def mot_nguoi_gan(q, s, k, trong=None):
    """cỡ cận/trung, chủ thể là đúng 1 người: không có trục 2 người để vượt, máy được ra phía mặt dù qua vạch trục cảnh (QĐ19)."""
    ng = [m for m in k['ct'] if not m.startswith('vat:')]
    return k['co'] in ('can', 'trung') and len(ng) == 1 and ng[0] not in T.PV.NHOM and (trong is None or sum(1 for x, v in trong.items() if v and x not in T.PV.NHOM) <= 1)


def m3(q, s, k):
    """điểm phạt mặt chủ thể chính lệch máy > 45° (V4.2 SM-039), chỉ cỡ cận/trung. Người quay mặt ≥ 60° trong shot thì chấm ở cuối (QĐ20)."""
    m = chinh_cua(k)
    if k['co'] not in ('can', 'trung') or not m: return 0
    moc = (s['t1'] - .05,) if xoay_trong_shot(q, s, m) >= 60 else (s['t0'] + .01, s['t1'] - .05)
    return sum(1 for t in moc if (goc_mat(q['n'], m, t, k) or 0) > 45)


def ve_mat(q, s, k, phia_z):
    """xoay máy quanh điểm ngắm ra trước mặt chủ thể chính, lệch 3/4 (30°) để không nhìn thẳng ống kính, giữ khoảng cách.
    Hướng mặt lấy ở cuối shot nếu người quay ≥ 60° trong shot, không thì trung bình đầu+cuối. Một người cận/trung được qua vạch trục cảnh (QĐ19); còn lại giữ vạch."""
    m = chinh_cua(k); xs = xoay_trong_shot(q, s, m) >= 60
    try: ff = [TV.dang(q['n'], m, t)['mat'] for t in ((s['t1'] - .05,) if xs else (s['t0'] + .01, s['t1'] - .05))]
    except Exception: return k
    fx, fz = sum(float(f[0]) for f in ff), sum(float(f[2]) for f in ff)
    if math.hypot(fx, fz) < 1e-6: return k
    D = math.hypot(k['x'] - k['tx'], k['z'] - k['tz']); a0 = math.atan2(fx, fz); tu_do = mot_nguoi_gan(q, s, k)
    ung = []
    for da in sorted(range(-90, 91, 5), key=lambda d: (abs(abs(d) - 30), -d)):
        a = a0 + math.radians(da); x, z = k['tx'] + D * math.sin(a), k['tz'] + D * math.cos(a)
        if tu_do or z > phia_z + .5: ung.append((abs(abs(da) - 30), -z, da, x, z))
    if not ung: return k
    ung.sort(); _, _, da, x, z = ung[0]
    return dict(k, x=x, z=z, ly=k['ly'] + f'; máy ra trước mặt {m} lệch {da:+d}°' + (' (máy ngược, qua vạch trục cảnh: một người cận/trung)' if z <= phia_z else ''))


def tim_mat(c, q, s, k, svg, trong):
    """dò máy quanh hướng mặt chủ thể chính: lệch ±15..75° × khoảng cách ×0,7/1/1,4 × cao giữ/hạ ngang mặt (kiểu qua vai, SM-037),
    chấm (luật khung luat_sb + mặt về máy m3), lấy khung ít lỗi nhất; hoà thì giữ máy cũ. Giữ vạch trục trừ một người cận/trung (QĐ19)."""
    m = chinh_cua(k); xs = xoay_trong_shot(q, s, m) >= 60
    try: ff = [TV.dang(q['n'], m, t) for t in ((s['t1'] - .05,) if xs else (s['t0'] + .01, s['t1'] - .05))]
    except Exception: return k, svg, trong
    fx, fz = sum(float(f['mat'][0]) for f in ff), sum(float(f['mat'][2]) for f in ff); dy = sum(float(f['dau'][1]) for f in ff) / len(ff)
    if math.hypot(fx, fz) < 1e-6: return k, svg, trong
    diem = lambda kk: (LS.diem(kk)[0], m3(q, s, kk), LS.diem(kk)[1])   # luật khung trước, mặt về máy sau: không đổi che lấy mặt (QĐ21)
    tot = (diem(k), k, svg, trong); D0 = math.hypot(k['x'] - k['tx'], k['z'] - k['tz']); a0 = math.atan2(fx, fz)
    for da in (30, -30, 15, -15, 45, -45, 60, -60, 75, -75):
        for r in (1, .7, 1.4):
            for thap in (False, True):
                a = a0 + math.radians(da); D = D0 * r; x, z = k['tx'] + D * math.sin(a), k['tz'] + D * math.cos(a)
                y = dy - .1 if thap else k['ty'] + (k['y'] - k['ty']) * r
                k2 = dict(k, x=x, y=y, z=z)
                if z <= c['phia_z'] and not mot_nguoi_gan(q, s, k2): continue
                sv2, tr2 = khung(c, q, k2, T.D.o)
                if z <= c['phia_z'] and not mot_nguoi_gan(q, s, k2, tr2): continue
                d2 = diem(k2)
                if d2 < tot[0]:
                    k2['ly'] = k['ly'] + f'; máy ra trước mặt {m} lệch {da:+d}°' + (f', khoảng cách x{r}' if r != 1 else '') + (', hạ ngang mặt' if thap else '') + (' (máy ngược qua vạch trục cảnh: một người cận/trung)' if z <= c['phia_z'] else '')
                    tot = (d2, k2, sv2, tr2)
                if not tot[0][0] and not tot[0][1] and tot[0][2] <= -.05: return tot[1:]
    return tot[1:]


def khung_may(c, q, s, k, o):
    """khung ở giờ k['t']; máy chạy (may_p1 / may_t1 của layout.json) thì vẽ ở mốc tương ứng của shot, k giữ nguyên p, t gốc (luat_may ghi lại đúng p, p1)."""
    if k.get('may_p1') is None: return khung(c, q, k, o)
    g0 = {a: k[a] for a in ('x', 'y', 'z', 'tx', 'ty', 'tz', 'fov')}; k.update(LY.may_tai(k, max(0., min(1., (k['t'] - s['t0']) / ((s['t1'] - s['t0']) or 1)))))
    try: return khung(c, q, k, o)
    finally: k.update(g0)


def ong_trong(c, q, s, k):
    """ống trống của máy layout (SM-030): tia máy → điểm ngắm xuyên khối cứng / người khác -> ['bị che: X', ...] (luat_may M5 đọc đúng chữ 'bị che').
    Máy chạy (may_p1 / may_t1) đo ở đầu, giữa, cuối shot; chỗ chỉ bị che từ giữa / cuối thì ghi kèm '(giữa shot)' / '(cuối shot)'."""
    try: ct = MN.chu_the(c, q, s, T.D.o, T.PV.NHOM)
    except Exception: ct = []
    dai = max(0., s['t1'] - s['t0'] - .02); ra = {}
    for r, nhan in ((0., ''), (.5, ' (giữa shot)'), (1., ' (cuối shot)')):
        if r and k.get('may_p1') is None: break
        g = LY.may_tai(k, r)
        for x in MN.che(c, q, s, T.D.o, T.PV.NHOM, T.ten_khoi, (g['x'], g['y'], g['z']), (g['tx'], g['ty'], g['tz']), ct, t=s['t0'] + .01 + r * dai): ra.setdefault(x, nhan)
    return [x + n for x, n in ra.items()]


_LAY = {}; _CA = {}
CHEAT_TOI_DA = LY.CHEAT_TOI_DA   # SM-025: dời người tối đa 1,0 stud (+ dung sai LY.CHEAT_DUNG_SAI), kiểm bằng LY.kiem_cheat


def cheat_an():
    """{shot: (cheat, an)}: hàm chung ở layout.cheat_an (một nguồn hình với phát thử), nhớ kết quả trong tiến trình."""
    if 'x' not in _CA: _CA['x'] = LY.cheat_an(TAP)
    return _CA['x']


def ap_cheat_an(k, q, s, c):
    """đưa cheat / an của layout vào k (k['cheat'], k['an']) và trả lỗi: cheat dời > 1,0 stud (SM-025), cheat không phải vai trong câu, an không phải khối của cảnh."""
    ch, an = cheat_an().get(s['shot'], ({}, [])); L = []; ma = {v['ma'] for v in q['vai']}; ten = {b[0] for b in c['khoi']} | {re.sub(r'_[VDCGS]$', '', b[0]) for b in c['khoi']}
    k['cheat'] = {}
    for m, d in ch.items():
        try: v = [float(a) for a in d]; assert len(v) == 3
        except (TypeError, ValueError, AssertionError): L.append(f'câu {q["n"]} shot {s["shot"]}: cheat {m} phải là [dx, dy, dz]'); continue
        if m not in ma: L.append(f'câu {q["n"]} shot {s["shot"]}: cheat {m} không phải vai trong câu'); continue
        ok, dl = LY.kiem_cheat(v)
        if not ok: L.append(f'câu {q["n"]} shot {s["shot"]}: cheat {m} dời {dl:.2f} stud, quá {CHEAT_TOI_DA} (SM-025), bỏ'); continue   # cùng hành vi với phát thử: vượt thì bỏ
        k['cheat'][m] = v
    k['an'] = [str(a) for a in an]
    for a in k['an']:
        if a not in ten: L.append(f'câu {q["n"]} shot {s["shot"]}: an "{a}" không phải khối của cảnh {q["noi"]} (SM-026)')
    return L


def nguon_may():
    """{shot: May} từ layout.json; None khi chạy máy nháp (--nhap). Thiếu / sai khuôn layout.json thì dừng, không tự tính máy."""
    if 'x' not in _LAY: _LAY['x'] = None if __import__('proxy').may_nhap(TAP, sys.argv) else LY.doc_hoac_dung(TAP)
    return _LAY['x']


def dung(chi=None):
    """-> danh sách shot đã vẽ và danh sách lỗi. Máy lấy NGUYÊN từ layout.json (nguon_may); khung vẽ một lần, không dò góc.
    chi: tập số shot cần dựng (Task 18c: bộ giải thử máy một shot chỉ dựng cửa sổ của nó); None = cả tập."""
    S, L = [], []; sh = [(q, s) for q in T.P['cau'] for s in q['shot']]; LAY = nguon_may(); nhap = LAY is None
    for j, (q, s) in enumerate(sh):
        if chi is not None and int(s['shot']) not in chi: continue
        c = T.CANH[q['noi']]; ke = [x['i'] for x in q['shot'] if x['i'] > s['i']]
        try: k = MN.may(c, q, s, T.D.o, T.PV.NHOM, T.ten_khoi, tranh=True, nhap=nhap)   # có layout: bỏ dò khung rộng (máy bị ghi đè ngay dưới; việc 1.1 giai đoạn 1)
        except Exception as ex:
            if nhap: raise
            k = dict(loi=[f'máy nháp lỗi: {ex}'], ct=[], co=s['co'])   # chế độ layout: máy nháp chỉ để lấy chủ thể / kiểu chạy, hỏng thì vẫn dựng từ layout
        loi = ' '.join(w[0] for w in q['tk'][s['i']:(min(ke) if ke else None)]); dai = s['t1'] - s['t0']
        if nhap and 'x' not in k: L.append(f'câu {q["n"]} shot {s["shot"]}: không dựng được máy'); continue
        if not nhap:   # máy của đạo diễn (layout.json): xét layout trước; máy nháp chỉ cho chủ thể (ct) và kiểu chạy (cd), bỏ mọi bước dò và sửa tay
            ly = LAY.get(s['shot'])
            if ly is None: L.append(f'câu {q["n"]} shot {s["shot"]}: layout.json không có shot này (6L)'); continue
            if 'x' not in k: k = dict(ct=[p for p in s['chu'].split('+') if p], co=ly.co, cd=s.get('cd', 'dung'), cao=0., goc=s.get('goc', 0), loi=[], ly='')   # máy nháp không dựng được (chủ thể lạ): chủ thể lấy theo dope
            k.update(x=ly.p[0], y=ly.p[1], z=ly.p[2], tx=ly.t[0], ty=ly.t[1], tz=ly.t[2], fov=ly.fov, co=ly.co, ly=ly.ly_do, loi=[], may_p1=ly.p1, may_t1=ly.t1, may_keys=ly.keys)
            L += ap_cheat_an(k, q, s, c)   # bậc 1 (cheat dời người) + bậc 2 (an ẩn vật che), đọc từ layout.json
            k['loi'] = ong_trong(c, q, s, k)   # ống trống đo ở máy layout (M5 / SM-030)
        k['t'] = s['t0'] + .01; k['t1'] = s['t1']
        su = {} if not nhap else (_SB.get('sua_shot') or {}).get(str(s['shot']), {})   # sửa tay từng shot (tap_storyboard.json sua_shot, sau vòng Sonnet): t = phần shot lấy khung chính, may = chỉnh máy
        if 't' in su: k['t'] = s['t0'] + su['t'] * dai
        if nhap: bam_dau(q['n'], k)
        if su.get('nham_tay'):   # ngắm giữa các bàn tay ["ME:P", "TOI:P"], máy giữ hướng, cách 'cach' stud
            try:
                qs = [TV.tay(TV.dang(q['n'], x.split(':')[0], k['t']), x.split(':')[1])[0] for x in su['nham_tay']]; g = sum(qs) / len(qs)
                ux, uz = k['x'] - k['tx'], k['z'] - k['tz']; l = math.hypot(ux, uz) or 1; D = su.get('cach', 3.0)
                k.update(tx=float(g[0]), ty=float(g[1]), tz=float(g[2]), x=float(g[0]) + ux / l * D, y=float(g[1]) + D * .35, z=float(g[2]) + uz / l * D)
            except Exception as ex: L.append(f'câu {q["n"]} shot {s["shot"]}: sửa tay nham_tay lỗi {ex}')
        if su.get('may'): sua_may(k, su['may'])
        if su: k['ly'] += '; sửa tay: ' + su.get('ly', '')
        svg, trong = khung_may(c, q, s, k, T.D.o)
        if nhap and m3(q, s, k) and not (su.get('khoa') or su.get('may') or su.get('nham_tay')): k, svg, trong = tim_mat(c, q, s, k, svg, trong)   # 6L M3: mặt chủ thể chính về máy ≤ 45° (QĐ18, QĐ21)
        nguoi = [m for m in k['ct'] if m in trong]
        diem = lambda kk: (LS.diem(kk)[0], m3(q, s, kk), LS.diem(kk)[1])   # luật khung trước, mặt về máy sau (QĐ21)
        if nhap and nguoi and (diem(k)[0] or diem(k)[1]) and not su.get('khoa'):   # khung phạm luật máy (luat_sb): thử xoay / lại gần / lùi xa / nâng máy, lấy góc ít lỗi nhất
            tot = (diem(k), k, svg, trong); la_vat = all(m.startswith('vat:') for m in nguoi)
            thu = [(a, 1) for a in (20, -20, 40, -40, 60, -60, 90, -90)] + [(a, r) for r in (1.4, 1.8, 2.5, .7, -1.4, -.7, -2.5) for a in (0, 25, -25, 50, -50, 90, -90)]
            if any(m.startswith('vat:') for m in nguoi): thu += [(a, r) for r in (.55, .35, -.55, -.35) for a in (0, 30, -30, 60, -60, 120, -120, 180)]
            for dg, co in thu:
                g = math.radians(dg); cao = co < 0; co = abs(co); ux, uz = (k['x'] - k['tx']) * co, (k['z'] - k['tz']) * co; k2 = dict(k, x=k['tx'] + ux * math.cos(g) - uz * math.sin(g), z=k['tz'] + ux * math.sin(g) + uz * math.cos(g), y=k['ty'] + (math.hypot(ux, uz) * (1.6 if la_vat else .6) if cao else (k['y'] - k['ty']) * co))
                if k2['z'] <= c['phia_z'] and not la_vat and not mot_nguoi_gan(q, s, k2): continue   # đặc tả vật (insert) và một người cận/trung (QĐ19) không theo vạch trục cảnh
                sv2, tr2 = khung(c, q, k2, T.D.o)
                if k2['z'] <= c['phia_z'] and not la_vat and not mot_nguoi_gan(q, s, k2, tr2): continue   # máy ngược mà khung thấy thêm người: có trục 2 người, phải giữ vạch
                d2 = diem(k2)
                if d2 < tot[0]: tot = (d2, k2, sv2, tr2); k2['ly'] = k['ly'] + f'; máy xoay {dg:+d}°' + (f', khoảng cách x{co}' if co != 1 else '') + (', nâng máy' if cao else '') + ' cho khung đạt luật'
                if not d2[0] and not d2[1] and d2[2] <= -.05: break
            _, k, svg, trong = tot
        if not .595 <= dai <= 3.5: L.append(f'câu {q["n"]} shot {s["shot"]}: dài {dai:.2f} s')
        if j + 1 < len(sh) and abs(sh[j + 1][1]['t0'] - s['t1']) > .005: L.append(f'câu {q["n"]} shot {s["shot"]}: giờ không liền shot sau')
        for a in k['ct']:
            if a in trong and not trong[a]: L.append(f'câu {q["n"]} shot {s["shot"]}: chủ thể {a} ngoài khung')
        for x in k['loi']: L.append(f'câu {q["n"]} shot {s["shot"]}: {x}')
        S.append(dict(q=q, s=s, k=k, svg=svg, trong=trong, loi=loi, dai=dai))
    return S, L + list(dict.fromkeys(LOI_R6))


def doi_chung(S):
    q = S[0]['q']; s = dict(S[0]['s']); c = T.CANH[q['noi']]
    xa = MN.may(c, q, s, T.D.o, T.PV.NHOM, ep=(c['goc'][0] + 60, 3, 40)); xa['t'] = s['t0']; xa.update(tx=xa['x'] + 5, tz=xa['z'] + 5)   # máy quay ra ngoài cảnh
    v = next((z for z in S if any(a in z['trong'] for a in z['k']['ct'])), None); kq = [('có khung', all('<polygon' in z['svg'] for z in S))]
    if v: k = dict(v['k'], tx=v['k']['x'], tz=v['k']['z'] + 9, t=v['k']['t']); kq.append(('quay lưng thì chủ thể ngoài khung', not any(khung(T.CANH[v['q']['noi']], v['q'], k, T.D.o)[1].get(a) for a in v['k']['ct'])))
    if v:   # tường giả chắn giữa máy và chủ thể: đo điểm ảnh phải báo chủ thể không thấy
        k = v['k']; mx, mz = (k['x'] + k['tx']) / 2, (k['z'] + k['tz']) / 2; c2 = dict(T.CANH[v['q']['noi']]); doc_x = abs(k['tx'] - k['x']) > abs(k['tz'] - k['z'])   # tường vuông góc trục chính của đường ngắm (máy nhìn dọc x thì tường mỏng theo x), để luôn cắt đường ngắm
        y1 = max(40, k['y'], k['ty']) + 5   # máy cao (vd nhìn xuống từ y 86) thì tia qua giữa cao hơn 40: tường phải phủ tới trên đường ngắm
        c2['khoi'] = list(c2['khoi']) + [('TUONG_GIA', 'cung', mx - .2, mx + .2, -1, y1, mz - 30, mz + 30) if doc_x else ('TUONG_GIA', 'cung', mx - 30, mx + 30, -1, y1, mz - .2, mz + .2)]
        kq.append(('tường chắn thì chủ thể bị che', not any(khung(c2, v['q'], k, T.D.o)[1].get(a) for a in k['ct'])))
    return kq


def so_do_may(z, vt):
    """sơ đồ nhìn từ trên (120×120): máy là tam giác + nón góc ngang, người là chấm có chữ đầu tên, nét đứt là trục giữa 2 người đầu."""
    k = z['k']; ng = math.atan(math.tan(math.radians(k['fov'] / 2)) * 9 / 16)
    P = [(float(k['x']), float(k['z'])), (float(k['tx']), float(k['tz']))] + [p for p in vt.values()]
    cx, cz = sum(p[0] for p in P) / len(P), sum(p[1] for p in P) / len(P); r = max(2.5, max(math.hypot(p[0] - cx, p[1] - cz) for p in P) * 1.25)
    q = lambda x, y: (60 + (x - cx) / r * 52, 60 + (y - cz) / r * 52)
    a = math.atan2(float(k['tz']) - float(k['z']), float(k['tx']) - float(k['x'])); mx, my = q(float(k['x']), float(k['z'])); L = 40
    o = f'<svg viewBox="0 0 120 120" width="120" height="120" role="img" aria-label="sơ đồ máy shot {z["s"]["shot"]}"><rect width="120" height="120" rx="6" fill="#10171c"/>'
    o += f'<path d="M{mx:.1f},{my:.1f} L{mx + L * math.cos(a - ng):.1f},{my + L * math.sin(a - ng):.1f} L{mx + L * math.cos(a + ng):.1f},{my + L * math.sin(a + ng):.1f}Z" fill="#e0a030" fill-opacity=".18" stroke="#e0a030" stroke-opacity=".5"/>'
    ds = list(vt.items())
    if len(ds) > 1: (x1, y1), (x2, y2) = q(*ds[0][1]), q(*ds[1][1]); o += f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="#8fa3b0" stroke-dasharray="3 3"/>'
    for m, p in ds:
        x, y = q(*p); o += f'<circle cx="{x:.1f}" cy="{y:.1f}" r="6" fill="{TR.MAU.get(m, "#888")}"/><text x="{x:.1f}" y="{y + 3:.1f}" font-size="8" text-anchor="middle" fill="#000">{e(T.VI.get(m, m)[:2])}</text>'
    o += f'<path d="M{mx + 7 * math.cos(a):.1f},{my + 7 * math.sin(a):.1f} L{mx + 5 * math.cos(a + 2.4):.1f},{my + 5 * math.sin(a + 2.4):.1f} L{mx + 5 * math.cos(a - 2.4):.1f},{my + 5 * math.sin(a - 2.4):.1f}Z" fill="#e0a030"/></svg>'
    return o


def truc_may(S):
    """Máy 6L (layout.json) vẽ trên hình chiếu trục đo của Bối cảnh, MỖI SHOT MỘT HÌNH (V4.2 SM-021, SM-190, LO-097: máy quay bằng trục đo): chân máy, tia ngắm, nón góc ngang trên mặt đất.
    Một nguồn (SM-155): chỗ đứng từ canh.json, máy từ đúng danh sách shot S của storyboard (= layout.json). Nón xanh = máy đạt; đỏ = còn NẶNG; cam ghi chú = chấp nhận.
    data-shot là số shot trong layout.json / dope_sheet.json."""
    import json as _j
    f = T.O / 'kiem/may/luat.json'; R = _j.loads(f.read_text(encoding='utf8')) if f.exists() else []
    SO = {m: {t: i + 1 for i, t in enumerate(T.mat_bang(m, c)[1])} for m, c in T.CANH.items()}; o = []
    for z in S:
        q, s, k = z['q'], z['s'], z['k']; n = q['n']; sh = s['shot']; lz = [x for x in R if x['shot'] == sh]
        nang = [x['loi'] for x in lz if x['muc'] == 'NANG']; cn = [x for x in lz if x['muc'] == 'CHAP_NHAN']
        kk = dict(k, xa=math.hypot(float(k['tx']) - float(k['x']), float(k['tz']) - float(k['z'])) or 1, loi=nang)
        dong = (f'<b>máy = shot {sh}</b> · {e(T.CO[k["co"]])}, FOV {float(k["fov"]):g}° · ({float(k["x"]):.1f}; {float(k["y"]):.1f}; {float(k["z"]):.1f}) → ({float(k["tx"]):.1f}; {float(k["ty"]):.1f}; {float(k["tz"]):.1f})'
                + (f' <span class="do">NẶNG: {e("; ".join(nang))}</span>' if nang else '') + (f' <span class="cn">chấp nhận: {e(cn[0].get("ly_do", ""))}</span>' if cn else ''))
        svg = TR.hinh(T.CANH, T.P, T.PV.NHOM, T.VI, T.ten_khoi, q['noi'], [n], SO[q['noi']], may=[kk])
        o.append(f'<figure class="tm" data-shot="{sh}"><figcaption><b>Shot {sh}</b> · câu {n} · {e(T.CANH[q["noi"]]["ten"])}</figcaption>{svg}<p>{dong}</p></figure>')
    return ('<style>.tmw{display:grid;grid-template-columns:repeat(auto-fill,minmax(420px,1fr));gap:18px;margin:12px 0 24px}.tm{margin:0;border:1px solid #2b3a44;border-radius:6px;padding:8px}.tm svg{width:100%;height:auto}.tm p{font-size:.8rem;margin:6px 0 0}.tm .cn{color:#ff9a4d}.tm .do{color:#f2717f}</style>'
            '<h3>Máy 6L trên trục đo, từng shot</h3><p>Mỗi hình là trục đo của Bối cảnh: khối, người ở mốc, vạch đỏ đứt là trục cảnh. Máy vẽ bằng chân máy + tia ngắm + nón góc ngang trên mặt đất; mỗi shot một hình, số shot theo dope_sheet.json / layout.json. Nón xanh là máy đạt; đỏ là còn lỗi NẶNG; dòng cam là lỗi đã chấp nhận có lý do.</p>'
            f'<div class="tmw">{"".join(o)}</div>')


def bang_may(S, L):
    """the/layout.html: bảng duyệt máy quay từng shot (V4.2 SM-006: cảnh / giây / lời / cỡ cảnh / trong khung có gì) + sơ đồ máy nhìn từ trên + phía trục."""
    hang, truoc, nhay = [], {}, 0
    for z in S:
        k, s, q = z['k'], z['s'], z['q']; cn = q['n']; vt = {}
        for m, t_ in z['trong'].items():
            if not t_: continue   # chỉ người thấy trong khung (trục và sơ đồ)
            try: d = TV.dang(cn, m, k['t'])['dau']; vt[m] = (float(d[0]), float(d[2]))
            except Exception: pass
        ng = [m for m in k['ct'] if not m.startswith('vat:')]; vat = [T.viet(m[4:]) for m in k['ct'] if m.startswith('vat:')]
        cap = sorted(m for m in vt if m not in T.PV.NHOM)[:2]; ben = '—'   # trục 180° nối hai NGƯỜI; nhóm (cả ngõ) là nền rải quanh, tâm nhóm không phải một đầu trục (QĐ17)
        if len(cap) == 2:
            (ax, az), (bx, bz) = vt[cap[0]], vt[cap[1]]; sg = (bx - ax) * (float(k['z']) - az) - (bz - az) * (float(k['x']) - ax)
            ben = ('bên A' if sg > 0 else 'bên B') + f' trục {T.VI.get(cap[0], cap[0])}–{T.VI.get(cap[1], cap[1])}'; kh = (q['noi'], tuple(cap))
            if kh in truoc and truoc[kh] != (sg > 0) and truoc.get('_cau') == cn: ben = '⚠ ĐỔI BÊN: ' + ben; nhay += 1
            truoc[kh] = sg > 0
        truoc['_cau'] = cn
        su = (_SB.get('sua_shot') or {}).get(str(s['shot'])); loi = [x.split(': ', 1)[-1] for x in L if x.startswith(f'câu {cn} shot {s["shot"]}:')]
        ghi = e(k.get('ly', '')) + (f'<br><b>Sửa tay:</b> {e(su.get("ly", ""))}' if su else '') + (f'<br><span class="do">{e("; ".join(loi))}</span>' if loi else '')
        hang.append(f'<tr><td><b>{s["shot"]}</b><br>câu {cn}<br>{s["t0"]:.2f}–{s["t1"]:.2f} s</td><td class="cy">{e(z["loi"])}</td><td>{e(T.CO[k["co"]])}<br>FOV {k["fov"]:g}°<br>{CC.get(k["cd"], k["cd"])}</td>'
                    f'<td>({float(k["x"]):.1f}; {float(k["y"]):.1f}; {float(k["z"]):.1f})<br>→ ({float(k["tx"]):.1f}; {float(k["ty"]):.1f}; {float(k["tz"]):.1f})</td>'
                    f'<td>{e(", ".join(T.VI.get(m, m) for m in ng) or "—")}<br><small>thấy: {e(", ".join(T.VI.get(m, m) for m, t_ in z["trong"].items() if t_) or "không người")}</small></td><td>{e(", ".join(vat) or "—")}</td><td>{e(ben)}</td><td>{so_do_may(z, vt)}</td><td><small>{ghi}</small></td></tr>')
    r = ('<style>.bm{overflow-x:auto}.bm table{border-collapse:collapse;font-size:.82rem;min-width:1100px}.bm th,.bm td{border:1px solid #2b3a44;padding:4px 6px;vertical-align:top}.bm th{position:sticky;top:0;background:#16212a}.bm .cy{font-style:italic;max-width:220px}.bm .do{color:#f2717f}.bm svg{display:block}</style>'
         f'<p><b>Bảng duyệt máy quay, {len(S)} shot.</b> Mỗi hàng là một shot: giờ, lời, cỡ cảnh và FOV (lens kit dọc 9:16: đặc tả 20 · cận 30 · trung 45 · rộng 65), vị trí máy → điểm ngắm (stud), người và vật phải thấy, máy đứng bên nào của trục hai người, sơ đồ nhìn từ trên (tam giác vàng là máy, nón là góc ngang, chấm là người, nét đứt là trục). '
         f'Máy đã chốt theo layout 6L (luật máy M1–M6, dáng thật của Thử vai). Đổi bên trục trong cùng câu: <b>{nhay}</b> chỗ. Khung vẽ của từng shot xem ở thẻ Storyboard.</p>'
         '<div class="bm"><table><tr><th>Shot</th><th>Lời</th><th>Cỡ, FOV, máy chạy</th><th>Máy → ngắm</th><th>Người trong khung</th><th>Vật phải thấy</th><th>Phía trục</th><th>Sơ đồ</th><th>Ghi chú</th></tr>' + ''.join(hang) + '</table></div>') + truc_may(S)
    (T.O / 'the/layout.html').write_text(r, encoding='utf8', newline='\n'); print('the/layout.html', len(r) // 1024, 'KB,', nhay, 'chỗ đổi bên trục trong câu')


def anh_khung(S):
    """số đo SM-070: kiem_anh.do_nhieu (ve3d, lưới Gà R6; bộ nhớ theo băm hình học, song song) -> z['k']['_anh']; ảnh mỗi shot: three.js (chup_3d, người Gà R6 có mặt + áo/quần như
    thử vai / phát thử) ở mốc giữa 50%, cùng máy với số đo (kiem_anh.may_giua) -> z['anh'] (PIL). Ảnh cũng có bộ nhớ (kiem_anh.anh_nhieu): chỉ chụp lại shot đổi (HD-011)."""
    import kiem_anh as KA
    kq = KA.do_nhieu(S)
    for i, z in enumerate(S): z['k']['_anh'] = kq[i]
    print('storyboard:', KA.dong_tk())
    for i, im in KA.anh_nhieu(S).items(): S[i]['anh'] = im
    print(f'storyboard: ảnh {KA.TK_ANH["tong"]} khung: {KA.TK_ANH["trung"]} lấy từ bộ nhớ, {KA.TK_ANH["truot"]} chụp lại ({KA.TK_ANH["s"]:.1f} s)')


def anh_html(z):
    import base64, io
    b = io.BytesIO(); z['anh'].save(b, 'WEBP', quality=75, method=4)
    return f'<img class="sb" data-mo-hinh="ga_r6" alt="Khung shot {z["s"]["shot"]}" width="{z["anh"].width}" height="{z["anh"].height}" src="data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()}">'


def main():
    S, L = dung(); dc = doi_chung(S); print('storyboard nháp:', len(S), 'khung,', len(L), 'chỗ cần xem', *L, sep='\n  '); print('đối chứng', sum(b for _, b in dc), '/', len(dc), [t for t, b in dc if not b])
    if not all(b for _, b in dc): sys.exit(1)
    anh_khung(S)
    r = '<style>.sbl{display:grid;grid-template-columns:repeat(auto-fill,minmax(160px,1fr));gap:14px}.sbl figure{margin:0;min-width:0}.sbl img{width:100%;height:auto;display:block;border-radius:4px}.sbl figcaption{font-size:.85rem;margin-top:4px}.sbl .cy{font-style:italic}.sbl .do{color:#f2717f}.sbd summary{cursor:pointer;font-weight:600;padding:6px 0}</style>'
    r += f'<p><b>BẢN NHÁP.</b> {len(S)} khung, mỗi shot một ảnh chụp three.js từ máy trong layout.json (một nguồn máy). <b>Người là Gà R6</b> (như thử vai, phát thử: 6 phần, áo/quần vẽ, cỡ theo tuổi) có mặt Tuan Emotion Face thật theo nhịp, dáng lấy từ máy động tác ở đúng giây giữa shot. Ảnh không có ánh sáng, chất liệu và nền xa như ảnh Studio thật.</p><p>Máy soát: độ dài shot 0,6–3,5 giây, giờ liền nhau, chủ thể trong khung, máy không bị che. <b>{len(L)} chỗ cần xem</b>' + (': ' + e('; '.join(T.viet(x) for x in L)) if L else '') + '.</p><p>Giờ là giờ ước 4,9 tiếng/giây. Chưa có nút duyệt.</p>'
    for a, b in T.DOAN:
        ds = [z for z in S if a <= z['q']['n'] <= b]; r += f'<details class="sbd"{" open" if a == 1 else ""}><summary>Câu {a}–{b}: {len(ds)} shot</summary><div class="sbl">'
        for i, z in enumerate(ds):
            k, s = z['k'], z['s']; ai = ', '.join(T.VI.get(m, m) for m, t in z['trong'].items() if t) or 'không có người'; do = [x for x in L if x.startswith(f'câu {z["q"]["n"]} shot {s["shot"]}:')]
            sau = ds[i + 1]['k'] if i + 1 < len(ds) else None; noi = 'hết đoạn' if not sau else ('cắt sang ' + T.CO[sau['co']] + ' ' + ', '.join(T.VI.get(m, T.viet(m.replace('vat:', ''))) for m in sau['ct']))
            r += f'<figure>{anh_html(z)}<figcaption><b>Shot {s["shot"]}, câu {z["q"]["n"]}</b> · {s["t0"]:.2f}–{s["t1"]:.2f} s ({z["dai"]:.2f} s)<br><span class="cy">{e(z["loi"])}</span><br>{e(T.CO[k["co"]])} {e(", ".join(T.VI.get(m, T.viet(m.replace("vat:", ""))) for m in k["ct"]))}, {CC.get(k["cd"], k["cd"])}. Trong khung: {e(ai)}.<br>{e(k["ly"])}. Nối: {e(noi)}.' + (f'<br><span class="do">{e("; ".join(T.viet(x.split(": ", 1)[1]) for x in do))}</span>' if do else '') + '</figcaption></figure>'
        r += '</div></details>'
    (T.O / 'the/storyboard.html').write_text(r, encoding='utf8', newline='\n'); print('the/storyboard.html', len(r) // 1024, 'KB')
    bang_may(S, L)


if __name__ == '__main__': main()
