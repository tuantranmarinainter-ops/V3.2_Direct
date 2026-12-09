"""Chụp "vàng" từ 6 máy chấm Python hiện tại cho dự án kiem_luau (bản Luau so khớp với vàng này).

  python -I -X utf8 tools/v32/kiem_luau/thu/chup_vang.py

Ra:
  thu/vang/<tên tập>/{b2,b3,b4,b8,km}.json  (nội dung = tệp kiem_<b>.json / km của máy Python, đúng từng byte)
  thu/vang/<tên tập>/b5.md                  (= <tên tập>_b5.md của kiem_b5)
  thu/vang/<tên tập>/ma.json                {b: mã thoát}
  thu/mau_chuoi.json                        {tên hàm: [[vào, ra], ...]} tính bằng chính hàm/mẫu Python
Không sửa mã cũ; máy chạy với --ra nên không ghi vào thư mục tập (kiểm bằng git status).
"""
import importlib.util, json, math, os, pathlib, re, shutil, subprocess, sys, time, unicodedata

HERE = pathlib.Path(__file__).resolve().parent
G = HERE.parents[3]                       # gốc dự án
VANG = HERE / 'vang'
TAP = {
    'b2': ['tap_rua_xe_c7_14_gon', 'tap_rua_xe_kb_moi_v32', '29.11 BAO TEST V3.2 RUA XE MOI'],
    'b3': ['tap_rua_xe_c7_14_gon', 'tap_rua_xe_kb_moi_v32', '29.11 BAO TEST V3.2 RUA XE MOI'],
    'b4': ['tap_rua_xe_c7_14_gon', '29.11 BAO TEST V3.2 RUA XE MOI'],
    'b8': ['tap_rua_xe_c7_14_gon', '29.11 BAO TEST V3.2 RUA XE MOI'],
    'km': ['tap_rua_xe_c7_14_gon', 'tap_rua_xe_kb_moi_v32'],
    'b5': ['tap_rua_xe_c7_14_gon', 'tap_rua_xe_kb_moi_v32'],
}
MAY = {'b2': 'tools/v32/kiem/kiem_b2.py', 'b3': 'tools/v32/kiem/kiem_b3.py', 'b4': 'tools/v32/kiem/kiem_b4.py',
       'b8': 'tools/v32/kiem/kiem_b8.py', 'km': 'tools/v32/km/kiem_km.py', 'b5': 'tools/kiem_kich_ban/kiem_b5.py'}


def chay(cmd):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8'] + cmd, cwd=str(G), capture_output=True, text=True, encoding='utf-8', errors='replace')
    return r.returncode, r.stdout, r.stderr


def chup_may():
    tat = sorted({t for v in TAP.values() for t in v})
    ma = {t: {} for t in tat}
    for b, ds in TAP.items():
        for t in ds:
            d = VANG / t
            d.mkdir(parents=True, exist_ok=True)
            phim = str((G / t).resolve())
            if b == 'km':
                cfg = G / t / 'km/cfg_km.json'
                if not cfg.exists():
                    # tập không có cfg_km.json: chạy đúng như cổng gọi -> mã 2 (LỖI ĐẦU VÀO), ghi nhận; rồi chạy lại với cfg của tập c7_14_gon (cùng dàn vai Toi/No/BanGai/Ti/CoMi)
                    rc0, o0, e0 = chay([MAY[b], '--phim', phim, '--ra', str(d / 'km.json')])
                    ma[t]['km_khong_cfg'] = rc0
                    print(f'{b:3} {t:35} không cfg_km.json -> mã thoát {rc0}: {o0.strip()[:120]}')
                    cfg = G / 'tap_rua_xe_c7_14_gon/km/cfg_km.json'
                    ma[t]['km_cfg_muon'] = 'tap_rua_xe_c7_14_gon/km/cfg_km.json'
                    rc, o, e = chay([MAY[b], '--phim', phim, '--cfg', str(cfg), '--ra', str(d / 'km.json')])
                else:
                    rc, o, e = chay([MAY[b], '--phim', phim, '--ra', str(d / 'km.json')])
            else:
                rc, o, e = chay([MAY[b], '--phim', phim, '--ra', str(d)])
            if b == 'b5':
                (d / f'{t}_b5.md').replace(d / 'b5.md')
            elif b != 'km':
                (d / f'kiem_{b}.json').replace(d / f'{b}.json')
            ma[t][b] = rc
            print(f'{b:3} {t:35} mã thoát {rc}' + (f'  stderr: {e.strip()[:200]}' if e.strip() else ''))
    for t in tat:
        (VANG / t / 'ma.json').write_text(json.dumps(ma[t], ensure_ascii=False, indent=1, sort_keys=True) + '\n', encoding='utf-8')


