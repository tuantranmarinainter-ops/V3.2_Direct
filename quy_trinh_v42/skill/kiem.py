"""Cổng kiểm của bài. python -I -X utf8 -B kiem.py [--phim tap] [--nhanh] [--tu_thu]
Thoát 0 = sạch, 1 = có lỗi. --nhanh bỏ ba tool V4 (khuôn, kiem_b1, nướng lại). --tu_thu: cố tình làm hỏng từng thứ trên bản sao trong bộ nhớ, mỗi lần phải bắt đúng mục."""
import argparse, copy, json, math, os, pathlib, re, shutil, subprocess, sys, tempfile
BAI = pathlib.Path(__file__).resolve().parent; MAY = BAI / 'skill/may' if (BAI / 'skill/may').is_dir() else BAI / 'may'; sys.path.insert(0, str(MAY))
import doc as D, sinh as S, ban_ve as B
import numpy as np
doc = lambda p: json.loads(pathlib.Path(p).read_text(encoding='utf8'))
CAM = {'25', '28', '29', '64', '69', '74'}; KIEU = ('mat_bang', 'truc_do')


def nap(phim):
    h = (phim / 'xem.html').read_text(encoding='utf8'); m = re.search(r'const D=(\{.*?\});</script>', h, re.S)
    return dict(phim=phim, P=D.doc(phim / 'nguon'), bang=doc(phim / 'b1/bang_duyet_thoai.json'), pc=doc(phim / 'b1/phan_canh.json'), sub=doc(phim / 'b1/sub.json'), ho=doc(phim / 'b1/ho_so_nhan_vat.json'), y=doc(phim / 'b1/y_tuong.json'), thu=doc(phim / 'b5/thu_vai_chon.json'), layout=doc(phim / 'b6/layout.json')['shots'], dope=doc(phim / 'b6/dope_sheet.json'), chi=doc(phim / 'b6/dope_chi_tiet.json'),
                kx=doc(phim / 'b2/khoi_xam.json')['khoi'], K=doc(phim / 'dien_thu/khung.json'), svg={p.stem: p.read_text(encoding='utf8') for p in (phim / 'ban_ve').glob('*.svg')}, html=re.sub(r'const D=\{.*?\};</script>', '', h, flags=re.S), D=json.loads(m[1]) if m else {}, mau=[c['text'] for s in doc(S.GOC / 'script_dna/Script_DNA_Handoff_v0.3/data/script_dna_data.json')['stories'] for c in s['cues']])


def k_tu(x, L):
    tu = [len(c['loi'].replace('*', '').split()) for c in x['bang']['cau']]; n = sum(tu)
    a, b = D.khoang_tu(x['P']['T'])
    if not a <= n <= b: L('tu', f'{n} từ, ngoài {a}–{b}')
    for c, a in zip(x['bang']['cau'], tu):
        if a != c['so_tu']: L('tu', f"câu {c['cau']}: ghi {c['so_tu']} từ, đếm được {a}")
        if a > 22: L('tu', f"câu {c['cau']} dài {a} từ, quá 22")
    for c, a in zip(x['bang']['cau'], x['P']['cau']):
        if c['loi'] != a['loi'].replace('*', ''): L('tu', f"câu {c['cau']}: lời b1 khác nguồn")


def k_gio(x, L):
    def lien(ten, ds, t0, t1):
        if not ds: return L('gio', f'{ten}: trống')
        if abs(ds[0][0] - t0) > .0011: L('gio', f'{ten}: bắt đầu {ds[0][0]} thay vì {t0}')
        if abs(ds[-1][1] - t1) > .0011: L('gio', f'{ten}: hết ở {ds[-1][1]} thay vì {t1}')
        for a, b in zip(ds, ds[1:]):
            if abs(a[1] - b[0]) > .0011: L('gio', f'{ten}: hở hoặc chồng ở giây {a[1]}')
        for a, b in ds:
            if b <= a: L('gio', f'{ten}: đoạn {a}–{b} không dương')
    C = x['bang']['cau']; G = x['bang']['kq']['tong_giay']
    if G != x['P']['T'].get('giay', 90) or not D.giay_hop(x['P']['T']) or x['y'].get('vat') != x['P']['T']['vat']: L('gio', f"phim {G} s, đề ghi {x['P']['T'].get('giay', 90)} s (máy nhận 60–180), hoặc lệch đồ vật")
    lien('câu', [(c['t0'], c['t1']) for c in C], 0, G); lien('shot', [(s['t0_ms'] / 1000, s['t1_ms'] / 1000) for s in x['layout']], 0, G); lien('phụ đề', [(s['t0_ms'] / 1000, s['t1_ms'] / 1000) for s in x['sub']], 0, G); lien('dope', [(d['start'], d['end']) for d in x['dope']], 0, G)
    for c in C:
        lien(f"shot câu {c['cau']}", [(s['t0_ms'] / 1000, s['t1_ms'] / 1000) for s in x['layout'] if s['cau'] == c['cau']], c['t0'], c['t1'])
        for m in {d['vai'] for d in x['chi'] if d['cau'] == c['cau']}: lien(f"dope {m} câu {c['cau']}", [(d['t_dau'], d['t_het']) for d in x['chi'] if d['cau'] == c['cau'] and d['vai'] == m], c['t0'], c['t1'])
    for d in x['chi']:
        if not d['t_dau'] <= d['t_dinh'] <= d['t_het']: L('gio', f"dope C{d['cau']} {d['vai']}: đầu–đỉnh–hết sai thứ tự")
    for s in x['layout']:
        n = (s['t1_ms'] - s['t0_ms']) / 1000
        if not .595 <= n <= 3.5: L('gio', f"S{s['shot']} dài {n:.2f} s, ngoài 0,6–3,5 (V4)")


