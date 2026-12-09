"""Một nguồn máy quay của tập: <tập>/layout.json do đạo diễn viết (V4.2 SM-022, 6L). Phát thử, thử vai và storyboard chỉ đọc máy ở đây;
thiếu file thì báo lỗi và dừng, không tự tính máy thay.
    doc(tap)  -> {shot: May}   (shot = số shot trong dope_sheet.json). Thiếu / sai khuôn thì ném LayoutLoi.
    kiem(tap) -> list[str]     lỗi khuôn (khuon.kiem_layout); rỗng là đạt.
    doc_hoac_dung(tap)         như doc nhưng in lỗi và thoát mã 1 (cho dòng lệnh).
Toạ độ là toạ độ thế giới của Bối cảnh (stud), cùng hệ với canh.json; phát thử và thử vai tự trừ gốc cảnh khi vẽ."""
import json, math, os, pathlib, sys
from dataclasses import dataclass
from typing import Optional
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import khuon

TEN = 'layout.json'
THIEU = 'thiếu layout.json (6L)'


class LayoutLoi(Exception):
    pass


@dataclass(frozen=True)
class May:
    shot: int
    cau: int
    p: tuple                       # vị trí máy
    t: tuple                       # điểm ngắm
    fov: float
    co: str
    ly_do: str
    p1: Optional[tuple] = None     # máy chạy (đẩy, kéo): vị trí / điểm ngắm lúc hết shot; None là máy đứng yên
    t1: Optional[tuple] = None
    keys: Optional[tuple] = None   # máy chạy nhiều key (mẫu máy SM-210, dung_may.py): tuple dict(r, p, t, fov); key đầu = p/t, key cuối = p1/t1
    mau_may: Optional[object] = None


def duong_dan(tap):
    """<tập>/layout.json; biến môi trường PHIM_LAYOUT (đường dẫn một file) thay thế khi test cần layout tạm mà không đụng gốc tập."""
    return pathlib.Path(os.environ['PHIM_LAYOUT']) if os.environ.get('PHIM_LAYOUT') else pathlib.Path(tap) / TEN


def doi_chieu_dope(tap, f) -> list:
    """layout.json (file f) so với <tập>/dope_sheet.json: shot thiếu, shot thừa, câu lệch. Không có dope, hoặc dope / layout không đọc được thì bỏ qua (khuôn báo riêng)."""
    d = pathlib.Path(tap) / 'dope_sheet.json'
    if not d.exists(): return []
    try:
        D = {s['shot']: s['cau'] for s in json.loads(d.read_text(encoding='utf8'))['shot']}
        x = json.loads(pathlib.Path(f).read_text(encoding='utf8')); ds = x if isinstance(x, list) else x['shots']
        Ly = {}
        for s in ds:
            if isinstance(s, dict) and 'shot' in s: Ly.setdefault(s['shot'], s.get('cau'))
        ks = sorted(set(D) | set(Ly), key=str)
    except (OSError, ValueError, KeyError, TypeError): return []
    L = [f'layout.json thiếu shot {n} (dope_sheet.json có, câu {D[n]})' for n in ks if n in D and n not in Ly]
    L += [f'layout.json thừa shot {n} (dope_sheet.json không có shot này)' for n in ks if n in Ly and n not in D]
    L += [f'layout.json shot {n}: cau {Ly[n]} lệch dope_sheet.json (câu {D[n]})' for n in ks if n in D and n in Ly and Ly[n] != D[n]]
    return L


SUA = 'layout_sua'   # HD-079: <tập>/layout_sua/<shot>.json = phần ghi đè của MỘT shot (ví dụ {"may": {"p": [...], "t": [...]}, "fov": 30}); viết lại layout.json không làm mất sửa


def _tron(a, b):
    """gộp sâu b vào a (dict); giá trị khác dict (danh sách, số, chữ) thì b thay hẳn."""
    ra = dict(a)
    for k, v in b.items(): ra[k] = _tron(ra[k], v) if isinstance(v, dict) and isinstance(ra.get(k), dict) else v
    return ra


def doc_sua(tap) -> dict:
    """{shot: dict ghi đè} từ <tập>/layout_sua/<shot>.json; file hỏng bị bỏ qua (khuôn báo ở kiem_sua)."""
    ra = {}; d = pathlib.Path(tap) / SUA
    if not d.is_dir(): return ra
    for f in sorted(d.glob('*.json')):
        try:
            x = json.loads(f.read_text(encoding='utf8'))
            if isinstance(x, dict) and f.stem.isdigit(): ra[int(f.stem)] = x
        except (OSError, ValueError): pass
    return ra


