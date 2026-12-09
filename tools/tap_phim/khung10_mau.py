"""Mổ video mẫu: 10 khung mỗi shot (sau `nhap_nhanh_b.mo` đã ra b0/mau/so_do.json).

Dùng:  python -I -X utf8 tools/tap_phim/khung10_mau.py --phim <tập> [--rong 160] [--shot-moi-to 8]
Ra:    <tập>/b0/mau/khung10/sNN.jpg     một hàng 10 khung của shot NN (cắt đều trong shot, bỏ 4% hai đầu tránh khung chuyển)
       <tập>/b0/mau/khung10/to_KK.jpg   tờ lưới gom nhiều shot (mỗi hàng một shot, nhãn số shot + giây) cho agent xem
       <tập>/b0/mau/khung10.json        giờ từng khung + đường dẫn ảnh
Chỉ lấy số đo (nhịp, cỡ cảnh, kiểu máy) theo TR-019; ảnh không đưa vào tập, không dùng làm hình phim.
"""
import argparse, json, pathlib, sys

import cv2
import numpy as np


def khung_shot(cap, fps, n_khung, t0, t1, n=10):
    """n giờ đều trong [t0, t1], bỏ 4% mỗi đầu; trả [(giờ, ảnh)]."""
    le = (t1 - t0) * .04
    gio = np.linspace(t0 + le, t1 - le, n) if t1 - t0 > .05 else [t0] * n
    ra = []
    for g in gio:
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(n_khung - 1, int(round(g * fps))))
        ok, im = cap.read()
        ra.append((round(float(g), 3), im if ok else None))
    return ra


def hang(anh, rong, nhan=''):
    h = None
    o = []
    for im in anh:
        if im is None:
            im = np.zeros((90, 160, 3), np.uint8)
        s = rong / im.shape[1]
        im = cv2.resize(im, (rong, int(im.shape[0] * s)))
        h = h or im.shape[0]
        o.append(cv2.resize(im, (rong, h)))
    r = np.hstack(o)
    if nhan:
        nen = np.zeros((h, 120, 3), np.uint8)
        for k, dong in enumerate(nhan.split('\n')):
            cv2.putText(nen, dong, (6, 24 + 26 * k), cv2.FONT_HERSHEY_SIMPLEX, .6, (255, 255, 255), 1, cv2.LINE_AA)
        r = np.hstack([nen, r])
    return r


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--phim', required=True); ap.add_argument('--rong', type=int, default=160); ap.add_argument('--shot-moi-to', type=int, default=8)
    a = ap.parse_args()
    P = pathlib.Path(a.phim).resolve(); M = P / 'b0/mau'
    sd = M / 'so_do.json'
    if not sd.is_file():
        print('[khung10] thiếu b0/mau/so_do.json: chạy nhap_nhanh_b.py mo trước'); sys.exit(1)
    ph = json.loads((P / 'b0/phieu_dau_vao.json').read_text(encoding='utf8'))
    v = pathlib.Path(ph['b']['video_mau']); v = v if v.is_absolute() else P / v
    shots = json.loads(sd.read_text(encoding='utf8'))['shots']
    cap = cv2.VideoCapture(str(v)); fps = cap.get(cv2.CAP_PROP_FPS) or 30; nk = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    O = M / 'khung10'; O.mkdir(exist_ok=True)
    ds, hang_to, to = [], [], []
    for s in shots:
        kq = khung_shot(cap, fps, nk, s['t0'], s['t1'])
        f = O / ('s%02d.jpg' % s['i'])
        cv2.imwrite(str(f), hang([im for _, im in kq], a.rong), [cv2.IMWRITE_JPEG_QUALITY, 82])
        ds.append({'shot': s['i'], 't0': s['t0'], 't1': s['t1'], 'loai': s['loai'], 'gio': [g for g, _ in kq], 'anh': f.relative_to(P).as_posix()})
        hang_to.append(hang([im for _, im in kq], 120,'s%02d\n%.1f-%.1f' % (s['i'], s['t0'], s['t1'])))
        if len(hang_to) == a.shot_moi_to:
            to.append(hang_to); hang_to = []
    if hang_to:
        to.append(hang_to)
    for k, hs in enumerate(to, 1):
        w = max(x.shape[1] for x in hs)
        hs = [np.hstack([x, np.zeros((x.shape[0], w - x.shape[1], 3), np.uint8)]) if x.shape[1] < w else x for x in hs]
        cv2.imwrite(str(O / ('to_%02d.jpg' % k)), np.vstack(hs), [cv2.IMWRITE_JPEG_QUALITY, 80])
    (M / 'khung10.json').write_text(json.dumps({'so_shot': len(ds), 'khung_moi_shot': 10, 'shots': ds}, ensure_ascii=False, indent=1), encoding='utf8')
    print('[khung10] %d shot × 10 khung → %s (%d tờ lưới)' % (len(ds), O.relative_to(P).as_posix(), len(to)))


if __name__ == '__main__':
    main()
