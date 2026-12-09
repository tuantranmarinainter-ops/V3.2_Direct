"""Cổng chặn bản mỏng (md/04 VD-200..216) và thiếu file (md/08).
python -I -X utf8 -B skill/kiem_day.py --phim <tập> --cong G1|G2|G3 [--xuat] [--tu_thu]
Đọc nguon/phan_vai_day.json (mô hình viết). --xuat ghi b1/phan_vai_day.md cho người đọc. Thoát 1 khi còn LỖI. Không có mức cảnh báo."""
import argparse, copy, json, math, pathlib, re, sys
TAI = pathlib.Path(__file__).resolve().parent; B = TAI.parent; sys.path[:0] = [str(TAI / 'may')]
import doc as D
COT = ('t', 'chu', 'anim', 'tay_trai', 'tay_phai', 'than', 'dau', 'mat', 'nhin', 'cam', 'toa_do', 'pha')
DAU = dict(boi_canh=12, hinh_chung_minh=21, trang_thai=1, dao_cu=8, chuyen_vao=2, am_thanh=6, shot_goi_y=10, tu_do_dinh=1, su_kien=1)
W = lambda s: len(str(s or '').split())
TB = lambda a: sum(a) / len(a) if a else 0
NHAT = re.compile(r'nhặt|đặt|đưa|nhận|buông|cầm|lấy|thả|trao|rút|đút|gài', re.I)


