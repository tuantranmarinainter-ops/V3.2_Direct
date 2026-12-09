"""Máy kiểm chốt máy quay 6L (V4.2 05 mục 2–3) trên máy của storyboard (storyboard.dung), dáng R6 thật của Thử vai. CHỈ ĐỌC.
python -I -X utf8 -B luat_may.py → kiem/may/luat.json + kiem/may/layout.json (máy khoá từng shot, khuôn SM-022). Mã 1 khi còn NẶNG.
Luật: M1 trục cảnh (SM-033) · M2 không đổi bên trục 2 người giữa các shot liền nhau cùng nơi (SM-033/036) · M3 mặt chủ thể quay về máy ≤ 45° ở đầu và cuối shot, cỡ cận/trung (SM-039)
· M4 FOV trong lens kit 20/30/45/65, ngoài kit phải ghi 'tele' hoặc 'ngoài kit' trong lý do (SM-023) · M5 ống trống: không vật/người chắn máy→chủ thể (SM-030; đo bằng may_nhap.che_chung, cùng hàm với phát thử) · M6 chủ thể trong khung (SM-022 trong_khung)
· M7 cỡ đầu theo cỡ cảnh: cận 18–30%, trung 10–18% chiều cao khung, dung sai ×0,9 / ×1,1 (SM-154; nhóm nhiều người chỉ chặn đầu quá to) · M8 máy cách đầu chủ thể người ≥ 5 stud (V3.2 không siêu cận)
· M9 tỉ lệ cỡ cảnh cả tập lệch SM-141 quá ±15 điểm (cấp tập, shot 0; chỉ xét khi tập ≥ 20 shot) · M11 bố cục nhân vật 9:16 (kiểm v2 tools/phim/bo_cuc/kiem_bo_cuc.py: che, gần–xa, thẳng hàng, ngoài khung, dải chữ; mẫu ô bo_cuc) · M12 bố cục cả tập (chỉ VỪA) · M15 đa dạng máy cả tập (SM-250, chỉ VỪA: FOV chiếm > 75% đoạn 8–19 shot, một bậc cao máy ≥ 95%, đối thoại không qua vai) · M13 cặp cắt gần trùng (jump cut: cùng nơi, cùng cỡ, máy đổi hướng < 30°; chỉ VỪA) · M3b người thứ hai quay lưng máy (> 120° NẶNG, 90–120° VỪA) · M2 cấp cảnh (đổi bên giữa các shot không liền nhau: VỪA) · mỗi NẶNG M1/M3 kèm gợi ý số (dịch máy Δ, xoay°)
Giao diện cho bộ dò / bộ giải (HD-077): O = ngu_canh(); kiem_shot(O, shot) -> [(mức, mã, lời)]; kiem(O, shots=None) -> [dict]; bản cũ kiem(S, T, TV, mien, SB) vẫn chạy. In gọn mặc định (-v in đủ), --shot 12,13 chỉ đo shot đó (không ghi luat.json); --khong-ghi đo cả tập nhưng không ghi file (bộ hồi quy).
· M10 lề khung sạch (SM-152): bốn góc mặt |x| ≤ 0,88 và |y| ≤ 0,9 ở đầu shot, cuối shot máy chạy ≤ 0,9; ngoài 1 hoặc tâm đầu ngoài 0,95 là NẶNG.
· M16 shot chết (SM-253, người dùng bắt 07/12 ở Cây D1): máy đứng yên (lia < 4°, đi < 8% khoảng cách ngắm, zoom < 12%) mà không có người lọt khung, shot ≥ 1 s → NẶNG; shot cố ý tĩnh ghi "tĩnh:" trong lý do.
· M17 shot mở đầu tĩnh (SM-254, người dùng bắt 07/12 ở Bóng bay: shot 1 tập nào cũng đứng yên): shot đầu tập và shot đầu mỗi nơi mới mà máy đứng yên (cùng ngưỡng M16), shot ≥ 1 s → NẶNG, kể cả có người trong khung; cố ý tĩnh ghi "tĩnh:" trong lý do.
· M18 shot quá dài (SM-136): > 3,5 s mà lý do không có "tĩnh:" → NẶNG, > 3,0 s → VỪA (độ dài theo dope). · M19 nhịp cắt cấp đoạn (SM-136): trung vị / TB / shot > 3 s / shot-phút của đoạn khoá quá chậm → NẶNG, shot 0; chỉ sửa bằng thêm dòng S ở chia_shot."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, du_lieu   # code chung: dữ liệu ở thư mục tập TAP
import json, math, re
import layout as LY
import may_nhap as MN
import do_khung as _DK
KIT = {20, 30, 45, 65}
DAU_CO = dict(can=(18, 30), trung=(10, 18))   # SM-154: % chiều cao khung; dung sai x0,9 ở cận dưới, x1,1 ở cận trên
TI_LE_CO = dict(trung=60, can=14, toan=14, rong=9, dac_ta=3)   # SM-141 (% số shot)
LECH_TI_LE = 15            # điểm phần trăm
MIN_SHOT_TI_LE = 20        # tập quá ngắn thì không xét tỉ lệ
M3B_NANG = 120.           # HD-058: độ quay lưng của người thứ hai từ đó là NẶNG
GOC_CAT_TRUNG = 30.       # HD-059: hai shot liền cùng nơi, cùng cỡ mà máy đổi hướng ít hơn số này là cắt gần trùng
M3_MOC = (.05, .5, .95)   # K2a: ba mốc tỉ lệ thời gian shot đo mặt xa máy
# KC-057: phạm vi MỚI của M3/M3b (cỡ ngoài cận/trung, mốc giữa, M3b mở rộng) ở mức VỪA; lên NẶNG khi do_bat_may cho thừa ≤ số bắt thêm
M3_DAU_TOI_THIEU = _DK.TT01_DAU_PHU    # đầu nhỏ hơn ngưỡng này (cao khung) = người quá nhỏ, không đo: cùng ngưỡng người lọt khung của TT01
MAY_DAU_TOI_THIEU = 5.0    # stud, người là chủ thể
LE_X, LE_Y = .88, .9       # SM-152
NHAP = 'NHÁP — không tính cổng 6L'
CHET_LIA, CHET_DI, CHET_ZOOM, CHET_GIAY = 4.0, .08, .12, 1.0   # M16 (SM-253): ngưỡng máy coi là chạy; shot ngắn hơn CHET_GIAY không xét


def goc_mat(TV, cn, m, t, k):
    """góc (độ) giữa hướng mặt của m và hướng từ đầu m tới máy, lúc t; None nếu không đo được."""
    try: d = TV.dang(cn, m, t)
    except Exception: return None
    u = [k['x'] - float(d['dau'][0]), k['y'] - float(d['dau'][1]), k['z'] - float(d['dau'][2])]; f = [float(x) for x in d['mat']]
    lu, lf = math.sqrt(sum(x * x for x in u)) or 1, math.sqrt(sum(x * x for x in f)) or 1
    return math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(u, f)) / lu / lf))))


def _vec(a, b): return [b[i] - a[i] for i in range(3)]
def _dot(a, b): return sum(x * y for x, y in zip(a, b))
def _cross(a, b): return [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]]
def _unit(a): n = math.sqrt(_dot(a, a)) or 1e-9; return [x / n for x in a]


def truc_may(k):
    """(vị trí máy, hướng nhìn f, phải r, lên u) của tư thế k (x y z tx ty tz)."""
    c = (float(k['x']), float(k['y']), float(k['z'])); f = _unit(_vec(c, (float(k['tx']), float(k['ty']), float(k['tz']))))
    r = _unit(_cross(f, [0, 1, 0])); u = _cross(r, f); return c, f, r, u


def khung_xy(k, P):
    """toạ độ khung (x, y) trong −1..1 của điểm P cho máy k (fov là góc dọc, ngang = dọc x 9/16, SM-144); None nếu điểm sau máy."""
    c, f, r, u = truc_may(k); d = _vec(c, P); z = _dot(d, f)
    if z <= 1e-6: return None
    tv = math.tan(math.radians(float(k['fov']) / 2)); return _dot(d, r) / (z * tv * 9 / 16), _dot(d, u) / (z * tv)


def co_dau_khung(k, dau):
    """đầu R6 (cao 1,2 stud: tâm ± 0,6) chiếm bao nhiêu phần chiều cao khung dọc (0..1); None nếu sau máy. SM-154."""
    a, b = khung_xy(k, (dau[0], dau[1] + .6, dau[2])), khung_xy(k, (dau[0], dau[1] - .6, dau[2]))
    return None if a is None or b is None else abs(a[1] - b[1]) / 2


def goc_mat_khung(k, dau):
    """bốn góc mặt (tâm đầu ± 0,6 ngang theo máy, ± 0,6 đứng) và tâm đầu trong khung: ([(x,y)...], (x,y)); None nếu sau máy. SM-152."""
    _, _, r, _ = truc_may(k); g = []
    for a in (-.6, .6):
        for b in (-.6, .6):
            q = khung_xy(k, (dau[0] + a * r[0], dau[1] + b, dau[2] + a * r[2]))
            if q is None: return None
            g.append(q)
    t = khung_xy(k, dau); return (g, t) if t else None


def dau_luc(TV, cn, m, t):
    """(x, y, z) đầu của m lúc t (dáng R6 thật); None nếu không đo được."""
    try: d = TV.dang(cn, m, t)['dau']; return (float(d[0]), float(d[1]), float(d[2]))
    except Exception: return None


def ten_vat(p, khoi):
    """khối của chủ thể vật 'vat:TÊN' (giống may_nhap.chu_the)."""
    return [b for b in khoi if b[0] == p[4:] or re.sub(r'_[VDCGS]$', '', b[0]) == p[4:]]


def che_shot(z, T, TV, k_luc, t, ban_kinh=.75):
    """MỘT cách đo ống trống cho M5, cùng hàm may_nhap.che_chung với phát thử (phat_thu.py). -> ['bị che: ...'] ở lúc t với tư thế máy k_luc; None nếu thiếu dữ liệu."""
    k, q, s = z['k'], z['q'], z['s']; c = T.CANH[q['noi']]; kh = c.get('khoi')
    if kh is None or 'tx' not in k: return None
    ct = k['ct']; ng = [m for m in ct if not m.startswith('vat:') and m not in T.PV.NHOM]; A = (float(k_luc['x']), float(k_luc['y']), float(k_luc['z']))
    dau = [d for d in (dau_luc(TV, q['n'], m, t) for m in ng) if d]; bo = set()
    for m in ct:
        if m.startswith('vat:'): bo |= {b[0] for b in ten_vat(m, kh)}
    if dau: B = MN.tam_dich(k['co'], dau)
    else:
        vb = [b for m in ct if m.startswith('vat:') for b in ten_vat(m, kh)]
        B = MN.tam_vat(vb[0]) if vb else (float(k_luc['tx']), float(k_luc['ty']), float(k_luc['tz']))
    hop = [tuple(b[2:8]) for b in kh if b[1] != 'nen' and b[0] not in bo]
    khac = []
    for v in q['vai']:
        if v['ma'] in ct or v['ma'] in T.PV.NHOM: continue
        d = dau_luc(TV, q['n'], v['ma'], t)
        if d: khac.append((v['ma'], d))
    r = MN.che_chung(A, B, hop, khac, ban_kinh)
    return ['bị che: khối cảnh'] if r == ['khối cảnh'] else ['bị che: ' + x for x in r]


def cat_gan_trung(a, b):
    """HD-059: hai shot liền (a trước, b sau) cùng nơi, cùng cỡ, máy hai bên cùng nhìn gần một hướng -> góc đổi hướng (độ) nếu < GOC_CAT_TRUNG, không thì None.
    Hướng đo từ điểm máy → điểm ngắm lúc ĐẦU mỗi shot, trên mặt phẳng ngang (cùng cách đo với kiem_bo_cuc BT1)."""
    ka, kb = a['k'], b['k']
    if a['q']['noi'] != b['q']['noi'] or ka['co'] != kb['co'] or 'tx' not in ka or 'tx' not in kb: return None
    pa, ta = (ka['x'], ka['y'], ka['z']), (ka['tx'], ka['ty'], ka['tz'])
    ya = math.atan2(float(ta[0]) - float(pa[0]), float(ta[2]) - float(pa[2])); yb = math.atan2(float(kb['tx']) - float(kb['x']), float(kb['tz']) - float(kb['z']))
    g = abs(math.degrees((yb - ya + math.pi) % (2 * math.pi) - math.pi))
    return g if g < GOC_CAT_TRUNG else None


_DP = {}


def _nap_dp():
    """nạp dope_sheet.json một lần vào _DP['x'] = ({shot: dòng}, {câu: [đầu, cuối]}) hoặc None khi không có."""
    if 'x' not in _DP:
        f = TAP / 'dope_sheet.json'; _DP['x'] = None
        if f.exists():
            try:
                sh = json.loads(f.read_text(encoding='utf8'))['shot']; cau = {}
                for d in sh: cau.setdefault(d['cau'], [d['start'], d['end']])[1] = d['end']
                _DP['x'] = ({d['shot']: d for d in sh}, cau)
            except (OSError, ValueError, KeyError): pass
    return _DP['x']


def dai_shot(s):
    """độ dài (giây) của shot s: theo dope (giờ giọng) nếu có dòng của shot, không thì giờ đoán s['t1'] - s['t0'] (M18/M19)."""
    x = _nap_dp(); d = x[0].get(s['shot']) if x else None
    return float(d['end']) - float(d['start']) if d else float(s['t1']) - float(s['t0'])


def gio_dope(TV, q, s, r):
    """giờ dáng (thu_vai) ở mốc r (0..1) của shot s theo dope CUỐI, cùng phép đổi giờ dope -> dáng với phát thử (phat_thu.py); không có dope / câu không vai thì dùng giờ Phân vai của shot.
    Mốc r: t = đầu + 0,01 + r x (dài - 0,02)."""
    _nap_dp()
    mac_dinh = s['t0'] + .01 + r * max(0., s['t1'] - s['t0'] - .02)
    try:
        if _DP['x'] is None or not TV.vais(q['n']): return mac_dinh
        d = _DP['x'][0].get(s['shot']); a0, a1 = _DP['x'][1][q['n']]; b0, b1 = TV.T0(q['n']), TV.T1(q['n'])
        if d is None or d['cau'] != q['n']: return mac_dinh
        td = d['start'] + .01 + r * max(0., d['end'] - d['start'] - .02)
        return b0 + (min(max(td, a0), a1) - a0) / max(a1 - a0, 1e-3) * (b1 - b0)
    except (AttributeError, KeyError, TypeError): return mac_dinh


def goi_y_xoay(TV, cn, m, t, k, phia_z=None, nguong=40):
    """HD-067: gợi ý SỐ để mặt m về ≤ nguong° so với máy: xoay máy quanh điểm ngắm theo bước 5°, lấy góc nhỏ nhất đạt (không lọt vạch trục phia_z nếu có).
    -> 'dịch máy Δx +1.2, Δz −0.8 (xoay −20° quanh điểm ngắm) → mặt 38°' hoặc '' khi không có góc nào đạt / không đo được dáng."""
    if 'tx' not in k: return ''
    try: d = TV.dang(cn, m, t); dau = [float(x) for x in d['dau']]; mat = [float(x) for x in d['mat']]
    except Exception: return ''
    ux, uz = float(k['x']) - float(k['tx']), float(k['z']) - float(k['tz'])
    def goc(x, z):
        u = [x - dau[0], float(k['y']) - dau[1], z - dau[2]]; lu, lf = math.sqrt(sum(a * a for a in u)) or 1, math.sqrt(sum(a * a for a in mat)) or 1
        return math.degrees(math.acos(max(-1, min(1, sum(a * b for a, b in zip(u, mat)) / lu / lf))))
    for a in range(5, 181, 5):
        for sg in (1, -1):
            r = math.radians(sg * a); x = float(k['tx']) + ux * math.cos(r) - uz * math.sin(r); z = float(k['tz']) + ux * math.sin(r) + uz * math.cos(r)
            if phia_z is not None and z <= phia_z: continue
            g = goc(x, z)
            if g <= nguong: return f'dịch máy Δx {x - float(k["x"]):+.1f}, Δz {z - float(k["z"]):+.1f} (xoay {sg * a:+d}° quanh điểm ngắm) → mặt {g:.0f}°'
    return ''


def khung_trong_shot(z, T, TV, kl, t):
    """M14: (tren, duoi) phần khung 9:16 trống ở tư thế máy kl, lúc t (may_nhap.khung_trong: khối bối cảnh không phải nền + khối chủ thể vật + người trong khung). None nếu thiếu dữ liệu khối."""
    k, q = z['k'], z['q']; kh = T.CANH[q['noi']].get('khoi')
    if kh is None or 'tx' not in k: return None
    bo = {b[0] for m in k['ct'] if m.startswith('vat:') for b in ten_vat(m, kh)}; hop = [tuple(b[2:8]) for b in kh if b[1] != 'nen' or b[0] in bo]; ng = []
    for m, v in z['trong'].items():
        if not v or m in T.PV.NHOM: continue
        try: d = TV.dang(q['n'], m, t); dx, dy, dz = (float(a) for a in d['dau']); ch = float(d['p'][1]) if d.get('p') is not None else dy - 4.4
        except Exception: continue
        ng.append((dx, dz, min(ch, dy - 1.), dy + .6))
    return MN.khung_trong((float(kl['x']), float(kl['y']), float(kl['z'])), (float(kl['tx']), float(kl['ty']), float(kl['tz'])), float(kl['fov']), hop, ng)


def chuyen_dong_may(k, n=11):
    """M16: (lia°, đi / khoảng cách ngắm, zoom tỉ lệ) lớn nhất của máy trong shot, đo 11 mốc theo LY.may_tai (keys hoặc p→p1)."""
    if 'tx' not in k: return None
    def tu(r):
        kl = LY.may_tai(k, r); return [float(kl[a]) for a in 'xyz'], [float(kl[a]) for a in ('tx', 'ty', 'tz')], float(kl.get('fov', k['fov']))
    p0, t0, f0 = tu(0.); v0 = _unit(_vec(p0, t0)); d0 = math.dist(p0, t0) or 1e-9; lia = di = zo = 0.
    for i in range(1, n):
        p, t, f = tu(i / (n - 1))
        lia = max(lia, math.degrees(math.acos(max(-1., min(1., _dot(v0, _unit(_vec(p, t))))))))
        di = max(di, math.dist(p0, p) / d0); zo = max(zo, abs(f - f0) / (f0 or 1e-9))
    return lia, di, zo


def shot_chet(z, T, TV):
    """M16 (SM-253): lời NẶNG khi máy đứng yên, không người lọt khung, shot ≥ CHET_GIAY; None khi đạt. Người nhỏ hơn M3_DAU_TOI_THIEU không tính là lọt khung."""
    k, s, q = z['k'], z['s'], z['q']
    if s['t1'] - s['t0'] < CHET_GIAY or 'tĩnh:' in k.get('ly', '').lower() or 'tinh:' in k.get('ly', '').lower(): return None
    cd = chuyen_dong_may(k)
    if cd is None or cd[0] >= CHET_LIA or cd[1] >= CHET_DI or cd[2] >= CHET_ZOOM: return None
    tg = (s['t0'] + s['t1']) / 2
    for m, v in z['trong'].items():
        if not v or m.startswith('vat:') or m in T.PV.NHOM: continue
        try: d = dau_luc(TV, q['n'], m, tg); f = co_dau_khung(k, d) if d else None
        except Exception: f = None
        if f is None or f >= M3_DAU_TOI_THIEU: return None
    return (f'máy đứng yên {s["t1"] - s["t0"]:.1f} s (lia {cd[0]:.1f}°, đi {cd[1]:.0%}, zoom {cd[2]:.0%}) mà không có người cử động trong khung — khung thành ảnh tĩnh. '
            f'Gợi ý: cho máy chạy (mau_may đẩy/lia/theo: lia ≥ {CHET_LIA:g}° hoặc đi ≥ {CHET_DI:.0%} khoảng cách ngắm hoặc zoom ≥ {CHET_ZOOM:.0%}), hoặc đưa người cử động vào khung; cố ý tĩnh thì ghi "tĩnh: <lý do>" trong lý do')


M18_NANG, M18_VUA = 3.5, 3.0   # shot dài hơn M18_NANG s mà lý do không có "tĩnh:" là NẶNG; hơn M18_VUA s là VỪA (SM-136, quyết định hội đồng ép nhịp 07/12)
M19_MIN_SHOT = 5               # đoạn ít shot hơn số này không xét nhịp


def shot_qua_dai(z):
    """M18: (mức, lời) khi shot dài quá (theo dope, không thì giờ đoán); None khi đạt. 'tĩnh:' trong lý do miễn cả hai mức."""
    k, s = z['k'], z['s']; d = dai_shot(s); ly = (k.get('ly') or '').lower()
    if 'tĩnh:' in ly or 'tinh:' in ly: return None
    if d > M18_NANG:
        return 'NANG', (f'shot dài {d:.1f} s (> {M18_NANG:g} s): một khung kéo dài làm phim chậm, nhịp cắt thiếu. '
                        f'Gợi ý: chia câu thành thêm dòng S ở chia_shot (⌈giây câu / 1,7⌉ shot), hoặc ghi "tĩnh: <lý do>" nếu cố ý giữ khung')
    if d > M18_VUA: return 'VUA', f'shot dài {d:.1f} s (> {M18_VUA:g} s): xem có nên chia thêm dòng S không'
    return None


def nhip_cat_doan(S, shot_trong=None, doan=None):
    """M19 (SM-136): nhịp cắt của đoạn (đo theo giờ giọng/dope, độ dài shot đầy đủ). shot_trong = tập số shot thuộc đoạn khoá (None = cả tập).
    doan = (a, b) giây: thời lượng dùng cho shot/phút = min(tổng độ dài shot, b − a) (shot giao biên đoạn không làm phình mẫu số). Đoạn < 60 s: NẶNG khi trung vị > 1,65 s, hoặc shot/phút < 33, hoặc có hơn 1 shot > 3 s. Đoạn ≥ 60 s: NẶNG khi trung vị > 1,5 s, TB > 1,65 s,
    % shot > 3 s > 5% hoặc shot/phút < 35. Đoạn dưới M19_MIN_SHOT shot không xét. -> lời NẶNG hoặc None."""
    ds = [dai_shot(z['s']) for z in S if shot_trong is None or z['s']['shot'] in shot_trong]; n = len(ds)
    if n < M19_MIN_SHOT: return None
    tong = sum(ds) or 1e-9; tb = tong / n; sd = sorted(ds); tv = sd[n // 2] if n % 2 else (sd[n // 2 - 1] + sd[n // 2]) / 2
    span = min(tong, doan[1] - doan[0]) if doan else tong; spm = round(60 * n / span, 6); tong_doan = span; dai3 = sum(1 for d in ds if d > 3.0); ly = []
    if tong_doan < 60:
        if tv > 1.65: ly.append(f'trung vị {tv:.2f} s > 1,65')
        if spm < 33: ly.append(f'{spm:.0f} shot/phút < 33')
        if dai3 > 1: ly.append(f'{dai3} shot > 3 s (tối đa 1)')
    else:
        if tv > 1.5: ly.append(f'trung vị {tv:.2f} s > 1,5')
        if tb > 1.65: ly.append(f'TB {tb:.2f} s > 1,65')
        if 100 * dai3 / n > 5: ly.append(f'{100 * dai3 / n:.0f}% shot > 3 s (tối đa 5%)')
        if spm < 35: ly.append(f'{spm:.0f} shot/phút < 35')
    if not ly: return None
    return (f'nhịp cắt chậm ({n} shot, {tong:.0f} s, TB {tb:.2f} s, trung vị {tv:.2f} s, {spm:.0f} shot/phút): ' + '; '.join(ly)
            + '. Bộ giải máy không thêm shot được: về chia_shot tăng số dòng S (⌈giây câu / 1,7⌉ shot mỗi câu)')


def la_shot_dau(S, i):
    """M17: shot thứ i là shot mở đầu tập hoặc shot đầu của một nơi mới (nơi khác shot liền trước)."""
    return i == 0 or S[i - 1]['q'].get('noi') != S[i]['q'].get('noi')


def shot_dau_tinh(z, S=None, i=0):
    """M17 (SM-254): lời NẶNG khi shot mở đầu (tập / nơi mới) có máy đứng yên (lia < CHET_LIA°, đi < CHET_DI, zoom < CHET_ZOOM), shot ≥ CHET_GIAY; None khi đạt hoặc không phải shot đầu. Miễn bằng 'tĩnh:' trong lý do."""
    if S is not None and not la_shot_dau(S, i): return None
    k, s = z['k'], z['s']; ly = k.get('ly', '').lower()
    if s['t1'] - s['t0'] < CHET_GIAY or 'tĩnh:' in ly or 'tinh:' in ly: return None
    cd = chuyen_dong_may(k)
    if cd is None or cd[0] >= CHET_LIA or cd[1] >= CHET_DI or cd[2] >= CHET_ZOOM: return None
    dau = 'mở đầu tập' if not i else f'mở đầu nơi {z["q"].get("noi")}'
    return (f'shot {dau} máy đứng yên {s["t1"] - s["t0"]:.1f} s (lia {cd[0]:.1f}°, đi {cd[1]:.0%}, zoom {cd[2]:.0%}): mở cảnh bằng khung tĩnh lặp lại mọi tập. '
            f'Gợi ý: mau_may dolly_in (đẩy vào ≥ {CHET_DI:.0%} khoảng cách ngắm) hoặc crane_down (hạ cần), hoặc ghi "tĩnh: <lý do>" nếu cố ý.')


def truc_canh(S, T, TV):
    """HD-066: trục theo CẢNH một lần: {nơi: dict(phia_z, cap={(a, b): dict(ben, shot_dau, doi=[shot đổi bên])}, qua_vach=[shot máy ≤ phia_z])} để đặt máy đúng bên ngay.
    ben = dấu bên của shot đầu tiên có cặp (a, b); doi = shot sau (không nhất thiết liền kề) có bên ngược. Chỉ mô tả, không đổi gì."""
    ra = {}
    for z in S:
        k, q = z['k'], z['q']; c = T.CANH[q['noi']]; r = ra.setdefault(q['noi'], dict(phia_z=c['phia_z'], cap={}, qua_vach=[]))
        if not (k['ct'] and all(m.startswith('vat:') for m in k['ct'])) and float(k['z']) <= c['phia_z']: r['qua_vach'].append(z['s']['shot'])
        vt = {}
        for m, t_ in z['trong'].items():
            if t_ and m not in T.PV.NHOM:
                try: d = TV.dang(q['n'], m, k['t'])['dau']; vt[m] = (float(d[0]), float(d[2]))
                except Exception: pass
        cap = sorted(vt)[:2]
        if len(cap) == 2:
            (ax, az), (bx, bz) = vt[cap[0]], vt[cap[1]]; sg = 1 if (bx - ax) * (float(k['z']) - az) - (bz - az) * (float(k['x']) - ax) > 0 else -1
            e = r['cap'].setdefault(tuple(cap), dict(ben=sg, shot_dau=z['s']['shot'], doi=[]))
            if sg != e['ben']: e['doi'].append(z['s']['shot'])
    return ra


class NguCanh:
    """gói mọi thứ luật máy cần (S, T, TV, SB, mien) để bộ dò/giải gọi kiem / kiem_shot mà không tự nạp lại."""
    def __init__(self, S, T, TV, mien, SB): self.S, self.T, self.TV, self.mien, self.SB = S, T, TV, mien or {}, SB


def shot_can_dung(P, chi):
    """việc 1.2 giai đoạn 1: tập số shot phải dựng để luật máy của các shot chi ra đúng như khi dựng cả tập.
    Gồm shot liền trước mỗi shot chi (M13 cắt gần trùng, M17 shot đầu nơi, M2 cặp liền kề) và mọi shot cùng nơi đứng trước (M2 bên trục so với shot đầu cảnh)."""
    ds = [(int(s['shot']), q.get('noi')) for q in P['cau'] for s in q['shot']]; chi = {int(x) for x in chi}; can = set(chi)
    noi = {n for sh, n in ds if sh in chi}; cuoi = max(chi) if chi else -1
    for j, (sh, n) in enumerate(ds):
        if sh in chi and j: can.add(ds[j - 1][0])
        if n in noi and sh <= cuoi: can.add(sh)
    return can


def ngu_canh(S=None, T=None, TV=None, mien=None, SB=None, chi=None):
    """tạo O. Không truyền gì: nạp từ tập hiện tại (TAP): dope cuối, storyboard.dung, mục miễn của tap.json.
    chi = các số shot sẽ đo (--shot): chỉ dựng các shot cần cho chúng (shot_can_dung); O.S khi đó chỉ là một phần tập, chỉ dùng cho kiem(O, chi)."""
    if S is not None: return NguCanh(S, T, TV, mien, SB)
    _sy.path.insert(0, str(TAP))
    import storyboard as SB, phan_vai_the as T, thu_vai as TV
    f_dope = TAP / 'dope_sheet.json'   # dáng theo dope CUỐI như phát thử (thu_vai.ap_dope)
    if f_dope.exists(): TV.ap_dope(json.loads(f_dope.read_text(encoding='utf8')))
    mien = {}; f = TAP / 'tap.json'
    if f.exists(): mien = {(int(c['shot']), c['ma']): c for c in json.loads(f.read_text(encoding='utf8')).get('chap_nhan_may', [])}   # 02/12: chỉ mục hợp lệ (mien.py)
    import mien as _MI; mien = {k: c for k, c in mien.items() if _MI.chi_hop_le([c], TAP, 'chap_nhan_may')}
    S, _ = SB.dung(None if chi is None else shot_can_dung(T.P, chi)); return NguCanh(S, T, TV, mien, SB)


def kiem_shot(O, shot):
    """HD-077: MỘT hàm chấm một shot cho dung_may / giai_may / sua_mat_may / thang.py. -> [(mức, mã, lời)], mức NANG | VUA | CHAP_NHAN. Gồm M1..M8, M10, M13 và M11 (bố cục) của shot."""
    return [(x['muc'], x['ma'], x['loi']) for x in kiem(O, [shot]) if x['shot'] == shot]


def kiem(O, *a, shots=None):
    """kiem(O, shots=None) -> [dict(muc, ma, shot, cau, loi)]: luật máy đầy đủ (M1..M11, M13; thêm M9, M12 khi đo cả tập). shots: danh sách số shot cần đo (None = cả tập).
    Bản cũ kiem(S, T, TV, mien, SB) vẫn chạy (chỉ M1..M10, như trước, không M11/M12)."""
    if isinstance(O, NguCanh):
        if a: shots = a[0]
        ds = None if shots is None else {int(x) for x in shots}
        R = _kiem(O.S, O.T, O.TV, O.mien, O.SB, ds) + bo_cuc_m11(O.mien, ds)
        return R if ds is None else [x for x in R if x['shot'] in ds]
    S = O; T, TV, mien, SB = (list(a) + [None] * 4)[:4]
    return _kiem(S, T, TV, mien, SB, None if shots is None else {int(x) for x in shots})


def _kiem(S, T, TV, mien=None, SB=None, ds=None):
    """lõi của kiem. ds: tập số shot cần đo (None = cả tập); M2 vẫn xét cặp shot liền kề nên luôn tính dấu bên cho mọi shot."""
    R = []; mien = mien or {}; truoc = {}; dau_canh = {}; vat_truoc = None
    add = lambda mu, ma, z, l: R.append(dict(muc=mu, ma=ma, shot=z['s']['shot'], cau=z['q']['n'], loi=l))
    def may_luc(k, s, t):   # máy chạy (p1/t1): đo ở đúng mốc của shot; máy đứng yên giữ k
        if k.get('may_p1') is None: return k
        return dict(k, **LY.may_tai(k, max(0., min(1., (t - s['t0']) / ((s['t1'] - s['t0']) or 1)))))
    for i_z, z in enumerate(S):
        vat_truoc = S[i_z - 1] if i_z else None
        k, q = z['k'], z['q']; c = T.CANH[q['noi']]; la_vat = bool(k['ct']) and all(m.startswith('vat:') for m in k['ct']); chon = ds is None or z['s']['shot'] in ds
        if chon and not la_vat and float(k['z']) <= c['phia_z'] and not SB.mot_nguoi_gan(q, z['s'], k, z['trong']):
            add('NANG', 'M1_truc_canh', z, f'máy ở z {float(k["z"]):.1f} ≤ vạch trục {c["phia_z"]} của cảnh {q["noi"]} — gợi ý: dời máy Δz ≥ {c["phia_z"] + .5 - float(k["z"]):+.1f} (z ≥ {c["phia_z"] + .5:g}) hoặc xoay máy sang phía mặt')
        vt = {}
        for m, t_ in z['trong'].items():
            if t_ and m not in T.PV.NHOM:
                try: d = TV.dang(q['n'], m, k['t'])['dau']; vt[m] = (float(d[0]), float(d[2]))
                except Exception: pass
        cap = sorted(vt)[:2]
        if len(cap) == 2:
            (ax, az), (bx, bz) = vt[cap[0]], vt[cap[1]]; sg = (bx - ax) * (float(k['z']) - az) - (bz - az) * (float(k['x']) - ax) > 0; kh = (q['noi'], tuple(cap))
            p = truoc.get(kh); d0 = dau_canh.setdefault(kh, (sg, z['s']['shot']))
            if chon and p and p[0] != sg and not la_vat:
                lx, lz = bx - ax, bz - az; ll = lx * lx + lz * lz or 1e-9; px, pz = float(k['x']) - ax, float(k['z']) - az; tt = (px * lx + pz * lz) / ll   # phản chiếu máy qua đường nối hai người (HD-067)
                gy = f'gợi ý: đặt máy cùng bên với shot {p[1]}, ví dụ lật qua đường nối: Δx {2 * (tt * lx - px):+.1f}, Δz {2 * (tt * lz - pz):+.1f}'
                if p[1] == z['s']['shot'] - 1: add('NANG', 'M2_doi_ben', z, f'đổi bên trục {cap[0]}–{cap[1]} so với shot {p[1]} — {gy}')
                elif d0[0] != sg: add('VUA', 'M2_doi_ben_canh', z, f'cảnh {q["noi"]}: bên trục {cap[0]}–{cap[1]} khác shot đầu cảnh {d0[1]} (cắt không liền kề; chỉ nên đổi bên khi có cớ: máy qua trục dần, người đổi chỗ) — {gy}')
            truoc[kh] = (sg, z['s']['shot'])
        if not chon: continue
        # K2a (06/12): M3/M3b đo MỌI cỡ có người, 3 mốc M3_MOC. Phạm vi CŨ (cận/trung, mốc đầu/cuối) giữ đúng định dạng + mức NẶNG cũ; phạm vi MỚI chỉ VỪA (KC-057): lên NẶNG khi do_bat_may cho thừa ≤ bắt thêm
        ng = [m for m in k['ct'] if not m.startswith('vat:') and m not in T.PV.NHOM and z['trong'].get(m)]; mot_ng = SB.mot_nguoi_gan(q, z['s'], k, z['trong'])
        m3b = {}   # m -> [(góc, nhãn, gợi ý, phạm vi cũ?)]
        for i, m in enumerate(ng):   # chủ thể chính ≤ 45° (SM-039); người thứ hai trong khung 2 người chỉ cần không quay lưng (≤ 90°, QĐ18)
            xs = SB.xoay_trong_shot(q, z['s'], m) >= 60   # người quay mặt ≥ 60° trong shot: mốc đầu là lúc quay vào (QĐ20)
            moi = []   # chủ thể chính lệch > 45° ở phạm vi mới: (góc, nhãn, gợi ý)
            co_cu = False
            for j_, r_ in enumerate(M3_MOC):
                cu = k['co'] in ('can', 'trung') and j_ in (0, len(M3_MOC) - 1)
                t = (z['s']['t0'] + .01 if j_ == 0 else z['s']['t1'] - .05) if cu else gio_dope(TV, q, z['s'], r_)   # phạm vi cũ giữ đúng giờ cũ
                nhan = 'đầu' if j_ == 0 else 'cuối' if j_ == len(M3_MOC) - 1 else 'giữa'; kl = may_luc(k, z['s'], t)
                if not cu:   # phạm vi mới: người quá nhỏ (đầu < M3_DAU_TOI_THIEU cao khung) thì bỏ; thiếu dữ liệu khung thì chỉ đo cận/trung
                    if 'tx' not in kl:
                        if k['co'] not in ('can', 'trung'): continue
                    else:
                        dau = dau_luc(TV, q['n'], m, t); f = co_dau_khung(kl, dau) if dau else None
                        if f is not None and f < M3_DAU_TOI_THIEU: continue
                g = goc_mat(TV, q['n'], m, t, kl)
                if g is None: continue
                if i == 0 and g > 45:
                    if cu:   # phạm vi cũ: mỗi mốc một dòng riêng, mức riêng (QĐ20: đầu của người quay vào chỉ VỪA)
                        vua = xs and j_ == 0; co_cu = True
                        gy = '' if vua else goi_y_xoay(TV, q['n'], m, t, kl, None if mot_ng else c['phia_z'])
                        add('VUA' if vua else 'NANG', 'M3_mat_xa_may', z, f'{m} mặt lệch máy {g:.0f}° ở {nhan} shot (≤ 45°)' + (' — người đang quay vào' if vua else '') + (' — gợi ý: ' + gy if gy else ''))
                    else: moi.append((g, nhan, goi_y_xoay(TV, q['n'], m, t, kl, None if mot_ng else c['phia_z'])))
                elif i and g > 90: m3b.setdefault(m, []).append((g, nhan, goi_y_xoay(TV, q['n'], m, t, kl, c['phia_z'], 90), cu))   # HD-058
            if moi and not co_cu:   # phạm vi mới: một dòng VỪA, góc + gợi ý của chính mốc lệch nhất (đã có dòng phạm vi cũ thì không lặp)
                g, nhan, gy = max(moi, key=lambda y: y[0])
                add('VUA', 'M3_mat_xa_may', z, f'{m} mặt lệch máy {g:.0f}° ở {nhan} shot (≤ 45°) (ngoài phạm vi cũ: báo, chưa chặn)' + (' — gợi ý: ' + gy if gy else ''))
        for m, ds_ in m3b.items():   # M3b: phạm vi cũ một dòng cho cả đầu và cuối shot (như trước); phạm vi mới chỉ VỪA, không lặp nếu đã có dòng cũ
            cu_ = [x for x in ds_ if x[3]]
            if cu_: g, nhan, gy, _ = max(cu_, key=lambda y: y[0]); ca = ' (đầu và cuối shot)' if len({x[1] for x in cu_}) > 1 else f' ở {nhan} shot'; muc = 'NANG' if g > M3B_NANG else 'VUA'
            else: g, nhan, gy, _ = max(ds_, key=lambda y: y[0]); ca = f' ở {nhan} shot'; muc = 'VUA'
            add(muc, 'M3b_quay_lung', z, f'{m} (người thứ hai) quay lưng máy {g:.0f}°{ca} (≤ 90°)' + ('' if cu_ else ' (ngoài phạm vi cũ: báo, chưa chặn)') + (' — gợi ý: ' + gy if gy else ''))
        fv = round(float(k['fov'])); ly = k.get('ly', '').lower()
        if fv not in KIT and 'tele' not in ly and 'ngoài kit' not in ly: add('VUA', 'M4_ngoai_kit', z, f'FOV {float(k["fov"]):g}° ngoài lens kit, chưa ghi lý do (cần chữ "tele" hoặc "ngoài kit" trong lý do)')
        moc = [(r_, gio_dope(TV, q, z['s'], r_)) for r_ in (0., .25, .5, .75, 1.)]   # 5 mốc đều trong shot theo dope cuối (người di chuyển, máy chạy); cùng giờ với phát thử
        daner = {}
        for r_, t_ in moc:   # M5: ống trống đo bằng may_nhap.che_chung (cùng hàm với phát thử); thiếu dữ liệu thì dùng chữ 'bị che' của máy nháp
            kl = dict(k, **LY.may_tai(k, r_)) if k.get('may_p1') is not None else k
            for x in che_shot(z, T, TV, kl, t_) or []: daner.setdefault(x, '' if r_ == 0 else (' (cuối shot)' if r_ == 1 else f' (khoảng {int(r_ * 100)}% shot)'))
        if 'tx' not in k: daner = {x: '' for x in k.get('loi', []) if x.startswith('bị che')}
        for x, nh in daner.items(): add('NANG', 'M5_ong_trong', z, x + nh)
        if k['co'] == 'rong' and 'tx' in k:   # M14: cỡ rộng trong khung dọc phải lấp chiều cao khung (trống trên hoặc dưới > 30% là máy quá xa)
            xau = None
            for r_, t_ in (moc[0], moc[2], moc[-1]):
                kl = dict(k, **LY.may_tai(k, r_)) if k.get('may_p1') is not None else k
                try: tg = khung_trong_shot(z, T, TV, kl, t_)
                except Exception: tg = None
                if tg and max(tg) > MN.TRONG_TOI_DA and (xau is None or max(tg) > max(xau[0])): xau = (tg, r_)
            if xau: add('NANG', 'M14_khung_trong', z, f'cỡ rộng khung dọc trống {"trên" if xau[0][0] >= xau[0][1] else "dưới"} {max(xau[0]):.0%} chiều cao khung (trên {xau[0][0]:.0%}, dưới {xau[0][1]:.0%}; ở {"đầu" if xau[1] == 0 else "cuối" if xau[1] == 1 else "giữa"} shot; chặn {MN.TRONG_TOI_DA:.0%}) — máy quá xa, người + nền thành dải mỏng giữa khung. Gợi ý: máy gần hơn / thấp hơn tới khi khối bối cảnh + người lấp ≥ 70% cao khung (may_nhap.lap_khung_rong)')
        l16 = shot_chet(z, T, TV)
        if l16: add('NANG', 'M16_shot_chet', z, l16)
        else:
            l17 = shot_dau_tinh(z, S, i_z)
            if l17: add('NANG', 'M17_shot_dau_tinh', z, l17)
        l18 = shot_qua_dai(z)
        if l18 and l18[0] == 'NANG': add('NANG', 'M18_shot_qua_dai', z, l18[1])
        elif l18: add('VUA', 'M18_shot_qua_dai', z, l18[1])
        for x in k.get('loi', []):
            if 'trục' in x: add('NANG', 'M1_truc_canh', z, x)
        ng = [m for m in k['ct'] if not m.startswith('vat:') and m not in T.PV.NHOM]
        if 'tx' in k and ng and k['co'] != 'dac_ta':
            for r_, t_ in (moc[0], moc[-1]):   # M7 cỡ đầu (SM-154), M8 máy sát đầu, M10 lề khung (SM-152); máy đứng yên chỉ đo đầu shot cho lề
                kl = dict(k, **LY.may_tai(k, r_)) if k.get('may_p1') is not None else k; nh = 'đầu' if r_ == 0 else 'cuối'
                dd = [(m, dau_luc(TV, q['n'], m, t_)) for m in ng]; dd = [(m, d) for m, d in dd if d]
                for i, (m, d) in enumerate(dd):
                    cam = (float(kl['x']), float(kl['y']), float(kl['z'])); kc = math.dist(cam, d)
                    if kc < MAY_DAU_TOI_THIEU: add('NANG', 'M8_may_sat_dau', z, f'máy cách đầu {m} {kc:.1f} stud ở {nh} shot (< {MAY_DAU_TOI_THIEU:g}, người là chủ thể không siêu cận)')
                    f = co_dau_khung(kl, d)
                    if f is not None and k['co'] in DAU_CO and i == 0:   # chủ thể chính; nhóm nhiều người chỉ chặn đầu quá to (người đứng xa trong nhóm thì đầu nhỏ là đúng)
                        lo, hi = DAU_CO[k['co']]; f *= 100
                        if f > hi * 1.1 or (f < lo * .9 and len(dd) == 1): add('NANG', 'M7_co_dau', z, f'đầu {m} chiếm {f:.0f}% khung ở {nh} shot, cỡ {k["co"]} cần {lo}–{hi}% (dung sai {lo * .9:.1f}–{hi * 1.1:.1f})')
                    if r_ == 0 or r_ == 1 and k.get('may_p1') is not None:
                        g = goc_mat_khung(kl, d)
                        if g:
                            cn, tm = g; gx, gy = (LE_X, LE_Y) if r_ == 0 else (LE_Y, LE_Y)
                            cung = max(abs(a) for a, _ in cn) > 1 or max(abs(b) for _, b in cn) > 1 or max(abs(tm[0]), abs(tm[1])) > .95
                            mem = max(abs(a) for a, _ in cn) > gx or max(abs(b) for _, b in cn) > gy
                            if cung or mem: add('NANG' if cung else 'VUA', 'M10_le_khung', z, f'mặt {m} ngoài lề khung ở {nh} shot (góc mặt x {max(abs(a) for a, _ in cn):.2f}, y {max(abs(b) for _, b in cn):.2f}; lề {gx}/{gy}, chặn cứng 1 / tâm đầu 0,95)')
        for m in k['ct']:
            if m in z['trong'] and not z['trong'][m]: add('NANG', 'M6_ngoai_khung', z, f'chủ thể {m} ngoài khung')
        g13 = cat_gan_trung(vat_truoc, z) if vat_truoc is not None else None   # HD-059: cặp cắt gần trùng (jump cut)
        if g13 is not None: add('VUA', 'M13_cat_gan_trung', z, f'shot {vat_truoc["s"]["shot"]}→{z["s"]["shot"]} cùng nơi, cùng cỡ {k["co"]}, máy chỉ đổi hướng {g13:.0f}° (< {GOC_CAT_TRUNG:g}°): đổi ≥ 2 bậc cỡ hoặc xoay máy ≥ {GOC_CAT_TRUNG:g}° quanh điểm ngắm')
    if ds is None and len(S) >= MIN_SHOT_TI_LE:   # M9 cấp tập: tỉ lệ cỡ cảnh theo SM-141
        dem = {}
        for z in S: dem[z['k']['co']] = dem.get(z['k']['co'], 0) + 1
        sai = [f'{a} {100 * dem.get(a, 0) / len(S):.0f}% (chuẩn {b}%)' for a, b in TI_LE_CO.items() if abs(100 * dem.get(a, 0) / len(S) - b) > LECH_TI_LE]
        if sai: R.append(dict(muc='NANG', ma='M9_ti_le_co', shot=0, cau=0, loi='tỉ lệ cỡ cảnh lệch SM-141 quá ±' + str(LECH_TI_LE) + ' điểm: ' + '; '.join(sai) + f' ({len(S)} shot)'))
    if ds is None:   # M19 cấp đoạn (chỉ cả lượt đo, không --shot): tự lọc theo đoạn khoá, không dùng loc_doan vì hàm đó giữ mọi dòng shot 0
        try: import gio_shot as _GS; st = _GS.shot_doan(TAP); dk = _GS.doan_khoa(TAP)
        except Exception: st = dk = None
        l19 = nhip_cat_doan(S, st, dk)
        if l19: add('NANG', 'M19_nhip_cat_doan', dict(s=dict(shot=0), q=dict(n=0)), l19)
    if ds is None:   # M15 cấp tập (SM-250, chỉ VỪA): FOV một màu ở đoạn ngắn, một độ cao máy, đối thoại không qua vai
        try:
            _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent / 'bo_cuc')); import bo_cuc as _BC, kiem_bo_cuc as _KB
            kho, tc = _BC.nap_kho(), _KB.bo_cuc_cau(TAP)
        except Exception: kho, tc = None, {}
        R += kiem_m15(S, T, TV, tc, kho)
    for x in R:
        c = mien.get((x['shot'], x['ma']))
        if c and x['muc'] == 'NANG': x.update(muc='CHAP_NHAN', ly_do=c.get('ly_do', ''), chot=c.get('chot', ''))
    return R


M15_FOV_TRAN = .75; M15_DOAN = (8, 19); M15_CAO_TL = .95; M15_CAO_LECH = .6; M15_CAO_MIN = 12; M15_DT_MIN = 3   # SM-250 (VỪA)


def la_qua_vai(z, theo_cau=None, kho=None):
    """shot qua vai? True/False khi có mã mẫu bố cục (ô bo_cuc / b3/bo_cuc_cau.json / mau_may) tra được trong kho; True nếu lý do ghi 'qua vai'/'OTS'; None = không nhận được chắc chắn."""
    k, s, q = z['k'], z['s'], z.get('q') or {}
    ma = k.get('bo_cuc') or s.get('bo_cuc') or z.get('bo_cuc') or ((theo_cau or {}).get(q.get('n')) or {}).get('mau')
    if ma and kho:
        try:
            _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent / 'bo_cuc')); import bo_cuc as _BC
            m = _BC.mau_theo_ma(ma, kho)
            if m: return 'ots' in m.get('ten', '').lower() or 'qua vai' in m.get('ten', '').lower()
        except Exception: pass
    mm = k.get('mau_may'); mm = mm.get('van_kinh') if isinstance(mm, dict) else mm
    txt = ((k.get('ly') or '') + ' ' + str(mm or '')).lower()
    if 'qua vai' in txt or 'ots' in txt or 'over-shoulder' in txt: return True
    return None


def kiem_m15(S, T, TV, theo_cau=None, kho=None):
    """M15 đa dạng máy cả tập (SM-250, chỉ VỪA): (a) đoạn 8–19 shot có người mà một FOV > 75%; (b) ≥ 95% shot có người cùng bậc cao máy (|y máy − y mắt| < 0,6) khi tập ≥ 12 shot;
    (c) ≥ 3 câu đối thoại hai người mà 0 shot qua vai (không nhận được shot qua vai thì ghi CHƯA ĐO). -> [dict(muc, ma, shot=0, cau=0, loi)]."""
    R = []; add = lambda l: R.append(dict(muc='VUA', ma='M15_da_dang_may', shot=0, cau=0, loi=l))
    ng = lambda z: [m for m in z['k'].get('ct', []) if not m.startswith('vat:') and m not in T.PV.NHOM]
    P = [z for z in S if ng(z)]; n = len(P)
    if M15_DOAN[0] <= n:   # (a) tập 8–19 shot xét cả tập; tập dài hơn xét cửa sổ 19 shot liền (M9 lo tỉ lệ cỡ cảnh, M15 lo FOV)
        w = min(n, M15_DOAN[1]); xau = None
        for i in range(n - w + 1):
            dem = {}
            for z in P[i:i + w]: f = round(float(z['k']['fov'])); dem[f] = dem.get(f, 0) + 1
            f, c = max(dem.items(), key=lambda a: a[1])
            if c / w > M15_FOV_TRAN and (xau is None or c / w > xau[2]): xau = (f, i, c / w, c)
        if xau: add(f'FOV {xau[0]}° chiếm {xau[3]}/{w} shot có người ({xau[2]:.0%} > {M15_FOV_TRAN:.0%}, đoạn từ shot {P[xau[1]]["s"]["shot"]}): đoạn ngắn chỉ một ống kính (SM-250a)')
    if n >= M15_CAO_MIN:   # (b) một độ cao cho cả phim
        dem = {'cung': 0, 'do': 0}
        for z in P:
            k = z['k']; d = dau_luc(TV, z['q']['n'], ng(z)[0], k.get('t', z['s'].get('t0', 0)))
            if d is None: continue
            dem['cung' if abs(float(k['y']) - d[1]) < M15_CAO_LECH else 'do'] += 1
        tong = dem['cung'] + dem['do']
        if tong >= M15_CAO_MIN and dem['cung'] / tong >= M15_CAO_TL: add(f'{dem["cung"]}/{tong} shot có người ({dem["cung"] / tong:.0%} ≥ {M15_CAO_TL:.0%}) cùng một bậc cao máy (|y máy − y mắt| < {M15_CAO_LECH:g} stud): một độ cao cho cả phim (SM-250b)')
    cau = {}   # (c) câu có ≥ 2 người (hợp các shot của câu)
    for z in S: cau.setdefault(z['q']['n'], set()).update(ng(z))
    hai = [c for c, v in cau.items() if len(v) >= 2]
    if len(hai) >= M15_DT_MIN:
        kq = [la_qua_vai(z, theo_cau, kho) for z in S]
        if any(x is True for x in kq): pass
        elif not any(x is False for x in kq): add(f'{len(hai)} câu hai người nhưng CHƯA ĐO shot qua vai (không có mã mẫu bố cục tra được, lý do không ghi qua vai) (SM-250c)')
        else: add(f'{len(hai)} câu đối thoại hai người mà 0 shot qua vai (SM-250c)')
    return R


def bo_cuc_m11(mien=None, shots=None):
    """M11 bố cục nhân vật 9:16 (tools/phim/bo_cuc, kiểm v2 I.1.2.t 05/12) trên <tập>/layout.json + dáng Thử vai: BC1 che mặt, BC1c người lạ che, BC2/3 gần–xa,
    BC3c ngoài khung, BC4 thẳng hàng máy, BC5 qua vai rộng, BC6 dải chữ; mẫu của shot (ô bo_cuc) cho biết che/chạm cố ý. Cấp tập (M12, chỉ VỪA): nối giật, lặp, tỉ lệ người so Rô.
    -> [dict(muc, ma, shot, cau, loi)]; miễn theo (shot, 'M11_bo_cuc') như mọi M-luật."""
    try:
        _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent / 'bo_cuc')); import kiem_bo_cuc as KB
        if not (TAP / 'layout.json').exists(): return []
        R = [dict(muc='NANG' if x['muc'] == 'NANG' else 'VUA', ma='M11_bo_cuc', shot=x['shot'], cau=x['cau'], loi=f"{x['ma']}: {x['loi']}" + (f" [mẫu {x['mau']}]" if x.get('mau') else '')) for x in KB.kiem_hinh(KB.hinh_tap(TAP, set(shots) if shots else None))]
        if not shots: R += [dict(muc='VUA', ma='M12_bo_cuc_tap', shot=x['shot'], cau=0, loi=f"{x['ma']}: {x['loi']}") for x in KB.kiem_ca_tap(KB.doc_layout(TAP)) if x['ma'] != 'BT1_noi_giat']   # BT1 (cắt giật) nay là M13 ở luat_may, không báo hai lần
    except Exception as e:   # KC-054: không đo được KHÔNG phải qua — trả một mục NẶNG để cổng chặn, không im lặng
        print('  M11 bố cục: không chạy được —', e)
        return [dict(muc='NANG', ma='M11_bo_cuc', shot=0, cau=0, loi=f'M11 không đo được (bố cục chưa kiểm): {type(e).__name__}: {e}')]
    for x in R:
        c = (mien or {}).get((x['shot'], x['ma']))
        if c and x['muc'] == 'NANG': x.update(muc='CHAP_NHAN', ly_do=c.get('ly_do', ''), chot=c.get('chot', ''))
    return R


def layout(S, T):
    """layout.json khuôn SM-022, sinh từ máy đã chốt (không chép tay)."""
    ra = []
    for z in S:
        k, s, q = z['k'], z['s'], z['q']
        ra.append(dict(shot=s['shot'], cau=q['n'], t0_ms=round(s['t0'] * 1000), t1_ms=round(s['t1'] * 1000), noi=q['noi'], co=k['co'], lens=k['co'], fov=round(float(k['fov']), 2),
                       may=dict(p=[round(float(k[a]), 2) for a in 'xyz'], t=[round(float(k[a]), 2) for a in ('tx', 'ty', 'tz')], chay=k.get('cd', '')),
                       trong_khung=[m for m, v in z['trong'].items() if v], chu_the=k['ct'], ly_do=k.get('ly', '')))
        if k.get('may_p1') is not None: ra[-1]['may'].update(p1=[round(float(a), 2) for a in k['may_p1']], t1=[round(float(a), 2) for a in k['may_t1']])   # máy chạy (SM-022): giữ p1/t1 của layout.json
        if k.get('may_keys') and LY._keys_hop(k['may_keys'], (k['x'], k['y'], k['z']), (k['tx'], k['ty'], k['tz']), k.get('may_p1'), k.get('may_t1')):   # máy nhiều key (mẫu máy SM-210)
            ra[-1]['may']['keys'] = [dict(r=x['r'], p=[round(float(a), 2) for a in x['p']], t=[round(float(a), 2) for a in x['t']], fov=round(float(x['fov']), 2)) for x in k['may_keys']]
    return ra


def ghi_ket_qua(o, R, lay, nhap=False):
    """ghi luat.json + layout.json vào thư mục o. nhap=True (máy tự tính --nhap, không phải layout.json 6L): mọi dòng gắn "nhap": true, thêm dòng NHAP,
    layout.json có "nhap": true, in cảnh báo: kiem_moc coi là trượt, không tính cổng 6L."""
    o = _pl.Path(o); o.mkdir(parents=True, exist_ok=True); d = dict(shots=lay)
    if nhap:
        print(NHAP); R = [dict(x, nhap=True) for x in R] + [dict(muc='NHAP', ma='nhap', shot=0, cau=0, loi=NHAP, nhap=True)]; d['nhap'] = True
    (o / 'luat.json').write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8')
    (o / 'layout.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8')


def doi_chung():
    """luật phải bắt được lỗi cài sẵn."""
    class _T: CANH = {'A': dict(phia_z=0)}; PV = type('p', (), {'NHOM': {}})
    class _TV:
        @staticmethod
        def dang(cn, m, t): return dict(dau=(0, 4, 0) if m == 'X' else (4, 4, 0), mat=(0, 0, 1))
    z = lambda i, x, zz, fov=30, loi=(), tr=None: dict(s=dict(shot=i, t0=0, t1=1), q=dict(n=1, noi='A'), trong=tr or {'X': True}, k=dict(x=x, y=4, z=zz, t=.01, co='can', fov=fov, ct=['X'], loi=list(loi), ly=''))
    class _SB:
        mot_nguoi_gan = staticmethod(lambda q, s, k, tr=None: False); xoay_trong_shot = staticmethod(lambda q, s, m: 0)
    ma = lambda S: {x['ma'] for x in kiem(S, _T, _TV, None, _SB)}
    zk = lambda i, zz, co, fov, ly='': dict(s=dict(shot=i, t0=0, t1=1), q=dict(n=1, noi='A', vai=[]), trong={'X': True}, k=dict(x=0, y=4, z=zz, tx=0, ty=4, tz=0, t=.01, co=co, fov=fov, ct=['X'], loi=[], ly=ly))   # máy có điểm ngắm: đo cỡ đầu / khoảng cách
    return [('sạch thì im', not ma([z(0, 0, 6)])), ('qua trục', 'M1_truc_canh' in ma([z(0, 0, -6)])), ('mặt quay đi', 'M3_mat_xa_may' in ma([z(0, 6, 1)])),
            ('ngoài kit', 'M4_ngoai_kit' in ma([z(0, 0, 6, fov=37)])), ('bị che', 'M5_ong_trong' in ma([z(0, 0, 6, loi=['bị che: NHA'])])),
            ('đổi bên', 'M2_doi_ben' in ma([z(0, 2, 6, tr={'X': True, 'Y': True}), z(1, 2, -6, tr={'X': True, 'Y': True})])),
            ('ngoài khung', 'M6_ngoai_khung' in ma([z(0, 0, 6, tr={'X': False})])),
            ('đầu quá to', 'M7_co_dau' in ma([zk(0, 4, 'can', 30)])), ('máy sát đầu', 'M8_may_sat_dau' in ma([zk(0, 4, 'trung', 45)])),
            ('cỡ đúng thì im', not ma([zk(0, MN.khoang_dau('can', 30), 'can', 30)]) & {'M7_co_dau', 'M8_may_sat_dau', 'M10_le_khung'}),
            ('chữ fov không tắt M4', 'M4_ngoai_kit' in {x['ma'] for x in kiem([z(0, 0, 6, fov=37)], _T, _TV, None, _SB)} and 'M4_ngoai_kit' not in {x['ma'] for x in kiem([dict(z(0, 0, 6, fov=37), k=dict(z(0, 0, 6, fov=37)['k'], ly='tele FOV hẹp'))], _T, _TV, None, _SB)})]


def main():
    """python luat_may.py --tap <tập> [-v] [--shot 12,13]. Mặc định in gọn (HD-014): đối chứng, dòng tổng + bảng đếm, từng dòng NẶNG; VỪA / chấp nhận ghi ở kiem/may/luat.json (-v in đủ).
    --shot: chỉ đo các shot đó, KHÔNG ghi luat.json / layout.json (kết quả một phần). --khong-ghi: đo cả tập, không ghi file."""
    a = _sy.argv; kv = '-v' in a; chi = None
    if '--shot' in a: j = a.index('--shot'); chi = [int(x) for x in a[j + 1].split(',') if x.strip()]
    dc = doi_chung(); print('đối chứng luật máy', sum(b for _, b in dc), '/', len(dc), [t for t, b in dc if not b])
    O = ngu_canh(chi=chi); S, T, SB = O.S, O.T, O.SB
    R = kiem(O, chi); dem = {}
    for x in R: dem[x['ma']] = dem.get(x['ma'], 0) + 1
    n = sum(x['muc'] == 'NANG' for x in R); nv = sum(x['muc'] == 'VUA' for x in R)
    print(f'luật máy 6L: {len(S) if chi is None else len(chi)} shot, {n} NẶNG, {nv} vừa, {sum(x["muc"] == "CHAP_NHAN" for x in R)} chấp nhận', dem)
    for x in R:
        if kv or x['muc'] == 'NANG': print(f'  {x["muc"]} shot {x["shot"]} (câu {x["cau"]}) {x["ma"]} — {x["loi"]}')
    if not kv and nv: print(f'  ({nv} dòng VỪA ghi ở kiem/may/luat.json; thêm -v để in đủ)')
    if chi is None and '--khong-ghi' in a: print('  (--khong-ghi: không ghi luat.json / layout.json; dùng cho hoi_quy_luat.py)')
    elif chi is None: ghi_ket_qua(TAP / 'kiem/may', R, layout(S, T), nhap=SB.nguon_may() is None)
    else: print('  (--shot: đo một phần, không ghi luat.json)')
    _sy.exit(1 if n or not all(b for _, b in dc) else 0)


if __name__ == '__main__': main()
