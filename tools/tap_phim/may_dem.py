"""Máy đếm lượt: sổ chỉ ghi nối, mọi lượt, quay lui, câu hỏi của tập đi qua MỘT cửa ghi (H5, H14, H15).

Nguồn luật: quy_trinh_v42/may_trang_thai_v42.json (05/12/2026; phần con trỏ K… giữ y bản V4 Lauren, thêm khối dai4 = trần cứng dải 4),
      chụp vào dòng 0 của sổ lúc niêm phong phiếu. Tập cũ giữ bản chụp cũ trong sổ. Dải 4: sự kiện `d4` (tran_dai4.py) đi qua cùng cửa ghi.
Sổ:   <tập>/so_luot/so.jsonl (chuỗi băm) + bản soi gương ngoài thư mục tập (logs/may_dem/<id>.jsonl).
      Mất, cụt một bản thì lấy bản kia; hai bản mâu thuẫn, mất cả hai, hoặc phiếu bị sửa thì TỪ CHỐI (không về 0).
Mốc:  moc_so/<id>.json (ngoài thư mục tập, git theo dõi), chỉ tăng: số dòng sổ + dấu băm dòng cuối + vân tay tập (dấu băm đầu vào,
      nội dung đã giao, mã thư mục NTFS, tên). Sổ ngắn hơn mốc (chép lùi) hoặc mất mốc thì TỪ CHỐI; tập bị xoá sổ + gương + phiếu
      rồi đổi tên vẫn bị nhận ra. GIỚI HẠN: ai xoá hoặc chép lùi luôn cả mốc thì máy trên đĩa không chặn được.
Không có lệnh xoá hay đặt lại. Hết lượt thì cửa ghi từ chối, kể cả khi người gọi không qua dieu_phoi.py.

Lệnh (chỉ đọc):  python -I -X utf8 tools/tap_phim/may_dem.py --phim <thư mục tập> [--so]
                 python -I -X utf8 tools/tap_phim/may_dem.py --chan-tren   (số sự kiện tối đa của một tập)
Thoát 0 sổ lành, 2 tập không có phiếu niêm phong (tập cũ), 4 sổ hỏng hoặc bị sửa.
"""
import argparse, collections, hashlib, json, os, pathlib, re, sys, time, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import tran_dai4 as T4

GOC = pathlib.Path(__file__).resolve().parents[2]
NGUON = GOC / 'quy_trinh_v42' / 'may_trang_thai_v42.json'
NGUON_CU = GOC / 'quy_trinh_v4_lauren' / 'may_trang_thai.json'   # bản V4 Lauren: chỉ để đối chiếu, tập cũ đã có bản chụp trong sổ


class TuChoi(Exception):
    """Cửa ghi từ chối: hết lượt, sai trạm, sai thứ tự."""


class SoHong(Exception):
    """Sổ mất, cụt hay bị sửa tay: không chạy tiếp, không tính lại từ đầu."""


class TapCu(Exception):
    """Tập không có phiếu niêm phong: chạy như trước khi có máy đếm."""


def luat():
    return json.loads(NGUON.read_text(encoding='utf8'))


def goc_tap(phim):
    p = pathlib.Path(str(phim))
    return (p if p.is_absolute() else GOC / p).resolve()


def _bam(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode('utf8')).hexdigest()


def bam_phieu(ph):
    return _bam({k: v for k, v in ph.items() if k != 'niem_phong'})


def _bo_dau(s):
    s = unicodedata.normalize('NFD', str(s).lower()).replace('đ', 'd')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def chuan(s):
    """Tên lỗi/vật về một dạng: bỏ dấu, hoa thường, hậu tố phiên bản; S012, s12b, 'Shot 12 v3' → s12; '1.2', 'S1.2' → s1_2."""
    s = re.sub(r'[^a-z0-9]+', '_', _bo_dau(s or '-')).strip('_')
    s = re.sub(r'(_(v|moi|lan|sua|ban)_?\d*)+$', '', s) or s
    m = re.match(r'^(?:s|sh|shot)?_?0*(\d+)(?:_0*(\d+))?', s)
    return 's' + m.group(1) + ('_' + m.group(2) if m.group(2) else '') if m else (s or '-')


def phieu_cua(phim):
    f = goc_tap(phim) / 'b0' / 'phieu_dau_vao.json'
    return json.loads(f.read_text(encoding='utf8')) if f.exists() else None


def co_phieu(phim):
    """True khi tập đã niêm phong phiếu (tập mới). Tập cũ: mọi tool chạy như trước."""
    ph = phieu_cua(phim)
    P = goc_tap(phim)
    return bool(ph and ph.get('niem_phong')) or (P / 'so_luot').exists() or nhan_ra(P, ph) is not None


def nhanh_cua(phim):
    f = goc_tap(phim) / 'b0' / 'dau_nhanh.json'
    return json.loads(f.read_text(encoding='utf8')).get('nhanh') if f.exists() else None


def _kho_that(P):
    """Tập trong kho thật (dùng kho gương/mốc chung). Bản chép chạy thử ở logs/thu_skill/ là tập ngoài: cùng mã niêm phong
    với tập thật nên nếu dùng kho chung sẽ ghi lẫn vào sổ tập thật (sự cố 04/12/2026)."""
    return GOC in P.parents and (GOC / 'logs') not in P.parents   # mọi bản chép dưới logs/ (thu_skill, bb2…) là tập ngoài (sự cố 06/12: bản chép logs/bb2 ghi lẫn gương tập thật)


