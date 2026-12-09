"""Đo khung trước khi quay (H1/H2/H4/H14 hội đồng I.1.2.l, V4.2 khâu 07). CHỈ ĐỌC dữ liệu tập.

Chạy:
  python -I -X utf8 -B tools/phim/do_khung.py --tap quy_trinh_hop_nhat/thu_vai/cai_loa_d16            # cổng: in CHẶN / ĐƯỢC QUAY
  python -I -X utf8 -B tools/phim/do_khung.py --tap <tập> --git 1cf64f7                             # đo trên một bản git (không đụng thư mục tập)
  thêm --json <file> để ghi kết quả.  Mã thoát: 0 = ĐƯỢC QUAY, 2 = CHẶN.

Phép đo (mỗi phép trả {shot: chi tiết}):
  TT01 thấy mặt: chủ thể quay > 110° khỏi máy, hoặc người phụ lọt khung (đầu ≥ 6 % khung) quay > 100°, ở ≥ 2/10 mốc   (phat_thu.js, NẶNG)
  GOC_MAT có góc thấy mặt: từ chỗ đứng + hướng mặt chủ thể giữa shot, tồn tại chỗ máy hợp trục (z > phia_z), không trong/qua khối,
          lệch hướng mặt ≤ 45°, cách 3–12 stud; không có = lỗi chỗ đứng, sửa ở Phân vai/layout     (phat_thu.js + layout + canh.json, NẶNG)
  TT02 tốc độ thân khi thấy chân (cỡ toàn/trung/rộng) ≤ 6 stud/s          (phat_thu.js, mức NẶNG)
  DS01 anim ngồi/nằm/quỳ thì thân không dời (> 0,3 stud)                    (dope, NẶNG)
  DS02 dời > 0,5 stud thì phải có ≥ 1 nhịp anim đi/chạy hoặc ô chân (duong_di[].chan) (dope, NẶNG)
  DS03 tốc độ dời khớp ô chân: v / v_tự_nhiên(chân) ∈ [0,75²; 1,35²] (biên sải của thu_vai.lop_chan); tư thế tĩnh không dời (dope, NẶNG)
  DS04 `tron` ∈ [0,2; 0,3] và chỉ có khi anim đổi; anim đổi phải có tron      (dope, NẶNG)
  DS05 nhịp pha "giu" giữ nguyên anim nhịp trước                              (dope, NẶNG)
  TT06 cỡ đầu chủ thể trong dải SM-154 (cận 16,2–33 %, trung 9–18,7 %, toàn/rộng ≤ 11 %); đặc tả người: đầu ≤ 50 % (phat_thu.js, NẶNG)
  B01  shot nối liền: đầu 0, end[i] = start[i+1], cuối = tổng, end > start    (dope, NẶNG)
  TT03 root motion: người lọt khung, thân dời > 1 st/s thì luôn có bàn chân trụ < 60 % tốc thân; thân đứng mà chân vung = tại chỗ (phat_thu.js, NẶNG)
  TT04 vật dựa vào vật động (ô chỗ kiểu vat:Y) thì đi theo Y: Y dời > 0,5 stud, khoảng cách đổi ≤ 0,3     (phat_thu.js + dope, NẶNG)
  BB07 ô "chỗ" đạo cụ đọc ra kiểu tay/nguoi/vat/dat/canh/ngoai (kieu_cho)       (dope, VỪA)
  TT07 khung biên shot (t0, t0+1/fps, t1−1/fps): chân ≤ 0,15 đất · ngồi hông ≤ 0,2 chỗ ngồi · cán vật ≤ 0,8 tay · lồng khối ≤ 0,25 (trừ CHAM_SAU/DUOC_CHAM) · liền mạch hai shot ≤ 0,3 (phat_thu.js, VỪA KC-061; thiếu dữ liệu = CHƯA ĐO)
  B13  layout ↔ dope cùng danh sách shot, cùng giờ (≤ 50 ms)                  (NẶNG từ 04/12: gio_layout.py đồng bộ giờ, H10 xong)
Tập khuôn khác (không có thư mục tập chuẩn): --dope <file…> [--layout <file>] — chỉ chạy phép đo trên dope (DS, B01, B13, BB07).

Cổng (H1, 07_TU_KIEM_CONG.md mục "Cổng quay"): còn NẶNG thì CHẶN. NẶNG gồm các phép NẶNG ở trên + NẶNG đã lưu của
luat_dope / luat_sb / luat_may (<tập>/kiem/{dope,storyboard,may}/luat.json) + mọi mục miễn trong tap.json chap_nhan_*
không phải chữ người dùng (che_do='thu_cong', nguoi='nguoi_dung', có tin_nhan). Miễn của Opus/Claude không tính.
Ngưỡng chấm trên phiếu người dùng 72 shot (logs/quay_phat_thu/cai_loa_d16/loi_duyet_03_12.*), test: tools/phim/tests/test_do_khung.py.
"""
import argparse, json, math, pathlib, re, subprocess, sys, time

import numpy as np

G = pathlib.Path(__file__).resolve().parents[2]
DAU = 1.2                      # cao đầu R6 (stud), như so_loi_shot.DAU
V_THAN = 6.0                   # TT02: R6 cao 5 stud, quá 1,2 thân/giây là lướt
THAY_CHAN = ('toan', 'trung', 'rong')
# DS03: tốc độ tự nhiên của chu kỳ chân + biên sải: MỘT nguồn ở chan.py (cùng thu_vai.lop_chan và dope_sheet chọn dáng chân).
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import chan as CH   # chạy với -I: thư mục script không có sẵn trong sys.path
V_TU_NHIEN, SAI_KEP, V_CHAY = CH.V_TU_NHIEN, CH.SAI_KEP, CH.V_CHAY
TINH_TAI = re.compile(r'sit|ngoi|lying|nam_(?!tay)|ngu_|quy')   # 'nam_tay' = nắm tay, không phải nằm                       # DS01
TU_THE_TINH = re.compile(r'sitting|lying|ngoi|nam_(?!tay)|^nam$|quy|kneel|crouch|cui_nhat|xiu|idle_sit', re.I)   # DS03
DI = re.compile(r'walk|chay|run|di_|day_xe|step|bo_|cui_di')               # DS02
CO_DAU = dict(can=(.18 * .9, .30 * 1.1), trung=(.10 * .9, .18 * 1.04), toan=(0, .11), rong=(0, .11))
# TT01 thấy mặt (H3), chấm trên phiếu 03/12 bản 1cf64f7: quét 4 × 5 × 5 × 4 ngưỡng, chọn 12/15 MAT_LUNG với ít cờ ngoài phiếu nhất (6).
# Ngưỡng chọn trên CHÍNH phiếu này (số lạc quan); 57/74/77 video khác HEAD (PP3) nên máy không thể thấy.
TT01_CHU, TT01_PHU, TT01_DAU_PHU, TT01_MOC = 110, 100, .06, 2
GOC_MAT_NON = 45                # GOC_MAT: nửa nón hướng mặt (độ) mà máy được đứng
NANG = ('TT01', 'GOC_MAT', 'TT02', 'TT03', 'TT04', 'B13', 'DS01', 'DS02', 'DS03', 'DS04', 'DS05', 'TT06', 'B01')
VUA = ('BB07', 'TT07')
TEN = dict(TT01='thấy mặt chủ thể / người phụ rõ', GOC_MAT='có góc máy hợp trục thấy mặt', TT02='tốc độ thân khi thấy chân ≤ 6 stud/s', TT03='có chân trụ khi đi (root motion)', TT04='vật dựa vật động đi theo', DS01='ngồi/nằm không dời', DS02='dời phải có anim đi',
           DS03='tốc độ khớp ô chân', DS04='tron chỉ khi đổi anim', DS05='pha giữ giữ nguyên anim',
           TT06='cỡ đầu theo SM-154 (gồm đặc tả)', B01='giờ shot nối liền', B13='giờ layout ↔ dope', BB07='ô chỗ đạo cụ đọc ra kiểu', TT07='khung biên shot (chân, ngồi, tay–vật, lồng, liền mạch)')
