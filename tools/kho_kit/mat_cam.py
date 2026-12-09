"""Đọc bảng mã mặt cấm dùng chung (tools/kho_kit/mat_cam.json). Dùng bởi kiem_b5, kiem_b1, kiem_kich_ban.

  ma_cam_cua(nhom)  -> set mã cấm của nhóm tuổi (mọi tuổi + riêng nhóm); nhóm lạ/None -> nhóm mặc định (nguoi-tre)
  nhom_cua(dict)    -> nhóm tuổi của một vai (khoá nhom_tuoi / tuoi), không biết -> None
  tim(chuoi, cam)   -> các mã cấm có trong chuỗi, kể cả dạng tiền tố/hậu tố (TFE_47, 47·2, 47-x); không bắt số thập phân
"""
import json, pathlib, re, unicodedata

FILE = pathlib.Path(__file__).with_name('mat_cam.json')
ROOT = pathlib.Path(__file__).resolve().parents[2]
_cache = {}


def doc(f=None):
    f = pathlib.Path(f) if f else FILE
    if f not in _cache:
        with open(f, encoding='utf-8') as fh:
            _cache[f] = json.load(fh)
    return _cache[f]


def _bo_dau(s):
    s = unicodedata.normalize('NFD', str(s).lower()).replace('đ', 'd')
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn')


def chuan_nhom(s, du_lieu=None):
    """'Người trẻ' / 'nguoi_tre' -> 'nguoi-tre' nếu là nhóm tuổi đã biết, ngược lại None."""
    if s is None:
        return None
    d = du_lieu or doc()
    k = re.sub(r'[\s_]+', '-', _bo_dau(s).strip())
    return k if k in d['nhom_tuoi'] else None


def nhom_cua(vai, du_lieu=None):
    for k in ('nhom_tuoi', 'tuoi'):
        if isinstance(vai, dict) and vai.get(k):
            return chuan_nhom(vai[k], du_lieu)
    return None


def chuan_dang(s, du_lieu=None):
    """'Học sinh' / 'hoc-sinh' -> 'hoc_sinh' nếu là dáng trong bảng dang_tuoi, ngược lại None."""
    k = re.sub(r'[\s\-]+', '_', _bo_dau(s).strip()) if s else None
    return k if k in (du_lieu or doc())['dang_tuoi'] else None


def kiem_dang(dang, tuoi, du_lieu=None):
    """N7: (nhóm tuổi dùng, lỗi). tuoi trống -> nhóm mặc định của dáng. Sai ghép/dáng lạ/tuổi lạ -> có lỗi."""
    d = du_lieu or doc()
    g = chuan_dang(dang, d)
    if g is None:
        return None, f'dáng "{dang}" không có trong bảng ghép (nhận: {", ".join(d["dang_tuoi"])})'
    duoc = d['dang_tuoi'][g]
    if not tuoi:
        return duoc[0], None
    n = chuan_nhom(tuoi, d)
    if n not in duoc:
        return n, f'dáng {g} không ghép với tuổi mặt "{tuoi}" (chỉ nhận: {", ".join(duoc)})'
    return n, None


def _khoa_vai(s):
    return re.sub(r'[^a-z0-9]', '', _bo_dau(s))


class DanVai:
    """Dàn vai khai ở b1/the.json khoá dien_vien: {vai: {dang, nhom_tuoi}}. Tập không khai -> khai=False (không hồi tố)."""
    def __init__(self, the, du_lieu=None):
        dv = the.get('dien_vien') if isinstance(the, dict) else None
        self.khai, self.loi, self.nhom = dv is not None, [], {}
        if not self.khai:
            return
        if not isinstance(dv, dict):
            self.loi.append('the.json dien_vien phải là {vai: {dang, nhom_tuoi}}')
            return
        for vai, o in dv.items():
            n, e = (kiem_dang(o.get('dang'), o.get('nhom_tuoi'), du_lieu) if isinstance(o, dict)
                    else (None, 'phải khai {dang, nhom_tuoi}'))
            self.nhom[_khoa_vai(vai)] = n
            if e:
                self.loi.append(f'{vai}: {e}')

    def cua(self, ten_vai, o=None, du_lieu=None):
        """(nhóm tuổi, lỗi) của một vai ở một dòng (o = dict dòng đó, có thể ghi đè dang/nhom_tuoi)."""
        o = o if isinstance(o, dict) else {}
        tu_o = nhom_cua(o, du_lieu)
        if o.get('dang'):
            n, e = kiem_dang(o['dang'], o.get('nhom_tuoi'), du_lieu)
            return n, e and f'{ten_vai}: {e}'
        if not self.khai:
            return tu_o, None
        k = _khoa_vai(ten_vai)
        if k not in self.nhom:
            return tu_o, f'{ten_vai}: chưa khai dáng trong the.json dien_vien'
        if tu_o and self.nhom[k] and tu_o != self.nhom[k]:
            return tu_o, f'{ten_vai}: dòng ghi tuổi {tu_o} khác dàn vai ({self.nhom[k]})'
        return self.nhom[k] or tu_o, None


