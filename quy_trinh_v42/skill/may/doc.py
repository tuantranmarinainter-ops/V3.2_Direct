"""Đọc ba file mô hình viết (nguon/truyen.json, canh.json, dien.txt) thành một cấu trúc có giờ. Không ghi gì.
Mọi lỗi cú pháp gom vào P['loi'] (kèm số dòng) để mô hình sửa một lượt."""
import json, math, pathlib, re, unicodedata

DI = ('walk', 'chay', 'chay_hoang', 'step_backward', 'nhay_lui', 'injured_stumble_idle', 'bo_len', 'truot')   # chép từ thu_vai_v4.DI_CHUYEN
CO = dict(dac_ta=20, can=30, trung=45, toan=45, rong=65)          # lens kit V4 (B6_layout_shot)
CHUYEN = ('dung', 'day', 'keo', 'lia', 'theo')
chuan = lambda s: re.sub(r'[^\w]', '', unicodedata.normalize('NFC', s).lower())


def khoang_tu(T):
    """Số từ cho phép theo giây × tốc độ (4,9), lệch ≤ 5%. Phim 90 giây giữ nguyên 420–460."""
    g, v = T.get('giay', 90), T.get('toc_do', 4.9)
    return (420, 460) if g == 90 and v == 4.9 else (math.ceil(g * v * .95), math.floor(g * v * 1.05))


