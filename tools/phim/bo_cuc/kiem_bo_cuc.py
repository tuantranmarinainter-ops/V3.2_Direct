"""Kiểm bố cục nhân vật trên layout.json của một tập (I.1.2.t, v2 05/12). CHỈ ĐỌC tập.
  python -I -X utf8 -B tools/phim/bo_cuc/kiem_bo_cuc.py --tap <thư mục tập> [--ra <file.json>] [--shot 52,62] [--xuat-hinh <file.json>]
Ngoài khung (BC3c) chỉ chấm ở mốc giữa (người đi vào/ra khung đầu-cuối shot là đúng ý).
Chỗ đứng + hướng mặt: dáng R6 thật của Thử vai (thu_vai.dang, cùng nguồn với luat_may) ở 3 mốc mỗi shot (đầu, giữa, cuối).
Người xét: mọi vai của câu (thu_vai.vais); chủ thể = ô chu_the của shot (đòi thấy mặt, đầu trong khung), người trong ô trong_khung chỉ đòi không bị che mặt. Máy: may.keys (mẫu máy) hoặc p/t tĩnh.
Mẫu bố cục của shot: ô `bo_cuc` (mã BC-xxx hoặc B01–B14) trong layout.json, không có thì lấy theo câu ở <tập>/b3/bo_cuc_cau.json (goi_y_cho.py).
  Mẫu cho biết: chạm cố ý (an_ui), che cố ý (che_y), cự ly riêng (cu_ly).
Luật từng khung: bo_cuc.kiem_khung (BC1 che, BC2 gần, BC3 xa, BC4 thẳng hàng, BC5 OTS, BC6 dải chữ).
Luật cả tập (shot 0, chỉ báo VỪA, không chặn): BT1_noi_giat hai shot liền cùng nơi cùng cỡ mà máy đổi hướng < 30° (luật nối: đổi ≥ 2 bậc cỡ hoặc ≥ 30°);
  BT2_ti_le_nguoi tỉ lệ shot 1 / 2 / 3+ người lệch Rô (48/21/11, phần còn lại cảnh/đồ vật) quá 20 điểm (tập ≥ 20 shot); BT3_lap_lai 3 shot liền cùng cỡ + cùng số người.
Mã ra 1 khi còn NẶNG. Mặc định ghi logs/bo_cuc_916/<tên tập>.json (không ghi vào thư mục tập).
--xuat-hinh: ghi hình học đã đo (máy + người ở 3 mốc) ra file để làm mẫu đối chứng cho test (kiem_hinh đọc lại được, không cần thư mục tập)."""
import json, math, pathlib, sys
_DAY = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(_DAY), str(_DAY.parent)]
import bo_cuc as B

MOC = (0.02, .5, .98)
RO = {'1': 48, '2': 21, '3+': 11}
LECH_RO = 20
THU_TU_CO = ['rong', 'toan', 'trung', 'can', 'dac_ta']


def may_luc(m, r):
    """máy ở mốc r: theo keys (r, p, t, fov) nếu có, không thì p/t tĩnh."""
    ks = m.get('keys')
    if not ks: return dict(p=m['p'], t=m['t'], fov=m.get('fov', 45))
    ks = sorted(ks, key=lambda k: k['r']); j = 0
    while j < len(ks) - 2 and ks[j + 1]['r'] <= r: j += 1
    a, b = ks[j], ks[min(j + 1, len(ks) - 1)]; w = 0 if b['r'] <= a['r'] else min(1, max(0, (r - a['r']) / (b['r'] - a['r'])))
    li = lambda u, v: [u[i] + (v[i] - u[i]) * w for i in range(3)]
    return dict(p=li(a['p'], b['p']), t=li(a['t'], b['t']), fov=a['fov'] + (b['fov'] - a['fov']) * w)


def doc_layout(tap):
    L = json.loads((pathlib.Path(tap) / 'layout.json').read_text(encoding='utf8'))
    ds = L['shots'] if isinstance(L, dict) else L
    try:
        import layout as _LY   # HD-079: gộp layout_sua/<shot>.json như layout.doc
        return _LY.tron_sua(tap, ds)
    except ImportError: return ds


