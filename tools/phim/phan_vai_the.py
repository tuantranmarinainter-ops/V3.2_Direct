"""Ba thẻ của khâu Phân vai: the/phan-canh.html, boi-canh.html, phan-vai-day.html. Chạy SAU phan_vai.py.
python -I -X utf8 -B phan_vai_the.py   Chỉ đọc nguon/ và tap/nguon, chỉ ghi ba thẻ. Còn LỖI thì thoát 1, không ghi."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu as _dl, luat_tap as _lt   # code chung: dữ liệu ở thư mục tập TAP
J = _dl('phan_vai_the', {}); LT = _lt('phan_vai_the')   # J: bảng riêng tập (tap_phan_vai_the.json); LT: luật riêng tập (luat_tap_phan_vai_the.py) hoặc None
import copy, hashlib, html, json, math, pathlib, re, sys
O = TAP; sys.path.insert(0, str(O))
import phan_vai as PV, phan_vai_truc as TR, may_nhap as MN
e, D = html.escape, PV.D
D.DI = tuple(PV.DI)
X = PV.nap(); CANH = json.loads((O / 'tap/nguon/canh.json').read_text(encoding='utf8')); DAY = json.loads((O / 'tap/nguon/phan_vai_day.json').read_text(encoding='utf8')); P = D.doc(O / 'tap/nguon')
SANG = J.get('SANG') or PV._mat_bang()['sang']   # giờ của câu -> ánh sáng: tap_phan_vai_the.json nếu có, không thì dòng S của nguon/mat_bang.txt
VI = dict(PV.HT, **J.get('VI_THEM', {}))
CO = dict(dac_ta='đặc tả', can='cận', trung='trung', toan='toàn', rong='rộng'); DOAN = [tuple(q) for q in J.get('DOAN')] if J.get('DOAN') else PV.giai_doan()   # các đoạn câu: tap_phan_vai_the.json DOAN, không có thì của Phân vai
NGOI = set(J.get('NGOI', []))   # khối để ngồi, người chạm là đúng


def viet(t): return re.sub(r'\b[A-Z][A-Z_]+\b', lambda q: VI.get(q[0], q[0]), t)
def sang(c): return J.get('SANG_NOI', {}).get(c['noi']) or SANG.get(c['gio'], '')


def goi(ma, tien, kho, mo_dau, nhom, them=lambda i, b: b):
    """nhom: [(mã, tên, [(id, đầu đề, thân)])]. Nút duyệt mượn từ ho_so.py, kho riêng."""
    J = re.search(r"JS = r'''(.*?)'''", (_MA / 'ho_so.py').read_text(encoding='utf8'), re.S)[1]; assert J.count('duyet_ho_so') == 1
    J = J.replace('duyet_ho_so', kho).replace('hs-', tien + '-')
    r = f'<style>.{tien} .luoi{{grid-template-columns:minmax(0,1fr)}}.{tien} .o{{min-width:0}}.{tien} td,.{tien} th{{padding:4px 10px 4px 0;vertical-align:top;text-align:left;min-width:4em}}.{tien} svg.mb{{width:100%;height:auto;max-width:900px;display:block}}.{tien} ul{{margin:4px 0;padding-left:1.2em}}</style>{mo_dau}<div id="{tien}-bang" class="{tien}"><p id="{tien}-tong"></p><p id="{tien}-tb" role="status"></p><div class="hstop">' + ''.join(f'<button type="button" data-mo="{m}" aria-pressed="false">{e(t)}<small></small></button>' for m, t, _ in nhom) + f'</div><label class="loc"><input type="checkbox" id="{tien}-loc">Ẩn mục đã ưng</label>'
    for m, t, ds in nhom:
        r += f'<section class="hs" id="{tien}-{m}" data-vai="{m}" hidden><div class="hsdau"><div><h3>{e(t)}</h3><p class="dem"></p></div></div><div class="luoi">'
        for i, d, b in ds:
            r += f'<div class="o" data-id="{i}" data-bam="{hashlib.sha256(b.encode()).hexdigest()[:10]}"><div class="dau"><b>{e(d)}</b></div>{them(i, b)}<div class="nut"><button type="button" data-tt="ung" aria-pressed="false">Ưng</button><button type="button" data-tt="sua" aria-pressed="false">Cần sửa</button><span class="kq" role="status"></span></div><label class="ghi" hidden>Muốn sửa thế nào<textarea rows="2"></textarea></label></div>'
        r += '</div></section>'
    (O / f'the/{ma}.html').write_text(r + f'</div><script>{J}</script>', encoding='utf8', newline='\n')


def soat_canh(x):
    L = []
    for n in x['loi']:
        c = x['cau'].get(n)
        if not c: L.append(f'câu {n}: thiếu khối'); continue
        L += [f'câu {n}: ô {k} trống' for k in 'HPACTR' if len(c.get(k, '').strip()) < 3]
        if not c['S'] or any(not q['ly'] for q in c['S']): L.append(f'câu {n}: thiếu shot gợi ý')
        if not sang(c): L.append(f'câu {n}: chưa có ánh sáng')
        a = c.get('R', '').split('=')[0].strip().lower()
        if a and a not in x['loi'][n].lower(): L.append(f'câu {n}: chữ đỏ "{a}" không có trong lời')
        for h in c.get('H', '').split(';'):
            if '=' not in h: L.append(f'câu {n}: hình chứng minh "{h.strip()}" không gắn chữ')
        tr = x['cau'].get(n - 1)
        if tr and (tr['noi'][:3] != c['noi'][:3] or tr['gio'] != c['gio']) and not re.search('nối|tối|sáng|qua|chiều', c.get('C', '')): L.append(f'câu {n}: đổi nơi hoặc giờ, thiếu cầu nối')
    return L


def soat_noi(canh, pp):
    L = []
    def va(m, x, z, o):
        for b in canh[m]['khoi']:
            if b[1] in ('cung', 'vat') and b[4] < 4 and b[5] > .9 and b[0] not in NGOI and b[2] - .4 < x < b[3] + .4 and b[6] - .4 < z < b[7] + .4: L.append(f'{o} xuyên khối {b[0]}')
    for m, c in canh.items():
        x0, x1, z0, z1 = c['hop']
        for t, (x, z, hx, hz) in c['mark'].items():
            if not (x0 <= x <= x1 and z0 <= z <= z1): L.append(f'{m}: mốc {t} ngoài hộp')
            if z > c['phia_z']: L.append(f'{m}: mốc {t} sang phía máy')
            if not .9 < math.hypot(hx, hz) < 1.1: L.append(f'{m}: mốc {t} không có hướng')
            if not any(b[1] == 'nen' and b[5] == 0 and b[2] <= x <= b[3] and b[6] <= z <= b[7] for b in c['khoi']): L.append(f'{m}: mốc {t} hở hoặc chìm sàn')
            va(m, x, z, f'{m}: mốc {t}')
        g = [(t, *c['mark'][t][:2]) for q in PV.NHOM.values() for t in (r[0] for r in q) if t in c['mark']]
        L += [f'{m}: {a[0]} và {b[0]} trong nhóm lồng thân, dưới 2,3 stud' for i, a in enumerate(g) for b in g[:i] if math.hypot(a[1] - b[1], a[2] - b[2]) < 2.295]
    for c in pp:
        for k in range(9):
            t = c['t0'] + (c['t1'] - .01 - c['t0']) * k / 8; q = [(v['ma'], *D.o(v, t)[:2]) for v in c['vai']]
            for i, a in enumerate(q):
                va(c['noi'], a[1], a[2], f"câu {c['n']}: đường của {a[0]}")
                for b in q[:i]:
                    if math.hypot(a[1] - b[1], a[2] - b[2]) < 1.2: L.append(f"câu {c['n']}: {a[0]} và {b[0]} dính người, dưới 1,2 stud")
    return list(dict.fromkeys(L))


# Chữ chạm: câu -> (hai vai, chữ lúc chạm). Xa nhất 1,8 stud (tay R6 dài khoảng 2), gần nhất 1,2 là luật dính người. Dữ liệu ở tap_phan_vai_the.json.
CHAM = {int(k): tuple(v) for k, v in J.get('CHAM', {}).items()}
HUONG = {int(k): tuple(v) for k, v in J.get('HUONG', {}).items()}   # câu -> vai phải quay mặt về thứ đang nhìn
# Khối -> (cao đáy, cao đỉnh, rộng, màu) theo kiem_ke.json; None là kiểm kê không ghi số.
KE = {k: tuple(tuple(x) if isinstance(x, list) else x for x in v) for k, v in J.get('KE', {}).items()}
HK = J.get('HAU_TO_KHOI')   # đuôi tên khối của các bản mặt bằng cùng nơi (NGOV, NGOD...): {tien, re, ten}


def cach(c, a, b, chu): # khoảng cách hai vai ở chữ đó
    V = {v['ma']: v for v in c['vai']}; t = c['tt'][PV.vi_tri(X['loi'][c['n']], chu)] + (.01 if chu != 'nắm tay' else 0)
    p, q = D.o(V[a], t), D.o(V[b], t); return math.hypot(p[0] - q[0], p[1] - q[1])


def goc_(m, dich): # độ giữa hướng mốc và hướng tới đích
    a, b = dich[0] - m[0], dich[1] - m[1]; return math.degrees(math.acos(max(-1, min(1, (a * m[2] + b * m[3]) / (math.hypot(a, b) or 1) / math.hypot(m[2], m[3])))))


def soat_dung(canh, pp):
    """L02, L03, L05–L14, L16, L17: chạm, hướng mặt, khối theo kiểm kê, che mặt, đi xuyên người, xe quét qua người."""
    L = []; P_ = {c['n']: c for c in pp}
    for n, (a, b, chu) in CHAM.items():
        d = cach(P_[n], a, b, chu)
        if d > 1.8: L.append(f'câu {n}: {a} và {b} chạm mà cách {d:.2f} stud')
    co = {}
    for m, c in canh.items():
        for b in c['khoi']: co.setdefault(re.sub(HK['re'], '', b[0]) if HK and m.startswith(HK['tien']) else b[0], []).append(b)
    for k, (day, dinh, rong, mau) in KE.items():
        if k not in co: L.append(f'thiếu khối {k} theo kiểm kê'); continue
        for b in co[k]:
            for x, q in ((b[4], day), (b[5], dinh), (b[3] - b[2], rong)):
                if q is not None and not (q[0] - .01 <= x <= q[1] + .01 if isinstance(q, tuple) else abs(x - q) < .011): L.append(f'khối {b[0]}: {x:.2f} khác kiểm kê {q}')
            if mau and not int(b[8][4:], 16) > int(b[8][:2], 16): L.append(f'khối {b[0]}: màu {b[8]} không phải xanh dương')
    if LT: LT.dung_khoi(globals(), L, canh, co)
    for c in pp:
        mk = canh[c['noi']]['mark']; kh = {b[0]: ((b[2] + b[3]) / 2, (b[6] + b[7]) / 2) for b in canh[c['noi']]['khoi']}; ng = {v['ma']: v for v in c['vai']}
        if LT: LT.dung_huong(globals(), L, c, mk, kh, ng)
        for v in c['vai']:   # vật cao đứng trước mặt người, về phía máy
            for t in (c['t0'], c['t1'] - .01):
                x, z, _ = D.o(v, t)
                for b in canh[c['noi']]['khoi']:
                    if b[1] != 'nen' and b[4] < 2 and b[5] > 3 and b[0] not in J.get('KHONG_CHE', []) and b[2] - .3 < x < b[3] + .3 and b[6] > z: L.append(f"câu {c['n']}: {b[0]} che mặt {v['ma']}")
        for v in c['vai']:   # đường đi xuyên chỗ người khác vừa đứng
            if not v['di']: continue
            for o in c['vai']:
                if o is v: continue
                p = (o['A'][0], o['A'][1]); a, b = v['A'], v['B']; w = (b[0] - a[0]) ** 2 + (b[1] - a[1]) ** 2; u = max(0, min(1, ((p[0] - a[0]) * (b[0] - a[0]) + (p[1] - a[1]) * (b[1] - a[1])) / (w or 1)))
                if 0 < u < 1 and math.hypot(a[0] + u * (b[0] - a[0]) - p[0], a[1] + u * (b[1] - a[1]) - p[1]) < 1.1: L.append(f"câu {c['n']}: {v['ma']} đi xuyên chỗ {o['ma']}")
        if LT: LT.dung_xe(globals(), L, c, canh, ng)
    return list(dict.fromkeys(L))


def day_xe(n): return LT.day_xe(globals(), n) if LT else False


def loi_di(m):
    """Mọi vai đổi chỗ ở nơi này: đi trong câu, hoặc đổi mốc giữa hai câu (cắt cảnh); kèm vật đi theo."""
    r = []; O_ = {c['n']: c for c in P['cau']}
    for c in P['cau']:
        if c['noi'] != m: continue
        tr = O_.get(c['n'] - 1)
        for v in c['vai']:
            u = next((u for u in tr['vai'] if u['ma'] == v['ma']), None) if tr and tr['noi'][:3] == m[:3] else None
            if u:
                a, b = CANH[tr['noi']], CANH[m]; d = math.hypot(u['B'][0] - a['goc'][0] - v['A'][0] + b['goc'][0], u['B'][1] - v['A'][1])
                if d > .05: r.append(f"câu {c['n']} {VI[v['ma']]}: cắt cảnh, dời {u['den_moc'] or u['tu_moc']} → {v['tu_moc']} ({d:.1f} stud)")
            if v['den_moc']: r.append(f"câu {c['n']} {VI[v['ma']]}: đi {v['tu_moc']} → {v['den_moc']} ({math.hypot(v['A'][0] - v['B'][0], v['A'][1] - v['B'][1]):.1f} stud)")
            if LT: r += LT.loi_di_vai(globals(), c, v)
        if LT: r += LT.loi_di_cau(globals(), c)
    return r


def soat_day(d):
    L, co = [], {(c['n'], v['ma']): (c, v) for c in P['cau'] for v in c['vai']}; thay = {(k['cau'], k['vai']) for k in d['khoi']}
    L += [f'thiếu bảng {k}' for k in co if k not in thay]
    for k in d['khoi']:
        o = f"câu {k['cau']} {k['vai']}"
        if (k['cau'], k['vai']) not in co: L.append(o + ' thừa'); continue
        c, v = co[k['cau'], k['vai']]
        M = {PV.vi_tri(X['loi'][c['n']], q) if q else 0: a for a, q in PV.bang('nguon/cam_xuc.txt')[k['vai'], c['n']][0]}
        for i, n in enumerate(k['nhip']):
            p = f'{o} nhịp {i + 1}'; L += [f'{p} trống ô {q}' for q in ('chu', 'anim', 'tay_trai', 'tay_phai', 'than', 'dau', 'mat', 'nhin', 'cam', 'toa_do', 'pha') if not str(n.get(q, '')).strip()]
            j = next((j for j, t in enumerate(c['tt']) if abs(t - n['t']) < .01), None)
            if j is None: L.append(p + ' không rơi đúng chữ'); continue
            if c['tk'][j][0].strip('"“”.,:;?!*').lower() != n['chu'].strip('"“”.,:;?!*').lower(): L.append(f"{p} ghi chữ {n['chu']}, lời là {c['tk'][j][0]}")
            if n['mat'] != M[max(i_ for i_ in M if i_ <= j)]: L.append(f"{p} mặt {n['mat']} lệch Đường cảm xúc")
            if i and n['pha'] == k['nhip'][i - 1]['pha'] == 'dinh': L.append(p + ' hai đỉnh liền nhau')
            if not v['den_moc'] and re.search(r'(bước|chạy|đi) (ra |tới |lùi )?\d|\d bước', n['than']): L.append(p + ' chữ có quãng bước mà toạ độ đứng yên')
            if PV.cam_chu(' '.join(n[q] for q in ('tay_trai', 'tay_phai', 'than', 'dau'))): L.append(p + ' có chữ ngón, khuỷu, gối')
            g = n['toa_do'].split('; '); q = D.o(v, n['t'])
            cho = .05 + k.get('gian_cach_stud', 0) + (20 if n.get('di_chan') or n.get('den_noi') or (i == 0 and k.get('noi_khoi')) else 0)   # lệch có lý do ghi trong bảng: giãn cách hai vai, đi bằng chân, nối khối (phan_vai.py 01/12)
            if len(g) != 3 or math.hypot(float(g[0]) - q[0], float(g[2]) - q[1]) > cho: L.append(p + ' toạ độ lệch mốc')
            if i and not .379 <= n['t'] - k['nhip'][i - 1]['t'] <= .952: L.append(p + ' quá sát hoặc quá hở')
    return L


def doi_chung():
    return LT.doi_chung(globals()) if LT else []


def mat_bang(m, c):
    x0, x1, z0, _ = c['hop']; z1 = c['phia_z'] + 5; s = 900 / (x1 - x0); X_ = lambda x: (x - x0) * s; Z_ = lambda z: (z - z0) * s; h = (z1 - z0) * s
    dung = {t for q in P['cau'] if q['noi'] == m for v in q['vai'] for t in (v['tu_moc'], v['den_moc'])} | {g[0] for q in P['cau'] if q['noi'] == m for v in q['vai'] if v['ma'] in PV.NHOM for g in PV.NHOM[v['ma']]}
    r = f'<svg class="mb" viewBox="0 0 900 {h:.0f}" role="img" aria-label="Mặt bằng {e(c["ten"])}"><rect width="900" height="{h:.0f}" fill="#1b262e"/>'
    for b in c['khoi']:
        if b[1] != 'nen': r += f'<rect x="{X_(b[2]):.0f}" y="{Z_(b[6]):.0f}" width="{max(4, (b[3] - b[2]) * s):.0f}" height="{max(4, (b[7] - b[6]) * s):.0f}" fill="#{b[8] if len(b) > 8 else "55636d"}" fill-opacity=".6"><title>{e(ten_khoi(b[0]))}</title></rect>'
    y = Z_(c['phia_z']); r += f'<line x1="0" x2="900" y1="{y:.0f}" y2="{y:.0f}" stroke="#f2717f" stroke-dasharray="8 6"/><text x="8" y="{y + 20:.0f}" fill="#f2717f" font-size="15">Máy chỉ đứng dưới vạch này</text>'
    mk = sorted((t for t in c['mark'] if t in dung), key=lambda t: c['mark'][t][0])
    for i, t in enumerate(mk): x, z, hx, hz = c['mark'][t]; a, b = X_(x), Z_(z); r += f'<line x1="{a:.0f}" y1="{b:.0f}" x2="{a + hx * 18:.0f}" y2="{b + hz * 18:.0f}" stroke="#ff9a4d" stroke-width="2"/><circle cx="{a:.0f}" cy="{b:.0f}" r="5" fill="#ff9a4d"/><text x="{a:.0f}" y="{b - 9 - (i % 3) * 14:.0f}" fill="#e9eff2" font-size="13" text-anchor="middle">{i + 1}</text>'
    return r + '</svg>', mk


def truc_do(LL):
    """Hàm chèn hình trục đo vào từng nơi, SAU khi tính băm: chữ và băm duyệt giữ nguyên."""
    SO = {m: {t: i + 1 for i, t in enumerate(mat_bang(m, c)[1])} for m, c in CANH.items()}; NC = {m: TR.nhom_cau(P, m, PV.NHOM) for m in CANH}
    ve = lambda m, ds, **k: TR.hinh(CANH, P, PV.NHOM, VI, ten_khoi, m, ds, SO[m], **k)
    H = {m: [ve(m, ds, du=not i) for i, ds in enumerate(NC[m])] for m in CANH}; MAY = {q['n']: [MN.may(CANH[q['noi']], q, s, D.o, PV.NHOM, ten_khoi) for s in q['shot']] for q in P['cau']}; CAU = {m: [(q['n'], ve(m, [q['n']], may=MAY[q['n']])) for q in P['cau'] if q['noi'] == m] for m in CANH}
    dcm = MN.doi_chung(); ml = [(n, i + 1, x) for n, ks in MAY.items() for i, k in enumerate(ks) for x in k['loi']]; print('máy nháp:', sum(map(len, MAY.values())), 'shot,', len(ml), 'chỗ cần xem', ml, 'đối chứng', sum(b for _, b in dcm), '/', len(dcm))
    if not all(b for _, b in dcm) or any(s.count('data-may=') != sum('x' in k for k in MAY[n]) for m in CANH for n, s in CAU[m]): sys.exit(1)
    CC = dict(dung='đứng yên', day='đẩy vào', lia='lia', theo='đi theo')
    def ghi_may(n):
        r = '<ol class="mn">'
        for k in MAY[n]:
            t = f'{CO[k["co"]]} {", ".join(VI.get(a, viet(a.replace("vat:", ""))) for a in k["ct"])}, lệch {k["goc"]}°, {"trên cao" if k["cao"] else "ngang mắt"}, cách {k["xa"]:.1f} stud, {"ống hẹp " + format(k["fov"], ".0f") + "° (lùi sau trục), " if "x" in k and k["fov"] < 39 else ""}{CC.get(k["cd"], k["cd"])}: {k["ly"]}' if 'x' in k else ''
            r += f'<li{" class=mnl" if k["loi"] else ""}>{e(t)}' + (' <b>' + e('; '.join(viet(x) for x in k['loi'])) + '</b>' if k['loi'] else '') + '</li>'
        return r + '</ol>'
    tk = f'<p><b>Máy quay nháp:</b> {sum(map(len, MAY.values()))} shot của {len(X['cau'])} câu, {len({(n, i) for n, i, _ in ml})} shot máy báo cần xem (màu đỏ). Tính từ cỡ cảnh và góc ở Phân cảnh, chưa theo dáng thật. Máy chốt làm sau Thử vai.</p>'
    L = TR.soat(CANH, H) + [f'câu {n}: thiếu khối' for m in CANH for n, s in CAU[m] if s.count('data-vat=') != len(CANH[m]['khoi'])]; LL['Trục đo'] = L
    thu = LT.truc_thu(globals(), H, ve, NC) if LT else []
    bat = [len(TR.soat(CANH, h)) > len(TR.soat(CANH, H)) for _, h in thu]; print('trục đo:', {m: len(h) for m, h in H.items()}, sum(map(len, CAU.values())), 'câu,', len(L), 'LỖI', *L[:12], 'đối chứng bắt', sum(bat), '/', len(bat))
    if L or not all(bat): sys.exit(1)
    fig = lambda s, t: f'<figure><label>{s}<input type="checkbox" aria-label="Phóng to hình"></label><figcaption>{e(t)}</figcaption></figure>'
    def them(i, b):
        m = i.split('~')[1]; mb, duoi = re.match(r'(.*?</p><svg class="mb".*?</svg>)(.*)', b, re.S).groups(); dau, sv = mb.split('<svg', 1)
        ten = lambda ds: 'Trục đo, câu ' + ', '.join(map(str, ds))
        return '<style>.td-hai{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin:8px 0}.td-hai figure{margin:0;min-width:0}.td-hai figure:has(:checked){grid-column:1/-1}.td-hai svg{width:100%!important;max-width:none!important;height:auto;display:block}.td-hai label{display:block;cursor:zoom-in;position:relative}.td-hai input{position:absolute;right:6px;top:6px}.td-hai figcaption{font-size:.85rem}@media(max-width:700px){.td-hai{grid-template-columns:1fr}}</style>' * (m == next(iter(CANH))) + dau + '<div class="td-hai">' + fig('<svg' + sv, 'Mặt bằng') + ''.join(fig(s, ten(d)) for s, d in zip(H[m], NC[m])) + '</div><p><small>Bấm hình để phóng to. Số trên đầu người trùng số mặt bằng và bảng. Mũi tên trắng là hướng mặt, nét đứt là đường đi, chấm xám là mốc chưa dùng. Chiều cao cột người chỉ minh hoạ. Góc nhìn từ phía máy.</small></p>' + '<style>.mn{margin:4px 0 0;padding-left:1.4em;font-size:.85rem}.mn .mnl{color:#f2717f}</style>' * (m == next(iter(CANH))) + (tk if m == next(iter(CANH)) else '') + f'<details open><summary>Máy quay nháp trên trục đo, từng câu ({len(CAU[m])} câu, {sum(len(MAY[n]) for n, _ in CAU[m])} shot)</summary><p><small>Hộp xanh có số là máy, vạch dọc là chân máy, tia là hướng ngắm, quạt mờ là vùng thấy trên mặt đất (góc mở 40°, hẹp hơn khi máy phải lùi sau vạch trục). Màu đỏ là máy bị che hoặc qua trục.</small></p><div class="td-hai">' + ''.join(fig(s, f'Câu {n}').replace('</figure>', ghi_may(n) + '</figure>') for n, s in CAU[m]) + '</div></details>' + duoi
    return them


def ten_khoi(k):
    if k.startswith('CUA_'): return 'cửa nhà'
    h = J.get('HAU_TO_KHOI', {}).get('ten'); k = re.sub(h, '', k) if h and k not in VI else k; return VI.get(k, k.lower().replace('_', ' '))


def main():
    LL = {'Phân cảnh': soat_canh(X), 'Bối cảnh': soat_noi(CANH, P['cau']), 'Chỗ đứng': soat_dung(CANH, P['cau']), 'Phân vai dày': soat_day(DAY)}
    for k, L in LL.items(): print(k, len(L), 'LỖI', *L[:20], sep='\n  ')
    dc = doi_chung(); print('đối chứng bắt', sum(b for _, b in dc), '/', len(dc), [t for t, b in dc if not b])
    if any(LL.values()) or not all(b for _, b in dc): sys.exit(1)
    cho = '<p><b>Chờ bạn duyệt.</b> Máy soát 0 lỗi. Máy chỉ đếm và đo, không biết hay hay dở.</p>'
    def chia(f): return [(f'D{i}', f'Câu {a}–{b}', [f(n) for n in range(a, b + 1)]) for i, (a, b) in enumerate(DOAN)]
    def canh1(n):
        c = X['cau'][n]; shot = '; '.join(CO[q['co']] + (f' từ “{q["neo"]}”' if q['neo'] else '') + ': ' + q['ly'] for q in c['S'])
        hinh = ''.join(f'<li><b>{e(a.strip())}</b>: {e(viet(b.strip()))}</li>' for a, b in (q.split('=', 1) for q in c['H'].split(';')))
        return f'CANH~{n}', f'Câu {n}', f'<p class="cy">{e(X["loi"][n])}</p><p><b>Nơi, giờ, ánh sáng:</b> {e(PV.TEN_NOI[c["noi"]])}, {e(c["gio"])}, {e(sang(c))}.</p><p><b>Hình chứng minh:</b></p><ul>{hinh}</ul><p><b>Trạng thái:</b> {e(viet(c["T"]))}.</p><p><b>Đạo cụ:</b> {e(viet(c["P"]))}.</p><p><b>Chuyển vào:</b> {e(c["C"])}. <b>Âm thanh:</b> {e(c["A"])}.</p><p><b>Từ đỏ và đỉnh hình:</b> {e(viet(c["R"]))}.</p><p><b>Shot gợi ý:</b> {e(viet(shot))}.</p>'
    goi('phan-canh', 'pc', 'duyet_phan_canh', f'<p>{len(X["cau"])} khối, mỗi câu một khối. Ánh sáng tôi tự chọn theo giờ của câu.</p>' + cho, chia(canh1))
    ng = []
    for m, c in CANH.items():
        s, mk = mat_bang(m, c); hang = ''
        for i, t in enumerate(mk):
            ai = {}
            for q in P['cau']:
                for v in q['vai']:
                    if q['noi'] == m and t in (v['tu_moc'], v['den_moc'], *(g[0] for g in PV.NHOM.get(v['ma'], ()))): ai.setdefault(v['ma'], []).append(str(q['n']))
            hang += f'<tr><td>{i + 1}</td><td>{e(t)}</td><td>{c["mark"][t][0] - c["goc"][0]:.1f}</td><td>{c["mark"][t][1]:.1f}</td><td>{e("; ".join(VI[a] + ": câu " + ", ".join(b) for a, b in ai.items()))}</td></tr>'
        cap = [(math.hypot(a[1] - b[1], a[2] - b[2]), VI[a[0]], VI[b[0]], q['n']) for q in P['cau'] if q['noi'] == m for p in [[(v['ma'], *D.o(v, q['t1'] - .01)[:2]) for v in q['vai']]] for i, a in enumerate(p) for b in p[:i]]
        gan = min(cap, default=None); di = '; '.join(loi_di(m))
        vat = ', '.join(dict.fromkeys(ten_khoi(b[0]) for b in c['khoi'] if b[1] != 'nen'))
        ng.append((m, c['ten'], [(f'NOI~{m}', c['ten'], f'<p>Câu {", ".join(str(n) for n, q in X["cau"].items() if q["noi"] == m)}.</p>{s}<p>Chấm cam là chỗ đứng, số khớp bảng dưới, vạch cam là hướng mặt. Khối mờ là vật.</p><p><b>Trục 180°:</b> chạy ngang khung. <b>Phía máy:</b> dưới vạch đỏ, không qua trục.</p><p><b>Vật chắn và vật phải thấy:</b> {e(vat)}.</p><p><b>Lối đi:</b> {e(di) or "không ai đi"}.</p><p><b>Khoảng cách gần nhất:</b> ' + (f'{e(gan[1])} và {e(gan[2])}, câu {gan[3]}, {gan[0]:.1f} stud' if gan else 'mỗi câu chỉ một người') + f'.</p><div class="cuon"><table><tr><th>Số</th><th>Mốc</th><th>Ngang</th><th>Sâu</th><th>Ai đứng, câu nào</th></tr>{hang}</table></div>')]))
    goi('boi-canh', 'bc', 'duyet_boi_canh', '<p>Mỗi nơi xếp theo thứ tự: mặt bằng, trục đo chỗ đứng, máy quay nháp từng câu, bảng mốc.</p>' + J.get('GHI_BOI_CANH', '') + '' + cho, ng, truc_do(LL))
    COT = (('chu', 'Chữ'), ('anim', 'Động tác'), ('tay_trai', 'Tay trái'), ('tay_phai', 'Tay phải'), ('than', 'Thân'), ('dau', 'Đầu'), ('mat', 'Mặt'), ('nhin', 'Mắt nhìn'), ('cam', 'Cầm'), ('toa_do', 'Toạ độ'), ('pha', 'Pha')); PHA = dict(da='đà', dinh='đỉnh', thu='thu', giu='giữ')
    TEN = dict(re.findall(r'(\w+)=([^|\']+)', re.search(r"TEN = dict\(x.split\('='\) for x in '''(.*?)'''", (_MA / 'dong_tac.py').read_text(encoding='utf8'), re.S)[1]))
    def o(q, h):
        if h == 'anim': a = q[h].split(' ')[0]; return TEN.get(a, a)
        if h == 'pha': return PHA[q[h]]
        t = viet(q[h].replace('@', '')); return t.replace('P -', 'phải trống').replace('T -', 'trái trống') if h == 'cam' else t
    def day1(n):
        t = ''
        for k in DAY['khoi']:
            if k['cau'] == n: t += f'<details><summary>{e(VI[k["vai"]])}: {len(k["nhip"])} nhịp</summary><div class="cuon"><table><tr><th>Giây</th>' + ''.join(f'<th>{x}</th>' for _, x in COT) + '</tr>' + ''.join(f'<tr{" style=opacity:.65" if q["may_chen"] else ""}><td>{q["t"]:.2f}</td>' + ''.join(f'<td>{e(o(q, h))}</td>' for h, _ in COT) + '</tr>' for q in k['nhip']) + '</table></div></details>'
        return f'DAY~{n}', f'Câu {n}', f'<p class="cy">{e(X["loi"][n])}</p>' + (t or '<p>Không có vai, không có bảng nhịp.</p>')
    N = [q for k in DAY['khoi'] for q in k['nhip']]
    goi('phan-vai-day', 'pd', 'duyet_phan_vai_day', f'<p>{len(DAY["khoi"])} bảng, {len(N)} nhịp, mỗi nhịp 12 ô. {sum(not q["may_chen"] for q in N)} nhịp viết tay. {sum(q["may_chen"] for q in N)} nhịp mờ là máy chen: chỉ giữ dáng trước đó. Giờ là giờ ước.</p>' + cho, chia(day1))


if __name__ == '__main__': main()
