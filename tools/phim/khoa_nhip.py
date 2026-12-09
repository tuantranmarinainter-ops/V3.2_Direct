"""Khoá nhịp = khâu 2.4 duyet_nhip (kế hoạch sắp lại khâu 29 bước, Task 14).
python -I -X utf8 -B khoa_nhip.py khoa --tap <tập> --doan <D1> --nguoi nguoi_dung|cham-ab [--phieu <file>]
python -I -X utf8 -B khoa_nhip.py kiem --tap <tập>      (thoát 0 = khớp khoá, 2 = thiếu/lệch)
(khoa từ chối, thoát 2, khi kiem/animatic/cong.json không có hoặc chưa ĐẠT)
python -I -X utf8 -B khoa_nhip.py mo   --tap <tập> --ly-do "<vì sao>"   (mở lại khoá: về chia_shot, ghi sổ, tính 1 vòng CB)

khoa/nhip.json = {shot: [[cau, i, co, chu, goc]...] (cùng khuôn proxy.dong_shot, layout.kiem_khoa đọc), doan, nguoi, phieu, bam: {...}}.
bam = dong_shot, gio_shot (animatic/gio_shot.json), giong (giong.json), sb_anh (ảnh sb_anh/shot_NNN.png của các shot trong đoạn theo gio_shot, không cả thư mục). KHÔNG băm phân vai dày
(phan_vai_day, phan_vai_tay, dong_tac...): dải 3 làm xong không làm lệch khoá. Đoạn đầu: nguoi_dung + phiếu (lưới ảnh storyboard đã duyệt) bắt buộc;
các đoạn sau: cham-ab. Khoá có thì proxy.dang_proxy tắt; mo di dời khoá cũ sang khoa/nhip_cu_<n>.json nên proxy bật lại."""
import argparse, hashlib, json, os, pathlib, re, sys, time
PH = pathlib.Path(__file__).resolve().parent; GOC = PH.parents[1]
sys.path[:0] = [str(PH), str(GOC / 'tools/tap_phim')]
import proxy as PX

KHAU = 'duyet_nhip'


def _tat(x): print('TRƯỢT: ' + x); raise SystemExit(2)


def _h(*b):
    h = hashlib.sha256()
    for x in b: h.update(x if isinstance(x, bytes) else str(x).encode('utf8'))
    return h.hexdigest()[:16]


def _giong(tap):
    f = tap / 'tap.json'; x = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    g = x.get('giong'); return (GOC / g if g else tap / 'giong_ghep') / 'giong.json'


def _file(f): return _h(f.read_bytes()) if f.exists() else 'THIEU'


def _anh_doan(tap):
    """ảnh sb_anh của các shot TRONG ĐOẠN (theo animatic/gio_shot.json), không cả thư mục. Shot thuộc đoạn mà thiếu ảnh -> THIEU.
    gio_shot.json không đọc được hoặc không liệt kê shot nào thì lùi về mọi shot_*.png (khoá cũ)."""
    d = tap / 'sb_anh'
    if not d.exists(): return None
    try: ids = sorted({int(s['shot']) for s in json.loads((tap / 'animatic/gio_shot.json').read_text(encoding='utf8'))['shot']})
    except (OSError, ValueError, KeyError, TypeError): ids = []
    if not ids: return sorted(d.glob('shot_*.png')) or None
    ds = [d / f'shot_{i:03d}.png' for i in ids]
    return None if not all(f.exists() for f in ds) else ds


def bam(tap):
    tap = pathlib.Path(tap)
    anh = _anh_doan(tap)
    return dict(dong_shot=_h(json.dumps([list(x) for x in PX.dong_shot(tap)], ensure_ascii=False)),
                gio_shot=_file(tap / 'animatic/gio_shot.json'), giong=_file(_giong(tap)),
                sb_anh=_h(*[f'{f.name}:{_h(f.read_bytes())};' for f in anh]) if anh else 'THIEU')


def _dau(doan):
    m = re.search(r'\d+', str(doan)); return bool(m) and int(m.group()) == 1


def _cong_dat(tap):
    """cổng CB animatic (kiem/animatic/cong.json, do animatic.py ghi) phải ĐẠT mới được khoá (hội đồng ép nhịp 07/12): thiếu/chưa ĐẠT -> TRƯỢT, thoát 2."""
    f = tap / 'kiem/animatic/cong.json'
    if not f.exists(): _tat('chưa có kiem/animatic/cong.json: chạy animatic.py (cổng CB) trước khi khoá nhịp')
    try: c = json.loads(f.read_text(encoding='utf8'))
    except (OSError, ValueError) as e: _tat(f'kiem/animatic/cong.json không đọc được: {e}')
    if c.get('ket') != 'ĐẠT': _tat('cổng CB animatic chưa ĐẠT (' + str(c.get('ket')) + '): ' + '; '.join(map(str, c.get('ly_do') or [])) + ' — sửa ở chia_shot rồi chạy lại animatic.py')