def nap(ten, duong, *chen):
    for c in chen:
        sys.path.insert(0, str(G / c))
    sp = importlib.util.spec_from_file_location(ten, G / duong)
    m = importlib.util.module_from_spec(sp)
    sys.modules[ten] = m
    sp.loader.exec_module(m)
    return m


def mau_chuoi():
    os.chdir(G)
    chung = nap('chung', 'tools/v32/kiem/chung.py')
    b2 = nap('kiem_b2', 'tools/v32/kiem/kiem_b2.py', 'tools/v32/kiem')
    b4 = nap('kiem_b4', 'tools/v32/kiem/kiem_b4.py', 'tools/v32/kiem')
    b5 = nap('kiem_b5', 'tools/kiem_kich_ban/kiem_b5.py', 'tools/kiem_kich_ban', 'tools/kho_kit')
    mc = sys.modules['mat_cam']
    lk = sys.modules['loi_kit']
    M = {}

    # ---- ascii_ten
    ten = ['Bạn gái', 'Đức Anh', 'Nguyễn Văn A', 'Trần Thị Bích Ngọc', 'đường-phố_01', 'Mẹ  Hằng', 'Ông Ba (cũ)', 'Thằng Tèo', 'ĐẶNG THÙY TRÂM',
           'chú Tư', 'Cô giáo-Lan', 'Lê Quý Đôn', 'Phương/Thảo', '  khoảng trắng  ', 'abc123', 'Xe_rửa 2', '', '---', 'Ơn Nghĩa', 'Ưu Tiên Ấy', 'đ', 'Đ',
           'Nguyễn Thị Minh Khai', 'Người Bán Hàng Rong', 'Bác Sĩ Hoàng']
    M['_ghi_chu_ascii_ten'] = 'chung.ascii_ten(s): đ->d, NFD bỏ dấu, tách [^A-Za-z0-9]+, hoa chữ đầu mỗi từ, nối liền; [vào, ra]'
    M['ascii_ten'] = [[s, chung.ascii_ten(s)] for s in ten]

    # ---- round (half-even, nhị phân float). [x, n]; n = null nghĩa round(x) trả int
    ca = [(0.5, None), (1.5, None), (2.5, None), (3.5, None), (-0.5, None), (-1.5, None), (0.49999, None), (2.675, 2), (1.005, 2), (0.285, 2), (0.125, 2),
          (0.375, 2), (2.5, 0), (0.5, 0), (1.45, 1), (0.15, 1), (0.25, 1), (0.35, 1), (7.0, 1), (0.0004999, 3), (0.12345, 3), (0.99995, 4), (1 / 3, 3), (2 / 3, 4),
          (0.0005, 3), (0.00005, 4), (12.34567, 2), (-2.675, 2), (3.0, 3), (1e-7, 3), (0.1 + 0.2, 3), (100.0, 1), (0.8, 3), (27.55, 1), (46.95, 1), (1.275, 2), (2.175, 2), (0.65, 1),
          (0.7249999, 2), (1.2349999, 3), (59.99995, 4)]
    M['_ghi_chu_round'] = 'round(x[,n]) Python (half-even trên giá trị nhị phân); [x, n] -> ra; n=null là round(x) trả số nguyên; ra là số JSON (float có thể in 7.0 -> 7.0)'
    M['round'] = [[[x, n], (round(x) if n is None else round(x, n))] for x, n in ca]

    # ---- f"{x:.Nf}"
    ca = [(2.5, 0), (0.5, 0), (1.5, 0), (3.5, 0), (2.675, 2), (1.005, 2), (0.285, 2), (0.125, 2), (0.375, 2), (0.1 + 0.2, 3), (1 / 3, 3), (2 / 3, 3), (0.0005, 3), (12.0, 1),
          (-0.0004, 3), (-0.0, 1), (7, 2), (0.9996, 3), (9.9995, 3), (1234.5678, 1), (0.0, 3), (45.0, 1), (15.0000000001, 1), (1e-9, 3), (-2.5, 0), (0.05, 1), (0.15, 1)]
    M['_ghi_chu_fmt_f'] = 'f"{x:.Nf}" Python; [[x, N], chuỗi]'
    M['fmt_f'] = [[[x, n], f'{x:.{n}f}'] for x, n in ca]

    # ---- f"{x:g}"
    ca = [3.0, 3.5, 0.1, 100.0, 1e6, 1e5, 123456.0, 1234567.0, 1e-5, 0.0001, 0.00001234, 17.2, 31.0, 0.1 + 0.2, 1 / 3, 120, 59.999999, 5.0, 60.04, 0.0, -0.0, 1e16, 2.5e-7, 123456.789, 0.5]
    M['_ghi_chu_fmt_g'] = 'f"{x:g}" Python (6 chữ số có nghĩa, bỏ số 0 cuối); [x, chuỗi]'
    M['fmt_g'] = [[x, f'{x:g}'] for x in ca]

    # ---- repr(float)
    ca = [3.0, 1.0, 0.1, 0.1 + 0.2, 1 / 3, 1e16, 1e-5, 100.0, 0.5, 2.675, 7.0, 1e22, 123456789.123456789, 5e-324, 1.7976931348623157e308, -0.0, 0.30000000000000004, 12.5, 45.0]
    M['_ghi_chu_repr_float'] = 'repr(float) Python (mạch ngắn nhất khứ hồi, "3.0" cho số nguyên); [x, chuỗi]'
    M['repr_float'] = [[x, repr(x)] for x in ca]

    # ---- json.dumps(sort_keys=True): 1 vs 1.0 (b4 L163-166)
    cs = [{'b': 1, 'a': 1.0}, {'x': 1.0}, {'x': 1}, {'x': [1, 2.0, 3.5]}, {'z': True, 'y': None, 'a': 'đ'}, {'k': 0.1 + 0.2}, {'k': 1e16}, {'k': 1e-5}, {'n': 100.0}]
    M['_ghi_chu_json_dumps_sort_keys'] = 'json.dumps(v, sort_keys=True) mặc định (ensure_ascii=True); [vào, chuỗi]'
    M['json_dumps_sort_keys'] = [[v, json.dumps(v, sort_keys=True)] for v in cs]

    # ---- b4 nhay_cat: chỉ số khung và khoá round(t,2)
    ts = [0.05, 0.0833, 0.5, 1.0, 1.4999, 2.0166, 3.5, 7.0, 7.45, 10.05, 12.3333, 0.0166, 15.015, 20.0, 33.34, 59.9833, 2.675, 0.0449, 0.0451]
    M['_ghi_chu_nhay_cat'] = 'b4.nhay_cat: [t, {c: int(round(t*30)), lo: max(1,c-2), khoa: str(round(t,2)), lam_tron: round(t,2)}]; hi = min(len(m)-2,c+3) phụ thuộc video nên không có ở đây'
    M['nhay_cat'] = [[t, {'c': int(round(t * 30)), 'lo_so_c_tru_2': int(round(t * 30)) - 2, 'khoa': str(round(t, 2)), 'lam_tron': round(t, 2), 'round_1': round(t * 10 / 10, 1)}] for t in ts]

    # ---- b2 NGOAI_LE.search (bool)
    cau = ['Anh ôm cô ấy', 'Cô dìu bà qua đường', 'bôm bốp', 'ÔM chặt', 'Dìu', 'dìu-dắt', 'đôm đốp', 'ôm', 'hôm nay', 'Họ ôm_nhau', 'ôm, dìu', 'cầm tay', '', 'ômô', 'Ôm.', '(dìu)',
            'nhàdìu', 'ôm3', 'dìu dắt người già', 'DÌU']
    M['_ghi_chu_b2_ngoai_le'] = 'kiem_b2.NGOAI_LE.search(s) is not None; (?<!\\w)(ôm|dìu)(?!\\w) re.I; [chuỗi, bool]'
    M['b2_ngoai_le'] = [[s, bool(b2.NGOAI_LE.search(s))] for s in cau]

    # ---- preset_A()
    M['_ghi_chu_preset_A'] = 'kiem_b4.preset_A(): đọc dòng "- **Preset A" của Roblox_Story_Director_Prompt_V3_2_Ro.md; vào = null; ra = {khoá: số|[r,g,b]|true}, theo thứ tự chèn; ra_khoa = thứ tự khoá'
    pa = b4.preset_A()
    dong = next(x for x in (G / 'Roblox_Story_Director_Prompt_V3_2_Ro.md').read_text(encoding='utf-8').splitlines() if x.startswith('- **Preset A'))
    M['preset_A'] = [[None, {'dong': dong, 'ra': pa, 'khoa_theo_thu_tu': list(pa.keys())}]]
    # regex preset A trên dòng mẫu (để Luau kiểm mẫu nhỏ)
    mau = '- **Preset A** Lighting Brightness 2 ClockTime 14 ColorCorrection Saturation 0.1 TintColor (255, 250, 240) Bloom Intensity 0.4 SunRays bật Atmosphere Density 0.3'
    M['preset_A_dong_mau'] = [[mau, _preset_tu_dong(mau)]]

    # ---- b8: 4 regex trên console có \r\n (Python đọc text -> \n)
    con = ('SHOT s01 start\r\nCUE a\r\nSHOT s02 start\r\nWarning: Lỗi tải ảnh\r\nCUE b\r\nsome ERROR: x\r\nException in thread\r\n'
           'SHOT 3b\r\nnormal line\r\nCUE c\r\nDONE\r\nlỗi cuối')
    cons = [con, con.replace('\r\n', '\n'), 'SHOT s1\nSHOT s2 extra\n SHOT s3\nCUE \nCUE x\nxCUE y\nDONE\n', 'không lỗi\nterror\nTERRORIST\nlỗimất\nLỖI\nLoi\n', '', 'SHOT\nSHOT \nSHOT  s9\n',
            'Play ok\nExceptional\nERRORS: 3\nđã DONEXX\n', 'SHOT a·b\nSHOT Đ1\nCUE nbsp\n']
    M['_ghi_chu_b8_regex'] = ('b8 L55/59/61/62 trên văn bản đọc bằng read_text (CRLF -> LF; vào lưu thô có \\r\\n, ra tính trên bản đã đổi \\r\\n->\\n): '
                              'shot=findall(^SHOT (\\S+), re.M); cue=len(findall(^CUE , re.M)); loi=findall((?im)^.*(error|exception|lỗi).*$) (nhóm 1); done="DONE" in C')
    M['b8_regex'] = []
    for c in cons:
        C = c.replace('\r\n', '\n')
        M['b8_regex'].append([c, {'shot': re.findall(r'^SHOT (\S+)', C, re.M), 'cue': len(re.findall(r'^CUE ', C, re.M)),
                                  'loi': re.findall(r'(?im)^.*(error|exception|lỗi).*$', C), 'done': 'DONE' in C}])
    tw = ['Twist', 'twist nhip', 'TWIST', 'no t wist', 'xtwisty', '', 'Twis']
    M['_ghi_chu_b8_twist'] = 're.search(r"twist", s, re.I) is not None (b8 L127/166); [chuỗi, bool]'
    M['b8_twist'] = [[s, bool(re.search(r'twist', s, re.I))] for s in tw]
    # time.mktime(strptime) giờ địa phương
    gio = ['2026-12-09 10:00:00', '2026-01-01 00:00:00', '2026-12-31 23:59:59', '2026-03-29 02:30:00', '2026-12-09 10:00:01', '1970-01-02 00:00:00']
    M['_ghi_chu_mktime'] = f'time.mktime(time.strptime(s, "%Y-%m-%d %H:%M:%S")) giờ ĐỊA PHƯƠNG (tz máy chụp: {time.tzname}, UTC{-time.timezone // 3600:+d}); ra là float giây'
    M['mktime'] = [[s, time.mktime(time.strptime(s, '%Y-%m-%d %H:%M:%S'))] for s in gio]

    # ---- km: re.split('[·+]')[0] và finditer chỉ số code point sau lower()
    mat = ['10·2', '47+noi', '10·2+noi', 'nghi_ngo', '', '5', '·3', '+x', '12·3·4', 'Đ·1', 'abc·def+ghi', None]
    M['_ghi_chu_km_hinh'] = 'kiem_km.hinh: re.split(r"[·+]", str(mat))[0]; [mat (null -> "None"), ra]'
    M['km_split'] = [[m, re.split(r'[·+]', str(m))[0]] for m in mat]
    loi_chu = [('Anh ôm cô ấy, ôm chặt', 'ôm'), ('ĐI ĐÂU ĐÓ đi', 'đi'), ('Xin chào xin chào', 'Xin'), ('İstanbul i̇', 'i'), ('aaaa', 'aa'), ('Lỗi Tải', 'tải'), ('', 'a'), ('abc', ''),
               ('Bạn có khoẻ không? Khoẻ.', 'khoẻ'), ('a.b a.b', 'a.b'), ('Ǆ dž', 'ǆ'), ('cô ấy ôm ấy', 'ấy'), ('😀 ôm 😀 ôm', 'ôm'), ('ẤY ấy', 'ấy'), ('ß SS ss', 'ss')]
    M['_ghi_chu_km_finditer'] = ('kiem_km L325-326: loi = text.lower(), chu = chu.lower(); cho=[m.start() for m in re.finditer(re.escape(chu), loi)] (chỉ số CODE POINT sau lower(); '
                                 'chu rỗng -> []); [[loi_goc, chu_goc], {loi_lower, chu_lower, len_cp, cho, giay_mau: round(10/max(1,len(loi)),6)}]')
    M['km_finditer'] = []
    for loi, chu in loi_chu:
        lo, ch = loi.lower(), chu.lower()
        cho = [m.start() for m in re.finditer(re.escape(ch), lo)] if ch else []
        M['km_finditer'].append([[loi, chu], {'loi_lower': lo, 'chu_lower': ch, 'len_cp': len(lo), 'cho': cho, 'giay_mau': round(10 / max(1, len(lo)), 6)}])

    # ---- km: hằng L20-41 (KIEM_KM.NGUONG phải bằng đúng; tuple -> mảng)
    km = nap('kiem_km_cu', 'tools/v32/km/kiem_km.py', 'tools/v32')
    ten_ng = 'BAN_T1 DIEM_MAT HUONG_MIN TAY_VUA TAY_NANG TAY_15 CHE_MAX SAN_VUA SAN_NANG SAN_KHUNG NHAY LUN_VUA LUN_NANG LUN_HAI_VAI MIEN_DE_XUAT KHOI CAP_TRONG NHIP_BIEN NHIP_TRE TEN_TAY LOI_SOM LOI_TRE LOI_VANG CAM_DAU CAM_THAN CAM_KHUNG CAM_DAU_CO CAM_BO'.split()
    lst = lambda v: [lst(x) for x in v] if isinstance(v, (tuple, list)) else v
    M['_ghi_chu_km_nguong'] = 'hằng L20-41 của tools/v32/km/kiem_km.py (tuple -> mảng, dict giữ khoá); KIEM_KM.NGUONG phải bằng đúng'
    M['km_nguong'] = {k: lst(getattr(km, k)) for k in ten_ng}

    # ---- b5
    M['_ghi_chu_bo_dau'] = 'kiem_b5.bo_dau = lower, NFD, đ->d (đ sau lower; Đ đã thành đ), bỏ dấu Mn; [vào, ra]'
    bd = ['Nguyễn Văn Đức', 'ĐẶNG', 'đ', 'Đ', 'Ơ Ư Ă Â Ê Ô', 'Mẹ', 'ǅ', 'ß', 'İ', 'abcXYZ019', '', 'Trần  Thị-Bích_Ngọc', 'Á Ả Ã Ạ', 'ﬃ', '½', 'Nền (cũ)', 'Nhà Thờ Đức Bà']
    M['bo_dau'] = [[s, b5.bo_dau(s)] for s in bd]
    M['_ghi_chu_mat_cam_bo_dau'] = 'mat_cam._bo_dau = NFD(str(s).lower()) rồi đ->d (thứ tự KHÁC bo_dau của b5: ở đây replace sau NFD); [vào, ra]'
    M['mat_cam_bo_dau'] = [[s, mc._bo_dau(s)] for s in bd]

    M['_ghi_chu_chuan_vai'] = 'kiem_b5.chuan_vai (L55-56): bỏ "(...)" trừ khi có "nen" (sau bo_dau), bo_dau, bỏ ký tự không [a-z0-9]; [vào, ra]'
    cv = ['Bạn gái', 'Đức Anh (nền)', 'Ông Ba (cũ)', 'Cô Lan (Nền) x', 'A (NỀN)', 'A (nen b)', 'Mẹ (1) (2)', 'chú  Tư-2', '', '(x)', 'Khách (nền', 'Đ-Đ', 'A(b)(nền)(c)', 'Người bán hàng ((a)b)']
    M['chuan_vai'] = [[s, b5.chuan_vai(s)] for s in cv]

    M['_ghi_chu_ten_canh_bao'] = 'kiem_b5.ten_canh_bao = re.findall(r"⚠\\s*([a-z_]+)", s); [vào, list]'
    cb = ['⚠ chay_nhanh, ⚠vay_tay ⚠  nghi_ngo', 'không có', '⚠ Chay', '⚠\tabc_1 ⚠x', '⚠⚠ab', '⚠ đi', '⚠ a_b_c ⚠ d', '⚠', '⚠ _a']
    M['ten_canh_bao'] = [[s, b5.ten_canh_bao(s)] for s in cb]

    M['_ghi_chu_b5_K1'] = 'L149 re.search(r"V4|tap_moi|tập mới", s) is not None; L151 re.search(r"Đã quét|chưa kiểm|CHƯA KIỂM", s) is not None; [vào, bool]'
    M['b5_k1_v4'] = [[s, bool(re.search(r'V4|tap_moi|tập mới', s))] for s in ['V4.2 chạy', 'tap_moi_1', 'tập mới', 'TẬP MỚI', 'tap moi', 'v4', 'Tập Mới', 'xV4', '']]
    M['b5_k1_quet'] = [[s, bool(re.search(r'Đã quét|chưa kiểm|CHƯA KIỂM', s))] for s in ['Đã quét place', 'đã quét', 'chưa kiểm', 'CHƯA KIỂM', 'Chưa kiểm', 'ĐÃ QUÉT', 'x chưa kiểm y', '']]

    M['_ghi_chu_b5_fullmatch_cau'] = 'L177/L256 re.fullmatch(r"c?\\d{1,3}", s) is not None; (\\d Unicode: gồm chữ số Ả Rập-Ấn ١); [vào, bool]'
    M['b5_fullmatch_cau'] = [[s, bool(re.fullmatch(r'c?\d{1,3}', s))] for s in ['c1', '12', 'c123', '1234', 'c', '', 'C5', 'c12a', ' 5', '007', 'c٣', '٣', '5\n', 'cc1']]

    M['_ghi_chu_b5_dat'] = 'L184 re.match(r"ĐẠT(?![\\w])", NFC(s).strip("* ")) is not None; [vào, bool]'
    dat = ['ĐẠT', '**ĐẠT**', 'ĐẠT (ok)', 'ĐẠTX', 'ĐẠT_', 'ĐẠT.', 'LỖI', 'đạt', 'ĐẠ̣T', 'ĐĂT', '* ĐẠT *', 'ĐẠTà', 'ĐẠT1', 'ĐẠT-', '', 'x ĐẠT', 'ĐẠT']
    M['b5_dat'] = [[s, bool(re.match(r'ĐẠT(?![\w])', unicodedata.normalize('NFC', s).strip('* ')))] for s in dat]

    M['_ghi_chu_b5_dong'] = ('L191: [w for w in re.findall(r"[A-Za-z]\\w*_?\\w*", re.sub(r"\\(.*?\\)", "", hd)) if "⚠"+w not in hd.replace("⚠ ", "⚠")] '
                             'nếu hd không trong ("", "—", "-") else []; [hd, list]')
    hds = ['nhay_nhanh ⚠vay_tay', 'chay (nhanh) ⚠ ngoi_xuong', '—', '-', '', 'đi bộ lùi', 'a_b c ⚠c', 'x1 y_2 z', 'Run Walk (1) ⚠Walk', 'chào ⚠chao_tay thêm', 'a (b (c) d) e', 'tay_phải·1 ⚠ tay_trái']
    def b5_dong(hd):
        return [w for w in re.findall(r'[A-Za-z]\w*_?\w*', re.sub(r'\(.*?\)', '', hd)) if '⚠' + w not in hd.replace('⚠ ', '⚠')] if hd not in ('', '—', '-') else []
    M['b5_dong'] = [[s, b5_dong(s)] for s in hds]

    M['_ghi_chu_b5_ma'] = 'L192 set(re.findall(r"(?<![\\d·])\\d{2,3}(?!\\d)", s)) -> list sắp tăng dần theo chuỗi; [vào, list]'
    mas = ['47·2', '10', '10·2→nghi_ngo·1', '5', '1234', '123', '12 34 567', '·47 47', 'TFE_47', '47-x', '', '3.14 22', '١٢٣ 45', '47,47,48', 'a99b']
    M['b5_ma'] = [[s, sorted(set(re.findall(r'(?<![\d·])\d{2,3}(?!\d)', s)))] for s in mas]

    M['_ghi_chu_b5_xuly'] = 'L198 re.search(re.escape(w)+r"[^\\n]*(→|thay|anim mới|đã làm)", text) is not None; [[w, text], bool]'
    xl = [('vay_tay', 'vay_tay → vẫy'), ('vay_tay', 'vay_tay\n→ x'), ('a.b', 'a.b thay'), ('a.b', 'axb thay'), ('x', 'x anim mới'), ('x', 'x Đã làm'), ('x', 'x đã làm'), ('x', ''), ('hi', 'hi chào anim mới\nthay'), ('Đ', 'Đ → d'), ('(a)', '(a) thay')]
    M['b5_xuly'] = [[[w, t], bool(re.search(re.escape(w) + r'[^\n]*(→|thay|anim mới|đã làm)', t))] for w, t in xl]

    M['_ghi_chu_b5_k7'] = 'L239 re.search(r"khối xám\\s*\\**\\s*TẠM|khoi_xam.*tam", s, re.I) is not None (. không khớp \\n); [vào, bool]'
    k7 = ['khối xám TẠM', 'khối xám **TẠM', 'khối xám  ** TẠM', 'Khối Xám tạm', 'khoi_xam_tam', 'khoi_xam x tam', 'khoi_xam\ntam', 'khối xám thật', 'KHỐI XÁM  TẠM', 'khối xám\nTẠM', '', 'khoi_xamtam']
    M['b5_k7'] = [[s, bool(re.search(r'khối xám\s*\**\s*TẠM|khoi_xam.*tam', s, re.I))] for s in k7]

    # ---- mat_cam
    M['_ghi_chu_chuan_ma'] = 'mat_cam.chuan_ma (fullmatch [A-Za-z_\\- ]*?(\\d{1,3})(?:[·.\\-_ ].*)?) -> str(int(số)) hoặc null; [vào, ra]'
    cm = ['47', '07', 7, 'TFE_47', '47·2', 'tfe-47-x', ' 47 ', '', 'abc', '1234', '12.5', '0', '000', 'Mặt 12', 'x_7_y', '47·', 'TFE 3 b', '9\n', 'đ5', '007·1']
    M['chuan_ma'] = [[s, mc.chuan_ma(s)] for s in cm]

    M['_ghi_chu_ma_so_tu_o'] = 'mat_cam.ma_so_tu_o: tách [→ , / ;], phần trước · , chuan_ma nếu có chữ số; [vào, list]'
    ms = ['10·2→nghi_ngo·1', '47', '7,8/9;10', 'abc', '', '47·2', 'TFE_47→TFE_5', '12→x→3', '1·1,2·2', 'nghi_ngo', '5,abc,6', ' 8 ; 9 ']
    M['ma_so_tu_o'] = [[s, mc.ma_so_tu_o(s)] for s in ms]

    M['_ghi_chu_mat_cam_tim'] = 'mat_cam.tim(chuoi, ma_cam=list mã): regex động sắp theo độ dài giảm, sorted(set(findall)); [[chuoi, ma_cam], list]'
    cam1 = ['25', '28', '29', '64', '69', '74']
    cam2 = ['47', '4', '47a', '12', '123']
    tim = [('mặt 64', cam1), ('64·2', cam1), ('TFE_64', cam1), ('164', cam1), ('64.5', cam1), ('1.64', cam1), ('64-nguoi-tre', cam1), ('25 28 25', cam1), ('·64', cam1), ('x64x', cam1), ('', cam1), ('64', []),
           ('47 4 47a 12 123', cam2), ('4747', cam2), ('4,47', cam2), ('123.4 12.', cam2), ('a47', cam2), (1234, cam1), (None, cam1), ('.64', cam1), ('64.', cam1), ('64.x', cam1)]
    M['mat_cam_tim'] = [[[s, c], mc.tim(s, set(c))] for s, c in tim]

    M['_ghi_chu_lop_mat'] = ('loi_kit.lop_mat(tep): mp {tên tệp: nội dung}; mat_rect*: dòng "@tuoi n k:v ..." -> {tuoi: sorted(khoá trước ":" của p[2:])}; '
                             'mat_clip*: re.match(r"(\\d{2,3}) ", dòng) -> sorted(mã); ra {"rect":..., "clip":...}')
    lm = [{'mat_rect_a.txt': '@nguoi-tre 3 10:1 11:2 x:3\n@tre-em 1 5:1\nrác\n@tho 2 a b:c', 'mat_clip.txt': '47 abc\n5 x\n123 y\n1234 z\n 99 q'},
          {}, {'khac.txt': '@a 1 2:3'}, {'mat_rect.txt': '@a 1 k:1\n@a 2 m:2 :3'}, {'mat_clip_1.txt': '10 a\n10 b\n99\n99 '}]
    M['lop_mat'] = []
    for t in lm:
        o, clip = lk.lop_mat(t)
        M['lop_mat'].append([t, {'rect': {k: sorted(v) for k, v in o.items()}, 'clip': sorted(clip)}])

    return M


def _preset_tu_dong(dong):
    """Chạy lại thân preset_A() trên một dòng mẫu (cùng mẫu nguyên văn, cho Luau kiểm regex)."""
    R, nhom = {}, ''
    for m in re.finditer(r'\b(ColorCorrection|Bloom|SunRays|Atmosphere|Lighting)\b|\b([A-Z][A-Za-z_]+) (\(\d+, ?\d+, ?\d+\)|-?\d+(?:\.\d+)?|bật)', dong):
        if m[1]:
            nhom = '' if m[1] == 'Lighting' else m[1]
            continue
        k, v = m[2], m[3]
        v = True if v == 'bật' else [int(x) for x in re.findall(r'\d+', v)] if v.startswith('(') else float(v)
        R[(nhom + '.' if nhom else '') + k] = v
    return {'ra': R, 'khoa_theo_thu_tu': list(R.keys())}


def main():
    chup_may()
    M = mau_chuoi()
    (HERE / 'mau_chuoi.json').write_text(json.dumps(M, ensure_ascii=False, indent=1) + '\n', encoding='utf-8')
    print('mau_chuoi.json:', {k: len(v) for k, v in M.items() if not k.startswith('_')})


if __name__ == '__main__':
    main()