def kho_guong(phim):
    P = goc_tap(phim)
    return (GOC / 'logs' / 'may_dem') if _kho_that(P) else (P.parent / '.may_dem')


def kho_moc(P):
    """Kho mốc: chung cho tập trong kho; tập ở ngoài (test, thử) dùng kho cạnh nó, không ghi vào kho thật."""
    return (GOC / 'moc_so') if _kho_that(P) else (P.parent / '.moc_so')


def doc_moc(P, id_):
    f = kho_moc(P) / (id_ + '.json')
    if not f.exists(): return None
    try: m = json.loads(f.read_text(encoding='utf8')); m['n'], m['bam'], m['id']; return m
    except Exception: raise SoHong('mốc sổ hỏng: %s' % f)


def ghi_moc(P, e, vt=()):
    """Chỉ tăng: dòng cũ hơn mốc đang có thì không ghi."""
    m = doc_moc(P, e['id0']) or {'id': e['id0'], 'n': 0, 'bam': '', 'ten': [], 'vt': []}
    if e['n'] + 1 < m['n']: return
    m.update(n=e['n'] + 1, bam=e['bam'], ten=sorted({*m['ten'], P.name}), vt=sorted({*m['vt'], *vt}))
    f = kho_moc(P) / (e['id0'] + '.json'); f.parent.mkdir(parents=True, exist_ok=True); t = f.with_suffix('.tam')
    t.write_text(json.dumps(m, ensure_ascii=False, indent=0), encoding='utf8', newline='\n')
    for i in range(50):
        try: os.replace(t, f); return
        except PermissionError: time.sleep(0.02)   # tiến trình khác đang đọc mốc
    raise TuChoi('không ghi được mốc sổ %s' % f)


def van_tay(P, ph=None, goc=False):
    """Dấu nhận ra một tập không cần tên thư mục hay phiếu: mã thư mục (đổi tên vẫn giữ), dấu băm đầu vào, ý tưởng, file đã giao."""
    ra = set()
    try:
        st = P.stat()
        if st.st_ino: ra.add('thu_muc:%d:%d' % (st.st_dev, st.st_ino))
    except OSError: pass
    ph = ph or {}; b = ph.get('b') or {}; ds = []
    for x in (b.get('giong'), b.get('chu'), ph.get('kich_ban_chu'), (ph.get('giong') or {}).get('file')):
        p = pathlib.Path(str(x)) if x else None
        if p: ds.append((p if p.is_absolute() else P / p, 1))
    y = re.sub(r'[^a-z0-9]+', ' ', _bo_dau(ph.get('y_tuong') or '')).strip()
    if len(y) >= 20: ra.add('y_tuong:' + hashlib.sha256(y.encode()).hexdigest())
    # file đầu vào và file đã giao còn nằm trong thư mục, kể cả khi phiếu đã bị xoá; goc=True: chỉ file đầu vào
    for mau in ('b0/dau_vao/*.*',) + (() if goc else ('b1/*.json', 'b6/*.json')): ds += [(p, 200) for p in sorted(P.glob(mau)) if p.suffix in DUOI_DAU]
    for p, it in ds:
        if p.is_file() and p.stat().st_size >= it: ra.add('tep:' + hashlib.sha256(p.read_bytes()).hexdigest())
    d = P / 'b0/dau_nhanh.json'
    if d.is_file():
        try: ra.add('id:' + str(json.loads(d.read_text(encoding='utf8')).get('phieu')))
        except ValueError: pass
    return ra


DUOI_DAU = {'.mp3', '.wav', '.m4a', '.txt', '.srt', '.json'}


def nhan_ra(P, ph=None):
    """Mốc của tập này nếu nó từng có sổ (dù đã xoá sổ, gương, phiếu, đổi tên), None = tập mới thật."""
    k = kho_moc(P)
    ds = sorted(k.glob('*.json')) if k.exists() else []
    if not ds: return None
    vt, goc = van_tay(P, ph), van_tay(P, ph, True)   # H19: một file b1/b6 trùng chỉ là chép mẫu chung, phải ≥ 2 file mới là tập cũ
    for f in ds:
        m = doc_moc(P, f.stem)
        if m and (P.name in m['ten'] or goc & set(m['vt']) or len(vt & set(m['vt'])) >= 2 or 'id:' + m['id'] in vt): return m
    return None


def dau_shot(P):
    """Dấu băm từng shot (file shot có mảng phần tử mang `id`) và từng file của khối shot."""
    ra = {}
    for mau in ('b6/layout.json', 'b6/cat_shot.json', 'b6/ShotList*.luau', 'b6/dope_sheet*.json', 'b7/*.luau'):
        for f in sorted(P.glob(mau)):
            tho = f.read_bytes(); ten = f.relative_to(P).as_posix(); ra['tep:' + ten] = hashlib.sha256(tho).hexdigest()[:16]
            try: d = json.loads(tho.decode('utf8'))
            except ValueError: continue
            for ds in [d] if isinstance(d, list) else [x for x in d.values() if isinstance(x, list)] if isinstance(d, dict) else []:
                for x in ds:
                    if isinstance(x, dict) and 'id' in x: ra[ten + '#' + chuan(x['id'])] = _bam(x)[:16]
    return ra


