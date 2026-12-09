"""Kiểm che mặt BẰNG ẢNH (thay phép ước lượng polygon 2D của luat_sb). Vẽ khung bằng ve3d (z-buffer, bộ đệm ID) từ máy storyboard,
đo ở 3 mốc thời gian của shot, áp bảng ngưỡng theo cỡ cảnh SM-070 (quy_trinh_v42/md/05_DOPE_SHOT_MAY.md mục 4).
  mặt lộ %  = điểm ảnh vùng mặt thấy được khi vẽ đủ cảnh / điểm ảnh vùng đó khi vẽ vai MỘT MÌNH (SM-060, SM-072); lấy mốc xấu nhất.
  mặt quay đi > 60° so với máy (gocMat, SM-074) thì KHÔNG đo mặt (không tính là khuất).
Dùng: do_shot(S, i) -> dict(mat_lo, mat_khung, than_lo, che); luat(S) -> [dict(muc, ma, shot, cau, loi)]. S = storyboard.dung()[0].
Import storyboard làm lười (trong hàm) vì storyboard -> luat_sb -> kiem_anh."""
import os
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')   # HD-006: mỗi tiến trình 1 luồng BLAS (20 luồng làm mỗi tiến trình cam kết 640-700 MB, chạy song song MemoryError); đặt TRƯỚC khi nạp numpy
import hashlib, json, math, pathlib, re, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import numpy as np

_G = pathlib.Path(__file__).resolve().parents[2]
_BV = str(_G / 'quy_trinh_v42/tools/ban_ve')
if _BV not in sys.path: sys.path.insert(0, _BV)
import ve3d
import layout as LY   # may_tai: máy chạy (p1/t1) đo ở đúng mốc của shot
sys.path.insert(0, str(_G / 'tools/kit'))
import ga_r6 as GA   # người Gà R6 (04/12): đo che mặt/thân trên lưới 6 phần như ảnh người dùng thấy

GOC_QUAY_DI = 60.0   # SM-074: gocMat > 60° là gáy/nghiêng, không đo mặt
# SM-070: cỡ -> (mặt lộ tối thiểu %, mặt chiếm tối thiểu % khung, thân lộ tối thiểu %); None = không áp
NGUONG = dict(can=(95, 4.0, None), trung=(90, 1.0, None), toan=(70, None, 80), rong=(None, None, 70))
CHE_TOI_THIEU = .03   # vật/người chiếm ≥ 3% vùng đo mới ghi vào danh sách "ai che"


def _sb():
    import storyboard as SB
    return SB


def _hex(h): return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _kh(p, R, s, mau, ten):
    mau = _hex(mau) if isinstance(mau, str) else tuple(mau)
    return dict(d=ten, l='Part', h=1, p=[float(x) for x in p], s=[max(.01, float(x)) for x in s], R=np.asarray(R, float).ravel().tolist(), m=mau, t=0, ve=mau)


def _hop(h, mau, ten):
    x0, x1, y0, y1, z0, z1 = h
    return _kh(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2), np.eye(3), (x1 - x0, y1 - y0, z1 - z0), mau, ten)


def khoi_canh(SB, c, k):
    """khối cứng của cảnh (giống storyboard.khung: sân khấu, vật, khối nền); bỏ khối 'nen' (phông xa vô cực)."""
    R = []
    for b in c['khoi']:
        if b[0] == 'SAN_XA':
            x0, x1, y0, y1, z0, z1 = b[2:8]
            R.append(_hop((x0 - .3, x1 + .3, y0 - .6, y0, z0 - .2, z1 + .4), '6b4a2e', 'khoi:SAN_XA')); R.append(_hop((x0, x1, y0 + .9, y1 + .8, z0 - .25, z0 - .05), 'a8323a', 'khoi:SAN_XA'))
            for i in range(3):
                xm = x0 + (x1 - x0) * (i + .5) / 3; R.append(_hop((xm - .15, xm + .15, y1 + .9, y1 + 1.2, z1, z1 + .3), 'ffd25a', 'khoi:SAN_XA'))
        if b[1] == 'nen' or SB.an_khoi(k, b[0]): continue   # `an` của layout (SM-026): vật che ẩn riêng trong shot
        nv = next((a for a in k['ct'] if a.startswith('vat:') and (b[0] == a[4:] or re.sub(r'_[VDCGS]$', '', b[0]) == a[4:])), None)
        nhan = nv or 'khoi:' + b[0]; hinh = SB.HINH.get(re.sub(r'_[VDCGS]$', '', b[0]))
        if hinh:
            for hp, mu in hinh(*b[2:8]): R.append(_hop(hp, mu, nhan))
        else: R.append(_hop(b[2:8], b[8] if len(b) > 8 else '55636d', nhan))
    return R