def kiem(phim, data=None):
    P = D.doc(phim / 'nguon'); L = []; f = phim / 'nguon/phan_vai_day.json'
    if data is None:
        if not f.exists(): return ['thiếu nguon/phan_vai_day.json (VD-200)'], P, None
        data = json.loads(f.read_text(encoding='utf8'))
    E = lambda m, *a: L.append(f'{m} ' + ' '.join(map(str, a)))
    mat105 = set(json.loads((B / 'tools/mat_dong/tfe_chung/ten_mat.json').read_text(encoding='utf8'))['ma'])
    ma_vat = {x['id'] for x in json.loads((phim / 'b1/kiem_ke.json').read_text(encoding='utf8'))['vat']} if (phim / 'b1/kiem_ke.json').exists() else set()
    vt = {v['ma']: v['ten'] for v in P['T']['vai']}; C = {c['n']: c for c in P['cau']}; khoi = {}; dau = {int(k): v for k, v in data.get('cau', {}).items()}
    moc = {(m, k) for m, x in P['CA'].items() for k in x['mark']}
    for k in data.get('khoi', []): khoi.setdefault((k['cau'], k['vai']), []).append(k)
    for n, c in C.items():
        for k, so in DAU.items():
            if W(dau.get(n, {}).get(k)) < so: E('VD-215', f'câu {n} ô {k}: {W(dau.get(n, {}).get(k))} chữ, cần ≥ {so}')
        for v in c['vai']:
            q = khoi.get((n, v['ma']), [])
            if len(q) != 1: E('VD-201', f"câu {n} vai {v['ma']}: {len(q)} khối, cần 1")
    for a in khoi:
        if a[0] not in C or a[1] not in {v['ma'] for v in C[a[0]]['vai']}: E('VD-201', 'khối thừa', a)
    tat, nh_, y_, yy, lap, dk = [], [], [], {}, {}, 0.
    cuoi = {}
    for (n, ma), q in sorted(khoi.items()):
        if n not in C or ma not in {v['ma'] for v in C[n]['vai']}: continue
        k = q[0]; c = C[n]; v = next(x for x in c['vai'] if x['ma'] == ma); N = k.get('nhip', []); o = f'câu {n} {ma}'; d = c['t1'] - c['t0']
        nen = bool(k.get('nen'))
        if nen and any(ma in s['chu'].replace('nguc:', '').split('+') and s['co'] != 'rong' for s in c['shot']): E('VD-216', o, 'có trong shot cận/trung, không được là nền'); nen = False
        can = math.ceil(d / 1.5) if nen else (1 if d < 1 else max(2, math.ceil(d / .9)))
        if not nen: dk += d
        if len(N) < can: E('VD-202', o, f'{len(N)} nhịp / {d:.2f} s, cần ≥ {can}')
        if not N: continue
        if k.get('moc') is None or (c['noi'], k['moc']) not in moc: E('VD-212', o, f"mốc {k.get('moc')} không có ở {c['noi']}")
        if W(k.get('nhin')) < 3: E('VD-208', o, 'dòng Nhìn < 3 chữ')
        if W(k.get('y')) < 8: E('VD-209', o, f"dòng Ý {W(k.get('y'))} chữ, cần ≥ 8")
        yt = ' '.join(D.chuan(x) for x in str(k.get('y', '')).split())
        if yt in yy: E('VD-209', o, 'ý trùng', yy[yt])
        yy[yt] = o; a = yt.split(); loi = ' ' + ' '.join(t[1] for t in c['tk']) + ' '
        if any(' ' + ' '.join(a[i:i + 6]) + ' ' in loi for i in range(len(a) - 5)): E('VD-209', o, 'ý chép ≥ 6 chữ của lời')
        nh_.append(W(k.get('nhin'))); y_.append(W(k.get('y')))
        if len(N) >= 3 and len({x.get('nhin') for x in N}) < 2 and not k.get('giu_nhin_ly_do'): E('VD-208', o, 'mắt không đổi đích, không có giu_nhin_ly_do')
        hop = lambda x: re.fullmatch(r'(\d+)·([123])', str(x.get('mat', '')))
        ms = [hop(x)[1].zfill(2) if hop(x) else None for x in N]
        if d >= 1 and not nen and len(set(ms)) < 2 and not k.get('giu_mat_ly_do'): E('VD-207', o, 'chỉ 1 mã mặt, không có giu_mat_ly_do')
        if abs(N[0].get('t', -9) - c['t0']) > .1: E('VD-202', o, 'nhịp đầu không ở đầu câu')
        tr = None; doi = -9
        for j, x in enumerate(N):
            p = f'{o} nhịp {j + 1}'; th = [h for h in COT if h not in x or (x[h] in ('', None))]
            if th: E('VD-200', p, 'thiếu ô', ','.join(th)); continue
            if not c['t0'] - .001 <= x['t'] <= c['t1'] + .001: E('VD-202', p, f"giây {x['t']} ngoài câu {c['t0']}–{c['t1']}")
            if tr and not nen and not .38 - 1e-6 <= x['t'] - tr['t'] <= .95 + 1e-6: E('VD-202', p, f"cách nhịp trước {x['t'] - tr['t']:.2f} s, cần 0,38–0,95")
            i = [z for z in range(len(c['tk'])) if D.tim(c['tk'][z:], x['chu']) == 0 and D.chuan(x['chu'])]
            if not i or min(abs(c['tt'][z] - x['t']) for z in i) > .10: E('VD-203', p, f"chữ \"{x['chu']}\" không khớp lời ở giây {x['t']}")
            for h in ('tay_trai', 'tay_phai'):
                s = str(x[h]); g = re.match(r'giữ:\s*(.*)', s)
                if s.strip() in ('-', '—', 'yên') or (W(g[1]) < 2 if g else W(s) < 3): E('VD-204', p, f'{h}: "{s}" quá ngắn')
                if not g: lap.setdefault(s, []).append(p)
            if W(x['than']) < 2: E('VD-205', p, 'thân < 2 chữ')
            if W(x['dau']) < 2: E('VD-206', p, 'đầu < 2 chữ')
            m = hop(x)
            if not m or m[1].zfill(2) not in mat105: E('VD-207', p, f"mặt {x['mat']} sai")
            elif m[1].zfill(2) in ('25', '28', '29', '64', '69', '74'): E('VD-207', p, f'mặt cấm {m[1]}')
            if tr and x['mat'] != tr.get('mat'):
                if x['t'] - doi < .4 - 1e-6: E('VD-207', p, 'đổi mặt cách < 0,4 s')
                doi = x['t']
            if not re.match(r'@\S|may$|—', str(x['nhin'])) or (str(x['nhin']).startswith('—') and W(x['nhin']) < 2): E('VD-208', p, f"mắt nhìn \"{x['nhin']}\" sai (nhìn — phải kèm cớ)")
            if x['nhin'] == 'may' and n not in (min(C), max(C)): E('VD-208', p, 'nhìn máy chỉ ở câu mở và câu chốt')
            g = re.fullmatch(r'P (\S+), T (\S+)', str(x['cam']))
            if not g: E('VD-211', p, f"cầm \"{x['cam']}\" sai khuôn")
            else:
                for z in g.groups():
                    if z != '-' and z not in ma_vat: E('VD-211', p, f'mã {z} không có trong kiem_ke.json')
                tt = tr['cam'] if tr else cuoi.get(ma)
                if tt and tt != x['cam'] and not (NHAT.search(x['tay_trai'] + ' ' + x['tay_phai']) or (j == 0 and W(dau.get(n, {}).get('su_kien')) > 1)): E('VD-211', p, f"đổi món {tt} → {x['cam']} không có động từ")
                cuoi[ma] = x['cam']
            try:
                X, Y, Z = (float(z.replace(',', '.')) for z in str(x['toa_do']).split(';')); ox, oz, _ = D.o(v, x['t'])
                if math.hypot(X - ox, Z - oz) > .05 or abs(Y - D.nang(v, x['t'])) > .05: E('VD-212', p, f"toạ độ {x['toa_do']} lệch mốc ({ox:.2f}; {D.nang(v, x['t']):.2f}; {oz:.2f})")
            except ValueError: E('VD-212', p, 'toạ độ không phải 3 số')
            if x['pha'] not in ('da', 'dinh', 'thu', 'giu'): E('VD-210', p, f"pha {x['pha']} lạ")
            if tr and [x[h] for h in COT[2:8]] == [tr.get(h) for h in COT[2:8]]: E('VD-213', p, 'giống hệt nhịp trước')
            tr = x; tat.append((x, k))
        du = [x for x in N if all(h in x for h in COT)]
        if du:
            for h, f_, ng in (('tay', lambda x: W(x['tay_trai']) + W(x['tay_phai']), 4 if nen else 5), ('than', lambda x: W(x['than']), 2.5), ('dau', lambda x: W(x['dau']), 3.4)):
                if TB([f_(x) for x in du]) < ng - 1e-9: E('VD-204/205/206', o, f'{h} trung bình {TB([f_(x) for x in du]):.1f} chữ, cần ≥ {ng}')
            if not nen and not any(x['pha'] == 'dinh' for x in du): E('VD-210', o, 'không có nhịp đỉnh')
            if len(du) >= 3:
                for j, x in enumerate(du):
                    if x['pha'] == 'dinh' and x.get('lon') and (j == 0 or du[j - 1]['pha'] != 'da' or j + 1 == len(du) or du[j + 1]['pha'] != 'thu'): E('VD-210', o, f'nhịp {j + 1} đỉnh lớn thiếu đà hoặc thu')
    for n, c in C.items():
        s = {}
        for v in c['vai']:
            q = khoi.get((n, v['ma']))
            if q and q[0].get('nhip'): t = json.dumps([[x.get(h) for h in COT[2:8]] for x in q[0]['nhip']], ensure_ascii=False); s.setdefault(t, []).append(v['ma'])
        for z in s.values():
            if len(z) > 1: E('VD-213', f'câu {n}: {z} diễn giống hệt nhau')
    for s, q in lap.items():
        if len(q) > 3: E('VD-213', f'ô tay "{s}" lặp {len(q)} lần: {q[:4]}')
    T = [x for x, _ in tat]; n_ = len(T)
    if T:
        pt = lambda f_: sum(map(bool, map(f_, T))) / n_
        tong = [(TB(nh_) >= 6, 'VD-208', f'Nhìn trung bình {TB(nh_):.1f}, cần ≥ 6'), (TB(y_) >= 11, 'VD-209', f'Ý trung bình {TB(y_):.1f}, cần ≥ 11'),
                (pt(lambda x: re.search(r'\d+([.,]\d+)?\s*(°|độ|stud)', x['than'])) >= .12, 'VD-205', 'thân có số đo < 12% nhịp'), (pt(lambda x: re.search(r'\d+\s*(°|độ)', x['dau'])) >= .20, 'VD-206', 'đầu có số độ < 20% nhịp'),
                (pt(lambda x: re.search(r'về |nhìn|theo |@|sang |xuống |lên ', x['dau'])) >= .5, 'VD-206', 'đầu có đích < 50% nhịp'),
                (pt(lambda x: '(' in x['anim'] or re.search('tay|cam|noi|talking', x['anim'])) >= .9, 'VD-204', 'nhịp có lớp tay/động tác tay < 90%'),
                (len({x['mat'].split('·')[0] for x in T}) >= min(20, int(1.5 * len(C))), 'VD-207', f"{len({x['mat'].split('·')[0] for x in T})} mã mặt, cần ≥ {min(20, int(1.5 * len(C)))}"), (pt(lambda x: x['mat'].startswith(('00', '0·'))) <= .3, 'VD-207', 'mã 00 > 30%'),
                (.25 <= pt(lambda x: x['pha'] in ('da', 'thu')) <= .40, 'VD-210', f"đà+thu {pt(lambda x: x['pha'] in ('da', 'thu')):.0%}, cần 25–40%"),
                (pt(lambda x: x.get('dung_yen_co_y')) <= .1, 'VD-214', 'đứng yên có ý > 10%'), (n_ >= 1.2 * dk - 1e-9, 'VD-218', f'{n_} nhịp, cần ≥ {math.ceil(1.2 * dk)}')]
        for ok, m, s in tong:
            if not ok: E(m, 'toàn tập:', s)
        for x, k in tat:
            if x.get('dung_yen_co_y') and not x.get('ly_do'): E('VD-214', f"câu {k['cau']} {k['vai']}: đứng yên thiếu ly_do")
    return L, P, data


