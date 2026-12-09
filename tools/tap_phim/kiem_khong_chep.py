"""Kiểm không chép video mẫu (nhánh B, cổng máy của K10 và K17): hình, tiếng, tên, lời, chuỗi shot.

Đọc b0/mau/so_do.json (dấu ảnh giữa mỗi shot mẫu), duong_bao_tieng.npy, ten_cam.txt, loi_mau.json (nếu có). Chữ của người dùng luôn được phép.
  hình   ảnh trong b2..b9 có dấu ảnh cách shot mẫu ≤ 4/64 bit           → LỖI
  tiếng  tiếng phim cuối giống tiếng mẫu ≥ 0,85 trên đoạn 5 s           → LỖI
  tên    tên trong ten_cam.txt có trong json của b1, b6            → LỖI (trừ khi có trong chữ người dùng)
  lời    ≥ 6 từ liền của loi_mau.json có trong lời tập                   → cảnh báo (chữ giữ 100%)
  chuỗi  ≥ 6 shot liền trùng độ dài (±0,08 s, có ≥ 3 độ dài khác nhau) hoặc cùng kiểu máy + độ dài ±0,15 s ở ≥ 8 shot liền → LỖI
Lệnh:  python -I -X utf8 tools/tap_phim/kiem_khong_chep.py --phim <tập>
Thoát 0 ĐẠT, hoặc không có video mẫu / tập cũ; 1 có LỖI.
"""
import argparse, json, pathlib, re, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import duong_dan as DD
import may_dem as MD
import nhap_nhanh_b as NB


def chuoi_trung(mau, tap):
    """Chuỗi shot liền dài nhất của tập trùng mẫu: (theo độ dài, theo kiểu máy + độ dài)."""
    def dai_nhat(giong):
        tot = (0, 0, 0); cu = {}
        for i in range(len(mau)):
            moi = {}
            for j in range(len(tap)):
                if giong(mau[i], tap[j]):
                    moi[j] = cu.get(j - 1, 0) + 1
                    if moi[j] > tot[0]: tot = (moi[j], i - moi[j] + 1, j - moi[j] + 1)
            cu = moi
        return tot
    a = dai_nhat(lambda m, t: abs(m['dai'] - t['dai']) <= 0.08)
    if len({round(x['dai'], 1) for x in mau[a[1]:a[1] + a[0]]}) < 3: a = (0, 0, 0)   # nhịp đều thì không phải chép
    b = dai_nhat(lambda m, t: t.get('loai') and t['loai'] == m.get('loai') and abs(m['dai'] - t['dai']) <= 0.15)
    return a, b