def doi_shot(a, b):
    """Tên shot (hoặc tên file khi không chia được theo shot) khác nhau giữa hai lần băm."""
    k = [x for x in set(a) | set(b) if a.get(x) != b.get(x)]; co = {x.split('#')[0] for x in k if '#' in x}
    return sorted({x.split('#')[1] if '#' in x else chuan(x[4:]) for x in k if '#' in x or x[4:] not in co})


def chan_tren(L=None):
    """Số sự kiện tối đa một tập có thể ghi (chứng minh luôn dừng): mỗi loại sự kiện có trần riêng ở cửa ghi.
    Mỗi lần con trỏ đi qua một khâu ghi nhiều nhất một 'xong' và một 'no'; con trỏ chỉ lùi bởi quay lui
    (≤ quay_lui_tap) hoặc lời người dùng 'sua' (≤ sua_nguoi_dung mỗi trạm duyệt khâu)."""
    L = L or luat(); t = L['tran']; n = len(L['khau'])
    hoi_goc = (t['sua_nguoi_dung'] + 1) * n   # H2: mỗi khâu có thể dừng hỏi vật gốc: sua ≤ sua_nguoi_dung, nhan 1 lần
    lan_lui = t['quay_lui_tap'] + t['sua_nguoi_dung'] * n
    di_qua = n * (1 + lan_lui)
    luot = n * t['lam_moi_khau'] + min(n * t['luot_moi_khau'], t['luot_sua_tap'])
    r = {'mo_luot': luot, 'noi': luot * t['noi_moi_luot'], 'bao': luot, 'quay_lui': t['quay_lui_tap'], 'xong+no': 2 * di_qua,
         'hoi+dap': 2 * (di_qua + hoi_goc),
         'chet': n * len(L['loi_chet']) * t['chet_thu_lai'] + 2 * t['chet_bao_tap'], 'han_muc': 2 * t['cho_han_muc'],
         'giong': t['giong_doc'] + t['giong_sua'], 'khac': 3}
    r['TONG'] = sum(r.values())
    return r


