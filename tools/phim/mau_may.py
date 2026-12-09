"""50 mẫu máy (V4.2 SM-210, 05 mục 12) bằng Python: 35 vận kính + 15 cơ vị, chuyển từ tools/plugin_ghi_chu/cam_mau.luau (Roblox Studio).
Dùng cho layout.json (khâu 4.3): sinh các key máy {r, p, t, fov} trong một shot để phát thử, storyboard, luật máy đọc được máy chạy nhiều key.
    DS                      -> {id: dict(ten, nhom, tg, tham_so mặc định)}   (đủ 50 id, đúng bảng SM-210)
    CAM_SM141               -> id không dùng trừ khi người dùng yêu cầu (SM-141)
    sinh(mau, may0, dai, vai_luc=None) -> (keys, ghi_chu)
        mau     = dict(co_vi=<id|None>, van_kinh=<id|None>, tham_so={tai, tg, dai, goc, fov, ease, bien, dr})
        may0    = (p, t, fov) máy đạo diễn đặt ở layout (dùng khi không có cơ vị)
        dai     = độ dài shot (giây); vai_luc(r) -> dict(p=tâm người (x,y,z), huong=(fx, fz) hướng mặt, cao=chiều cao stud) hoặc None
        keys    = [dict(r, p, t, fov)] r 0..1 theo shot, đã rải theo easing (nội suy tuyến tính giữa các key là đủ)
    Ném MauMayLoi khi id lạ, thiếu vai cho mẫu cần vai.
Giới hạn so với plugin: layout không có nghiêng khung (roll) nên dutch / dutch_roll / rung nghiêng của handheld chỉ thấy ở Roblox (ghi_chu báo).
Toạ độ stud, trục Roblox (Y lên). 1 m = 2,86 stud; SC = 4 x 2,86 như plugin."""
import math

SC = 4 * 2.86
KIT = (20, 30, 45, 65)   # SM-023 lens kit
CAM_SM141 = {'whip_pan', 'whip_tilt', 'dutch', 'dutch_roll', 'orbit_180', 'ascending_orbit', 'descending_orbit'}


class MauMayLoi(Exception):
    pass


def _vk(ten, tg, **p): return dict(ten=ten, nhom='van_kinh', tg=tg, tham_so=p)


