"""Đổi chuyển động cứng (rel_12.json / rel_20.json do thu10_khoi.mts sinh) thành khối R6 cho 2 nơi dùng.
- khoi.json (12 khung/s, ≤8 s, cho trang xem 3D): KHỚP TRANG CHUẨN mixamo-vi-thu10 = phép skinning thật. Mỗi đỉnh Gà R6 chỉ ăn đúng 1 xương
  (head, low_body, left_arm, right_arm, left_leg, right_leg), nên skinning = biến đổi cứng rel của xương đó quanh gốc xương nghỉ: không cần 14 xương.
- khoi_dope.json (20 khung/s, ≤60 s, cho máy dựng Python quy_trinh_v42/tools/ban_ve/dong_tac_bobj.py): R6 cứng kiểu Motor6D. Tay/chân/đầu chỉ XOAY quanh khớp cố định
  gắn thân (khớp = gốc xương nghỉ, cùng điểm xoay của skinning); xoay R chọn bằng Kabsch để khối bám các đỉnh skinned của chính phần đó nhất.
  (Trước đây khớp vai đặt ở mép trong đỉnh tay (0.4,1.6): sai điểm xoay -> tay lệch/giơ cao.)
Đo: python -X utf8 tools/kho/thu10_khop.py --do  (độ lệch tâm bàn tay/bàn chân, trước = công thức cũ, sau = Kabsch, so với skinned).
Quy ước ra: stud, thứ tự đầu, thân, chân T, chân P, tay T, tay P, × [px,py,pz,qx,qy,qz,qw]×1000, nhân (0,1,0,0) bù xoay 180° Y của máy dựng."""
import json, sys, pathlib, numpy as np
GOC = pathlib.Path(__file__).resolve().parents[2]
TH = GOC / 'logs/kho/thu10'
BOBJ = __import__('os').environ.get('R6_BOBJ', '3JS Studio/assets/r6-bobj/ga/ga-r6.bobj')  # tệp ngoài gói (ổ 3JS Studio): đặt biến R6_BOBJ; thiếu thì tool này không chạy được (chỉ cần để SINH LẠI kho, đã có sẵn kết quả)
BONES = ['head', 'low_body', 'left_leg', 'right_leg', 'left_arm', 'right_arm']
# tâm nghỉ khối (block, lấy từ máy dựng) và khớp (gốc xương nghỉ trong r6-armature/skeleton trang chuẩn; thân không có khớp)
C = np.array([[0, 1.9092, -0.0016], [0, 1.2092, 0], [0.216, 0.4096, 0.004], [-0.216, 0.4096, 0.004], [0.626, 1.2152, 0.05], [-0.626, 1.2152, 0.05]])
J = [np.array(x) if x else None for x in ([0, 1.6, 0], None, [0.2, 0.8, 0], [-0.2, 0.8, 0], [0.4, 1.4092, 0], [-0.4, 1.4092, 0])]   # tay: khớp vai Roblox (mép thân, 03/12 người dùng chọn: hở vai = 0); skinning chuẩn vẫn quanh tâm tay (0.6,1.467)
J_CU = [np.array(x) if x else None for x in ([0, 1.6, 0], None, [0.2, 0.8, 0], [-0.2, 0.8, 0], [0.4, 1.6, 0], [-0.4, 1.6, 0])]   # khớp cũ (mép trong đỉnh tay)


def q2R(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)], [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)], [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def R2q(R):
    tr = np.trace(R)
    if tr > 0: s = np.sqrt(tr + 1) * 2; q = [(R[2, 1] - R[1, 2]) / s, (R[0, 2] - R[2, 0]) / s, (R[1, 0] - R[0, 1]) / s, .25 * s]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]: s = np.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2; q = [.25 * s, (R[0, 1] + R[1, 0]) / s, (R[0, 2] + R[2, 0]) / s, (R[2, 1] - R[1, 2]) / s]
    elif R[1, 1] > R[2, 2]: s = np.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2; q = [(R[0, 1] + R[1, 0]) / s, .25 * s, (R[1, 2] + R[2, 1]) / s, (R[0, 2] - R[2, 0]) / s]
    else: s = np.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2; q = [(R[0, 2] + R[2, 0]) / s, (R[1, 2] + R[2, 1]) / s, .25 * s, (R[1, 0] - R[0, 1]) / s]
    q = np.array(q); return q / np.linalg.norm(q)