def kiem_sua(tap) -> list:
    """lỗi của thư mục layout_sua: tên file không phải số shot, JSON hỏng, không phải đối tượng, khoá cấm (shot, cau)."""
    L = []; d = pathlib.Path(tap) / SUA
    if not d.is_dir(): return L
    for f in sorted(d.glob('*.json')):
        if not f.stem.isdigit(): L.append(f'{SUA}/{f.name}: tên file phải là số shot'); continue
        try: x = json.loads(f.read_text(encoding='utf8'))
        except (OSError, ValueError) as e: L.append(f'{SUA}/{f.name}: JSON hỏng ({e})'); continue
        if not isinstance(x, dict): L.append(f'{SUA}/{f.name}: phải là đối tượng JSON'); continue
        L += [f'{SUA}/{f.name}: không được ghi đè khoá {k}' for k in ('shot', 'cau') if k in x]
    return L


def tron_sua(tap, ds) -> list:
    """danh sách shot của layout.json + ghi đè layout_sua; không có thư mục sua thì trả đúng ds."""
    sua = doc_sua(tap)
    if not sua: return ds
    return [_tron(s, sua[s['shot']]) if isinstance(s, dict) and s.get('shot') in sua else s for s in ds]


def mat_pan(tap, ds=None) -> dict:
    """shot mà layout.json có máy chạy (keys / p1) nhưng layout_sua làm máy đứng yên (bỏ keys và p1, hoặc mau_may "tự do").
    Lần chạy 06/12: agent sửa M11 bằng cách bỏ pan -> luật máy sạch nhưng người chạy ra khỏi khung (Sonnet thấy shot 73 trống). -> {shot: vận kính cũ}."""
    if ds is None:
        f = pathlib.Path(tap) / 'layout.json'
        try: L = json.loads(f.read_text(encoding='utf8'))
        except (OSError, ValueError): return {}
        ds = L['shots'] if isinstance(L, dict) else L
    sua = doc_sua(tap); ra = {}
    for s in ds:
        if not isinstance(s, dict) or s.get('shot') not in sua: continue
        m0 = s.get('may') or {}
        if not (m0.get('keys') or m0.get('p1')): continue
        x = _tron(s, sua[s['shot']]); m1 = x.get('may') or {}
        if not (m1.get('keys') or m1.get('p1')) or x.get('mau_may') in ('tự do', 'tu do'):
            mm = s.get('mau_may'); ra[s['shot']] = (mm.get('van_kinh') if isinstance(mm, dict) else mm) or 'máy chạy'
    return ra


def ghi_sua(tap, shot, du_lieu: dict, xoa=False):
    """ghi (gộp sâu) phần ghi đè của một shot vào layout_sua/<shot>.json; giai_may / sua_mat_may / thang.py ghi ở đây thay vì sửa hằng số."""
    d = pathlib.Path(tap) / SUA; d.mkdir(exist_ok=True); f = d / f'{int(shot)}.json'
    cu = {} if xoa or not f.exists() else json.loads(f.read_text(encoding='utf8'))
    f.write_text(json.dumps(_tron(cu, du_lieu), ensure_ascii=False, indent=1), encoding='utf8', newline=chr(10))
    return f


def ap_sua(tap, ghi=True) -> int:
    """gộp layout_sua vào layout.json (file mà phát thử, chup_3d, bo_cuc đọc thẳng) để mọi nơi đọc cùng một số. -> số shot đổi."""
    f = duong_dan(tap); d = json.loads(f.read_text(encoding='utf8')); ds = d if isinstance(d, list) else d['shots']; moi = tron_sua(tap, ds)
    doi = sum(a != b for a, b in zip(ds, moi))
    if doi and ghi:
        if isinstance(d, list): d = moi
        else: d['shots'] = moi
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8', newline=chr(10))
    return doi


def kiem(tap, duong=None) -> list:
    """lỗi khuôn + lệch so với dope của tập. duong: file layout khác (mặc định duong_dan(tap))."""
    f = pathlib.Path(duong) if duong else duong_dan(tap)
    L = khuon.kiem_layout(f)
    return L + (doi_chieu_dope(tap, f) if f.exists() else []) + (kiem_sua(tap) if not duong and not os.environ.get('PHIM_LAYOUT') else [])