LUAT_LUU = (('luat_dope', 'kiem/dope/luat.json'), ('luat_sb', 'kiem/storyboard/luat.json'), ('luat_may', 'kiem/may/luat.json'))


# ------------------------------------------------------------------ nạp dữ liệu
def _doc_D(s):
    i = s.index('var D=') + 6
    return json.JSONDecoder().raw_decode(s[i:])[0]


def nap_ngoai(dope_files, layout=None):
    """tập khuôn cũ (Giờ ngủ: nhiều file dope; Câu cá: dope là list): gộp shot, tong = end cuối; không có phat_thu.js nên chỉ đo dope."""
    S = []
    for f in dope_files:
        x = json.loads(pathlib.Path(f).read_text(encoding='utf8')); S += x if isinstance(x, list) else x.get('shot', [])
    S = [s for s in S if isinstance(s, dict)]
    ly = json.loads(pathlib.Path(layout).read_text(encoding='utf8')) if layout else None
    if isinstance(ly, list): ly = dict(shots=ly)
    return dict(dope=dict(shot=S, tong=S[-1]['end'] if S else 0), layout=ly, D=None, canh=None, tap_json={}, luat={}, tap=pathlib.Path(dope_files[0]).parent, ngoai=True)


def nap(tap, git=None):
    """-> dict(dope, layout, D, tap_json, luat). git=<commit>: đọc bản trong git (git show), không đọc thư mục."""
    tap = pathlib.Path(tap).resolve()
    rel = tap.relative_to(G).as_posix() if git else None

    def doc(ten):
        if git:
            r = subprocess.run(['git', 'show', f'{git}:{rel}/{ten}'], cwd=G, capture_output=True)
            return r.stdout.decode('utf8') if r.returncode == 0 else None
        f = tap / ten
        return f.read_text(encoding='utf8') if f.exists() else None
    js = lambda ten: (lambda s: json.loads(s) if s else None)(doc(ten))
    pt = doc('phat_thu.js')
    return dict(dope=js('dope_sheet.json'), layout=js('layout.json'), D=_doc_D(pt) if pt else None, canh=js('tap/nguon/canh.json'),
                tap_json=js('tap.json') or {}, tv=js('tap_thu_vai.json') or {}, luat={k: js(f) for k, f in LUAT_LUU}, tap=tap)


# ------------------------------------------------------------------ hình học (cùng công thức với so_loi_shot / sua_may_quay_lung)
def tp_cua(c, a):
    a = min(max(a, c['a0']), c['a1']); return c['t0'] + (a - c['a0']) / max(c['a1'] - c['a0'], 1e-3) * (c['t1'] - c['t0'])


def fr(c, v, tp):
    x = (tp - c['t0']) * c['fps']; n = len(v['f']); i = int(max(0, min(n - 1, math.floor(x)))); j = min(n - 1, i + 1); w = max(0., min(1., x - i))
    return np.asarray(v['f'][i], float) * (1 - w) + np.asarray(v['f'][j], float) * w


def may_luc(k, t):
    j = 0
    while j < len(k) - 2 and k[j + 1][0] <= t: j += 1
    p, q = k[j], k[j + 1]; a = min(1, max(0, (t - p[0]) / (q[0] - p[0]))) if q[0] > p[0] else 0
    v = [p[i] + (q[i] - p[i]) * a for i in range(8)]
    return np.array(v[1:4]), np.array(v[4:7]), v[7], p[7]      # cam, đích, fov nội suy, fov mốc


def chieu(cam, tg, fov, P):
    f = tg - cam; f = f / np.linalg.norm(f); ph = np.cross(f, (0, 1, 0)); ph /= np.linalg.norm(ph); up = np.cross(ph, f)
    hv = math.tan(math.radians(fov / 2)); d = P - cam; z = d @ f
    return None if z < .1 else ((d @ ph) / z / (hv * 9 / 16), (d @ up) / z / hv, z)


def _mau(s, n):
    d = s['t1'] - s['t0']; return [s['t0'] + (i + .5) / n * d for i in range(n)]


# ------------------------------------------------------------------ phép đo trên phát thử (D)
def TT02(D, vmax=V_THAN, mau=12):
    """Mọi vai có thân trong khung (|chiếu| ≤ 1,1) ở shot cỡ thấy chân: tốc độ thân ngang trong cửa sổ ±0,3 s ≤ vmax."""
    R = {}
    for s in D['shot']:
        if s['co'] not in THAY_CHAN: continue
        c = D['cau'][s['c'] - 1]; top = (0., '')
        for a in _mau(s, mau):
            tp = tp_cua(c, a); cam, tg, fov, _ = may_luc(s['k'], a)
            for v in c['vai']:
                f = fr(c, v, tp); pr = chieu(cam, tg, fov, f[7:10])
                if pr is None or abs(pr[0]) > 1.1 or abs(pr[1]) > 1.1: continue
                vt = float(np.linalg.norm((fr(c, v, tp + .3)[7:10] - fr(c, v, tp - .3)[7:10])[[0, 2]]) / .6)
                if vt > top[0]: top = (vt, v['ma'])
        if top[0] > vmax: R[s['n']] = f'{top[1]} thân {top[0]:.1f} st/s > {vmax} (cỡ {s["co"]})'
    return R


def TT06(D, band=CO_DAU, toi_thieu=3, dac_ta=.5, mau=10):
    """Cỡ đầu chủ thể chính (cao đầu / cao khung) trong dải theo cỡ cảnh ở ít nhất mau-toi_thieu+1 mốc; đặc tả người: đầu ≤ dac_ta."""
    R = {}
    for s in D['shot']:
        c = D['cau'][s['c'] - 1]; vs = {v['ma']: v for v in c['vai']}
        ms = [m for m in s['chu'].split('+') if not m.startswith('vat:') and m in vs]
        if not ms or (s['co'] != 'dac_ta' and s['co'] not in band): continue
        hs = []
        for a in _mau(s, mau):
            cam, tg, _, fov = may_luc(s['k'], a); dau = fr(c, vs[ms[0]], tp_cua(c, a))[0:3]
            z = float((dau - cam) @ ((tg - cam) / np.linalg.norm(tg - cam)))
            if z > .1: hs.append(DAU / z / (2 * math.tan(math.radians(fov / 2))))
        if not hs: continue
        lo, hi = (0, dac_ta) if s['co'] == 'dac_ta' else band[s['co']]
        bad = sum(not lo <= h <= hi for h in hs)
        if bad >= toi_thieu: R[s['n']] = f'{s["co"]} đầu trung vị {np.median(hs):.3f} (dải {lo:.3f}–{hi:.3f}), lệch {bad}/{len(hs)} mốc'
    return R


def _quat_xoay(q, v):
    x, y, z, w = q; u = np.array([x, y, z], float); v = np.array(v, float); return v + 2 * np.cross(u, np.cross(u, v) + w * v)


def _goc_mat(f, cam):
    """góc 3D (độ) giữa hướng mặt (−z của khối đầu) và hướng từ đầu tới máy: 0 = nhìn thẳng máy, 90 = nghiêng hẳn, 180 = sau gáy."""
    fw = _quat_xoay(f[3:7], (0, 0, -1)); to = cam - np.asarray(f[0:3], float)
    return math.degrees(math.acos(float(np.clip(fw @ to / (np.linalg.norm(to) * np.linalg.norm(fw) + 1e-9), -1, 1))))


