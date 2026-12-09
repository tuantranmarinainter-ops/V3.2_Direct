"""Đọc nguon/dong_tac.txt + nguon/cam_xuc.txt → soát → hình động R6 (nguon/dong_tac_anh/) → the/dong-tac.html.
Chạy sau cam_xuc.py: python -I -X utf8 -B dong_tac.py [--soat FILE]. Có --soat thì chỉ soát. Mã 1 khi còn LỖI.
Hình dựng bằng máy của V4.2 (chỉ đọc): tools/ban_ve. Động tác = tools/kho_kit/DongTac.luau + dong_tac_moi.luau (nháp). Máy không biết động tác có đẹp hay không."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, tep_loi, du_lieu   # code chung: dữ liệu ở thư mục tập TAP
import base64, collections, hashlib, html, io, json, pathlib, re, sys
from concurrent.futures import ProcessPoolExecutor
O = TAP
GOC = _GOC
sys.path[:0] = [str(O), str(GOC / 'quy_trinh_v42/tools/ban_ve')]
import mat_anh as MA
e = html.escape
KHO_F, MOI_F = GOC / 'tools/kho_kit/DongTac.luau', O / 'dong_tac_moi.luau'
CAM_MAT = {'20', '25', '28', '29', '64', '69', '74'}
CHU = 4.9
_DT = du_lieu('dong_tac', {})   # bảng riêng tập: tap_dong_tac.json
LAP = _DT.get('lap', '')
DO_O = {(v, n): tuple(x) for v, n, x in _DT.get('do_o', [])}  # đồ theo Ô, mỗi chặng một món
DO = _DT.get('do', {})
CAP = set(_DT.get('cap', []))
TU = {(v, n): x for v, n, x in _DT.get('tu', [])}
_HS = json.loads((O / 'nguon/ho_so.json').read_text(encoding='utf8')) if (O / 'nguon/ho_so.json').exists() else []
_HS = _HS['vai'] if isinstance(_HS, dict) else _HS
HSD = {v['ma']: v for v in _HS}   # hồ sơ vai: da, Gà hay không (ga_r6.da_vai / la_ga)
sys.path.insert(0, str(_GOC / 'tools/kit')); import ga_r6 as GA   # người Gà R6 (04/12): ảnh 2.1 vẽ bằng lưới Gà, không khối R6 cũ
MAU = {v['ma']: (v['ao'], v['quan'], v['toc']) for v in _HS}   # màu áo, quần, tóc: lấy từ Hồ sơ; tap_dong_tac.json khoá 'mau' đè lên nếu có
MAU.update({k: tuple(v) for k, v in _DT.get('mau', {}).items()})
DANG = {v['ma']: v['dang'][0] for v in _HS if v.get('dang')}   # dáng: lấy từ Hồ sơ; khoá 'dang' đè lên nếu có
DANG.update(_DT.get('dang', {}))
TEN = dict(x.split('=') for x in '''ngoi_xuong=Ngồi xuống bên con|standing_idle=Đứng thở|head_nod_yes=Gật đầu|chay=Chạy|xua_tay=Xua tay|lying_down=Nằm|nervously_look_around=Liếc lo lắng|looking_around=Ngó quanh|walk=Đi|hands_forward_gesture=Đưa hai tay ra|chi_tay=Chỉ tay|thoughtful_head_shake=Lắc đầu nhẹ|thoughtful_head_nod=Gật gù|khoanh_tay=Khoanh tay|chong_cam=Chống cằm|nghieng_nhin=Nghiêng đầu nhìn|noi_to_nam_tay=Nắm tay mẹ, nói thật to|step_backward=Lùi một bước|gai_dau=Gãi đầu|tay_vao_tui=Đút túi|acknowledging=Gật gù nói|chap_tay=Chắp tay|cuoi_ngua_dung=Cười ngửa người|sitting_idle=Ngồi thở|quet=Quét|cam_choi=Đứng cầm chổi|run_tay=Tay run trên chổi|roi_choi=Rơi chổi|cui_nhat=Cúi nhặt|day_xe_rac=Đẩy xe rác|day_xe_cui=Cúi đầu đẩy xe|vuot_toc=Vuốt tóc con|tay_lo_lung=Tay dừng giữa chừng|hon_tran=Hôn trán|xo_dep=Xỏ dép cho con|keo_men=Kéo mền|ngoi_nhin=Ngồi nhìn con|quay_vach=Quay mặt vô vách|cui_mat=Cúi mặt|quay_mat=Quay mặt đi|quay_mat_choi=Quay mặt, cầm chổi|quay_lai=Quay lại nhìn|nguoc_len=Ngước lên|chia_giay=Chìa giấy|gap_giay=Gập giấy nhét túi|bit_mui=Bịt mũi|len_mui_ha=Đưa tay lên mũi rồi hạ|nhon_vuot_toc=Nhón chân vuốt tóc mẹ|vo_tay=Vỗ tay|nam_tay=Nắm tay mẹ|duoc_nam_tay=Được con nắm tay|om_riet=Ôm riết con|om_lai=Ôm lại mẹ|hat=Hát cầm mic|ha_mic=Hạ mic|giu_ghe=Vỗ ghế giữ chỗ|ghe_mat=Ghé mắt qua rào|cui_nhin=Cúi nhìn|so_tay=Đưa tay chạm|giat_minh=Giật bắn|giat_minh_choi=Khựng, cầm chổi|xiu=Vai sụp|ghi_so=Cầm bút ghi sổ|om_so=Ôm sổ|vay_di=Vẫy, đi trước|cui_di_theo=Cúi đầu đi|mo_cua=Vịn cửa ló ra|tay_len_nguc=Tay lên ngực|cho_xo_dep=Nhấc chân cho xỏ dép|the_tay=Giơ tay thề'''.split('|'))


class _Ten(dict):
    def __missing__(self, k): return k   # tên Việt thiếu thì lấy chính tên mã, không báo lỗi


TEN = _Ten(TEN); TEN.update(_DT.get('ten', {}))   # tap_dong_tac.json khoá 'ten': thêm tên Việt cho động tác riêng của tập
MOI_TXT = MOI_F.read_text(encoding='utf8') if MOI_F.exists() else ''   # dong_tac_moi.luau không có thì coi rỗng


def lua():
    a, b = KHO_F.read_text(encoding='utf8'), MOI_TXT
    assert a.count('\nM.D = D\n') == 1
    a = a.replace('\nM.D = D\n', '\n' + b + '\nM.D = D\n')
    moi = sorted(set(re.findall(r'^D\.(\w+)\s*=', b, re.M)))
    a = a.replace('M.LAP = LAP\n', f'M.LAP = LAP\nfor w in ("{LAP}"):gmatch("%S+") do LAP[w] = true end\nlocal MOI = {{}} for w in ("{" ".join(moi)}"):gmatch("%S+") do MOI[w] = true end\n', 1)
    s = 'or math.min(t, d.dur), B)'
    assert a.count(s) == 1  # động tác mới không bị kẹp giờ: giữ dáng mà vẫn thở
    bl = 'if i > 1 and t - ds[i][2] < .15 then local tr = ds[i - 1] S = M.tron(mot1(tr[1], t - tr[2], B), S, ss((t - ds[i][2]) / .15)) end'
    assert a.count(bl) == 1   # đoạn chuyển giữa hai anim: thời gian pha trộn lấy từ nhịp (tron, 0,2–0,3 s) nếu có, mặc định giữ .15 như cũ (I.1.2.h 03/12)
    a = a.replace(bl, 'local w = ds[i][3] or .15 if i > 1 and t - ds[i][2] < w then local tr = ds[i - 1] S = M.tron(mot1(tr[1], t - tr[2], B), S, ss((t - ds[i][2]) / w)) end')
    a = a.replace(s, 'or (MOI[ten] and t) or math.min(t, d.dur), B)')
    m1 = 'local function mot1(ten, t, B) local d = D[ten] return d.f(LAP[ten] and (t % d.dur) or (MOI[ten] and t) or math.min(t, d.dur), B) end'
    assert a.count(m1) == 1   # mối nối vòng lặp (I.1.2.h 03/12): anim LAP có dáng cuối khác dáng đầu (gai_dau, vuot_toc, nhon_vuot_toc, nervously_look_around…) bật 70–150° trong một khung 10 fps tại chỗ lặp; ở phần cuối mỗi vòng (≤ .25 s) ease về dáng đầu (smoothstep), anim kín (cùng dáng) không đổi
    a = a.replace(m1, 'local function mot1(ten, t, B) local d = D[ten] if LAP[ten] then local u = t % d.dur local S = d.f(u, B) local w = math.min(.25, d.dur / 3) if u > d.dur - w then S = M.tron(S, d.f(0, B), ss((u - (d.dur - w)) / w)) end return S end return d.f((MOI[ten] and t) or math.min(t, d.dur), B) end')
    f = O / 'nguon/_dong_tac_ghep.luau'; f.write_text(a, encoding='utf8', newline='\n')
    return f, moi


def doc(f, mat_khau):
    L, A, v = [], {m: {} for m in MA.VAI}, ''
    for so, d in enumerate(f.read_text(encoding='utf8').splitlines(), 1):
        if not d.strip() or d[0] == '#': continue
        if d[0] == '@':
            v = d[1:].strip()
            if v not in A: L.append(f'vai lạ {v}'); A[v] = {}
            continue
        p = d.split('|')
        if len(p) != 3: L.append(f'dòng {so}: {len(p)} cột'); continue
        n = int(p[0])
        if n not in loi: L.append(f'dòng {so}: không có câu {n}'); continue
        if n in A[v]: L.append(f'{v} câu {n}: trùng')
        ch, tr = [], -1
        for i, c in enumerate(p[1].split('→')):
            m = re.fullmatch(r'(\w+)(?: ở "([^"]+)")?', c)
            if not m: L.append(f'{v} câu {n}: chặng sai dạng {c}'); continue
            ten, chu = m.groups()
            if ten not in mat_khau: L.append(f'{v} câu {n}: động tác {ten} không có trong kho và bản nháp')
            if (i == 0) == bool(chu): L.append(f'{v} câu {n}: chặng {i + 1} thừa hoặc thiếu chữ đổi')
            vt = loi[n].lower().find(chu.lower()) if chu else -1
            if chu and vt < 0: L.append(f'{v} câu {n}: không có chữ "{chu}"')
            elif chu and vt <= tr: L.append(f'{v} câu {n}: chữ "{chu}" sai thứ tự')
            if ch and ch[-1][0] == ten: L.append(f'{v} câu {n}: đổi mà không đổi')
            tr = max(tr, vt); ch.append((ten, giay(n, chu) if chu and vt >= 0 else 0., chu))
        if not p[2].strip(): L.append(f'{v} câu {n}: thiếu cột đang làm gì')
        A[v][n] = dict(c=ch, viec=p[2], goc=d)
    for v in A:
        for n in sorted(set(MAT[v]) - set(A[v])): L.append(f'{v} câu {n}: có mặt mà thiếu động tác')
        for n in sorted(set(A[v]) - set(MAT[v])): L.append(f'{v} câu {n}: có động tác mà không có mặt')
        ns = sorted(A[v])
        for a, b, c in zip(ns, ns[1:], ns[2:]):
            if c - a == 2 and len({tuple(x[0] for x in A[v][k]['c']) for k in (a, b, c)}) == 1: L.append(f'{v} câu {a}–{c}: ba câu liền một động tác, dễ đơ')
        st = sum(x['c'] == [('standing_idle', 0., None)] for x in A[v].values())
        if len(ns) > 8 and st * 4 > len(ns): L.append(f'{v}: đứng thở suông {st}/{len(ns)} câu')
    return A, MAT_LOI + L


def giay(n, chu): return len(re.findall(r'\w+', loi[n][:loi[n].lower().find(chu.lower())])) / CHU


loi = {int(m[1]): m[2].replace('[LẬT] ', '') for m in re.finditer(r'^(\d+)\|[^|]*\|[^|]*\|[^|]*\|(.*)$', tep_loi().read_text(encoding='utf8'), re.M)}
DAI = {n: len(re.findall(r'\w+', s)) / CHU for n, s in loi.items()}
MAT, v = {m: {} for m in MA.VAI}, ''
MAT_LOI = []   # cụm G 04/12: chặng mặt đầu có neo "ở" thì khung 0 không có mặt nào (IndexError lúc dựng hình) -> báo LỖI ở soát
if not (O / 'nguon/cam_xuc.txt').exists(): sys.exit(f'Thiếu file {O / "nguon/cam_xuc.txt"} (khâu 2.1: viết theo khuôn quy_trinh_v42/skill/mau/mau_cam_xuc.txt trước dong_tac.txt)')
for d in (O / 'nguon/cam_xuc.txt').read_text(encoding='utf8').splitlines():
    if d[:1] == '@': v = d[1:]
    elif re.match(r'\d+\|', d):
        n, c, _ = d.split('|'); n = int(n)
        MAT[v][n] = [(m[1], giay(n, m[2]) if m[2] else 0.) for m in re.finditer(r'(\d\d)·\d(?: ở "([^"]+)")?', c)]
        if MAT[v][n] and MAT[v][n][0][1] > 0: MAT_LOI.append(f'cam_xuc.txt {v} câu {n}: chặng mặt đầu không được có ở "chữ" (mặt phải có từ đầu câu)')
bang = {m[1]: m[2] for m in re.finditer(r'^\| (\d+) \| ([^|]+?) \|', (GOC / 'tools/mat_dong/tfe_chung/bang_mat_ngan.md').read_text(encoding='utf8'), re.M)}

W, H, FPS = 144, 168, 8
_dt = {}


def khung(vai, tu, ds, t, ma, doo=None):
    import importlib.util as IU, numpy as np, nguoi as NG, ve3d
    if 'x' not in _dt: sp = IU.spec_from_file_location('may_dt', GOC / 'quy_trinh_v42/tools/ban_ve/dong_tac.py'); DT = IU.module_from_spec(sp); sp.loader.exec_module(DT); _dt['x'] = DT.DongTac(O / 'nguon/_dong_tac_ghep.luau')
    S = _dt['x'].tai('ngoi' if tu == 'ngoi' else 'dung', False, ds, t)
    dg = DANG.get(vai, 'chuan'); that = {n: dict(s=NG.SD[dg][n][:3], m=(0, 0, 0)) for n in NG.BP if n != 'Head'}
    hx = lambda x: tuple(int(x[i:i + 2], 16) for i in (0, 2, 4))
    ao, quan, _ = (hx(x) for x in MAU[vai]); hs = HSD.get(vai, {'ma': vai}); da = hx(GA.da_vai(hs))
    tuoi = MA.VAI[vai][0]
    r = NG.dung_nguoi('X', that, da, (0, 0), 0, (0, 1), tu, None, S, None)['khoi'][:6]   # chỉ lấy tư thế 6 khối; hình là người Gà R6 (luật 95f1470), không còn khối R6 cũ + tóc
    hd = r[0]; R = np.array(hd['R']).reshape(3, 3) @ NG.DUNG.T; hp = np.array(hd['p']); s = (hd['s'][1], hd['s'][0], hd['s'][2])
    ph = [(hp, R, s)] + [(np.array(k['p']), np.array(k['R']).reshape(3, 3), k['s']) for k in r[1:6]]
    ga = GA.khoi_ve3d(ph, da, ao, quan, GA.la_ga(hs), 'X')
    ga += GA.mat_ve3d(hp, R, s, np.asarray(anh_mat(tuoi, ma)), 'X')   # mặt Tuan Emotion dán cong lên dải mặt Gà (như khung 3D)
    r = ga + r[6:]; r_tay = {4: ph[4], 5: ph[5]}
    ch = max(i for i, x in enumerate(ds) if x[1] <= t + 1e-6); dt = t - ds[ch][1]
    mon = (doo[ch] if doo else DO.get(ds[ch][0]) or '').split('+')
    dau = lambda b: np.array(b['p']) - np.array(b['R']).reshape(3, 3) @ (0, b['s'][1] / 2, 0)
    tay_k = {j: dict(p=list(r_tay[j][0]), R=r_tay[j][1].ravel().tolist(), s=list(r_tay[j][2])) for j in (4, 5)}
    ar = tay_k[5]; Ra = np.array(ar['R']).reshape(3, 3); tay, trai = dau(ar), dau(tay_k[4])

    def choi(a, b, h=None):  # cán từ a (ngọn) xuống b (đầu quét)
        a, b = np.array(a, float), np.array(b, float); d = a - b; dai = float(np.linalg.norm(d)); u = d / dai; x = np.cross(u, (0, 0, 1) if abs(u[2]) < .9 else (0, 1, 0)); x /= np.linalg.norm(x); R = np.stack([x, u, np.cross(x, u)], 1)
        return [NG.khoi((a + b) / 2, (.16, dai, .16), R, (150, 105, 60), 'X'), NG.khoi(a - u * dai * .4 if h is None else h, (.24, .7, .24), R, (200, 60, 55), 'X'), NG.khoi(b + u * .3, (.8, .7, .3), R, (196, 168, 96), 'X')]
    for m in mon:
        if m == 'choi' and ds[ch][0] == 'quet': q = np.array((trai[0] + (trai[0] - tay[0]) * .9, .1, trai[2] + .9)); n = (tay - q) / np.linalg.norm(tay - q); r += choi(tay + n * .7, q)
        elif m in ('choi', 'choi_trai'): q = tay if m == 'choi' else trai; r += choi((q[0], max(q[1] + 1.2, 3.4), q[2]), (q[0], .05, q[2]), q)
        elif m == 'choi_roi': g = min(1, dt / .45) ** 2 * 1.5; r += choi((tay[0] - 3.8 * np.sin(g), .12 + 3.8 * np.cos(g), tay[2] + .1), (tay[0], .12, tay[2] + .1))
        elif m == 'choi_dat':
            g = 1.5 * max(0, 1 - max(0, dt - .85) / .5); n = np.array((-np.sin(g), np.cos(g), 0)); z = tay if dt >= .45 else np.array((tay[0], .3, tay[2])); q = z - n * min(1.6, max(.2, (z[1] - .05) / max(n[1], .05))); r += choi(q + n * 3.8, q)
        elif m == 'xe': r += [NG.khoi((0, 1.15, 3.1), (2.2, 1.5, 1.8), np.eye(3), (70, 120, 80), 'X'), NG.khoi((0, 2.7, 1.5), (2.2, .14, .14), np.eye(3), (90, 90, 95), 'X')] + [NG.khoi((x, 2.3, 1.85), (.12, .95, .12), NG.rx(-.72), (90, 90, 95), 'X') for x in (-.95, .95)]
        elif m == 'choi_xe': r += choi((-1.5, 4.0, 4.0), (-1.5, .3, 3.6))
        elif m == 'giay' or m == 'giay_cat' and dt < 1.1: r.append(NG.khoi(tay + (0, .25, .1), (.7, .85, .05), np.eye(3), (250, 246, 230), 'X'))
        elif m == 'mic': r.append(NG.khoi(tay + Ra @ (0, -.05, 0) + (0, .25, 0), (.22, .7, .22), np.eye(3), (40, 40, 44), 'X'))
        elif m == 'but': r.append(NG.khoi(tay + (0, .1, .2), (.1, .7, .1), NG.rx(-.5), (40, 90, 200), 'X'))
        elif m == 'so': r.append(NG.khoi(trai + (0, .3, .3), (1.1, 1.3, .16), NG.rx(.5), (150, 105, 190), 'X'))
    cao = 3.98 if dg == 'tre_em' else 5.48
    if tu == 'nam': cam = ve3d.Cam(W, H, (0, 1.2, -.3), (-.35, -.85, -.6), 25)
    else: cam = ve3d.Cam(W, H, (0, cao * .5, .4), (-.5, -.16, -1), 27 * (1.18 if dg == 'tre_em' else .98))
    return ve3d.ve(cam, r, nen=(38, 52, 62))[0]


def anh_mat(t, ma):
    from PIL import Image
    k = (t, ma)
    if k not in _dt:
        a = MA.D['ages'][t]; o = Image.new('RGBA', (256, 256))
        for lop in ('fx', 'brow', 'eyes', 'mouth'):
            if lop in a['expressions'][ma]:
                pg, x, y, w, h, px, py = a['rects'][f'{ma}-{lop}']; o.alpha_composite(MA.trang(t, pg).crop((x, y, x + w, y + h)), (px, py))
        _dt[k] = o
    return _dt[k]


def lam(v):
    """Một ô: (khoá, vai, tư thế, chuỗi động tác, chuỗi mặt, dài) → tệp webp động."""
    f, vai, tu, ds, mat, dai, doo = v
    fs = [khung(vai, tu, ds, i / FPS, ([m for m, u in mat if u <= i / FPS + 1e-6] or [mat[0][0]])[-1], doo) for i in range(max(8, round(dai * FPS)))]
    b = io.BytesIO(); fs[0].save(b, 'WEBP', save_all=True, append_images=fs[1:], duration=1000 // FPS, loop=0, quality=55, method=4)
    f.write_bytes(b.getvalue())
    return len({x.tobytes() for x in fs}), len(fs)


def main():
    soat = pathlib.Path(sys.argv[2]) if sys.argv[1:2] == ['--soat'] else None
    f, moi = lua(); co = set(re.findall(r'^D\.(\w+)\s*=', f.read_text(encoding='utf8'), re.M))
    A, L = doc(soat or O / 'nguon/dong_tac.txt', co)
    dung = collections.defaultdict(list)
    for v in A:
        for n, a in A[v].items():
            for c in a['c']: dung[c[0]].append((v, n))
    thua = sorted(set(moi) - set(dung))
    print(sum(map(len, A.values())), 'ô', sum(len(a['c']) for x in A.values() for a in x.values()), 'chặng', len(dung), 'động tác, mới', len(set(moi) & set(dung)), 'nháp thừa', thua, '· LỖI', len(L))
    for x in L: print('LỖI', x)
    if L: sys.exit(1)
    if soat: return
    T = O / 'nguon/dong_tac_anh'; T.mkdir(exist_ok=True); nen = hashlib.sha256(b''.join(p.read_bytes() for p in (f, pathlib.Path(__file__))))   # giữ đúng công thức của hoi_dong_dong_tac.py (tên ảnh SAU)
    viec, ten_anh = [], {}
    for v in A:
        for n, a in A[v].items():
            k = hashlib.sha256((nen.hexdigest() + repr((v, n, a['c'], MAT[v][n]))).encode()).hexdigest()[:12]; p = T / f'{k}.webp'; ten_anh[v, n] = p
            viec.append((p, v, TU.get((v, n), 'dung'), [(x[0], x[1]) for x in a['c']], MAT[v][n], DAI[n], DO_O.get((v, n))))
    for t, ds in dung.items():
        v, n = ds[0]; tu = 'nam' if t in ('quay_vach', 'lying_down') else 'ngoi' if t in ('sitting_idle', 'ngoi_nhin', 'keo_men') else 'dung'
        i = [c[0] for c in A[v][n]['c']].index(t); mt = [x for x, u in MAT[v][n] if u <= A[v][n]['c'][i][1] + 1e-6][-1]
        p = T / f'k_{hashlib.sha256((nen.hexdigest() + t + v + mt).encode()).hexdigest()[:10]}.webp'; ten_anh[t] = p; viec.append((p, v, tu, [(t, 0.)], [(mt, 0.)], 2., None))
    can = [x for x in viec if not x[0].exists()]
    with ProcessPoolExecutor(10) as ex: kq = list(ex.map(lam, can))
    for x, (a, b) in zip(can, kq):
        if a < 3: print('CB đứng hình', x[1], x[3], a, '/', b)
    b64 = lambda p: 'data:image/webp;base64,' + base64.b64encode(p.read_bytes()).decode()
    TD = json.loads((O / 'nguon/tu_duyet.json').read_text(encoding='utf8')) if (O / 'nguon/tu_duyet.json').exists() else {}; HS = {x['ma']: x for x in json.loads((O / 'nguon/ho_so.json').read_text(encoding='utf8'))}
    tich = lambda i, b: '<span class="td">✓ Tự duyệt</span>' if TD.get(i) == b else ''
    JS = re.search(r"JS = r'''(.*?)'''", (_MA / 'ho_so.py').read_text(encoding='utf8'), re.S)[1].replace('duyet_ho_so', 'duyet_dong_tac').replace('hs-', 'dt-')
    nut = '<div class="nut"><button type="button" data-tt="ung" aria-pressed="false">Ưng</button><button type="button" data-tt="sua" aria-pressed="false">Cần sửa</button><span class="kq" role="status"></span></div><label class="ghi" hidden>Muốn sửa thế nào<textarea rows="2"></textarea></label></div>'
    img = lambda p, alt: f'<img class="ng" data-mo-hinh="ga_r6" loading="lazy" width="{W}" height="{H}" src="{b64(p)}" alt="{e(alt)}">'
    nh = lambda m: e(HS[m]['ten'].split(' (')[0])

    def o(i, bam, dau, p, alt, than): return f'<div class="o" data-id="{i}" data-bam="{bam}"><div class="dau"><b>{dau}</b></div>{tich(i, bam)}<div class="haicot">{img(p, alt)}<div>{than}</div></div>{nut}'
    ra = '<style>.ng{border-radius:8px;display:block;flex:none}.haicot{display:flex;gap:12px;align-items:flex-start;margin-top:8px}.haicot>div{min-width:0}.haicot p{margin:0 0 6px}.lam{color:var(--cam)}#dt-tong{font-weight:600}</style>'
    ra += f'<p>Mỗi ô là một câu của một vai: động tác chạy thật, mặt đổi đúng chữ. {sum(map(len, A.values()))} ô, {len(dung)} động tác: {len(set(dung) - set(moi))} có sẵn trong kho, {len(set(moi) & set(dung))} làm mới (nháp). Mặt lấy từ thẻ Đường cảm xúc bạn đã duyệt.</p>'
    ra += '<p><b>TỰ DUYỆT 30/11</b>, mỗi ô có dấu ✓. Bạn bấm Ưng hoặc Cần sửa thì nút của bạn thay dấu đó. Hình dựng từng người riêng, chưa có người đứng cạnh, bối cảnh và tay khớp vào nhau. Giờ ước 4,9 tiếng mỗi giây. Tóc, áo là phác màu, da vàng chuẩn.</p>'
    ra += '<div id="dt-bang"><p id="dt-tong"></p><p id="dt-tb" role="status"></p><div class="hstop">' + ''.join(f'<button type="button" data-mo="{m}" aria-pressed="false">{n}<small></small></button>' for m, n in [(m, nh(m)) for m in A] + [('KHO', 'Kho động tác')]) + '</div><label class="loc"><input type="checkbox" id="dt-loc">Ẩn ô đã ưng</label>'
    ids = {}
    for m in A:
        ra += f'<section class="hs" id="dt-{m}" data-vai="{m}" hidden><div class="hsdau"><div><h3>{e(HS[m]["ten"])}</h3><p class="dem"></p></div></div><div class="luoi">'
        for n, a in sorted(A[m].items()):
            i = f'DT-{m}~{n}'; bam = ids[i] = hashlib.sha256((a['goc'] + repr(MAT[m][n])).encode()).hexdigest()[:10]
            dt = ' → '.join(TEN[c[0]] + (f' ở “{c[2]}”' if c[2] else '') for c in a['c']); mt = ' → '.join(f'{x} {bang[x]}' for x, _ in MAT[m][n])
            cap = '<p class="cy">Chạm người khác: phải ghép hai người ở Thử vai.</p>' if any(c[0] in CAP for c in a['c']) else ''
            ra += o(i, bam, f'Câu {n}', ten_anh[m, n], f'{nh(m)} câu {n}: {dt}', f'<p class="cy">{e(loi[n])}</p><p class="nd"><b>Động tác:</b> {e(dt)}</p><p><b>Mặt:</b> {e(mt)}</p><p>{e(a["viec"])}</p>{cap}')
        ra += '</div></section>'
    ra += '<section class="hs" id="dt-KHO" data-vai="KHO" hidden><div class="hsdau"><div><h3>Kho động tác bài này dùng</h3><p class="dem"></p></div></div><div class="luoi">'
    for t in sorted(dung, key=lambda t: (t not in moi, TEN[t])):
        i = f'DT-KHO~{t}'; bam = ids[i] = hashlib.sha256((t + (re.search(rf'^D\.{t}\s*=.*$', MOI_TXT, re.M) or [''])[0]).encode()).hexdigest()[:10]
        dc = collections.defaultdict(list)
        for v, n in dung[t]: dc[v].append(str(n))
        ra += o(i, bam, e(TEN[t]), ten_anh[t], TEN[t], f'<p>{"<b class=lam>⚠ Làm mới, bản nháp</b>" if t in moi else "Có sẵn trong kho"} · <code>{t}</code></p>' + ''.join(f'<p>{nh(v)}: câu {", ".join(x)}</p>' for v, x in dc.items()) + ('<p class="cy">Chạm người khác.</p>' if t in CAP else ''))
    (O / 'nguon/dong_tac_id.json').write_text(json.dumps(ids, indent=1), encoding='utf8', newline='\n')
    (O / 'the/dong-tac.html').write_text(ra + f'</div></section></div><script>{JS}</script>', encoding='utf8', newline='\n')
    for p in T.glob('*.webp'):
        if p not in ten_anh.values(): print('ảnh cũ không dùng:', p.name)
    print(len(viec), 'hình,', len(can), 'dựng mới,', sum(p.stat().st_size for p in ten_anh.values()) // 1024, 'KB')


if __name__ == '__main__': main()