def file_thieu(phim, cong):
    t = (B / 'md/08_KHUON_FILE.md').read_text(encoding='utf8'); L = []
    for g, f, so in re.findall(r'^\| (G[123]) \| `([^`]+)` \| (\d+) \|', t, re.M):
        if g > cong: continue
        p = phim / f
        if not p.exists(): L.append(f'FILE {g}: thiếu {f}')
        elif p.stat().st_size < int(so): L.append(f'FILE {g}: {f} chỉ {p.stat().st_size} byte, cần ≥ {so}')
    return L


def xuat(phim, P, d):
    o = [f"# Phân vai dày: {P['T']['ten']}", '', 'Máy xuất từ `nguon/phan_vai_day.json`. Giờ ĐOÁN tới khi có giọng thật.', '']; vt = {v['ma']: v['ten'] for v in P['T']['vai']}
    for c in P['cau']:
        o += [f"## Câu {c['n']} · {c['t0']:.2f}–{c['t1']:.2f} s · {c['noi']}", '', '> ' + c['loi'], '']; h = d.get('cau', {}).get(str(c['n']), {})
        o += [f'- **{k}:** {h.get(k, "")}' for k in DAU] + ['']
        for k in d['khoi']:
            if k['cau'] != c['n']: continue
            o += [f"**{vt.get(k['vai'], k['vai'])}** · `{k.get('moc')}`", f"Nhìn: {k.get('nhin')}. Ý: {k.get('y')}.", '', '| Giây | Chữ | Anim nền + lớp tay | Tay trái | Tay phải | Thân | Đầu | Mặt·mức | Mắt nhìn | Cầm | Toạ độ | Pha |', '|' + '---|' * 12]
            o += ['| ' + ' | '.join(str(x.get(z, '')) for z in COT) + ' |' for x in k['nhip']] + ['']
    (phim / 'b1/phan_vai_day.md').write_text('\n'.join(o), encoding='utf8', newline='\n')