def k_gai(x, L):
    C = {c['cau']: c for c in x['bang']['cau']}
    if len(x['y']['gai']) < (k := D.so_gai(x['P']['T'])): L('gai', f'dưới {k} chi tiết gài')
    for g in x['y']['gai']:
        if not g['gai'] < g['kich_hoat'] <= g['tra'] or g['tra'] not in C: L('gai', f"{g['id']}: thứ tự gài {g['gai']} → kích hoạt {g['kich_hoat']} → trả {g['tra']} sai"); continue
        for k, n in (('tu_gai', 'gai'), ('tu_tra', 'tra')):
            if g[k].lower() not in C[g[n]]['loi'].lower(): L('gai', f"{g['id']}: chữ \"{g[k]}\" không có ở câu {g[n]}")
        if not g.get('nghia_moi'): L('gai', f"{g['id']}: trả mà không có nghĩa mới")
    n = {c['nhip'] for c in C.values()}
    if n != set(range(1, 12)): L('gai', f'thiếu nhịp {set(range(1, 12)) - n}')
    tw = [c['t0'] for c in C.values() if c['nhip'] == 8]
    G = x['bang']['kq']['tong_giay']
    if tw and not .52 <= tw[0] / G <= .72: L('gai', f'twist ở {tw[0] / G:.0%}, ngoài 52–72%')
    cx = [c['cam_xuc'] for c in C.values()]
    if max(cx) - min(cx) < 8: L('gai', 'đường cảm xúc quá phẳng')
    n = x['bang']['kq']['tu_do_moi_phut']
    if not 6 <= n <= 12: L('gai', f'{n} từ đỏ/phút, ngoài 6–12 (V4)')


def k_vai(x, L):
    ho = {h['ma']: h for h in x['ho']}; pc = {c['cau']: c for c in x['pc']}; DT = (x['phim'] / 'b5/src/DongTac.luau').read_text(encoding='utf8'); noi = x['P']['T']['noi']; vm = doc(x['phim'] / 'b1/vai_ma.json')
    for h in ho.values():
        for k in ('tuoi', 'muon', 'so', 'thiet', 'bi_mat', 'dang_di', 'mat_net', 'giong', 'thoi_quen', 'quan_he', 'bien_doi', 'mau'):
            if not h.get(k): L('vai', f"hồ sơ {h['ma']} thiếu {k}")
        if h['ma'] not in {t['vai'] for t in x['thu']}: L('vai', f"{h['ten']} chưa có nhịp thử vai") if h['ma'] in {d['vai'] for d in x['chi'] if sum(1 for e in x['chi'] if e['vai'] == d['vai']) >= 8} else None
    for c in x['bang']['cau']:
        n = c['cau']; p = pc.get(n)
        if not p or not p['vai']: L('vai', f'câu {n}: không phân vai'); continue
        if not [s for s in x['layout'] if s['cau'] == n]: L('vai', f'câu {n}: không có shot')
        ma = {v['ma'] for v in p['vai']}
        for m in ma - {d['vai'] for d in x['chi'] if d['cau'] == n}: L('vai', f'câu {n}: {m} không có dope')
        for m in ma:
            for s in x['layout']:
                if s['cau'] == n and m not in s['mark']: L('vai', f"S{s['shot']}: {m} không có chỗ đứng")
        if str(n) in noi and (noi[str(n)] not in ma or not any(d['noi'] for d in x['chi'] if d['cau'] == n and d['vai'] == noi[str(n)])): L('vai', f'câu {n}: người nói {noi[str(n)]} không có mặt')
        if not any(v['phan'] in ('nói', 'diễn') for v in p['vai']) and not any(s['vat'] or s['dac_ta_nguc'] for s in x['layout'] if s['cau'] == n): L('vai', f'câu {n}: không ai diễn chính')
        for k in ('H', 'C', 'A', 'T'):
            if not p.get(k): L('vai', f'câu {n}: thiếu ô {k}')
    for d in x['chi']:
        m, u = d['mat'].split('·'); a = d['than'].split(':')[0]
        if m not in S.BANG or m in CAM or u not in '123': L('vai', f"C{d['cau']} {d['vai']}: mặt {d['mat']} sai")
        if f'"{a}"' not in DT and not re.search(rf'\b{a}\b', DT): L('vai', f"C{d['cau']} {d['vai']}: động tác {a} không có trong kho")
        for k in ('than', 'tay', 'mat_nhin', 'neo'):
            if not d.get(k): L('vai', f"C{d['cau']} {d['vai']}: dope thiếu {k}")
    for t in set(vm) ^ {ho[d['vai']]['ten'] for d in x['chi'] if d['vai'] in ho}: L('vai', f'{t}: vai_ma lệch dope')


