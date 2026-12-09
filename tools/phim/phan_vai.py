"""nguon/phan_vai.txt (dàn cảnh, ý đồ) + phan_vai_tay.txt (tay, thân, đầu) + cam_xuc.txt (mặt) + dong_tac.txt (động tác) + lời
→ tap/nguon/{truyen.json,canh.json,dien.txt,phan_vai_day.json} + the/phan-vai.html.
python -I -X utf8 -B phan_vai.py [--thu]   --thu: chỉ soát và chạy đối chứng, không ghi. Mã 1 khi còn LỖI.
Mặt và động tác KHÔNG chép tay: đọc thẳng hai file đã duyệt. Giờ là giờ ƯỚC 4,9 tiếng/giây. Máy không chấm được diễn hay hay dở."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu as _dl, luat_tap as _lt, tep_loi as _tep_loi, mat_bang as _mat_bang   # code chung: dữ liệu ở thư mục tập TAP
J = _dl('phan_vai', {}); LT = _lt('phan_vai')   # J: bảng riêng tập (tap_phan_vai.json); LT: luật riêng tập (luat_tap_phan_vai.py) hoặc None
import copy, hashlib, html, json, math, pathlib, re, sys
O = TAP; GOC = _GOC
def _tho():
    if '--tho' in sys.argv: return True
    if __name__ == '__main__': return False
    import proxy as _PX   # import làm thư viện (storyboard, phan_vai_the...) trên tập mang bản thô: đọc tiếp ở chế độ thô, không đòi dong_tac.txt
    return _PX.dang_che_do_tho(TAP)
THO = _tho()   # khâu 2.1 chia_shot: chạy trước dải 3, chưa có dong_tac.txt / phan_vai_tay.txt; mọi nhịp là nhịp giữ (pha giu)
GIU_TU = ('dung', 'ngoi', 'cam', 'nam', 'di')   # từ đóng của nhịp giữ (chân suy từ tên: md 04)
_LOI = (O / J['DAU_CAU_DAI']) if J.get('DAU_CAU_DAI') else _tep_loi()   # file lời: tap_phan_vai.json DAU_CAU_DAI nếu có, không thì tap.json 'loi'
_lt_ = lambda ten: getattr(LT, ten, None)   # luật riêng tập thiếu hàm nào thì bỏ qua hàm đó
sys.path[:0] = [str(O), str(GOC / 'quy_trinh_v42/skill/may')]
import doc as D, mat_anh as MA
e = html.escape
def doc_(f):
    if not (O / f).exists(): sys.exit(f'Thiếu file {O / f} (khâu 3.1: viết theo khuôn quy_trinh_v42/skill/mau/)')
    return (O / f).read_text(encoding='utf8')
def _tieu_de():
    """Dòng tiêu đề AI viết ở đầu nguon/phan_vai.txt (tập không khai ở tap_phan_vai.json thì lấy ở đây):
    GIAY n | DOAN a-b c-d | = MÃ | tên gọi trong chữ mô tả | N câu VAI (vai nhép miệng nói lời của câu)."""
    r = dict(GIAY=None, DOAN=None, HT={}, NOI={})
    for d in doc_('nguon/phan_vai.txt').splitlines():
        if m := re.match(r'GIAY (\d+)$', d): r['GIAY'] = int(m[1])
        elif m := re.match(r'DOAN ([\d\- ]+)$', d): r['DOAN'] = [[int(x) for x in q.split('-')] for q in m[1].split()]
        elif m := re.match(r'= (\w+) \| (.+)$', d): r['HT'][m[1]] = m[2].strip()
        elif m := re.match(r'N (\d+) (\w+)$', d): r['NOI'][int(m[1])] = m[2]
    return r


_TD = _tieu_de()
DI = set(D.DI) | set(J.get('DI_THEM', [])) | ({'di'} if THO else set())   # động tác nháp có bước chân, máy V4.2 chưa nhận là đi (ghi ở tap_phan_vai.json)
HOP_LOI = json.loads(doc_('nguon/ho_so.json')); VAI = list(MA.VAI)
_HS = {v['ma']: v for v in (HOP_LOI if isinstance(HOP_LOI, list) else HOP_LOI['vai'])}
# Người kể: tap_phan_vai.json VAI_KE nếu có, không thì vai có ô chuc_nang của Hồ sơ ghi "người kể"
VAI_KE = J.get('VAI_KE') or next((m for m, h in _HS.items() if 'người kể' in h['o'].get('chuc_nang', {}).get('nd', '').lower()), None)
# Chỗ khác bản Động tác: (vai, câu) -> (chuỗi mới, vì sao). Không sửa file của khâu trước. Dữ liệu ở tap_phan_vai.json khoá DOI = [[vai, câu, chuỗi, vì sao], ...]
DOI = {(v, n): (a, b) for v, n, a, b in J.get('DOI', [])}
CANH_BAO = {(v, n): t for v, n, t in J.get('CANH_BAO', [])}
CH, GI = 'choi', 'giay'
CAM = {v: {int(n): [tuple(x) for x in l] for n, l in d.items()} for v, d in J.get('CAM', {}).items()}   # sổ đồ: vai → câu → [(chữ neo, tay phải, tay trái)]
DEP_TRAN = set(J.get('DEP_TRAN', []))
NHOM = {k: [tuple(x) for x in l] for k, l in J.get('NHOM', {}).items()}


CAO_MOC = J.get('CAO_MOC', {})   # chỗ đứng hoặc nằm cao hơn sàn
TAM_CHAM = J.get('TAM_CHAM', {})   # câu -> tầm chạm riêng (stud) khi chạm không bằng tay giơ ngang (vd. xỏ dép: tay cúi chạm chân, người đứng xa hơn 1,6), 02/12
TAM_VOI = J.get('TAM_VOI', 1.8)   # tầm chạm (stud) cho cặp có lớp với tay chạm (tap_thu_vai.json VOI_TAY); cặp không có lớp này vẫn 1,6


def canh():
    """Bản mặt bằng các nơi: dữ liệu của tập (tap_phan_vai.json, khoá CANH). Mỗi lần gọi trả bản chép mới."""
    return copy.deepcopy(J['CANH'] if 'CANH' in J else _mat_bang()['canh'])   # cái loa khai CANH ở json; tập mới viết nguon/mat_bang.txt


TEN_NOI = J.get('TEN_NOI') or {k: v['ten'] for k, v in canh().items()}   # tên nơi: tap_phan_vai.json nếu có, không thì cột tên của mat_bang.txt


def giai_doan():
    """Các đoạn câu để duyệt: tap_phan_vai.json GIAI_DOAN, không có thì dòng DOAN của phan_vai.txt, không có nữa thì cắt mỗi đoạn tối đa 12 câu."""
    if J.get('GIAI_DOAN') or _TD['DOAN']: return [tuple(q) for q in J.get('GIAI_DOAN') or _TD['DOAN']]
    t = max(int(m[1]) for m in re.finditer(r'^(\d+)\|', LF.decode('utf8'), re.M)); return [(a, min(a + 11, t)) for a in range(1, t + 1, 12)]


def khoi_cua(c, ch):
    """Tên khối của shot vat: ở đúng bản mặt bằng của câu."""
    k = J.get('KHOI_CUA', {}); return ch + '_' + c['noi'][3:] if k and c['noi'][:3] == k['noi'][:3] and c['noi'] != k['noi'] and ch[4:] in k['khoi'] else ch


# Đích của đầu và mắt (L27, L28): cùng một nhóm mới là khớp.
DICH = [tuple(q) for q in J.get('DICH', [])]
VIET_DICH = J.get('VIET_DICH', {})


def dich(t, v=''):
    if re.search(r'né|khỏi', t): return ''   # quay đi: không có đích để so
    t = t.split(' về ')[-1] if ' về ' in t else t
    if t.startswith('về '): t = t[3:]
    r = next((k for k, q in DICH if re.search(q, t)), '')
    if r == VAI_KE and v == VAI_KE or r == v and v in VAI: return ''
    return 'GIAY' if r == 'TUI' else r


CAM_CHU = re.compile(r'ngón|khuỷu|khuỵu|gối', re.I); DUOC = re.compile(r'gối kê đầu|cái gối|gối tôi', re.I)
def cam_chu(t): return bool(CAM_CHU.search(DUOC.sub('', t)))


def vi_tri(loi, chu):
    """Chữ neo (chuỗi con) -> chỉ số từ trong câu, None nếu không có."""
    loi = re.sub('[“”]', ' ', loi).replace('  ', ' ').strip() if loi[:1] in '“' else re.sub('[“”]', '', loi); i = loi.lower().find(chu.lower())
    if i < 0: return None
    if i and loi[i - 1].isalnum() or i + len(chu) < len(loi) and loi[i + len(chu)].isalnum(): return None
    return len(loi[:i].split())


def chuoi(s):
    r = []
    for c in s.split('→'):
        m = re.fullmatch(r'(\S+)(?: ở "([^"]+)")?', c); r.append((m[1], m[2] or ''))
    return r


def bang(f):
    A, v = {}, ''
    if THO and f in ('nguon/cam_xuc.txt', 'nguon/dong_tac.txt') and not (O / f).exists(): return A   # --tho: nguồn dải 1.3/3 chưa có, nap() điền nhịp giữ
    for d in doc_(f).splitlines():
        if d[:1] == '@': v = d[1:].strip()
        elif re.match(r'\d+\|', d): n, c, ly = d.split('|', 2); A[v, int(n)] = (chuoi(c), ly)
    return A


def nap():
    X = dict(loi={}, nhip={}, cx={}, gai=[], bo='', cau={}, ds={})
    for d in _LOI.read_text(encoding='utf8').splitlines():
        p = d.split('|')
        if re.match(r'\d+\|', d): n = int(p[0]); X['loi'][n], X['nhip'][n], X['cx'][n] = p[4].replace('[LẬT] ', ''), int(p[1]), int(p[2])
        elif p[0] == 'G': X['gai'].append(p[1:])
        elif d.startswith('BO:'): X['bo'] = d[3:].strip()
    X['mat'] = bang('nguon/cam_xuc.txt'); X['dt'] = {} if THO else bang('nguon/dong_tac.txt')
    if not THO: X['dt'].update({k: (chuoi(v[0]), X['dt'][k][1]) for k, v in DOI.items()})
    X['cam'] = copy.deepcopy(CAM); X['tay'] = {}; X['canh'] = canh()
    X['kho'] = set(re.findall(r'^D\.(\w+)\s*=', (GOC / 'tools/kho_kit/DongTac.luau').read_text(encoding='utf8'), re.M)); X['nhap'] = set(re.findall(r'^D\.(\w+)\s*=', (doc_('dong_tac_moi.luau') if (O / 'dong_tac_moi.luau').exists() else ''), re.M))
    X['co'] = {}; c = None
    for v in HOP_LOI if isinstance(HOP_LOI, list) else HOP_LOI['vai']: X['co'][v['ma']] = {int(x) for x in []} or v
    for d in doc_('nguon/phan_vai.txt').splitlines():
        if m := re.match(r'C (\d+) (\w+) (.+)$', d): c = X['cau'][int(m[1])] = dict(n=int(m[1]), noi=m[2], gio=m[3], S=[], V={})
        elif m := re.match(r'([HPACTR]): (.+)$', d): c[m[1]] = m[2]
        elif m := re.match(r'G (\w+) (dung|ngoi|cam|nam|di)$', d): c.setdefault('giu', {})[m[1]] = m[2]   # ô giu (tuỳ chọn): từ đóng của vai ở câu này
        elif m := re.match(r'S (?:"([^"]+)" )?(\w+) (\S+) (-?\d+) (-?[\d.]+) (\w+) \| (.+)$', d): c['S'].append(dict(neo=m[1] or '', co=m[2], chu=re.sub(r'\bPH\b', 'PHU_HUYNH', m[3]), goc=m[4], cao=m[5], cd=m[6], ly=m[7]))
        elif m := re.match(r'V (\w+) (\w+)(?:>(\w+))? \| (.+?) \| (.+)$', d): c['V'][m[1]] = dict(moc=m[2], den=m[3] or '', nhin=[(q or '', w.strip()) for q, w in re.findall(r'(?:"([^"]+)" )?@([^;]+)', m[4])], y=m[5])
        elif re.match(r'(GIAY |DOAN |= |N \d+ )', d): pass   # dòng tiêu đề, đọc ở _tieu_de()
        elif d.strip() and d[0] != '#': raise SystemExit('không hiểu: ' + d[:70])
    for d in ([] if THO else doc_('nguon/phan_vai_tay.txt').splitlines()):
        if m := re.match(r'(\d+) (\w+)\|(.+)$', d):
            r = []
            for b in m[3].split('|'):
                q = re.match(r'"([^"]+)" (.+)$', b.strip()); o = [x.strip() for x in (q[2] if q else b).split(';')]; r.append((q[1] if q else '', o))
            X['tay'][int(m[1]), m[2]] = r
    if THO: nhip_giu(X)
    return X


def tu_giu(X, n, v, c, r):
    """Từ đóng của nhịp giữ: ô G của phan_vai.txt, không thì suy từ dòng V (đi, nằm, ngồi), sổ đồ cầm, không thì đứng."""
    if c.get('giu', {}).get(v): return c['giu'][v]
    if r['den']: return 'di'
    if re.search(r'nằm|ngủ', r['y'], re.I) or re.search(r'nam|ngu', r['moc']): return 'nam'
    if re.search(r'ngồi|ghế|giường', r['y'], re.I) or re.search(r'giuong|ghe|ngoi', r['moc']): return 'ngoi'
    return 'cam' if n in X['cam'].get(v, {}) and any(p != '-' or t != '-' for _, p, t in X['cam'][v][n]) else 'dung'


def nhip_giu(X):
    """--tho: điền mặt mặc định (02·2), động tác = từ đóng, bảng tay = giữ dáng cho mọi vai × câu. Soát vẫn đủ phần dàn cảnh và shot."""
    for n, c in X['cau'].items():
        for v, r in c['V'].items():
            X['mat'].setdefault((v, n), ([('02·2', '')], 'thô: chưa có Đường cảm xúc'))
            X['dt'][v, n] = ([(tu_giu(X, n, v, c, r), '')], 'nhịp giữ (thô)')
            X['tay'][n, v] = [('', ['buông xuôi', 'buông xuôi', 'thân thẳng', 'đầu thẳng'])]


def so_co(s): return {k for a, b in re.findall(r'(\d+)(?: tới (\d+))?', s) for k in range(int(a), int(b or a) + 1)}


def _co_mat():
    """Câu có mặt của vai: tap_phan_vai.json CO_MAT nếu có, không thì câu đầu của ô xuat_hien trong Hồ sơ (phần trước dấu chấm)."""
    if 'CO_MAT' in J: return J['CO_MAT']
    t = max(int(m[1]) for m in re.finditer(r'^(\d+)\|', LF.decode('utf8'), re.M)); r = {}
    for m, h in _HS.items():
        nd = re.split(r'\. ', h['o']['xuat_hien']['nd'])[0].rstrip('.'); r[m] = re.sub(r'(\d+) tới hết', lambda q: f'{q[1]} tới {t}', nd.replace('từ câu ', ''))
    return r



def cum(X, n, v): # cầm ở từng mốc lời
    return [(vi_tri(X['loi'][n], a) if a else 0, p, t) for a, p, t in X['cam'].get(v, {}).get(n, [('', '-', '-')])]


NGUOI = J.get('NGUOI', {})


def thieu_so_cam(so, cam):
    """VD-263: sổ trạng thái đạo cụ ghi món ở `tay:VAI.phai|trai` câu n mà sổ CAM (tap_phan_vai.json khoá CAM) không có món ở tay đó câu n.
    so = dao_cu/so_trang_thai.json {món: [{cau, cho, ...}]}; cam = {vai: {câu: [(neo, tay phải, tay trái)]}}. -> [(câu, vai, món, tay)]."""
    ra = []
    for mon, ds in (so or {}).items():
        for e in ds if isinstance(ds, list) else []:
            m = re.match(r'tay:(\w+)\.(phai|trai)', str(e.get('cho', '')))
            if not m: continue
            v, tay, n = m[1], m[2], int(e.get('cau', 0)); i = 1 if tay == 'phai' else 2
            if not any(len(x) > i and str(x[i]).strip() not in ('', '-') for x in cam.get(v, {}).get(n, [])): ra.append((n, v, mon, tay))
    return list(dict.fromkeys(ra))


def so_dao_cu():
    """dao_cu/so_trang_thai.json của tập (khâu dao_cu); chưa có thì {}."""
    f = O / 'dao_cu/so_trang_thai.json'
    try: return json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    except Exception: return {}


def soat(X):
    L = []; E = lambda n, *a: L.append(f'câu {n}: ' + ' '.join(map(str, a)))
    if not THO:
        for n, v, mon, tay in thieu_so_cam(so_dao_cu(), X['cam']): E(n, v, f'sổ đạo cụ ghi {mon} ở tay:{v}.{tay} mà sổ CAM (tap_phan_vai.json khoá CAM) không có món ở tay {tay}: thêm CAM (VD-263), không thì tay rỗng trong phim')
    dau = None
    if BAM and hashlib.sha256(LF).hexdigest() != BAM: E(0, 'băm file lời không khớp')
    if X['loi'] != LOI0: E(0, 'lời khác bản khoá')
    for n, s in X['loi'].items():
        c = X['cau'].get(n)
        if not c: E(n, 'thiếu câu'); continue
        for k in 'HPACTR':
            if len(c.get(k, '').split()) < dict(H=12, P=8, A=3, C=2, T=2, R=3)[k]: E(n, f'ô {k} mỏng')
        for q in c.get('H', '').split(';'):
            if '=' not in q: E(n, f'hình chứng minh "{q.strip()}" thiếu dấu =')
        if c['noi'] not in X['canh']: E(n, f"nơi {c['noi']} lạ"); continue
        noi = X['canh'][c['noi']]; tr = X['cau'].get(n - 1)
        if tr and tr['noi'][:3] != c['noi'][:3] and not re.search('cắt|qua|chuyển|whip', c.get('C', '')): E(n, f"đổi nơi {tr['noi']} → {c['noi']} thiếu chuyển cảnh")
        if tr and tr['noi'][:3] != c['noi'][:3] and 'cùng nơi' in c.get('C', ''): E(n, 'đổi nơi mà ghi cùng nơi')
        if not c['S'] or c['S'][0]['neo']: E(n, 'shot đầu phải không neo')
        t = -1
        for q in c['S']:
            i = vi_tri(s, q['neo']) if q['neo'] else 0
            if i is None or i <= t: E(n, f"shot neo \"{q['neo']}\" không có hoặc sai thứ tự")
            t = i if i is not None else t
            for x in [] if q['chu'].startswith('vat:') else q['chu'].split('+'):
                if x not in c['V']: E(n, f'shot quay {x} không có mặt')
            if q['chu'].startswith('vat:') and khoi_cua(c, q['chu'])[4:] not in {k[0] for k in noi['khoi']}: E(n, f"không có khối {q['chu']}")
        if cam_chu(' '.join([q.split('=', 1)[-1] for q in (c.get('H', '') + ';' + c.get('R', '')).split(';')] + [c.get(k, '') for k in 'PACT'] + [q['ly'] for q in c['S']])): E(n, 'chữ ngón, khuỷu, gối ở Phân cảnh')
        _lt_('soat_cau_dau') and LT.soat_cau_dau(globals(), X, c, n, E)
        can = {v for v in VAI if n in so_co(CO_MAT[v])}
        for v in can - set(c['V']): E(n, f'{v} có mặt theo Hồ sơ mà thiếu hàng')
        for v in set(c['V']) - can: E(n, f'{v} không có mặt theo Hồ sơ mà có hàng')
        for v, r in c['V'].items():
            for m in (r['moc'], r['den']):
                if m and m not in noi['mark']: E(n, v, f"mốc {m} không có ở {c['noi']}")
            if len(r['y'].split()) < 8: E(n, v, 'ý đồ dưới 8 chữ')
            if len(r['nhin']) < 1: E(n, v, 'thiếu nhìn')
            for ten, ds in (('mặt', X['mat'].get((v, n))), ('động tác', X['dt'].get((v, n)))):
                if not ds: E(n, v, f'thiếu {ten}'); continue
                t = -1
                for a, q in ds[0]:
                    i = vi_tri(s, q) if q else 0
                    if i is None or i <= t: E(n, v, f'{ten} neo "{q}" không nằm đúng trong câu')
                    t = i if i is not None else t
                    if ten == 'động tác' and not THO and a not in X['kho'] | X['nhap']: E(n, v, f'động tác {a} không có thật và không ghi ⚠')
                    if ten == 'mặt' and not re.fullmatch(r'\d\d·[123]', a): E(n, v, f'mã mặt {a} sai')
            if X['mat'].get((v, n)) and X['mat'][v, n] != MAT0.get((v, n)): E(n, v, 'mặt khác Đường cảm xúc')
            if r['den'] and X['dt'].get((v, n)) and not any(a in DI for a, _ in X['dt'][v, n][0]): E(n, v, 'có đường đi mà không có động tác đi')
            for q, w in r['nhin']:
                if q and vi_tri(s, q) is None: E(n, v, f'nhìn neo "{q}" không có trong câu')
                if w in VAI and w not in c['V']: E(n, v, f'nhìn {w} không có mặt')
                if w == v: E(n, v, 'tự nhìn mình')
            T = X['tay'].get((n, v))
            if not T: E(n, v, 'thiếu bảng tay'); continue
            t = -1
            for q, o in T:
                i = vi_tri(s, q) if q else 0
                if i is None or i <= t: E(n, v, f'bảng tay neo "{q}" không có hoặc sai thứ tự')
                t = i if i is not None else t
                if len(o) != 4 or not all(o): E(n, v, 'bảng tay không đủ tay trái; tay phải; thân; đầu')
            if len(T) < 2 and not THO: E(n, v, 'người nghe không có việc: dưới hai nhịp tay')
            for q, o in T:
                if cam_chu(' '.join(o)): E(n, v, 'chữ ngón, khuỷu, gối trong bảng tay:', '; '.join(o))
                i = vi_tri(s, q) if q else 0; nh = [w for a, w in r['nhin'] if (vi_tri(s, a) if a else 0) <= (i or 0)]
                if len(o) == 4 and nh and (a := dich(o[3], v)) and (b := dich(nh[-1], v)) and a != b: E(n, v, f'đầu quay về {a} mà mắt nhìn {b} ở "{q}"')
                if len(o) > 2 and re.search(r'(bước|chạy|đuổi)( \w+){0,2} [\d,]+ stud', o[2]): E(n, v, 'quãng bước ghi bằng số chép tay, phải theo toạ độ')
                _lt_('soat_vai') and LT.soat_vai(globals(), X, c, n, v, o, E)
            if any(re.search(r'[a-z]_[a-z]$', w) for _, w in r['nhin']): E(n, v, 'mắt nhìn ghi mã mốc')
            if v in NHOM and any(cam_chu(' '.join(g)) for g in NHOM[v]): E(n, v, 'chữ ngón, khuỷu, gối ở nhóm')
            if cam_chu(r['y']): E(n, v, 'chữ ngón, khuỷu, gối ở ý đồ')
            if n in X['cam'].get(v, {}):
                for a, p, t2 in X['cam'][v][n]:
                    if a and vi_tri(s, a) is None: E(n, v, f'sổ đồ neo "{a}" không có')
                    for q in (p, t2):
                        if len(re.split('[+,]', q)) > 1: E(n, v, 'một tay cầm hai món')
            g = {x: 1 for x in (SO0.get(v, {}).get(n, []) and [json.dumps(SO0[v][n])])}
            if json.dumps(X['cam'].get(v, {}).get(n)) != json.dumps(CAM.get(v, {}).get(n)): E(n, v, 'cầm khác sổ đồ')
        _lt_('soat_cau_cuoi') and LT.soat_cau_cuoi(globals(), X, c, n, E)
    _lt_('soat_het') and LT.soat_het(globals(), X, E)
    y = {}
    for n, c in X['cau'].items():
        for v, r in c['V'].items():
            if r['y'] in y: E(n, v, 'ý trùng với', y[r['y']])
            y[r['y']] = (n, v)
    return L


GIU_CHOI = {}   # câu -> sổ đạo cụ ghi chổi dựng vào xe lúc nào đó trong câu (nạp trong luat_tap, đọc so_trang_thai.json, chỉ đọc)
VAI_SOI = J.get('VAI_SOI', '')
MAT0 = bang('nguon/cam_xuc.txt'); SO0 = {}


def neo_tu(s, i):
    """Từ bắt đầu ở vị trí i -> cụm ngắn nhất mà máy V4.2 tìm ra đúng vị trí đó."""
    tk = D.tu_cua(s); w = s.split()
    for j in range(i + 1, len(w) + 1):
        a = re.sub(r'["“”]', '', ' '.join(w[i:j])); a = re.sub(r'[.,:;?!]+$', '', a)
        if D.tim(tk, a) == i and D.tim(tk, a) is not None: return a
    raise SystemExit(f'không neo được từ {i} trong {s}')


def lam_nguon(X):
    HS = {v['ma']: v for v in (HOP_LOI if isinstance(HOP_LOI, list) else HOP_LOI['vai'])}; o = lambda m, k: HS[m]['o'].get(k, {}).get('nd', '')
    MAU = {m: h['ao'] for m, h in HS.items()} | J.get('MAU', {})   # màu áo: Hồ sơ, tap_phan_vai.json đè nếu có
    vai = []
    for m in VAI:
        k = HS[m]['o']; lay = lambda *ks: next((k[a]['nd'] for a in ks if a in k and k[a]['nd'].strip()), 'theo Hồ sơ nhân vật')
        vai.append(dict(ma=m, ten=HS[m]['ten'], dang=(HS[m].get('dang') or ['tre_em' if m in J.get('TRE_EM', []) else 'chuan'])[0], nhom_tuoi=MA.VAI[m][0], tuoi=lay('tuoi'), mau=MAU[m], huy_hieu='', muon=lay('muon'), so=lay('so'), thiet=lay('thiet', 'diem_yeu', 'yeu'), bi_mat=lay('bi_mat'), dang_di=lay('dang_di', 'dang'), mat_net=lay('mat_net', 'net_mat'), giong=lay('giong'), thoi_quen=lay('thoi_quen'), quan_he=dict(chung=lay('quan_he')), bien_doi=lay('bien_doi')) | (dict(ke=True) if m == VAI_KE else {}))
    do = lambda n: (lambda s, a: (lambda i: s if i < 0 else s[:i] + '*' + s[i:i + len(a)] + '*' + s[i + len(a):])(s.lower().find(a.lower())))(X['loi'][n], X['cau'][n]['R'].split('=')[0].strip())
    gai = []
    for i, (ten, a, ta, b, tb) in enumerate(X['gai']): gai.append(dict(id=f'G{i + 1}', chi_tiet=ten, gai=int(a), kich_hoat=J.get('GAI_KICH_HOAT', {}).get(str(i), int(b)), tra=int(b), nghia_moi=f'{ten}: nhắc lại ở câu {b} với nghĩa khác', tu_gai=ta, tu_tra=tb))
    cau = [[n, X['nhip'][n], X['cx'][n], do(n) if n in DO else X['loi'][n]] for n in X['loi']]
    T = LT.truyen(globals(), X, vai, gai, cau) if _lt_('truyen') else dict(ten=J.get('TEN_BAI', _dl('ten_bai', '')), giay=J.get('GIAY') or _TD['GIAY'] or round(sum(len(c[3].split()) for c in cau) / 4.9), toc_do=4.9, vai=vai, gai=gai, cau=cau, nhom=NHOM)
    R = ['# Máy ghép từ nguon/phan_vai.txt, cam_xuc.txt, dong_tac.txt. Đừng sửa tay: sửa nguồn rồi chạy phan_vai.py.']
    for n, c in sorted(X['cau'].items()):
        s = X['loi'][n]; do_ = [k.lower() for k in dict.fromkeys(re.findall(r'\b[A-Z][A-Z_]{1,}\b', c['P'] + ' ' + ' '.join(c['T']))) if k not in VAI]
        do_ += [q for v in c['V'] for _, p, t in X['cam'].get(v, {}).get(n, []) for q in (p, t) if q != '-']
        R.append(f"C{n} {c['noi']} {c['gio']} | H: {c['H']}; {c['R']} | P: {', '.join(dict.fromkeys(do_)) or 'không'} | A: {c['A']} | C: {c['C']} | SO: {c['T']}")
        for v, r in c['V'].items():
            M = {vi_tri(s, q) if q else 0: a for a, q in X['mat'][v, n][0]}; A = {vi_tri(s, q) if q else 0: a for a, q in X['dt'][v, n][0]}; b = []
            for i in sorted(set(M) | set(A)):
                a = A[max(k for k in A if k <= i)]; m = M[max(k for k in M if k <= i)].split('·'); b.append((f'"{neo_tu(s, i)}" ' if i else '') + f'{a}/{m[0]}/{m[1]}')
            den = f">{r['den']}" if r['den'] else ''
            R.append(f"{v} {r['moc']}{den} nhin={HS[r['nhin'][0][1]]['ten'] if r['nhin'][0][1] in HS else r['nhin'][0][1]} : {' ; '.join(b)} | {r['y']}")
        for q in c['S']:
            ch = khoi_cua(c, q['chu']); i = vi_tri(s, q['neo']) if q['neo'] else 0
            R.append('S ' + (f'"{neo_tu(s, i)}" ' if i else '') + f"{q['co']} {ch} {q['goc']} {q['cao']} {q['cd']} | {q['ly']}")
    return T, '\n'.join(R) + '\n'


DO = set(J.get('DO', []))


def day(X, P):
    """Bảng dày KF-002: nhịp có chữ từ phan_vai_tay.txt; nhịp chen giữa (cách ≤ 0,95 s) là nhịp giữ hoặc thu, máy điền, không thêm diễn."""
    ra = dict(ghi='Nhịp pha dinh/da lấy chữ viết tay; nhịp pha giu/thu do máy chen cho đủ dày, chỉ giữ dáng trước đó.', cau={}, khoi=[])
    for c in P['cau']:
        n = c['n']; X0 = X['cau'][n]; tt = c['tt']; s = X['loi'][n]
        ra['cau'][str(n)] = dict(boi_canh=f"{TEN_NOI[X0['noi']]}, {X0['gio']}. Trạng thái: {X0['T']}. {X0['A']}.", hinh_chung_minh=X0['H'] + '; ' + X0['R'], trang_thai=X0['T'], dao_cu=X0['P'], chuyen_vao=X0['C'], am_thanh=X0['A'], shot_goi_y='; '.join(f"{q['co']} {q['chu']} {('từ ' + q['neo']) if q['neo'] else 'từ đầu câu'}: {q['ly']}" for q in X0['S']), tu_do_dinh=X0['R'], su_kien=X0['T'])
        for v in c['vai']:
            m = v['ma']; r = X0['V'][m]; T = {vi_tri(s, q) if q else 0: o for q, o in X['tay'][n, m]}; M = {vi_tri(s, q) if q else 0: a for a, q in X['mat'][m, n][0]}; A = {vi_tri(s, q) if q else 0: a for a, q in X['dt'][m, n][0]}
            N = {vi_tri(s, q) if q else 0: w for q, w in r['nhin']}; G = cum(X, n, m); lay = lambda d, i: d[max(k for k in d if k <= i)]
            uu = sorted(set(T) | set(M) | set(A)); chon = [0]
            for i in uu[1:]:
                while i < len(tt) and tt[i] - tt[chon[-1]] < .5: i += 1   # neo quá sát: dời nhịp sang chữ kế
                if i < len(tt): chon.append(i)
            def noi(a, b):   # chuỗi chữ chen giữa a và b: mọi khoảng 0,5–0,9 (SM-084) s; b=None là hết câu
                het = c['t1'] if b is None else tt[b]
                if het - tt[a] <= .9: return []
                for k in reversed([k for k in range(a + 1, len(tt) if b is None else b) if .5 <= tt[k] - tt[a] <= .9]):
                    if het - tt[k] >= (.15 if b is None else .5) and (r := noi(k, b)) is not None: return [k] + r
                return None
            moi, q = [0], chon[1:]
            while q:
                b = q.pop(0)
                while b < len(tt) and (tt[b] - tt[moi[-1]] < .5 or noi(moi[-1], b) is None): b += 1
                if b < len(tt): moi += noi(moi[-1], b) + [b]
            moi += noi(moi[-1], None) or []
            chon = moi
            nh, tr = [], None; w = s.split(); dem = 0
            for j, i in enumerate(chon):
                o = list(lay(T, i)); that = any((chon[j - 1] if j else -1) < q <= i for q in T); mat = lay(M, i); p, t = next((b, d) for a, b, d in reversed(G) if a <= i)
                x, z, _ = D.o(v, tt[i])
                if not that:
                    g = lambda q: 'giữ: ' + re.sub(r'^giữ: ', '', q); dem += 1
                    o = [g(o[0]), g(o[1]), ('thở ra, giữ dáng ' if dem % 2 else 'hít vào, giữ dáng ') + o[2], 'giữ hướng ' + o[3]]
                if that and j and nh[-1]['pha'] == 'dinh':   # hai nhịp viết tay liền nhau: nhịp trước thành đà (L30)
                    nh[-1]['pha'] = 'da'
                pha = 'da' if j == 0 else 'dinh' if that else 'thu' if nh[-1]['pha'] == 'dinh' else 'giu'
                a = lay(A, i); nh.append(dict(t=tt[i], chu=re.sub(r'["“”]|[.,:;?!]+["”]?$', '', w[i]), anim=f'{a} (lớp tay riêng)', tay_trai=o[0], tay_phai=o[1], than=o[2], dau=o[3], mat=mat, nhin='@' + lay(N, i), cam=f'P {p}, T {t}', toa_do=f"{x:.2f}; {CAO_MOC.get(r['moc'], 0):g}; {z:.2f}", pha=pha, may_chen=not that))
            if v['di'] and nh:   # đoạn đi hết sau nhịp cuối (thường đúng lúc hết câu): nhịp cuối phải đứng ở chỗ tới (lỗi mat_di câu 10 ME, 01/12)
                x, z, _ = D.o(v, max(b for _, b in v['di'])); nh[-1]['toa_do'] = f"{x:.2f}; {CAO_MOC.get(r['moc'], 0):g}; {z:.2f}"; nh[-1]['den_noi'] = 'nhịp cuối đứng ở chỗ tới (đoạn đi hết sau nhịp cuối)'
            k = dict(cau=n, vai=m, moc=r['moc'], nen=m in J.get('NEN', []) and not any(m in q['chu'].split('+') and q['co'] != 'rong' for q in c['shot']), nhin=', '.join((f'tới “{q}” thì nhìn ' if q else 'đầu câu nhìn ') + HT.get(t, t) for q, t in r['nhin']), y=r['y'], nhip=nh)
            if len(M) < 2: k['giu_mat_ly_do'] = 'Đường cảm xúc ghi một mặt cho cả câu này'
            if len({q['nhin'] for q in nh}) < 2: k['giu_nhin_ly_do'] = 'mắt giữ một đích suốt câu vì cảm xúc không đổi'
            if (m, n) in DOI: k['khac_dong_tac'] = DOI[m, n][1]
            if (m, n) in CANH_BAO: k['canh_bao'] = CANH_BAO[m, n]
            if m in NHOM: k['nhom'] = [dict(moc=q[0], ai=q[1], kieu=q[J.get('NHOM_KIEU', {}).get(str(n), -1)]) for q in NHOM[m]]
            ra['khoi'].append(k)
    gian_cach(ra)
    noi_khoi(ra, X)
    di_bang_chan(ra)
    return ra


DI_CHAN = {'walk': .35, 'chay': .25, 'step_backward': .7}   # giây một bước, khớp thu_vai.DI


def chan_vai():
    """chiều dài chân (stud) từng vai theo dáng trong hồ sơ (nguoi.SD), như máy thử vai đo."""
    try:
        sys.path.insert(0, str(_GOC / 'quy_trinh_v42/tools/ban_ve')); import nguoi as NG
        HS = json.loads((TAP / 'nguon/ho_so.json').read_text(encoding='utf8'))
        return {x['ma']: NG.SD[x['dang'][0]]['Left Leg'][1] for x in HS}
    except Exception: return {}


BUOC_TOI = {'walk': 1.1, 'chay': 2.4, 'step_backward': 1.1}   # bước dài nhất (× chân), chừa dưới mức máy thử vai (1,2 / 2,6)


def di_bang_chan(ra, chan=None):
    """Vai dời chỗ giữa hai nhịp thì phải đi bằng chân (lỗi 'trượt' của máy thử vai, 40 chỗ khi chạy mọi câu, 01/12).
    Ghi lớp chân riêng (ô 'chan' = walk/chay) dưới động tác thân đã duyệt; không đổi ô anim (đổi anim làm mất động tác như hôn trán câu 10, kiem_vai B2/B3).
    Không đủ thời gian thì bắt đầu đi sớm hơn (lùi về các nhịp trước đứng cùng chỗ cũ); vẫn thiếu thì tới nơi muộn hơn
    (các nhịp sau cùng câu đi dần tới chỗ mới, rải toạ độ đều theo giờ). Ghi lý do vào nhịp (di_chan)."""
    chan = chan if chan is not None else chan_vai()
    xyz = lambda q: [float(a) for a in q.split(';')]
    kc = lambda p, q: ((p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2) ** .5
    hop = lambda dd, T, m, c: dd / max(1, round(T / DI_CHAN[m])) <= BUOC_TOI[m] * c
    for k in ra['khoi']:
        L = k['nhip']; c = chan.get(k['vai'], 2.0)
        bi = 1
        while bi < len(L):
            a, b = L[bi - 1], L[bi]
            p, q = xyz(a['toa_do']), xyz(b['toa_do']); dd = kc(p, q); goc = a['anim'].split(' ')[0]
            goc = a.get('chan') or goc
            if dd < .2 or goc in DI_CHAN and a.get('di_chan') is None and hop(dd, b['t'] - a['t'], goc, c): bi += 1; continue
            can = dd / (BUOC_TOI['chay'] * c) * DI_CHAN['chay']   # thời gian tối thiểu (chạy)
            ai = bi - 1
            while ai > 0 and b['t'] - L[ai]['t'] < can and (xyz(L[ai - 1]['toa_do'])[0::2] == p[0::2] or kc(xyz(L[ai - 1]['toa_do']), xyz(L[ai]['toa_do'])) >= .2): ai -= 1   # lùi qua nhịp đứng yên chỗ cũ hoặc đang đi dở (đi thẳng một mạch, đều tốc)
            p = xyz(L[ai]['toa_do'])
            ci = bi   # tới nơi muộn hơn: nhịp đích dời về sau
            while ci < len(L) - 1 and L[ci]['t'] - L[ai]['t'] < can: ci += 1
            q = xyz(L[ci]['toa_do']); dd = kc(p, q)
            T = max(L[ci]['t'] - L[ai]['t'], .05)
            moi = next((m for m in ('walk', 'chay') if hop(dd, T, m, c)), 'chay')
            for j in range(ai, ci):
                n = L[j]; g = n['anim'].split(' ')[0]; f = (n['t'] - L[ai]['t']) / T
                n['toa_do'] = f"{p[0] + (q[0] - p[0]) * f:.2f}; {p[1]:g}; {p[2] + (q[2] - p[2]) * f:.2f}"
                n['chan'] = moi; n['di_chan'] = f'lớp chân {moi} dưới động tác {g}: đi {dd:.2f} stud trong {T:.2f} s (từ nhịp {L[ai]["chu"]} tới nhịp {L[ci]["chu"]})'
            bi = ci + 1


def gian_cach(ra, chan=None):
    """Hai vai (không cùng là nền) đứng sát hơn (chân A + chân B) + 0,3 stud (tầm hai cánh tay) thì tay vung lồng vào người kia
    (lỗi 'lồng' máy thử vai: Mẹ–Tôi cách 1,5 stud, 34 chỗ, 01/12). Đẩy cả hai ra đều nhau theo đường nối, cả câu.
    Câu có mẫu bố cục (<tập>/b3/bo_cuc_cau.json, goi_y_cho.py) thì sàn = cự ly tối thiểu của mẫu (≥ 1,6), không đẩy hai người xa quá khung 9:16.
    Câu có chạm cố ý (tap_thu_vai.json DUOC_CHAM, tap_phan_vai_the.json CHAM, hoặc tap_phan_vai.json CHAM_CAU [câu, vai, vai]) thì giữ nguyên; vai đang chạm thì đứng yên, người kia lùi đủ."""
    chan = chan if chan is not None else chan_vai()
    try: dc = json.loads((TAP / 'tap_thu_vai.json').read_text(encoding='utf8')).get('DUOC_CHAM', [])
    except Exception: dc = []
    try: ct = json.loads((TAP / 'tap_phan_vai_the.json').read_text(encoding='utf8')).get('CHAM', {})
    except Exception: ct = {}
    try: bc = {int(k): v for k, v in json.loads((TAP / 'b3' / 'bo_cuc_cau.json').read_text(encoding='utf8')).items()}   # mẫu bố cục 9:16 theo câu (tools/phim/bo_cuc/goi_y_cho.py, I.1.2.t)
    except (OSError, ValueError): bc = {}
    cham = {(x[0], frozenset((x[1], x[3]))) for x in dc} | {(x[0], frozenset(x[1:3])) for x in J.get('CHAM_CAU', [])} | {(int(n), frozenset(v[:2])) for n, v in ct.items()}
    xyz = lambda q: [float(a) for a in q.split(';')]
    C = {}
    for k in ra['khoi']: C.setdefault(k['cau'], []).append(k)
    for n, K in C.items():
        for i, a in enumerate(K):
            for b in K[i + 1:]:
                if a['nen'] and b['nen'] or not a['nhip'] or not b['nhip'] or (n, frozenset((a['vai'], b['vai']))) in cham: continue
                toi = chan.get(a['vai'], 2.0) + chan.get(b['vai'], 2.0) + .3
                if (bc.get(n) or {}).get('cu_ly'): toi = min(toi, max(1.6, float(bc[n]['cu_ly'][0])))   # mẫu ghi đè sàn (duyệt 05/12): khung dọc hẹp, không đẩy xa hơn cự ly mẫu; tay lồng thì do_gian_cham nới
                cap = [(((xyz(x['toa_do'])[0] - xyz(y['toa_do'])[0]) ** 2 + (xyz(x['toa_do'])[2] - xyz(y['toa_do'])[2]) ** 2) ** .5, x, y) for x in a['nhip'] for y in b['nhip'] if abs(x['t'] - y['t']) < .5]
                gan = min(cap, key=lambda z: z[0]) if cap else None
                if not gan or gan[0] >= toi: continue
                pa, pb = xyz(gan[1]['toa_do']), xyz(gan[2]['toa_do']); dx, dz = pa[0] - pb[0], pa[2] - pb[2]; d = (dx * dx + dz * dz) ** .5
                if d < .05: dx, dz, d = 1.0, 0.0, 1.0
                neo = {v for (c_, cap_) in cham if c_ == n for v in cap_}   # vai đang chạm cố ý với người khác trong câu: đứng yên, người kia lùi đủ
                pa_, pb_ = (0 if a['vai'] in neo else 1), (0 if b['vai'] in neo else 1)
                if not pa_ + pb_: continue
                for k, h, w in ((a, 1, pa_), (b, -1, pb_)):
                    if not w: continue
                    s = (toi - gan[0]) / (pa_ + pb_) / d
                    for m in k['nhip']:
                        p = xyz(m['toa_do']); m['toa_do'] = f"{p[0] + h * dx * s:.2f}; {p[1]:g}; {p[2] + h * dz * s:.2f}"
                    k['gian_cach_stud'] = round(k.get('gian_cach_stud', 0) + s * d, 3)
                    k.setdefault('gian_cach', []).append(f"dời {s * d:.2f} stud ra xa {b['vai'] if h > 0 else a['vai']} (đứng cách {gan[0]:.2f}, tối thiểu {toi:.2f})")

    tam = {}
    try:
        for n, x, y, i in json.loads((TAP / 'tap_kiem_vai.json').read_text(encoding='utf8')).get('CHAM', []): tam.setdefault((n, frozenset((x, y))), []).append(i)
    except (OSError, ValueError): pass
    voi = set()   # cặp có lớp "với tay chạm" (tap_thu_vai.json VOI_TAY): tay tự giải IK tới chỗ chạm, nên tầm chạm nới từ 1,6 lên TAM_VOI stud
    try:
        for x in json.loads((TAP / 'tap_thu_vai.json').read_text(encoding='utf8')).get('VOI_TAY', []): voi.add((x['cau'], frozenset((x['vai'], x['toi']))))
    except (OSError, ValueError): pass
    for n_, cap_ in (J.get('GIAN_THEM') or {}).items():   # nới thêm do tools/phim/do_gian_cham.py dò (tay hết lồng, chạm cố ý vẫn đạt)
        K = {k['vai']: k for k in C.get(int(n_), [])}
        for ab, s in cap_.items():
            a_, b_ = ab.split('|')
            if a_ not in K or b_ not in K or not s: continue
            pa = [sum(xyz(m['toa_do'])[q] for m in K[a_]['nhip']) / len(K[a_]['nhip']) for q in (0, 2)]
            pb = [sum(xyz(m['toa_do'])[q] for m in K[b_]['nhip']) / len(K[b_]['nhip']) for q in (0, 2)]
            dx, dz = pa[0] - pb[0], pa[1] - pb[1]; d = (dx * dx + dz * dz) ** .5 or 1.0
            for i_ in tam.get((int(n_), frozenset((a_, b_))), ()):   # chạm cố ý (tap_kiem_vai.json CHAM, luật F2): nhịp chạm vẫn trong tầm tay 1,6 stud
                u, w = xyz(K[a_]['nhip'][i_]['toa_do']), xyz(K[b_]['nhip'][i_]['toa_do'])
                s = min(s, max(0, (TAM_CHAM.get(str(n_)) or (TAM_VOI if (int(n_), frozenset((a_, b_))) in voi else 1.6)) - math.hypot(u[0] - w[0], u[2] - w[2])))
            if s <= 0: continue
            for k, h in ((K[a_], 1), (K[b_], -1)):
                for m in k['nhip']:
                    q = xyz(m['toa_do']); m['toa_do'] = f"{q[0] + h * dx / d * s / 2:.2f}; {q[1]:g}; {q[2] + h * dz / d * s / 2:.2f}"
                k['gian_cach_stud'] = round(k.get('gian_cach_stud', 0) + s / 2, 3)
                k.setdefault('gian_cach', []).append(f"nới thêm {s / 2:.2f} stud ra xa {b_ if h > 0 else a_} (do_gian_cham: tay hết lồng)")

def noi_khoi(ra, X):
    """Nối khối (luật ngầm "vai liền mạch qua ranh giới câu", lỗi nhay_nguon 01/12): cùng vai, cùng nơi (3 ký tự đầu mã nơi), không có câu khác nơi
    chen giữa thì đầu khối sau phải ở đúng chỗ cuối khối trước. Lệch 0,3–20 stud: nhịp đầu khối sau đặt lại ở chỗ cũ, vai đi tới chỗ mới ở nhịp kế.
    Không nối: khác mã nơi đầy đủ (NGO/NGOV/NGOD là các phim trường đặt xa nhau), câu sau nhảy thời gian ("cắt qua ..."), lệch > 20 stud (khác phim trường)."""
    noi = {n: X['cau'][n]['noi'] for n in X['cau']}
    xyz = lambda q: [float(a) for a in q.split(';')]
    truoc = {}
    for k in sorted(ra['khoi'], key=lambda k: k['cau']):
        m, n = k['vai'], k['cau']; p = truoc.get(m); truoc[m] = k
        if not p or not k['nhip'] or noi[n] != noi[p['cau']] or any(noi[c] != noi[n] for c in range(p['cau'] + 1, n) if c in noi): continue
        a, b = xyz(p['nhip'][-1]['toa_do']), xyz(k['nhip'][0]['toa_do'])
        if not .3 < ((a[0] - b[0]) ** 2 + (a[2] - b[2]) ** 2) ** .5 <= 20 or re.search(r'cắt qua|cắt (sáng|tối|chiều)|hôm sau|nhiều buổi|năm sau|nhảy (vài|mấy|ít) giây', X['cau'][n]['C']): continue
        k['nhip'][0]['toa_do'] = p['nhip'][-1]['toa_do']
        k['noi_khoi'] = f'đầu câu đứng đúng chỗ cuối câu {p["cau"]}' + (', đi tới chỗ mới ở nhịp kế' if len(k['nhip']) > 1 else '')


HT = J.get('HT') or _TD['HT']


def the(X, dd):
    JS = re.search(r"JS = r'''(.*?)'''", (_MA / 'ho_so.py').read_text(encoding='utf8'), re.S)[1]; assert JS.count('duyet_ho_so') == 1
    JS = JS.replace('duyet_ho_so', 'duyet_phan_vai').replace('hs-', 'pv-'); ten = dict(re.findall(r'(\w+)=([^|\']+)', re.search(r"TEN = dict\(x.split\('='\) for x in '''(.*?)'''", (_MA / 'dong_tac.py').read_text(encoding='utf8'), re.S)[1]))
    bn = {m[1]: m[2] for m in re.finditer(r'^\| (\d+) \| ([^|]+?) \|', (GOC / 'tools/mat_dong/tfe_chung/bang_mat_ngan.md').read_text(encoding='utf8'), re.M)}
    K = {(k['cau'], k['vai']): k for k in dd['khoi']}; D4 = giai_doan()
    anh = lambda m, x: ''.join(f'<i class="mt m-{t}-{x}" role="img" aria-label="{x} {e(bn[x])}"></i>' for t in MA.VAI[m])
    viet = lambda t: re.sub(r'\b[A-Z][A-Z_]+\b', lambda q: HT.get(q[0], J.get('VIET_THEM', {}).get(q[0], q[0])), t)
    ra = '<style>.pv table{border-collapse:collapse;width:100%}.pv td,.pv th{vertical-align:top;text-align:left;padding:6px 8px;border-bottom:1px solid #2c3b45}.pv .mt{width:46px;height:46px}.pv ul{margin:4px 0 8px;padding-left:1.2em}.pv .luoi{grid-template-columns:1fr}.pv th{min-width:7em}.pv td:nth-child(3){min-width:22em}.pv td:nth-child(2){min-width:10em}</style>'
    ra += f'<p>{len(X['cau'])} câu, {len(K)} hàng vai. Từng câu: hình chứng minh, đạo cụ, tiếng, chuyển cảnh, khung hình gợi ý, rồi từng vai đứng đâu, nhìn ai, làm gì, mặt nào, ý đồ gì. Mặt lấy thẳng từ Đường cảm xúc, động tác lấy thẳng từ thẻ Động tác. Giờ là giờ ước 4,9 tiếng/giây.</p><p><b>Chờ bạn duyệt.</b> Máy chỉ soát đủ, đúng chữ, đúng sổ đồ. Diễn có hay không là bạn xem.</p>'
    ra += '<details><summary>Chỗ tự chọn và chỗ khác bản Động tác (bạn xem giúp)</summary><ul>' + ''.join(f'<li>Câu {n} {e(HT.get(v, v))}: {e(t[1])}</li>' for (v, n), t in sorted(DOI.items(), key=lambda q: q[0][1])) + ''.join(f'<li>Câu {n} {e(HT.get(v, v))}: {e(t)}</li>' for (v, n), t in CANH_BAO.items()) + '' + ''.join(J.get('GHI_CHU_THE', [])) + '</ul></details>'
    ra += '<details><summary>Cách đứng riêng của 8 hàng xóm và 8 phụ huynh</summary><div class="cuon pv"><table>' + ''.join(f'<tr><th>{e(q[1])}</th><td>{e("; ".join(q[2:]))}</td></tr>' for m in NHOM for q in NHOM[m]) + '</table></div></details>'
    ra += '<div id="pv-bang" class="pv"><p id="pv-tong"></p><p id="pv-tb" role="status"></p><div class="hstop">' + ''.join(f'<button type="button" data-mo="D{i}" aria-pressed="false">Câu {a}–{b}<small></small></button>' for i, (a, b) in enumerate(D4)) + '</div><label class="loc"><input type="checkbox" id="pv-loc">Ẩn câu đã ưng</label>'
    for i, (a, b) in enumerate(D4):
        ra += f'<section class="hs" id="pv-D{i}" data-vai="D{i}" hidden><div class="hsdau"><div><h3>Câu {a}–{b}</h3><p class="dem"></p></div></div><div class="luoi">'
        for n in range(a, b + 1):
            c = X['cau'][n]; t = ''
            for v in c['V']:
                k = K[n, v]; ten_dt = ' → '.join(ten.get(q, q) + (f' ở “{z}”' if z else '') for q, z in X['dt'][v, n][0]); mat = ' → '.join(f'{q} {e(bn[q[:2]])}' + (f' ở “{e(z)}”' if z else '') for q, z in X['mat'][v, n][0])
                cam = {'P': 'tay phải', 'T': 'tay trái'}; nhip = ''.join(f'<li>{("ở “" + e(q) + "”: ") if q else ""}tay trái {e(o[0])}; tay phải {e(o[1])}; thân {e(o[2])}; đầu {e(o[3])}</li>' for q, o in X['tay'][n, v])
                g = '; '.join((f'tới “{z}” ' if z else '') + ('tay không' if p == q == '-' else 'cầm ' + ', '.join(f'{s} {HT.get(d.upper(), {"dep": "dép", "mic": "mic", "but": "bút"}.get(d, d))}' for s, d in (('phải', p), ('trái', q)) if d != '-')) for z, p, q in X['cam'].get(v, {}).get(n, [('', '-', '-')]))
                mieng = 'Hát' if [n, v] == J.get('HAT') else 'Nói' if NOI.get(n) == v else 'Ngậm'
                ra_ = f'<tr><th>{e(HT.get(v, {"PHU_HUYNH": "Phụ huynh"}.get(v, v)))}<br>{"".join(anh(v, q[:2]) for q, _ in X["mat"][v, n][0])}</th><td>{e(c["V"][v]["moc"])}{" → " + e(c["V"][v]["den"]) if c["V"][v]["den"] else ""}<br>{e(k["nhin"])}<br>{e(g)}<br>Miệng: {mieng.lower()}</td><td><b>{e(ten_dt)}</b><br>{mat}<ul>{nhip}</ul>{e(viet(k["y"]))}{"<br>" + e(k["khac_dong_tac"]) if "khac_dong_tac" in k else ""}{"<br>" + e(k["canh_bao"]) if "canh_bao" in k else ""}</td></tr>'; t += ra_
            noi_dung = f'<p class="cy">{e(X["loi"][n])}</p><p>{e(TEN_NOI[c["noi"]])}, {e(c["gio"])}. {e(viet(c["T"]))}.</p><ul>' + ''.join(f'<li><b>{e(q.split("=")[0].strip())}</b>: {e(viet(q.split("=", 1)[1].strip()))}</li>' for q in (c['H'] + ('; đỉnh hình ' + c['R'])).split(';')) + f'</ul><p>Đạo cụ: {e(viet(c["P"]))}. Tiếng: {e(c["A"])}. Vào cảnh: {e(c["C"])}.</p><p>Khung gợi ý (khâu Dope sheet chốt): ' + e(viet('; '.join({'dac_ta': 'đặc tả', 'can': 'cận', 'trung': 'trung', 'toan': 'toàn', 'rong': 'rộng'}[q['co']] + (f' từ “{q["neo"]}”' if q['neo'] else '') + ': ' + q['ly'] for q in c['S']))) + '</p>' + (f'<div class="cuon"><table>{t}</table></div>' if t else '<p>Không có vai nào trong khung, đúng Hồ sơ.</p>')
            bam = hashlib.sha256(noi_dung.encode()).hexdigest()[:10]
            ra += f'<div class="o" data-id="C~{n}" data-bam="{bam}"><div class="dau"><b>Câu {n}</b></div>{noi_dung}<div class="nut"><button type="button" data-tt="ung" aria-pressed="false">Ưng</button><button type="button" data-tt="sua" aria-pressed="false">Cần sửa</button><span class="kq" role="status"></span></div><label class="ghi" hidden>Muốn sửa thế nào<textarea rows="2"></textarea></label></div>'
        ra += '</div></section>'
    (O / 'the').mkdir(exist_ok=True); (O / 'the/phan-vai.html').write_text(ra + f'</div><script>{JS}</script>', encoding='utf8', newline='\n')


LF = _LOI.read_bytes().replace(bytes([13, 10]), bytes([10]))
BAM = J.get('BAM', '')   # băm khoá của file lời; tập không khai thì không soát băm
NOI = {int(k): v for k, v in (J.get('NOI') or _TD['NOI']).items()}
CO_MAT = _co_mat()
LOI0 = {}


def hong():
    return LT.hong(globals()) if _lt_('hong') else []


GIA_SHOT = 1.7   # giây/shot (SM-136): số shot câu = ⌈giây câu / 1,7⌉, câu dưới 1,7 s được 1 shot; shot > 3,5 s phải có "tĩnh:" ở lý do


def so_shot_can(giay):
    """số dòng S tối thiểu của câu dài `giay` giây."""
    return max(1, math.ceil(giay / GIA_SHOT - 1e-9))


def kiem_so_shot(cau_giay, shots):
    """hàm thuần. cau_giay = {số câu: giây}; shots = [dict(cau, giay, ly_do)] (giây = độ dài shot theo cùng thang giờ). -> [lỗi]:
    số dòng S của câu < ⌈giây câu/1,7⌉, hoặc shot > 3,5 s mà lý do không có 'tĩnh:'."""
    L = []; dem = {}
    for q in shots: dem[q['cau']] = dem.get(q['cau'], 0) + 1
    for n, g in sorted(cau_giay.items()):
        can = so_shot_can(g)
        if dem.get(n, 0) < can: L.append(f'SO_SHOT câu {n} ({g:.2f} s) có {dem.get(n, 0)} dòng S, cần ≥ {can} (số shot câu = ⌈giây câu/{GIA_SHOT}⌉)')
    for q in shots:
        if q['giay'] > 3.5 + 1e-9 and 'tĩnh:' not in str(q.get('ly_do', '')): L.append(f"SHOT_DAI câu {q['cau']} dài {q['giay']:.2f} s > 3,5 s mà lý do không có \"tĩnh:\"")
    return L


def canh_bao_nhip(khoang):
    """hàm thuần, chỉ cảnh báo VỪA. khoang = [giây giữa hai nhịp liền nhau của vai chính]. -> [lời] khi trung vị > 0,85 s hoặc nhịp > 0,9 s chiếm > 30%."""
    if not khoang: return []
    d = sorted(khoang); n = len(d); tv = d[n // 2] if n % 2 else (d[n // 2 - 1] + d[n // 2]) / 2; dai = sum(1 for x in d if x > .9 + 1e-9) / n; r = []
    if tv > .85 + 1e-9: r.append(f'NHỊP trung vị {tv:.2f} s > 0,85 s (SM-084)')
    if dai > .3 + 1e-9: r.append(f'NHỊP {dai * 100:.0f}% khoảng nhịp > 0,9 s (> 30%)')
    return r


def _giay_cau(cau):
    """giây thật của từng câu: giong.json nếu có (tap.json 'giong' hoặc giong_ghep), không thì giờ ước của doc.py. -> {n: giây}"""
    gi = {}
    try:
        g = _dl('giong'); f = (GOC / g if g else O / 'giong_ghep') / 'giong.json'
        if f.exists(): gi = {int(k): float(v['dai']) for k, v in json.loads(f.read_text(encoding='utf8')).items()}
    except Exception: gi = {}
    return {c['n']: gi.get(c['n'], c['t1'] - c['t0']) for c in cau}


def kiem_nhip_shot(P, dd):
    """chạy 2 kiểm trên P = D.doc(...) và dd = phan_vai_day. -> số LỖI (đã in)."""
    gc = _giay_cau(P['cau']); he = {c['n']: gc[c['n']] / max(c['t1'] - c['t0'], 1e-9) for c in P['cau']}
    shots = [dict(cau=s['cau'], giay=(s['t1'] - s['t0']) * he[s['cau']], ly_do=s.get('ly_do', '')) for s in P['shot']]
    L = kiem_so_shot(gc, shots)
    for x in L: print('LỖI', x)
    kh = []
    for k in dd.get('khoi', []):
        if k.get('nen'): continue
        t = [q['t'] for q in k['nhip']]; kh += [(b - a) * he.get(k['cau'], 1) for a, b in zip(t, t[1:])]
    for x in canh_bao_nhip(kh): print('VỪA', x)
    return len(L)


def main():
    X = nap(); bam0 = hashlib.sha256(LF).hexdigest(); LOI0.update(X['loi']); THO and MAT0.update(X['mat']); _lt_('nap_giu_choi') and LT.nap_giu_choi(globals()); L = soat(X)
    for m, g in CO_MAT.items():
        nd = next(v for v in (HOP_LOI if isinstance(HOP_LOI, list) else HOP_LOI['vai']) if v['ma'] == m)['o']['xuat_hien']['nd']
        if m != VAI_KE and not nd.startswith(g.split(',')[0]): L.append(f'{m}: ô xuat_hien của Hồ sơ đổi')
    for x in L: print('LỖI', x)
    print(f"soát: {len(X['cau'])}/{len(X['loi'])} câu, {sum(len(c['V']) for c in X['cau'].values())} hàng vai, {sum(len(t) for t in X['tay'].values())} nhịp tay viết tay · LỖI {len(L)} · sha lời {bam0[:12]}")
    bat = 0; H = hong()
    for ten, f in H:
        y = copy.deepcopy(X); f(y)
        try: n = len(soat(y)) > len(L)
        except Exception as z: n = False; print('   vỡ', ten, z)
        bat += n
        if not n: print('SÓT đối chứng:', ten)
    print(f'đối chứng: bắt {bat}/{len(H)}')
    if L or bat < len(H): sys.exit(1)
    if '--thu' in sys.argv: return
    g = O / 'tap/nguon'; g.mkdir(parents=True, exist_ok=True)
    if THO and (g / 'phan_vai_day.json').exists() and json.loads((g / 'phan_vai_day.json').read_text(encoding='utf8')).get('che_do') != 'tho':
        print('bản thật của phan_vai_day.json đã có (3.5 phan_vai): --tho không ghi đè, bỏ qua.'); return
    T, dien = lam_nguon(X)
    if THO:   # Task 18b A3: gộp với truyen.json sẵn có, giữ mọi khoá cũ (vd noi)
        try: T = json.loads((g / 'truyen.json').read_text(encoding='utf8')) | T
        except (OSError, ValueError): pass
    if THO: T['che_do'] = 'tho'; dien = '# che_do: tho (khâu 2.1 chia_shot; bản thật 3.5 phan_vai ghi đè)\n' + dien
    (g / 'truyen.json').write_text(json.dumps(T, ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); (g / 'canh.json').write_text(json.dumps(X['canh'], ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); (g / 'dien.txt').write_text(dien, encoding='utf8', newline='\n')
    D.DI = tuple(DI); P = D.doc(g); [print('DOC', x) for x in P['loi']]
    for s in P['shot']:
        if s['t1'] - s['t0'] < .595: print(f"SHOT câu {s['cau']} ngắn {s['t1'] - s['t0']:.2f}")
    for c in P['cau']:
        for v in c['vai']:
            if v['di']:
                q = ((v['A'][0] - v['B'][0]) ** 2 + (v['A'][1] - v['B'][1]) ** 2) ** .5 / sum(b - a for a, b in v['di'])
                if not 1.2 <= q <= 16: print(f"TỐC ĐỘ câu {c['n']} {v['ma']} {q:.1f}")
    dd = day(X, P)
    if THO:
        dd = dict(che_do='tho') | dd
        for k in dd['khoi']:
            for n in k['nhip']: n.update(pha='giu', giu=True, may_chen=True)
    (g / 'phan_vai_day.json').write_text(json.dumps(dd, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    nhip = [k for q in dd['khoi'] for k in q['nhip']]; print(len(dd['khoi']), 'khối,', len(nhip), 'nhịp, máy chen giữ dáng', sum(k['may_chen'] for k in nhip)); THO or the(X, dd)
    if kiem_nhip_shot(P, dd): sys.exit(1)   # SM-136: thiếu dòng S / shot > 3,5 s không 'tĩnh:' là NẶNG (file đã ghi để xem, nhưng cổng không qua)


if __name__ == '__main__': main()
