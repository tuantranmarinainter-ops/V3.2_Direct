"""Máy sinh: nguon/ -> b1, b2, b5, b6 (khuôn V4) -> nướng diễn bằng tools/dien_thu của V4 -> tự giải máy quay -> nướng lại và chạy cổng V4.
Chỗ đứng, động tác, mặt: mô hình khai. Toạ độ máy, FOV, đường máy: máy giải trên tư thế ĐÃ NƯỚNG (đầu, mặt, tay thật), không đoán."""
import json, math, os, pathlib, re, shutil, sys, tempfile, time
os.environ.setdefault('OPENBLAS_NUM_THREADS', '1')
TAI = pathlib.Path(__file__).resolve().parent; sys.path.insert(0, str(TAI))
GOC = next(p for p in TAI.parents if (p / 'tools/dien_thu').is_dir())
sys.path[:0] = [str(GOC / 'tools/dien_thu')]
import numpy as np
import doc as D

BANG = json.loads((GOC / 'tools/mat_dong/tfe_chung/ten_mat.json').read_text(encoding='utf8'))['ma']
# mô tả thân, tay và điểm đỉnh của động tác dùng trong dope (đỉnh đo lại từ khung nướng ở ghi_dope)
TT = dict(standing_idle=('đứng thở nhẹ', 'buông'), sitting_idle=('ngồi thở nhẹ', 'đặt trên đùi'), sitting_talking=('ngồi, chồm nhẹ theo lời', 'đưa ra theo lời'), sitting_laughing=('ngồi, vai rung cười', 'ôm bụng'), sitting_dazed=('ngồi gập trước', 'buông chống đùi'),
          chi_nguc=('thẳng, ngực phồng', 'phải chạm ngực'), cui_nhin_vai=('cúi nhìn ngực', 'buông'), walk=('bước đi', 'đánh theo bước'), chay=('chồm trước, chạy', 'đánh mạnh'), bo_len=('gập thấp, bò', 'cả hai chống sàn'), khoanh_tay=('thẳng', 'khoanh trước ngực'),
          gai_dau=('hơi nghiêng', 'phải gãi đầu'), ho_gap=('gập người ho', 'che miệng'), che_mieng_cuoi=('vai rung', 'che miệng'), chi_tay=('xoay nhẹ', 'chỉ thẳng'), nghieng_dau=('nghiêng đầu', 'buông'), nervously_look_around=('quay trái phải', 'co nhẹ'),
          chap_tay=('hơi cúi', 'chắp trước ngực'), khoc_thet=('ngửa, vai giật', 'che mặt'), thinking=('đứng yên', 'chạm cằm'), lay_vai=('chồm tới', 'cả hai đưa ra nắm'), xua_tay=('chồm tới', 'xua mạnh'), dizzy_idle=('lảo đảo', 'quơ giữ thăng bằng'),
          vat_khan=('hơi cúi', 'đưa khăn lên miệng'), gio_hai_ngon=('thẳng', 'giơ hai ngón'), lying_down=('nằm ngửa', 'xuôi theo thân'), bung_tay=('mở vai', 'bung hai tay'))
# mượn động tác: lời cần, kho chưa có -> dùng động tác nào, nợ khâu K8
NO_K8 = dict(chi_nguc='nín thở', ho_gap='hắt hơi, khò khè', vat_khan='bịt khăn ướt', gio_hai_ngon='đếm nhịp')