def k_hinh(x, L):
    """Tàng hình liền mạch: ai ẩn/hiện trong layout đúng nguồn diễn; chủ thể đòi mặt phải hiện ít nhất một lúc, trừ shot cố ý cho thấy chỗ trống."""
    g = {(c['n'], v['ma']): v['hinh'] for c in x['P']['cau'] for v in c['vai'] if any(h == 0 for _, h in v['hinh'])}
    for s in x['layout']:
        muon = {m: h for (n, m), h in g.items() if n == s['cau']}
        if muon != s['an_hinh']: L('hinh', f"S{s['shot']}: ẩn/hiện ở layout khác nguồn diễn")
    tr = 0
    for s in x['layout']:
        for m in s['trong_khung'][:1]:
            h = s['an_hinh'].get(m, []); hien = [v for t, v in h if s['t0_ms'] / 1000 - .001 <= t < s['t1_ms'] / 1000] or [([1] + [v for t, v in h if t <= s['t0_ms'] / 1000 + .001])[-1]]
            if not any(hien) and ([1] + [v for t, v in h if t <= s['t0_ms'] / 1000 + .001])[-1] == 0:
                tr += 1
                if not re.search('mất|trống|im lặng|đứng yên|mò|chờ|luật|thở theo', s['ghi']): L('hinh', f"S{s['shot']}: chủ thể {m} tàng hình cả shot mà lý do không nói là chủ ý")
    x['trong'] = tr


def k_nguon(x, L):
    """Một nguồn: mặt bằng SVG = trục đo SVG = trang xem (khung máy) = b6/layout.json, chiếu ngược lại từ điểm vẽ."""
    for e in x['P']['loi']: L('nguon', e)
    lay = {s['shot']: s for s in x['layout']}; CA = x['P']['CA']
    for ten in [f'{n}_{k}' for n in CA for k in KIEU] + [f"C{c['n']:02d}_{k}" for c in x['P']['cau'] for k in KIEU]:
        v = x['svg'].get(ten)
        if not v: L('nguon', f'thiếu bản vẽ {ten}'); continue
        kieu = re.search(r'data-kieu="(\w+)"', v)[1]; noi = re.search(r'data-noi="(\w+)"', v)[1]; ca = CA[noi]; ds = [s for s in x['layout'] if (s['cau'] == int(ten[1:3]) if re.match(r'C\d\d_', ten) else s['noi'] == noi)]
        may = {int(a): (json.loads(p), json.loads(t), json.loads(p1), json.loads(t1), float(f_), float(X), float(Y)) for a, p, t, p1, t1, f_, X, Y in re.findall(r'class="may" data-shot="(\d+)" data-p="(.*?)" data-t="(.*?)" data-p1="(.*?)" data-t1="(.*?)" data-fov="(.*?)" data-vx="(.*?)" data-vy="(.*?)"', v)}
        if set(may) != {s['shot'] for s in ds}: L('nguon', f'{ten}: thiếu hoặc thừa máy'); continue
        x0, x1, z0, z1 = ca['hop']; z1 = max([z1] + [s['may'][k][2] + 1 for s in ds for k in ('p', 'p1')])
        if kieu == 'mat_bang': P = lambda p: ((p[0] - x0) * 12 + 40, (p[2] - z0) * 12 + 60)
        else: G = [(B.cham(B.RX, p), B.cham(B.UP, p)) for p in ((a, b, c) for a in (x0, x1) for b in (0, 14) for c in (z0, z1))]; a0, b0 = min(g[0] for g in G), max(g[1] for g in G); P = lambda p: ((B.cham(B.RX, p) - a0) * 12 + 40, (b0 - B.cham(B.UP, p)) * 12 + 60)
        for n, (p, t, p1, t1, fv, X, Y) in may.items():
            s = lay[n]
            if (p, t, p1, t1) != tuple(s['may'][k] for k in ('p', 't', 'p1', 't1')) or fv != s['fov']: L('nguon', f'{ten}: máy S{n} khác layout')
            u = P(s['may']['p'])
            if math.hypot(u[0] - X, u[1] - Y) > .02: L('nguon', f'{ten}: S{n} vẽ lệch {math.hypot(u[0] - X, u[1] - Y) / 12:.2f} stud so với toạ độ')
        ng = re.findall(r'class="ng" data-shot="(\d+)" data-vai="(\w+)" data-x="(.*?)" data-z="(.*?)" data-vx="(.*?)" data-vy="(.*?)"', v)
        if len(ng) != sum(len(s['mark']) for s in ds): L('nguon', f'{ten}: thiếu người')
        for n, m, a, c, X, Y in ng:
            k = lay[int(n)]['mark'].get(m); u = P((float(a), 0, float(c)))
            if not k or [float(a), float(c)] != [k['p'][0], k['p'][2]] or math.hypot(u[0] - float(X), u[1] - float(Y)) > .02: L('nguon', f'{ten}: {m} ở S{n} lệch layout')
    if x['D'].get('shot') != x['layout']: L('nguon', 'xem.html: dữ liệu máy khác b6/layout.json')
    if x['D'].get('khoi') != x['kx']: L('nguon', 'xem.html: khối khác b2/khoi_xam.json')
    if x['D'].get('dope') != x['chi']: L('nguon', 'xem.html: dope khác b6/dope_chi_tiet.json')
    if x['D'].get('phan_canh') != x['pc']: L('nguon', 'xem.html: phân vai khác b1/phan_canh.json')
    for s, k in zip(x['layout'], x['K']['shot']):
        if k['may']['p'] != s['may']['p'] or k['may']['t'] != s['may']['t'] or k['may']['fov_doc'] != s['fov']: L('nguon', f"S{s['shot']}: khung nướng V4 khác layout")
    # thân người nướng phải đứng đúng mốc trên mặt bằng
    for s in x['layout']:
        f = round(s['t0_ms'] * .03) + 1
        for m, k in s['mark'].items():
            r = x['K']['nguoi'].get(m); r = r[f] if r and f < len(r) else None
            if not r: L('nguon', f"S{s['shot']}: {m} không có trong khung nướng"); continue
            d = math.hypot(r[1][0] - k['p'][0], r[1][2] - k['p'][2])
            if d > 1.6: L('nguon', f"S{s['shot']}: {m} đứng lệch mốc {d:.1f} stud")
    for k in x['kx']:
        ca = CA[k['nhom']]['khoi']; g = next((q for q in ca if q[0] == k['ten']), None)
        if not g or list(g[2:8]) != [k[q] for q in ('x0', 'x1', 'y0', 'y1', 'z0', 'z1')]: L('nguon', f"khối {k['ten']} khác canh.json")
    if re.search(r'(src|href)\s*=\s*["\']https?:|fetch\(|@import|XMLHttpRequest', x['html']): L('nguon', 'xem.html gọi ra ngoài')