def goc_mat(cn, m, t, k, tv=None):
    """gocMat (độ): góc giữa hướng mặt R6 của m lúc t và hướng từ đầu tới máy k; None nếu không đo được."""
    try: d = _sb().TV.dang(cn, m, t, tv)
    except Exception: return None
    u = np.array([k['x'], k['y'], k['z']], float) - d['dau']; f = d['mat']
    return math.degrees(math.acos(max(-1, min(1, float(u @ f) / (np.linalg.norm(u) * np.linalg.norm(f) or 1)))))


NEN_ANH = (38, 52, 62)   # màu nền ảnh storyboard (chỉ khi do_shot được xin ảnh)
_TFE = {}


def mat_tfe(SB, cn, m, t):
    """ảnh mặt Tuan Emotion Face thật của vai m ở giây t (khoá <tuổi>-<mã> theo nhịp, thu_vai.khoa_mat_khung) -> mảng RGBA 256x256; None nếu vai không có nhịp (nhóm)."""
    try: tuoi, ma = SB.TV.khoa_mat_khung(cn, m, [t])[0].rsplit('-', 1)
    except Exception: return None
    if (tuoi, ma) not in _TFE: _TFE[tuoi, ma] = np.asarray(SB.TV.MA.mat(tuoi, ma).convert('RGBA').resize((256, 256)))
    return _TFE[tuoi, ma]


def nguoi_luc(SB, q, k, t, tfe=None):
    """-> {vai: [thành viên]}; thành viên = dict(khoi=[khối ve3d], mat=khối miếng mặt, goc=gocMat, sticker=tấm dán mặt TFE hoặc None). Vai chưa có dáng R6 thì bỏ qua.
    tfe = f(vai, t) -> mảng ảnh mặt (do_shot xin ảnh): có thì dán mặt TFE thật lên đầu, tấm dán nằm trước miếng mặt đo (miếng đo đổi màu da, không đổi số đo)."""
    TV, ra, cn = SB.TV, {}, q['n']
    for v in q['vai']:
        m = v['ma']
        tvs = [g['moc'] for g in TV.KH[cn, m]['nhom']] if (cn, m) in TV.KH and 'nhom' in TV.KH[cn, m] else [None]
        mem = []
        for i, tv in enumerate(tvs):
            ng = SB.r6(cn, m, t, tv, i, (k.get('cheat') or {}).get(m))   # cheat (SM-025): dời người ≤ 1 stud
            if not ng: continue
            kh = [dict(_kh(p, R, s, mau, m), luoi=GA.luoi_don_vi(j)) for j, (p, R, s, mau, _) in enumerate(ng[:6])]; p, R, s = ng[0][:3]   # 6 phần Gà (bỏ khối tóc/mắt/bàn tay của r6: đầu Gà có tóc)
            # miếng mặt: dải mặt Gà (GA.MAT) trước mặt trụ đầu (-Z cục bộ), mỏng, để đo cả vùng mặt dán Tuan Emotion
            yc, hc, rf, wc = GA.mat_dv(); o = R[:, 1] * (yc * s[1])
            mat = _kh(p - R[:, 2] * (rf * s[2] + .03) + o, R, (wc * s[0], hc * s[1], .02), (230, 60, 200), m)
            st = None; a = tfe(m, t) if tfe else None
            if a is not None:   # tấm dán -Z của đầu, hơi lớn hơn miếng đo để phủ kín; ve3d chỉ dán màu, không ghi bộ đệm ID
                st = dict(_kh(p - R[:, 2] * (rf * s[2] + .05) + o, R, (1.04 * wc * s[0], 1.06 * hc * s[1], .02), (255, 255, 255), m), anh=a, uv=(0., 0., 1., 1.)); mat['ve'] = (255, 226, 90)
            mem.append(dict(khoi=kh, mat=mat, goc=goc_mat(cn, m, t, k, tv), sticker=st))
        if mem: ra[m] = mem
    return ra