class TT:
    """Trạng thái dựng lại từ sổ (không lưu ở đâu khác nên không thể lệch sổ)."""

    def __init__(s, e0):
        C = collections.Counter
        s.L, s.phieu = e0['luat'], e0['phieu']
        s.t = s.L['tran']; s.che_do = s.phieu['che_do']; s.nhanh = s.phieu['nhanh']
        s.khau = s.L['khau'][0]; s.ket = None; s.xong = []
        s.luot = {}; s.mo = None; s.cho = None; s.lam = C(); s.so_luot_mo = 0
        s.n_loi = C(); s.n_vat = C(); s.n_khau = C(); s.noi = C(); s.lich = collections.defaultdict(list)
        s.quay = C(); s.sua_nd = C(); s.hoi_lan = C(); s.hoi = []; s.nhan_goc = set(); s.no_bao = set(); s.dau = None; s.ngoai = []
        s.chet = C(); s.chet_bao = 0; s.han = 0; s.dang_han = False; s.giong = C(); s.ky_tu = 0
        s.no = []; s.thu = collections.defaultdict(list); s.ngung = False
        s.t_lam = 0.0; s.t_cuoi = e0['t']
        s.d4 = T4.D4(s.L.get('dai4'))   # trần dải 4: tập cũ (bản chụp Lauren) lấy bản chụp ở sự kiện d4 đầu tiên
        s._vao()

    def _vao(s):
        s.lam_roi = False; s.loi = []; s.tot = None; s.het = None; s.ghi_chu = ''; s.cuoi = None

    def _lui(s, k, ghi_chu):
        i = s.L['khau'].index(k)
        s.xong = [x for x in s.xong if s.L['khau'].index(x) < i]
        s.no = [x for x in s.no if s.L['khau'].index(x['khau']) < i]
        s.khau = k; s._vao(); s.ghi_chu = ghi_chu

    # ---- luật hỏi ----
    def dot(s, k):
        return next((d for d in s.L['che_do'][s.che_do]['dot'] if k in d), [])

    def tram_hoi(s, k):
        """Xong khâu k thì hỏi? Khâu cuối đợt, không kể K18 (chỉ chạy khi người dùng nêu lỗi)."""
        nl = s.L['khi_neu_loi']
        d = [x for x in s.dot(k) if x != nl]
        return k == nl or bool(d) and d[-1] == k

    def vong(s):
        return {(a, b) for a, b, _, n in s.L['vong'] if s.nhanh in n}

    def het_sua_tap(s):
        return sum(s.n_khau.values()) >= s.t['luot_sua_tap']

    def cuoi_phim(s):
        """K17 (khâu ngay trước K18) hoặc K18."""
        i = s.L['khau'].index(s.L['khi_neu_loi'])
        return s.khau in s.L['khau'][i - 1:i + 1]

    def khau_sua(s):
        """H15: ở trạm duyệt, người dùng được trả về mọi khâu tới trạm đó; cuối phim thêm K18."""
        a = s.L['khau']; nl = s.L['khi_neu_loi']
        return [x for x in a[:a.index(s.khau) + 1] if x != nl] + ([nl] if s.cuoi_phim() else [])

    # ---- luật lượt ----
    def bi_dung_som(s, v):
        """`khong_giam` lượt liền không giảm điểm nặng của vật (bất kể tên lỗi) → dừng sớm."""
        h, n = s.lich[(s.khau, v)], s.t['khong_giam']
        return len(h) > n and min(h[-n:]) >= min(h[:-n])

    def bac_ke(s, v, ls):
        """Bậc kế được phép cho vật v (đang có lỗi ls) ở khâu đang đứng, None = hết."""
        k = s.khau
        if s.ngung or s.het_sua_tap() or s.n_khau[k] >= s.t['luot_moi_khau']:
            return None
        if (s.n_vat[(k, v, 'sua')] < s.t['luot_sua_moi_vat'] and not s.bi_dung_som(v)
                and all(s.n_loi[(k, v, l)] < s.t['luot_moi_loi'] for l in ls)):
            return 'sua'
        if k in s.L['khau_co_shot']:
            for b in ('mau', 'cat'):
                if s.n_vat[(k, v, b)] < s.t['luot_' + b]:
                    return b
        return None

    def vat_goc(s):
        """Lỗi KHÔNG được ghi nợ ở khâu đang đứng (thiếu giọng, layout, place, video; 5F đỏ), chừng nào người dùng chưa nhận."""
        c = s.L.get('khong_ghi_no') or {}; k = s.khau
        if k in s.nhan_goc or k not in c.get('khau', []): return []
        ds = {x['loi']: x for x in [*(s.tot or {}).get('loi', []), *s.loi] if x['loi'] in {chuan(y) for y in c['loi']} | {'luot_dut'}}
        if not s.lam_roi and not ds and s.lam[k] >= s.t['lam_moi_khau']: ds = {'het_luot_lam': {'vat': '-', 'loi': 'het_luot_lam', 'nang': 3}}
        return list(ds.values())

    def theo_vat(s):
        d = {}
        for e in s.loi:
            d.setdefault(e['vat'], []).append(e)
        return d

    def het_luot(s):
        return all(s.bac_ke(v, sorted({x['loi'] for x in xs})) is None for v, xs in s.theo_vat().items())

    # ---- áp một sự kiện đã qua kiem() ----
    def ap(s, e):
        ev, t = e['ev'], e['t']
        if not (s.cho or s.dang_han or s.ket):   # giờ LÀM: bỏ giờ chờ người dùng, chờ hạn mức, khoảng đứt dài
            s.t_lam += min(max(0.0, t - s.t_cuoi), s.t['khoang_trong_phut'] * 60)
        s.t_cuoi = max(s.t_cuoi, t)
        s.ngoai = sorted({*s.ngoai, *e.get('ngoai', [])})
        if 'dau' in e: s.dau = e['dau']
        if ev == 'doi_che_do':
            s.che_do = e['moi']; s.phieu = dict(s.phieu, che_do=e['moi'], che_do_nguyen_van=e['nguyen_van'])
        if ev == 'mo_luot':
            s.so_luot_mo += 1; s.mo = e['id']; s.luot[e['id']] = e
            if e['loai'] == 'lam':
                s.lam[s.khau] += 1
            else:
                s.n_khau[s.khau] += 1
                for it in e['muc']:
                    s.n_vat[(s.khau, it['vat'], it['bac'])] += 1
                    s.thu[(s.khau, it['vat'])].append(s.L['bac_ten'][it['bac']])
                    for l in it['loi'] if it['bac'] == 'sua' else []:
                        s.n_loi[(s.khau, it['vat'], l)] += 1
        elif ev == 'noi':
            s.noi[e['id']] += 1
        elif ev == 'bao':
            lu = s.luot[e['id']]; s.mo = None; s.ngoai = s.ngoai if e.get('dut') else []; s.lam_roi = True; s.loi = e['loi']; s.cuoi = e['id']
            d = s.theo_vat(); vat = {it['vat'] for it in lu.get('muc', [])}
            for v in vat | set(d):
                if v in vat or lu['loai'] == 'lam' or not s.lich[(s.khau, v)]:
                    s.lich[(s.khau, v)].append(sum(x['nang'] for x in d.get(v, [])))
            diem = sum(x['nang'] for x in e['loi'])
            if s.tot is None or diem <= s.tot['diem']:
                s.tot = {'id': e['id'], 'diem': diem, 'loi': e['loi'], 'ban': e.get('ban', [])}
        elif ev == 'no':
            s.no += e['no']; s.het = 'no'
        elif ev == 'xong':
            s.xong.append(s.khau)
            if s.tram_hoi(s.khau):
                s.het = 'cho_hoi'
            else:
                s.khau = s.L['khau'][s.L['khau'].index(s.khau) + 1]; s._vao()
        elif ev == 'quay_lui':
            s.quay[(e['tu'], e['ve'])] += 1; s._lui(e['ve'], e.get('ghi_chu', ''))
        elif ev == 'hoi':
            s.cho = e; s.hoi.append(e); s.hoi_lan[e['ma']] += 1; s.no_bao |= {(x['khau'], x['vat'], x['loi']) for x in s.no}
        elif ev == 'dap':
            c, s.cho = s.cho, None; sua = e['chon'] == 'sua'
            s.sua_nd[c['ma']] += sua
            if c['loai'] == 'vat_goc':
                if sua: s._lui(s.khau, e['loi'])
                else: s.nhan_goc.add(s.khau)
            elif sua:
                s._lui(e['khau'], e['loi'])
            elif s.cuoi_phim():
                s.ket = 'nguoi_dung_nhan'
            else:
                s.khau = s.L['khau'][s.L['khau'].index(s.khau) + 1]; s._vao()
        elif ev == 'chet':
            s.chet[(s.khau, e['loai'])] += 1
            if e.get('dung'):
                s.chet_bao += 1; s.cho = {'loai': 'chet', 'ma': 'chet', 'noi': e['loai']}
        elif ev == 'noi_lai':
            s.cho = None
        elif ev == 'han_muc':
            s.han += e['vao']; s.dang_han = bool(e['vao'])
        elif ev == 'giong':
            s.giong[e['loai']] += 1; s.ky_tu += e['ky_tu']
        elif ev == 'ngung':
            s.ngung = True
        elif ev == 'ket':
            s.ket = e['ly_do']
        elif ev == 'd4':
            s.d4.ap(e)

    # ---- CỬA DUY NHẤT: kiểm trước khi ghi ----
    def kiem(s, e):
        ev, t, k = e['ev'], s.t, s.khau

        def can(ok, ly):
            if not ok: raise TuChoi(ly)
        can(not s.ket, 'tập đã kết thúc (%s)' % s.ket)
        if ev in ('mo_luot', 'noi', 'bao', 'no', 'xong', 'quay_lui', 'hoi', 'chet', 'ket'):
            can(not s.cho, 'đang chờ người dùng: %s' % (s.cho or {}).get('ma'))
        if ev in ('no', 'xong', 'quay_lui', 'hoi'):
            can(s.mo is None, 'còn lượt đang mở: %s' % s.mo)
        if ev == 'doi_che_do':
            can(e.get('moi') in s.L['che_do'] and e['moi'] != s.che_do, 'chế độ mới phải khác chế độ đang chạy và có trong luật')
            can(len(str(e.get('loi_nguoi_dung', '')).strip()) >= 2, 'thiếu lời người dùng nguyên văn')
        elif ev == 'mo_luot':
            can(s.mo is None, 'đang có lượt mở %s, làm nốt rồi báo kết quả' % s.mo)
            can(e['id'] == 'L%d' % (s.so_luot_mo + 1), 'mã lượt phải là L%d' % (s.so_luot_mo + 1))
            can(s.het is None, 'khâu %s đã chốt, không mở thêm lượt' % k)
            if e['loai'] == 'lam':
                can(not s.lam_roi, 'khâu %s đã làm, chỉ còn lượt sửa' % k)
                can(s.lam[k] < t['lam_moi_khau'], 'hết %d lượt làm ở %s' % (t['lam_moi_khau'], k))
            else:
                can(s.lam_roi and e.get('muc'), 'lượt sửa phải có mục và khâu phải đã làm')
                d, thay = s.theo_vat(), set()
                for it in e['muc']:
                    v = it['vat']
                    can(v in d and v not in thay, 'vật %s không có lỗi đang mở ở %s, hoặc lặp' % (v, k)); thay.add(v)
                    ls = sorted({x['loi'] for x in d[v]}); b = s.bac_ke(v, ls)
                    can(sorted(it['loi']) == ls, 'lượt ở %s phải nhận đủ lỗi %s' % (v, ls))
                    can(b and it['bac'] == b, 'HẾT LƯỢT: %s/%s bậc %s (được phép: %s)' % (k, v, it['bac'], b or 'không'))
        elif ev == 'noi':
            can(s.mo and e['id'] == s.mo, 'không có lượt %s đang mở' % e['id'])
            can(s.noi[e['id']] < t['noi_moi_luot'], 'lượt %s đã nối lại %d lần' % (e['id'], t['noi_moi_luot']))
        elif ev == 'bao':
            can(s.mo and e['id'] == s.mo, 'lượt %s không đang mở' % e['id'])
            can(all(x['nang'] in (1, 2, 3) and x['vat'] == chuan(x['vat']) and x['loi'] == chuan(x['loi']) for x in e['loi']), 'lỗi phải có vat, loi chuẩn hoá và nang 1–3')
        elif ev == 'no':
            het_lam = not s.lam_roi and s.lam[k] >= t['lam_moi_khau']
            can(not s.vat_goc(), 'lỗi vật gốc không được ghi nợ: dừng hỏi người dùng (H5)')
            can(s.het is None and (het_lam or s.lam_roi and s.loi and s.het_luot()), 'còn lượt hoặc chưa làm, chưa được ghi nợ')
        elif ev == 'xong':
            can((s.lam_roi and not s.loi and s.het is None) or s.het == 'no', 'khâu %s chưa ĐẠT và chưa ghi nợ' % k)
        elif ev == 'quay_lui':
            c = (e['tu'], e['ve'])
            can(c[0] == k and c in s.vong(), 'không có đường %s→%s (nhánh %s)' % (c + (s.nhanh,)))
            can(s.lam_roi and s.loi and s.het is None, 'chỉ quay lui khi khâu đang có lỗi')
            can(not s.ngung and not s.het_sua_tap(), 'đã chạm trần giờ hoặc trần lượt sửa cả tập: không quay lui')
            can(s.quay[c] < t['quay_lui_moi_duong'], 'đường %s→%s đã dùng hết' % c)
            can(sum(s.quay.values()) < t['quay_lui_tap'], 'cả tập đã quay lui %d lần' % t['quay_lui_tap'])
        elif ev == 'hoi':
            het_lam = not s.lam_roi and s.lam[k] >= t['lam_moi_khau']
            goc = e['loai'] == 'vat_goc' and e['ma'] == 'vat_goc:' + k and s.het is None and s.vat_goc() and (het_lam or s.lam_roi and s.loi and s.het_luot())
            can(goc or e['loai'] == 'duyet' and e['ma'] == 'duyet:' + k and s.tram_hoi(k) and s.het == 'cho_hoi',
                'chế độ %s không hỏi ở %s lúc này (hết lượt thì ghi nợ, gộp vào tin của trạm kế)' % (s.che_do, k))
        elif ev == 'dap':
            can(s.cho and s.cho['loai'] != 'chet', 'không có câu hỏi nào đang chờ')
            can(e['chon'] in ('nhan', 'sua') and str(e.get('loi') or '').strip(), 'trả lời phải là nhan/sua và có nguyên văn lời người dùng')
            if e['chon'] == 'sua':
                can(s.sua_nd[s.cho['ma']] < t['sua_nguoi_dung'], 'trạm này đã sửa theo lời người dùng %d lần: nhận, hoặc người dùng tự chỉnh trong Studio' % t['sua_nguoi_dung'])
                if s.cho['loai'] == 'duyet':
                    d = s.khau_sua()
                    can(e.get('khau') in d, 'khâu sửa phải từ đầu phim tới trạm đang duyệt: %s' % d)
        elif ev == 'chet':
            can(e['loai'] in s.L['loi_chet'], 'lỗi chết lạ: %s' % e['loai'])
            can(bool(e.get('dung')) == (s.chet[(k, e['loai'])] >= t['chet_thu_lai']), 'sai cờ dừng')
            can(not e.get('dung') or s.chet_bao < t['chet_bao_tap'], 'đã báo lỗi chết %d lần' % t['chet_bao_tap'])
        elif ev == 'noi_lai':
            can(s.cho and s.cho['loai'] == 'chet' and str(e.get('loi') or '').strip(), 'chỉ nối lại sau lỗi chết, kèm lời người dùng')
        elif ev == 'han_muc':
            can(e['vao'] in (0, 1) and bool(e['vao']) != s.dang_han, 'trạng thái hạn mức không đổi')
            can(not e['vao'] or s.han < t['cho_han_muc'], 'đã chờ hạn mức %d lần, từ đây giờ chờ tính vào giờ làm' % t['cho_han_muc'])
        elif ev == 'giong':
            g = s.phieu.get('giong') or {}
            can(s.nhanh == 'A', 'nhánh B không đọc lại giọng')
            can(e['loai'] in ('doc', 'sua') and s.giong[e['loai']] < t['giong_' + e['loai']], 'hết lượt giọng "%s"' % e['loai'])
            can(e['loai'] == 'doc' or s.giong['doc'], 'chưa đọc thì chưa có câu để sửa')
            can(g.get('duyet') and e['ky_tu'] > 0 and s.ky_tu + e['ky_tu'] <= int(g.get('tran_ky_tu') or 0),
                'vượt trần %s ký tự người dùng duyệt trên phiếu (đã dùng %d)' % (g.get('tran_ky_tu') or 0, s.ky_tu))
        elif ev == 'ngung':
            can(not s.ngung and s.t_lam >= t['gio_lam'] * 3600, 'chưa chạm trần giờ làm')
        elif ev == 'd4':   # dải 4: không phụ thuộc con trỏ khâu, chỉ trần của khối dai4 (tran_dai4.D4.kiem)
            try: s.d4.kiem(e)
            except T4.TuChoi4 as x: raise TuChoi(str(x))
        elif ev == 'ket':
            can(e['ly_do'] == 'chet_het_lan' and s.chet_bao >= t['chet_bao_tap'], 'tập chỉ kết thúc bằng câu trả lời ở K17/K18')
        else:
            raise TuChoi('sự kiện lạ: %s' % ev)