def verts():
    """đỉnh nghỉ (block) của 6 phần theo vw của ga-r6.bobj: đầu, thân, chân T, chân P, tay T, tay P"""
    V, W = [], []
    for d in open(BOBJ, encoding='utf8'):
        p = d.split()
        if p and p[0] == 'v': V.append([float(x) for x in p[1:4]])
        elif p and p[0] == 'vw': W.append(p[1])
    V = np.array(V); return [V[[i for i, w in enumerate(W) if w == b]] for b in BONES]


def khop_Kabsch(P, rel, Tt, Jn, c):
    """xoay R quanh khớp Jn (cố định gắn thân, đi theo chuyển động thân Tt) sao cho đỉnh nghỉ P(skinned: rel·v) khớp nhất. Trả (vị trí khối, R)"""
    Rr, tr = rel; Rt, tt = Tt
    j2 = Rt @ Jn + tt
    U = P - Jn; Wp = (P @ Rr.T + tr) - j2
    u, _, vt = np.linalg.svd(Wp.T @ U)   # M = Σ w uᵀ
    R = u @ np.diag([1, 1, np.sign(np.linalg.det(u @ vt))]) @ vt
    return j2 + R @ (c - Jn), R


def cu(rel, Tt, Jn, c):
    """công thức cũ: xoay xương trên, vị trí = khớp theo thân + (c-J) xoay"""
    Rr, _ = rel; Rt, tt = Tt
    return Rt @ Jn + tt + Rr @ (c - Jn), Rr


def mat(f, k):
    a = f[k * 7:k * 7 + 7]; return q2R(a[3:]), np.array(a[:3])


def khung(f, vs, che_do):
    """f: 42 số rel của 1 khung -> (6 khối [p(block), R])"""
    Tt = mat(f, 1); out = []
    for k in range(6):
        rel = mat(f, k)
        if che_do == 'cung' or J[k] is None:
            Rr, tr = rel; out.append((Rr @ C[k] + tr, Rr))   # skinning thật: p = rel·c
        elif che_do == 'cu': out.append(cu(rel, Tt, J_CU[k], C[k]))
        else: out.append(khop_Kabsch(vs[k], rel, Tt, J[k], C[k]))
    return out


def _mulq(a, b):
    ax, ay, az, aw = a; bx, by, bz, bw = b
    return np.array([aw * bx + ax * bw + ay * bz - az * by, aw * by - ax * bz + ay * bw + az * bx, aw * bz + ax * by - ay * bx + az * bw, aw * bw - ax * bx - ay * by - az * bz])


def ghi(raw, vs, che_do):
    res = {}
    for ten, a in raw.items():
        d = np.array(a['d']).reshape(a['n'], 42); fr = []
        for f in d:
            for p, R in khung(f, vs, che_do):
                fr += [round(float(v) * 1000) for v in p * 2.5] + [round(float(v) * 1000) for v in _mulq(R2q(R), (0, 1, 0, 0))]
        res[ten] = dict(n=a['n'], gi=a['gi'], tong=a['tong'], d=fr)
    return res