def bo_cuc_cau(tap):
    f = pathlib.Path(tap) / 'b3' / 'bo_cuc_cau.json'
    try: return {int(k): v for k, v in json.loads(f.read_text(encoding='utf8')).items()}
    except (OSError, ValueError): return {}


def mau_shot(s, theo_cau, kho):
    ma = s.get('bo_cuc') or (theo_cau.get(s['cau']) or {}).get('mau')
    return B.mau_theo_ma(ma, kho) if ma else None


def hinh_tap(tap, chi_shot=None):
    """-> [dict(shot, cau, co, mau, moc=[dict(r, may, nguoi)])] hình học đo từ dáng Thử vai (cần --tap đã đặt cho thu_vai)."""
    import thu_vai as TV   # tap.py đọc sys.argv / PHIM_TAP
    kho = B.nap_kho(); tc = bo_cuc_cau(tap); ra = []
    for s in doc_layout(tap):
        if chi_shot and s['shot'] not in chi_shot: continue
        c = s['cau']
        try: vs = [v for v in TV.vais(c)]
        except Exception: continue
        tk = {v for v in s.get('trong_khung', []) if not str(v).startswith('vat:')}
        ct = {v for v in s.get('chu_the', []) if not str(v).startswith('vat:')}
        if not tk | ct or not vs: continue
        t0, t1 = s['t0_ms'] / 1000, s['t1_ms'] / 1000; m = dict(s['may'], fov=s['may'].get('fov', s.get('fov', 45)))
        mau = mau_shot(s, tc, kho); moc = []
        def gio(r, t0=t0, t1=t1, s=s, c=c):   # cùng giờ dáng với M6/M10 và phát thử (luat_may.gio_dope theo dope cuối); trước đây lấy t0_ms thô -> đầu người lệch 3–17 stud giữa hai luật
            try:
                import luat_may as _LM
                return _LM.gio_dope(TV, dict(n=c), dict(shot=s['shot'], t0=t0, t1=t1), r)
            except Exception: return t0 + r * (t1 - t0)
        for r in MOC:
            t = gio(r); ng = []
            for v in vs:
                try: d = TV.dang(c, v, t)
                except Exception: continue
                ng.append(dict(vai=v, dau=[round(float(x), 4) for x in d['dau']], mat=[round(float(x), 4) for x in d['mat']], chu_the=v in ct, trong=v in tk))
            moc.append(dict(r=r, may=may_luc(m, r), nguoi=ng))
        ra.append(dict(shot=s['shot'], cau=c, co=s.get('co', 'trung'), noi=s.get('noi'), mau=mau and dict(ma=mau['ma'], cu_ly=mau.get('cu_ly'), cham='an_ui' in mau['tuong_tac'], che_y=mau.get('che_y', False)), moc=moc))
    return ra


def kiem_hinh(H):
    """luật từng khung trên hình học của hinh_tap -> [lỗi] (gộp 3 mốc, giữ mức nặng nhất mỗi mã + vai)."""
    R = []
    for h in H:
        mau = h.get('mau') or {}; gop = {}
        for mc in h['moc']:
            for x in B.kiem_khung(mc['may'], mc['nguoi'], h['co'], mau.get('cu_ly'), cham=mau.get('cham', False), che_y=mau.get('che_y', False)):
                if x['ma'] in ('BC3c_ngoai_khung', 'BC6_dai_chu') and mc['r'] != .5: continue   # đầu/cuối shot người đang đi vào/ra khung là đúng ý; chỉ chấm giữa shot
                k = (x['ma'], x['vai']); x['moc'] = mc['r']
                if k not in gop or (x['muc'] == 'NANG') > (gop[k]['muc'] == 'NANG'): gop[k] = x
        for x in gop.values(): R.append(dict(shot=h['shot'], cau=h['cau'], co=h['co'], mau=mau.get('ma'), **x))
    return R


def _huong(m):
    p, t = m['p'], m['t']; return math.atan2(t[2] - p[2], t[0] - p[0])