class So:
    def __init__(s, phim, dong_ho=time.time):
        s.P = goc_tap(phim); s.gio = dong_ho
        s.f = s.P / 'so_luot' / 'so.jsonl'
        ph = phieu_cua(s.P)
        if not ph or not ph.get('niem_phong'):
            if s.f.exists() or _guong_cua(s.P) or nhan_ra(s.P, ph):
                raise SoHong('có sổ nhưng phiếu mất hoặc mất niêm phong: khôi phục b0/phieu_dau_vao.json')
            raise TapCu('tập %s không có phiếu niêm phong' % s.P.name)
        s.phieu = ph; s.g = kho_guong(s.P) / (ph['niem_phong']['id'] + '.jsonl')
        s.doc()

    @staticmethod
    def _doc1(f):
        """(dòng hợp lệ liên tiếp từ đầu, hỏng ở giữa?). Dòng cuối viết dở vì đứt điện thì bỏ."""
        if not f.exists(): return [], False
        dong = f.read_bytes().split(b'\n'); ra, truoc = [], ''
        for i, d in enumerate(dong):
            if not d.strip(): continue
            try:
                e = json.loads(d.decode('utf8')); b = e.pop('bam')
                if e['truoc'] != truoc or _bam(e) != b or e['n'] != len(ra) or i == len(dong) - 1: raise ValueError
            except Exception:
                return ra, i < len(dong) - 1
            e['bam'] = b; truoc = b; ra.append(e)
        return ra, False

    def doc(s):
        a, ha = s._doc1(s.f); b, hb = s._doc1(s.g)
        dai, ngan = (a, b) if len(a) >= len(b) else (b, a)
        if not dai: raise SoHong('mất cả hai bản sổ lượt; không tính lại từ 0')
        if [x['bam'] for x in ngan] != [x['bam'] for x in dai[:len(ngan)]]:
            raise SoHong('hai bản sổ mâu thuẫn (có người sửa tay)')
        if (ha and len(a) == len(dai)) or (hb and len(b) == len(dai)):
            raise SoHong('sổ bị sửa ở giữa, bản kia không dài hơn để cứu')
        e0 = dai[0]
        bp = next((e['bam_phieu'] for e in reversed(dai) if e.get('ev') == 'doi_che_do'), e0.get('bam_phieu'))   # đổi chế độ chính thức (phieu_dau_vao.py doi_che_do, lời người dùng ghi trong sổ)
        if e0.get('ev') != 'mo_tap' or bp != bam_phieu(s.phieu) or e0['id'] != s.phieu['niem_phong']['id']:
            raise SoHong('phiếu đã bị sửa sau khi niêm phong (nhánh, chế độ, trần không đổi giữa chừng)')
        m = doc_moc(s.P, e0['id'])
        if not m: raise SoHong('mất mốc sổ %s: khôi phục từ git hoặc bản sao, không tính lại' % (kho_moc(s.P) / (e0['id'] + '.json')))
        if len(dai) < m['n'] or dai[m['n'] - 1]['bam'] != m['bam']:
            raise SoHong('sổ bị chép lùi: sổ %d dòng, mốc đã tới dòng %d' % (len(dai), m['n']))
        for f, r in ((s.f, a), (s.g, b)):
            if len(r) != len(dai) or not f.read_bytes().endswith(b'\n'):
                _ghi_het(f, dai)
        cu = getattr(s, 'ev', None)
        if cu and len(cu) <= len(dai) and cu[-1]['bam'] == dai[len(cu) - 1]['bam']:
            for e in dai[len(cu):]: s.tt.ap(e)
        else:
            s.tt = TT(e0)
            for e in dai[1:]: s.tt.ap(e)
        s.ev = dai
        return s.tt

    def ghi(s, ev, **kw):
        khoa = s.f.parent / '.khoa'; s.f.parent.mkdir(parents=True, exist_ok=True)
        han = time.time() + 20
        while True:
            try:
                fd = os.open(str(khoa), os.O_CREAT | os.O_EXCL | os.O_WRONLY); break
            except (FileExistsError, PermissionError):
                try:
                    if time.time() - khoa.stat().st_mtime > 15: khoa.unlink(); continue
                except OSError: pass
                if time.time() > han: raise TuChoi('sổ đang bị khoá bởi tiến trình khác')
                time.sleep(0.02)
        try:
            os.close(fd); s.doc()
            e = dict(kw, ev=ev, t=round(max(s.gio(), s.ev[-1]['t']), 3), n=len(s.ev), truoc=s.ev[-1]['bam'])
            e = json.loads(json.dumps(e, ensure_ascii=False))
            dau = dau_shot(s.P)   # file shot đổi lúc không có lượt nào đang mở (và không phải lúc chờ người dùng) là sửa ngoài sổ
            if s.tt.dau is not None and not s.tt.mo and ev in ('mo_luot', 'hoi', 'xong', 'quay_lui', 'no') and not (ev == 'xong' and e.get('cach') == 'no'):
                x = doi_shot(s.tt.dau, dau)
                if x: e['ngoai'] = x
            if ev in ('bao', 'hoi', 'dap', 'noi_lai') or 'ngoai' in e or ev == 'xong' and e.get('cach') == 'no':
                e['dau'] = dau
            s.tt.kiem(e)
            e['bam'] = _bam(e)
            for f in (s.g, s.f): _noi(f, e)
            ghi_moc(s.P, dict(n=e['n'], bam=e['bam'], id0=s.ev[0]['id']), van_tay(s.P, s.phieu) if ev in ('xong', 'bao') else ())
            s.ev = s.ev + [e]; s.tt.ap(e)
            return e
        finally:
            try: khoa.unlink()
            except OSError: pass


    def loi_ngoai(s):
        """Lỗi máy tự thêm khi `bao`: file shot đổi ngoài lượt, hoặc lượt sửa vật này mà shot khác đổi theo."""
        lu = s.tt.luot.get(s.tt.mo) or {}; ten = list(s.tt.ngoai)
        if lu.get('loai') == 'sua' and s.tt.khau in s.tt.L['khau_co_shot'] and s.tt.dau is not None:
            a, b = s.tt.dau, dau_shot(s.P); nhan = {m['vat'] for m in lu['muc']}
            if '-' not in nhan:
                ten += [x.split('#')[1] for x in set(a) & set(b) if '#' in x and a[x] != b[x] and x.split('#')[1] not in nhan]
        return [{'vat': v, 'loi': 'sua_ngoai_luot', 'nang': 3, 'chi': 'shot/file này đổi mà không có lượt nào nhận nó'} for v in sorted(set(ten))]