def k_may(x, L):
    """Máy không trong khối/người, đúng phía trục, chủ thể trong khung, thấy mặt, không bị che. Soi theo từng 3 khung trên thân đã nướng."""
    CA = x['P']['CA']
    for s in x['layout']:
        f0, f1 = round(s['t0_ms'] * .03), round(s['t1_ms'] * .03); F = list(dict.fromkeys([*range(f0, max(f1, f0 + 1), 3), max(f1 - 1, f0)])); p, t, p1, t1 = (np.array(s['may'][k], float) for k in ('p', 't', 'p1', 't1')); bao = {}
        SC = x['SC']
        for f in F:
            u = min(max((f / .03 - s['t0_ms']) / (s['t1_ms'] - s['t0_ms']), 0), 1); a, b = p + (p1 - p) * u, t + (t1 - t) * u
            for k in x['kx']:
                if k['nhom'] == s['noi'] and all(k[q + '0'] - .15 <= a[i] <= k[q + '1'] + .15 for i, q in enumerate('xyz')): bao[f"máy trong khối {k['ten']}"] = 1
            if a[2] < CA[s['noi']]['phia_z']: bao['máy sang sai phía trục'] = 1
            H = SC.hop(s['noi'], list(s['mark']), f)
            for m in s['mark']:
                r = SC.nguoi(m, f)
                if r and np.linalg.norm(a - np.array(r[1][:3])) < 1.5: bao[f'máy trong người {m}'] = 1
            if s['vat']:
                k = next((k for k in x['kx'] if k['ten'] == s['vat'] and k['nhom'] == s['noi']), None)
                if not k: bao['vật không có khối'] = 1; continue
                V = S.chieu(a, b, s['fov'], np.array([((k['x0'] + k['x1']) / 2, (k['y0'] + k['y1']) / 2, k['z1'])]))[0]
                if V[2] <= 0 or abs(V[:2]).max() > .9: bao['vật ngoài khung'] = 1
                if (S.tia(a, np.array([b]), H) < .9).any(): bao['vật bị che'] = 1
                continue
            if not s['trong_khung']: bao['không có chủ thể'] = 1
            for j, m in enumerate(s['trong_khung']):
                n = SC.dau(m, f)
                if not n: bao[f'{m} không có thân'] = 1; continue
                if s['dac_ta_nguc']:
                    r = SC.nguoi(m, f)[1]; V = S.chieu(a, b, s['fov'], np.array([r[:3]]))[0]
                    if V[2] <= 0 or abs(V[:2]).max() > 1: bao[f'huy hiệu {m} ngoài khung'] = 1
                    if -S.R_q(r[3:])[:, 2] @ (a - np.array(r[:3])) <= 0: bao[f'huy hiệu {m} quay lưng'] = 1
                    continue
                V = S.chieu(a, b, s['fov'], S.diem_mat(n))
                if (V[:, 2] <= 0).any() or (abs(V[:, :2]) > 1).any(): bao[f'mặt {m} ngoài khung'] = 1
                if j == 0:
                    if float(n[1] @ (a - n[0])) / np.linalg.norm(a - n[0]) < math.cos(math.radians(80)): bao[f'{m} quay lưng lại máy'] = 1
                    Z = S.tia(a, S.diem_mat(n), H)
                    for k, te in enumerate(H[3]):
                        if te != 'ng:' + m and (Z[:, k] < .98).sum() >= 3: bao[f'{te} che mặt {m}'] = 1
        for c in bao: L('may', f"S{s['shot']}: {c}")


def k_cao(x, L):
    """Người được nâng: thân nướng phải ở đúng độ cao nguồn ghi (đáy thân = chỗ đứng + độ nâng), layout phải khớp nguồn."""
    V = {(c['n'], v['ma']): v for c in x['P']['cau'] for v in c['vai']}
    for s in x['layout']:
        for m in s['mark']:
            v = V.get((s['cau'], m)); co = v and any(q for b in v['bs'] for q in b['nang'])
            if bool(co) != (m in s.get('nang', {})): L('cao', f"S{s['shot']}: {m} độ nâng ở layout khác nguồn"); continue
            if not co: continue
            for t, g in ((s['t0_ms'] / 1000, s['nang'][m][0]), (s['t1_ms'] / 1000 - .001, s['nang'][m][1])):
                h = D.nang(v, t)
                if abs(h - g) > .01: L('cao', f"S{s['shot']}: {m} layout ghi cao {g}, nguồn {h:.2f}")
                f = min(max(round(t * 30), round(s['t0_ms'] * .03) + 1), round(s['t1_ms'] * .03) - 1); r = x['SC'].nguoi(m, f)
                if not r: L('cao', f"S{s['shot']}: {m} không có thân"); continue
                h = D.nang(v, f / 30); day = min(q[1] - float(np.abs(S.R_q(q[3:])[1]) @ (np.array(a['s']) / 2)) for q, a in zip(r, x['K']['vai'][m]['than']))
                if not h - .6 <= day <= h + 2.2: L('cao', f"S{s['shot']}: {m} đáy thân cao {day:.1f}, phải khoảng {h:.1f}")