def TT01(D, g_chu=TT01_CHU, g_phu=TT01_PHU, h_phu=TT01_DAU_PHU, toi_thieu=TT01_MOC, mau=10):
    """Thấy mặt (H3): ở ≥ toi_thieu/mau mốc có chủ thể quay > g_chu độ khỏi máy, hoặc người phụ lọt khung rõ (đầu ≥ h_phu cao khung) quay > g_phu.
    Chỉ tính đầu trong khung (|chiếu| ≤ 0,9). Chấm trên phiếu 03/12 (bản 1cf64f7): 12/15 MAT_LUNG, 6 shot ngoài phiếu."""
    R = {}
    for s in D['shot']:
        c = D['cau'][s['c'] - 1]; vs = {v['ma']: v for v in c['vai']}
        if not vs: continue
        ms = {m for m in s['chu'].split('+') if m in vs}; n = 0; ct = {}
        for a in _mau(s, mau):
            cam, tg, fov, _ = may_luc(s['k'], a); co = False
            for m, v in vs.items():
                f = fr(c, v, tp_cua(c, a)); pr = chieu(cam, tg, fov, f[0:3])
                if pr is None or abs(pr[0]) > .9 or abs(pr[1]) > .9: continue
                g = _goc_mat(f, cam); h = 1.45 / (2 * pr[2] * math.tan(math.radians(fov / 2)))
                if (m in ms and g > g_chu) or (m not in ms and g > g_phu and h > h_phu):
                    co = True; ct[m] = max(ct.get(m, 0), g)
            n += co
        if n >= toi_thieu: R[s['n']] = f"không thấy mặt {n}/{mau} mốc: " + ', '.join(f"{m}{'' if m in ms else ' (phụ)'} {g:.0f}°" for m, g in ct.items())
    return R


def _cat_hop(o, d, L, b):
    """tia o + s·d (0 ≤ s ≤ L) cắt hộp b = (x0, x1, y0, y1, z0, z1)?"""
    lo, hi = 0.0, L
    for k in range(3):
        a0, a1 = b[2 * k], b[2 * k + 1]
        if abs(d[k]) < 1e-9:
            if not a0 <= o[k] <= a1: return False
            continue
        s0, s1 = sorted(((a0 - o[k]) / d[k], (a1 - o[k]) / d[k])); lo, hi = max(lo, s0), min(hi, s1)
        if lo > hi: return False
    return True


def GOC_MAT(D, layout, canh, nua_non=GOC_MAT_NON, kc=(3.0, 5.0, 8.0, 12.0), buoc=15):
    """Có góc thấy mặt (đề xuất A của I.1.2.e, H3 tầng layout): với chỗ đứng + hướng mặt của chủ thể giữa shot, phải có ÍT NHẤT MỘT chỗ đặt máy
    (cùng cao đầu, cách 3–12 stud, lệch hướng mặt ≤ nua_non độ) ở đúng phía trục 180° (z > phia_z của cảnh), không nằm trong khối, tia tới đầu không qua khối.
    Không có thì lỗi do CHỖ ĐỨNG (đổi máy không cứu được): sửa ở Phân vai/layout trước dope."""
    if not layout or not canh: return {}
    noi = {x['shot']: x.get('noi') for x in layout.get('shots', [])}; R = {}
    for s in D['shot']:
        c = D['cau'][s['c'] - 1]; vs = {v['ma']: v for v in c['vai']}; cq = canh.get(noi.get(s['n'])) or {}
        ms = [m for m in s['chu'].split('+') if m in vs]
        if not ms or 'phia_z' not in cq: continue
        a = (s['t0'] + s['t1']) / 2; f = fr(c, vs[ms[0]], tp_cua(c, a)); dau = np.asarray(f[0:3], float)
        fw = _quat_xoay(f[3:7], (0, 0, -1)); fw[1] = 0
        if np.linalg.norm(fw) < 1e-6: continue
        g0 = math.atan2(fw[2], fw[0]); hop = [h[:6] for h in c.get('hop', []) if h[3] > .05]   # bỏ nền (cao ≤ 0)
        co = False
        for dg in range(-nua_non, nua_non + 1, buoc):
            u = np.array([math.cos(g0 + math.radians(dg)), 0, math.sin(g0 + math.radians(dg))])
            for d in kc:
                cam = dau + u * d
                if cam[2] <= cq['phia_z']: continue
                if any(b[0] <= cam[0] <= b[1] and b[2] <= cam[1] <= b[3] and b[4] <= cam[2] <= b[5] for b in hop): continue
                if any(_cat_hop(cam, -u, d - .6, b) for b in hop): continue
                co = True; break
            if co: break
        if not co: R[s['n']] = f'{ms[0]} mặt hướng {math.degrees(g0):.0f}° (z đầu {dau[2]:.1f}, trục {cq["phia_z"]}): không có góc máy hợp trục thấy mặt ±{nua_non}°'
    return R


def _ban_chan(F, sz, j):
    """bàn chân (đáy khối chân j = 2 trái / 3 phải) cho mảng khung F (n × 42) của phat_thu.js."""
    q = F[:, j * 7 + 3:j * 7 + 7]; u = q[:, :3]; w = q[:, 3:4]; v = np.array([0, -sz[j][1] / 2, 0], float)
    return F[:, j * 7:j * 7 + 3] + v + 2 * np.cross(u, np.cross(u, v) + w * v)


def _chieu_n(cam, tg, fov, P):
    """chieu() cho nhiều điểm: -> (x, y) chuẩn hoá, z (z < 0,1 = sau máy)."""
    f = tg - cam; f = f / np.linalg.norm(f, axis=1, keepdims=True); ph = np.cross(f, (0, 1, 0)); ph /= np.linalg.norm(ph, axis=1, keepdims=True); up = np.cross(ph, f)
    hv = np.tan(np.radians(fov / 2)); d = P - cam; z = (d * f).sum(1); zz = np.maximum(z, .1)
    return (d * ph).sum(1) / zz / (hv * 9 / 16), (d * up).sum(1) / zz / hv, z


def TT03(D, v_di=1.0, ti_le=.6, v_dung=.3, v_vung=3.0, toi_thieu=3):
    """Root motion (H7, I.1.2.l.4): người lọt khung, thân dời > v_di st/s thì luôn có một bàn chân trụ dời < ti_le × tốc thân
    (không có chân trụ = trượt/lướt); thân gần đứng (< v_dung) mà bàn chân vung > v_vung st/s quanh thân = chạy tại chỗ. ≥ toi_thieu khung thì cờ."""
    R = {}
    for s in D['shot']:
        c = D['cau'][s['c'] - 1]
        if not c['vai']: continue
        fps = c['fps']; g0, g1 = tp_cua(c, s['t0']), tp_cua(c, s['t1'])
        ks = [k for k in range(len(c['vai'][0]['f'])) if g0 - 1e-6 <= c['t0'] + k / fps <= g1 + 1e-6]
        if len(ks) < toi_thieu + 1: continue
        an = [s['t0'] + (s['t1'] - s['t0']) * i / (len(ks) - 1) for i in range(len(ks))]
        M = [may_luc(s['k'], a) for a in an]; cam = np.array([m[0] for m in M]); tg = np.array([m[1] for m in M]); fov = np.array([m[2] for m in M]); ct = []
        for v in c['vai']:
            F = np.asarray([v['f'][k] for k in ks], float); th = F[:, 7:10]
            x, y, z = _chieu_n(cam, tg, fov, th); thay = (z >= .1) & (np.abs(x) <= 1.1) & (np.abs(y) <= 1.1); hai = thay[:-1] & thay[1:]
            if not hai.any(): continue
            L = [_ban_chan(F, v['sz'], j) for j in (2, 3)]
            sp = np.linalg.norm(np.diff(th[:, [0, 2]], axis=0), axis=1) * fps
            tru = np.minimum(*[np.linalg.norm(np.diff(q[:, [0, 2]], axis=0), axis=1) * fps for q in L])
            vung = np.maximum(*[np.linalg.norm(np.diff(q[:, [0, 2]] - th[:, [0, 2]], axis=0), axis=1) * fps for q in L])
            tr = int((hai & (sp > v_di) & (tru > ti_le * sp)).sum()); tc = int((hai & (sp < v_dung) & (vung > v_vung)).sum())
            if tr >= toi_thieu: ct.append(f"{v['ma']} không chân trụ {tr} khung (thân tới {sp[hai].max():.1f} st/s)")
            if tc >= toi_thieu: ct.append(f"{v['ma']} chân vung tại chỗ {tc} khung")
        if ct: R[s['n']] = '; '.join(ct)
    return R