def _noi(f, e):
    f.parent.mkdir(parents=True, exist_ok=True)
    with open(f, 'ab') as h:
        h.write((json.dumps(e, ensure_ascii=False) + '\n').encode('utf8')); h.flush(); os.fsync(h.fileno())


def _ghi_het(f, ds):
    f.parent.mkdir(parents=True, exist_ok=True); tam = f.with_suffix('.tam')
    tam.write_bytes(''.join(json.dumps(e, ensure_ascii=False) + '\n' for e in ds).encode('utf8')); os.replace(tam, f)


def _guong_cua(P):
    """Bản soi gương của tập theo TÊN thư mục (phiếu bị xoá, tạo phiếu mới cũng không có sổ mới)."""
    for g in kho_guong(P).glob('*.jsonl') if kho_guong(P).exists() else []:
        ev, _ = So._doc1(g)
        if ev and ev[0].get('tap') == P.name: return g
    return None


def dau_goc(P, ph):
    """Nhánh B (và A có chữ sẵn): chụp nguyên văn chữ + dấu băm giọng vào dòng 0 của sổ, để sửa đồng loạt chữ, bảng, sub vẫn bị bắt."""
    import nhap_nhanh_b as NB
    b = ph.get('b') or {}; r = {}
    c = b.get('chu') if ph.get('nhanh') == 'B' else ph.get('kich_ban_chu')
    g = b.get('giong') if ph.get('nhanh') == 'B' else (ph.get('giong') or {}).get('file')
    if c and NB.duong(P, c).is_file(): r.update(chu_goc=NB.doc_chu(NB.duong(P, c))[0], bam_chu=NB.bam(NB.duong(P, c)))
    if g and NB.duong(P, g).is_file(): r['bam_giong'] = NB.bam(NB.duong(P, g))
    return r