DS = {
    'static_shot': _vk('Cố định', 2), 'tilt_up': _vk('Ngóc lên', 2, goc=12), 'tilt_down': _vk('Chúi xuống', 2, goc=12),
    'pan_left': _vk('Lia trái', 2, goc=12), 'pan_right': _vk('Lia phải', 2, goc=12),
    'crane_up': _vk('Cẩu lên', 2, dai=.8 * SC), 'crane_down': _vk('Cẩu xuống', 2, dai=.8 * SC),
    'truck_left': _vk('Trượt trái', 2, dai=.8 * SC), 'truck_right': _vk('Trượt phải', 2, dai=.8 * SC),
    'dolly_in': _vk('Đẩy vào', 2, dai=.8 * SC), 'dolly_out': _vk('Lùi ra', 2, dai=.8 * SC),
    'zoom_in': _vk('Zoom vào', 2, fov=12), 'zoom_out': _vk('Zoom ra', 2, fov=12), 'handheld_shot': _vk('Cầm tay', 2, bien=.04 * SC),
    'slider_reveal': _vk('Trượt hé lộ', 2, dai=1 * SC), 'foreground_wipe': _vk('Vật tiền cảnh quét', 2, dai=.8 * SC),
    'push_through': _vk('Xuyên qua', 1.2, dai=1.4 * SC, ease='ease-in'), 'whip_pan': _vk('Quất ngang', .7, goc=52, ease='ease-out'),
    'rack_focus': _vk('Đổi tiêu điểm', 2), 'crash_zoom': _vk('Zoom gấp', .7, fov=24, ease='ease-out'),
    'follow_tracking': _vk('Bám sau lưng', 2.4, dai=.8 * SC), 'leading_tracking': _vk('Bám trước mặt', 2.4, dai=.8 * SC),
    'profile_tracking': _vk('Bám cạnh', 2.4, dai=.8 * SC), 'orbit_180': _vk('Vòng 180°', 2.6, goc=180),
    'ascending_orbit': _vk('Vòng + lên', 2.6, goc=150, dai=.7 * SC), 'descending_orbit': _vk('Vòng + xuống', 2.6, goc=150, dai=.7 * SC),
    'aerial_establishing': _vk('Cảnh trên không', 2), 'fpv_flythrough': _vk('Bay FPV', 2.4), 'drone_dive': _vk('Lao xuống', 1.8),
    'pull_away': _vk('Kéo lên rời đi', 2), 'dolly_zoom': _vk('Vertigo', 2.4, fov=30), 'arc': _vk('Cung', 2.4, goc=60, dr=0),
    'dutch_roll': _vk('Nghiêng dần', 2, goc=15), 'whip_tilt': _vk('Quất dọc', .7, goc=40, ease='ease-out'),
    'pedestal_lock': _vk('Nâng máy, khoá nhìn', 2, dai=.8 * SC),
}
# cơ vị: (tên, fov, máy (x; cao; trước mặt) m, nhìn m, nghiêng °) với người 1,75 m — số của plugin / repo
CO_VI = {
    'current': ('Camera hiện tại', None, None, None, 0),
    'front-medium': ('Trước · trung', 50, (0, 1.2, 5), (0, 1.2, 0), 0), 'front-close': ('Trước · cận', 35, (0, 1.35, 2.6), (0, 1.35, 0), 0),
    'front-wide': ('Trước · toàn', 70, (0, 1.1, 7.5), (0, 1.1, 0), 0), 'side-follow': ('Cạnh · bám', 50, (4.81, 1.627, .848), (0, 1.2, 0), 0),
    'side-close': ('Cạnh · cận', 42, (3, 1.25, 0), (0, 1.25, 0), 0), 'back-medium': ('Sau · trung', 50, (0, 1.2, -5), (0, 1.2, 0), 0),
    'top-wide': ('Trên cao · toàn', 70, (0, 6.669, 3.969), (0, 1, 0), 0), 'forty-five': ('Chéo 45°', 50, (4.191, 4.622, 4.191), (0, 1, 0), 0),
    'low-angle': ('Góc thấp', 45, (0, .537, 3.195), (0, 1.7, 0), 0), 'low-wide': ('Góc thấp · rộng', 90, (0, .565, 2.844), (0, 1.6, 0), 0),
    'over-shoulder': ('Qua vai trái', 45, (-1.507, 1.641, 2.724), (.4, 1.35, 0), 0),
    'over-shoulder-right': ('Qua vai phải', 45, (1.507, 1.641, 2.724), (-.4, 1.35, 0), 0),
    'bird-eye': ('Mắt chim', 80, (0, 7.972, .697), (0, 0, 0), 0), 'dutch': ('Nghiêng', 50, (2.898, 1.642, 4.139), (0, 1.2, 0), 12),
}
for _k, _v in CO_VI.items(): DS[_k] = dict(ten=_v[0], nhom='co_vi', tg=0, tham_so={})
CAN_VAI = {'rack_focus', 'follow_tracking', 'leading_tracking', 'profile_tracking'} | (set(CO_VI) - {'current'})
_EASE = {'linear': None, 'ease-in': (.42, 0, 1, 1), 'ease-out': (0, 0, .58, 1), 'ease-in-out': (.42, 0, .58, 1)}


# ---------- toán vector ----------
def _c(a, b): return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])
def _cong(a, b, s=1.): return tuple(x + y * s for x, y in zip(a, b))
def _tru(a, b): return tuple(x - y for x, y in zip(a, b))
def _nhan(a, s): return tuple(x * s for x in a)
def _dai(a): return math.sqrt(sum(x * x for x in a))
def _don(a): n = _dai(a) or 1e-9; return tuple(x / n for x in a)


def _truc(p, t):
    """(nhìn f, phải, lên) của máy đặt ở p nhìn t (Roblox: phải = f x Y)."""
    f = _don(_tru(t, p)); ph = _c(f, (0, 1, 0))
    if _dai(ph) < 1e-6: ph = (1, 0, 0)
    ph = _don(ph); return f, ph, _c(ph, f)


def _yaw(v, a):
    """quay vector v quanh trục Y góc a (rad), chiều Roblox CFrame.Angles(0, a, 0): a > 0 là quay sang trái khi nhìn -Z."""
    c, s = math.cos(a), math.sin(a); return (v[0] * c + v[2] * s, v[1], -v[0] * s + v[2] * c)


def ease(ten, s):
    b = _EASE.get(ten or 'ease-in-out', _EASE['ease-in-out'])
    if b is None or s <= 0 or s >= 1: return min(1., max(0., s))
    x1, y1, x2, y2 = b
    bx = lambda u: 3 * (1 - u) ** 2 * u * x1 + 3 * (1 - u) * u * u * x2 + u ** 3
    lo, hi = 0., 1.
    for _ in range(40):
        m = (lo + hi) / 2
        if bx(m) < s: lo = m
        else: hi = m
    u = (lo + hi) / 2; return 3 * (1 - u) ** 2 * u * y1 + 3 * (1 - u) * u * u * y2 + u ** 3