# ------------------------------------------------------------------ ô "chỗ" của đạo cụ có kiểu (BB-07, H5)
# Kiểu viết chuẩn (md 04 VD-257): tay:VAI.phai|trai · nguoi:VAI.<chỗ> · vat:<mã vật>[@giây] · dat · canh · ngoai.
# Sổ cũ viết chữ tự do: kieu_cho() đọc ra cùng kiểu, nên dữ liệu cũ vẫn kiểm được; chữ không đọc được = loai 'khong_ro' (BB07 báo).
CHO_KIEU = re.compile(r'^(tay|nguoi|vat|dat|canh|ngoai)(?::([\w.]+))?(?:@([\d.]+))?$')
CHO_NGOAI = re.compile(r'ngoài khung|chưa hiện|để ở nhà|cất|không có trong', re.I)
CHO_DUA = re.compile(r'(dựng vào|dựa vào|tựa vào|tựa|cắm trong|cắm vào|kẹp trong|nằm trong|trong|trên)\s+(.+)', re.I)
CHO_DAT = re.compile(r'(đất|sàn|nền|đường|lối đi|thềm|bãi|sân)', re.I)
CHO_BO = re.compile(r'^(cái|chiếc|con|tấm|quyển|cuốn|tờ|đôi|cây)\s+', re.I)


def ten_vat(tap):
    """{mã vật: tên Việt} từ sổ đạo cụ của tập (nguon/dao_cu.json mon[].ma/ten); thiếu thì {}."""
    f = pathlib.Path(tap) / 'nguon/dao_cu.json'
    try: return {m['ma']: m.get('ten', '') for m in json.loads(f.read_text(encoding='utf8')).get('mon', []) if isinstance(m, dict) and m.get('ma')}
    except Exception: return {}


def kieu_cho(cho, vat=(), vai=(), tu=None):
    """chữ ô "chỗ" -> dict(loai, vai?, ben?, vat?, t?). vat: mã các vật của tập, hoặc {mã: tên Việt} (ten_vat) để đọc "dựng vào xe" -> xe_rac;
    vai: mã các vai; tu: {chữ: mã} riêng tập (tap.json CHO_VAT_TU). Đã viết kiểu chuẩn thì đọc thẳng."""
    s = str(cho or '').strip(); tu = dict(tu or {}); ten = vat if isinstance(vat, dict) else {}
    m = CHO_KIEU.match(s)
    if m:
        k = dict(loai=m[1])
        if m[2]:
            if m[1] in ('tay', 'nguoi'): k['vai'], _, k['ben'] = m[2].partition('.')
            else: k['vat'] = m[2]
        if m[3]: k['t'] = float(m[3])
        return k
    m = re.match(r'^([A-Z][A-Z0-9_]*)\.(\w+)$', s)
    if m and (not vai or m[1] in vai): return dict(loai='tay' if m[2] in ('phai', 'trai') else 'nguoi', vai=m[1], ben=m[2])
    if not s or CHO_NGOAI.search(s): return dict(loai='ngoai')
    m = CHO_DUA.search(s)
    if m:
        w = m[2].lower(); w0 = w.split()[0] if w.split() else ''
        for x in sorted(vat, key=lambda x: (x.lower() != w0, len(x))):   # lượt 1: chữ đầu trùng mã / tên Việt ("giá mic" -> gia_mic, không phải mic)
            tv = CHO_BO.sub('', str(ten.get(x, '')).lower()).split()
            if x.lower() == w0 or x.split('_')[0].lower() == w0 or (tv and tv[0] == w0): return dict(loai='vat', vat=x)
        for x in vat:                                                         # lượt 2: mã nằm trong chữ
            if re.search(r'(?<!\w)' + re.escape(x.lower()) + r'(?!\w)', w): return dict(loai='vat', vat=x)
        if w0 in tu: return dict(loai='vat', vat=tu[w0])
        nv = re.search(r'người (\w+)|lưng (\w+)', w)
        if nv: return dict(loai='nguoi', vai=nv[1] or nv[2], ben='')
        if re.match(r'(dựng|dựa|tựa|cắm|kẹp)', m[1], re.I): return dict(loai='khong_ro', chu=s)   # tựa vào một vật không có mã: không biết đi theo gì
    if CHO_DAT.search(s): return dict(loai='dat')
    return dict(loai='canh')   # chỗ cố định trong cảnh ("hai bên ngõ", "góc phòng"): không đi theo gì


def _trang_thai_vat(S):
    """{shot: {vật: (chữ chỗ, giờ dope bắt đầu chỗ đó)}} mang sang từ shot ghi gần nhất (dope chỉ ghi lúc đổi)."""
    tt, ra = {}, {}
    for s in sorted(S, key=lambda s: (s['start'], str(s['shot']))):
        for x in s.get('dao_cu') or []:
            if isinstance(x, dict) and x.get('vat') and (x['vat'] not in tt or tt[x['vat']][0] != x.get('cho', '')): tt[x['vat']] = (x.get('cho', ''), s['start'] + float(x.get('t') or 0))
        ra[s['shot']] = dict(tt)
    return ra


def BB07(S, tu=None, ten=None):
    """ô chỗ đạo cụ phải đọc được ra kiểu (VỪA: sổ cũ chữ tự do vẫn đọc được; báo chữ không rõ)."""
    vat = {x['vat'] for s in S for x in (s.get('dao_cu') or []) if isinstance(x, dict) and x.get('vat')}; vat = dict({x: '' for x in vat}, **(ten or {})); vai = {m for s in S for m in _vai(s)}; R = {}
    for s in S:
        for x in s.get('dao_cu') or []:
            if isinstance(x, dict) and kieu_cho(x.get('cho'), vat, vai, tu)['loai'] == 'khong_ro': _ghi(R, s['shot'], f"{x.get('vat')} chỗ '{x.get('cho')}'")
    return R


def TT04(D, dope, dich=.5, lech=.3, tu=None, ten=None):
    """Vật dựa vào vật động (kiểu vat:Y): Y dời > dich stud trong câu tới cuối shot thì vật phải dời theo, khoảng cách tới Y đổi ≤ lech (phat_thu.js)."""
    S = dope['shot']; TT = _trang_thai_vat(S); vat = dict({x: '' for t in TT.values() for x in t}, **(ten or {})); R = {}; nho = {}
    for s in D['shot']:
        c = D['cau'][s['c'] - 1]; dong = {x['ma']: x for x in c.get('dong', [])}; tinh = {x['ma'] for x in c.get('tinh', [])}
        if not dong: continue
        n = len(next(iter(dong.values()))['f']); khung = lambda a: min(n - 1, max(0, int(round((tp_cua(c, a) - c['t0']) * c['fps'])))); i1 = khung(s['t1'])
        def p(ma, i):
            f = dong[ma]['f'][i]; return np.asarray(f[:3], float) if f else None
        for x, (cho, tu_gio) in TT.get(s['n'], {}).items():
            k = nho.get(cho) or nho.setdefault(cho, kieu_cho(cho, vat, (), tu)); i0 = khung(min(s['t1'], tu_gio))   # so từ lúc vật bắt đầu dựa (tp_cua kẹp về đầu câu)
            if k['loai'] != 'vat' or k['vat'] not in dong or k['vat'] == x: continue
            y0, y1 = p(k['vat'], i0), p(k['vat'], i1)
            if y0 is None or y1 is None or np.linalg.norm(y1 - y0) < dich: continue
            while i0 < i1 and p(k['vat'], i0 + 1) is not None and np.linalg.norm(p(k['vat'], i0 + 1) - y0) < 1e-3: i0 += 1   # so từ lúc Y bắt đầu dời: lúc Y còn đứng, vật còn trên tay (đang dựng vào) không phải bị bỏ lại
            y0 = p(k['vat'], i0)
            if x in dong:
                xs = [m for m in dong if m == x or m.startswith(x + '_')]; ok = False
                for m in xs:
                    a, b = p(m, i0), p(m, i1)
                    if a is not None and b is not None and abs(np.linalg.norm(b - y1) - np.linalg.norm(a - y0)) <= lech: ok = True
                if not ok: _ghi(R, s['n'], f'{x} lệch khỏi {k["vat"]}')
            elif x in tinh: _ghi(R, s['n'], f'{x} đứng yên, {k["vat"]} dời {np.linalg.norm(y1 - y0):.1f}')
    return R