def dau_day(x, e, s, f):
    k, a, *b = e.split(':')
    if k == 'diem': return np.array([float(v) for v in a.split(',')])
    if k == 'khoi':
        q = next((q for q in x['kx'] if q['ten'] == a and q['nhom'] == s['noi']), None)
        return q and np.array([(q['x0'] + q['x1']) / 2, q['y1'] - .15, (q['z0'] + q['z1']) / 2])
    r = x['SC'].nguoi(a, f) if a in s['mark'] else None
    if not r: return None
    if b[0] == 'lon':
        if not any(q['vai'] == a and s['cau'] in q['cau'] for q in x['P']['noi_vat']['cam']): return None
        return np.array(r[1][:3]) - S.R_q(r[1][3:])[:, 2] * .95
    i = 2 if b[0] == 'tay' else 4; return np.array(r[i][:3]) - S.R_q(r[i][3:])[:, 1] * x['K']['vai'][a]['than'][i]['s'][1] / 2 * .85


def k_day(x, L):
    """Dây và lon: hai đầu phải bám được vào người hoặc khối ở mọi shot; câu ghi trong 'thay' phải có shot thấy rõ dây và cả người."""
    if x['D'].get('noi_vat') != x['P']['noi_vat']: L('day', 'xem.html: dây, lon khác nguồn')
    for q in x['P']['noi_vat']['cam']:
        for s in x['layout']:
            if s['cau'] in q['cau'] and q['vai'] not in s['mark']: L('day', f"S{s['shot']}: {q['vai']} cầm lon mà không có mặt")
    for n, q in enumerate(x['P']['noi_vat']['day']):
        tot = {}
        for s in x['layout']:
            if s['cau'] not in q['cau']: continue
            f = round((s['t0_ms'] + s['t1_ms']) / 2 * .03); a, b = dau_day(x, q['tu'], s, f), dau_day(x, q['den'], s, f)
            if a is None or b is None: L('day', f"S{s['shot']}: dây {q['tu']} → {q['den']} không bám được"); continue
            d = float(np.linalg.norm(a - b))
            if d < .3: L('day', f"S{s['shot']}: dây {q['tu']} → {q['den']} dài 0")
            V = S.chieu(np.array(s['may']['p'], float), np.array(s['may']['t'], float), s['fov'], np.array([a + (b - a) * i / 20 for i in range(21)])); tot[s['cau']] = max(tot.get(s['cau'], 0), float(((V[:, 2] > 0) & (abs(V[:, :2]) < 1).all(1)).mean()))
        for c in q.get('thay', []):
            if tot.get(c, 0) < .45: L('day', f"câu {c}: chỉ thấy {tot.get(c, 0):.0%} dây {q['tu']} → {q['den']}")
    if x['P']['noi_vat']['day']:
        for s in x['layout']:
            if s['co'] != 'rong': continue
            for m in s['trong_khung']:
                if max(s['nang'].get(m, [0])) <= .2: continue
                for f in (round(s['t0_ms'] * .03) + 1, round(s['t1_ms'] * .03) - 1):
                    r = x['SC'].nguoi(m, f); V = S.chieu(np.array(s['may']['p'], float), np.array(s['may']['t'], float), s['fov'], np.array([q[:3] for q in r]))
                    if (V[:, 2] <= 0).any() or (abs(V[:, :2]) > 1).any(): L('day', f"S{s['shot']}: {m} bị cắt người ở shot rộng"); break


def k_giong(x, L):
    """Có lồng giọng thì phải đủ câu, đúng lời hiện tại, giọng Việt, không dài hơn câu. Trang không được đọc lời Việt bằng giọng nước khác."""
    if 'v=giongViet();if(!v)' not in x['html']: L('giong', 'trang còn đọc bằng giọng mặc định của máy')
    f = x['phim'] / 'giong/giong.json'; J = doc(f) if f.exists() else {}; G = x['D'].get('giong') or {}
    for c in x['D']['cau']:
        k = J.get(str(c['n']))
        if not J and not G: break
        if not k or str(c['n']) not in G: L('giong', f"câu {c['n']}: thiếu giọng"); continue
        if k['loi'] != c['loi'].replace('*', ''): L('giong', f"câu {c['n']}: giọng đọc lời cũ, chạy lại giong.py")
        if not k['giong'].startswith('vi-VN'): L('giong', f"câu {c['n']}: {k['giong']} không phải giọng Việt")
        if k['dai'] > c['t1'] - c['t0'] + .01: L('giong', f"câu {c['n']}: giọng dài {k['dai']}s, câu {c['t1'] - c['t0']:.2f}s")


def k_mau(x, L):
    ch = lambda s: [D.chuan(w) for w in re.sub(r'["“”*.,:;?!…–-]', ' ', s).split() if D.chuan(w)]; M = {}
    for i, s in enumerate(x['mau']):
        w = ch(s)
        for j in range(len(w) - 5): M.setdefault(tuple(w[j:j + 6]), i)
    if len(x['mau']) != 785: L('mau', f"{len(x['mau'])} cue mẫu, phải là 785")
    w = [(a, c['cau']) for c in x['bang']['cau'] for a in ch(c['loi'])]
    for j in range(len(w) - 5):
        k = tuple(a for a, _ in w[j:j + 6])
        if k in M: L('mau', f"câu {w[j][1]}: trùng 6 từ liền với cue {M[k]}: {' '.join(k)}")


