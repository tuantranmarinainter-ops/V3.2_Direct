"""Mặt bằng + trục đo SVG. NGUỒN DUY NHẤT: b6/layout.json + b2/khoi_xam.json. Không khai toạ độ nào ở đây.
Mỗi máy, mỗi người mang data-* toạ độ thế giới VÀ điểm vẽ; kiem.py đọc lại SVG, chiếu ngược và so với layout."""
import html, json, math, pathlib
A, E = math.radians(32), math.radians(34)          # trục đo: quay 32°, nhìn xuống 34°
RX = (math.cos(A), 0, -math.sin(A)); UP = (-math.sin(A) * math.sin(E), math.cos(E), -math.cos(A) * math.sin(E)); HD = (math.sin(A) * math.cos(E), math.sin(E), math.cos(A) * math.cos(E))
MAU = dict(nen='#e9ebee', cung='#b9c0ca', xa='#d5d9df', vat='#c9ad82', nuoc='#8fc6e6')
cham = lambda u, v: sum(a * b for a, b in zip(u, v)); e = html.escape; f = lambda x: f'{x:.2f}'.rstrip('0').rstrip('.')


def mau(k): return '#%02x%02x%02x' % tuple(k['mau']) if k.get('mau') else MAU[k['loai']]


def nghieng(c, t): r = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; return '#%02x%02x%02x' % tuple(int(x * t) for x in r)