# ------------------------------------------------------------------ TT07 khung biên shot (LO-118/119, KC-061)
TT07_CHAN, TT07_NGOI, TT07_TAY, TT07_LONG, TT07_NOI = .15, .2, .8, .25, .3   # stud (VỪA, báo không chặn)
NHAY = re.compile(r'nhay|jump|leap|hop_len', re.I)                          # anim nhảy: chân được rời đất
NGOI_AN = re.compile(r'sit|ngoi', re.I)                                     # anim ngồi (đo hông ↔ chỗ ngồi)
CAM_DIEM = {'xe_rac': ((-.8, 2.6, -1.75), (.8, 2.6, -1.75))}                 # vật cầm ở điểm nắm riêng (tay nắm xe, thu_vai.XE_TAY) trong hệ vật
CAN_VAT = {'choi': (1.2, 4.4)}                                              # vật dài: đoạn cán trên trục y của vật (cán chổi, dao_cu_3d.js: tâm 2,8 dài 3,2); vật khác = điểm gốc vật
MUC_TT07 = ('1 chân cách đất', '2 hông cách chỗ ngồi', '3 cán vật cách tay', '4 lồng khối', '5 liền mạch giữa hai shot')


def _q_xoay(q, v):
    """quay vector v theo quaternion q (x, y, z, w); số thuần (np.cross chậm khi gọi hàng trăm nghìn lần)."""
    ux, uy, uz, w = float(q[0]), float(q[1]), float(q[2]), float(q[3]); x, y, z = float(v[0]), float(v[1]), float(v[2])
    cx, cy, cz = uy * z - uz * y + w * x, uz * x - ux * z + w * y, ux * y - uy * x + w * z
    return np.array((x + 2 * (uy * cz - uz * cy), y + 2 * (uz * cx - ux * cz), z + 2 * (ux * cy - uy * cx)))


def _diem_khoi(f, sz, j, dy):
    """điểm (0, dy·cao/2, 0) của khối j (khung f 42 số: vị trí + quaternion mỗi khối)."""
    return np.asarray(f[j * 7:j * 7 + 3], float) + _q_xoay(f[j * 7 + 3:j * 7 + 7], (0, dy * sz[j][1] / 2, 0))


def _kc_khoi(q, f, sz, j):
    """khoảng cách có dấu từ điểm q tới khối j (âm = nằm trong); đầu (j 0) là trụ, còn lại là hộp — như thu_vai.kc_khoi."""
    o = j * 7; l = _q_xoay((-f[o + 3], -f[o + 4], -f[o + 5], f[o + 6]), (q[0] - f[o], q[1] - f[o + 1], q[2] - f[o + 2])); s = sz[j]
    if j == 0: a0, a1 = math.hypot(l[0], l[2]) - s[0] / 2, abs(l[1]) - s[1] / 2; return math.hypot(max(a0, 0), max(a1, 0)) + min(max(a0, a1), 0)
    a = [abs(l[k]) - s[k] / 2 for k in range(3)]; return math.sqrt(sum(max(x, 0) ** 2 for x in a)) + min(max(a), 0)


def _nhip_luc(dope_s, ma, gio):
    """nhịp diễn của vai ma lúc giờ phim `gio` trong shot dope dope_s (nhip[].t tính từ đầu shot); None nếu không có."""
    v = ((dope_s or {}).get('vai') or {}).get(ma)
    L = [n for n in (v.get('nhip') or []) if isinstance(n, dict)] if isinstance(v, dict) else []
    a = [n for n in L if dope_s['start'] + float(n.get('t') or 0) <= gio + 1e-6]
    return a[-1] if a else (L[0] if L else None)


def _fd(c, x, tp):
    """khung vật động x lúc tp (None nếu vật không hiện ở khung gần nhất)."""
    n = len(x['f']); i = int(max(0, min(n - 1, round((tp - c['t0']) * c['fps']))))
    return np.asarray(x['f'][i], float) if x['f'][i] else None


def _mat_chan(c, tp, hop, f, sz):
    """mặt đất dưới người lúc f: mặt trên cao nhất của khối cảnh (hop) có (x, z) chứa thân và không cao hơn bàn chân quá 0,5; không có thì 0."""
    th = f[7:10]; cao = [b[3] for b in hop if b[0] <= th[0] <= b[1] and b[4] <= th[2] <= b[5]]
    return max(cao, default=0.)


def _doan_vat(p, o, q, ten):
    """khoảng cách từ điểm p tới vật có gốc o, quaternion q: vật dài (CAN_VAT) thì tới đoạn cán trên trục y của vật."""
    if ten in CAM_DIEM: return min(float(np.linalg.norm(p - (o + _q_xoay(q, g)))) for g in CAM_DIEM[ten])
    if ten not in CAN_VAT: return float(np.linalg.norm(p - o))
    a = o + _q_xoay(q, (0, CAN_VAT[ten][0], 0)); b = o + _q_xoay(q, (0, CAN_VAT[ten][1], 0)); d = b - a
    t = max(0., min(1., float((p - a) @ d) / float(d @ d))); return float(np.linalg.norm(p - (a + t * d)))