def khoa(tap, doan, nguoi, phieu=None):
    tap = pathlib.Path(tap)
    if _dau(doan):
        if nguoi != 'nguoi_dung': _tat('đoạn đầu phải do nguoi_dung khoá (xem lưới ảnh storyboard), không phải ' + str(nguoi))
        if not phieu or not pathlib.Path(phieu).is_file(): _tat('đoạn đầu cần phiếu duyệt lưới (file) của người dùng')
    elif nguoi != 'cham-ab': _tat('đoạn sau do cham-ab khoá, không phải ' + str(nguoi))
    _cong_dat(tap)
    b = bam(tap)
    if 'THIEU' in (b['gio_shot'], b['sb_anh']): _tat('thiếu animatic/gio_shot.json hoặc sb_anh/: chưa duyệt được nhịp')
    K = dict(shot=[list(x) for x in PX.dong_shot(tap)], doan=str(doan), nguoi=nguoi, bam=b,
             phieu=(dict(tep=pathlib.Path(phieu).name, bam=_file(pathlib.Path(phieu))) if phieu else None), t=round(time.time(), 3))
    f = tap / 'khoa/nhip.json'; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(K, ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); return f


def kiem(tap):
    tap = pathlib.Path(tap); f = tap / 'khoa/nhip.json'
    if not f.exists(): return False, ['chưa khoá nhịp (khoa/nhip.json)']
    try: K = json.loads(f.read_text(encoding='utf8')); cu = K['bam']; K['shot']
    except (OSError, ValueError, KeyError, TypeError) as e: return False, [f'khoa/nhip.json không đọc được: {e}']
    L = []
    try: moi = bam(tap)
    except (OSError, ValueError, SystemExit, AssertionError) as e: return False, [f'không băm được nguồn: {e}']
    L += [f'lệch {k}: khoá {cu.get(k)} nay {v}' for k, v in moi.items() if cu.get(k) != v]
    import layout as LY
    L += LY.kiem_khoa(tap)
    return not L, L


def mo(tap, ly_do):
    import tran_dai4 as T4
    tap = pathlib.Path(tap); f = tap / 'khoa/nhip.json'
    if not ly_do or not str(ly_do).strip(): _tat('mở lại khoá nhịp phải có lý do')
    so = T4.mo_so(tap); kw = dict(loai='mo_khoa', khau=KHAU, ten=KHAU, ly_do=str(ly_do), so_do=2)
    if not so.d4.ev and not so.d4.tran: kw['tran'] = T4.tran_moi()
    if os.environ.get('CLAUDE_CODE_SESSION_ID'): kw['phien'] = os.environ['CLAUDE_CODE_SESSION_ID']
    try: so.ghi(**kw)   # ghi sổ TRƯỚC khi dời khoá: sổ từ chối thì khoá còn nguyên
    except T4.TuChoi4 as x: _tat(f'sổ từ chối: {x}')
    if f.exists():
        n = 1
        while (tap / f'khoa/nhip_cu_{n}.json').exists(): n += 1
        os.replace(f, tap / f'khoa/nhip_cu_{n}.json')


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('lenh', choices=['khoa', 'kiem', 'mo']); ap.add_argument('--tap', required=True)
    ap.add_argument('--doan'); ap.add_argument('--nguoi'); ap.add_argument('--phieu'); ap.add_argument('--ly-do')
    a = ap.parse_args(); tap = pathlib.Path(a.tap).resolve()
    if a.lenh == 'khoa':
        if not a.doan or not a.nguoi: _tat('khoa cần --doan và --nguoi')
        print('đã khoá nhịp ->', khoa(tap, a.doan, a.nguoi, a.phieu))
    elif a.lenh == 'kiem':
        ok, L = kiem(tap); print('KHOÁ KHỚP' if ok else 'KHOÁ LỆCH/THIẾU'); [print('  ' + x) for x in L]; sys.exit(0 if ok else 2)
    else:
        mo(tap, a.ly_do); print('đã mở lại khoá nhịp: về chia_shot, 1 vòng CB')


if __name__ == '__main__': main()