def kit(fov):
    return min(KIT, key=lambda k: abs(k - fov))


# ---------- cơ vị ----------
def co_vi(id_, vai, fov0):
    """(p, t, fov, ghi_chu) của cơ vị quanh vai (vai_luc ở đầu shot). FOV ngoài lens kit đổi về kit (SM-141 / SM-023)."""
    if id_ not in CO_VI: raise MauMayLoi(f'cơ vị lạ: {id_}')
    ten, fov, vm, nm, nghieng = CO_VI[id_]
    if id_ == 'current': return None, None, fov0, ''
    if not vai: raise MauMayLoi(f'cơ vị {id_} cần vai (người được quay)')
    k = vai['cao'] / 1.75; f = _don((vai['huong'][0], 0, vai['huong'][1])); ph = _c(f, (0, 1, 0))
    G = (vai['p'][0], vai['p'][1] - vai['cao'] / 2, vai['p'][2])
    doi = lambda v: _cong(_cong(_cong(G, ph, -v[0] * k), (0, 1, 0), v[1] * k), f, v[2] * k)
    gc = [] if fov in KIT else [f'FOV {fov} của {id_} đổi về kit {kit(fov)}']
    if nghieng: gc.append(f'{id_} nghiêng {nghieng}° chỉ thấy ở Roblox (layout không có roll)')
    return doi(vm), doi(nm), float(kit(fov)), '; '.join(gc)