def mau_tot(P):
    """Dữ liệu tổng hợp để thử máy: không phải kịch bản."""
    d = dict(cau={str(c['n']): {k: ' '.join(f'chữ{i}' for i in range(n)) for k, n in DAU.items()} for c in P['cau']}, khoi=[]); z = 0
    for c in P['cau']:
        for v in c['vai']:
            b = [0]
            for i in range(1, len(c['tk'])):
                if c['tt'][i] - c['tt'][b[-1]] >= .5: b.append(i)
            N = []
            for j, i in enumerate(b):
                z += 1; t = c['tt'][i]; x, zz, _ = D.o(v, t)
                N.append(dict(t=t, chu=c['tk'][i][0], anim='standing_idle + tay_dua(P)', tay_trai=f'giữ: tì hông {z}', tay_phai=f'nhấc lên điểm {z}', than=f'cúi trước {z % 30}°', dau=f'xoay {z % 60}° về phía bạn', mat=f'{[1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15, 16, 17, 18, 19, 20, 21, 22][z % 22]:02d}·2', nhin='@A' if j % 2 else '@B', cam='P -, T -', toa_do=f'{x:.3f};{D.nang(v, t):.3f};{zz:.3f}', pha=('giu', 'da', 'dinh')[j % 3]))
            if not any(x['pha'] == 'dinh' for x in N): N[0]['pha'] = 'dinh'
            d['khoi'].append(dict(cau=c['n'], vai=v['ma'], moc=v['tu_moc'], nhin='nhìn bạn rồi quay sang vật', y=' '.join(f"y{c['n']}{v['ma']}{i}" for i in range(12)), giu_mat_ly_do='thử', nhip=N))
    return d