CAC = dict(tu=k_tu, gio=k_gio, gai=k_gai, vai=k_vai, hinh=k_hinh, nguon=k_nguon, may=k_may, cao=k_cao, day=k_day, giong=k_giong, mau=k_mau)
TEN = dict(tu='số từ', gio='giây liền, không hở', gai='gài được trả, nhịp, cảm xúc', vai='câu nào cũng có shot, vai, dope; hồ sơ đủ', hinh='tàng hình liền mạch', nguon='mặt bằng = trục đo = khung máy', may='máy ngoài khối, chủ thể trong khung', cao='độ cao người được nâng', day='dây, lon, thấy cả người bay', giong='giọng đọc tiếng Việt', mau='không trùng 6 từ với 785 cue')


def soi(x):
    ra = {k: [] for k in CAC}
    x['SC'] = S.Canh(x['K'], x['P'])
    for k, f in CAC.items():
        try: f(x, lambda m, c: ra[m].append(c))
        except Exception as e: ra[k].append(f'kiểm vỡ vì dữ liệu hỏng: {type(e).__name__} {e}')
    return ra


def v4(phim):
    """Ba tool V4 chạy thật. kiem_b1 ghi vào G/logs nên chép bản vào thư mục tập rồi chạy bản chép."""
    ra = {}; tam = phim / 'v4_kiem'; shutil.rmtree(tam, ignore_errors=True); tam.mkdir()
    sys.path.insert(0, str(S.GOC / 'tools/ho_so_tap/v4')); import khuon
    r = khuon.chuan(phim, tam / 'chuan'); ra['khuôn V4 (khuon.chuan)'] = [f'{k}: {v}' for k, v in _loi_khuon(r)]
    kk = S.GOC / 'tools/kiem_kich_ban'; t = (kk / 'kiem_b1.py').read_text(encoding='utf8'); d = tam / 'tools/kiem_kich_ban'; d.mkdir(parents=True); (d / 'kiem_b1.py').write_text(t.replace("sys.path.insert(0, str(ROOT / 'tools/kho_kit'))", f'sys.path.insert(0, {str(S.GOC / "tools/kho_kit")!r})').replace("ROOT / 'tools/", f"pathlib.Path({str(S.GOC)!r}) / 'tools/"), encoding='utf8'); shutil.copy(kk / 'danh_muc_bao.json', d)
    q = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(d / 'kiem_b1.py'), '--phim', str(phim)], capture_output=True, text=True, encoding='utf8'); (tam / 'kiem_b1.txt').write_text(q.stdout + q.stderr, encoding='utf8'); x = q.stdout + q.stderr
    ra['kiem_b1 V4 (bản chép)'] = [] if q.returncode == 0 else x.strip().splitlines()[-12:]
    P = D.doc(phim / 'nguon'); r = S.nuong(P, phim, tam / 'dt'); con, tach = S.loc(P, r, doc(tam / 'dt/khung.json'), doc(phim / 'b6/layout.json')['shots']) if (tam / 'dt/khung.json').exists() else (r['loi'], []); ra[f'dien_thu V4 nướng lại (tách riêng {len(tach)} báo, lý do ở cong_loc.json)'] = [f"{c['muc']} {c['shot']} {c['chu']}" for c in con]
    if (tam / 'dt/khung.json').exists() and doc(tam / 'dt/khung.json')['nguoi'] != doc(phim / 'dien_thu/khung.json')['nguoi']: ra['nướng lại trùng khung đã giao'] = ['khung.json cũ, chạy lại máy sinh']
    shutil.rmtree(tam / 'dt', ignore_errors=True); return ra


def _loi_khuon(r):
    q = []
    def di(o, d=''):
        if isinstance(o, dict):
            if o.get('tt') in ('LỖI', 'chưa có') and 'khau' in o and d.split('.')[-1] not in ('bao', 'tep'): q.append((d, o['loi'][:4] or o['xem'][:2]))
            for k, v in o.items(): di(v, f'{d}.{k}')
    di(r); return q


