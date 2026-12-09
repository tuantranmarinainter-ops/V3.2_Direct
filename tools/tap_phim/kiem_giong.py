"""Kiểm giọng của phim cuối khớp file giọng chuẩn ±0,1 s, không kéo giãn, không cắt (K16–K17, cả hai nhánh).

Cách đo: đường bao năng lượng 100 mẫu/s của giọng chuẩn và của tiếng phim, so từng đoạn 4 s trong cửa sổ ±1,5 s.
Lệnh:  python -I -X utf8 tools/tap_phim/kiem_giong.py --phim <tập> [--video <file>] [--giong <file>]
Thoát 0 ĐẠT hoặc tập cũ (không có phiếu), 1 lệch, 2 thiếu file.
"""
import argparse, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import duong_dan as DD
import may_dem as MD
import nhap_nhanh_b as NB

NGUONG = 0.1


def giong_chuan(P):
    ph = MD.phieu_cua(P) or {}
    if ph.get('nhanh') == 'B': return NB.duong(P, ph['b']['giong'])
    g = (ph.get('giong') or {}).get('file')
    return NB.duong(P, g) if g else P / 'b1/giong_11/narration.mp3'


def do(giong, video):
    """[(t, lệch giây, độ giống)] mỗi đoạn 4 s có tiếng; và chênh độ dài."""
    import numpy as np
    B = 0.01; a, b = NB.duong_bao(NB.am(giong), buoc=B), NB.duong_bao(NB.am(video), buoc=B)
    la, lb = np.log(a + 1e-3), np.log(b + 1e-3); n, w = int(4 / B), int(1.5 / B); r = []
    for i in range(0, max(1, len(la) - n + 1), n):
        x = la[i:i + n]
        if len(x) < n // 2 or x.std() < 0.15: continue
        x = (x - x.mean()) / x.std(); tot = (-2, 0)
        for d in range(-w, w + 1):
            y = lb[max(0, i + d):max(0, i + d) + len(x)]
            if i + d < 0 or len(y) < len(x) or y.std() < 0.05: continue
            c = float((x * (y - y.mean()) / y.std()).mean())
            if c > tot[0]: tot = (c, d)
        r.append((i * B, tot[1] * B, tot[0]))
    return r, (len(b) - len(a)) * B


def kiem(giong, video):
    r, _ = do(giong, video)
    xau = [x for x in r if x[2] < 0.5 or abs(x[1]) > NGUONG + 1e-6]
    return (bool(r) and not xau), r, xau


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--phim', required=True); ap.add_argument('--video'); ap.add_argument('--giong')
    a = ap.parse_args(); P = MD.goc_tap(a.phim)
    if not MD.co_phieu(P) and not a.giong: print('[kiem_giong] tập không có phiếu: bỏ qua, chạy như trước'); return 0
    g = pathlib.Path(a.giong) if a.giong else giong_chuan(P)
    v = pathlib.Path(a.video) if a.video else (DD.tim(P, 'phim_final')[1] or [None])[0]
    for ten, f in (('giọng chuẩn', g), ('video', v)):
        if not f or not f.is_file(): print('[kiem_giong] THIẾU', ten, f or ''); return 2
    ok, r, xau = kiem(g, v)
    for t, d, c in xau[:12]: print('  lệch ở %.1f s: %+.2f s (giống %.2f)' % (t, d, c))
    print('[kiem_giong] %s · %d đoạn, %d đoạn lệch · lệch lớn nhất %.2f s (ngưỡng ±%.1f)' % ('ĐẠT' if ok else 'LOI', len(r), len(xau), max([abs(x[1]) for x in r], default=9), NGUONG))
    return 0 if ok else 1


if __name__ == '__main__':
    sys.exit(main())
