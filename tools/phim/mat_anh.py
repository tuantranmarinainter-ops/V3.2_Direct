"""Ghép ảnh mặt tĩnh từ nguồn Tuan Emotion Face (chỉ đọc). cam_xuc.py gọi."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, du_lieu   # code chung: dữ liệu ở thư mục tập TAP
import base64, functools, io, json, pathlib, re
from PIL import Image
N = _GOC / 'quy_trinh_v42/du_lieu_mat/tuan-emotion'
D = json.loads((N / 'data.json').read_text(encoding='utf8'))
_GHEP = dict(tre_em=['tre-em'], hoc_sinh=['nguoi-tre'], chuan=['nguoi-tre', 'trung-nien'], nguoi_gia=['cao-tuoi'])   # dáng -> nhóm mặt (giống ho_so.py)


def _vai():
    """Vai -> các nhóm tuổi mặt, đọc từ nguon/ho_so.json của tập (ô Tuổi ghi 'nhóm mặt X', theo thứ tự dáng). Chưa có ho_so.json thì rỗng."""
    f = TAP / 'nguon/ho_so.json'
    if not f.exists(): return {}
    r = {}
    for v in json.loads(f.read_text(encoding='utf8')):
        v = v if isinstance(v, dict) else {}
        nhom = re.findall(r'tre-em|nguoi-tre|trung-nien|cao-tuoi', v.get('o', {}).get('tuoi', {}).get('nd', '')); ds = []
        for d in v.get('dang', []):
            ds += [x for x in dict.fromkeys(nhom) if x in _GHEP.get(d, []) and x not in ds]
        r[v['ma']] = ds + [x for x in dict.fromkeys(nhom) if x not in ds] or ['trung-nien']
    return r


VAI = _vai()
_TT = du_lieu('mat_anh', {}).get('THU_TU', [])   # tap_mat_anh.json khoá THU_TU: thứ tự vai khác thứ tự trong Hồ sơ (thứ tự này ảnh hưởng thứ tự ra file)
VAI = {m: VAI[m] for m in _TT if m in VAI} | VAI
TUOI = {'tre-em': 'trẻ em', 'nguoi-tre': 'người trẻ', 'trung-nien': 'trung niên', 'cao-tuoi': 'cao tuổi'}


@functools.cache
def trang(t, p): return Image.open(N / f'atlas/{t}-{p}.webp').convert('RGBA')


@functools.cache
def mat(t, ma):
    """Ảnh nền da vàng R6 112 px. Thiếu lớp hoặc lớp trống thì nổ, không trả ảnh giả."""
    a = D['ages'][t]; nen = Image.new('RGBA', (256, 256), '#f5cd30')
    for lop in ('fx', 'brow', 'eyes', 'mouth'):
        if lop not in a['expressions'][ma]: continue
        pg, x, y, w, h, px, py = a['rects'][f'{ma}-{lop}']
        o = trang(t, pg).crop((x, y, x + w, y + h))
        assert o.getchannel('A').getextrema()[1] > 100, (t, ma, lop, 'lớp trống')
        nen.alpha_composite(o, (px, py))
    assert set(a['expressions'][ma]) <= {'fx', 'brow', 'eyes', 'mouth'}, (t, ma, 'lớp lạ')
    return nen.convert('RGB').resize((112, 112), Image.LANCZOS)


def css(ds):
    r = ''
    for t, ma in sorted(ds):
        b = io.BytesIO(); mat(t, ma).save(b, 'WEBP', quality=82)
        r += f'.m-{t}-{ma}{{background-image:url(data:image/webp;base64,{base64.b64encode(b.getvalue()).decode()})}}'
    return r