def hong(x):
    """Các phép làm hỏng: (tên, mục phải bắt, hàm)."""
    def s1(f): return lambda y: f(y['layout'])
    def vao(y, k): q = next(k_ for k_ in y['kx'] if k_['ten'] == k); return [(q['x0'] + q['x1']) / 2, (q['y0'] + q['y1']) / 2, (q['z0'] + q['z1']) / 2]
    def svg(ten, a, b): return lambda y: y['svg'].update({ten: re.sub(a, b, y['svg'][ten], count=1)})
    m0 = next(s for s in x['layout'] if s['trong_khung'] and not s['dac_ta_nguc'] and not s['an_hinh']); C0, M0, N0 = m0['cau'], m0['trong_khung'][0], m0['noi']; CA = x['P']['CA']; TEN0 = f'C{C0:02d}'
    c9 = lambda y: next(s for s in y['layout'] if s['shot'] == m0['shot'])
    k0 = next(k['ten'] for k in x['kx'] if k['nhom'] == N0 and k['loai'] != 'nen'); g0 = x['y']['gai'][0]; nc, nm = next(((int(n), m) for n, m in x['P']['T']['noi'].items()), (C0, M0)); cau = lambda y, n: next(c for c in y['bang']['cau'] if c['cau'] == n)
    mr = next(s for s in x['layout'] if s['trong_khung'] and not s['dac_ta_nguc'] and max(s['nang'].get(s['trong_khung'][0], [0]) if 'nang' in s else [0]) < .2); dau, mat, _ = x['SC'].dau(mr['trong_khung'][0], round((mr['t0_ms'] + mr['t1_ms']) * .015)); lung = [round(float(v), 3) for v in dau - mat * 8]; q0 = [round(float(v), 3) for v in dau]
    nv = x['P']['noi_vat']; them = [('layout đổi độ nâng', 'cao', lambda y: y['layout'][0].setdefault('nang', {}).update({next(iter(y['layout'][0]['mark'])): [40, 40]})), ('xem.html đổi dây', 'day', lambda y: y['D'].update(noi_vat=dict(day=[1], cam=[]))), ('thiếu giọng một câu', 'giong', lambda y: y['D'].update(giong={'1': 'x'}) if not y['D'].get('giong') else y['D'].update(giong={k: v for k, v in y['D']['giong'].items() if k != '3'})), ('trang đọc giọng mặc định', 'giong', lambda y: y.update(html=y['html'].replace('v=giongViet()', 'v=null')))]
    if nv['day']: them.append(('dây bám khối không có', 'day', lambda y: y['P'].update(noi_vat=dict(nv, day=[dict(nv['day'][0], den='khoi:KHONG_CO')]))))
    return [
        ('thêm 30 từ', 'tu', lambda y: y['bang']['cau'][4].update(loi=y['bang']['cau'][4]['loi'] + ' thừa' * 30, so_tu=y['bang']['cau'][4]['so_tu'] + 30)), ('bớt nửa lời', 'tu', lambda y: [c.update(loi='cụt') for c in y['bang']['cau'][:19]]), ('số từ ghi sai', 'tu', lambda y: y['bang']['cau'][2].update(so_tu=3)), ('lời b1 lệch nguồn', 'tu', lambda y: y['bang']['cau'][7].update(loi=y['bang']['cau'][7]['loi'] + ' zz')),
        ('hở 0,2 s giữa hai câu', 'gio', lambda y: y['bang']['cau'][10].update(t0=y['bang']['cau'][10]['t0'] + .2)), ('hở giữa hai shot', 'gio', s1(lambda L: L[20].update(t1_ms=L[20]['t1_ms'] - 120))), ('shot chồng nhau', 'gio', s1(lambda L: L[20].update(t1_ms=L[20]['t1_ms'] + 120))), ('mất một cụm phụ đề', 'gio', lambda y: y['sub'].pop(40)), ('dope hở', 'gio', lambda y: y['chi'][12].update(t_het=y['chi'][12]['t_het'] - .3)), ('đỉnh trước đầu', 'gio', lambda y: y['chi'][12].update(t_dinh=y['chi'][12]['t_dau'] - .1)), ('phim 91 giây', 'gio', lambda y: y['bang']['kq'].update(tong_giay=91)), ('shot 0,3 s', 'gio', s1(lambda L: L[0].update(t1_ms=300))),
        ('gài không trả', 'gai', lambda y: y['y']['gai'][0].update(tra=99)), ('chữ trả biến mất khỏi lời', 'gai', lambda y: cau(y, g0['tra']).update(loi='zz')), ('trả trước gài', 'gai', lambda y: y['y']['gai'][-1].update(gai=y['y']['gai'][-1]['tra'] + 1)), ('mất nhịp TWIST', 'gai', lambda y: [c.update(nhip=7) for c in y['bang']['cau'] if c['nhip'] == 8]), ('cảm xúc phẳng', 'gai', lambda y: [c.update(cam_xuc=0) for c in y['bang']['cau']]),
        ('câu không shot', 'vai', lambda y: y.update(layout=[s for s in y['layout'] if s['cau'] != C0])), ('câu không vai', 'vai', lambda y: next(p for p in y['pc'] if p['cau'] == C0).update(vai=[])), ('câu không dope', 'vai', lambda y: y.update(chi=[d for d in y['chi'] if d['cau'] != C0])), ('mặt cấm 74', 'vai', lambda y: y['chi'][3].update(mat='74·2')), ('mặt không có 104x', 'vai', lambda y: y['chi'][3].update(mat='999·2')), ('động tác bịa', 'vai', lambda y: y['chi'][3].update(than='bay_luon: bay')), ('hồ sơ thiếu bí mật', 'vai', lambda y: y['ho'][1].update(bi_mat='')), ('người nói vắng mặt', 'vai', lambda y: [p.update(vai=[v for v in p['vai'] if v['ma'] != nm]) for p in y['pc'] if p['cau'] == nc]), ('thiếu chỗ đứng', 'vai', lambda y: c9(y)['mark'].pop(M0)),
        ('Tép tàng hình sai lúc', 'hinh', s1(lambda L: L[0].update(an_hinh={} if L[0]['an_hinh'] else {M0: [[0, 0]]}))), ('người kể vô hình cả shot', 'hinh', lambda y: c9(y)['an_hinh'].update({M0: [[0, 0]]})),
        ('SVG mặt bằng dời máy', 'nguon', svg(TEN0 + '_mat_bang', r'(class="may" data-shot="\d+" data-p="\[)[-\d.]+', r'\g<1>77')), ('SVG trục đo vẽ lệch', 'nguon', svg(TEN0 + '_truc_do', r'(class="may".*?data-vx=")[-\d.]+', r'\g<1>5')), ('SVG mất máy', 'nguon', svg(next(iter(CA)) + '_mat_bang', r'class="may"', 'class="x"')), ('SVG dời người', 'nguon', svg(TEN0 + '_mat_bang', r'(class="ng" data-shot="\d+" data-vai="\w+" data-x=")[-\d.]+', r'\g<1>1')), ('mất bản vẽ', 'nguon', lambda y: y['svg'].pop(list(CA)[-1] + '_truc_do')), ('xem.html khác layout', 'nguon', lambda y: y['D']['shot'][3]['may'].update(p=[0, 1, 2])), ('xem.html khác khối', 'nguon', lambda y: y['D']['khoi'][3].update(x0=-99)), ('layout đổi máy mà không sinh lại', 'nguon', s1(lambda L: L[30]['may'].update(p=[a + .3 for a in L[30]['may']['p']]))), ('người đứng sai mốc', 'nguon', lambda y: c9(y)['mark'][M0].update(p=[190, 3, 5])), ('khối lệch canh.json', 'nguon', lambda y: y['kx'][3].update(x1=y['kx'][3]['x1'] + 1)), ('xem.html gọi mạng', 'nguon', lambda y: y.update(html=y['html'] + '<script src="https://x.y/z.js"></script>')), ('lỗi cú pháp nguồn', 'nguon', lambda y: y['P']['loi'].append('dòng 1: giả')),
        ('máy trong khối', 'may', lambda y: c9(y)['may'].update(p=vao(y, k0))), ('máy sang sai phía trục', 'may', lambda y: c9(y)['may'].update(p=[c9(y)['may']['p'][0], c9(y)['may']['p'][1], CA[N0]['phia_z'] - 3])), ('máy quay đi chỗ khác', 'may', lambda y: c9(y)['may'].update({k: [c9(y)['may']['p'][0], 3, c9(y)['may']['p'][2] + 60] for k in ('t', 't1')})), ('cuối đường máy lệch', 'may', lambda y: c9(y)['may'].update(t1=[c9(y)['may']['t'][0] + 60, 3, 0])), ('máy ra sau lưng', 'may', lambda y: next(s for s in y['layout'] if s['shot'] == mr['shot']).update(may=dict(mr['may'], p=lung, t=q0, p1=lung, t1=q0))), ('vật ngoài khung', 'may', lambda y: next(s for s in y['layout'] if s['vat'])['may'].update(t=[0, 40, 0], t1=[0, 40, 0])), ('dựng tường chắn giữa máy và mặt', 'may', lambda y: y['K']['khoi'].append(dict(ten=k0, p=[(a + b) / 2 for a, b in zip(c9(y)['may']['p'], c9(y)['may']['t'])], s=[6, 6, .2], R=[1, 0, 0, 0, 1, 0, 0, 0, 1], m='fff', tru=0))),
        ('chép một cue mẫu', 'mau', lambda y: y['bang']['cau'][3].update(loi=next(m for m in y['mau'] if len(m.split()) >= 9))), ('thiếu cue mẫu', 'mau', lambda y: y['mau'].pop()),
    ] + them


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--phim', default=str(BAI / 'tap')); ap.add_argument('--nhanh', action='store_true'); ap.add_argument('--tu_thu', action='store_true'); a = ap.parse_args(); phim = pathlib.Path(a.phim).resolve(); x = nap(phim); n = 0; r = soi(x)
    for k, L in r.items():
        print(('ĐẠT ' if not L else f'LỖI {len(L):3d} ') + TEN[k]); n += len(L)
        for c in L[:8]: print('    ', c)
    print(f"     {sum(c['so_tu'] for c in x['bang']['cau'])} từ, {len(x['bang']['cau'])} câu, {len(x['layout'])} shot, {len(x['chi'])} nhịp dope, {len(x['svg'])} bản vẽ, {x.get('trong', 0)} shot cố ý cho thấy chỗ trống")
    if a.tu_thu:
        if n: print('Nền chưa sạch, không tự thử được'); sys.exit(1)
        sot = 0; H = hong(x); nen = {k: v for k, v in x.items() if k not in ('SC',)}; K = nen['K']
        for ten, muc, f in H:
            y = {k: (v if k in ('K', 'phim', 'mau', 'D', 'svg', 'P') else copy.deepcopy(v)) for k, v in nen.items()}; y['svg'] = dict(x['svg']); y['mau'] = list(x['mau']); y['D'] = dict(x['D'], shot=copy.deepcopy(x['D']['shot']), khoi=copy.deepcopy(x['D']['khoi'])); y['P'] = dict(x['P'], loi=list(x['P']['loi'])); y['K'] = dict(K, khoi=copy.deepcopy(K['khoi'])); f(y); q = soi(y); bat = bool(q[muc]); sot += not bat; print(('BẮT  ' if bat else 'SÓT  ') + f'{ten} → {TEN[muc]}: {q[muc][0][:90] if bat else "không báo"}')
        print(f'Tự thử: bắt {len(H) - sot}/{len(H)}'); sys.exit(1 if sot else 0)
    if not a.nhanh:
        for k, L in v4(phim).items():
            print(('ĐẠT ' if not L else f'LỖI {len(L):3d} ') + k); n += len(L)
            for c in L[:12]: print('    ', c)
    print('KẾT: ' + ('ĐẠT' if not n else f'{n} LỖI')); sys.exit(1 if n else 0)


if __name__ == '__main__': main()
