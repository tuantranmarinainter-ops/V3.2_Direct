"""Giờ shot KHÔNG cần dope (D3 sắp lại khâu 29 bước): animatic (trước khoá nhịp) cần giờ từng shot khi chưa có phân vai dày, động tác, đạo cụ.
python -I -X utf8 -B gio_shot.py --tap <thư mục tập>   → <tập>/animatic/gio_shot.json
Nguồn: lời + dien.txt (quy_trinh_v42/skill/may/doc.py, đọc <tập>/tap/nguon) + giọng đã ghép (giong.json: tap.json 'giong' tính từ gốc kho, mặc định <tập>/giong_ghep).
Một nguồn giờ: dope_sheet.py gọi lại `lich` và `shot_gio` ở đây (giờ ước dãn thẳng theo độ dài giọng câu, nghỉ chia đều; giọng dài hơn giờ ước thì nghỉ = tap.json 'giong_nghi', mặc định 0,25).
tinh(tap) -> dict(tong, nghi, shot=[dict(shot, cau, start, end)])."""
import argparse, json, pathlib, sys
GOC = pathlib.Path(__file__).resolve().parents[2]
sys.path[:0] = [str(GOC / 'quy_trinh_v42/skill/may')]
import doc as D


def _du_lieu(tap, khoa, mac_dinh=None):
    """như tap.du_lieu: khoá trong tap.json, không có thì tap_<khoa>.json, không có nữa -> mặc định."""
    f = tap / 'tap.json'; x = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    if khoa in x: return x[khoa]
    g = tap / f'tap_{khoa}.json'
    return json.loads(g.read_text(encoding='utf8')) if g.exists() else mac_dinh


def lich(cau, giong, tong, co_giong, nghi_mac_dinh=0.25):
    """-> (L, nghi, tong); L[n] = (giờ ước đầu, giờ ước cuối, giờ thật đầu, giờ thật cuối, giọng dài). Giống dope_sheet.lich cũ."""
    so = len(cau); nghi = (tong - sum(giong[str(n)]['dai'] for n in range(1, so + 1))) / so
    if co_giong and nghi < 0:   # giọng thật dài hơn giờ ước: giờ theo ca_bai (câu + nghỉ ghép)
        nghi = float(nghi_mac_dinh); tong = round(sum(giong[str(n)]['dai'] for n in range(1, so + 1)) + so * nghi, 3)
    L, t = {}, 0.0
    for q in cau:
        d = giong[str(q['n'])]['dai']; L[q['n']] = (q['t0'], q['t1'], t, t + d + nghi, d); t += d + nghi
    return L, nghi, tong


def that(L, cau, t, n=None):
    """giờ ước -> giờ thật (dãn thẳng trong câu)."""
    if n is None: n = next((q['n'] for q in cau if q['t0'] <= t < q['t1']), len(cau))
    a, b, A, B, _ = L[n]; return round(A + (t - a) / (b - a) * (B - A), 3)


def shot_gio(cau, L):
    """-> [dict(shot, cau, start, end)] theo thứ tự câu rồi shot trong câu; shot cuối của câu kết đúng giờ thật cuối câu."""
    r = []
    for q in cau:
        n = q['n']; A1 = L[n][3]
        for j, s in enumerate(q['shot']):
            r.append(dict(shot=len(r) + 1, cau=n, start=that(L, cau, s['t0'], n), end=round(A1, 3) if j == len(q['shot']) - 1 else that(L, cau, s['t1'], n)))
    return r


def nap(tap):
    """-> (cau, giong, tong, co_giong, nghi_mac_dinh) của tập; không đòi động tác, phân vai dày, đạo cụ."""
    tap = pathlib.Path(tap); P = D.doc(tap / 'tap/nguon')
    # P['loi'] (vd 'có đường đi mà không có động tác đi') là lỗi của khâu động tác/phân vai, không ảnh hưởng giờ: bỏ qua ở đây
    cau = P['cau']; g = _du_lieu(tap, 'giong'); gf = (GOC / g if g else tap / 'giong_ghep') / 'giong.json'
    co = gf.exists()
    giong = json.loads(gf.read_text(encoding='utf8')) if co else {str(q['n']): dict(dai=q['t1'] - q['t0']) for q in cau}
    assert len(giong) == len(cau), f'giong.json {len(giong)} câu, nguồn {len(cau)} câu'
    return cau, giong, round(cau[-1]['t1'], 3), co, float(_du_lieu(tap, 'giong_nghi', 0.25))


def tinh(tap):
    cau, giong, tong, co, nghi0 = nap(tap); L, nghi, tong = lich(cau, giong, tong, co, nghi0)
    return dict(tong=tong, nghi=round(nghi, 4), shot=shot_gio(cau, L))


def _doan_chuoi(x):
    a, b = str(x).split('-'); return float(a), float(b)


def doan_khoa(tap, doan=None):
    """Task 18b A1: đoạn giây (a, b) mà bộ giải/cửa layout chỉ được xét. Thứ tự: tham số `doan` ('a-b') > env PHIM_DOAN > khoa/nhip.json
    (trường 'giay' 'a-b', không thì 'doan' D<n> = (20(n-1), 20n) như animatic --doan mặc định). Tập chưa khoá nhịp -> None (xét cả tập như cũ)."""
    import os, re
    x = doan or os.environ.get('PHIM_DOAN')
    if x: return _doan_chuoi(x)
    f = pathlib.Path(tap) / 'khoa/nhip.json'
    if not f.exists(): return None
    try: k = json.loads(f.read_text(encoding='utf8'))
    except (OSError, ValueError): return None
    if k.get('giay'): return _doan_chuoi(k['giay'])
    m = re.search(r'\d+', str(k.get('doan', '')))
    return (20.0 * (int(m.group()) - 1), 20.0 * int(m.group())) if m else None


def shot_doan(tap, doan=None):
    """tập shot (số) có giờ giao với đoạn khoá (xem doan_khoa); None = không giới hạn. Giờ lấy animatic/gio_shot.json nếu có, không thì tinh()."""
    d = doan_khoa(tap, doan)
    if d is None: return None
    f = pathlib.Path(tap) / 'animatic/gio_shot.json'
    sh = json.loads(f.read_text(encoding='utf8'))['shot'] if f.exists() else tinh(pathlib.Path(tap))['shot']
    return {int(s['shot']) for s in sh if s['end'] > d[0] + 1e-6 and s['start'] < d[1] - 1e-6}


def rut_doan(argv):
    """rút `--doan a-b` khỏi argv (sửa tại chỗ), trả 'a-b' hoặc None."""
    if '--doan' not in argv: return None
    i = argv.index('--doan'); v = argv[i + 1]; del argv[i:i + 2]; return v


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); ap.add_argument('--tap', required=True)
    tap = pathlib.Path(ap.parse_args().tap).resolve(); r = tinh(tap); ra = tap / 'animatic/gio_shot.json'; ra.parent.mkdir(parents=True, exist_ok=True)
    ra.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); print(f'{len(r["shot"])} shot, tổng {r["tong"]} s -> {ra}')


if __name__ == '__main__': main()