def TT07_ket(D, dope=None, canh=None, layout=None, tv=None, chan=TT07_CHAN, ngoi=TT07_NGOI, tay=TT07_TAY, long=TT07_LONG, noi=TT07_NOI):
    """-> (R, chua): R = {shot: 'chữ (số) ...'} các shot vượt ngưỡng; chua = {mục: [shot]} mục KHÔNG đo được vì thiếu dữ liệu (CHƯA ĐO, không đoán).
    Mỗi shot đo ở 3 mốc: t0, t0 + 1/fps, t1 − 1/fps (giờ phim -> giờ câu qua tp_cua; fps theo câu, như TT03).
    (1) chân thấp nhất cách mặt đất ≤ chan (trừ anim nhảy / ngồi-nằm-quỳ, TU_THE_TINH); (2) anim ngồi: đáy thân cách mặt chỗ ngồi (khối 'vat' của canh.json dưới thân) ≤ ngoi;
    (3) nhịp có 'cam' P/T <vật>: bàn tay cách vật (đoạn cán nếu CAN_VAT) ≤ tay, mọi vật; (4) khối hai người lồng ≤ long (tâm khối / đầu bàn tay vào khối người kia), trừ DUOC_CHAM / CHAM_SAU của tap_thu_vai.json;
    (5) cùng vai ở cuối shot trước và đầu shot sau (cùng nơi) dời ≤ noi."""
    S = (dope or {}).get('shot') or []; ds = {s['shot']: s for s in S}; tv = tv or {}; R = {}; chua = {m: set() for m in MUC_TT07}
    duoc = {tuple(x) for x in tv.get('DUOC_CHAM', [])}; sau = {tuple(x[:5]) for x in tv.get('CHAM_SAU', [])}
    nm = {x['shot']: x.get('noi') for x in (layout or {}).get('shots', [])} if layout else {}
    ghi = lambda n, x: R.setdefault(n, []).append(x)
    for s in D['shot']:
        c = D['cau'][s['c'] - 1]; vs = c['vai']
        if not vs: continue
        fps = c['fps']; ds_ = ds.get(s['n']); cq = (canh or {}).get(nm.get(s['n'])) or {}; gx = (cq.get('goc') or [0])[0]
        mocs = [s['t0'], s['t0'] + 1 / fps, s['t1'] - 1 / fps]
        for nh, gio in zip(('t0', 't0+1', 't1-1'), mocs):
            tp = tp_cua(c, gio)
            F = {v['ma']: fr(c, v, tp) for v in vs}; Z = {v['ma']: v['sz'] for v in vs}
            for v in vs:
                m = v['ma']; f = F[m]; nhip = _nhip_luc(ds_, m, gio) if ds_ else None; an = str((nhip or {}).get('anim') or '')
                # (1) chân
                if not NHAY.search(an) and not TU_THE_TINH.search(an):
                    cy = min(_ban_chan(f[None, :], Z[m], j)[0][1] for j in (2, 3)); d = cy - _mat_chan(c, tp, c['hop'], f, Z[m])
                    if abs(d) > chan: ghi(s['n'], f'(1) {m} chân cách đất {d:+.2f} st ({nh})')
                # (2) ngồi
                if NGOI_AN.search(an):
                    hong = f[8] - Z[m][1][1] / 2   # đáy thân
                    kh = [b for b in cq.get('khoi', []) if len(b) > 7 and b[1] == 'vat' and b[2] - gx - .3 <= f[7] <= b[3] - gx + .3 and b[6] - .3 <= f[9] <= b[7] + .3 and b[5] <= hong + .5]
                    if not kh: chua[MUC_TT07[1]].add(s['n'])
                    else:
                        d = hong - max(b[5] for b in kh)
                        if abs(d) > ngoi: ghi(s['n'], f'(2) {m} hông cách chỗ ngồi {d:+.2f} st ({nh})')
                # (3) vật cầm
                cm = re.match(r'P (.+?), T (.+)', str((nhip or {}).get('cam') or ''))
                for ben, j, k in (('P', 5, 1), ('T', 4, 2)):
                    ten = cm[k].strip().lower() if cm else ''
                    if not ten or ten == '-': continue
                    x = next((x for x in c.get('dong', []) if x['ma'].lower() == ten or x['ma'].lower().startswith(ten + '_')), None); g = _fd(c, x, tp) if x else None
                    if g is None: chua[MUC_TT07[2]].add(s['n']); continue
                    d = _doan_vat(_diem_khoi(f, Z[m], j, -1), g[:3], g[3:7], ten)
                    if d > tay: ghi(s['n'], f'(3) {m} tay {ben} cách {ten} {d:.2f} st ({nh})')
            # (4) lồng khối
            for a in vs:
                for b in vs:
                    if a['ma'] == b['ma'] or np.linalg.norm(F[a['ma']][7:10] - F[b['ma']][7:10]) > 10: continue   # xa nhau hơn 10 stud: không thể lồng
                    for i in range(6):
                        if (s['c'], a['ma'], i, b['ma']) in duoc: continue
                        q = _diem_khoi(F[a['ma']], Z[a['ma']], i, -1 if i > 3 else 0); rg = Z[a['ma']][i][0] / 2 if i > 3 else 0
                        for j in range(6):
                            x = _kc_khoi(q, F[b['ma']], Z[b['ma']], j) - rg
                            if (s['c'], a['ma'], i, b['ma'], j) in sau: continue
                            if -x > long: ghi(s['n'], f"(4) {a['ma']}.{i} lồng {b['ma']}.{j} {-x:.2f} st ({nh})")
    # (5) liền mạch giữa hai shot liền kề (cùng nơi)
    L = sorted(D['shot'], key=lambda s: s['t0'])
    for p, s in zip(L, L[1:]):
        cp, cs = D['cau'][p['c'] - 1], D['cau'][s['c'] - 1]
        if p['c'] != s['c'] and not (nm and nm.get(p['n']) is not None and nm.get(p['n']) == nm.get(s['n'])):
            chua[MUC_TT07[4]].add(s['n']); continue
        vp = {v['ma']: v for v in cp['vai']}
        for v in cs['vai']:
            if v['ma'] not in vp: continue
            a = fr(cp, vp[v['ma']], tp_cua(cp, p['t1']))[7:10]; b = fr(cs, v, tp_cua(cs, s['t0']))[7:10]; d = float(np.linalg.norm(a - b))
            if d > noi: ghi(s['n'], f"(5) {v['ma']} nhảy {d:.2f} st so với cuối shot {p['n']}")
    return {n: '; '.join(x[:4]) + (f' (+{len(x) - 4})' if len(x) > 4 else '') for n, x in R.items()}, {m: sorted(v, key=str) for m, v in chua.items() if v}


def TT07(D, dope=None, canh=None, layout=None, tv=None, **kw):
    """VỪA (KC-061): {shot: chi tiết} các shot có khung biên vượt ngưỡng; mục thiếu dữ liệu xem TT07_ket (CHƯA ĐO)."""
    return TT07_ket(D, dope, canh, layout, tv, **kw)[0]


# ------------------------------------------------------------------ phép đo trên dope
def _vai(s): return {m: v for m, v in (s.get('vai') or {}).items() if isinstance(v, dict)}
def _nhip(v): return [n for n in v.get('nhip') or [] if isinstance(n, dict)] if isinstance(v.get('nhip'), list) else []
def _quang(v):
    d = v.get('duong_di') or []
    return sum(math.dist(a['pos'], b['pos']) for a, b in zip(d, d[1:]))


def _ghi(R, n, x): R.setdefault(n, []).append(x)


def DS01(S):
    R = {}
    for s in S:
        for m, v in _vai(s).items():
            q = _quang(v); an = [x.get('anim', '') for x in _nhip(v)]
            if q > .3 and any(TINH_TAI.search(a) for a in an): _ghi(R, s['shot'], f'{m} {an[:3]} dời {q:.1f} stud')
    return R


def DS02(S):
    R = {}
    for s in S:
        for m, v in _vai(s).items():
            q = _quang(v); an = [x.get('anim', '') for x in _nhip(v)]
            chan = any((p or {}).get('chan') for p in v.get('duong_di') or [])   # ô chân đi/chạy của đường đi: lớp chân phát chồng dưới động tác thân (thu_vai.lop_chan, Roblox)
            if q > .5 and not chan and not any(DI.search(a) for a in an): _ghi(R, s['shot'], f'{m} {an[:3]} dời {q:.1f} stud không nhịp đi, không ô chân')
    return R


