"""Chỗ dữ liệu của tập cho code chung tools/phim/ (I.1.2.8).
TAP = thư mục tập (dữ liệu: nguon/, tap.json, the/, ...). Lấy theo thứ tự: --tap <thư mục> trên dòng lệnh, biến PHIM_TAP
(shim trong thư mục tập tự đặt), thư mục đang đứng nếu có tap.json. MA = thư mục code chung. GOC = gốc kho."""
import json, os, pathlib, re, sys
MA = pathlib.Path(__file__).resolve().parent
GOC = MA.parents[1]


def _tim():
    a = sys.argv
    if '--tap' in a:
        i = a.index('--tap'); t = a[i + 1]; del a[i:i + 2]; os.environ['PHIM_TAP'] = str(pathlib.Path(t).resolve())
    if os.environ.get('PHIM_TAP'): return pathlib.Path(os.environ['PHIM_TAP']).resolve()
    if (pathlib.Path.cwd() / 'tap.json').exists(): return pathlib.Path.cwd().resolve()
    sys.exit('tools/phim: chưa biết tập nào. Chạy shim trong thư mục tập, hoặc thêm --tap <thư mục tập>, hoặc đứng trong thư mục có tap.json.')


TAP = _tim()
_DL = {}


def du_lieu(khoa=None, mac_dinh=None):
    """Dữ liệu riêng của tập. khoa=None -> cả <TAP>/tap.json. Có khoá: lấy khoá đó trong tap.json; không có thì đọc file
    <TAP>/tap_<khoa>.json (mỗi mô-đun một file, ví dụ tap_kiem_vai.json); không có nữa -> mac_dinh (tập mới không cần file nào)."""
    if 'x' not in _DL:
        f = TAP / 'tap.json'; _DL['x'] = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    if khoa is None: return _DL['x']
    if khoa in _DL['x']: return _DL['x'][khoa]
    f = TAP / f'tap_{khoa}.json'
    return json.loads(f.read_text(encoding='utf8')) if f.exists() else mac_dinh


def luat_tap(ten):
    """Luật riêng của tập cho mô-đun ten (<TAP>/luat_tap_<ten>.py) nếu có, không có -> None. Tập mới không cần file này.
    Chỉ dùng khi luật gắn chặt cốt truyện, không viết được thành bảng dữ liệu."""
    k = 'lt_' + ten
    if k not in _DL:
        f = TAP / f'luat_tap_{ten}.py'; _DL[k] = None
        if f.exists():
            import importlib.util as IU
            sp = IU.spec_from_file_location(f'luat_tap_{ten}', f); m = IU.module_from_spec(sp); sys.modules[f'luat_tap_{ten}'] = m; sp.loader.exec_module(m); _DL[k] = m
    return _DL[k]


def tep_loi():
    """File lời của tập (mỗi dòng 'số|...|...|...|lời', dòng G|... là nhóm). tap.json khoá 'loi'; mặc định nguon/loi.txt."""
    return TAP / du_lieu('loi', 'nguon/loi.txt')


def thu_muc_giong():
    """Thư mục giọng đã ghép (giong.json + cNN.mp3), tính từ gốc kho. tap.json khoá 'giong'; mặc định <TAP>/giong_ghep."""
    g = du_lieu('giong'); return (GOC / g) if g else TAP / 'giong_ghep'


def _so(s):
    s = s.strip(); return int(s) if re.fullmatch(r'-?\d+', s) else float(s)


def mat_bang():
    """Mặt bằng các nơi do AI viết: <TAP>/nguon/mat_bang.txt -> dict(canh={MA: {ten, goc, hop, truc, phia_z, khoi, mark}}, sang={giờ: ánh sáng}).
    Dòng # là chú thích. Định dạng:
      @ MA | tên nơi | hộp x0 x1 z0 z1 | trục (chữ) | phia_z số [| gốc x z]     bắt đầu một nơi
      K TEN | loại | x0 x1 y0 y1 z0 z1 [| màu hex]                               khối của nơi đó (loại nen/cung/vat/xa)
      M ten | x z hx hz                                                          mốc đứng của nơi đó
      S giờ | chữ mô tả ánh sáng của giờ đó (dùng cho thẻ Bối cảnh)
    Không có file -> canh và sang rỗng (tập khai CANH ở tap_phan_vai.json như cái loa)."""
    f = TAP / 'nguon/mat_bang.txt'; canh, sang, c = {}, {}, None
    if not f.exists(): return dict(canh=canh, sang=sang)
    for i, d in enumerate(f.read_text(encoding='utf8').splitlines(), 1):
        if not d.strip() or d[0] == '#': continue
        p = [x.strip() for x in d[2:].split('|')]
        try:
            if d[:2] == '@ ':
                h = p[2].split(); assert h[0] == 'hộp' and len(h) == 5 and p[4].startswith('phia_z ')
                g = p[5].split() if len(p) > 5 else ['gốc', '0', '0']
                c = canh[p[0]] = dict(ten=p[1], goc=[_so(g[1]), _so(g[2])], hop=[_so(x) for x in h[1:]], truc=p[3], phia_z=_so(p[4].split()[1]), khoi=[], mark={})
            elif d[:2] == 'K ':
                b = p[2].split(); assert len(b) == 6; c['khoi'].append([p[0], p[1], *map(_so, b)] + ([p[3]] if len(p) > 3 and p[3] else []))
            elif d[:2] == 'M ':
                m = p[1].split(); assert len(m) == 4; c['mark'][p[0]] = [_so(x) for x in m]
            elif d[:2] == 'S ': sang[p[0]] = p[1]
            else: raise ValueError
        except (AssertionError, ValueError, IndexError, TypeError):
            sys.exit(f'nguon/mat_bang.txt dòng {i} không hiểu: {d[:80]}')
    return dict(canh=canh, sang=sang)