def tu_thu(phim):
    P = D.doc(phim / 'nguon'); g = mau_tot(P); L0 = set(kiem(phim, g)[0]); nen = [x for x in L0 if not x.startswith(('VD-202', 'VD-207', 'VD-210'))]
    print('mẫu tổng hợp còn lỗi ngoài nhóm nhịp/mặt/pha:', nen[:3]); hong = []
    def th(ma, f): hong.append((ma, f))
    th('VD-201', lambda d: d['khoi'].pop()); th('VD-215', lambda d: d['cau']['1'].update(boi_canh='ngắn'))
    th('VD-202', lambda d: d['khoi'][0].update(nhip=d['khoi'][0]['nhip'][:1])); th('VD-209', lambda d: d['khoi'][0].update(y='quá ngắn')); th('VD-209', lambda d: d['khoi'][0].update(y=d['khoi'][1]['y']))
    th('VD-208', lambda d: d['khoi'][0].update(nhin='—'))
    for h, v, m in (('tay_trai', '-', 'VD-204'), ('tay_phai', 'yên', 'VD-204'), ('than', 'cúi', 'VD-205'), ('dau', 'gật', 'VD-206'), ('mat', '25·2', 'VD-207'), ('mat', '106·1', 'VD-207'), ('nhin', 'bạn', 'VD-208'), ('cam', 'P MA_LA, T -', 'VD-211'), ('toa_do', '99;0;99', 'VD-212'), ('pha', 'x', 'VD-210'), ('chu', 'khôngcó', 'VD-203'), ('tay_trai', '', 'VD-200'), ('t', 999, 'VD-202')): th(m, lambda d, h=h, v=v: d['khoi'][0]['nhip'][0].update({h: v}))
    th('VD-213', lambda d: [x.update(tay_phai='nhấc lên cao') for x in d['khoi'][0]['nhip'][:2] + d['khoi'][1]['nhip'][:2] + d['khoi'][2]['nhip'][:2]])
    th('VD-213', lambda d: d['khoi'][1].update(nhip=d['khoi'][0]['nhip'])); th('VD-216', lambda d: [k.update(nen=True) for k in d['khoi']])
    th('VD-214', lambda d: [x.update(dung_yen_co_y=True) for k in d['khoi'] for x in k['nhip']]); th('VD-218', lambda d: [k.update(nhip=k['nhip'][:1]) for k in d['khoi']])
    bat = 0
    for m, f in hong:
        d = copy.deepcopy(g); f(d); moi = [x for x in kiem(phim, d)[0] if x not in L0 and x.startswith(m)]; bat += bool(moi); print('BẮT ' if moi else 'LỌT ', m, (moi or [''])[0][:100])
    print(f'Tự thử: bắt {bat}/{len(hong)}'); return bat != len(hong) or bool(nen)


if __name__ == '__main__':
    a = argparse.ArgumentParser(); a.add_argument('--phim', required=True); a.add_argument('--cong', default='G3', choices=('G1', 'G2', 'G3')); a.add_argument('--xuat', action='store_true'); a.add_argument('--tu_thu', action='store_true'); a = a.parse_args(); phim = pathlib.Path(a.phim)
    if a.tu_thu: sys.exit(tu_thu(phim))
    L, d = [], None
    if a.cong != 'G1': L, P, d = kiem(phim)
    if a.xuat and d: xuat(phim, P, d)
    L += file_thieu(phim, a.cong); print('\n'.join(L[:80])); print(f'{len(L)} LỖI' + ('' if L else ': ĐẠT mức dày')); sys.exit(bool(L))