# ---------- vận kính ----------
def _tu_the_van_kinh(id_, P, p0, t0, f0, vai_luc):
    """hàm s (0..1, đã ease) -> (p, t, fov) cho vận kính id_, máy đầu (p0, t0, f0)."""
    f, ph, len_ = _truc(p0, t0); d0 = _dai(_tru(t0, p0)) or 1.
    muc = t0
    kc = d0
    dich = lambda v, khoa, dfov=0: (lambda s: (lambda q: (q, t0 if khoa else _cong(q, f, d0), f0 + dfov * s))(_cong(p0, v, s)))
    cuc_bo = lambda x, y, z: _cong(_cong(_nhan(ph, x), len_, y), f, z)

    def xoay(pitch, yaw):
        def g(s):
            v = f
            if pitch: a = math.radians(pitch) * s; v = _cong(_nhan(v, math.cos(a)), len_, math.sin(a))
            if yaw: v = _yaw(v, math.radians(yaw) * s)
            return p0, _cong(p0, v, d0), f0
        return g

    def vong(goc, dy=0., dr=0.):
        ra = _tru(p0, muc)
        def g(s):
            r = _yaw((ra[0], 0, ra[2]), math.radians(goc) * s); h = _dai(r)
            if h > 1e-3 and dr: r = _nhan(_don(r), max(h + dr * s, .5))
            q = (muc[0] + r[0], muc[1] + ra[1] + dy * s, muc[2] + r[2])
            return q, _cong(q, _yaw(f, math.radians(goc) * s), d0), f0   # Lua: CFrame(pos) * q * rotation gốc — xoay yaw, giữ pitch, không khoá tâm
        return g

    if id_ == 'static_shot': return lambda s: (p0, t0, f0)
    if id_ in ('tilt_up', 'tilt_down'): return xoay(P['goc'] * (1 if id_ == 'tilt_up' else -1), 0)
    if id_ in ('pan_left', 'pan_right'): return xoay(0, P['goc'] * (1 if id_ == 'pan_left' else -1))
    if id_ in ('whip_pan',): return xoay(0, -P['goc'])
    if id_ in ('whip_tilt',): return xoay(P['goc'], 0)
    if id_ in ('crane_up', 'crane_down'): return dich((0, P['dai'] * (1 if id_ == 'crane_up' else -1), 0), False)
    if id_ == 'pedestal_lock': return dich((0, P['dai'], 0), True)
    if id_ in ('truck_left', 'truck_right'): return dich(cuc_bo(P['dai'] * (-1 if id_ == 'truck_left' else 1), 0, 0), False)
    if id_ in ('slider_reveal', 'foreground_wipe'): return dich(cuc_bo(P['dai'], 0, 0), True)
    if id_ == 'dolly_in': return dich(cuc_bo(0, 0, min(P['dai'], kc * .8)), True)
    if id_ == 'dolly_out': return dich(cuc_bo(0, 0, -P['dai']), True)
    if id_ == 'push_through': return dich(cuc_bo(0, 0, P['dai']), False)
    if id_ in ('zoom_in', 'crash_zoom'): return lambda s: (p0, t0, f0 - P['fov'] * s)
    if id_ == 'zoom_out': return lambda s: (p0, t0, f0 + P['fov'] * s)
    if id_ == 'aerial_establishing': return dich(cuc_bo(.6 * SC, .5 * SC, -.25 * SC), True, 6)
    if id_ == 'drone_dive': return dich(cuc_bo(0, -.7 * SC, .8 * SC), True)
    if id_ == 'pull_away': return dich(cuc_bo(0, .7 * SC, -1 * SC), True, 8)
    if id_ in ('orbit_180', 'arc'): return vong(P['goc'], 0, P.get('dr', 0) if id_ == 'arc' else 0)
    if id_ == 'ascending_orbit': return vong(P['goc'], P['dai'])
    if id_ == 'descending_orbit': return vong(P['goc'], -P['dai'])
    if id_ == 'dutch_roll': return lambda s: (p0, t0, f0)
    if id_ == 'dolly_zoom':
        f1 = min(110., max(5., f0 + P['fov'])); hg = _don(_tru(p0, muc))
        def g(s):
            fv = f0 + (f1 - f0) * s; d = kc * math.tan(math.radians(f0) / 2) / math.tan(math.radians(fv) / 2)
            return _cong(muc, hg, d), muc, fv
        return g
    if id_ == 'handheld_shot':
        a = P['bien']; T = P['_tg']
        def g(s):
            t = s * T
            sn = lambda f1, f2, f3, phs: math.sin(t * f1 + phs) * .5 + math.sin(t * f2 + phs * 2) * .3 + math.sin(t * f3 + phs * 3) * .2
            off = cuc_bo(sn(1.3, 2.9, 5.1, .3) * a, sn(1.7, 3.3, 4.7, 1.1) * .5 * a, -sn(.9, 2.3, 4.1, 2.) * .35 * a)
            pt, yw = math.radians(sn(1.1, 2.7, 4.3, .7) * .8), math.radians(sn(.8, 2.1, 3.9, 1.9) * .8)
            v = _yaw(_cong(_nhan(f, math.cos(pt)), len_, math.sin(pt)), yw); q = _cong(p0, off)
            return q, _cong(q, v, d0), f0
        return g
    if id_ == 'rack_focus':
        dau = vai_luc(1.)
        tm = _cong(dau['p'], (0, 1, 0), dau['cao'] * .4)
        return lambda s: (p0, _cong(_nhan(t0, 1 - s), tm, s), f0)
    if id_ in ('follow_tracking', 'leading_tracking', 'profile_tracking'):
        v0 = vai_luc(0.); dy = p0[1] - v0['p'][1]; kc_ = max(_dai(_tru(p0, v0['p'])), P['dai'])
        def g(s):
            v = vai_luc(s); fw = _don((v['huong'][0], 0, v['huong'][1])); pr = _c(fw, (0, 1, 0))
            o = {'follow_tracking': _nhan(fw, -kc_), 'leading_tracking': _nhan(fw, kc_), 'profile_tracking': _nhan(pr, kc_)}[id_]
            q = (v['p'][0] + o[0], v['p'][1] + dy, v['p'][2] + o[2])
            return q, _cong(v['p'], (0, 1, 0), v['cao'] * .15), f0
        return g
    if id_ == 'fpv_flythrough':
        if not vai_luc or _dai(_tru(vai_luc(1.)['p'], vai_luc(0.)['p'])) < 1:
            return _tu_the_van_kinh('push_through', dict(DS['push_through']['tham_so'], **{k: v for k, v in P.items() if k == 'ease'}), p0, t0, f0, vai_luc)
        h = p0[1] - vai_luc(0.)['p'][1]; huong = _don(_tru(vai_luc(1.)['p'], vai_luc(0.)['p']))
        def g(s):
            a = _cong(vai_luc(s)['p'], (0, 1, 0), h); b = _cong(vai_luc(min(1., s + .1))['p'], (0, 1, 0), h)
            if _dai(_tru(b, a)) < .05: b = _cong(a, huong)
            return a, b, f0
        return g
    raise MauMayLoi(f'vận kính lạ: {id_}')


N_KEY = {'handheld_shot': 24, 'dolly_zoom': 12}