def doc(tap) -> dict:
    f = duong_dan(tap)
    if not f.exists(): raise LayoutLoi(f'{THIEU}: {f}. Đạo diễn viết máy từng shot (SM-022); công cụ không tự tính máy.')
    L = kiem(tap)
    if L: raise LayoutLoi(f'layout.json sai khuôn (6L), {len(L)} lỗi:\n  ' + '\n  '.join(L[:12]) + (f'\n  … còn {len(L) - 12} lỗi' if len(L) > 12 else ''))
    try:
        d = json.loads(f.read_text(encoding='utf8')); ds = d if isinstance(d, list) else d['shots']; ra = {}
        if not os.environ.get('PHIM_LAYOUT'): ds = tron_sua(tap, ds)   # HD-079: layout_sua/<shot>.json ghi đè theo shot
        v = lambda x: tuple(float(a) for a in x) if x is not None else None
        for s in ds:
            m = s['may']
            ra[s['shot']] = May(shot=s['shot'], cau=s['cau'], p=v(m['p']), t=v(m['t']), fov=float(s['fov']), co=s['co'], ly_do=s['ly_do'], p1=v(m.get('p1')), t1=v(m.get('t1')),
                                keys=tuple(dict(r=float(k['r']), p=v(k['p']), t=v(k['t']), fov=float(k['fov'])) for k in m['keys']) if m.get('keys') else None, mau_may=s.get('mau_may'))
    except (ValueError, TypeError, KeyError) as e: raise LayoutLoi(f'layout.json không đọc được số liệu máy (6L): {e}') from e
    return ra


def _keys_hop(keys, p, t, p1, t1, e=1e-2):
    """keys còn khớp máy hiện tại (key đầu = p/t, key cuối = p1/t1)? Công cụ sửa máy dời p/p1 mà không sửa keys thì keys cũ bỏ qua."""
    g = lambda a, b: a is not None and b is not None and all(abs(float(x) - float(y)) <= e for x, y in zip(a, b))
    return bool(keys) and g(keys[0]['p'], p) and g(keys[0]['t'], t) and g(keys[-1]['p'], p1) and g(keys[-1]['t'], t1)


def tu_the(m: May, r):
    """(p, t, fov) của máy m ở mốc r (0..1): theo keys nếu có (mẫu máy), không thì nội suy thẳng p→p1, t→t1, fov giữ."""
    if _keys_hop(m.keys, m.p, m.t, m.p1, m.t1):
        import mau_may as MM; return MM.noi_suy(m.keys, r)
    p1, t1 = m.p1 or m.p, m.t1 or m.t
    return tuple(a + (b - a) * r for a, b in zip(m.p, p1)), tuple(a + (b - a) * r for a, b in zip(m.t, t1)), m.fov


def may_tai(k, r):
    """tư thế máy ở mốc r (0..1) của shot k: dict x y z tx ty tz (+ fov khi máy nhiều key). Máy đứng yên (không có k['may_p1'] / k['may_t1']) thì giữ p, t;
    có k['may_keys'] khớp p/p1 (mẫu máy) thì theo keys; không thì nội suy tuyến tính p→p1, t→t1."""
    ra = {a: k[a] for a in ('x', 'y', 'z', 'tx', 'ty', 'tz')}; p1, t1 = k.get('may_p1'), k.get('may_t1')
    ks = k.get('may_keys')
    if ks and _keys_hop(ks, (k['x'], k['y'], k['z']), (k['tx'], k['ty'], k['tz']), p1, t1):
        import mau_may as MM; p, t, fov = MM.noi_suy(ks, r)
        ra.update(zip(('x', 'y', 'z', 'tx', 'ty', 'tz'), p + t)); ra['fov'] = fov; return ra
    if p1 is not None and t1 is not None:
        for a, b in zip(('x', 'y', 'z'), p1): ra[a] = k[a] + (b - k[a]) * r
        for a, b in zip(('tx', 'ty', 'tz'), t1): ra[a] = k[a] + (b - k[a]) * r
    return ra


def doc_hoac_dung(tap) -> dict:
    try: return doc(tap)
    except LayoutLoi as e: sys.exit(str(e))


def theo_cau(may: dict) -> dict:
    """{cau: [May theo số shot]}."""
    ra = {}
    for s in sorted(may): ra.setdefault(may[s].cau, []).append(may[s])
    return ra


CHEAT_TOI_DA = 1.0      # SM-025: dời người tối đa 1,0 stud
CHEAT_DUNG_SAI = 0.02   # layout.json làm tròn 2 chữ số (0,71 x √2 = 1,004), nên cho dư 0,02 stud


def kiem_cheat(v):
    """(hop_le, do_lon) của một cheat [dx,dy,dz]: hợp lệ khi độ lớn ≤ CHEAT_TOI_DA + CHEAT_DUNG_SAI. Storyboard và phát thử cùng gọi (một nguồn hình)."""
    do_lon = math.hypot(*[float(a) for a in v]); return do_lon <= CHEAT_TOI_DA + CHEAT_DUNG_SAI, do_lon


