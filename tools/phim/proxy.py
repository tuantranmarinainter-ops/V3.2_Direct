"""Chế độ proxy trước khoá nhịp (D1, D4 của kế hoạch 29 bước): để máy dáng thu_vai, storyboard... import được khi dải 2/3 thật chưa có.
nguon(tap, ten): file thật nếu có; không thì <tập>/proxy/<file> (sinh nếu thiếu). Không bao giờ ghi đè file thật.
dang_proxy(tap): chưa có khoa/nhip.json, hoặc env PHIM_PROXY=1."""
import os, pathlib, shutil

GOC = pathlib.Path(__file__).resolve().parents[2]
# ten -> (đường dẫn thật trong tập, tên file proxy, hàm sinh nội dung vào đích)
_TEP = {
    'dong_tac_ghep': ('nguon/_dong_tac_ghep.luau', '_dong_tac_ghep.luau', lambda d: shutil.copyfile(GOC / 'tools/kho_kit/DongTac.luau', d)),
    'vat_lieu': ('dao_cu/vat_lieu.json', 'vat_lieu.json', lambda d: d.write_text('{}\n', encoding='utf8')),   # rỗng -> VL_MAC_DINH
    'dao_cu_3d': ('nguon/dao_cu_3d.js', 'dao_cu_3d.js', lambda d: shutil.copyfile(GOC / 'tools/phim/dao_cu_3d.js', d)),
}


def dang_proxy(tap):
    return os.environ.get('PHIM_PROXY') == '1' or not (pathlib.Path(tap) / 'khoa/nhip.json').exists()


def nguon(tap, ten):
    tap = pathlib.Path(tap)
    that, tep, sinh = _TEP[ten]
    if (tap / that).exists(): return tap / that
    d = tap / 'proxy' / tep
    if not d.exists():
        d.parent.mkdir(parents=True, exist_ok=True); sinh(d)
    return d


def tao(tap):
    return [nguon(tap, t) for t in _TEP]


def con_doc_proxy(tap, ds_tep):
    """Các đường dẫn trong ds_tep nằm dưới <tập>/proxy/ (khâu sau khoá phải thoát 2 khi còn)."""
    p = (pathlib.Path(tap) / 'proxy').resolve(); ra = []
    for f in ds_tep:
        try: pathlib.Path(f).resolve().relative_to(p); ra.append(str(f))
        except ValueError: pass
    return ra


def dang_che_do_tho(tap):
    """phan_vai_day.json của tập mang "che_do": "tho" (bản thô khâu 2.1; khâu sau khoá phải thoát 2)."""
    import json
    f = pathlib.Path(tap) / 'tap/nguon/phan_vai_day.json'
    try: return json.loads(f.read_text(encoding='utf8')).get('che_do') == 'tho'
    except (OSError, ValueError): return False


def dong_shot(tap):
    """Dòng shot của tập theo tap/nguon/dien.txt: [(cau, i, co, chu, goc)], i = chỉ số từ neo. Dùng chung cho khoá nhịp (thô và thật phải bằng nhau)."""
    import sys
    sys.path[:0] = [str(GOC / 'quy_trinh_v42/skill/may')]
    try: import doc as D
    finally: sys.path.pop(0)
    P = D.doc(pathlib.Path(tap) / 'tap/nguon')
    return [(c['n'], s['i'], s['co'], s['chu'], s['goc']) for c in P['cau'] for s in c['shot']]


def may_nhap(tap, argv=(), env=None):
    """storyboard dùng máy nháp (may_nhap.py) khi: --nhap / PHIM_MAY_NHAP, hoặc đang trước khoá nhịp (dang_proxy) mà chưa có layout.json (layout chỉ có SAU khoá, D5).
    Đã khoá nhịp, hoặc đã có layout.json: dùng layout.json như trước."""
    env = os.environ if env is None else env
    return bool('--nhap' in argv or env.get('PHIM_MAY_NHAP') or (dang_proxy(tap) and not (pathlib.Path(tap) / 'layout.json').exists()))