def kiem(P):
    import numpy as np
    loi, cb = [], []; M = P / 'b0/mau'
    sd = json.loads((M / 'so_do.json').read_text(encoding='utf8')); ph = MD.phieu_cua(P) or {}
    chu = NB.doc_chu(NB.duong(P, ph['b']['chu']))[0] if (ph.get('b') or {}).get('chu') else []
    chu_k = ' ' + ' '.join(NB.bd(w) for c in chu for w in c.split()) + ' '
    f = (DD.tim(P, 'cat_shot')[1] or [P / 'b6' / 'chua_co'])[0]
    if f.exists():
        d = json.loads(f.read_text(encoding='utf8')); d = d if isinstance(d, list) else d.get('shots', [])
        tap = [{'dai': float(x['t1']) - float(x['t0']), 'loai': x.get('kieu_may') or x.get('loai_may')} for x in d]
        a, b = chuoi_trung(sd['shots'], tap)
        if a[0] >= 6: loi.append('chuỗi %d shot liền (từ shot %d) trùng độ dài với mẫu (từ shot %d)' % (a[0], a[2] + 1, a[1] + 1))
        if b[0] >= 8: loi.append('chuỗi %d shot liền trùng kiểu máy + độ dài với mẫu' % b[0])
    import cv2
    dau = [(s['i'], s['dau']) for s in sd['shots'] if s.get('dau') and 8 <= s['dau'].count('1') <= 56]
    for k in range(2, 10):
        for g in sorted((P / ('b%d' % k)).rglob('*')) if (P / ('b%d' % k)).exists() else []:
            if g.suffix.lower() not in ('.png', '.jpg', '.jpeg'): continue
            im = cv2.imdecode(np.fromfile(str(g), np.uint8), cv2.IMREAD_COLOR)
            if im is None: continue
            h = NB.dau_anh(im); x = next((i for i, s in dau if sum(p != q for p, q in zip(h, s)) <= 4), None)
            if x is not None: loi.append('ảnh %s giống shot %s của video mẫu' % (g.relative_to(P).as_posix(), x))
    tc = M / 'ten_cam.txt'
    ten = [l.strip() for l in tc.read_text(encoding='utf8').splitlines() if l.strip() and l[0] != '#'] if tc.exists() else []
    vb = {g: g.read_text(encoding='utf8', errors='replace') for d in ('b1', 'b6') for g in (P / d).glob('*.json')}
    for t in ten:
        if ' ' + ' '.join(NB.bd(w) for w in t.split()) + ' ' in chu_k: continue
        for g, s in vb.items():
            if re.search(r'(?<!\w)' + re.escape(t) + r'(?!\w)', s, re.I): loi.append('tên của mẫu "%s" trong %s' % (t, g.name)); break
    lm = M / 'loi_mau.json'; b1 = (DD.tim(P, 'bang_duyet_thoai')[1] or [P / 'b1' / 'chua_co'])[0]
    if lm.exists() and b1.exists():
        m = [NB.bd(w['w']) for w in json.loads(lm.read_text(encoding='utf8'))]
        t = [NB.bd(w) for c in json.loads(b1.read_text(encoding='utf8'))['cau'] for w in c['loi'].split()]
        n6 = {tuple(m[i:i + 6]) for i in range(len(m) - 5)}; n = sum(tuple(t[i:i + 6]) in n6 for i in range(len(t) - 5))
        if n: cb.append('%d chỗ lời trùng ≥ 6 từ liền với mẫu (chữ của người dùng giữ 100%%, chỉ báo)' % n)
    v = (DD.tim(P, 'phim_final')[1] or [None])[0]; e = M / 'duong_bao_tieng.npy'
    if v and e.exists():
        a, b = np.log(np.load(e) + 1e-3), np.log(NB.duong_bao(NB.am(v)) + 1e-3); n = 250
        for i in range(0, len(a) - n + 1, n):
            x = a[i:i + n]
            if x.std() < 0.2 or len(b) < n: continue
            x = (x - x.mean()) / x.std(); W = np.lib.stride_tricks.sliding_window_view(b, n); sdv = W.std(1)
            c = np.where(sdv > 0.05, (W @ x) / n / np.maximum(sdv, 1e-6), 0)
            if c.max() >= 0.85: loi.append('tiếng mẫu đoạn %.0f s có trong phim ở %.1f s (giống %.2f)' % (i * .02, int(c.argmax()) * .02, c.max())); break
    return loi, cb


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--phim', required=True); a = ap.parse_args(); P = MD.goc_tap(a.phim)
    if not (P / 'b0/mau/so_do.json').exists():
        b = (MD.phieu_cua(P) or {}).get('b') or {}
        if b.get('video_mau'): print('[kiem_khong_chep] LOI: phiếu có video mẫu nhưng chưa mổ (nhap_nhanh_b.py mo)'); return 1
        print('[kiem_khong_chep] không có video mẫu: bỏ qua'); return 0
    loi, cb = kiem(P)
    for x in loi: print('LOI', x)
    for x in cb: print('CB ', x)
    print('[kiem_khong_chep] %s: %d LỖI, %d cảnh báo' % (P.name, len(loi), len(cb))); return 1 if loi else 0


if __name__ == '__main__':
    sys.exit(main())