def ve(noi, canh, khoi, shots, vai, kieu, ten):
    """kieu: mat_bang | truc_do. shots: các shot của cảnh/câu."""
    x0, x1, z0, z1 = canh['hop']; z1 = max([z1] + [s['may'][k][2] + 1 for s in shots for k in ('p', 'p1')]); K = 12
    if kieu == 'mat_bang':
        P = lambda p: ((p[0] - x0) * K + 40, (p[2] - z0) * K + 60); W, H = (x1 - x0) * K + 80, (z1 - z0) * K + 120
    else:
        G = [(cham(RX, p), cham(UP, p)) for p in ((x, y, z) for x in (x0, x1) for y in (0, 14) for z in (z0, z1))]; u0, v0 = min(g[0] for g in G), max(g[1] for g in G); P = lambda p: ((cham(RX, p) - u0) * K + 40, (v0 - cham(UP, p)) * K + 60); W, H = (max(g[0] for g in G) - u0) * K + 80, (v0 - min(g[1] for g in G)) * K + 120
    o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {f(W)} {f(H)}" font-family="Segoe UI,Arial,sans-serif" font-size="12" data-kieu="{kieu}" data-noi="{noi}"><rect width="100%" height="100%" fill="#fff"/><text x="40" y="26" font-size="17" font-weight="700">{e(ten)}</text><text x="40" y="44" fill="#667">{e(canh["truc"])} · 1 stud = {K} đơn vị vẽ</text>']
    pt = lambda ps: ' '.join(f'{f(x)},{f(y)}' for x, y in map(P, ps))
    KS = [k for k in khoi if k['nhom'] == noi]
    if kieu == 'mat_bang':
        for k in sorted(KS, key=lambda k: (k['loai'] != 'nen', k['y1'])):
            o.append(f'<polygon points="{pt([(k["x0"],0,k["z0"]),(k["x1"],0,k["z0"]),(k["x1"],0,k["z1"]),(k["x0"],0,k["z1"])])}" fill="{mau(k)}" stroke="#667" stroke-width=".7" data-khoi="{k["ten"]}"' + (' fill-opacity=".45" stroke-dasharray="4 3"' if k['y0'] > 4 else '') + '/>')
            if k['loai'] != 'nen': X, Y = P(((k['x0'] + k['x1']) / 2, 0, (k['z0'] + k['z1']) / 2)); o.append(f'<text x="{f(X)}" y="{f(Y)}" text-anchor="middle" font-size="7.5" fill="#333">{k["ten"]} cao {f(k["y1"])}</text>')
    else:
        for k in sorted(KS, key=lambda k: (k['loai'] != 'nen', cham(HD, ((k['x0'] + k['x1']) / 2, (k['y0'] + k['y1']) / 2, (k['z0'] + k['z1']) / 2)))):
            a0, a1, b0, b1, c0, c1 = (k[q] for q in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1')); m = mau(k); op = ' fill-opacity=".5"' if k['loai'] == 'cung' else ''
            for ps, t in (([(a0, b1, c0), (a1, b1, c0), (a1, b1, c1), (a0, b1, c1)], 1), ([(a0, b0, c1), (a1, b0, c1), (a1, b1, c1), (a0, b1, c1)], .86), ([(a1, b0, c0), (a1, b0, c1), (a1, b1, c1), (a1, b1, c0)], .7)): o.append(f'<polygon points="{pt(ps)}" fill="{nghieng(m, t)}" stroke="#667" stroke-width=".5"{op}/>')
            if k['loai'] == 'vat': X, Y = P(((a0 + a1) / 2, b1 + .3, (c0 + c1) / 2)); o.append(f'<text x="{f(X)}" y="{f(Y)}" text-anchor="middle" font-size="8">{k["ten"]}</text>')
    # người: chỗ đứng (đầu tiên trong mỗi câu) + đường đi
    da = set()
    for s in shots:
        for m, k in s['mark'].items():
            p = k['p']; key = (m, f(p[0]), f(p[2]))
            X, Y = P((p[0], 0, p[2])); c = '#' + vai[m]['mau']; h = k['huong']; V = P((p[0] + h[0] * 1.5, 0, p[2] + h[2] * 1.5))
            if key not in da:
                da.add(key)
                if kieu == 'mat_bang': o.append(f'<circle cx="{f(X)}" cy="{f(Y)}" r="9" fill="{c}" stroke="#222"/><line x1="{f(X)}" y1="{f(Y)}" x2="{f(V[0])}" y2="{f(V[1])}" stroke="#222" stroke-width="2"/>')
                else: hn = (s.get('nang') or {}).get(m, [0])[0]; X0, Y0 = X, Y; X, Y = P((p[0], hn, p[2])); V = P((p[0] + h[0] * 1.5, hn, p[2] + h[2] * 1.5)); U = P((p[0], hn + (3.2 if vai[m]['dang'] == 'tre_em' else 5), p[2])); o.append(f'<line class="nang" x1="{f(X0)}" y1="{f(Y0)}" x2="{f(X)}" y2="{f(Y)}" stroke="{c}" stroke-dasharray="3 3"/>' if hn else ''); o.append(f'<line x1="{f(X)}" y1="{f(Y)}" x2="{f(U[0])}" y2="{f(U[1])}" stroke="{c}" stroke-width="11"/><circle cx="{f(U[0])}" cy="{f(U[1])}" r="7" fill="{c}" stroke="#222"/><line x1="{f(X)}" y1="{f(Y)}" x2="{f(V[0])}" y2="{f(V[1])}" stroke="#222" stroke-width="1.5"/>')
                o.append(f'<text x="{f(X)}" y="{f(Y + 20)}" text-anchor="middle" font-size="10" font-weight="600">{e(vai[m]["ten"])}' + (f' cao {f(s["nang"][m][0])}→{f(s["nang"][m][1])}' if (s.get('nang') or {}).get(m) else '') + '</text>'); X, Y = P((p[0], 0, p[2]))
            o.append(f'<g class="ng" data-shot="{s["shot"]}" data-vai="{m}" data-x="{p[0]}" data-z="{p[2]}" data-vx="{f(X)}" data-vy="{f(Y)}"/>')
            if k.get('p_cuoi'): B = P((k['p_cuoi'][0], 0, k['p_cuoi'][2])); o.append(f'<line x1="{f(X)}" y1="{f(Y)}" x2="{f(B[0])}" y2="{f(B[1])}" stroke="{c}" stroke-width="3" stroke-dasharray="6 4"/><circle cx="{f(B[0])}" cy="{f(B[1])}" r="4" fill="{c}"/>')
    # máy: nón nhìn ngang thật (từ FOV dọc, khung 9:16) + đường máy đi
    for s in shots:
        p, t, p1, t1 = (s['may'][q] for q in ('p', 't', 'p1', 't1')); X, Y = P(p); T = P(t); g = math.hypot(t[0] - p[0], t[2] - p[2]) or 1; nua = math.atan(math.tan(math.radians(s['fov']) / 2) * 9 / 16); a = math.atan2(t[0] - p[0], t[2] - p[2]); m = '#2f6fb0' if len(shots) > 4 else ['#2f6fb0', '#c0392b', '#2e8b57', '#8e44ad'][shots.index(s)]
        L = [P((p[0] + math.sin(a + w * nua) * g, t[1], p[2] + math.cos(a + w * nua) * g)) for w in (-1, 1)]
        if len(shots) > 4: L = [(X + (u - X) * .3, Y + (v - Y) * .3) for u, v in L]
        o.append(f'<polygon points="{f(X)},{f(Y)} {f(L[0][0])},{f(L[0][1])} {f(L[1][0])},{f(L[1][1])}" fill="{m}" fill-opacity=".12" stroke="{m}" stroke-width=".8"/>')
        if kieu == 'truc_do': F = P((p[0], 0, p[2])); o.append(f'<line x1="{f(X)}" y1="{f(Y)}" x2="{f(F[0])}" y2="{f(F[1])}" stroke="{m}" stroke-width=".8" stroke-dasharray="2 3"/>')
        if p1 != p: B = P(p1); o.append(f'<line x1="{f(X)}" y1="{f(Y)}" x2="{f(B[0])}" y2="{f(B[1])}" stroke="{m}" stroke-width="4"/>')
        o.append(f'<g class="may" data-shot="{s["shot"]}" data-p="{p}" data-t="{t}" data-p1="{p1}" data-t1="{t1}" data-fov="{s["fov"]}" data-vx="{f(X)}" data-vy="{f(Y)}"><rect x="{f(X - 5)}" y="{f(Y - 4)}" width="10" height="8" fill="{m}"/><text x="{f(X + 7)}" y="{f(Y + 4)}" font-size="10" fill="{m}" font-weight="700">S{s["shot"]}</text>' + ('' if len(shots) > 4 else f'<text x="{f(X + 7)}" y="{f(Y + 15)}" font-size="9" fill="{m}">{s["co"]} FOV {s["fov"]}, cao {f(p[1])}, {s["may"]["chuyen"]}</text>') + '</g>')
    o.append(f'<g transform="translate(40,{f(H - 24)})"><line x2="{10 * K}" stroke="#222" stroke-width="3"/><text y="16">10 stud</text><text x="{10 * K + 30}" y="4">vuông = máy, tam giác = nón nhìn, nét đậm = đường máy đi, nét đứt màu = đường người đi</text></g></svg>')
    return '\n'.join(o), dict(x0=x0, z0=z0, K=K)


def ve_het(P, phim):
    phim = pathlib.Path(phim); L = json.loads((phim / 'b6/layout.json').read_text(encoding='utf8'))['shots']; KH = json.loads((phim / 'b2/khoi_xam.json').read_text(encoding='utf8'))['khoi']; ra = phim / 'ban_ve'; ra.mkdir(exist_ok=True); S = {}
    for noi, ca in P['CA'].items():
        for k in ('mat_bang', 'truc_do'): S[f'{noi}_{k}'] = ve(noi, ca, KH, [s for s in L if s['noi'] == noi], P['vai'], k, f"{ca['ten']} · cả cảnh")[0]
    for c in P['cau']:
        for k in ('mat_bang', 'truc_do'): S[f"C{c['n']:02d}_{k}"] = ve(c['noi'], P['CA'][c['noi']], KH, [s for s in L if s['cau'] == c['n']], P['vai'], k, f"Câu {c['n']}: {c['loi'].replace('*', '')[:70]}")[0]
    for k, v in S.items(): (ra / f'{k}.svg').write_text(v, encoding='utf8', newline='\n')
    return S