def do(raw, vs):
    """độ lệch (stud) của bàn tay (T,P) và bàn chân (T,P): điểm = 25% đỉnh thấp nhất của phần, vị trí theo khối vs theo skinned. Trả {chế độ: [4 giá trị TB, 4 giá trị max]}"""
    sel = {}
    for k in (2, 3, 4, 5):
        P = vs[k]; sel[k] = P[P[:, 1] <= np.quantile(P[:, 1], .25)]
    out = {}
    for cd in ('cu', 'khop'):
        S = {k: [] for k in sel}
        for a in raw.values():
            for f in np.array(a['d']).reshape(a['n'], 42):
                bl = khung(f, vs, cd)
                for k in sel:
                    Rr, tr = mat(f, k); truth = (sel[k] @ Rr.T + tr).mean(0)
                    p, R = bl[k]; got = (p + (sel[k] - C[k]) @ R.T).mean(0)
                    S[k].append(np.linalg.norm(truth - got) * 2.5)
        out[cd] = [(round(float(np.mean(S[k])), 3), round(float(np.max(S[k])), 3)) for k in (4, 5, 2, 3)]
    return out


if __name__ == '__main__' and '--toan-trang' in sys.argv:
    # cho trang xem 3D: python tools/kho/thu10_khop.py --toan-trang <rel_12.json> <thư mục ra> [số động tác mỗi tệp=170]
    # ra c<i>.js (window.__CH[i] = {tên: {gi, d}}, nạp bằng thẻ script nên chạy được cả file:// lẫn artifact) + index.json {tên: i}; khối = skinning thật ('cung')
    i = sys.argv.index('--toan-trang'); vao, ra = pathlib.Path(sys.argv[i + 1]), pathlib.Path(sys.argv[i + 2]); k = int(sys.argv[i + 3]) if len(sys.argv) > i + 3 else 170
    ra.mkdir(parents=True, exist_ok=True); r12 = json.load(open(vao, encoding='utf8')); vs = verts(); kq = ghi(r12, vs, 'cung'); ten = list(kq); idx = {}
    for c in range(0, len(ten), k):
        nhom = {t: dict(gi=kq[t]['gi'], d=kq[t]['d']) for t in ten[c:c + k]}
        for t in nhom: idx[t] = [c // k, nhom[t]['gi']]
        (ra / f'c{c // k}.js').write_text('(window.__CH=window.__CH||{})[%d]=%s;' % (c // k, json.dumps(nhom, separators=(',', ':'))), encoding='utf8')
    (ra / 'index.json').write_text(json.dumps(idx, ensure_ascii=False), encoding='utf8'); print('trang:', len(ten), 'động tác,', len({v[0] for v in idx.values()}), 'tệp →', ra)
    sys.exit(0)
if __name__ == '__main__' and '--toan' in sys.argv:
    # toàn kho V4.2 (1.712 động tác): python tools/kho/thu10_khop.py --toan <rel_20.json> <thư mục ra>  -> mỗi động tác 1 file <tên>.json (máy dựng nạp lười, dong_tac_bobj.py)
    i = sys.argv.index('--toan'); vao, ra = pathlib.Path(sys.argv[i + 1]), pathlib.Path(sys.argv[i + 2]); ra.mkdir(parents=True, exist_ok=True)
    r20 = json.load(open(vao, encoding='utf8')); vs = verts(); n = 0
    for ten, v in ghi(r20, vs, 'khop').items():
        (ra / (ten + '.json')).write_text(json.dumps(v, separators=(',', ':')), encoding='utf8'); n += 1
    print('toàn kho:', n, 'động tác →', ra); sys.exit(0)
if __name__ == '__main__':
    r12 = json.load(open(TH / 'rel_12.json', encoding='utf8')); r20 = json.load(open(TH / 'rel_20.json', encoding='utf8')); vs = verts()
    if '--do' in sys.argv:
        for k, v in do(r20, vs).items(): print(k, '(TB, max) tay T, tay P, chân T, chân P:', v)
    else:
        json.dump(ghi(r12, vs, 'cung'), open(TH / 'khoi.json', 'w', encoding='utf8'), separators=(',', ':'))
        json.dump(ghi(r20, vs, 'khop'), open(TH / 'khoi_dope.json', 'w', encoding='utf8'), separators=(',', ':'))
        print('khoi.json (cứng=skinning chuẩn), khoi_dope.json (khớp Kabsch)')