def kiem_ca_tap(S):
    """luật cả tập trên layout (list shot) -> [lỗi shot 0 hoặc shot sau của cặp], chỉ VỪA."""
    R = []; add = lambda shot, ma, loi: R.append(dict(shot=shot, cau=0, co=None, mau=None, ma=ma, muc='VUA', vai='', gia_tri=0, loi=loi))
    S = sorted(S, key=lambda s: s['t0_ms'])
    for a, b in zip(S, S[1:]):
        if a.get('noi') != b.get('noi') or a.get('co') != b.get('co'): continue
        try: g = abs(math.degrees((_huong(b['may']) - _huong(a['may']) + math.pi) % (2 * math.pi) - math.pi))
        except (KeyError, TypeError, IndexError): continue
        if g < 30: add(b['shot'], 'BT1_noi_giat', f"shot {a['shot']}→{b['shot']} cùng nơi, cùng cỡ {b.get('co')}, máy chỉ đổi hướng {g:.0f}°: đổi ≥ 2 bậc cỡ hoặc ≥ 30° để khỏi cắt giật")
    so = lambda s: len({v for v in s.get('chu_the', []) + s.get('trong_khung', []) if not str(v).startswith('vat:')})   # người thấy trong khung
    for a, b, c in zip(S, S[1:], S[2:]):
        if a.get('co') == b.get('co') == c.get('co') and so(a) == so(b) == so(c) and a.get('noi') == c.get('noi'):
            add(c['shot'], 'BT3_lap_lai', f"shot {a['shot']}, {b['shot']}, {c['shot']} cùng cỡ {c.get('co')} + cùng {so(c)} người: đổi cỡ, góc hoặc quan hệ")
    if len(S) >= 20:
        n = len(S); dem = {'1': 0, '2': 0, '3+': 0}
        for s in S:
            k = so(s)
            if k: dem['3+' if k >= 3 else str(k)] += 1
        lech = [f"{k} người {100 * v / n:.0f}% (Rô {RO[k]}%)" for k, v in dem.items() if abs(100 * v / n - RO[k]) > LECH_RO]
        if lech: add(0, 'BT2_ti_le_nguoi', 'tỉ lệ số người mỗi shot lệch Rô quá ±' + str(LECH_RO) + ' điểm: ' + '; '.join(lech) + f' ({n} shot)')
    return R


def kiem_tap(tap, chi_shot=None, ca_tap=True):
    R = kiem_hinh(hinh_tap(tap, chi_shot))
    if ca_tap and not chi_shot: R += kiem_ca_tap(doc_layout(tap))
    return R


def main():
    a = sys.argv; ra = xh = None; chi = None
    if '--ra' in a: i = a.index('--ra'); ra = a[i + 1]; del a[i:i + 2]
    if '--xuat-hinh' in a: i = a.index('--xuat-hinh'); xh = a[i + 1]; del a[i:i + 2]
    if '--shot' in a: i = a.index('--shot'); chi = {int(x) for x in a[i + 1].split(',')}; del a[i:i + 2]
    if '--tap' not in a: sys.exit('thiếu --tap <thư mục tập>')
    tap = pathlib.Path(a[a.index('--tap') + 1]).resolve()
    if not (tap / 'layout.json').exists(): print(f'thiếu {tap / "layout.json"}'); sys.exit(2)
    if xh:
        pathlib.Path(xh).write_text(json.dumps(hinh_tap(tap, chi), ensure_ascii=False), encoding='utf8', newline='\n'); print('hình ->', xh); return
    R = kiem_tap(tap, chi)
    goc = _DAY.parents[2]; f = pathlib.Path(ra) if ra else goc / 'logs/bo_cuc_916' / f'{tap.name}.json'
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps(R, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    nang = [x for x in R if x['muc'] == 'NANG']
    for x in R: print(f"{x['muc']:4} shot {x['shot']:3} câu {x['cau']:2} {x['ma']:16} {x['loi']}" + (f" [mẫu {x['mau']}]" if x.get('mau') else ''))
    print(f'== {len(R)} lỗi ({len(nang)} NẶNG) -> {f}')
    sys.exit(1 if nang else 0)


if __name__ == '__main__':
    main()