def DS03(S, vtn=V_TU_NHIEN, kep=SAI_KEP, tinh=.3):
    """Vai trong khung: mỗi đoạn duong_di, tốc độ / tốc độ tự nhiên của ô chân ∈ [kep0²; kep1²] (sải bước của thu_vai theo kịp thân);
    nhịp tư thế tĩnh (ngồi/nằm/quỳ) không kèm `di` nhanh hơn `tinh` stud/s."""
    R = {}; lo, hi = kep[0] ** 2, kep[1] ** 2
    for s in S:
        for m, v in _vai(s).items():
            if not v.get('trong_khung'): continue
            P = v.get('duong_di') or []
            for a, b in zip(P, P[1:]):
                dt = b['t'] - a['t']
                if dt <= .05: continue
                sp = math.dist(a['pos'], b['pos']) / dt; c = a.get('chan') or ('chay' if sp > V_CHAY else 'walk'); nb = vtn.get(c, vtn['walk'])
                if sp > .2 and not lo <= sp / nb <= hi:
                    _ghi(R, s['shot'], f'{m} chân {c} thân {sp:.1f} st/s = {sp / nb:.2f}× tự nhiên {nb:.1f} ({"chân vung tại chỗ" if sp / nb < lo else "trượt"})')
            di = v.get('di'); N = _nhip(v)
            if di and N and isinstance(di.get('toc_do'), (int, float)) and di['toc_do'] > tinh:
                nh = [x for x in N if x['t'] >= di.get('t0', 0) - 1e-6] or N[-1:]
                if any(TU_THE_TINH.search(x.get('anim', '')) for x in nh): _ghi(R, s['shot'], f'{m} tư thế tĩnh mà dời {di["toc_do"]} stud/s')
    return R


def DS04(S):
    R = {}
    for s in S:
        for m, v in _vai(s).items():
            N = _nhip(v)
            for a, b in zip(N, N[1:]):
                if 'anim' not in a or 'anim' not in b: continue
                doi = a['anim'] != b['anim']
                if doi and 'tron' not in b: _ghi(R, s['shot'], f'{m} đổi {a["anim"]}→{b["anim"]} không có tron')
                if 'tron' in b and not .2 - 1e-9 <= b['tron'] <= .3 + 1e-9: _ghi(R, s['shot'], f'{m} tron {b["tron"]} ngoài [0,2; 0,3]')
                if 'tron' in b and not doi: _ghi(R, s['shot'], f'{m} tron {b["tron"]} mà anim không đổi ({a["anim"]})')
    return R


def DS05(S):
    R = {}
    for s in S:
        for m, v in _vai(s).items():
            N = _nhip(v)
            for a, b in zip(N, N[1:]):
                if b.get('pha') == 'giu' and a.get('anim') != b.get('anim'): _ghi(R, s['shot'], f'{m} t={b.get("t")} pha giữ mà anim {a.get("anim")}→{b.get("anim")}')
    return R


def B01(dope, e=1e-3):
    S = dope['shot']; R = {}
    if S and abs(S[0]['start']) > e: _ghi(R, S[0]['shot'], f'shot đầu bắt đầu {S[0]["start"]}')
    for a, b in zip(S, S[1:]):
        if abs(a['end'] - b['start']) > e: _ghi(R, b['shot'], f'end shot {a["shot"]} {a["end"]} ≠ start {b["start"]}')
    for s in S:
        if s['end'] <= s['start']: _ghi(R, s['shot'], f'end {s["end"]} ≤ start {s["start"]}')
    if S and dope.get('tong') is not None and abs(S[-1]['end'] - dope['tong']) > e: _ghi(R, S[-1]['shot'], f'shot cuối end {S[-1]["end"]} ≠ tổng {dope["tong"]}')
    return R


def B13(dope, layout, nguong_ms=50, mot_phan=False):
    """giờ shot của layout khớp dope (t0_ms/t1_ms, khuôn cũ start/end giây). mot_phan: layout chỉ phủ một phần phim (tập khuôn cũ
    Giờ ngủ: layout_30s_tiep chỉ shot 24–46) -> chỉ so các shot có trong layout, không cờ 'thiếu trong layout'."""
    if not layout: return {}
    L = {x.get('shot', x.get('n')): x for x in layout.get('shots', []) if isinstance(x, dict)}; R = {}
    for s in dope['shot']:
        l = L.get(s['shot'])
        if l is None:
            if not mot_phan: _ghi(R, s['shot'], 'thiếu trong layout')
            continue
        if 't0_ms' in l: g0, g1 = l['t0_ms'], l['t1_ms']
        elif isinstance(l.get('start'), (int, float)) and isinstance(l.get('end'), (int, float)): g0, g1 = l['start'] * 1000, l['end'] * 1000
        else: _ghi(R, s['shot'], 'layout không có t0_ms/t1_ms'); continue
        d0, d1 = g0 - s['start'] * 1000, g1 - s['end'] * 1000
        if abs(d0) > nguong_ms or abs(d1) > nguong_ms: _ghi(R, s['shot'], f'layout lệch dope {d0:+.0f}/{d1:+.0f} ms')
    return R


# ------------------------------------------------------------------ cổng
def mien_khong_hop_le(tap_json):
    """H1: miễn chỉ nhận chữ người dùng. -> [mô tả mục miễn bị bỏ]."""
    ra = []
    for k, ds in (tap_json or {}).items():
        if not k.startswith('chap_nhan') or not isinstance(ds, list): continue
        for m in ds:
            if not isinstance(m, dict): continue
            if not (m.get('che_do') == 'thu_cong' and m.get('nguoi') == 'nguoi_dung' and len(str(m.get('tin_nhan', '')).strip()) >= 10):
                ra.append(f'{k} shot {m.get("shot", m.get("cau", "?"))} {m.get("ma", m.get("muc", ""))} (người quyết: {m.get("nguoi", "?")})')
    return ra


def do(d):
    """-> {mã: {shot: chi tiết}} cho mọi phép đo có đủ dữ liệu."""
    R = {}
    S = d['dope']['shot'] if d.get('dope') else []
    if d.get('D'):
        R['TT01'] = TT01(d['D']); R['TT02'] = TT02(d['D']); R['TT03'] = TT03(d['D']); R['TT06'] = TT06(d['D'])
        if S: R['TT04'] = TT04(d['D'], d['dope'], tu=(d.get('tap_json') or {}).get('CHO_VAT_TU'), ten=ten_vat(d['tap']))
        if d.get('layout') and d.get('canh'): R['GOC_MAT'] = GOC_MAT(d['D'], d['layout'], d['canh'])
        R['TT07'], chua = TT07_ket(d['D'], d.get('dope'), d.get('canh'), d.get('layout'), d.get('tv')); R['TT07_CHUA'] = {m: ' '.join(map(str, v[:12])) for m, v in chua.items()}   # TT07_CHUA: mục không đo được (CHƯA ĐO)
    if S:
        for k, f in (('DS01', DS01), ('DS02', DS02), ('DS03', DS03), ('DS04', DS04), ('DS05', DS05)): R[k] = f(S)
        R['B01'] = B01(d['dope']); R.update({'B13': B13(d['dope'], d['layout'], mot_phan=d.get('ngoai', False))} if d.get('layout') else {}); R['BB07'] = BB07(S, (d.get('tap_json') or {}).get('CHO_VAT_TU'), ten_vat(d['tap']) if d.get('tap') else None)
    return R


def _xep(xs): return sorted(xs, key=lambda x: (0, x, '') if isinstance(x, (int, float)) else (1, 0, str(x)))   # mã shot số (Cái loa) hoặc chữ '1.1' (Câu cá)


def cong(d, R=None):
    """-> dict(ket='CHẶN'|'ĐƯỢC QUAY', ly_do=[...], R)."""
    R = do(d) if R is None else R; ly = []
    for k in NANG:
        if k not in R: ly.append(f'{k} thiếu dữ liệu ({TEN[k]})')
        elif R[k]: ly.append(f'{k} {TEN[k]}: {len(R[k])} shot NẶNG {_xep(R[k])[:12]}')
    for k, _ in LUAT_LUU:
        L = d['luat'].get(k) or []
        n = [x for x in L if isinstance(x, dict) and x.get('muc') == 'NANG']
        if n: ly.append(f'{k}: {len(n)} NẶNG đã lưu ({len({x.get("shot") for x in n})} shot)')
    mi = mien_khong_hop_le(d.get('tap_json'))
    if mi: ly.append(f'miễn không phải chữ người dùng: {len(mi)} mục ({mi[0]}…)')
    return dict(ket='CHẶN' if ly else 'ĐƯỢC QUAY', ly_do=ly, R=R)