def ghi(p, d): p = pathlib.Path(p); p.parent.mkdir(parents=True, exist_ok=True); p.write_text(d if isinstance(d, str) else json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
def doc(p): return json.loads(pathlib.Path(p).read_text(encoding='utf8'))


def roi_mat(v):
    return '→'.join(f"{b['mat']}·{b['muc']}" + (f' ở "{b["neo"]}"' if i else '') for i, b in enumerate(v['bs']))


def viet_b1(P, phim):
    T, C = P['T'], P['cau']; ten = {k: v['ten'] for k, v in P['vai'].items()}; noi_ai = T.get('noi', {})
    shot_o = lambda c, t: next(s for s in reversed(c['shot']) if s['t0'] <= t + .001)
    pc = []
    for c in C:
        do = [(q['do'], q['t0']) for q in c['cum'] if q['do']]
        pc.append(dict(cau=c['n'], noi=c['noi'], H=c.get('H', ''), S=c.get('SO') or 'huy hiệu: ' + ', '.join(f"{ten[v['ma']]} {P['vai'][v['ma']].get('huy_hieu', '')}" for v in c['vai']), P=c.get('P', '—'), C=c.get('C', ''), A=c.get('A', ''),
                       T=' + '.join({'dac_ta': 'ĐT', 'can': 'C', 'trung': 'TC', 'rong': 'R'}[s['co']] + ': ' + s['chu'] for s in c['shot']), R=[f"{d}: S{shot_o(c, t)['shot']} giây {t:.2f}, {shot_o(c, t)['ly_do']}" for d, t in do], gio=c.get('gio', ''),
                       vai=[dict(vai=ten[v['ma']], ma=v['ma'], vt=f"mốc {v['tu_moc']}" + (f" đi tới mốc {v['den_moc']}" if v['den_moc'] else ''), hd='→'.join(dict.fromkeys(b['anim'] for b in v['bs'])), mat=roi_mat(v), nhin=nhin(v), mieng='nói' if noi_ai.get(str(c['n'])) == v['ma'] else 'ngậm', ghi=v['ghi'],
                                 phan='nói' if noi_ai.get(str(c['n'])) == v['ma'] else 'nền' if v['ghi'].startswith('nền') or v['ghi'].endswith('nền') else 'diễn' if any(v['ma'] in s['chu'].replace('nguc:', '').split('+') for s in c['shot']) else 'nghe', hinh=v['hinh']) for v in c['vai']]))
    ghi(phim / 'b1/phan_canh.json', pc)
    n_do = sum(bool(q['do']) for c in C for q in c['cum'])
    ghi(phim / 'b1/bang_duyet_thoai.json', dict(kq=dict(tong_giay=T['giay'], so_cau=len(C), so_tu=P['so_tu'], tu_do=n_do, tu_do_moi_phut=round(n_do * 60 / T['giay'], 1), gio='ĐOÁN: chia theo số chữ, chưa có giọng'), nhip=T['nhip'],
        cau=[dict(cau=c['n'], nhip=c['nhip'], vai='K' if str(c['n']) not in noi_ai else 'K+' + noi_ai[str(c['n'])], loi=c['loi'].replace('*', ''), so_tu=len(c['tk']), t0=c['t0'], t1=c['t1'], cam_xuc=c['cx'], cum=[dict(cum=(q['chu'] if not q['do'] else q['chu'].replace(q['do'], f"*{q['do']}*")), t0=q['t0']) for q in c['cum']], do=[q['do'] for q in c['cum'] if q['do']], nghe_lai='') for c in C]))
    ghi(phim / 'b1/sub.json', [dict(cau=c['n'], cum=q['chu'], tu_do=q['do'], t0_ms=round(q['t0'] * 1000), t1_ms=round(q['t1'] * 1000), t_do_ms=round(q['t0'] * 1000) if q['do'] else None, loai='nhan' if q['do'] else 'thoai', nhip=c['nhip'], vai='K') for c in C for q in c['cum']])
    ghi(phim / 'b1/the.json', dict(noi={k: v['ten'] for k, v in P['CA'].items()}, ten=sorted(BANG), ten_cu={}, mat_cam=['25', '28', '29', '64', '69', '74'], dien_vien={v['ten']: dict(dang=v['dang'], nhom_tuoi=v['nhom_tuoi']) for v in P['vai'].values()}))
    ghi(phim / 'b1/vai_ma.json', {v['ten']: k for k, v in P['vai'].items() if any(x['ma'] == k for c in C for x in c['vai'])})
    vat = []
    for k, ca in P['CA'].items():
        for x in ca['khoi']:
            if x[1] != 'nen': vat.append(dict(id=x[0], loai='truyen' if any(x[0] in (c.get('P', '') + c.get('H', '')) for c in C) else 'nen', cau=','.join(str(c['n']) for c in C if x[0] in (c.get('P', '') + c.get('H', ''))), mo_ta=f"khối {x[0]} ở {ca['ten']}", khoi_xam=f'KHOI_XAM.{k}.{x[0]}', phuong_an='khối xám, thay asset ở B3', trang_thai='KHOI_XAM', bang_chung='', nguoi_lam=''))
    for t in sorted({x.strip() for c in C for x in c.get('P', '').split(',') if x.strip() and x.strip() != '—' and not re.fullmatch(r'[A-Z_0-9]+', x.strip())}): vat.append(dict(id=D.chuan(t), loai='truyen', cau=','.join(str(c['n']) for c in C if t in c.get('P', '')), mo_ta=t, khoi_xam='', phuong_an='đạo cụ cầm tay, VFX hoặc SurfaceGui, làm ở B3/1H', trang_thai='CHUA', bang_chung='', nguoi_lam=''))
    ghi(phim / 'b1/kiem_ke.json', dict(phim=T['ten'], vat=vat))
    W = [f"# {T['ten']} · kịch bản phân vai", f"Đồ vật/năng lực: **{T['vat']}**. {P['so_tu']} từ (ĐO), {T['giay']} giây (ĐOÁN, chưa có giọng).", '', '## Ba dòng', f"- Điều bị đe doạ: {T['ba_dong']['de_doa']}", f"- Vì sao dừng lướt: {T['ba_dong']['dung_luot']}", f"- Vì sao xem hết: {T['ba_dong']['xem_het']}", '', '## 1A Kinh thánh luật'] + [f'- **{k}**: {v}' for k, v in T['luat'].items()]
    W += ['', f"**Insight**: {T['insight']}", '', f"**Cơ chế**: {T['co_che']}", '', '## Gài → kích hoạt → trả', '| Mã | Chi tiết | Gài | Kích hoạt | Trả | Nghĩa mới |', '|---|---|---|---|---|---|'] + [f"| {g['id']} | {g['chi_tiet']} | C{g['gai']} | C{g['kich_hoat']} | C{g['tra']} | {g['nghia_moi']} |" for g in T['gai']]
    W += ['', '## 1B Dàn vai'] + [x for v in P['vai'].values() for x in ('', f"### {v['ten']} ({v['ma']}) · {v['tuoi']} tuổi · {v['dang']}/{v['nhom_tuoi']} · huy hiệu {v.get('huy_hieu', '')}", *(f'- {a}: {v[b]}' for a, b in (('Muốn', 'muon'), ('Sợ', 'so'), ('Chỗ thiệt', 'thiet'), ('Bí mật', 'bi_mat'), ('Dáng', 'dang_di'), ('Mặt', 'mat_net'), ('Giọng', 'giong'), ('Thói quen', 'thoi_quen'), ('Biến đổi', 'bien_doi'))), '- Quan hệ: ' + '; '.join(f'{a}: {b}' for a, b in v['quan_he'].items()))]
    W += ['', '## 1C Lời và bảng nhịp', '| Câu | Giây | % | Nhịp | Cảm xúc | Từ | Lời |', '|---|---|---|---|---|---|---|'] + [f"| {c['n']} | {c['t0']:.2f}–{c['t1']:.2f} | {100 * c['t0'] / T['giay']:.0f} | {c['nhip']} {T['nhip'][str(c['nhip'])]} | {c['cx']:+d} | {len(c['tk'])} | {c['loi'].replace('*', '**')} |" for c in C]
    W += ['', '## 1D + 1E theo câu']
    for x in pc: W += ['', f"### Câu {x['cau']} · {x['noi']} · {x['gio']}", f"- Hình chứng minh: {x['H']}", f"- Số: {x['S']}", f"- Đạo cụ: {x['P']}", f"- Chuyển cảnh: {x['C']}", f"- Âm: {x['A']}", f"- Shot: {x['T']}", '', '| Vai | Phần | Vị trí | Hành động | Mặt | Nhìn | Miệng | Ghi chú |', '|---|---|---|---|---|---|---|---|'] + [f"| {v['vai']} | {v['phan']} | {v['vt']} | {v['hd']} | {v['mat']} | {v['nhin']} | {v['mieng']} | {v['ghi']} |" for v in x['vai']]
    ghi(phim / 'b1/kich_ban_phan_vai.md', '\n'.join(W) + '\n')
    ghi(phim / 'b1/ho_so_nhan_vat.json', list(P['vai'].values()))
    ghi(phim / 'b1/y_tuong.json', {k: T[k] for k in ('vat', 'ten', 'insight', 'ba_dong', 'phuong_an', 'luat', 'co_che', 'gai')})


def nhin(v): return {'may': 'phía trước'}.get(v['nhin'], v['nhin'])


def viet_b2_b5(P, phim):
    mau = lambda h: [int(h[i:i + 2], 16) for i in (0, 2, 4)]; K = []
    for ma, ca in P['CA'].items():
        for x in ca['khoi']:
            k = dict(ten=x[0], nhom=ma, loai=x[1], **dict(zip(('x0', 'x1', 'y0', 'y1', 'z0', 'z1'), x[2:8])))
            if len(x) > 8: k['mau'] = mau(x[8])
            K.append(k)
    ghi(phim / 'b2/khoi_xam.json', dict(ghi='1 đơn vị = 1 stud; sinh từ nguon/canh.json', khoi=K))
    CHO = []
    for c in P['cau']:
        for v in c['vai']: h = D.huong(v, c['t0'], c['t0']); CHO.append([f"C{c['n']:02d}_{v['ma']}", c['noi'], v['ma'], str(c['n']), v['A'][0], v['A'][1], round(v['A'][0] + h[0], 3), round(v['A'][1] + h[2], 3)])
    ghi(phim / 'b2/cho_dung.json', dict(cho=CHO))
    (phim / 'b5/src').mkdir(parents=True, exist_ok=True); shutil.copyfile(GOC / 'tools/kho_kit/DongTac.luau', phim / 'b5/src/DongTac.luau')
    SP, TH = [], []
    for c in P['cau']:
        for v in c['vai']:
            SP.append(dict(cau=c['n'], vai=P['vai'][v['ma']]['ten'], dv=[v['ma']], moc=f"C{c['n']:02d}_{v['ma']}", tu=v['tu'], dong=list(dict.fromkeys(b['anim'] for b in v['bs'])), mat=[b['mat'] for b in v['bs']], dai=round(c['t1'] - c['t0'], 3), ma=False))
            if v['thu']: TH.append(dict(vai=v['ma'], ten=P['vai'][v['ma']]['ten'], cau=c['n'], t0=c['t0'], t1=c['t1'], loi=c['loi'].replace('*', ''), y_do=v['ghi'], nhip=[dict(t=b['t'], neo=b['neo'], anim=b['anim'], mat=b['mat'], ten_mat=BANG[b['mat']] if isinstance(BANG[b['mat']], str) else BANG[b['mat']].get('ten', b['mat']), muc=b['muc']) for b in v['bs']], tieu_chi=['đọc được cảm xúc khi tắt tiếng', 'đổi mặt đúng chữ neo', 'tay không che mặt lúc đỉnh', 'giữ thói quen: ' + P['vai'][v['ma']]['thoi_quen']]))
    ghi(phim / 'b5/thu_vai_specs.json', SP); ghi(phim / 'b5/thu_vai_chon.json', TH)
    W = ['# Thử vai: nhịp chọn để duyệt từng vai', ''] + [f"- **{x['ten']}** câu {x['cau']} ({x['t0']:.2f}–{x['t1']:.2f} s): {x['y_do']}. " + ' → '.join(f"[{n['neo']}] {n['anim']} / {n['mat']} {n['ten_mat']} ·{n['muc']}" for n in x['nhip']) for x in TH]
    W += ['', '## Động tác mượn từ kho chung (nợ khâu K8)'] + [f'- {b}: mượn `{a}`' for a, b in NO_K8.items() if any(a in x['dong'] for x in SP)]
    ghi(phim / 'b5/thu_vai.md', '\n'.join(W) + '\n')


def viet_b6(P, phim, may):
    """may: {shot: dict(p,t,p1,t1,fov,giai)}. Layout + dope + shotlist từ MỘT nguồn."""
    L, DP = [], []; C = {c['n']: c for c in P['cau']}
    for s in P['shot']:
        c = C[s['cau']]; m = may[s['shot']]; mk = {}
        for v in c['vai']:
            x0, z0, u0 = D.o(v, s['t0']); x1, z1, u1 = D.o(v, s['t1']); r = dict(p=[round(x0, 3), 3.0, round(z0, 3)], huong=D.huong(v, s['t0'], s['t1']))
            if u1 - u0 > 1e-6: r['p_cuoi'] = [round(x1, 3), 3.0, round(z1, 3)]
            mk[v['ma']] = r
        vat = s['chu'].startswith('vat:'); ng = s['chu'].startswith('nguc:'); chu = [] if vat else s['chu'].replace('nguc:', '').split('+')
        L.append(dict(shot=s['shot'], cau=s['cau'], t0_ms=round(s['t0'] * 1000), t1_ms=round(s['t1'] * 1000), noi=s['noi'], co=s['co'], lens=s['co'], fov=m['fov'], truc=P['CA'][s['noi']]['truc'], mau='insert' if vat or ng else {1: 'single'}.get(len(chu), 'nhom'), ghi=s['ly_do'],
                      may=dict(p=m['p'], t=m['t'], p1=m['p1'], t1=m['t1'], chuyen=s['cd'], do_cao=f"y={m['p'][1]:.2f}"), mark=mk, cheat={}, an=[], phai_thay=[f'mat:{chu[0]}'] if chu and not ng else [], trong_khung=chu, vat=s['chu'][4:] if vat else '', dac_ta_nguc=ng, goc=s['goc'], giai=m.get('giai', ''), nang={v['ma']: [round(D.nang(v, s['t0']), 3), round(D.nang(v, s['t1'] - .001), 3)] for v in c['vai'] if any(q for b in v['bs'] for q in b['nang'])}, an_hinh={v['ma']: v['hinh'] for v in c['vai'] if any(h == 0 for _, h in v['hinh'])}))
        V = {}
        for v in c['vai']:
            bs = [b for b in v['bs'] if b['t'] < s['t1'] - .001 and b['t1'] > s['t0'] + .001]
            V[v['ma']] = dict(nhip=[dict(t=round(max(b['t'] - s['t0'], 0), 3), anim=b['anim'], mat=b['mat']) for b in bs], nhin=nhin(v), mieng='nói' if P['T'].get('noi', {}).get(str(c['n'])) == v['ma'] else 'ngậm')
        DP.append(dict(shot=s['shot'], start=s['t0'], end=s['t1'], cau=s['cau'], vai=V, dao_cu=[] if c.get('P', '—') == '—' else [x.strip() for x in c['P'].split(',')], am_thanh=[x.strip() for x in c.get('A', '').split(',')]))
    ghi(phim / 'b6/layout.json', dict(ten=P['T']['ten'], khung='toạ độ thế giới (x,y,z), stud; máy ở phía +z mỗi cảnh; FOV dọc', lens_kit=D.CO, shots=L)); ghi(phim / 'b6/dope_sheet.json', DP)
    W = ['# Shotlist', '', '| Shot | Câu | Giây | Cảnh | Cỡ · FOV | Chủ thể | Góc | Máy p → t | Chuyển động | Lý do |', '|---|---|---|---|---|---|---|---|---|---|']
    for s, x in zip(P['shot'], L): W.append(f"| S{s['shot']} | {s['cau']} | {s['t0']:.2f}–{s['t1']:.2f} | {s['noi']} | {s['co']} · {x['fov']} | {s['chu']} | {s['goc']}° | {x['may']['p']} → {x['may']['t']} | {s['cd']}" + ('' if x['may']['p'] == x['may']['p1'] and x['may']['t'] == x['may']['t1'] else f" tới {x['may']['p1']} → {x['may']['t1']}") + f" | {s['ly_do']} |")
    ghi(phim / 'b6/shotlist.md', '\n'.join(W) + '\n'); return L


# ---------- nướng bằng V4 ----------
def nuong(P, phim, ra):
    ra = pathlib.Path(ra); ra.mkdir(parents=True, exist_ok=True); tam = ra / 'tam'; tam.mkdir(exist_ok=True); tempfile.tempdir = str(tam)
    import dien_thu as DT
    goc = DT.T4.sinh

    def sinh_nang(*a, **k):   # nâng thân ngay sau khi nướng, trước cổng V4: cổng và máy quay đều thấy độ cao thật
        luu = DT.T4.xuat

        def xuat(p_, r_, mat, B, dung, *b):
            C = {c['n']: c for c in P['cau']}
            for d in dung:
                v = {q['ma']: q for c in P['cau'] for q in c['vai'] if c['t0'] <= d['cau_t0'] + 1e-3 < c['t1']}.get(d['m'])
                if not v or not any(q for x in v['bs'] for q in x['nang']): continue
                for i, (f, (row, n)) in enumerate(zip(d['F'], d['A'])):
                    u = np.array([0, D.nang(v, f / 30), 0]); n = dict(n, dau=np.array(n['dau']) + u, khoi=[dict(k, p=(np.array(k['p']) + u).tolist()) for k in n['khoi']]); d['A'][i] = ([(np.array(p) + u, R) for p, R in row], n)
            return luu(p_, r_, mat, B, dung, *b)
        DT.T4.xuat = xuat
        return goc(*a, **k)
    DT.T4.sinh = sinh_nang
    try: r = DT.lam(phim, ra, 0., P['giay'], None, phim / 'b2/khoi_xam.json')
    finally: DT.T4.sinh = goc
    tempfile.tempdir = None; shutil.rmtree(tam, ignore_errors=True); return r


def R_q(q): x, y, z, w = q; return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


class Canh:
    """Hộp có hướng của một khung hình: khối cảnh + thân người nướng."""
    def __init__(s, K, P): s.K, s.P = K, P; s.kh = {k: [x for x in K['khoi'] if x['ten'] in {q[0] for q in P['CA'][k]['khoi']}] for k in P['CA']}

    def nguoi(s, m, f): f = min(max(f, 0), s.K['n'] - 1); return s.K['nguoi'].get(m, [None] * s.K['n'])[f]

    def dau(s, m, f):
        r = s.nguoi(m, f)
        if not r: return None
        R = R_q(r[0][3:]); return np.array(r[0][:3]), -R[:, 2], R

    def hop(s, noi, ds, f, bo=()):
        p, h, R, t = [], [], [], []
        for k in s.kh[noi]: p.append(k['p']); h.append(np.array(k['s']) / 2); R.append(np.array(k['R']).reshape(3, 3)); t.append(k['ten'])
        for m in ds:
            if m in bo: continue
            r = s.nguoi(m, f)
            if r:
                for q, a in zip(r, s.K['vai'][m]['than']): p.append(q[:3]); h.append(np.array(a['s']) / 2); R.append(R_q(q[3:])); t.append('ng:' + m)
        return np.array(p), np.array(h), np.array(R), t


def tia(o, Q, H):
    """o -> từng điểm Q có cắt hộp nào không: ma trận (Q, hộp) tham số vào, inf = không."""
    p, h, R, _ = H; a = np.einsum('kij,ki->kj', R, o - p); b = np.einsum('kij,qki->qkj', R, Q[:, None] - p[None]); d = b - a[None]; d = np.where(abs(d) < 1e-9, 1e-9, d)
    u, v = (-h - a) / d, (h - a) / d; t0, t1 = np.minimum(u, v).max(-1), np.maximum(u, v).min(-1); t0 = np.maximum(t0, 0); return np.where(t0 <= np.minimum(t1, 1), t0, np.inf)


def chieu(p, t, fov, X):
    f = t - p; f = f / np.linalg.norm(f); r = np.cross(f, (0, 1, 0)); r = r / np.linalg.norm(r); u = np.cross(r, f); d = X - p; z = d @ f; k = 1 / math.tan(math.radians(fov) / 2)
    return np.stack([d @ r / np.maximum(z, 1e-3) * k * 16 / 9, d @ u / np.maximum(z, 1e-3) * k, z], 1)   # -1..1 hai chiều, khung 9:16


MAT_PT = [(0, 0), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def diem_mat(n, le=.4):
    d, m, R = n; r = np.cross(m, (0, 1, 0)); r = r / (np.linalg.norm(r) or 1); u = np.cross(r, m); q = d + m * .6; return np.array([q + r * a * le + u * b * le for a, b in MAT_PT])



def giai(P, K, bo):
    """Giải máy cho mọi shot trên tư thế đã nướng. bo: {shot: số ứng viên bỏ qua}."""
    S = Canh(K, P); C = {c['n']: c for c in P['cau']}; ra = {}; no = []; long = 0
    for s in P['shot']:
        c = C[s['cau']]; vai = [v['ma'] for v in c['vai']]; f0, f1 = round(s['t0'] * 30), max(round(s['t1'] * 30) - 1, round(s['t0'] * 30)); F = list(dict.fromkeys([*range(f0, f1 + 1, 5), f1])); fov = D.CO[s['co']]
        chu = [] if s['chu'].startswith('vat:') else s['chu'].replace('nguc:', '').split('+'); ng = s['chu'].startswith('nguc:'); z_min = P['CA'][s['noi']]['phia_z']; box = P['CA'][s['noi']]['hop']
        hop_c = {f: S.hop(s['noi'], vai, f) for f in F}
        if chu and not ng:
            heads = {m: [S.dau(m, f) for f in F] for m in chu}; pts = np.array([h[0] for m in chu for h in heads[m]]); tam = (pts.min(0) + pts.max(0)) / 2
            ten = {'can': -.35, 'trung': -1.1, 'rong': -1.6}.get(s['co'], 0); tam = tam + (0, ten, 0)
            mh = np.mean([h[1] for h in heads[chu[0]]], 0); a0 = math.atan2(mh[0], mh[2]) if math.hypot(mh[0], mh[2]) > .25 else 0.
            if len(chu) > 1: a0 *= .4   # nhóm: máy gần chính diện sân khấu
            rong_ = max(np.ptp(pts[:, 0]), np.ptp(pts[:, 2]) * .6); d0 = {'can': 7.2, 'trung': 9.6, 'rong': 11.5, 'dac_ta': 8}[s['co']]
            d0 = max(d0, (rong_ / 2 + .9) / (math.tan(math.radians(fov) / 2) * 9 / 16) * 1.04, ((rong_ / 2 + 3.2) / (math.tan(math.radians(fov) / 2) * 9 / 16) if s['co'] == 'rong' and toan_than(S, s, chu, f0) else 0), (np.ptp(pts[:, 1]) / 2 + 1.2) / math.tan(math.radians(fov) / 2) * 1.04)
        elif ng:
            m = chu[0]; r = [S.nguoi(m, f) for f in F]; hg = -R_q(r[0][1][3:])[:, 2]; tam = np.array(r[0][1][:3]) + hg * .55 + np.array([0, .35, 0]); a0 = math.atan2(hg[0], hg[2]); d0 = 9.
        else:
            k = next(k for k in S.kh[s['noi']] if k['ten'] == s['chu'][4:]); tam = np.array(k['p']) + (0, 0, k['s'][2] / 2 + .05); a0 = 0.; n_ = max(k['s'][0] * 16 / 9, k['s'][1])
            if s['co'] == 'dac_ta' and n_ > 4: fov = 45
            d0 = max(n_ * .62 / math.tan(math.radians(fov) / 2), 5.)
        # nghiêm: giữ khoảng lùi đủ xa, đúng phía trục, không trong khối
        UV = sorted(((abs(da) / 12 + abs(dc) * 1.3 + abs(math.log(kd)) * 9, da, dc, kd) for da in (0, 8, -8, 16, -16, 26, -26, 38, -38, 50, -50, 64, -64) for dc in ((0, .8, -.6, 1.8, 3.2, 5) + ((7, 9, 12, 15) if any(max(D.nang(v, s['t0']), D.nang(v, s['t1'] - .001)) > .2 for v in c['vai']) else ())) for kd in (1, 1.18, .88, 1.4, 1.7, 2.1)), key=lambda x: x[0])
        dat, tot = 0, None
        for chat, (diem, da, dc, kd) in [(True, u) for u in UV] + [(False, u) for u in UV]:
            a = a0 + math.radians(s['goc'] + da); d = d0 * kd; cao = {'rong': 1.2, 'dac_ta': 0}.get(s['co'], .25) + s['cao'] * 1.4 + dc
            p = tam + np.array([math.sin(a) * d, cao, math.cos(a) * d]); t = tam.copy(); t[1] += 0 if s['co'] != 'rong' else -.2
            if p[1] < .5 or p[2] < z_min or not (box[0] + .3 < p[0] < box[1] - .3 and p[2] < box[3] + 14): continue
            p1, t1 = p.copy(), t.copy()
            if s['cd'] == 'day': p1 = p + (t - p) * .1
            elif s['cd'] == 'keo': p1 = p - (t - p) * .12
            elif s['cd'] == 'lia': t = t - np.array([.8, 0, 0]); t1 = t1 + np.array([.8, 0, 0])
            elif s['cd'] == 'theo': dx = np.array(S.dau(chu[0], f1)[0]) - S.dau(chu[0], f0)[0]; p = p - dx * .12 * (1, 0, 1); p1 = p1 + dx * .12 * (1, 0, 1)
            if duoc(S, s, chu, ng, F, hop_c, p, t, p1, t1, fov, z_min, chat):
                if dat < bo.get(s['shot'], 0): dat += 1; continue
                tot = (p, t, p1, t1, diem, da, dc, kd); long += not chat; break
        if tot is None:
            no.append(s['shot']); a = a0 + math.radians(s['goc']); p = tam + np.array([math.sin(a) * d0, 1., abs(math.cos(a)) * d0]); tot = (p, tam, p, tam, 99, 0, 0, 1)
        p, t, p1, t1, diem, da, dc, kd = tot; g = lambda v: [round(float(x), 3) for x in v]
        ra[s['shot']] = dict(p=g(p), t=g(t), p1=g(p1), t1=g(t1), fov=fov, giai=f'lệch góc {da}°, cao {dc:+}, xa ×{kd}' if diem < 99 else 'CHƯA GIẢI ĐƯỢC')
    print(f'   {long} shot phải nới (mặt chếch quá 57° hoặc có người chắn tiền cảnh)'); return ra, no


def toan_than(S, s, chu, f):
    """Chủ thể đang được nâng trong shot rộng: phải thấy cả người, không chỉ cái đầu."""
    c = next(c for c in S.P['cau'] if c['n'] == s['cau']); return [v['ma'] for v in c['vai'] if v['ma'] in chu and max(D.nang(v, s['t0']), D.nang(v, s['t1'] - .001)) > .2]


def duoc(S, s, chu, ng, F, hop_c, p, t, p1, t1, fov, z_min, chat):
    if chat and chu:   # tiền cảnh sạch: không ai khác chen giữa máy và chủ thể trong khung
        for m in S.K['nguoi']:
            n = S.dau(m, F[0])
            if n is None or m in chu or 'ng:' + m not in hop_c[F[0]][3]: continue
            for d in (0, -1.6):
                q = chieu(p, t, fov, np.array([n[0] + (0, d, 0)]))[0]
                if -1.6 < q[2] < np.linalg.norm(t - p) * .6 and abs(q[0]) < 1.5 and abs(q[1]) < 1.3: return False
    for a, b, f in [(p, t, f) for f in F] + [(p1, t1, f) for f in (F[0], F[-1])] + [(p + (p1 - p) * i / max(len(F) - 1, 1), t + (t1 - t) * i / max(len(F) - 1, 1), f) for i, f in enumerate(F)]:
        if a[2] < z_min: return False
        H = hop_c[f]; q = np.abs(np.einsum('kij,ki->kj', H[2], a - H[0])) - H[1]
        if (np.linalg.norm(np.maximum(q, 0), axis=1) < .6).any(): return False
        if s['co'] == 'rong':
            for m in toan_than(S, s, chu, f):
                V = chieu(a, b, fov, np.array([q[:3] for q in S.nguoi(m, f)]))
                if (V[:, 2] <= .5).any() or (abs(V[:, :2]) > .84).any(): return False
        if chu and not ng:
            for j, m in enumerate(chu):
                n = S.dau(m, f); X = diem_mat(n, .55); V = chieu(a, b, fov, X)
                if (V[:, 2] <= .5).any() or (abs(V[:, 0]) > .97).any() or (abs(V[:, 1]) > .95).any(): return False
                if j and s['co'] == 'rong': continue
                v = a - n[0]
                if j == 0 and float(n[1] @ v) / np.linalg.norm(v) < (.55 if chat else .32 if s['co'] != 'rong' else .24): return False
                Z = tia(a, diem_mat(n), H)
                for k in range(Z.shape[1]):
                    if H[3][k] == 'ng:' + m: continue
                    if (Z[:, k] < .985).sum() >= 1: return False
        elif ng:
            m = chu[0]; Z = tia(a, np.array([b]), H)[0]
            if any(z < .97 and H[3][k] != 'ng:' + m for k, z in enumerate(Z)): return False
            # tay không che ngực
            T = S.nguoi(m, f); dau = np.array(T[1][:3])
            if not (abs(chieu(a, b, fov, np.array([dau]))[0, :2]) < 1).all(): return False
        else:
            Z = tia(a, np.array([b]), H)[0]
            if any(z < .9 for z in Z): return False
            k = next(k for k in S.kh[s['noi']] if k['ten'] == s['chu'][4:]); X = np.array([np.array(k['p']) + np.array(k['s']) / 2 * (i, j, 1) for i in (-1, 1) for j in (-1, 1)]); V = chieu(a, b, fov, X)
            if (V[:, 2] < .5).any() or (abs(V[:, :2]) > 1).any(): return False
            if any(S.dau(m, f) is not None and (abs((u := chieu(a, b, fov, np.array([S.dau(m, f)[0]])))[0, 0]) < .9 and u[0, 2] > 0 and u[0, 2] < np.linalg.norm(a - b)) for m in S.K['nguoi'] if S.nguoi(m, f) and 'ng:' + m in H[3]): return False
    return True


def ghi_dope(P, phim, K):
    """Dope chi tiết theo câu x vai x nhịp: thân, tay, mặt, đạo cụ, mắt nhìn, giây đầu–đỉnh–hết. Đỉnh ĐO trên khung nướng: lúc tay hoặc đầu rời tư thế đầu nhịp xa nhất."""
    ra = []
    for c in P['cau']:
        for v in c['vai']:
            for b in v['bs']:
                f0, f1 = round(b['t'] * 30), max(round(b['t1'] * 30) - 1, round(b['t'] * 30)); N = K['nguoi'].get(v['ma'], []); A = [N[f] for f in range(f0, min(f1 + 1, len(N))) if N[f]]
                if A:
                    t0 = np.array(A[0])[:, :3]; d = [float(np.abs((np.array(x)[:, :3] - np.array(x)[1, :3]) - (t0 - t0[1]))[[0, 2, 3]].max()) for x in A]; dinh = round((f0 + int(np.argmax(d))) / 30, 3); bien = round(max(d), 2)
                else: dinh, bien = b['t'], 0
                than, tay = TT.get(b['anim'], (b['anim'], '—'))
                ra.append(dict(cau=c['n'], vai=v['ma'], neo=b['neo'], t_dau=b['t'], t_dinh=min(max(dinh, b['t']), b['t1']), t_het=b['t1'], bien_do_do=bien, than=f"{b['anim']}: {than}", tay=tay, mat=f"{b['mat']}·{b['muc']}", mat_nhin=nhin(v), dao_cu=c.get('P', '—'), hinh=dict(v['hinh'])[b['t']], chan=f"{v['tu_moc']}" + (f" → {v['den_moc']}" if v['den_moc'] and (b['t'], b['t1']) in v['di'] else ' đứng yên'), noi=P['T'].get('noi', {}).get(str(c['n'])) == v['ma']))
    ghi(phim / 'b6/dope_chi_tiet.json', ra); return ra


def may_tho(P):
    r = {}
    for s in P['shot']: x = P['CA'][s['noi']]['goc'][0]; r[s['shot']] = dict(p=[x, 5, 14], t=[x, 4, 0], p1=[x, 5, 14], t1=[x, 4, 0], fov=D.CO[s['co']])
    return r


def loc(P, r, K, L):
    """Hai loại báo của cổng V4 được tách riêng, không giấu: (1) shot chèn vật hoặc không chủ thể người: cổng c vẫn đòi người đầu tiên của mark nằm trong khung; (2) cổng f đếm cú cúi, gập người tại chỗ thành trượt chân: chỉ tách khi vai không có p_cuoi VÀ thân đo được lệch mốc đứng không quá 0,8 stud suốt shot; (3) cổng e báo chân lệch sàn ở người được nguồn cố ý nâng (^h): độ cao do mục 'cao' của kiem.py soi."""
    vat = {f"S{s['shot']}" for s in P['shot'] if s['chu'].startswith('vat:')}; LL = {f"S{x['shot']}": x for x in L}

    def cui(x):
        s = LL[x['shot']]; m = x['chu'].split()[0]; k = s['mark'].get(m)
        if not k or 'p_cuoi' in k: return False
        A = [K['nguoi'][m][f][1] for f in range(round(s['t0_ms'] * .03), min(round(s['t1_ms'] * .03), K['n'])) if K['nguoi'][m][f]]
        return bool(A) and max(math.hypot(q[0] - k['p'][0], q[2] - k['p'][2]) for q in A) <= .8
    bo = [x for x in r['loi'] if x['shot'] in LL and (x['muc'] == 'c' and x['shot'] in vat and 'ngoài khung' in x['chu'] or x['muc'] == 'f' and 'trượt' in x['chu'] and cui(x) or x['muc'] == 'e' and 'lệch sàn' in x['chu'] and any(q > .2 for q in LL[x['shot']]['nang'].get(x['chu'].split()[1], [0])))]
    return [x for x in r['loi'] if x not in bo], bo


def chay(phim, log=print, vong=3):
    phim = pathlib.Path(phim).resolve(); gio = {}; t = time.time(); P = D.doc(phim / 'nguon')
    if P['loi']:
        for x in P['loi']: log('LỖI NGUỒN', x)
        return P, None, P['loi']
    viet_b1(P, phim); viet_b2_b5(P, phim); viet_b6(P, phim, may_tho(P)); ra = phim / 'dien_thu'; gio['ghi_v4'] = time.time() - t; t = time.time()
    nuong(P, phim, ra)
    if not (ra / 'khung.json').exists():
        for x in doc(ra / 'cong_dt.json')['loi'][:20]: log('LỖI V4', x)
        return P, None, ['không nướng được']
    gio['nuong_1'] = time.time() - t; t = time.time(); K = doc(ra / 'khung.json'); bo = {}
    for v in range(vong):
        may, no = giai(P, K, bo); log(f'vòng máy {v + 1}: {len(may) - len(no)}/{len(may)} shot giải được' + (f', chưa: {["S%d" % x for x in no]}' if no else '')); L = viet_b6(P, phim, may); gio[f'giai_{v + 1}'] = time.time() - t; t = time.time()
        r = nuong(P, phim, ra); K2 = doc(ra / 'khung.json'); con, tach = loc(P, r, K2, L); gio[f'nuong_{v + 2}'] = time.time() - t; t = time.time(); log(f'cổng V4: {len(con)} lỗi, {len(tach)} mục chèn vật tách riêng')
        hong = {int(x['shot'][1:]) for x in con if x['muc'] in 'cd' and x['shot'].startswith('S')} - set(no)
        if not hong: break
        for x in hong: bo[x] = bo.get(x, 0) + 1
    ghi(ra / 'cong_loc.json', dict(con=con, tach_chen_vat=tach, ly_do=loc.__doc__, may_chua_giai=no, xem=r['xem'])); K = doc(ra / 'khung.json'); ghi_dope(P, phim, K); ghi(ra / 'gio_may.json', {k: round(x, 1) for k, x in gio.items()})
    for x in con: log('LỖI', x['muc'], x['shot'], x['chu'])
    return P, K, con + [dict(shot=f'S{x}', chu='máy chưa giải được') for x in no]


if __name__ == '__main__':
    P, K, L = chay(sys.argv[1]); print(P['so_tu'], 'từ', len(P['shot']), 'shot', len(L), 'lỗi'); sys.exit(bool(L))