def goc_cua(P):
    """Bản chụp gốc đọc từ sổ (không đọc từ phiếu hay file đang nằm trên đĩa); {} khi tập chưa niêm phong."""
    try: return So(P).ev[0].get('goc') or {}
    except TapCu: return {}


def mo_tap(phim, phieu, dong_ho=time.time):
    """Dòng 0 của sổ; chỉ lệnh niêm phong phiếu gọi. Tập từng có sổ thì từ chối."""
    P = goc_tap(phim); f = P / 'so_luot' / 'so.jsonl'; g = _guong_cua(P)
    g = g or (nhan_ra(P, phieu) or {}).get('id')
    if f.exists() or g:
        raise SoHong('tập %s đã từng có sổ lượt (%s): không mở sổ mới. Cùng đầu vào, cùng thư mục hoặc cùng tên là cùng một tập' % (P.name, g or f))
    e = {'ev': 'mo_tap', 'n': 0, 'truoc': '', 't': round(dong_ho(), 3), 'tap': P.name, 'id': phieu['niem_phong']['id'],
         'bam_phieu': bam_phieu(phieu), 'phieu': {k: v for k, v in phieu.items() if k != 'niem_phong'}, 'luat': luat(),
         'goc': dau_goc(P, phieu)}
    e = json.loads(json.dumps(e, ensure_ascii=False)); e['bam'] = _bam(e)
    for x in (kho_guong(P) / (e['id'] + '.jsonl'), f): _noi(x, e)
    ghi_moc(P, dict(n=0, bam=e['bam'], id0=e['id']), van_tay(P, phieu))