# ------------------------------------------------------------------ cửa layout / dope và cổng phát thử (Task 5, K2c)
CUA_LAYOUT = ('TT01', 'GOC_MAT', 'TT02', 'TT03')   # mã do_khung gộp vào bảng NẶNG của cửa layout (4.2)
CUA_DOPE = ('TT02', 'TT03')                       # mã gộp ở cửa dope (4.4)
# KC-057 (luật chỉ NẶNG/chặn khi thừa ≤ bắt) trên bộ vàng Cái loa 72 shot (do_bat_may, 06/12), số bắt/thừa:
#   GOC_MAT 0/15 thừa 9 · TT01 6/15 thừa 18 -> hạ VỪA (báo) trong bảng cửa.
#   TT02 8/12 thừa 0 -> giữ NẶNG (thừa ≤ bắt).
#   TT03 11/12 thừa 27 -> GIỮ NẶNG dù thừa > bắt: NGOẠI LỆ vì người dùng chốt tiêu chí "0 trượt chân".
BAO_VUA = frozenset({'GOC_MAT', 'TT01'})
BAO_GOC_MAT = BAO_VUA   # tên cũ


def loi_tu_ket_qua(R, ma=CUA_LAYOUT, bao=BAO_VUA):
    """R = {mã: {shot: chi tiết}} (kết quả do()) -> [dict(muc, ma, shot, loi)] cho bảng NẶNG của cửa. Mã trong `bao` ra mức VUA."""
    ra = []
    for m in ma:
        for s, ct in (R.get(m) or {}).items():
            ra.append(dict(muc='VUA' if m in bao else 'NANG', ma=m, shot=s, loi=f'{m} {TEN[m]}: {ct}'[:160]))
    return ra


def loi_nang(tap, ma=CUA_LAYOUT):
    """đọc tập (phat_thu.js, layout, dope) rồi đo -> [dict lỗi] hoặc None khi chưa có phat_thu.js (TT01/TT02/TT03 chưa đo được, không tính đạt)."""
    d = nap(tap)
    if not d.get('D'): return None
    return loi_tu_ket_qua(do(d), ma)


def muc_d(tap):
    """cổng phát thử mục d (không ai che chủ thể): số shot `bi_che` NẶNG của kiem/storyboard/luat.json. -> (đạt, số shot, ví dụ)."""
    f = pathlib.Path(tap) / 'kiem/storyboard/luat.json'
    try: L = json.loads(f.read_text(encoding='utf8'))
    except (OSError, ValueError): return False, None, 'chưa có kiem/storyboard/luat.json'
    L = [x if isinstance(x, dict) else dict(muc=x[0], ma=x[1], shot=x[2]) for x in L if isinstance(x, (dict, list, tuple)) and (isinstance(x, dict) or len(x) >= 3)]   # dạng dict hoặc [muc, ma, shot, loi]
    sh = sorted({x.get('shot') for x in L if x.get('ma') == 'bi_che' and x.get('muc') == 'NANG'}, key=str)
    return not sh, len(sh), sh[:10]


def muc_f(tap):
    """cổng phát thử mục f (đi có chân trụ): số shot TT03 của do_khung. -> (đạt, số shot, ví dụ); thiếu phat_thu.js -> (False, None, lý do)."""
    L = loi_nang(tap, ('TT03',))
    if L is None: return False, None, 'chưa có phat_thu.js: TT03 CHƯA ĐO'
    sh = sorted({x['shot'] for x in L}, key=str)
    return not sh, len(sh), sh[:10]


# ------------------------------------------------------------------ nhãn BẢN NỢ (Task 6, K3a): video còn lỗi luôn mang nhãn, không có đường "hết trần → đi tiếp" không nhãn
NGUON_NHAN = ('phat_thu', 'animatic')
NHAN_CHUA_KIEM = 'BẢN CHƯA KIỂM'


def ma_no(k):
    """k = kết quả cong() -> {shot: [mã]} cho mọi mã NẶNG làm cổng CHẶN (NANG) trừ các mã đã hạ VỪA theo KC-057 (BAO_VUA: TT01, GOC_MAT), cùng nguồn mức với cửa. Chỉ tính khi cổng CHẶN."""
    ra = {}
    if (k or {}).get('ket') != 'CHẶN': return ra
    for m in NANG:
        if m in BAO_VUA: continue
        for s in (k.get('R') or {}).get(m) or {}: ra.setdefault(s, []).append(m)
    return ra


def nhan_no(k, nguon='phat_thu'):
    """k = kết quả cong() -> ('BẢN NỢ n shot', {shot nợ}) khi CHẶN, None khi ĐƯỢC QUAY. nguon ∈ NGUON_NHAN; 'animatic' thêm hậu tố ' (animatic)'.
    Cổng CHẶN mà không còn shot nào (lỗi không gắn shot, hoặc chỉ mã VỪA): 'BẢN NỢ (lỗi toàn đoạn: <mã>)' với tập shot rỗng."""
    if nguon not in NGUON_NHAN: raise ValueError(f'nguon phải thuộc {NGUON_NHAN}, nhận {nguon!r}')
    if (k or {}).get('ket') != 'CHẶN': return None
    sh = set(ma_no(k))
    if sh: chu = f'BẢN NỢ {len(sh)} shot'
    else:
        ma = []
        for x in (k.get('ly_do') or []):
            m = str(x).split()[0].rstrip(':') if str(x).split() else '?'
            if m not in ma: ma.append(m)
        chu = f'BẢN NỢ (lỗi toàn đoạn: {", ".join(ma) or "?"})'
    return (chu + ' (animatic)' if nguon == 'animatic' else chu), sh


def nhan_tu_tap(tap, nguon='phat_thu'):
    """đo tập rồi ra (nhãn, {shot nợ}, {shot: [mã]}) hoặc None khi ĐƯỢC QUAY. Không đo được (nap/cong ném lỗi) -> (NHAN_CHUA_KIEM, set(), {}): vẫn quay, nhưng có nhãn."""
    try:
        k = cong(nap(tap)); r = nhan_no(k, nguon)
    except Exception:
        return NHAN_CHUA_KIEM, set(), {}
    return None if r is None else (r[0], r[1], ma_no(k))



def main():
    a = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    a.add_argument('--tap'); a.add_argument('--git', help='commit để đọc bản trong git'); a.add_argument('--json')
    a.add_argument('--dope', nargs='+', help='tập khuôn cũ: các file dope (không có thư mục tập chuẩn)'); a.add_argument('--layout')
    o = a.parse_args(); t = time.time()
    if o.dope: d = nap_ngoai(o.dope, o.layout); tap = d['tap']
    elif o.tap: tap = pathlib.Path(o.tap); tap = tap if tap.is_absolute() else G / tap; d = nap(tap, o.git)
    else: a.error('cần --tap hoặc --dope')
    k = cong(d)
    for m in NANG + VUA:
        if m in k['R']: print(f"{'NẶNG' if m in NANG else 'VỪA '} {m:<5} {TEN[m]:<36} {len(k['R'][m]):>3} shot {_xep(k['R'][m])[:15]}")
    print('\n'.join('  - ' + x for x in k['ly_do']))
    print(f"do_khung {tap.name}{' @' + o.git if o.git else ''}: cổng quay {k['ket']} ({time.time() - t:.1f} s)")
    if o.json:
        pathlib.Path(o.json).write_text(json.dumps(dict(ket=k['ket'], ly_do=k['ly_do'], R={m: {str(n): x for n, x in v.items()} for m, v in k['R'].items()}),
                                                   ensure_ascii=False, indent=1), encoding='utf8')
    sys.exit(0 if k['ket'] == 'ĐƯỢC QUAY' else 2)


if __name__ == '__main__':
    main()