def cheat_an(tap) -> dict:
    """{shot: (cheat {mã vai: [dx,dy,dz]}, an [tên khối])} từ layout.json đã gộp layout_sua (May không giữ hai trường này).
    MỘT nguồn hình: storyboard và phát thử (4.2 trở đi) cùng đọc ở đây. Không có file hoặc không đọc được thì rỗng."""
    ra = {}
    try:
        x = json.loads(duong_dan(tap).read_text(encoding='utf8')); ds = x if isinstance(x, list) else x['shots']; ds = tron_sua(tap, ds)   # HD-079: gộp layout_sua
        for s in ds:
            if isinstance(s, dict) and 'shot' in s and (s.get('cheat') or s.get('an')): ra[s['shot']] = (s.get('cheat') or {}, s.get('an') or [])
    except (OSError, ValueError, KeyError, TypeError): pass
    return ra


THO = 'phân vai còn thô, chạy 3.5 (phan_vai.py đủ ghi đè bản thô) trước khâu này'


def chan_tho(tap) -> list:
    """D6/D7: phân vai của tập còn che_do 'tho' (bản khâu 2.1) thì khâu sau khoá không được đọc. -> [thông báo] hoặc []."""
    import proxy as PX
    return [THO] if PX.dang_che_do_tho(tap) else []


def thoat_neu_tho(tap):
    """cho dòng lệnh của khâu sau khoá: in thông báo và thoát 2 khi phân vai còn thô."""
    L = chan_tho(tap)
    if L: print('CHƯA ĐỦ: ' + L[0]); sys.exit(2)


def chan_sau_khoa(tap, ds_tep=()) -> list:
    """lỗi chặn của khâu sau khoá: phân vai thô, hoặc còn đọc file nằm dưới <tập>/proxy/ (con_doc_proxy)."""
    import proxy as PX
    return chan_tho(tap) + [f'còn đọc đầu vào proxy: {f} (khâu sau khoá phải đọc file thật)' for f in PX.con_doc_proxy(tap, ds_tep)]


def kiem_khoa(tap) -> list:
    """shot / câu của tập khác khoa/nhip.json (khoá nhịp: {"shot": [[cau, i, co, chu, goc], ...]}, cùng khuôn proxy.dong_shot).
    Chưa có file khoá -> [] (khoá do Task 14 viết). Lệch là NẶNG: đã khoá thì không đổi shot/câu nếu không mở khoá."""
    import proxy as PX
    f = pathlib.Path(tap) / 'khoa/nhip.json'
    if not f.exists(): return []
    try: K = [tuple(x) for x in json.loads(f.read_text(encoding='utf8'))['shot']]
    except (OSError, ValueError, KeyError, TypeError) as e: return [f'khoa/nhip.json không đọc được: {e}']
    H = [tuple(x) for x in PX.dong_shot(tap)]
    key = lambda x: (x[0], x[1])
    kk, hh = {key(x): x for x in K}, {key(x): x for x in H}
    L = [f'khoá có câu {k[0]} shot {k[1]} mà tập không còn (thiếu)' for k in sorted(kk) if k not in hh]
    L += [f'tập có câu {k[0]} shot {k[1]} ngoài khoá (thừa)' for k in sorted(hh) if k not in kk]
    L += [f'câu {k[0]} shot {k[1]} đổi so với khoá: {kk[k][2:]} -> {hh[k][2:]}' for k in sorted(kk) if k in hh and tuple(kk[k]) != tuple(hh[k])]
    return L


def lech_sb(tap) -> list:
    """cỡ cảnh trong layout.json khác cỡ storyboard (dòng shot của chia_shot, proxy.dong_shot; số shot = thứ tự 1.. như dope). Mức VỪA, không chặn.
    Không có layout.json hoặc không đọc được thì []."""
    import proxy as PX
    try:
        x = json.loads(duong_dan(tap).read_text(encoding='utf8')); ds = x if isinstance(x, list) else x['shots']
        S = {i + 1: str(s[2]).strip() for i, s in enumerate(PX.dong_shot(tap))}
    except (OSError, ValueError, KeyError, TypeError, SystemExit): return []
    return [f'VỪA shot {s["shot"]}: layout cỡ {s["co"]} khác storyboard cỡ {S[s["shot"]]}' for s in ds
            if isinstance(s, dict) and s.get('shot') in S and str(s.get('co', '')).strip() != S[s['shot']]]


if __name__ == '__main__':
    from tap import TAP
    if '--ap-sua' in sys.argv: print(f'layout_sua: gộp vào layout.json, {ap_sua(TAP)} shot đổi'); sys.exit(0)
    L = kiem(TAP)
    print(f'{duong_dan(TAP)}: ' + ('ĐÚNG KHUÔN' if not L else f'{len(L)} lỗi')); [print('  ' + x) for x in L]
    sys.exit(1 if L else 0)