def ma_chi_can(o, du_lieu=None):
    """Các mã trong ô chỉ được dùng ở cận cảnh (N1)."""
    ds = {str(int(x)) for x in (du_lieu or doc()).get('chi_can_canh', [])}
    return [m for m in ma_so_tu_o(o) if m in ds]


def ma_cam_cua(nhom=None, du_lieu=None):
    d = du_lieu or doc()
    n = chuan_nhom(nhom, d) or d['nhom_mac_dinh']
    return set(d['moi_tuoi']) | set(d['theo_nhom'].get(n, []))


def tim(chuoi, ma_cam):
    if not ma_cam:
        return []
    mau = r'(?<![0-9·])(?<![0-9]\.)(' + '|'.join(re.escape(m) for m in sorted(ma_cam, key=lambda x: -len(x))) + r')(?![0-9])(?!\.[0-9])'
    return sorted(set(re.findall(mau, str(chuoi))))


def bo_chinh_thuc():
    """{mã: {ten, bo}} của bộ mặt chính thức Tuan Emotion Face (105 mã), đọc tools/mat_dong/tfe_chung/ten_mat.json."""
    return doc(ROOT / 'tools/mat_dong/tfe_chung/ten_mat.json')['ma']


# ---------- bảng RenderOK (tools/mat_dong/kiem_hien/render_ok.json, do agent mat_dong ghi; ở đây CHỈ ĐỌC) ----------
RENDER_OK_MAC_DINH = ROOT / 'tools/mat_dong/kiem_hien/render_ok.json'


def chuan_ma(x):
    """'47' / '07' / 7 / 'TFE_47' / '47·2' -> '47' / '7' / '7' / '47' / '47'; không có số thì None."""
    m = re.fullmatch(r'[A-Za-z_\- ]*?(\d{1,3})(?:[·.\-_ ].*)?', str(x).strip())
    return str(int(m.group(1))) if m else None


def doc_render_ok(duong=None):
    """None nếu không có file mặc định (dùng mat_cam.json như cũ). Có file: {nhom: {ma_chuan: ok(bool)}}.
    File hỏng JSON / sai cấu trúc / đường dẫn truyền vào không tồn tại -> ValueError (người gọi báo LỖI rõ)."""
    f = pathlib.Path(duong) if duong else RENDER_OK_MAC_DINH
    if not f.exists():
        if duong:
            raise ValueError(f'render_ok: không có file {f}')
        return None
    try:
        d = json.load(open(f, encoding='utf-8'))
    except (ValueError, OSError) as e:
        raise ValueError(f'render_ok {f.name} hỏng: {e}')
    if not isinstance(d, dict) or not all(isinstance(v, dict) for v in d.values()):
        raise ValueError(f'render_ok {f.name} sai cấu trúc (phải là {{tuoi:{{ma:{{...ok}}}}}})')
    ra = {}
    for tuoi, bang in d.items():
        t = chuan_nhom(tuoi) or tuoi
        ra[t] = {}
        for ma, r in bang.items():
            c = chuan_ma(ma)
            if c is None or not isinstance(r, dict):
                raise ValueError(f'render_ok {f.name}: mục "{tuoi}/{ma}" sai dạng')
            ra[t][c] = r.get('ok') is True
    return ra


def ma_so_tu_o(o):
    """Các mã số trong một ô mặt ('10·2→nghi_ngo·1' -> ['10']); tên chữ không phải mã số bị bỏ qua."""
    ra = []
    for p in re.split(r'→|,|/|;', str(o)):
        c = chuan_ma(p.split('·')[0]) if re.search(r'\d', p) else None
        if c is not None:
            ra.append(c)
    return ra


def kiem_o(o, nhom=None, render_ok=None, du_lieu=None):
    """Lỗi của một ô/giá trị mặt: [(loai, thong_bao)], loai = 'cam' | 'chua_kiem_hien'.
    render_ok = kết quả doc_render_ok (None = không kiểm hiện). Mã 64/69/74 luôn cấm."""
    d = du_lieu or doc()
    n = chuan_nhom(nhom, d) or d['nhom_mac_dinh']
    cam = ma_cam_cua(n, d)
    cam_so = {str(int(c)) for c in cam}
    loi, da = [], set()
    for m in tim(o, cam) + [c for c in ma_so_tu_o(o) if c in cam_so]:
        k = str(int(m))
        if k not in da:
            da.add(k)
            loi.append(('cam', f'mặt {m} bị CẤM (nhóm {n})'))
    if render_ok is not None:
        for m in ma_so_tu_o(o):
            if m in cam_so:
                continue
            ok = render_ok.get(n, {}).get(m)
            if ok is None:
                loi.append(('chua_kiem_hien', f'mặt {m} chưa kiểm hiện (không có trong render_ok nhóm {n})'))
            elif not ok:
                loi.append(('chua_kiem_hien', f'mặt {m} kiểm hiện KHÔNG đạt (ok=false, nhóm {n})'))
    return loi