def sinh(mau, may0, dai, vai_luc=None):
    """keys [{r, p, t, fov}] (r 0..1 theo shot) và ghi chú. Xem docstring module."""
    mau = mau or {}; cv, vk = mau.get('co_vi'), mau.get('van_kinh'); ts = dict(mau.get('tham_so') or {})
    for i in (cv, vk):
        if i is not None and i not in DS: raise MauMayLoi(f'mẫu máy lạ: {i} (không có trong 50 mẫu SM-210)')
    if cv is not None and DS[cv]['nhom'] != 'co_vi': raise MauMayLoi(f'{cv} không phải cơ vị')
    if vk is not None and DS[vk]['nhom'] != 'van_kinh': raise MauMayLoi(f'{vk} không phải vận kính')
    for i in (cv, vk):
        if i in CAN_VAI and vai_luc is None: raise MauMayLoi(f'{i} cần vai (người được quay)')
    p0, t0, f0 = (tuple(float(x) for x in may0[0]), tuple(float(x) for x in may0[1]), float(may0[2]))
    gc = []
    if cv:
        p, t, fv, g = co_vi(cv, vai_luc(0.) if vai_luc else None, f0)
        if p is not None: p0, t0, f0 = p, t, fv
        if g: gc.append(g)
    if not vk: return [dict(r=0., p=p0, t=t0, fov=f0), dict(r=1., p=p0, t=t0, fov=f0)], '; '.join(gc)
    if vk == 'fpv_flythrough' and (not vai_luc or _dai(_tru(vai_luc(1.)['p'], vai_luc(0.)['p'])) < 1):
        vk = 'push_through'; ts = {k: v for k, v in ts.items() if k == 'tai'}; gc.append('fpv: vai không di chuyển, dùng push_through')   # Lua: gọi push_through với đủ tham số của nó
    P = dict(DS[vk]['tham_so']); P.update({k: v for k, v in ts.items() if v is not None})
    P.setdefault('ease', 'ease-in-out'); tg = float(P.get('tg', DS[vk]['tg'])); tai = float(P.get('tai', 0)); P['_tg'] = tg
    if vk in ('dutch_roll',): gc.append('nghiêng khung (roll) chỉ thấy ở Roblox')
    if vk == 'handheld_shot': gc.append('rung nghiêng (roll) chỉ thấy ở Roblox')
    if vk in CAM_SM141: gc.append(f'{vk} bị SM-141 cấm trừ khi người dùng yêu cầu')
    dai = max(float(dai), 1e-3)
    if tai >= dai: gc.append(f'tai {tai} ≥ độ dài shot {dai:.2f}: máy đứng yên'); return [dict(r=0., p=p0, t=t0, fov=f0), dict(r=1., p=p0, t=t0, fov=f0)], '; '.join(gc)
    if tai + tg > dai + .05: gc.append(f'mẫu dài {tg} s nhưng shot còn {dai - tai:.2f} s: máy dừng giữa chừng')
    vl = (lambda s: vai_luc(min(1., (tai + s * tg) / dai))) if vai_luc else None
    g = _tu_the_van_kinh(vk, P, p0, t0, f0, vl)
    lin = vk in ('handheld_shot', 'static_shot', 'follow_tracking', 'leading_tracking', 'profile_tracking', 'fpv_flythrough')   # bám vai: key theo giây thật (Lua bam/fpv)
    n = N_KEY.get(vk, 8); keys = []
    if tai > 0: keys.append(dict(r=0., p=p0, t=t0, fov=f0))
    for i in range(n + 1):
        tt = tai + tg * i / n
        if tt > dai + 1e-9: break
        s = i / n if lin else ease(P['ease'], i / n)
        q, t, fv = g(s); keys.append(dict(r=round(tt / dai, 4), p=q, t=t, fov=max(5., min(110., fv))))
    if keys[-1]['r'] < 1: keys.append(dict(keys[-1], r=1.))
    return keys, '; '.join(gc)


def noi_suy(keys, r):
    """(p, t, fov) ở mốc r theo keys (tuyến tính giữa key)."""
    r = min(1., max(0., r)); j = 0
    while j < len(keys) - 2 and keys[j + 1]['r'] <= r: j += 1
    a, b = keys[j], keys[min(j + 1, len(keys) - 1)]; w = 0. if b['r'] <= a['r'] else (r - a['r']) / (b['r'] - a['r'])
    w = min(1., max(0., w))
    return (tuple(x + (y - x) * w for x, y in zip(a['p'], b['p'])), tuple(x + (y - x) * w for x, y in zip(a['t'], b['t'])), a['fov'] + (b['fov'] - a['fov']) * w)
