"""Hình chiếu trục đo vẽ từ canh.json; may=... thì vẽ thêm máy quay nháp. phan_vai_the.py gọi, file này không ghi gì."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu as _dl   # code chung: dữ liệu ở thư mục tập TAP
import html, json, math, re
e = html.escape
CA, SA = math.cos(math.radians(22)), math.sin(math.radians(22)); CP, SP = math.cos(math.radians(38)), math.sin(math.radians(38))
def _hs():
    f = TAP / 'nguon/ho_so.json'
    d = json.loads(f.read_text(encoding='utf8')) if f.exists() else []
    return d['vai'] if isinstance(d, dict) else d


_BANG = ['#ffd25a', '#ff8a3d', '#6fb7ff', '#d59bff', '#7bd88f', '#f29bb2', '#a9bac6']   # màu vẽ mặc định, xoay vòng theo thứ tự vai trong Hồ sơ
_H = _hs()
MAU = {v['ma']: _BANG[i % len(_BANG)] for i, v in enumerate(_H)} | _dl('phan_vai_truc', {}).get('MAU', {})   # tap_phan_vai_truc.json khoá MAU đè nếu có
CAO = {v['ma']: 3.6 for v in _H if (v.get('dang') or [''])[0] == 'tre_em'} | _dl('phan_vai_truc', {}).get('CAO', {})   # vai dáng trẻ em cao 3,6 stud, vai khác dùng chiều cao mặc định của nơi gọi


def iso(x, y, z): return x * CA + z * SA, (-x * SA + z * CA) * SP - y * CP
def sau(x, z): return -x * SA + z * CA
def toi(h, k): h = h.lstrip('#'); return '#' + ''.join(f'{min(255, int(int(h[i:i + 2], 16) * k)):02x}' for i in (0, 2, 4))


def xep(vat):
    """thứ tự vẽ: cái khuất vẽ trước (xét theo chiều sâu z rồi ngang x của từng cặp)."""
    def truoc(a, b):
        A, B = a[2], b[2]
        if (a[0] < -1e8) != (b[0] < -1e8): return a[0] < -1e8
        p, q = A[3] <= B[2] or A[0] >= B[1], B[3] <= A[2] or B[0] >= A[1]
        return p and not q
    con, ra = sorted(vat, key=lambda q: q[0]), []
    while con: k = next((a for a in con if not any(truoc(b, a) for b in con if b is not a)), con[0]); con.remove(k); ra.append(k[1])
    return ra


def vai_moc(P, m, cau, NHOM):
    """mốc -> các vai đứng ở đó, trong các câu đưa vào; và các đường đi."""
    r, di = {}, set()
    for q in P['cau']:
        if q['noi'] != m or q['n'] not in cau: continue
        for v in q['vai']:
            ds = [g[0] for g in NHOM[v['ma']]] if v['ma'] in NHOM else [t for t in (v['tu_moc'], v['den_moc']) if t]
            for t in ds: r.setdefault(t, {})[v['ma']] = 1
            if v['den_moc']: di.add((v['ma'], v['tu_moc'], v['den_moc']))
    return r, di


def hinh(canh, P, NHOM, VI, ten_khoi, m, cau, so, du=False, bo=None, may=None):
    """so: mốc -> số trên mặt bằng. du: thêm chấm xám cho mốc chưa ai dùng. bo: tên khối cố ý bỏ (đối chứng)."""
    c = canh[m]; gx = c['goc'][0]; x0, x1, z0, _ = c['hop']; z1 = c['phia_z'] + 5; o_, di = vai_moc(P, m, cau, NHOM); mk = c['mark']
    goc = [iso(x - gx, 0, z) for x in (x0, x1) for z in (z0, z1)]; u0 = min(p[0] for p in goc); S = 680 / (max(p[0] for p in goc) - u0)
    I = lambda x, y, z: (lambda p: ((p[0] - u0) * S + 10, p[1] * S))(iso(x - gx, y, z)); pts = lambda *a: ' '.join(f'{x:.0f},{y:.0f}' for x, y in a)
    r, vat, nhan, ys = '', [], [], []
    def ghi(*a): ys.extend(y for _, y in a); return pts(*a)
    for b in c['khoi']:
        if b[0] == bo: continue
        t, loai, a0, a1, y0, y1, d0, d1 = b[:8]; mau = b[8] if len(b) > 8 else '55636d'; g = e(ten_khoi(t))
        if loai == 'nen': r += f'<polygon data-vat="{t}" points="{ghi(I(a0, 0, d0), I(a1, 0, d0), I(a1, 0, min(d1, z1)), I(a0, 0, min(d1, z1)))}" fill="#22303a" stroke="#3a4b57"><title>{g}</title></polygon>'; continue
        f = [(ghi(I(a0, y1, d0), I(a1, y1, d0), I(a1, y1, d1), I(a0, y1, d1)), 1.15), (ghi(I(a0, y0, d1), I(a1, y0, d1), I(a1, y1, d1), I(a0, y1, d1)), .85), (ghi(I(a0, y0, d0), I(a0, y0, d1), I(a0, y1, d1), I(a0, y1, d0)), .6)]
        s = f'<g data-vat="{t}"><title>{g}</title>' + ''.join(f'<polygon points="{p}" fill="{toi(mau, k)}" stroke="#10181d" stroke-width=".6"/>' for p, k in f) + '</g>'
        # vật dẹt sát đất vẽ trước; nhà và vách (cao, ở sau) vẽ theo chiều sâu
        vat.append((-1e9 if y1 <= .3 else sau((a0 + a1) / 2 - gx, d1), s, (a0, a1, d0, d1)));
        if not t.startswith('CUA_'): nhan.append((1, *I((a0 + a1) / 2, y1 if y1 < 7 else (y0 + y1) / 2 + 1, (d0 + d1) / 2 if y1 < 7 else d1), ten_khoi(t), '#dfe7ec'))
    y = I(x0, 0, c['phia_z']); z = I(x1, 0, c['phia_z']); r += f'<line x1="{y[0]:.0f}" y1="{y[1]:.0f}" x2="{z[0]:.0f}" y2="{z[1]:.0f}" stroke="#f2717f" stroke-dasharray="9 6"/>'
    for v, a, b in sorted(di): p, q = I(mk[a][0], 0, mk[a][1]), I(mk[b][0], 0, mk[b][1]); r += f'<line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{q[0]:.0f}" y2="{q[1]:.0f}" stroke="{MAU[v]}" stroke-width="2.5" stroke-dasharray="4 5"/>'
    nhom_da = set()
    for t in sorted(o_, key=lambda t: mk[t][0]):
        x, zz, hx, hz = mk[t]; ai = list(o_[t]); h = 5 if any(v not in CAO for v in ai) else 3.6; mau = MAU[ai[0]]; p, q = I(x, 0, zz), I(x, h, zz); d = I(x + hx * 2.2, 0, zz + hz * 2.2); L = math.hypot(d[0] - p[0], d[1] - p[1]) or 1; ux, uy = (d[0] - p[0]) / L, (d[1] - p[1]) / L; w = .55 * S; ys.extend((p[1] + 6, q[1] - 6))
        s = f'<g data-moc="{t}"><ellipse cx="{p[0]:.0f}" cy="{p[1]:.0f}" rx="{w:.1f}" ry="{w * .55:.1f}" fill="{toi(mau, .5)}"/><rect x="{p[0] - w:.1f}" y="{q[1]:.0f}" width="{2 * w:.1f}" height="{p[1] - q[1]:.0f}" rx="3" fill="{mau}" stroke="#10181d"/><line x1="{p[0]:.0f}" y1="{p[1]:.0f}" x2="{d[0]:.0f}" y2="{d[1]:.0f}" stroke="#fff" stroke-width="2"/><polygon points="{pts((d[0] + ux * 5, d[1] + uy * 5), (d[0] - uy * 4, d[1] + ux * 4), (d[0] + uy * 4, d[1] - ux * 4))}" fill="#fff"/></g>'
        vat.append((sau(x - gx, zz), s, (x - .1, x + .1, zz - .1, zz + .1))); ten = ', '.join(VI[v] for v in ai)
        if ai[0] in NHOM and len(ai) == 1: ten = '' if ai[0] in nhom_da else ten; nhom_da.add(ai[0])
        nhan.append((0, q[0], q[1] - 3, f'{so[t]} {ten}'.strip(), mau))
    if du:
        for t in mk:
            if t not in so: p = I(mk[t][0], 0, mk[t][1]); r += f'<circle data-moc="{t}" cx="{p[0]:.0f}" cy="{p[1]:.0f}" r="3" fill="#7d8c97"><title>{t}: chưa ai dùng</title></circle>'
    r += ''.join(xep(vat)); ow = []   # đặt tên: người trước, vật sau; đụng thì dời lên
    for k, x, y, t, mau in sorted(nhan, key=lambda q: (q[0], q[1])):
        fs = 18 if k == 0 else 15; w = len(t) * fs * .54 + 6; x_ = min(max(x, w / 2 + 2), 698 - w / 2); yy = y
        while any(abs(x_ - a) < (w + b) / 2 and abs(yy - j) < 20 for a, j, b in ow): yy -= 3
        ow.append((x_, yy, w)); ys.append(yy - 18)
        if y - yy > 8: r += f'<line x1="{x:.0f}" y1="{y:.0f}" x2="{x_:.0f}" y2="{yy + 3:.0f}" stroke="{mau}" stroke-opacity=".6"/>'
        r += f'<text x="{x_:.0f}" y="{yy:.0f}" font-size="{fs}" fill="{mau}" text-anchor="middle" stroke="#10181d" stroke-width="4" paint-order="stroke" data-nhan="{x_:.0f},{yy:.0f},{w:.0f}">{e(t)}</text>'
    xs = [0, 700]
    for i, k in enumerate(may or []):   # máy nháp: chân máy, tia ngắm, vùng thấy trên mặt đất
        if 'x' not in k: continue
        mau = '#f2717f' if k['loi'] else '#7fe3ff'; C, G, T = I(k['x'], k['y'], k['z']), I(k['x'], 0, k['z']), I(k['tx'], k['ty'], k['tz']); a = math.atan2(k['tx'] - k['x'], k['tz'] - k['z']); h = math.radians(k['fov'] / 2)
        M = [I(k['x'] + k['xa'] * math.sin(a + q) / math.cos(h), 0, k['z'] + k['xa'] * math.cos(a + q) / math.cos(h)) for q in (-h, h)]
        r += f'<g data-may="{i + 1}"><polygon points="{pts(G, *M)}" fill="{mau}" fill-opacity=".10" stroke="{mau}" stroke-opacity=".5" stroke-dasharray="3 4"/><line x1="{G[0]:.0f}" y1="{G[1]:.0f}" x2="{C[0]:.0f}" y2="{C[1]:.0f}" stroke="{mau}" stroke-width="2"/><line x1="{C[0]:.0f}" y1="{C[1]:.0f}" x2="{T[0]:.0f}" y2="{T[1]:.0f}" stroke="{mau}" stroke-width="1.5"/><rect x="{C[0] - 9:.0f}" y="{C[1] - 7:.0f}" width="18" height="14" rx="2" fill="{mau}" stroke="#10181d"/><text x="{C[0]:.0f}" y="{C[1] + 5:.0f}" font-size="12" font-weight="700" fill="#10181d" text-anchor="middle">{i + 1}</text></g>'
        xs += [C[0] - 14, C[0] + 14, G[0]]; ys += [C[1] - 12, G[1] + 6]
    d = max(ys) + 24; r += f'<line x1="12" y1="{d:.0f}" x2="{12 + 10 * CA * S:.0f}" y2="{d - 10 * SA * SP * S:.0f}" stroke="#e9eff2" stroke-width="3"/><text x="{20 + 10 * CA * S:.0f}" y="{d:.0f}" fill="#e9eff2" font-size="15">thước 10 stud</text>'
    a = min(ys) - 8; vx, vw = min(xs) - 4, max(xs) - min(xs) + 8; return f'<svg class="td" viewBox="{vx:.0f} {a:.0f} {vw:.0f} {d + 14 - a:.0f}" role="img" aria-label="Trục đo {e(c["ten"])}, câu {", ".join(map(str, cau))}"><rect x="{vx:.0f}" y="{a:.0f}" width="{vw:.0f}" height="{d + 14 - a:.0f}" fill="#151f26"/>{r}</svg>'


def nhom_cau(P, m, NHOM, tran=5):
    """chia câu của một nơi thành nhóm liền nhau, mỗi nhóm không quá `tran` mốc riêng (không kể người nền)."""
    ra, cu = [], []
    for n in (q['n'] for q in P['cau'] if q['noi'] == m):
        rieng = lambda ds: [t for t, a in vai_moc(P, m, ds, NHOM)[0].items() if any(v not in NHOM for v in a)]
        if cu and (len(rieng(cu + [n])) > tran or n - cu[-1] > 3): ra.append(cu); cu = []
        cu = cu + [n]
    return ra + [cu]


def soat(canh, ds):
    """ds: nơi -> các hình. Mỗi hình đủ mọi khối, cả nơi đủ mọi mốc, tên không đè nhau."""
    L = []
    for m, c in canh.items():
        if not ds.get(m): L.append(f'{m}: không có trục đo'); continue
        for i, s in enumerate(ds[m]):
            k = re.findall(r'data-vat="(\w+)"', s)
            if sorted(k) != sorted(b[0] for b in c['khoi']): L.append(f'{m} hình {i + 1}: {len(k)} khối, canh.json {len(c["khoi"])}')
            q = [tuple(map(int, x.split(','))) for x in re.findall(r'data-nhan="([-\d,]+)"', s)]
            if any(abs(a[0] - b[0]) < (a[2] + b[2]) / 2 - 2 and abs(a[1] - b[1]) < 18 for j, a in enumerate(q) for b in q[:j]): L.append(f'{m} hình {i + 1}: tên đè nhau')
        k = set(re.findall(r'data-moc="(\w+)"', ''.join(ds[m])))
        if k != set(c['mark']): L.append(f'{m}: {len(k)} mốc, canh.json {len(c["mark"])}')
    return L