def main():
    ap = argparse.ArgumentParser(description='Máy đếm lượt (chỉ đọc)')
    ap.add_argument('--phim'); ap.add_argument('--so', action='store_true'); ap.add_argument('--chan-tren', action='store_true', dest='ct')
    a = ap.parse_args()
    if a.ct:
        for k, v in chan_tren().items(): print('%-9s %d' % (k, v))
        return 0
    if not a.phim: ap.error('cần --phim')
    try:
        so = So(a.phim)
    except TapCu as e:
        print('[may_dem]', e, '→ tập cũ, chạy như trước'); return 2
    except SoHong as e:
        print('[may_dem] SỔ HỎNG:', e); return 4
    s = so.tt
    if a.so:
        for e in so.ev: print(json.dumps({k: v for k, v in e.items() if k not in ('truoc', 'bam', 'luat', 'phieu')}, ensure_ascii=False))
    print('[may_dem] %s · nhánh %s · %s · đang ở %s · lượt đã mở %d (sửa theo khâu %s) · quay lui %d/%d · làm %.2f/%s giờ · hỏi %d · nợ %d%s' % (
        so.P.name, s.nhanh, s.L['che_do'][s.che_do]['ten'], s.khau, s.so_luot_mo, dict(s.n_khau), sum(s.quay.values()), s.t['quay_lui_tap'],
        s.t_lam / 3600, s.t['gio_lam'], len(s.hoi), len(s.no), ' · KẾT THÚC: ' + s.ket if s.ket else ''))
    return 0


if __name__ == '__main__':
    sys.exit(main())