def _dem(ID, ids): return int(np.isin(ID, ids).sum()) if ids else 0


def _ai_che(ID, ID1, ids_vung, nhan, tong):
    """nhãn ai/vật phủ lên vùng đo (điểm ảnh thuộc ids_vung trong ảnh một mình ID1) ở ảnh đủ cảnh ID; chiếm ≥ CHE_TOI_THIEU vùng."""
    vung = np.isin(ID1, ids_vung); r = {}
    for j in np.unique(ID[vung]):
        if j < 0 or j in nhan['own']: continue
        n = int((vung & (ID == j)).sum()); l = nhan['ten'][j]
        r[l] = r.get(l, 0) + n
    return [l for l, n in sorted(r.items(), key=lambda x: -x[1]) if n >= CHE_TOI_THIEU * tong]


def do_shot(S, i, ty_le=(.05, .5, .95), w=225, h=400, chi=None, anh=None):
    """đo shot S[i]. Mặc định khung dọc 9:16 (khớp storyboard W,H = 180,320; khung ngang 400x225 sẽ đo sai tỷ lệ khung).
    chi = [vai] -> chỉ vẽ các vai đó (không cảnh, không đạo cụ): để kiểm mẫu số / test. S[i]['_them'] = f(k, t) -> [khối ve3d] cài thêm vật chắn (test); k là máy ở mốc đang đo (máy chạy thì đã nội suy p→p1, t→t1).
    anh = {} (tuỳ chọn, mặc định None = như cũ): khung vẽ đủ cảnh ở mốc GIỮA (50%) được dán mặt TFE thật và trả vào anh['khung'] (PIL, w x h) — Task 8 dùng lại, không vẽ lần hai; số đo không đổi.
    -> dict(mat_lo={vai: %}, mat_khung={vai: % khung}, than_lo={vai: %}, che={vai: [ai/vật che]}).
    Vai quay mặt đi > 60° ở mọi mốc thì không có trong mat_lo/mat_khung."""
    SB = _sb(); z = S[i]; k, q, s = z['k'], z['q'], z['s']; c = SB.T.CANH[q['noi']]; cn = q['n']
    canh = [] if chi else khoi_canh(SB, c, k); them = z.get('_them')
    mat_lo, mat_kh, than_lo, che_m, che_t = {}, {}, {}, {}, {}; theo_than = k['co'] in ('toan', 'rong')
    for r in ty_le:
        t = s['t0'] + r * (s['t1'] - s['t0']); kr = dict(k, **LY.may_tai(k, r)) if k.get('may_p1') is not None else k   # máy chạy (layout p1/t1): máy ở mốc r
        cam = ve3d.Cam(w, h, (kr['x'], kr['y'], kr['z']), (kr['tx'] - kr['x'], kr['ty'] - kr['y'], kr['tz'] - kr['z']), fov=kr['fov'])
        ng = nguoi_luc(SB, q, kr, t, (lambda m, tt: mat_tfe(SB, cn, m, tt)) if anh is not None else None)
        if chi: ng = {m: v for m, v in ng.items() if m in chi}
        ds = list(canh) + (list(them(kr, t)) if them else [])
        if not chi: ds += [_kh(p, R, sz, mau, 'cam') for p, R, sz, mau in SB.vat_tay(cn, t)]
        idx = {}   # vai -> (chỉ số khối thân, chỉ số miếng mặt hợp lệ)
        for m, mem in ng.items():
            than, mats = [], []
            for x in mem:
                for b in x['khoi']: than.append(len(ds)); ds.append(b)
                if x['goc'] is not None and x['goc'] <= GOC_QUAY_DI:
                    mats.append(len(ds)); ds.append(x['mat'])
                    if x.get('sticker') is not None: ds.append(x['sticker'])
            idx[m] = (than, mats)
        im, _ = ve3d.ve(cam, ds, duong_vien=False, **({} if anh is None else dict(nen=NEN_ANH))); ID = cam.ID.copy(); ten = [b['d'] for b in ds]
        if anh is not None and r == ty_le[len(ty_le) // 2]: anh['khung'] = im
        for m, (than, mats) in idx.items():
            mem = ng[m]; solo = [b for x in mem for b in x['khoi']]; ms = [x['mat'] for x in mem if x['goc'] is not None and x['goc'] <= GOC_QUAY_DI]
            ve3d.ve(cam, solo + ms, duong_vien=False); ID1 = cam.ID.copy()
            ths = list(range(len(solo))); mts = list(range(len(solo), len(solo) + len(ms)))
            nh = dict(own=set(than) | set(mats), ten=ten)
            a1 = _dem(ID1, ths)
            if a1 > 0:
                v = min(100., 100. * _dem(ID, than) / a1)
                if v < than_lo.get(m, 101.): than_lo[m] = v; che_t[m] = _ai_che(ID, ID1, ths, nh, a1)
            a2 = _dem(ID1, mts)
            if ms and a2 > 0:
                v = min(100., 100. * _dem(ID, mats) / a2); mat_kh[m] = min(mat_kh.get(m, 1e9), 100. * a2 / (w * h))
                if v < mat_lo.get(m, 101.): mat_lo[m] = v; che_m[m] = _ai_che(ID, ID1, mts, nh, a2)
    che = {m: (che_t.get(m, []) if theo_than or m not in che_m else che_m[m]) for m in set(che_t) | set(che_m)}
    return dict(mat_lo=mat_lo, mat_khung=mat_kh, than_lo=than_lo, che=che)


def may_giua(z, r=.5):
    """máy + giờ của shot z ở mốc r (như do_shot: máy chạy layout p1/t1 thì nội suy) -> dict(c, t, x, y, z, tx, ty, tz, fov) cho chup_3d.chup."""
    k, s = z['k'], z['s']; kr = dict(k, **LY.may_tai(k, r)) if k.get('may_p1') is not None else k
    return dict(c=z['q']['n'], noi=z['q'].get('noi'), t=s['t0'] + r * (s['t1'] - s['t0']), **{a: float(kr[a]) for a in ('x', 'y', 'z', 'tx', 'ty', 'tz', 'fov')})


# ---------------------------------------------------------------------------------------------------------------------------------
# Bộ nhớ số đo ảnh theo băm HÌNH HỌC từng shot (HD-001, 002, 005, 008; 06/12/2026). luat_sb và storyboard dùng chung một lần đo.
#   khoá shot = mọi thứ đưa vào bộ vẽ ve3d ở 3 mốc (máy + toàn bộ khối cảnh / người / đạo cụ) + băm mã nguồn (ve3d, kiem_anh, ga_r6, layout).
#   Chạy khô (ve3d.ve thay bằng bộ ghi băm) nên đổi máy / dope / nguồn dáng / layout đều tự làm trượt đúng shot bị ảnh hưởng, không cần biết file nào đổi.
#   Trượt thì vẽ lại, song song (Pool <= 8 tiến trình). Kết quả giống đo tuần tự từng số (test_do_anh_cache + so luat.json với bản gốc).
# Tệp: <tập>/kiem/storyboard/do_anh_cache.json  = {v, nguon, muc: {khoá: số đo}, shot: {số shot: khoá lần chạy gần nhất}}
#      <tập>/kiem/storyboard/shot_doi.json      = {lan, doi: [số shot có khoá khác lần trước]}  (đề Sonnet chỉ shot đổi, HD-052)
# ---------------------------------------------------------------------------------------------------------------------------------
TK = dict(trung=0, truot=0, kho_s=0.0, ve_s=0.0, tien_trinh=1, tong=0)   # thống kê lần do_nhieu gần nhất (cửa đọc để ghi sổ, HD-021)
NGUON_BAM = ('ve3d', 'kiem_anh', 'ga_r6', 'layout')   # mô-đun mà đổi mã thì mọi số đo trượt (HD-008)
_MA_NGUON = {}


def ma_nguon(them=()):
    """băm mã nguồn của bộ đo: ve3d, kiem_anh, ga_r6, layout (+ them = đường dẫn file khác)."""
    k = tuple(them)
    if k not in _MA_NGUON:
        h = hashlib.sha1()
        for f in (ve3d.__file__, __file__, GA.__file__, LY.__file__) + k: h.update(pathlib.Path(f).read_bytes())
        _MA_NGUON[k] = h.hexdigest()[:12]
    return _MA_NGUON[k]


def _an(h, x):
    """đưa x (số, mảng, dict, list) vào băm h; số làm tròn 5 chữ số để nhiễu dấu phẩy động không làm trượt."""
    if isinstance(x, np.ndarray): h.update(np.round(x.astype(float), 5).tobytes())
    elif isinstance(x, dict):
        for k in sorted(x):
            if k == 'luoi': h.update(np.round(np.asarray(x[k][0], float), 5).tobytes()); h.update(str(len(x[k][1])).encode())
            else: h.update(k.encode()); _an(h, x[k])
    elif isinstance(x, (list, tuple)):
        for y in x: _an(h, y)
    elif isinstance(x, (float, np.floating)): h.update(repr(round(float(x), 5)).encode())
    else: h.update(repr(x).encode())


def khoa_shot(S, i, **kw):
    """-> (băm hình học shot S[i], số tam giác ước tính) bằng cách chạy do_shot với bộ vẽ giả chỉ ghi băm (rẻ: không tô điểm ảnh)."""
    h = hashlib.sha1(ma_nguon().encode()); h.update(repr(sorted(kw.items())).encode()); z = S[i]
    h.update(repr((z['k']['co'], sorted(z['k']['ct']))).encode())   # cỡ + chủ thể nằm ngoài do_shot, ghi cho chắc
    dem = [0]; that = ve3d.ve

    def gia(cam, khoi, **k):
        _an(h, [cam.w, cam.h, cam.fov, cam.o, cam.f, cam.r]); _an(h, khoi); h.update(b'|'); dem[0] += sum(len(b['luoi'][1]) if b.get('luoi') is not None else 12 for b in khoi)
        cam.ID = np.full((cam.h, cam.w), -1, np.int32); return None, None
    ve3d.ve = gia
    try: do_shot(S, i, **kw)
    finally: ve3d.ve = that
    return h.hexdigest(), dem[0]


def f_cache(O=None):
    from tap import TAP
    return (O or TAP) / 'kiem/storyboard/do_anh_cache.json'


def doc_cache(O=None):
    f = f_cache(O)
    try: C = json.loads(f.read_text(encoding='utf8'))
    except Exception: C = {}
    return C if C.get('v') == 1 else dict(v=1, muc={}, shot={})


_S = None


def _khoi_tao(tap, chi=None):
    """khởi tạo tiến trình con: dựng lại danh sách shot (cùng một nguồn layout.json như tiến trình cha).
    chi = các số shot có trong S của tiến trình cha (cha dựng một phần bằng storyboard.dung(chi)): con dựng đúng phần đó để chỉ số i khớp."""
    global _S
    os.environ['PHIM_TAP'] = tap; sys.path.insert(0, tap)
    import storyboard as SB
    _S, _ = SB.dung(None if chi is None else set(chi))


def _viec(i): return i, do_shot(_S, i)


def tien_trinh_mac_dinh():
    try: n = int(os.environ.get('PHIM_TIEN_TRINH', 8))
    except ValueError: n = 8
    return max(1, min(8, n, os.cpu_count() or 1))   # brief 06/12: máy chạy cùng lúc nhiều agent, không mở Pool > 8


def do_nhieu(S, shots=None, nho=True, tien_trinh=None, O=None):
    """số đo ảnh (do_shot) cho các shot cần, có bộ nhớ theo băm hình học. shots = số shot trong dope (None = cả tập). -> {chỉ số i trong S: số đo}.
    nho=False: không đọc bộ nhớ (vẫn đo song song); luôn không ghi shot_doi khi nho=False. Cập nhật TK. Gọi từ luat_sb.kiem và storyboard.anh_khung."""
    from tap import TAP
    O = O or TAP; n = tien_trinh_mac_dinh() if tien_trinh is None else tien_trinh
    cho = None if shots is None else {int(x) for x in shots}
    dsi = [i for i, z in enumerate(S) if cho is None or z['s']['shot'] in cho]
    C = doc_cache(O) if nho else dict(v=1, muc={}, shot={}); ma = ma_nguon()
    if C.get('nguon') != ma: C = dict(v=1, muc={}, shot={})   # mã nguồn bộ đo đổi: bộ nhớ cũ bỏ hết
    t = time.time(); K = {}; ntg = {}
    for i in dsi: K[i], ntg[i] = khoa_shot(S, i)
    TK.update(kho_s=time.time() - t, tong=len(dsi), tien_trinh=1)
    can = sorted((i for i in dsi if K[i] not in C['muc']), key=lambda i: -ntg[i])   # shot nặng (nhiều tam giác) đo trước: tránh cọc dài cuối hàng
    TK.update(truot=len(can), trung=len(dsi) - len(can)); kq = {}; t = time.time()
    if n > 1 and len(can) > 2:
        import multiprocessing as mp
        TK['tien_trinh'] = min(n, len(can))
        with mp.Pool(min(n, len(can)), initializer=_khoi_tao, initargs=(str(TAP), [z['s']['shot'] for z in S])) as p:
            for i, r in p.imap_unordered(_viec, can, chunksize=1): kq[i] = r
    else:
        for i in can: kq[i] = do_shot(S, i)
    TK['ve_s'] = time.time() - t
    for i in can: C['muc'][K[i]] = json.loads(json.dumps(kq[i]))
    ra = {i: C['muc'][K[i]] for i in dsi}
    if nho:
        truoc = dict(C.get('shot', {})); doi = [S[i]['s']['shot'] for i in dsi if truoc.get(str(S[i]['s']['shot'])) != K[i]]
        C['shot'] = {**truoc, **{str(S[i]['s']['shot']): K[i] for i in dsi}}; C['nguon'] = ma
        giu = set(C['shot'].values()); C['muc'] = {k: v for k, v in C['muc'].items() if k in giu}   # chỉ giữ khoá còn dùng: bộ nhớ không phình
        f = f_cache(O); f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(C, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
        fd = f.parent / 'shot_doi.json'
        try: tl = set(json.loads(fd.read_text(encoding='utf8')).get('tich_luy', []))
        except Exception: tl = set()
        fd.write_text(json.dumps(dict(lan=time.strftime('%Y-%m-%dT%H:%M:%S'), doi=sorted(doi), tich_luy=sorted(tl | set(doi))), ensure_ascii=False), encoding='utf8')   # doi = đổi so với LẦN CHẠY TRƯỚC; tich_luy = mọi shot đổi từ lần xoa_tich_luy gần nhất (chạy riêng vài shot rồi chạy cả tập không làm mất)
        TK['doi'] = sorted(doi)
    return ra


def xoa_tich_luy(O=None):
    """đặt mốc: bên đọc shot_doi.json (đề Sonnet chỉ shot đổi) gọi sau khi đã dùng `tich_luy`, để vòng sau chỉ thấy shot đổi kể từ mốc này."""
    from tap import TAP
    fd = f_cache(O or TAP).parent / 'shot_doi.json'
    try: d = json.loads(fd.read_text(encoding='utf8'))
    except Exception: return
    d['tich_luy'] = []; fd.write_text(json.dumps(d, ensure_ascii=False), encoding='utf8')


def dong_tk():
    """một dòng thống kê lần do_nhieu gần nhất."""
    return f'đo ảnh {TK["tong"]} shot: {TK["trung"]} trúng bộ nhớ, {TK["truot"]} vẽ lại ({TK["tien_trinh"]} tiến trình); băm {TK["kho_s"]:.1f} s, vẽ {TK["ve_s"]:.1f} s'


def _bam_tron(h, x, nd=2):
    """băm dữ liệu nuong: số làm tròn nd chữ số (nướng song song lệch <= 0,001 ở vài ô, không được làm trượt khoá ảnh)."""
    if isinstance(x, dict):
        for k in sorted(x): h.update(str(k).encode()); _bam_tron(h, x[k], nd)
    elif isinstance(x, (list, tuple)):
        h.update(b'['); [_bam_tron(h, y, nd) for y in x]; h.update(b']')
    elif isinstance(x, float): h.update(repr(round(x, nd) + 0.0).encode())
    else: h.update(repr(x).encode())


def anh_nhieu(S, shots=None, nho=True, O=None, w=225, h=400):
    """ảnh three.js (chup_3d, người Gà R6) mốc giữa mỗi shot -> {chỉ số i: PIL}. Bộ nhớ ảnh theo băm (HD-011, 012): khoá = máy + băm dữ liệu nướng của câu + mã chụp;
    chỉ shot trượt mới chụp lại (cùng một lần mở trình duyệt). Tệp: <tập>/kiem/storyboard/anh_cache/shot_<n>.png + anh_cache.json {shot: khoá}. shots = số shot trong dope (None = mọi shot)."""
    import chup_3d as C3
    from PIL import Image
    from tap import TAP
    O = O or TAP; cho = None if shots is None else {int(x) for x in shots}
    dsi = [i for i, z in enumerate(S) if cho is None or z['s']['shot'] in cho]
    if not dsi: return {}
    M = {i: may_giua(S[i]) for i in dsi}; cau = {}
    for i in dsi: cau.setdefault(M[i]['c'], M[i].get('noi'))
    DL = C3.nuong_nhieu(cau)
    import thu_vai as TV
    hm = hashlib.sha1(ma_nguon((C3.__file__,)).encode()); hm.update(C3.JS.encode()); hm.update(C3._dao_cu().encode()); hm.update(TV.js_nguoi().encode()); hm.update(repr((w, h)).encode())
    hc = {}
    for c, d in DL.items(): x = hashlib.sha1(hm.digest()); _bam_tron(x, d); hc[c] = x.hexdigest()
    K = {}
    for i in dsi: x = hashlib.sha1(hc[M[i]['c']].encode()); _bam_tron(x, {k: v for k, v in M[i].items() if k != 'noi'}, 3); K[i] = x.hexdigest()
    d = O / 'kiem/storyboard/anh_cache'; fm = O / 'kiem/storyboard/anh_cache.json'
    try: man = json.loads(fm.read_text(encoding='utf8')) if nho and fm.exists() else {}
    except Exception: man = {}
    ra = {}; can = []
    for i in dsi:
        sh = S[i]['s']['shot']; f = d / f'shot_{sh}.png'
        if nho and man.get(str(sh)) == K[i] and f.exists():
            try: ra[i] = Image.open(f).convert('RGB'); continue
            except Exception: pass
        can.append(i)
    t = time.time()
    if can:
        for i, im in zip(can, C3.chup([M[i] for i in can], w=w, h=h, du_lieu={c: DL[c] for c in {M[i]['c'] for i in can}})): ra[i] = im
        d.mkdir(parents=True, exist_ok=True)
        for i in can: ra[i].save(d / f'shot_{S[i]["s"]["shot"]}.png', compress_level=3); man[str(S[i]['s']['shot'])] = K[i]
        fm.parent.mkdir(parents=True, exist_ok=True); fm.write_text(json.dumps(man, ensure_ascii=False, separators=(',', ':')), encoding='utf8')
    TK_ANH.update(tong=len(dsi), trung=len(dsi) - len(can), truot=len(can), s=time.time() - t)
    return ra


TK_ANH = dict(tong=0, trung=0, truot=0, s=0.0)


def luat_anh(k, a):
    """luật SM-070 trên số đo ảnh a (do_shot) của máy k -> [(mức, mã, lời)]. Mã giữ như luat_sb: mat_khuat (mặt quá nhỏ/ngoài khung), bi_che (mặt hoặc thân bị che)."""
    co = k['co']; R = []
    if co not in NGUONG: return R
    lo, kh, than = NGUONG[co]
    for m in [x for x in k['ct'] if not x.startswith('vat:')]:
        if lo is not None and m in a['mat_lo']:
            if a['mat_lo'][m] < lo - 1e-9: R.append(('NANG', 'bi_che', f'{m}: mặt lộ {a["mat_lo"][m]:.0f}% (cần ≥ {lo}%, SM-070 cỡ {co})' + (f', bị {", ".join(a["che"].get(m, [])[:3])} che' if a['che'].get(m) else '')))
        if kh is not None and m in a['mat_khung'] and a['mat_khung'][m] < kh - 1e-9: R.append(('NANG', 'mat_khuat', f'{m}: mặt chỉ {a["mat_khung"][m]:.2f}% khung (cần ≥ {kh}%, SM-070 cỡ {co})'))
        if than is not None and m in a['than_lo'] and a['than_lo'][m] < than - 1e-9:
            R.append(('NANG', 'bi_che', f'{m}: thân lộ {a["than_lo"][m]:.0f}% (cần ≥ {than}%, SM-070 cỡ {co})' + (f', bị {", ".join(a["che"].get(m, [])[:3])} che' if a['che'].get(m) else '')))
    return R


def luoi_anh(S, shots, thu_muc, ghi_chu=None, rong=800, cot=4, toi_da=12, nho=True):
    """ghép lưới ảnh khung three.js (chup_3d: người Gà R6 như phát thử, mốc giữa shot) của các shot được đánh dấu -> [file jpg], mỗi file ≤ toi_da shot, rộng ≈ rong px (để một agent phụ xem, kết luận bằng chữ).
    shots = số shot trong dope; ghi_chu = {shot: chữ ghi dưới số shot}. Xoá lưới cũ trong thu_muc trước khi ghi. Không có shot nào thì chỉ xoá lưới cũ.
    Ảnh lấy từ bộ nhớ ảnh anh_nhieu (storyboard.py đã chụp thì không chụp lại, HD-012); nho=False chụp lại."""
    from PIL import Image, ImageDraw
    thu_muc = pathlib.Path(thu_muc); thu_muc.mkdir(parents=True, exist_ok=True)
    for f in thu_muc.glob('luoi_*.jpg'): f.unlink()
    cho = set(shots); ds = [i for i, z in enumerate(S) if z['s']['shot'] in cho]; ra = []; ow = rong // cot; oh = round(ow * 400 / 225); cao = 26
    if not ds: return ra
    AN = anh_nhieu(S, shots, nho=nho)
    for c0 in range(0, len(ds), toi_da):
        nhom = ds[c0:c0 + toi_da]; G = Image.new('RGB', (ow * cot, (oh + cao) * -(-len(nhom) // cot)), (16, 23, 28)); d = ImageDraw.Draw(G)
        for j, i in enumerate(nhom):
            im = AN[i]; sh = S[i]['s']['shot']; x, y = (j % cot) * ow, (j // cot) * (oh + cao)
            G.paste(im.resize((ow, oh)), (x, y + cao)); d.text((x + 3, y + 2), f'shot {sh}', fill=(255, 210, 110))
            if ghi_chu and ghi_chu.get(sh): d.text((x + 3, y + 13), str(ghi_chu[sh])[:30], fill=(242, 113, 127))
        f = thu_muc / f'luoi_{c0 // toi_da + 1:02d}.jpg'; G.save(f, quality=82); ra.append(f)
    return ra


def luat(S, **kw):
    """SM-070 trên mọi shot của S -> [dict(muc, ma, shot, cau, loi)] (shot = số shot trong dope)."""
    out = []
    for i, z in enumerate(S):
        if z['k']['co'] not in NGUONG: continue
        a = do_shot(S, i, **kw)
        for mu, ma, l in luat_anh(z['k'], a): out.append(dict(muc=mu, ma=ma, shot=z['s']['shot'], cau=z['q']['n'], loi=l))
    return out