def so_gai(T):
    """4 chi tiết gài cho 90 giây, mỗi 30 giây dài thêm thì thêm 1 (KB-078)."""
    return 4 + max(0, int((T.get('giay', 90) - 90) // 30))


def giay_hop(T): return 60 <= T.get('giay', 90) <= 180   # dưới 60 giây không đủ 11 nhịp


def tu_cua(loi):
    """-> [(từ hiển thị, từ chuẩn, trọng số giờ, đỏ?)]"""
    ra, do = [], False
    for w in loi.split():
        mo = w.lstrip('"“').startswith('*'); dong = w.rstrip('.,:;?!"”').endswith('*') and not (mo and w.count('*') == 1)
        if mo: do = True
        x = w.replace('*', ''); n = 1 + (.9 if re.search(r'[.?!]["”]?$', x) else .45 if re.search(r'[,:;]["”]?$', x) else 0)
        ra.append((x, chuan(x), n, do))
        if dong or w.count('*') == 2: do = False
    return ra


def tim(tk, neo, tu=0):
    a = [chuan(x) for x in neo.split() if chuan(x)]
    for i in range(tu, len(tk) - len(a) + 1):
        if [t[1] for t in tk[i:i + len(a)]] == a: return i
    return None


def doc(nguon):
    nguon = pathlib.Path(nguon); loi = []
    T = json.loads((nguon / 'truyen.json').read_text(encoding='utf8')); CA = json.loads((nguon / 'canh.json').read_text(encoding='utf8'))
    vai = {v['ma']: v for v in T['vai']}; cau = {}
    for n, nh, cx, l in T['cau']: cau[n] = dict(n=n, nhip=nh, cx=cx, loi=l, tk=tu_cua(l), vai=[], shot=[], noi='')
    c = None
    for so, d in enumerate((nguon / 'dien.txt').read_text(encoding='utf8').splitlines(), 1):
        d = d.strip()
        if not d or d.startswith('#'): continue
        m = re.match(r'C(\d+) (\w+) (.+)$', d)
        if m:
            c = cau.get(int(m[1]))
            if not c: loi.append(f'dòng {so}: câu {m[1]} không có trong truyen.json'); continue
            p = [x.strip() for x in m[3].split('|')]; c['noi'] = m[2]; c['gio'] = p[0]
            for x in p[1:]: k, _, v = x.partition(':'); c[k.strip()] = v.strip()
            if m[2] not in CA: loi.append(f'dòng {so}: cảnh {m[2]} không có trong canh.json')
            continue
        if c is None: loi.append(f'dòng {so}: chưa có dòng C'); continue
        if re.match(r'S(\s+"[^"]+")? ', d):
            m = re.match(r'S(?:\s+"([^"]+)")?\s+(\w+)\s+(\S+)\s+(-?\d+)\s+(-?[\d.]+)\s+(\w+)\s*\|\s*(.+)$', d)
            if not m: loi.append(f'dòng {so}: dòng S sai cú pháp'); continue
            i = 0 if not m[1] else tim(c['tk'], m[1])
            if i is None: loi.append(f'dòng {so}: neo "{m[1]}" không có trong câu {c["n"]}'); continue
            if m[2] not in CO: loi.append(f'dòng {so}: cỡ {m[2]} lạ')
            if m[6] not in CHUYEN: loi.append(f'dòng {so}: chuyển động máy {m[6]} lạ')
            c['shot'].append(dict(i=i, co=m[2], chu=m[3], goc=int(m[4]), cao=float(m[5]), cd=m[6], ly_do=m[7], dong=so)); continue
        m = re.match(r'(\*?)(\w+)\s+(\w+)(?:>(\w+))?(?:\s+nhin=(.+?))?\s+:\s+(.+?)\s*\|\s*(.+)$', d)
        if not m: loi.append(f'dòng {so}: không hiểu "{d[:50]}"'); continue
        if m[2] not in vai: loi.append(f'dòng {so}: vai {m[2]} lạ'); continue
        mk = CA.get(c['noi'], {}).get('mark', {})
        for x in (m[3], m[4]):
            if x and x not in mk: loi.append(f'dòng {so}: mốc {x} không có ở {c["noi"]}')
        bs = []
        for b in m[6].split(';'):
            q = re.match(r'\s*(?:"([^"]+)"\s+)?(\w+)/(\d+)/([123])(!an|!hien)?(?:\^([\d.]+)(?:>([\d.]+))?)?\s*$', b)
            if not q: loi.append(f'dòng {so}: nhịp "{b.strip()}" sai'); continue
            i = 0 if not q[1] else tim(c['tk'], q[1])
            if i is None: loi.append(f'dòng {so}: neo "{q[1]}" không có trong câu {c["n"]}'); continue
            bs.append(dict(i=i, anim=q[2], mat=q[3].zfill(2), muc=int(q[4]), hinh={'!an': 0, '!hien': 1}.get(q[5]), neo=q[1] or c['tk'][0][0], nang=(float(q[6] or 0), float(q[7] or q[6] or 0))))
        if any(a['i'] >= b['i'] for a, b in zip(bs, bs[1:])): loi.append(f'dòng {so}: nhịp không theo thứ tự lời')
        c['vai'].append(dict(ma=m[2], tu_moc=m[3], den_moc=m[4], nhin=(m[5] or '—').strip(), bs=bs, ghi=m[7], thu=bool(m[1]), dong=so))
    C = [cau[k] for k in sorted(cau)]
    for c in C:
        if not c['noi']: loi.append(f'câu {c["n"]}: chưa có dòng C trong dien.txt')
        if not c['vai']: loi.append(f'câu {c["n"]}: không có vai')
        if not c['shot'] or c['shot'][0]['i'] != 0: loi.append(f'câu {c["n"]}: shot đầu phải bắt đầu từ đầu câu')
        if any(a['i'] >= b['i'] for a, b in zip(c['shot'], c['shot'][1:])): loi.append(f'câu {c["n"]}: shot không theo thứ tự lời')
        if len({v['ma'] for v in c['vai']}) != len(c['vai']): loi.append(f'câu {c["n"]}: vai trùng')
        for s in c['shot']:
            for x in ([] if s['chu'].startswith('vat:') else s['chu'].replace('nguc:', '').split('+')):
                if x not in {v['ma'] for v in c['vai']}: loi.append(f'dòng {s["dong"]}: chủ thể {x} không có mặt trong câu {c["n"]}')
            if s['chu'].startswith('vat:') and s['chu'][4:] not in {k[0] for k in CA.get(c['noi'], {}).get('khoi', [])}: loi.append(f'dòng {s["dong"]}: vật {s["chu"]} không có khối')
    # giờ: chia đều theo trọng số, tổng = giay. Không có giọng thật nên đây là giờ ĐOÁN.
    w = sum(t[2] for c in C for t in c['tk']); k = T['giay'] / w; t = 0.; ms = lambda x: round(x * 1000) / 1000
    for c in C:
        c['t0'] = ms(t); c['tt'] = []
        for q in c['tk']: c['tt'].append(ms(t)); t += q[2] * k
        c['t1'] = ms(t); cat = {0} | {b['i'] for v in c['vai'] for b in v['bs']} | {s['i'] for s in c['shot']}
        for i, q in enumerate(c['tk']):
            if re.search(r'[.,:;?!]["”]?$', q[0]): cat.add(i + 1)
            if q[3] and (i == 0 or not c['tk'][i - 1][3]): cat.add(i)
            if q[3] and (i + 1 == len(c['tk']) or not c['tk'][i + 1][3]): cat.add(i + 1)
        E = sorted(x for x in cat if x < len(c['tk'])) + [len(c['tk'])]; c['cum'] = []
        for a, b in zip(E, E[1:]):
            n = math.ceil((b - a) / 3); B = [a + round((b - a) * j / n) for j in range(n + 1)]
            for x, y in zip(B, B[1:]): c['cum'].append(dict(i=x, t0=c['tt'][x], t1=c['tt'][y] if y < len(c['tk']) else c['t1'], chu=' '.join(q[0] for q in c['tk'][x:y]), do=' '.join(re.sub(r'[.,:;?!"”]+$', '', q[0]) for q in c['tk'][x:y] if q[3])))
        for v in c['vai']:
            for b in v['bs']: b['t'] = c['tt'][b['i']]
            for a, b in zip(v['bs'], v['bs'][1:] + [None]): a['t1'] = b['t'] if b else c['t1']
            h = 1; v['hinh'] = []
            for b in v['bs']:
                if b['hinh'] is not None: h = b['hinh']
                v['hinh'].append([b['t'], h])
            v['di'] = [(b['t'], b['t1']) for b in v['bs'] if b['anim'] in DI] if v['den_moc'] else []
            if v['den_moc'] and not v['di']: loi.append(f'dòng {v["dong"]}: có đường đi mà không có động tác đi')
            mk = CA.get(c['noi'], {}).get('mark', {}); v['A'] = mk.get(v['tu_moc'], [0, 0, 0, 1]); v['B'] = mk.get(v['den_moc'] or v['tu_moc'], v['A'])
            v['tu'] = 'ngoi' if v['bs'] and v['bs'][0]['anim'].startswith('sitting') else 'nam' if v['bs'] and v['bs'][0]['anim'] == 'lying_down' else 'dung'
    n = 0; S = []
    for c in C:
        for a, b in zip(c['shot'], c['shot'][1:] + [None]):
            n += 1; a.update(shot=n, cau=c['n'], noi=c['noi'], t0=c['tt'][a['i']], t1=c['tt'][b['i']] if b else c['t1']); S.append(a)
    the = ' '.join(re.sub(r'\*', '', c['loi']) for c in C)
    nv = json.loads((nguon / 'noi_vat.json').read_text(encoding='utf8')) if (nguon / 'noi_vat.json').exists() else dict(day=[], cam=[])
    return dict(noi_vat=nv, T=T, CA=CA, cau=C, shot=S, vai=vai, loi=loi, so_tu=len(re.sub(r'["“”]', '', the).split()), giay=T['giay'])


def o(v, t):
    """Chỗ đứng của một vai ở giây t -> (x, z, phần đường đã đi)."""
    D = sum(b - a for a, b in v['di']); u = 0 if not D else sum(min(max(t - a, 0), b - a) for a, b in v['di']) / D
    return v['A'][0] + (v['B'][0] - v['A'][0]) * u, v['A'][1] + (v['B'][1] - v['A'][1]) * u, u


def nang(v, t):
    """Độ nâng khỏi chỗ đứng (stud) của một vai ở giây t; nhịp ghi ^h hoặc ^h>h2."""
    for b in reversed(v['bs']):
        if t >= b['t'] - 1e-6: a, c = b['nang']; u = min(max((t - b['t']) / max(b['t1'] - b['t'], 1e-6), 0), 1); return a + (c - a) * u
    return v['bs'][0]['nang'][0] if v['bs'] else 0.


def huong(v, t0, t1):
    x0, z0, u0 = o(v, t0); x1, z1, u1 = o(v, t1)
    if u1 > u0: h = (x1 - x0, z1 - z0)
    else: h = v['B'][2:] if u0 >= 1 else v['A'][2:]
    n = math.hypot(*h) or 1; return [round(h[0] / n, 4), 0, round(h[1] / n, 4)]
