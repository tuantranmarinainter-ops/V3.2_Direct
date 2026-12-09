"""Chạy MỘT khâu của tập 2.test "cái loa" bằng một lệnh (thay 6–7 lệnh rời).

    python -I -X utf8 tools/chay_khau.py storyboard      sinh + máy soát + ảnh + đề 3 Sonnet + dựng trang + kiểm phiếu
    python -I -X utf8 tools/chay_khau.py dope            sinh dope + đề 3 Sonnet + dựng trang + kiểm phiếu
    python -I -X utf8 tools/chay_khau.py trang           chỉ dựng trang + kiểm phiếu
    python -I -X utf8 tools/chay_khau.py storyboard gop  gộp kiem/storyboard/vong_N/tra_1..3.md -> bang.json + bang.md
    python -I -X utf8 tools/chay_khau.py tinh_trang      bảng tiến độ ✅⏳⬜⛔

MÁY KIỂM TRƯỚC, SONNET SAU: sau bước sinh, tool chạy test của luật máy (hỏng -> dừng) rồi luật máy (luat_ngam.py + luat_dope.py /
luat_sb.py). Lỗi máy bắt ghi vào đề là "đã biết"; Sonnet chỉ kiểm phần máy không đo được. Mặc định 1 Sonnet; --ba-sonnet chia 3 như cũ.
Tool KHÔNG gọi mô hình. Claude của phiên đọc de_*.md, giao agent Sonnet, lưu trả lời vào tra_*.md rồi chạy `gop`.
Tool KHÔNG đăng artifact: chỉ ra ket_qua.html (hoặc ket_qua_ghep.html khi có ket_qua_dang.html) và in "sẵn sàng đăng".
Trần cứng: tối đa 2 vòng Sonnet mỗi khâu (vòng 3 bị từ chối), trừ khi người dùng nói rõ cho thêm: chạy kèm --them-vong (+1 vòng, ghi vào trang_thai.json).
Tuỳ chọn: --tap <thư mục tập>  --gia-hong (đối chứng: giả bước sinh hỏng)  --khong-anh (bỏ xuất ảnh, chạy nhanh)  --ba-sonnet.
KHOÁ KHÂU (KC-047): storyboard/dope gọi tools/phim/khoa_khau.py `vao` ở đầu (cần dòng nhat_ky.md) và `ra` trước khi dựng trang
(cần doi_chieu/<khâu>.md đủ mã luật). Trượt khoá thì dừng, không dựng trang. Khâu `trang` không có khoá.
Phiếu duyệt đọc từ <tập>/phieu_duyet.json: {"thẻ": "mã phiếu", ...}.

DẢI 4 V4.2 — CỬA DUY NHẤT (KC-054): mọi khâu 4.1–4.7 chạy bằng lệnh này, mỗi lần chạy = một vòng trong sổ chuỗi băm của tập:
    python -I -X utf8 tools/chay_khau.py 4.1|4.2|4.3|4.4|4.5|4.6|4.7 --tap <tập>   (hoặc tên: kiem_vai thu_vai layout storyboard dope phat_thu kiem_khung; bí danh cũ `cong` = kiem_khung; sổ ghi TÊN, đọc mã cũ qua ma_khau.chuan)
    python -I -X utf8 tools/chay_khau.py thang --shot N --bac B --tap <tập>        ứng viên thang shot khó (≤4 bậc × 3 ứng viên, ≤10 ph, 3M/shot)
    python -I -X utf8 tools/chay_khau.py mien --shot N --ma <mã> --ket MIEN|KHONG --tap <tập>   phiếu Opus (1 phiếu/lỗi; KHONG -> ghi nợ)
    python -I -X utf8 tools/chay_khau.py xem4 --tap <tập>                            bảng trần đã dùng + giây từng lệnh + bảng NẶNG
4.3 = VÒNG HÌNH HỢP NHẤT (HD-033): dựng -> dope nháp -> giờ -> luat_may + luat_sb gia tăng (+ dòng nặng Sonnet đọc sớm) -> MỘT bảng
kiem/d4/bang_nang.json, in ≤ 20 dòng; còn NẶNG thì tự chạy bộ giải (sua_mat_may, bo_cuc/giai_may), chỉ nhận khi tổng NẶNG giảm (HD-073).
Sổ phụ kiem/d4/: luat_lich_su.jsonl (mỗi vòng), phieu/<shot>.md + de_sua.md (đề giao do máy sinh), sach/<shot>.json (bản sạch, khoá),
de_mien_<shot>.md (kẹt lần 3), log/<khâu>_v<vòng>/ (đủ chữ từng lệnh). Luật đóng băng ở lần mở dải 4 đầu: mã NẶNG mới -> VỪA.
Cờ: --khong-giai (tắt bộ giải) · --khong-sb (bỏ luat_sb) · --khong-nho (4.7 chạy lại luật dù băm không đổi) · -v / --chi-tiet (in đủ).
Trần: quy_trinh_v42/may_trang_thai_v42.json > dai4 (chụp vào sổ ở lần đầu, không đổi giữa chừng; --them-vong không nới được).
Lần chạy lỗi cũng tính vòng. Mã thoát: 0 đạt · 1 còn lỗi, còn trần (sửa rồi chạy lại) · 2 DỪNG vat_goc · 4 HẾT TRẦN: đã ghi nợ
(SỔ NỢ trang_thai.md), giữ bản tốt nhất, đi tiếp · 5 HẾT TRẦN 4.7: dừng hỏi người dùng. 4.3 đòi giọng thật (giong_ghep/giong.json)
và tự sinh dope nháp + đồng bộ giờ layout theo dope mỗi vòng (một nguồn giờ). 4.4/4.5: vòng mở ở lệnh khâu, đóng ở `gop`.

THỨ TỰ C (bảng 2, tap.json > "so_do": 2; kế hoạch sắp lại khâu 29 bước, Task 16): cùng cửa, định danh bằng TÊN khâu:
    python -I -X utf8 tools/chay_khau.py chia_shot|storyboard|animatic|duyet_nhip|<khâu dải 3>|kiem_vai|layout|thu_vai|dope|phat_thu|kiem_khung|quay --tap <tập>
    python -I -X utf8 tools/chay_khau.py chuoi --tap <tập> [--tu <khâu>] [--doan D1]    chạy lần lượt THU_TU_C, dừng ở khâu thoát khác 0
chia_shot = phan_vai.py --tho · storyboard chạy --nhap khi chưa khoá · animatic.py (--giay 0-20) · duyet_nhip = khoa_nhip kiem; đoạn đầu D1 chưa
khoá -> thoát 6 (CHỜ NGƯỜI duyệt lưới ảnh storyboard rồi `khoa_nhip.py khoa --nguoi nguoi_dung --phieu`), cả chế độ Tự động; đoạn sau giao cham-ab.
Từ dải 3 trở đi mọi khâu gọi khoa_nhip.kiem ở đầu: thiếu/lệch khoá, hoặc phan_vai_day còn "che_do": "tho" ở khâu dải 4 -> thoát 2, không mở vòng.
Sau khoá, chia_shot/storyboard/animatic thoát 2 (muốn sửa: `khoa_nhip.py mo`). kiem_vai gộp `kiem_b5 --khong-studio` (5F đỏ = thoát 2); thu_vai bỏ 5F trước;
dope tự dựng phát thử NHÁP (không quay) trước do_khung; phat_thu chỉ dựng, quay = khâu riêng. Hết trần animatic/layout/dope/kiem_khung/quay (nhóm lỗi
thấy được) -> thoát 5 dừng hỏi; duyet_nhip không tính trần. Mã thoát 6 = chờ người (duyet_nhip D1); 0/1/2/4/5 như trên; animatic có thêm 3 (CHƯA ĐỦ).
"""
import datetime, json, pathlib, re, subprocess, sys, time

GOC = pathlib.Path(__file__).resolve().parent.parent
TAP_MAC_DINH = GOC / 'quy_trinh_hop_nhat/thu_vai/cai_loa_d16'
MA = GOC / 'tools/phim'   # code chung (I.1.2.8): tập không có file .py thì chạy bản ở đây với PHIM_TAP = thư mục tập
DOC_DUYET = GOC / 'quy_trinh_hop_nhat/kiem_doc_lap/doc_duyet.py'
KHAU = ('storyboard', 'dope', 'trang')
THE = dict(storyboard='storyboard', dope='dope')      # khâu -> mã thẻ trong ket_qua.html
SINH = dict(storyboard=['storyboard.py', 'storyboard_anh.py'], dope=['dope_sheet.py'], trang=[])
MAY = dict(storyboard=[('luat_sb.py', 'kiem/storyboard/luat.json')], dope=[('luat_ngam.py', 'kiem/luat_ngam.json'), ('luat_dope.py', 'kiem/dope/luat.json')])
TEST = dict(storyboard=['tests/test_luat_sb.py'], dope=['tests/test_luat_dope.py', 'tests/test_tinh_chat_dope.py', 'tests/test_luat_ngam.py'])
MIEN_KHOA = dict(storyboard=('chap_nhan_sb', 'chap_nhan_may'), dope=())   # khoá tap.json có miễn cho lỗi máy của khâu (luật dope không có đường miễn)
TRAN_VONG = 2
SO_DE = 3   # khi --ba-sonnet; mặc định 1
DUNG = 'dừng, đưa bảng lỗi cho người dùng chọn'


def rel(f):
    try: return f.relative_to(GOC)
    except ValueError: return f


def gio(): return datetime.datetime.now().strftime('%Y-%m-%d %H:%M')


# ---------- trạng thái ----------
def doc_tt(tap):
    f = tap / 'trang_thai.json'
    return json.loads(f.read_text(encoding='utf8')) if f.exists() else {}


def tran(tap, khau):
    """trần vòng của khâu: TRAN_VONG, cộng các vòng người dùng cho thêm (--them-vong ghi 'tran' vào trang_thai.json)."""
    return doc_tt(tap).get(khau, {}).get('tran', TRAN_VONG)


def ghi_tt(tap, tt):
    (tap / 'trang_thai.json').write_text(json.dumps(tt, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


def cap_nhat(tap, khau, **kv):
    tt = doc_tt(tap); k = tt.setdefault(khau, {}); k.update(kv, gio=gio()); ghi_tt(tap, tt); return k


# ---------- chạy lệnh con ----------
def tep(tap, f):
    """-> đường dẫn chạy được của f: bản trong tập (shim/test riêng) nếu có, không thì code chung tools/phim (kể cả tools/phim/tests/); không có -> None."""
    return (tap / f) if (tap / f).exists() else (MA / f) if (MA / f).exists() else None


LUONG_1 = ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS')   # HD-006: numpy/OpenBLAS 20 luồng × tiến trình con -> MemoryError
GON = dict(bat=False, nhat_ky=None)   # HD-014: cửa dải 4 in gọn (dòng NẶNG/LỖI + đếm), đủ chữ ghi kiem/d4/log/; -v tắt
LENH = []   # HD-021: (tên, giây, mã thoát) các lệnh của vòng cửa đang chạy -> sự kiện dong
GON_MAU = re.compile(r'NẶNG|LỖI|LOI|đối chứng|Traceback|Error|⛔|trúng|trượt|bộ nhớ|kiểm ảnh')


def _env_con(tap):
    import os
    e = dict(os.environ, PHIM_TAP=str(tap))
    for k in LUONG_1: e[k] = '1'
    if _b2_proxy(tap): e['PHIM_TIEN_TRINH'] = '1'   # bảng 2 trước khoá nhịp: storyboard/animatic/chụp 3D trên bản thô, Pool nhiều tiến trình treo
    return e


def _b2_proxy(tap):
    """tập bảng 2 và còn ở chế độ proxy (chưa khoá nhịp). Tập bảng 1 không bao giờ."""
    try:
        if T4.MK.ban_tap(tap) != 2: return False
        import proxy as PX
        return PX.dang_proxy(tap)
    except (OSError, ValueError, ImportError): return False


def lenh_sinh(tap, s):
    """argv (sau python) của tool sinh trong chay_khau: storyboard.py trên proxy bảng 2 chạy --nhap (máy nháp); còn lại y cũ."""
    return [s, '--nhap'] if s == 'storyboard.py' and _b2_proxy(tap) else [s]


def chay(tap, lenh, ten):
    lenh = [str(tep(tap, x) or x) if i == 5 and x.endswith('.py') and not (tap / x).exists() else x for i, x in enumerate(lenh)]
    t = time.time()
    if not GON['bat']: print(f'\n▶ {ten}: {" ".join(lenh[5:]) if lenh[:1] == [sys.executable] else " ".join(lenh)}', flush=True)
    p = subprocess.run(lenh, cwd=tap, capture_output=True, text=True, encoding='utf8', errors='replace', env=_env_con(tap))
    ra = (p.stdout or '') + (p.stderr or '')
    dong = ra.strip().splitlines(); g = time.time() - t
    if GON['bat']:   # một dòng ▶ tên · giây · mã + tối đa 2 dòng đáng xem; đủ chữ ở kiem/d4/log/
        if GON['nhat_ky']:
            f = GON['nhat_ky'] / (re.sub(r'\W+', '_', ten).strip('_')[:40] + '.txt'); f.parent.mkdir(parents=True, exist_ok=True)
            f.write_text(ra, encoding='utf8', newline='\n')
        print(f'▶ {ten} · {g:.0f} s · mã {p.returncode}', flush=True)
        loi = p.returncode not in (0, 1) or 'Traceback' in ra or 'Error' in ra
        chon = dong[-3:] if loi else [l for l in dong if GON_MAU.search(l) and not l.startswith('  ') and ' 0 LỖI' not in l and ' 0 NẶNG' not in l][:2]
        for l in chon: print('   ', l.strip()[:180])
        return p.returncode, ra
    else:
        for l in dong[:25]: print('   ', l)
        if len(dong) > 25: print(f'    … (+{len(dong) - 25} dòng)')
    print(f'   ⏱ {g:.0f} s, mã thoát {p.returncode}')
    return p.returncode, ra


def chay4(tap, lenh, ten):
    """chay + ghi (tên, giây, mã) vào LENH cho sổ cửa dải 4 (HD-021)."""
    t = time.time(); rc, ra = chay(tap, lenh, ten)
    LENH.append((ten, round(time.time() - t, 1), rc)); return rc, ra


def py(*a): return [sys.executable, '-I', '-X', 'utf8', '-B', *a]


# ---------- đề cho 3 Sonnet ----------
def ds_shot(tap, khau):
    """-> [(số shot, dòng mô tả)]"""
    if khau == 'storyboard':
        f = tap / 'sb_anh/chu_thich.json'
        if not f.exists(): return []   # chạy --khong-anh hoặc tập chưa xuất ảnh: không có chú thích thì bỏ phần đề theo ảnh
        c = json.loads(f.read_text(encoding='utf8'))
        return [(int(n), f'ảnh `sb_anh/shot_{int(n):03d}.png` — {v}') for n, v in sorted(c.items(), key=lambda x: int(x[0]))]
    d = json.loads((tap / 'dope_sheet.json').read_text(encoding='utf8'))['shot']
    return [(s['shot'], f'câu {s["cau"]}, {s["start"]:.2f}–{s["end"]:.2f} s, cỡ {s["co"]}, chủ thể {s["chu"]}, máy {s["cd"]}, '
             f'{len(s["vai"])} vai, lời: "{s["loi"]}"') for s in d]


HUONG_MAY = dict(   # máy đã đo phần này -> Sonnet bỏ qua
    storyboard='chủ thể ít/ngoài khung, bị che, khối hay người khác phủ khung, tay áo/thân phủ ở đặc tả, mặt khuất, dáng sát đất, vật quá to.',
    dope='giờ liền mạch, nhịp trong shot, đường đi, miệng khớp lời, đích nhìn, phản ứng sớm, nhạc/nền/tiếng sai giờ, tiếng tràn cảnh, '
         'đạo cụ trước tiếng, vật biến qua cú cắt, nhảy chỗ giữa shot.')
HUONG_SONNET = dict(   # phần máy KHÔNG đo được
    storyboard='Mỗi shot có một ảnh khung nháp (người là R6 6 khối, vật là khối) và chú thích. Mở từng ảnh bằng công cụ Read. CHỈ kiểm điều máy '
               'không đo được: khung có đọc ra ý của lời không, cỡ cảnh có hợp cảm xúc không, hình có gây hiểu nhầm (vật trông như vật khác, '
               'không rõ ai đang làm gì) không, nối sang shot sau có nhảy trục 180° không.',
    dope='Dữ liệu ở `dope_sheet.json`, khoá `shot`. Chỉ đọc các shot được giao. CHỈ kiểm điều máy không đo được: diễn có hợp ý lời và cảm xúc '
         'không (anim, mặt, tay, thân, đầu mâu thuẫn nhau hoặc mâu thuẫn lời), hành động có hợp lý với người xem không.')
HUONG = dict(
    storyboard='Mỗi shot có một ảnh khung nháp (người là R6 6 khối, vật là khối) và chú thích. Mở từng ảnh bằng công cụ Read, '
               'so ảnh với chú thích: chủ thể có trong khung và nhìn rõ không, cỡ cảnh có đúng chữ ghi không, máy có bị che không, '
               'khung có đọc được ý lời không, nối sang shot sau có nhảy trục 180° không.',
    dope='Dữ liệu ở `dope_sheet.json`, khoá `shot` (danh sách). Chỉ đọc các shot được giao. Kiểm: giờ liền nhau, nhịp từng vai '
         'khớp lời, tay/thân/đầu/mặt không mâu thuẫn, đi từ đâu tới đâu hợp lý, đạo cụ không nhảy chỗ, âm thanh và VFX đúng giờ.')


def may_biet(tap, khau):
    """-> {shot: [lời]} lỗi NẶNG máy đã bắt (để đề Sonnet khỏi báo lại)."""
    B = {}
    for _, f in MAY[khau]:
        F = tap / f
        if not F.exists(): continue
        d = json.loads(F.read_text(encoding='utf8'))
        for x in (d if isinstance(d, list) else []):
            x = x if isinstance(x, dict) else dict(muc=x[0], ma=x[1], shot=x[2], loi=x[3])
            if x.get('muc') == 'NANG' and x.get('shot'): B.setdefault(int(x['shot']), []).append(f'{x["ma"]}: {x["loi"]}')
    return B


def may_nang_con(tap, khau):
    """Lỗi NẶNG của máy còn lại SAU lọc miễn hợp lệ (tools/phim/mien.py chi_hop_le). -> (du, [mô tả]).
    du=False khi thiếu / không đọc được kết quả máy (một file trong MAY[khau]) -> cổng KHÔNG cho sẵn sàng. Dòng NHAP (máy nháp, không phải layout 6L) tính là lỗi."""
    sys.path.insert(0, str(MA))
    import mien
    cho_qua = set()
    if MIEN_KHOA.get(khau):
        f = tap / 'tap.json'; tj = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
        for kh in MIEN_KHOA[khau]:
            for m in mien.chi_hop_le(tj.get(kh, []), tap, kh):
                try: cho_qua.add((int(m['shot']), m['ma']))
                except (KeyError, ValueError, TypeError): pass
    du, ds = True, []
    for _, f in MAY[khau]:
        F = tap / f
        if not F.exists(): du = False; ds.append(f'thiếu kết quả máy {f}'); continue
        try: d = json.loads(F.read_text(encoding='utf8'))
        except ValueError: du = False; ds.append(f'không đọc được {f}'); continue
        if isinstance(d, dict):   # luat_ngam.json: {bất biến: {so, loi}}, mỗi bất biến bị phá là một lỗi NẶNG
            ds += [f'{k}: {v.get("so")} chỗ — {v.get("loi", "")}' for k, v in d.items() if isinstance(v, dict) and v.get('so')]
            continue
        for x in d if isinstance(d, list) else []:
            x = x if isinstance(x, dict) else dict(muc=x[0], ma=x[1], shot=x[2], loi=x[3])
            if x.get('muc') not in ('NANG', 'NHAP'): continue
            if x.get('muc') == 'NANG' and (int(x.get('shot') or 0), x.get('ma')) in cho_qua: continue
            ds.append(f'shot {x.get("shot")} {x.get("ma")}: {x.get("loi")}')
    return du, ds


def chay_may(tap, khau):
    """Máy kiểm trước: test của luật (hỏng -> dừng) rồi luật máy. -> (ok, số NẶNG)."""
    for t in TEST[khau]:
        if not tep(tap, t): continue   # test riêng tập (shim) hoặc tools/phim/tests
        rc, _ = chay(tap, py(t), f'Test luật máy {t}')
        if rc: return False, None
    nang = 0
    for f, _ in MAY[khau]:
        if not tep(tap, f): print(f'   ⚠ thiếu {f}'); continue
        rc, ra = chay(tap, py(f), f'Máy kiểm {f}')
        m = re.search(r'(\d+) NẶNG', ra); nang += int(m[1]) if m else 0
        if rc not in (0, 1): return False, None
    return True, nang


MA_SONNET = ('thieu_vat', 'doc_sai', 'nhay_truc', 'khac')   # HD-062: mã lỗi chuẩn Sonnet trả để máy đếm, lặp nhiều thì thành luật máy
MA_SONNET_RE = re.compile(r'^\[(' + '|'.join(MA_SONNET) + r')\]\s*', re.I)


def shot_de_gon(tap, khau, vong, S):
    """HD-052: đề Sonnet 4.4 vòng ≥ 2 chỉ gồm shot đổi băm (kiem/storyboard/shot_doi.json của luat_sb, phần X) + shot bị chê
    vòng trước (bang.json nặng) + 1 shot kề mỗi bên. Thiếu shot_doi.json -> giữ cả tập, có cảnh báo. -> danh sách S đã lọc."""
    if khau != 'storyboard' or vong < 2 or not dung_d4(tap): return S
    f = tap / 'kiem/storyboard/shot_doi.json'
    try:   # tich_luy = mọi shot đổi từ lần Sonnet đọc gần nhất (gop xoá mốc); 'doi' chỉ so với lần luat_sb ngay trước (4.3 vòng hình đã chạy -> rỗng)
        J = json.loads(f.read_text(encoding='utf8')); doi = {int(x) for x in (J.get('tich_luy') or [])} | {int(x) for x in J.get('doi', [])}
    except (OSError, ValueError, TypeError, AttributeError):
        print(f'   ⚠ chưa có {rel(f)} (luat_sb gia tăng, phần X): đề vòng {vong} giữ cả {len(S)} shot'); return S
    che = set()
    try:
        for b in json.loads((tap / 'kiem' / khau / f'vong_{vong - 1}' / 'bang.json').read_text(encoding='utf8')).get('bang', []):
            if b.get('muc') == 'nặng': che.add(int(b['shot']))
    except (OSError, ValueError): pass
    goc = doi | che; chon = goc | {n + d for n in goc for d in (-1, 1)}
    R = [x for x in S if x[0] in chon]
    print(f'   Đề gọn (HD-052): {len(R)}/{len(S)} shot = {len(doi)} đổi băm + {len(che)} bị chê + shot kề')
    return R


def viet_de(tap, khau, vong, so_de=1):
    S = ds_shot(tap, khau); th = tap / 'kiem' / khau / f'vong_{vong}'
    if not S: print(f'\n⚠ Không có danh sách shot (sb_anh/chu_thich.json) nên bỏ phần viết đề {khau}. Xuất ảnh rồi chạy lại để có đề.'); return th
    S = shot_de_gon(tap, khau, vong, S)
    if not S:
        th.mkdir(parents=True, exist_ok=True); (th / 'tra_1.md').write_text('', encoding='utf8', newline='\n')
        print(f'\n✅ Đề vòng {vong}: không shot nào đổi / bị chê, không cần Sonnet đọc lại (đã ghi tra_1.md rỗng; chạy gop).'); return th
    th.mkdir(parents=True, exist_ok=True)
    for f in th.glob('de_*.md'): f.unlink()   # đề cũ của chính tool (số phần có thể khác)
    n = len(S); phan = [S[i * n // so_de:(i + 1) * n // so_de] for i in range(so_de)]; B = may_biet(tap, khau)
    for i, p in enumerate(phan, 1):
        biet = [f'- Shot {s}: ' + ' · '.join(B[s]) for s, _ in p if s in B]
        de = (f'# Đề kiểm {khau}, vòng {vong}, phần {i}/{so_de}\n\n'
              f'Trả lời **bằng tiếng Việt**. **Không sửa bất kỳ file nào.** Thư mục làm việc: `{tap}`.\n\n'
              f'Bạn kiểm độc lập {len(p)} shot (shot {p[0][0]}–{p[-1][0]}). {HUONG_SONNET[khau]}\n\n'
              f'**Máy đã kiểm, KHÔNG ghi lại:** {HUONG_MAY[khau]}\n\n'
              + ('## Lỗi máy đã bắt (đã biết, bỏ qua)\n\n' + '\n'.join(biet) + '\n\n' if biet else '') +
              '## Cách trả lời\n\nMỗi vấn đề MỘT dòng, đúng mẫu (dấu gạch dài —):\n\n'
              + ('`Shot N — [mã] vấn đề — nặng/nhẹ — gợi ý sửa`\n\n'
                 f'- [mã] là MỘT trong: {", ".join(MA_SONNET)} (thiếu vật / đọc sai ý / nhảy trục / khác), ví dụ '
                 '`Shot 7 — [nhay_truc] máy vượt trục 180° so với shot 6 — nặng — dời máy sang trái`.\n'
                 if dung_d4(tap) else '`Shot N — vấn đề — nặng/nhẹ — gợi ý sửa`\n\n') +
              '- "nặng" = người xem hiểu sai hoặc hình hỏng; "nhẹ" = chưa đẹp nhưng vẫn hiểu.\n'
              '- Shot không có vấn đề thì bỏ qua, không cần ghi.\n- Không viết thêm gì ngoài các dòng đó.\n\n'
              '## Shot được giao\n\n' + ''.join(f'- Shot {s}: {m}\n' for s, m in p))
        (th / f'de_{i}.md').write_text(de, encoding='utf8', newline='\n')
    print(f'\n▶ Đề {so_de} Sonnet: {th.relative_to(tap)}/de_1..{so_de}.md ({n} shot, chia {", ".join(str(len(p)) for p in phan)}; {len(B)} shot máy đã bắt lỗi nặng)')
    print(f'   Trả lời lưu vào {th.relative_to(tap)}/tra_1..{so_de}.md rồi chạy: python -I -X utf8 tools/chay_khau.py {khau} gop')
    return th


# ---------- gộp trả lời ----------
MUC = re.compile(r'^\W*shot\s*(\d+)\s*[—–\-|:]+\s*(.+?)\s*[—–\-|]+\s*(nặng|nhẹ|nang|nhe)\s*(?:[—–\-|]+\s*(.*))?$', re.I)


def xoa_moc_shot_doi(tap):
    """HD-052: đặt mốc tich_luy = [] trong kiem/storyboard/shot_doi.json sau khi Sonnet đã đọc (gop)."""
    f = tap / 'kiem/storyboard/shot_doi.json'
    try: d = json.loads(f.read_text(encoding='utf8'))
    except (OSError, ValueError): return
    if isinstance(d, dict) and d.get('tich_luy'): d['tich_luy'] = []; f.write_text(json.dumps(d, ensure_ascii=False), encoding='utf8')


def gop(tap, khau):
    tt = doc_tt(tap).get(khau, {}); vong = tt.get('vong')
    if not vong: sys.exit(f'Khâu {khau} chưa có vòng nào. Chạy `chay_khau.py {khau}` trước.')
    th = tap / 'kiem' / khau / f'vong_{vong}'; F = sorted(th.glob('tra_*.md'))
    so_de = tt.get('so_de', SO_DE)
    if len(F) < so_de: print(f'⚠ chỉ có {len(F)}/{so_de} file trả lời trong {th}')
    if not F: sys.exit(1)
    if khau == 'storyboard': xoa_moc_shot_doi(tap)   # Sonnet đã đọc vòng này: vòng sau chỉ thấy shot đổi từ đây (HD-052)
    thieu = [f'thiếu phiếu Sonnet ({len(F)}/{so_de})'] if len(F) < so_de else []
    shot, bo = {}, []
    for f in F:
        for l in f.read_text(encoding='utf8').splitlines():
            l = l.strip().strip('`')
            if not l or l.startswith('#'): continue
            m = MUC.match(l)
            if not m: bo.append(f'{f.name}: {l}'); continue
            n = int(m[1]); nang = m[3].lower() in ('nặng', 'nang'); vd = m[2].strip(); mc = MA_SONNET_RE.match(vd)
            shot.setdefault(n, []).append(dict(van_de=vd[mc.end():] if mc else vd, nang=nang, goi_y=(m[4] or '').strip(), tu=f.stem,
                                               ma=mc[1].lower() if mc else 'khac'))
    B = []
    for n in sorted(shot):
        x = shot[n]; uniq = {}
        for v in x: uniq.setdefault(re.sub(r'\W+', ' ', v['van_de'].lower()).strip(), v)   # trùng nguyên văn thì gộp
        B.append(dict(shot=n, muc='nặng' if any(v['nang'] for v in x) else 'nhẹ', so_agent=len({v['tu'] for v in x}), van_de=list(uniq.values())))
    nang_sonnet = sum(b['muc'] == 'nặng' for b in B); nhe = len(B) - nang_sonnet
    du_may, may = may_nang_con(tap, khau)   # CỔNG = lỗi NẶNG máy (sau lọc miễn hợp lệ) ∪ lỗi nặng Sonnet; thiếu phiếu hoặc thiếu kết quả máy thì chưa sẵn sàng
    if not du_may or 'may_nang' not in tt: thieu.append('thiếu kết quả máy (chạy lại khâu để máy chạy)')
    nang = nang_sonnet + len(may)
    kq = dict(khau=khau, vong=vong, gio=gio(), so_file=len(F), shot_nang=nang_sonnet, shot_nhe=nhe, nang_may=may, thieu=thieu,
              van_de_nang=sum(v['nang'] for b in B for v in b['van_de']), van_de_nhe=sum(not v['nang'] for b in B for v in b['van_de']),
              dong_bo_qua=bo, bang=B, ma_sonnet={m: sum(v.get('ma') == m for b in B for v in b['van_de']) for m in MA_SONNET})
    (th / 'bang.json').write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    md = [f'# Bảng lỗi {khau}, vòng {vong}', '', f'{len(F)} file trả lời · **{nang} shot nặng**, {nhe} shot nhẹ '
          f'({kq["van_de_nang"]} vấn đề nặng, {kq["van_de_nhe"]} nhẹ)', '', '| Shot | Mức | Agent | Vấn đề | Gợi ý |', '|---|---|---|---|---|']
    for b in sorted(B, key=lambda b: (b['muc'] != 'nặng', b['shot'])):
        for v in b['van_de']:
            md.append(f'| {b["shot"]} | {"**nặng**" if v["nang"] else "nhẹ"} | {v["tu"]} ({b["so_agent"]}/{len(F)}) | {v["van_de"]} | {v["goi_y"]} |')
    if bo: md += ['', '## Dòng không đúng mẫu (bỏ qua)', ''] + [f'- {x}' for x in bo]
    (th / 'bang.md').write_text('\n'.join(md) + '\n', encoding='utf8', newline='\n')
    print(f'Gộp {len(F)} file -> {th.relative_to(tap)}/bang.json + bang.md')
    print(f'  {nang_sonnet} shot nặng (Sonnet) + {len(may)} lỗi nặng máy = {nang} nặng; {nhe} shot nhẹ; {kq["van_de_nang"]} vấn đề nặng, {kq["van_de_nhe"]} nhẹ; {len(bo)} dòng sai mẫu bỏ qua')
    for l in may: print(f'  ⛔ máy: {l}')
    if thieu:
        cho = 'chưa sẵn sàng: ' + '; '.join(thieu); print(f'⛔ {cho}')
        cap_nhat(tap, khau, buoc='thieu_ket_qua', nang=nang, nhe=nhe, nang_sonnet=nang_sonnet, nang_may=len(may), cho=cho); return
    if dung_d4(tap) and T4.ten_khau(khau) in TEN4: tran_cu = 10 ** 6   # tập V4.2: trần do cửa dải 4 (sổ), không theo TRAN_VONG
    else: tran_cu = tran(tap, khau)
    if nang and vong >= tran_cu:
        cho = f'người dùng: {DUNG}'; print(f'⛔ Hết trần {tran_cu} vòng mà còn lỗi nặng: {DUNG} ({th.relative_to(tap)}/bang.md)')
    elif nang:
        cho = 'Claude sửa lỗi nặng rồi chạy lại khâu (vòng 2)'; print(f'→ Sửa {nang} lỗi nặng rồi chạy lại: chay_khau.py {khau}')
    else:
        cho = 'phiên cha đăng 2.test'; print('✅ Không còn lỗi nặng. ' + tt.get('dang', 'Chạy `chay_khau.py trang` để dựng trang.'))
    cap_nhat(tap, khau, buoc='da_gop', nang=nang, nhe=nhe, nang_sonnet=nang_sonnet, nang_may=len(may), cho=cho)
    return dong_gop(tap, khau, nang, not nang)


# ---------- dựng trang + phiếu ----------
def bai(s, the):
    m = re.search(rf'<article id="the-{re.escape(the)}".*?</article>', s, re.S); return m


def ghep(tap, the):
    """Bản đăng (ket_qua_dang.html) chỉ thay đúng thẻ của khâu bằng bản mới."""
    d, m = tap / 'ket_qua_dang.html', tap / 'ket_qua.html'
    if not d.exists(): return None
    sd, sm = d.read_text(encoding='utf8'), m.read_text(encoding='utf8'); a, b = bai(sd, the), bai(sm, the)
    if not a or not b: print(f'   ⚠ không tìm thấy thẻ the-{the} để ghép'); return None
    o = tap / 'ket_qua_ghep.html'; o.write_text(sd[:a.start()] + b[0] + sd[a.end():], encoding='utf8', newline='\n')
    print(f'\n▶ Ghép: ket_qua_dang.html + thẻ "{the}" mới -> ket_qua_ghep.html ({o.stat().st_size // 1024} KB)')
    return o


def doc_phieu(tap, f):
    P = tap / 'phieu_duyet.json'
    if not P.exists(): print('   ⚠ chưa có phieu_duyet.json, bỏ qua kiểm phiếu'); return {}
    ph = json.loads(P.read_text(encoding='utf8'))
    p = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(DOC_DUYET), str(f)] + [f'{k}={v}' for k, v in ph.items()],
                       capture_output=True, text=True, encoding='utf8', errors='replace')
    kq = {}
    for l in p.stdout.splitlines():
        m = re.match(r'(\S+) \d+ (CÓ HIỆU LỰC|HẾT HIỆU LỰC|CHƯA CHẤP NHẬN)', l)
        if m: kq[m[1]] = m[2]
    return kq


def kiem_phieu(tap, f):
    print(f'\n▶ Kiểm phiếu duyệt trên {f.name}')
    moi = doc_phieu(tap, f); cu = doc_phieu(tap, tap / 'ket_qua_dang.html') if (tap / 'ket_qua_dang.html').exists() and f.name != 'ket_qua_dang.html' else {}
    mat = [t for t, v in moi.items() if v == 'HẾT HIỆU LỰC' and cu.get(t) == 'CÓ HIỆU LỰC']
    con = [t for t, v in moi.items() if v == 'CÓ HIỆU LỰC']; het_san = [t for t, v in moi.items() if v == 'HẾT HIỆU LỰC' and t not in mat]
    print(f'   còn hiệu lực ({len(con)}): {", ".join(con) or "không"}')
    if het_san: print(f'   đã hết hiệu lực từ trước ({len(het_san)}): {", ".join(het_san)}')
    print(f'   ❗ PHIẾU SẼ MẤT HIỆU LỰC NẾU ĐĂNG ({len(mat)}): {", ".join(mat) or "không có"}')
    return mat


def dung_trang(tap, khau):
    rc, _ = chay(tap, py('tao_trang.py'), 'Dựng trang')
    if rc: print('⛔ tao_trang.py lỗi, dừng.'); cap_nhat(tap, khau, buoc='loi_trang', cho='Claude xem lỗi tao_trang.py'); return False
    f = (ghep(tap, THE[khau]) if khau in THE else None) or tap / 'ket_qua.html'
    mat = kiem_phieu(tap, f)
    if f.name == 'ket_qua_ghep.html':
        m2 = [t for t, v in doc_phieu(tap, tap / 'ket_qua.html').items() if v == 'HẾT HIỆU LỰC']
        print(f'   (nếu đăng nguyên ket_qua.html thay vì bản ghép: {len(m2)} phiếu hết hiệu lực{": " + ", ".join(m2) if m2 else ""})')
    msg = f'SẴN SÀNG ĐĂNG: {rel(f)} (chỉ phiên cha đăng 2.test' + (f'; {len(mat)} phiếu sẽ mất hiệu lực' if mat else '') + ')'
    print(f'\n✅ {msg}'); return dict(file=str(rel(f)), phieu_mat=mat, dang=msg)


# ---------- khoá khâu ----------
def khoa(tap, lenh, khau):
    """khoa_khau.py vao|ra <tập> <khâu>. -> True nếu qua. Trượt: in lỗi, ghi trang_thai buoc='loi_khoa'."""
    rc, ra = chay(GOC, py(str(MA / 'khoa_khau.py'), lenh, str(tap), khau, *(['--cho-chua-lam'] if lenh == 'ra' else [])), f'Khoá khâu ({lenh})')   # ra: mã CHƯA LÀM = nợ khai báo (ĐẠT CÓ NỢ), lỗi khác vẫn trượt
    if rc:
        ly = f'trượt khoá khâu {lenh} (KC-047)'
        print(f'\n⛔ DỪNG: {ly}. ' + ('Ghi dòng nhat_ky.md sau khi đọc md của khâu rồi chạy lại.' if lenh == 'vao'
                                     else 'Viết đủ doi_chieu/<khâu>.md (mọi mã luật, có bằng chứng) rồi chạy lại.'))
        cap_nhat(tap, khau, buoc='loi_khoa', cho=f'Claude sửa: {ly}')
    return rc == 0


# ---------- chạy khâu ----------
def chay_khau(tap, khau, gia_hong=False, khong_anh=False, so_de=1, cua=False):
    if khau == 'trang':
        cap_nhat(tap, 'trang', buoc='dang_chay', cho='tool')
        r = dung_trang(tap, 'trang')
        if r: cap_nhat(tap, 'trang', buoc='san_sang_dang', cho='phiên cha đăng 2.test', **r)
        return 0 if r else 1
    tt = doc_tt(tap).get(khau, {}); vong = tt.get('vong', 0)
    if tt.get('buoc') not in ('cho_tra_loi', 'thieu_ket_qua', None): vong += 1   # vòng cũ đã gộp, hoặc lần trước lỗi (lỗi cũng tính một vòng) -> vòng mới
    vong = max(vong, 1)
    if not cua and vong > tran(tap, khau):
        print(f'⛔ TỪ CHỐI vòng {vong}: trần cứng {tran(tap, khau)} vòng Sonnet mỗi khâu. {DUNG} (người dùng cho thêm thì chạy kèm --them-vong).')
        print(f'   Bảng lỗi: {rel(tap / "kiem" / khau / f"vong_{vong - 1}" / "bang.md")}')
        cap_nhat(tap, khau, buoc='tu_choi', cho=f'người dùng: {DUNG}'); return 3
    print(f'== Khâu {khau}, vòng {vong}/{tran(tap, khau)} · tập {tap.name} ==')
    if not khoa(tap, 'vao', khau): return 1
    cap_nhat(tap, khau, vong=vong, buoc='dang_chay', cho='tool')
    tt2 = doc_tt(tap); tt2.get(khau, {}).pop('may_nang', None); ghi_tt(tap, tt2)   # kết quả máy của vòng cũ không tính: cổng gop đòi may_nang mới
    for i, s in enumerate(SINH[khau]):
        if khong_anh and s == 'storyboard_anh.py': print('\n▶ Bỏ xuất ảnh (--khong-anh)'); continue
        lenh = py('-c', "print('đối chứng 2 / 3 [\"giả hỏng\"]'); raise SystemExit(1)") if gia_hong and i == 0 else py(*lenh_sinh(tap, s))
        rc, ra = chay(tap, lenh, 'Sinh + máy soát' if i == 0 else 'Xuất ảnh')
        dc = re.findall(r'đối chứng\s+(\d+)\s*/\s*(\d+)', ra)
        if dc: cap_nhat(tap, khau, doi_chung=f'{dc[-1][0]}/{dc[-1][1]}')
        if rc:
            ly = f'đối chứng hỏng ({dc[-1][0]}/{dc[-1][1]})' if dc and dc[-1][0] != dc[-1][1] else f'{s} thoát mã {rc}'
            print(f'\n⛔ DỪNG: {ly}. Không viết đề, không dựng trang.')
            cap_nhat(tap, khau, buoc='loi_sinh', cho=f'Claude sửa: {ly}'); return 1
        m = re.search(r'(\d+)\s+chỗ cần xem|máy soát đối chiếu: (\d+) LỖI', ra)
        if m and i == 0: cap_nhat(tap, khau, may_soat=int(m[1] or m[2]))
    ok, nang = chay_may(tap, khau)
    if not ok:
        print('\n⛔ DỪNG: test luật máy hỏng (luật máy không còn đáng tin). Không viết đề.')
        cap_nhat(tap, khau, buoc='loi_sinh', cho='Claude sửa luật máy / test'); return 1
    cap_nhat(tap, khau, may_nang=nang, so_de=so_de)
    viet_de(tap, khau, vong, so_de)
    if not khoa(tap, 'ra', khau): return 1
    r = dung_trang(tap, khau)
    if not r: return 1
    cap_nhat(tap, khau, buoc='cho_tra_loi', cho='Claude giao 3 Sonnet đọc de_*.md, lưu tra_*.md, rồi chạy gop', **r); return 0


# ---------- CỬA DẢI 4 (4.1–4.7): trần cứng do máy ép ----------
# Mỗi lần chạy một khâu dải 4 = một vòng ghi vào sổ chuỗi băm của tập (tools/tap_phim/tran_dai4.py: sổ may_dem nếu tập đã
# niêm phong, không thì so_luot/dai4.jsonl). Trần lấy từ quy_trinh_v42/may_trang_thai_v42.json > dai4, chụp vào sổ ở lần đầu.
# Lần chạy lỗi cũng là một vòng. Hết trần: ghi nợ (sổ + SỔ NỢ trang_thai.md), trả bản tốt nhất, thoát 4; riêng 4.7 thoát 5 (dừng hỏi).
sys.path.insert(0, str(GOC / 'tools/tap_phim'))
import tran_dai4 as T4   # noqa: E402

TEN4 = dict(T4.TEN_MA)   # tên khâu dải 4 -> mã bảng 1 (chỉ để hiện); sinh từ ma_khau, không còn bản sao
MA4 = {m: t for t, m in TEN4.items()}

MA_NHIP = 'M19_nhip_cat_doan'   # mã luật_may chỉ sửa bằng thêm shot ở chia_shot (không vào bộ giải)
HET_TRAN, HOI, VAT_GOC, CHO_NGUOI = 4, 5, 2, 6   # 6 = chờ người (duyet_nhip đoạn đầu); mã chưa dùng ở cửa (0/1/2/3/4/5 đã có nghĩa)
TIEN_2 = tuple(T4.TEN_TIEN_2)                       # chia_shot, storyboard, animatic
DAI3_2 = tuple(T4.MK.KHAU_2[2])                      # dải 3 bảng 2: cửa chỉ kiểm khoá
KHAU_B2 = TIEN_2 + ('duyet_nhip', 'quay') + DAI3_2   # khâu CHỈ cửa bảng 2 nhận (cộng các khâu dải 4 chung)
THU_TU_C = list(T4.MK.KHAU_2[1]) + ['dai3'] + list(T4.MK.KHAU_2[3])   # chuỗi cửa theo thứ tự C (dải 3 gộp một cổng khoá)


def ban(tap): return T4.MK.ban_tap(tap)


def ma4(x, tap=None):
    """tên | bí danh (cong) | mã -> TÊN khâu dải 4, hoặc None nếu không phải khâu dải 4 (bảng 2: thêm tiền kỳ hình, duyet_nhip, quay, dải 3)."""
    b = ban(tap) if tap is not None else None
    t = T4.ten_khau(x, b)
    if t in TEN4 or (b == 2 and t in KHAU_B2): return t
    return None


def hien4(k, tap=None):
    """'<mã> <tên>' của khâu dải 4 để in (mã theo bảng của tập)."""
    try: return f'{T4.MK.ma(k, T4.MK.ban_tap(tap) if tap is not None else None)} {k}'
    except KeyError: return k


def dung_d4(tap):
    """Khâu storyboard/dope đi qua cửa dải 4 ở mọi tập V4.2; Cái loa (tập mặc định, đã đóng băng) giữ luật cũ 2 vòng Sonnet."""
    return tap.resolve() != TAP_MAC_DINH.resolve()


def phien(): return __import__('os').environ.get('CLAUDE_CODE_SESSION_ID')


def so4(tap):
    so = T4.mo_so(tap); tr = so.d4.tran or T4.tran_moi()
    return so, tr


def ghi4(so, tr, **kw):
    if not so.d4.ev and not so.d4.tran: kw['tran'] = tr
    if phien(): kw.setdefault('phien', phien())
    return so.ghi(**kw)


def het_tran(tap, so, tr, k, ly, vat='—'):
    """ghi nợ khâu (một lần), trả bản tốt nhất, in rõ; -> mã thoát 4 (4.7: 5)."""
    ly = '; '.join(ly) if isinstance(ly, list) else ly
    if not so.d4.da_no(k):
        try: ghi4(so, tr, loai='no', khau=k, ly=ly)
        except T4.TuChoi4 as x: print(f'   (sổ từ chối ghi nợ: {x})')
        T4.ghi_so_no(so.P, k, ly, vat)
    v = T4.tra_ban_tot(so.P, so.d4, k)
    print(f'\n⛔ HẾT TRẦN {hien4(k, tap)}: {ly}.')
    if v: print(f'   Giữ bản tốt nhất: vòng {v} (ban_tot/d4/{k}/v{v}/ đã chép về).')
    print(f'   Đã ghi nợ D4-{k} vào SỔ NỢ {rel(so.P / "trang_thai.md")}.')
    if (T4.ten_khau(k) in T4.TEN_HOI_2) if ban(tap) == 2 else (T4.ten_khau(k) == 'kiem_khung'):
        print(f'   {k} có lỗi thấy được / là cổng quay: DỪNG hỏi người dùng (miễn nhóm thấy được chỉ nhận chữ người dùng).')
        print('   Nếu vẫn quay: video còn lỗi thấy được sẽ ra "BẢN NỢ n shot", không có đường chấp nhận bằng Opus.'); return HOI
    print('   Đi tiếp khâu sau, không mài thêm khâu này.'); return HET_TRAN


def canh_bao(so, tr, k, now):
    T = T4.trong_tran(tr, 'khau', k); d = so.d4; c = tr.get('canh_bao', 0.8)
    for ten, a, b in (('vòng', d.vong(k), T['vong']), ('phút', d.phut(k, now), T['phut']), ('token', d.token(k), T['token'])):
        if b and a >= c * b: print(f'   ⚠ {k} đã dùng {a / b:.0%} trần {ten}')


def mo4(tap, k):
    """mở vòng mới -> (so, tr, vòng) hoặc mã thoát (hết trần)."""
    so, tr = so4(tap); now = time.time()
    if so.d4.dang_mo(k):   # lần trước chạy dở (chưa gộp / bị ngắt): vẫn là một vòng đã dùng
        ghi4(so, tr, loai='dong', khau=k, rc=None, nang=None, ly='chạy lại khi vòng trước chưa đóng', bam_nguon=T4.bam_nguon(so.P, tr), ban=[])
    tk, td = T4.do_token(so.d4, k, now, phien())
    ly = so.d4.xet_mo(k, now, tk, td) if so.d4.tran else []
    if ly: return het_tran(tap, so, tr, k, ly)
    v = so.d4.vong(k) + 1; kw = {}
    if T4.luat_dong_bang(so.d4) is None:   # HD-019: lần mở dải 4 đầu tiên chụp bộ luật của tập
        kw['luat'] = T4.chup_luat(GOC)
    if not so.d4.ev: kw['so_do'] = T4.MK.ban_tap(tap)   # sự kiện d4 đầu tiên ghi bảng mã của tập (sổ sau đọc mã qua chuan(x, so_do))
    try: ghi4(so, tr, loai='mo', khau=k, vong=v, token_k=tk, token_d=td, **kw)
    except T4.TuChoi4 as x: return het_tran(tap, so, tr, k, str(x))
    T = T4.trong_tran(tr, 'khau', k)
    print(f'== Cửa dải 4: khâu {hien4(k, tap)}, vòng {v}/{T["vong"]} · trần {T["phut"]} ph, {T["token"] / 1e6:.0f}M token · tập {tap.name} ==')
    if kw: print(f'   Đóng băng luật tập (HD-019): {len(kw["luat"]["ma"])} mã NẶNG; luật thêm sau chỉ VỪA tới tập sau.')
    canh_bao(so, tr, k, now)
    return so, tr, v


def dong4(tap, so, tr, k, v, rc, nang, them=None):
    """đóng vòng; còn lỗi mà không còn vòng -> hết trần (4/5). -> mã thoát cuối.
    them: ô ghi thêm vào sự kiện dong (HD-021: nho {trung, truot}, ma {mã: số NẶNG}); lenh = giây từng lệnh của vòng."""
    now = time.time(); tk, td = T4.do_token(so.d4, k, now, phien())
    truoc = [e['nang'] for e in so.d4.ev if e['loai'] == 'dong' and so.d4.k(e.get('khau')) == so.d4.k(k) and e.get('nang') is not None]
    ban = T4.luu_ban(so.P, so.d4, k, v, tr)
    kw = {kk: vv for kk, vv in (them or {}).items() if vv}
    if LENH: kw['lenh'] = [list(x) for x in LENH]
    ghi4(so, tr, loai='dong', khau=k, rc=rc, nang=nang, vong=v, bam_nguon=T4.bam_nguon(so.P, tr), ban=ban, token_k=tk, token_d=td, **kw)
    T = T4.trong_tran(tr, 'khau', k)
    print(f'   Cửa dải 4: đóng {k} vòng {v} · mã {rc} · nặng {nang} · {so.d4.phut(k, now):.1f}/{T["phut"]} ph · {so.d4.token(k) / 1e6:.2f}/{T["token"] / 1e6:.0f}M token')
    if nang is not None and truoc and nang > truoc[-1]:   # HD-044: trần theo tiến triển
        print(f'   ⚠ VÒNG XẤU (HD-044): tổng NẶNG tăng {truoc[-1]} → {nang}. Đổi chiến lược, không mài theo hướng này.')
        bt = T4.tra_ban_tot(so.P, so.d4, k)
        if bt: print(f'   Đã trả bản tốt nhất: vòng {bt} (ban_tot/d4/{k}/v{bt}/ chép về).')
    if rc or nang:
        ly = so.d4.xet_mo(k, now)
        if ly: return het_tran(tap, so, tr, k, ly + [f'vòng cuối mã {rc}, {nang if nang is not None else "?"} nặng'])
        print(f'   Còn trần: sửa nguồn rồi chạy lại `chay_khau.py {k} --tap <tập>`.')
        print('   ⚡ Lỗi nhỏ 1 shot/câu (anim, động tác, mặt, VFX, tốc đi, chỗ đứng, máy, đạo cụ, cảnh): sửa nguồn rồi chạy làn nhanh `tools/phim/vong_nhanh.py --tap <tập> --loai <loại> --shot <n>` (< 1 phút, không tính vòng), xong mới chạy lại cửa này 1 lần.')
        return rc or 1
    return 0


def _dem_nang(ra):
    m = re.findall(r'(\d+)\s+(?:NẶNG|LỖI)', ra)
    return int(m[-1]) if m else None


def thu_tu(tap, buoc):
    """chạy lần lượt [(tên, argv)]; dừng ở bước mã ≠ 0 -> (rc, nặng, chữ)."""
    rc, ra = 0, ''
    for ten, lenh in buoc:
        rc, ra = chay4(tap, py(*lenh), ten)
        if rc: break
    return rc, _dem_nang(ra) if rc else 0, ra


def P_(f): return str(GOC / f)


LUOT_HOI_TU = 2   # việc 1.3 giai đoạn 1: dope lại tối đa 2 lượt sau lượt đầu


def may_dope_hoi_tu(tap, T):
    """việc 1.3 (HĐ7 07/12): dung_may → layout → dope; rồi dung_may + layout lại theo dáng MỚI của dope (vòng thật duy nhất:
    máy → trong_khung → tang_toc → dáng → dung_may). layout.json không đổi byte thì dừng; đổi thì dope lại, tối đa LUOT_HOI_TU lượt.
    Sửa tốc đi / động tác (dây chuyền máy) ra 0 NẶNG ngay, không cần bộ giải. -> (rc, nặng, chữ) như thu_tu."""
    import hashlib
    bam = lambda: hashlib.sha1((tap / 'layout.json').read_bytes()).hexdigest() if (tap / 'layout.json').exists() else ''
    may = [('Dựng đường máy', [P_('tools/phim/dung_may.py'), '--tap', T]), ('Layout 6L', [P_('tools/phim/layout.py'), '--tap', T])]
    dope = [('Dope nháp (giờ theo giọng)', [P_('tools/phim/dope_sheet.py'), '--tap', T])]
    rc, nang, ra = thu_tu(tap, may + dope)
    for luot in range(1, LUOT_HOI_TU + 1):
        if rc: return rc, nang, ra
        b0 = bam(); rc, nang, ra = thu_tu(tap, may)
        if rc: return rc, nang, ra
        if bam() == b0: print(f'   ✓ máy ↔ dope hội tụ sau {luot} lượt dung_may lại (layout.json không đổi)'); return rc, nang, ra
        print(f'   ↻ máy đổi theo dáng của dope: dope lại (lượt {luot}/{LUOT_HOI_TU})'); rc, nang, ra = thu_tu(tap, dope)
    if not rc: print(f'   ⚠ máy ↔ dope chưa hội tụ sau {LUOT_HOI_TU} lượt: giữ bản cuối (dope khớp layout hiện tại)')
    return rc, nang, ra


# ---------- VÒNG HÌNH HỢP NHẤT 4.3 (HD-033/034/036/040–044/073/082) ----------
MAC_DINH4 = dict(khong_giai=False, khong_sb=False, chi_tiet=False)


def _moi(f, t0):
    return f.is_file() and f.stat().st_mtime >= t0 - 1


def _bam_luat_tap(tap, tr):
    """HD-003: dấu băm mọi thứ luat_sb / luat_may đọc: file nguồn tập (bỏ ô giờ) + code tools/phim, tools/ban_ve + thư mục tập/tap, layout_sua."""
    import hashlib
    h = hashlib.sha256(json.dumps(T4.bam_nguon(tap, tr), sort_keys=True).encode())
    for g in (GOC / 'tools/phim').glob('**/*.py'):
        if '__pycache__' not in g.parts and 'tests' not in g.parts: h.update(g.name.encode()); h.update(g.read_bytes())
    for g in sorted((GOC / 'tools/ban_ve').glob('*.py')): h.update(g.read_bytes())
    for d in ('tap', 'layout_sua'):
        for g in sorted((tap / d).glob('**/*')) if (tap / d).is_dir() else []:
            if g.is_file(): h.update(f'{g.relative_to(tap)}:{g.stat().st_size}:{g.stat().st_mtime_ns}'.encode())
    return h.hexdigest()[:20]


def _nho_luat(tap):
    f = tap / 'kiem/d4/bam_luat.json'
    try: return json.loads(f.read_text(encoding='utf8'))
    except (OSError, ValueError): return {}


def _ghi_nho_luat(tap, ten, bam, rc, nang):
    d = _nho_luat(tap); d[ten] = dict(bam=bam, rc=rc, nang=nang, gio=gio())
    f = tap / 'kiem/d4/bam_luat.json'; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


KQ_LUAT = {'luat_may': 'kiem/may/luat.json', 'luat_sb': 'kiem/storyboard/luat.json'}


def chay_luat(tap, ten, tr, nho=True, them=()):
    """chạy luat_may / luat_sb; nho=True: băm nguồn không đổi so với lần chạy trước và còn file kết quả -> dùng lại (HD-003).
    -> (rc, chữ ra, có_kết_quả_mới_hay_dùng_lại: bool)."""
    T = str(tap); f = tap / KQ_LUAT[ten]; b = _bam_luat_tap(tap, tr) if tr else None
    cu = _nho_luat(tap).get(ten)
    if nho and b and cu and cu.get('bam') == b and f.is_file():
        print(f'\n▶ {ten}: băm nguồn + code không đổi từ {cu.get("gio")} -> dùng kết quả cũ (HD-003), {cu.get("nang")} NẶNG')
        return cu['rc'], f'{ten}: {cu.get("nang")} NẶNG (bộ nhớ)', True
    t0 = time.time()
    rc, ra = chay4(tap, py(P_(f'tools/phim/{ten}.py'), '--tap', T, *them), 'Luật máy' if ten == 'luat_may' else 'Luật storyboard (gia tăng)')
    ok = rc in (0, 1) and 'Traceback' not in ra and _moi(f, t0)
    if ok and b and not them:
        L = T4.doc_loi(f) or []; _ghi_nho_luat(tap, ten, b, rc, sum(x.get('muc') in ('NANG', 'NHAP') for x in L))
    return rc, ra, ok


def _nho_anh(ra):
    """trúng/trượt bộ nhớ ảnh trong đầu ra luat_sb (phần X) -> {trung, truot} hoặc {}."""
    m1 = re.search(r'(\d+)\s*(?:shot\s*)?trúng', ra) or re.search(r'trúng\D{0,6}(\d+)', ra)
    m2 = re.search(r'(\d+)\s*(?:shot\s*)?trượt', ra) or re.search(r'trượt\D{0,6}(\d+)', ra)
    return dict(trung=int(m1[1]), truot=int(m2[1])) if m1 and m2 else {}


def doc_sonnet_som(tap, bam):
    """HD-034/036: dòng nặng của Sonnet đọc sớm (kiem/d4/tra_doc_som.md) vào cùng bảng; dòng của shot đã đổi băm từ lúc ra đề thì coi
    là đã xử lý (shot sẽ được Sonnet 4.4 đọc lại). -> [lỗi] hoặc None khi chưa có trả lời."""
    f = tap / 'kiem/d4/tra_doc_som.md'
    if not f.is_file(): return None
    try: b0 = json.loads((tap / 'kiem/d4/de_doc_som.json').read_text(encoding='utf8')).get('bam', {})
    except (OSError, ValueError): b0 = {}
    R = []
    for l in f.read_text(encoding='utf8').splitlines():
        m = MUC.match(l.strip().strip('`'))
        if not m or m[3].lower() not in ('nặng', 'nang'): continue
        n = m[1]
        if b0.get(n) and bam.get(n) and b0[n] != bam[n]: continue
        vd = m[2].strip(); mc = MA_SONNET_RE.match(vd)
        R.append(dict(muc='NANG', ma='S_' + (mc[1].lower() if mc else 'khac'), shot=int(n), loi=vd[mc.end():] if mc else vd))
    return R


def viet_de_doc_som(tap, T, bam):
    """HD-036: vòng 1 của 4.3 ra đề Sonnet độc lập (doc_som.py, phần W). Chưa có tool -> cảnh báo, bỏ qua."""
    f = MA / 'doc_som.py'
    if not f.exists(): print('   ⚠ chưa có tools/phim/doc_som.py (phần W): bỏ qua đề Sonnet đọc sớm (HD-036)'); return None
    rc, _ = chay4(tap, py(str(f), '--tap', T), 'Đề Sonnet đọc sớm')
    (tap / 'kiem/d4').mkdir(parents=True, exist_ok=True)
    (tap / 'kiem/d4/de_doc_som.json').write_text(json.dumps(dict(gio=gio(), bam=bam), ensure_ascii=False), encoding='utf8', newline='\n')
    if rc: print(f'   ⚠ doc_som.py thoát {rc}: đề đọc sớm có thể thiếu'); return None
    return tap / 'kiem/d4/de_doc_som.md'


def mien_so(so):
    return {(int(e['shot']), e['ma']) for e in so.d4.ev if e['loai'] == 'mien' and e.get('ket') == 'MIEN'}


def lap_bang(tap, so, tr, nguon):
    """nguồn lỗi -> bảng hợp nhất (đóng băng luật + miễn sổ)."""
    c = T4.luat_dong_bang(so.d4)
    ma_moi = (T4.quet_ma_nang(GOC) - set(c.get('ma') or [])) if c else set()
    return T4.hop_nhat(nguon, ma_moi, mien_so(so))


def nguon_do_khung(tap, ma=None):
    """Task 5 (K2c): TT01/GOC_MAT/TT02/TT03 của do_khung thành nguồn lỗi cho bảng NẶNG (cửa layout, dope). Chưa có phat_thu.js -> None (CHƯA ĐO, hiện ở 'thiếu nguồn')."""
    sys.path.insert(0, str(MA)); import do_khung as DK
    try: return DK.loi_nang(tap, ma or DK.CUA_LAYOUT)
    except OSError as e: print(f'   ⚠ do_khung thiếu file ({e}): CHƯA ĐO'); return None   # chỉ thiếu file; lỗi mã khác để nổ ra


def kiem_do_khung_dope(tap):
    """cửa dope: TT02/TT03 của do_khung. Thiếu nguồn (chưa có phat_thu.js) hoặc còn NẶNG -> (1, số). Không bao giờ đạt khi CHƯA ĐO."""
    L = nguon_do_khung(tap, ('TT02', 'TT03'))
    if L is None: print('   ✗ do_khung CHƯA ĐO (thiếu phat_thu.js): TT02/TT03 chưa đo được, cửa dope chặn. Dựng phát thử nháp rồi chạy lại.'); return 1, 0
    N = [x for x in L if x['muc'] == 'NANG']
    if N:
        print(f'   ✗ do_khung: {len(N)} lỗi NẶNG TT02/TT03 ở dope: ' + ', '.join(f'{x["ma"]} shot {x["shot"]}' for x in N)[:300])
        (tap / 'kiem/d4').mkdir(parents=True, exist_ok=True); (tap / 'kiem/d4/do_khung_dope.json').write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8')
    return (1 if N else 0), len(N)


def doan_khoa_shot(tap):
    """Task 18b A1: tập shot thuộc đoạn đã khoá nhịp (khoa/nhip.json, giờ theo gio_shot) hoặc None = tập chưa khoá, xét cả tập như cũ."""
    import gio_shot as GS
    try: return GS.shot_doan(tap)
    except (OSError, ValueError, KeyError, AssertionError) as e: print(f'   ⚠ không xác định được đoạn khoá ({e}): xét cả tập'); return None


def loc_doan(nguon, ids):
    """bỏ dòng lỗi của shot ngoài đoạn khoá (shot 0 / không phải số = lỗi chung, giữ). ids None -> nguyên."""
    if ids is None: return nguon
    def ok(x):
        try: n = int(x.get('shot', 0))
        except (TypeError, ValueError): return True
        return n == 0 or n in ids
    return {k: ([x for x in v if ok(x)] if isinstance(v, list) else v) for k, v in nguon.items()}


def shot_arg(ids):
    """tập shot -> chuỗi cho --shot ('1-4,7,9-10'); None -> None (mọi shot)."""
    if not ids: return None
    L = sorted(ids); ra = []; a = b = L[0]
    for n in L[1:]:
        if n == b + 1: b = n
        else: ra.append((a, b)); a = b = n
    ra.append((a, b)); return ','.join(str(a) if a == b else f'{a}-{b}' for a, b in ra)


def dem_nang_doan(L, ids):
    """Task 18d A1: số lỗi NẶNG/NHÁP của kết quả luật chỉ tính shot trong đoạn khoá (ids None -> cả tập)."""
    return sum(x.get('muc') in ('NANG', 'NHAP') for x in (loc_doan({'l': L or []}, ids)['l']))


def ly_do_do_khung_doan(R, ids, nang):
    """Task 18d A1: lý do CHẶN của do_khung chỉ tính shot trong đoạn khoá (R = {mã: {shot: ...}}); ids None -> cả tập như cũ."""
    ly = []
    for k in nang:
        sh = sorted((n for n in (R.get(k) or {}) if ids is None or int(n) in ids), key=int)
        if sh: ly.append(f'{k}: {len(sh)} shot NẶNG {sh[:12]} (trong đoạn khoá)' if ids is not None else f'{k}: {len(sh)} shot NẶNG {sh[:12]}')
    return ly


def vong_luat(tap, so, tr, opts):
    """luat_may + luat_sb gia tăng + Sonnet sớm -> (bảng, rc lỗi chạy hoặc 0, chữ ra luat_sb)."""
    rc_m, ra_m, ok_m = chay_luat(tap, 'luat_may', tr, nho=False)
    if rc_m not in (0, 1): return None, rc_m, ''
    nguon = {'luat_may': T4.doc_loi(tap / KQ_LUAT['luat_may']) if ok_m else None}
    ra_s = ''
    if not opts['khong_sb']:
        rc_s, ra_s, ok_s = chay_luat(tap, 'luat_sb', tr, nho=False)
        nguon['luat_sb'] = T4.doc_loi(tap / KQ_LUAT['luat_sb']) if ok_s else None
        if not ok_s: print(f'   ⚠ luat_sb không cho kết quả mới (mã {rc_s}): bảng thiếu luật storyboard')
    bam = _bam_layout(tap, tr)
    s = doc_sonnet_som(tap, bam)
    if s is not None: nguon['sonnet_som'] = s
    nguon['do_khung'] = nguon_do_khung(tap)   # TT01/GOC_MAT/TT02/TT03 (<1 s, chạy cả tập mỗi vòng)
    if nguon['do_khung'] is None: print('   do_khung CHƯA ĐO — sẽ chặn ở cửa dope/phát thử (layout đứng trước phát thử nên chưa có phat_thu.js); TT01/TT02/TT03 không tính đạt.')
    ids = doan_khoa_shot(tap)
    if ids is not None: print(f'   Đoạn đã khoá: chỉ xét {len(ids)} shot trong đoạn (shot ngoài đoạn không vào bảng NẶNG).'); nguon = loc_doan(nguon, ids)
    B = lap_bang(tap, so, tr, nguon)
    if nguon['luat_may'] is None:   # không đọc được luat.json (chạy giả / tool cũ): đếm theo dòng in
        n = _dem_nang(ra_m) or 0
        B['nang'] += [dict(shot=0, ma='?', muc='NANG', loi='luat_may (đếm theo dòng in)', nguon=['luat_may'])] * n
    return B, 0, ra_s


def _bam_layout(tap, tr):
    try: return T4.bam_shot(json.loads((tap / 'layout.json').read_text(encoding='utf8')), tr.get('bo_khoa_gio', []))
    except (OSError, ValueError): return {}


SAO_GIAI = ('layout.json', 'kiem/may/luat.json', 'kiem/may/layout.json', 'kiem/storyboard/luat.json')


def giai_san(tap, so, tr, B, opts):
    """HD-073: còn NẶNG -> chạy bộ giải có sẵn (sua_mat_may, bo_cuc/giai_may --ghi) rồi chấm lại; chỉ nhận khi tổng NẶNG giảm,
    không thì trả nguyên layout + kết quả luật. -> bảng dùng tiếp."""
    import shutil
    if opts['khong_giai'] or not B['nang']: return B
    import hashlib
    fb = tap / 'kiem/d4/giai_khong_giam.json'   # nhớ băm (layout + layout_sua) mà bộ giải đã chạy không giảm: vòng sau cùng băm thì bỏ qua (~60 s)
    ls0 = tap / 'layout_sua'
    bam = hashlib.sha256(json.dumps([_bam_layout(tap, tr), sorted((f.name, f.read_text(encoding='utf8')) for f in ls0.glob('*.json')) if ls0.is_dir() else []],
                                    sort_keys=True, ensure_ascii=False).encode('utf8')).hexdigest()
    try: cu = json.loads(fb.read_text(encoding='utf8')).get('bam')
    except (OSError, ValueError): cu = None
    if cu == bam: print('   Bộ giải (HD-073): layout không đổi từ lần giải không giảm trước: bỏ qua.'); return B
    sao = tap / 'kiem/d4/truoc_giai'
    for r in SAO_GIAI:
        if (tap / r).exists(): (sao / r).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(tap / r, sao / r)
    ls, ls_sao = tap / 'layout_sua', sao / 'layout_sua'   # bộ giải (phần Z) ghi vào layout_sua/<shot>.json: phải chụp + trả cả thư mục này
    shutil.rmtree(ls_sao, ignore_errors=True)
    if ls.is_dir(): shutil.copytree(ls, ls_sao)
    T = str(tap); n0 = len(B['nang']); da = []
    ids = doan_khoa_shot(tap); cd = []
    if ids is not None:   # Task 18b A1: bộ giải chỉ giải các shot thuộc đoạn đã khoá
        import gio_shot as GS; d = GS.doan_khoa(tap); cd = ['--doan', f'{d[0]:g}-{d[1]:g}']; print(f'   Bộ giải: chỉ đoạn {cd[1]} s ({len(ids)} shot).')
    for ten, lenh in (('Bộ giải mặt máy', [P_('tools/phim/sua_mat_may.py'), '--tap', T, *cd]),
                      ('Bộ giải bố cục', [P_('tools/phim/bo_cuc/giai_may.py'), '--tap', T, '--ghi', *cd])):
        if not (GOC / lenh[0]).exists(): print(f'   ⚠ thiếu {lenh[0]}: bỏ qua'); continue
        rc, _ = chay4(tap, py(*lenh), ten); da.append(ten)
    if not da: return B
    rc, _ = thu_tu(tap, [('Dựng đường máy sau giải', [P_('tools/phim/dung_may.py'), '--tap', T]),
                         ('Layout 6L sau giải', [P_('tools/phim/layout.py'), '--tap', T])])[:2]
    B2, rc2, _ = vong_luat(tap, so, tr, opts) if rc == 0 else (None, rc, '')
    if B2 is not None and len(B2['nang']) < n0:
        print(f'   ✅ Bộ giải (HD-073): NẶNG {n0} → {len(B2["nang"])}, nhận bản giải.'); B2['giai'] = dict(truoc=n0, sau=len(B2['nang'])); return B2
    for r in SAO_GIAI:
        if (sao / r).exists(): shutil.copy2(sao / r, tap / r)
    shutil.rmtree(ls, ignore_errors=True)
    if ls_sao.is_dir(): shutil.copytree(ls_sao, ls)
    print(f'   Bộ giải (HD-073): NẶNG {n0} → {len(B2["nang"]) if B2 else "lỗi"}, không giảm: trả nguyên layout + kết quả luật.')
    fb.parent.mkdir(parents=True, exist_ok=True); fb.write_text(json.dumps(dict(gio=gio(), bam=bam)), encoding='utf8', newline=chr(10))
    B['giai'] = dict(truoc=n0, sau=len(B2['nang']) if B2 else None, tra=True); return B


def ghi_bang(tap, so, tr, k, v, B):
    """lịch sử + kẹt + khoá sạch + phiếu + đề miễn + bang_nang.json; in ≤ 20 dòng. -> bảng đã gắn kết quả xét vòng."""
    try: lay = json.loads((tap / 'layout.json').read_text(encoding='utf8'))
    except (OSError, ValueError): lay = {}
    bam = T4.bam_shot(lay, tr.get('bo_khoa_gio', []))
    lich = T4.doc_lich_su(tap, k)
    rec = T4.ban_ghi_vong(B, bam, k, v, T4.bam_nguon(tap, tr).get('layout.json', ''))
    xv = T4.xet_vong(lich, rec); rec['ket'] = xv['ket']; T4.ghi_lich_su(tap, rec)
    sach = {s for s, x in rec['shot'].items() if not x['ma']}
    da_sach = {s for s in rec['shot'] if T4.tim_sach(lich, s) is not None}
    T4.luu_sach(tap, lay, sach)
    thu_muc = tap / 'kiem/d4'
    tai = [dict(shot=s, ban=str(rel(thu_muc / 'sach' / f'{s}.json')), vong_sach=T4.tim_sach(lich, s)) for s in xv['tai_phat']]
    theo_shot = {}
    for d in B['nang']: theo_shot.setdefault(str(d['shot']), []).append(d)
    thang = {}
    for e in so.d4.ev:
        if e['loai'] == 'thang': thang.setdefault(str(e['shot']), {}).setdefault(e['bac'], 0); thang[str(e['shot'])][e['bac']] += 1
    try:   # bậc agent thử bằng tools/phim/thang.py (sổ riêng kiem/d4/thang_da_thu.json {shot: [bậc]}) cũng hiện trên phiếu
        for s_, bs in json.loads((tap / 'kiem/d4/thang_da_thu.json').read_text(encoding='utf8')).items():
            for b_ in bs: thang.setdefault(str(s_), {}).setdefault(b_, 1)
    except (OSError, ValueError, AttributeError): pass
    lich2 = lich + [rec]; mien_de = []; KM = int((tr.get("vong_hinh") or T4.tran_moi().get("vong_hinh") or {}).get("ket_mien", 3))
    for s, L in theo_shot.items():
        if s == '0': continue
        T4.viet_phieu(tap, s, L, lich2, T4.so_do_shot(tap, s), sorted(thang.get(s, {}).items()), khoa=sach & da_sach)
        if xv['ket'].get(s, 0) >= KM: mien_de.append(str(rel(T4.viet_de_mien(tap, s, L, lich2, xv['ket'][s]))))
    kho = sorted((s for s in xv['ket'] if s in theo_shot), key=T4._so_shot)
    nang_chinh = sum(len(L) for s, L in theo_shot.items() if s not in kho)
    de = ['# Đề sửa vòng 4.3 (máy sinh từ phiếu shot, HD-040)', '', 'Trả lời bằng tiếng Việt. Sửa NGUỒN (layout.json / layout_sua) rồi chạy lại cửa.', '']
    de += [f'- Shot {s}: {", ".join(d["ma"] for d in L)} — phiếu `kiem/d4/phieu/{s}.md`' + (' — KẸT: đi làn thang, không sửa trong vòng chính' if s in kho else '')
           for s, L in sorted(theo_shot.items(), key=lambda x: T4._so_shot(x[0])) if s != '0']
    de += ['', '## Điều cấm'] + ['- ' + c for c in T4.DIEU_CAM]
    thu_muc.mkdir(parents=True, exist_ok=True); (thu_muc / 'de_sua.md').write_text('\n'.join(de) + '\n', encoding='utf8', newline='\n')
    kq = dict(khau=k, vong=v, gio=gio(), tong=len(B['nang']), nang_chinh=nang_chinh, ma=B['ma'], thieu=B['thieu'], nang=B['nang'], vua=B['vua'],
              ket={s: xv['ket'][s] for s in kho}, lan_kho=kho, de_mien=mien_de, tai_phat=tai, lo_sau_0=xv['lo_sau_0'], ping_pong=xv['ping_pong'],
              tang=xv['tang'], truoc=xv['truoc'], khoa=sorted(sach & da_sach, key=T4._so_shot), giai=B.get('giai'),
              di_tiep=bool(B['nang']) and nang_chinh == 0, ve=B.get('ve'))
    (thu_muc / 'bang_nang.json').write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    # ---- in ≤ 20 dòng ----
    In = [f'■ BẢNG NẶNG 4.3 vòng {v}: {len(B["nang"])} NẶNG ({nang_chinh} vòng chính, {len(B["nang"]) - nang_chinh} shot kẹt) · {len(B["vua"])} VỪA'
          + (f' · vòng trước {xv["truoc"]}' if xv['truoc'] is not None else '') + f' → {rel(thu_muc / "bang_nang.json")}']
    if B['ma']: In.append('  theo mã: ' + ', '.join(f'{m} {n}' for m, n in sorted(B['ma'].items(), key=lambda x: -x[1])))
    if B['thieu']: In.append('  ⚠ thiếu nguồn: ' + ', '.join(B['thieu']))
    try:
        sys.path.insert(0, str(MA)); import layout as _LY; mp = _LY.mat_pan(tap)
    except Exception: mp = {}
    if mp: In.append('  ⚠ MẤT PAN (layout_sua bỏ máy chạy, không nhận): ' + ', '.join(f'shot {s} ({v})' for s, v in sorted(mp.items())) + ' — trả máy chạy rồi sửa lại')
    luat_moi = [d for d in B['vua'] if d.get('ghi') == T4.LUAT_MOI]
    if luat_moi: In.append(f'  hạ VỪA {len(luat_moi)} lỗi luật mới (đóng băng, áp tập sau): ' + ', '.join(sorted({d["ma"] for d in luat_moi})))
    for s, L in sorted(theo_shot.items(), key=lambda x: T4._so_shot(x[0]))[:8]:
        In.append(f'  shot {s}: ' + '; '.join(f'{d["ma"]} — {d["loi"][:70]}' for d in L[:2]) + (f' (+{len(L) - 2})' if len(L) > 2 else ''))
    if len(theo_shot) > 8: In.append(f'  … +{len(theo_shot) - 8} shot (xem bang_nang.json)')
    for s in kho:
        g = 'tools/phim/thang.py --shot ' + s if (MA / 'thang.py').exists() else f'tools/chay_khau.py thang --shot {s} --bac 1'
        In.append(f'  ⛓ KẸT shot {s} ({xv["ket"][s]} vòng liền): chuyển thang `python -I -X utf8 {g} --tap <tập>`' + (' · đề miễn Opus đã sinh' if xv['ket'][s] >= KM else ''))
    for x in tai: In.append(f'  ↺ TÁI PHÁT shot {x["shot"]} (sạch ở vòng {x["vong_sach"]}): lấy lại bản sạch {x["ban"]}')
    if xv['lo_sau_0']: In.append('  ⚠ LỘ SAU 0 (shot không đổi mà nay NẶNG: luật/dope/ảnh/shot kề): ' + ', '.join(xv['lo_sau_0']))
    if xv['ping_pong']: In.append('  ⚠ PING-PONG (lỗi/bản quay lại 2 vòng trước): ' + ', '.join(xv['ping_pong']))
    if kq['khoa']: In.append(f'  🔒 khoá {len(kq["khoa"])} shot sạch (không sửa): ' + ', '.join(kq['khoa'][:15]) + (' …' if len(kq['khoa']) > 15 else ''))
    if kq['di_tiep']: In.append('  → vòng chính sạch: đi tiếp 4.4 trên bản tốt nhất, shot kẹt chạy làn thang/miễn song song (HD-082).')
    if B['nang']: In.append(f'  Đề sửa: {rel(thu_muc / "de_sua.md")} · phiếu: {rel(thu_muc / "phieu")}/<shot>.md')
    print('\n' + '\n'.join(In[:20]))
    return kq


def vong_hinh(tap, so, tr, v, opts):
    """4.3 sau khi dựng + dope nháp + giờ: MỘT vòng hình = luat_may + luat_sb gia tăng (+ Sonnet sớm) -> MỘT bảng NẶNG. -> (rc, nặng, thêm)."""
    T = str(tap)
    if v == 1 or not (tap / 'kiem/d4/de_doc_som.json').exists(): viet_de_doc_som(tap, T, _bam_layout(tap, tr))
    B, rc, ra_s = vong_luat(tap, so, tr, opts)
    if B is None: return rc, None, {}
    ve_chia = bool(B['nang']) and all(d['ma'] == MA_NHIP for d in B['nang'])   # SM-136: chỉ còn M19 NẶNG -> không giải máy được (bộ giải không thêm shot)
    if ve_chia: B['ve'] = 'chia_shot'
    else: B = giai_san(tap, so, tr, B, opts)
    kq = ghi_bang(tap, so, tr, 'layout', v, B)
    n = kq['tong']
    if ve_chia:
        print('⛔ DỪNG vat_goc: nhịp cắt đoạn quá chậm (M19_nhip_cat_doan), bộ giải máy không thêm được shot: về chia_shot tăng số dòng S '
              '(⌈giây câu / 1,7⌉ shot mỗi câu; `khoa_nhip.py mo` nếu đã khoá), rồi chạy lại từ chia_shot.')
        return VAT_GOC, n, dict(nho=_nho_anh(ra_s), ma=kq['ma'])
    return (1 if n else 0), n, dict(nho=_nho_anh(ra_s), ma=kq['ma'])


# ---------- CỬA BẢNG 2 (thứ tự C): khoá nhịp + chuỗi ----------
def _khoa_nhip():
    import khoa_nhip as KN   # tools/phim đã nằm trên sys.path (tran_dai4)
    return KN


def vong_cb(tap):
    """số lần mở lại khoá nhịp (vòng CB), đếm bằng sự kiện mo_khoa; không thuộc trần khâu."""
    return T4.mo_so(tap).d4.vong_cb()


def cong_khoa(tap, k):
    """đầu cửa bảng 2: khâu dải 3–4 cần khoa/nhip.json khớp (thiếu/lệch -> thoát 2, chưa mở vòng); khâu dải 4 còn đòi phân vai dày (không thô);
    khâu tiền kỳ hình (chia_shot, storyboard, animatic) sau khoá thì từ chối (sửa phải `khoa_nhip.py mo`). -> None = đi tiếp, số = mã thoát."""
    f = tap / 'khoa/nhip.json'
    if k in TIEN_2:
        if f.exists():
            print(f'⛔ {k}: đã khoá nhịp ({rel(f)}). Muốn sửa nhịp/shot: `python -I -X utf8 -B tools/phim/khoa_nhip.py mo --tap <tập> --ly-do "..."` (ghi sổ, 1 vòng CB), rồi chạy lại.'); return VAT_GOC
        return None
    ok, L = _khoa_nhip().kiem(tap)
    if not ok:
        print(f'⛔ DỪNG vat_goc: {k} cần khoá nhịp khớp (khoa/nhip.json). ' + '; '.join(L)[:400]); return VAT_GOC
    if k == 'layout':
        import layout as LY
        lech = LY.kiem_khoa(tap)
        if lech: print('⛔ DỪNG vat_goc: layout lệch khoá nhịp: ' + '; '.join(lech)[:400]); return VAT_GOC
    if k not in DAI3_2:
        import proxy as PX
        if PX.dang_che_do_tho(tap):
            print(f'⛔ DỪNG vat_goc: {k} không đọc phan_vai_day bản thô ("che_do": "tho"). Chạy khâu phan_vai (dải 3) ghi đè bản thô trước.'); return VAT_GOC
    if k == 'layout':   # KC-062 B2: layout 4.2 không chạy trên khối thô/giữ chỗ của mặt bằng
        import noi_canh as NC
        ok_nc, dong_nc = NC.cong_layout(tap)
        if not ok_nc: print('⛔ DỪNG (thoát 1): layout ' + chr(10).join(dong_nc)); return 1
    return None


def duyet_nhip(tap, doan='D1'):
    """khâu duyet_nhip: không tính trần, không mở vòng. Khoá khớp -> 0 (hỏi một lần, không xin lại); khoá lệch -> 2;
    chưa khoá: cổng CB animatic phải ĐẠT (không thì 1), đoạn đầu -> CHO_NGUOI (6, cả Tự động), đoạn sau -> 1 giao cham-ab."""
    f = tap / 'khoa/nhip.json'
    if f.exists():
        ok, L = _khoa_nhip().kiem(tap)
        if ok: print('✓ duyet_nhip: khoá nhịp khớp, đã duyệt (không xin lại).'); return 0
        print('⛔ duyet_nhip: khoá lệch/thiếu: ' + '; '.join(L)[:400] + '\n   Mở lại bằng `khoa_nhip.py mo` nếu thật sự đổi nhịp.'); return VAT_GOC
    try: ket = json.loads((tap / 'kiem/animatic/cong.json').read_text(encoding='utf8')).get('ket')
    except (OSError, ValueError): ket = None
    if ket != 'ĐẠT':
        print(f'⛔ duyet_nhip: cổng CB animatic chưa ĐẠT ({ket or "chưa chạy"}). Chạy `chay_khau.py animatic --tap <tập>` và sửa tới ĐẠT trước.'); return 1
    m = re.search(r'\d+', str(doan))
    if m and int(m.group()) == 1:
        print('⏸ CHỜ NGƯỜI (mã 6): duyệt lưới ảnh storyboard đoạn đầu (animatic/luoi_doan_01.png + phiếu). Duyệt xong chạy:\n'
              '   python -I -X utf8 -B tools/phim/khoa_nhip.py khoa --tap <tập> --doan D1 --nguoi nguoi_dung --phieu <phiếu>'); return CHO_NGUOI
    print(f'⏸ duyet_nhip {doan}: giao agent cham-ab chấm lưới đoạn này, rồi `khoa_nhip.py khoa --doan {doan} --nguoi cham-ab`.'); return 1


def chuoi(tap, opts=None, tu=None, doan='D1'):
    """chạy lần lượt THU_TU_C (bảng 2), dừng ở khâu thoát khác 0 và trả mã đó. Đã khoá nhịp thì bắt đầu từ duyet_nhip (tiền kỳ hình bị khoá chặn)."""
    if ban(tap) != 2: sys.exit(f'⛔ chuoi chỉ cho tập bảng 2 (tap.json > "so_do": 2); tập {tap.name} là bảng {ban(tap)}')
    if tu is None: tu = 'duyet_nhip' if (tap / 'khoa/nhip.json').exists() else THU_TU_C[0]
    if tu not in THU_TU_C: sys.exit(f'⛔ --tu {tu!r} không có trong {THU_TU_C}')
    for k in THU_TU_C[THU_TU_C.index(tu):]:
        print(f'\n=== chuỗi C: {k} ===')
        rc = cong_khoa(tap, DAI3_2[0]) if k == 'dai3' else chay_d4(tap, k, opts=opts, doan=doan)
        if k == 'dai3' and rc is None: rc = 0; print('✓ dải 3: khoá nhịp khớp (skill chạy dải 3, cửa chỉ kiểm khoá).')
        if rc: print(f'⛔ chuỗi C dừng ở {k} (mã {rc}).'); return rc
    return 0


def chay_d4(tap, k, khong_anh=False, so_de=1, opts=None, doan='D1'):
    """chạy một vòng khâu dải 4 qua cửa. -> mã thoát."""
    opts = dict(MAC_DINH4, **(opts or {}))
    k0 = k; k = ma4(k, tap)   # tên | bí danh | mã bảng của tập -> TÊN (sổ ghi tên)
    if k is None: sys.exit(f'⛔ khâu {k0!r} không có ở bảng {ban(tap)} của tập {tap.name} (bảng 2: tap.json > "so_do": 2)')
    if ban(tap) == 2:
        if k == 'duyet_nhip': return duyet_nhip(tap, doan)
        r = cong_khoa(tap, k)
        if r is not None: return r
        if k == 'boi_canh':   # KC-062 B1: nối b3/boi_canh/canh.json vào tap/nguon/canh.json (không có ảnh: giữ nguyên, nợ như cũ)
            import noi_canh as NC
            rc_nc, dong_nc = NC.noi(tap); print(chr(10).join('   ' + d for d in dong_nc))
            if rc_nc == 1: print('⛔ DỪNG: bối cảnh từ ảnh lệch khuôn, không nối được.'); return 1
            print(f'✓ boi_canh: khoá nhịp khớp; ' + ('đã nối bối cảnh từ ảnh.' if rc_nc == 0 else 'không có ảnh, giữ mặt bằng + khối xám (nợ 3.2).')); return 0
        if k in DAI3_2: print(f'✓ {k}: khoá nhịp khớp. Dải 3 do skill chạy, cửa chỉ kiểm khoá (không mở vòng).'); return 0
    if k in ('storyboard', 'dope') and not dung_d4(tap): return chay_khau(tap, k, False, khong_anh, so_de)
    r = mo4(tap, k)
    if isinstance(r, int): return r
    so, tr, v = r; T = str(tap)
    LENH.clear(); GON.update(bat=not opts['chi_tiet'], nhat_ky=tap / 'kiem' / 'd4' / 'log' / f'{k}_v{v}')
    try: return _chay_d4(tap, so, tr, k, v, T, khong_anh, so_de, opts)
    finally: GON.update(bat=False, nhat_ky=None)


def _chay_d4(tap, so, tr, k, v, T, khong_anh, so_de, opts):
    them = {}; b2 = ban(tap) == 2
    if k == 'chia_shot':   # khâu 2.1 bảng 2: dàn cảnh + dòng shot, bản THÔ (không đòi dong_tac.txt / phan_vai_tay.txt)
        rc, nang, _ = thu_tu(tap, [('Chia shot thô (phan_vai --tho)', [P_('tools/phim/phan_vai.py'), '--tap', T, '--tho'])])
    elif k == 'animatic':   # khâu 2.3: cổng CB + mp4 có tiếng + lưới; thoát 0 / 1 CHẶN / 3 CHƯA ĐỦ
        rc, nang, _ = thu_tu(tap, [('Animatic (cổng CB + mp4 + lưới)', [P_('tools/phim/animatic.py'), '--tap', T, '--doan', opts.get('giay') or '0-20'])])
    elif k == 'quay':   # khâu 4.7 bảng 2 (cổng CD): quay mp4, còn lỗi thấy được thì quay_phat_thu dán nhãn BẢN NỢ
        rc, nang, _ = thu_tu(tap, [('Quay phát thử (bản xem)', [P_('tools/phim/quay_phat_thu.py'), '--tap', T])])
    elif k == 'kiem_vai':
        rc, nang, _ = thu_tu(tap, [('Máy kiểm vai', [P_('tools/phim/kiem_vai.py'), '--tap', T]),
                                    ('Kiểm đầu vào dải 4 (KC-056)', [P_('tools/phim/kiem_dau_vao_d4.py'), '--tap', T])])   # lỗi dữ liệu 2.3/3.1/3.2 trả về khâu nguồn
        if rc == 2: dong4(tap, so, tr, k, v, rc, None); print('⛔ DỪNG vat_goc: kiem_vai thoát 2'); return VAT_GOC
        if b2 and not rc:   # bảng 2: 5F trước thử vai gộp vào cổng CA (chặn cứng, về nguồn)
            rc5, _ = chay4(tap, py(P_('tools/kiem_kich_ban/kiem_b5.py'), '--phim', T, '--khong-studio'), 'Cổng cứng 5F (trước thử vai)')
            if rc5: dong4(tap, so, tr, k, v, rc5, None); print('⛔ DỪNG vat_goc: 5F còn đỏ, không vào thử vai'); return VAT_GOC
    elif k == 'thu_vai':
        if not b2:   # bảng 2: 5F trước đã ở kiem_vai
            rc, ra = chay4(tap, py(P_('tools/kiem_kich_ban/kiem_b5.py'), '--phim', T, '--khong-studio'), 'Cổng cứng 5F')   # Studio cấm theo luật dự án: K10 thiếu place chỉ CB
            if rc:
                dong4(tap, so, tr, k, v, rc, None); print('⛔ DỪNG vat_goc: 5F còn đỏ, không vào thử vai'); return VAT_GOC
        rc, ra = chay4(tap, py(P_('tools/kit/ve_texture_vai.py'), '--tap', T, '--kiem'), 'Kiểm texture vai')
        if rc == 1: rc, ra = thu_tu(tap, [('Vẽ texture vai', [P_('tools/kit/ve_texture_vai.py'), '--tap', T]),
                                          ('Kiểm texture vai', [P_('tools/kit/ve_texture_vai.py'), '--tap', T, '--kiem'])])[::2]
        if rc == 2: dong4(tap, so, tr, k, v, rc, None); print('⛔ DỪNG: thiếu hồ sơ vai (texture thoát 2)'); return VAT_GOC
        nang = 0
        if not rc:
            rc, nang, _ = thu_tu(tap, [('Thử vai', [P_('tools/phim/thu_vai.py'), '--tap', T]),
                                       ('5F sau thử vai', [P_('tools/kiem_kich_ban/kiem_b5.py'), '--phim', T, '--sau-thu-vai', '--khong-studio']),
                                       ('Cổng thử vai', [P_('tools/phim/cong_thu_vai.py'), '--tap', T])])
    elif k == 'layout':
        if not (tap / 'giong_ghep/giong.json').exists() and not _giong_tap(tap):
            dong4(tap, so, tr, k, v, 2, None)
            print('⛔ DỪNG vat_goc: chưa có giọng thật (giong_ghep/giong.json). Giờ shot chốt theo giọng TRƯỚC 4.3 (một nguồn giờ).'); return VAT_GOC
        rc, nang, _ = may_dope_hoi_tu(tap, T)   # dung_may → layout → dope, rồi dung_may lại theo dáng của dope tới khi layout đứng yên (việc 1.3)
        if not rc: rc, nang, _ = thu_tu(tap, [('Giờ layout theo dope', [P_('tools/phim/gio_layout.py'), '--tap', T]),
                                   ('Kiểm giờ một nguồn', [P_('tools/phim/gio_layout.py'), '--tap', T, '--kiem'])])
        if not rc: rc, nang, them = vong_hinh(tap, so, tr, v, opts)   # HD-033: luật máy + luat_sb gia tăng -> MỘT bảng NẶNG
        if b2:   # lệch cỡ cảnh layout so với storyboard: chỉ báo VỪA, không chặn
            import layout as LY
            for x in LY.lech_sb(tap)[:10]: print('   ' + x)
    elif k in ('storyboard', 'dope'):
        if k == 'dope':
            rc, _ = chay4(tap, py(P_('tools/phim/tra_kho_vfx.py'), '--tap', T), 'Tra kho VFX')
            if rc == 2: dong4(tap, so, tr, k, v, rc, None); print('⛔ DỪNG: chạy khâu Tiếng/VFX trước (tra_kho_vfx thoát 2)'); return VAT_GOC
        rc = chay_khau(tap, k, False, khong_anh, so_de, cua=True)
        if rc == 0 and k == 'dope' and b2:   # phát thử đứng SAU dope mà do_khung cần phat_thu.js: dựng NHÁP (không quay) trên dope vừa ghi; chỉ chặn khi dựng lỗi
            rcp, _ = chay4(tap, py(P_('tools/phim/phat_thu.py'), '--tap', T), 'Phát thử nháp (dựng, không quay)')
            if rcp: print('   ✗ dựng phát thử nháp lỗi: không đo được TT02/TT03, cửa dope chặn.'); return dong4(tap, so, tr, k, v, 1, None)
        if rc == 0 and k == 'dope':   # K2c: TT02/TT03 của do_khung chặn cửa dope; thiếu nguồn cũng chặn
            rc2, n2 = kiem_do_khung_dope(tap)
            if rc2: return dong4(tap, so, tr, k, v, 1, n2)
        if rc == 0: print(f'   Cửa dải 4: vòng {k} còn mở tới khi `chay_khau.py {k} gop` đóng (đếm nặng máy + Sonnet).'); return 0
        nang = None
    elif k == 'phat_thu':
        rc, nang, _ = thu_tu(tap, [('Phát thử', [P_('tools/phim/phat_thu.py'), '--tap', T, '--khong-nho'])])   # cửa chính thức nướng đủ (bộ nhớ nướng chỉ cho nháp + làn nhanh, KC-065)
    else:
        nh = f'k10_v{v}'; rc = 0; nang = 0
        ids = doan_khoa_shot(tap)   # Task 18d A1: tập đã khoá nhịp -> cửa chỉ xét shot trong đoạn (như layout --doan); tập không khoá giữ nguyên
        if ids is not None: print(f'   Đoạn đã khoá: kiem_khung chỉ xét {len(ids)} shot trong đoạn.')
        for ten in ('luat_sb', 'luat_may'):   # HD-003: băm nguồn + code không đổi -> dùng kết quả cũ
            rc, ra, _ = chay_luat(tap, ten, tr, nho=not opts.get('khong_nho'))
            if rc and ids is not None:
                nang = dem_nang_doan(T4.doc_loi(tap / KQ_LUAT[ten]), ids); rc = 1 if nang else 0
                print(f'   {ten}: {nang} NẶNG trong đoạn khoá' + ('' if nang else ' (lỗi còn lại ở shot ngoài đoạn, bỏ qua)'))
            if rc: nang = nang if ids is not None else _dem_nang(ra); break
        if not rc and ids is not None:
            rc, nang, _ = thu_tu(tap, [
                ('Chụp 10 khung (đoạn khoá)', [P_('tools/phim/chup_phat_thu.py'), '--tap', T, '--nhan', nh, '--khung', '10', '--luoi', '--shot', shot_arg(ids)]),
                ('Trang khung lỗi', [P_('tools/phim/trang_khung_loi.py'), '--tap', T, '--nhan', nh])])
            if not rc:
                sys.path.insert(0, str(MA)); import do_khung as DK
                ly = ly_do_do_khung_doan(DK.do(DK.nap(tap)), ids, DK.NANG)
                for x in ly: print('   ✗ do_khung ' + x)
                rc = 2 if ly else 0; nang = len(ly)   # cổng phát thử/quay toàn tập (dope 0 LỖI cả tập) không xét: shot ngoài đoạn chưa làm
        elif not rc: rc, nang, _ = thu_tu(tap, [
                                   ('Chụp 10 khung', [P_('tools/phim/chup_phat_thu.py'), '--tap', T, '--nhan', nh, '--khung', '10', '--luoi']),
                                   ('Trang khung lỗi', [P_('tools/phim/trang_khung_loi.py'), '--tap', T, '--nhan', nh]),
                                   ('Cổng phát thử', [P_('tools/phim/cong_phat_thu.py'), '--tap', T, '--nhan', nh, '--khong-chup']),
                                   ('Cổng quay', [P_('tools/phim/do_khung.py'), '--tap', T])])
    return dong4(tap, so, tr, k, v, rc, nang, them)


def _giong_tap(tap):
    try:
        j = json.loads((tap / 'tap.json').read_text(encoding='utf8')).get('giong')
        return bool(j) and (GOC / j / 'giong.json').exists()
    except (OSError, ValueError): return False


def dong_gop(tap, khau, nang, san_sang):
    """`gop` của storyboard/dope đóng vòng dải 4 đang mở (nếu có). -> mã thoát hoặc None (không có vòng mở)."""
    k = ma4(khau, tap)
    if not k or not dung_d4(tap): return None
    so, tr = so4(tap)
    if not so.d4.dang_mo(k): return None
    v = so.d4.vong(k)
    return dong4(tap, so, tr, k, v, 0 if san_sang else 1, nang)


def lenh_thang(tap, shot, bac):
    so, tr = so4(tap)
    if not so.d4.tran: sys.exit('Chưa có vòng dải 4 nào (thang shot khó chỉ sau 4.3).')
    tk, _ = T4.do_token(so.d4, f'thang:{shot}', time.time(), phien())
    try:
        ghi4(so, tr, loai='thang', shot=shot, bac=bac, token_k=tk); n = sum(e['loai'] == 'thang' and str(e['shot']) == str(shot) and int(e['bac']) == int(bac) for e in so.d4.ev)
        print(f'Thang shot {shot}: bậc {bac}, ứng viên {n}/{tr["thang"]["ung_vien"]}.'); return 0
    except T4.TuChoi4 as x:
        print(f'⛔ {x}')
        if not any(e['loai'] == 'no' and str(e.get('shot')) == str(shot) for e in so.d4.ev):
            try: ghi4(so, tr, loai='no', shot=shot, bac=bac, ly=str(x)); T4.ghi_so_no(so.P, 'thang', str(x), f'shot{shot}')
            except T4.TuChoi4 as y: print(f'   (chưa ghi nợ: {y})'); return 1
        print(f'   Shot {shot}: hết thang, đã ghi nợ. Xin miễn (1 phiếu) hoặc đi tiếp.'); return HET_TRAN


def lenh_mien(tap, shot, ma, ket):
    so, tr = so4(tap)
    if not so.d4.tran: sys.exit('Chưa có vòng dải 4 nào.')
    try: ghi4(so, tr, loai='mien', shot=shot, ma=ma, ket=ket)
    except T4.TuChoi4 as x: print(f'⛔ {x}'); return HET_TRAN
    if ket == 'MIEN': print(f'Miễn {ma} shot {shot}: đã ghi (1 phiếu/lỗi, không xin lại).'); return 0
    ghi4(so, tr, loai='no', shot=shot, ma=ma, ly=f'Opus KHÔNG miễn {ma}')
    T4.ghi_so_no(so.P, 'mien', f'Opus KHÔNG miễn {ma}', f'shot{shot}')
    print(f'Opus KHÔNG miễn {ma} shot {shot}: ghi nợ, không quay lại thang, đi tiếp.'); return HET_TRAN


# ---------- tình trạng ----------
def tinh_trang(tap):
    tt = doc_tt(tap); print(f'Tiến độ tập {tap.name} (trang_thai.json)')
    for i, k in enumerate(KHAU, 1):
        x = tt.get(k)
        if not x: print(f'⬜ [Khâu {i}/{len(KHAU)}] {k} — chưa chạy'); continue
        b = x.get('buoc')
        ic = '⛔' if b in ('tu_choi', 'loi_sinh', 'loi_trang', 'loi_khoa') or 'người dùng' in x.get('cho', '') else \
             '✅' if (b == 'da_gop' and not x.get('nang')) or b == 'san_sang_dang' else '⏳'
        ct = [f'vòng {x["vong"]}/{x.get("tran", TRAN_VONG)}' if x.get('vong') else '', f'đối chứng {x["doi_chung"]}' if x.get('doi_chung') else '',
              f'máy soát {x["may_soat"]} chỗ' if 'may_soat' in x else '', f'luật máy {x["may_nang"]} nặng' if 'may_nang' in x else '', f'{x["nang"]} nặng/{x["nhe"]} nhẹ' if 'nang' in x else '',
              f'{len(x["phieu_mat"])} phiếu sẽ mất' if x.get('phieu_mat') else '']
        print(f'{ic} [Khâu {i}/{len(KHAU)}] {k} — {", ".join(c for c in ct if c) or b} — chờ: {x.get("cho", "?")} — {x.get("gio", "")}')


def main():
    a = [x for x in sys.argv[1:] if not x.startswith('-')]; o = [x for x in sys.argv[1:] if x.startswith('--')] + (['--chi-tiet'] if '-v' in sys.argv else [])
    tap = TAP_MAC_DINH
    if '--tap' in sys.argv: tap = pathlib.Path(sys.argv[sys.argv.index('--tap') + 1]).resolve(); a.remove(sys.argv[sys.argv.index('--tap') + 1])
    for n in ('--shot', '--bac', '--ma', '--ket'):
        if n in sys.argv and sys.argv[sys.argv.index(n) + 1] in a: a.remove(sys.argv[sys.argv.index(n) + 1])
    if not a: print(__doc__); return 2
    if a[0] == 'tinh_trang': tinh_trang(tap); return 0
    def op(n, mac=None): return sys.argv[sys.argv.index(n) + 1] if n in sys.argv else mac
    for n in ('--doan', '--giay', '--tu'):
        if n in sys.argv and sys.argv[sys.argv.index(n) + 1] in a: a.remove(sys.argv[sys.argv.index(n) + 1])
    if a[0] == 'chuoi': return chuoi(tap, dict(khong_giai='--khong-giai' in o, khong_sb='--khong-sb' in o, chi_tiet='--chi-tiet' in o, giay=op('--giay')), op('--tu'), op('--doan', 'D1'))
    if a[0] == 'xem4':
        so = T4.mo_so(tap)
        for l in T4.bang(so): print(l)
        for l in T4.bang_lenh(so): print('  ' + l)   # HD-021: giây từng lệnh, bộ nhớ ảnh, NẶNG theo mã
        d = T4.luat_doi(so.d4, GOC)
        if d: print(f'  ⚠ file luật đổi từ lúc đóng băng (HD-020): {", ".join(d)} — NẶNG mã mới chỉ VỪA tới tập sau')
        f = tap / 'kiem/d4/bang_nang.json'
        if f.exists():
            b = json.loads(f.read_text(encoding='utf8'))
            print(f'  bảng NẶNG 4.3 vòng {b.get("vong")}: {b.get("tong")} NẶNG · kẹt {", ".join(b.get("lan_kho") or []) or "không"} · khoá {len(b.get("khoa") or [])} shot sạch')
        return 0
    if a[0] in ('thang', 'mien') and (('-h' in a or '--help' in a) or not op('--shot') or not (op('--bac') if a[0] == 'thang' else (op('--ma') and op('--ket')))):
        print('dùng: chay_khau.py thang --tap <tập> --shot N --bac B' if a[0] == 'thang' else
              'dùng: chay_khau.py mien --tap <tập> --shot N --ma <mã NẶNG> --ket MIEN|KHONG'); return 2
    if a[0] == 'thang': return lenh_thang(tap, int(op('--shot')), int(op('--bac')))
    if a[0] == 'mien': return lenh_mien(tap, int(op('--shot')), op('--ma'), op('--ket'))
    k4 = ma4(a[0], tap)
    if k4 and a[1:2] != ['gop'] and (a[0] not in KHAU or dung_d4(tap)):
        if '--them-vong' in o: sys.exit('⛔ Dải 4: trần do sổ máy giữ (may_trang_thai_v42.json > dai4), --them-vong không nới được. Hết trần thì ghi nợ, đi tiếp.')
        return chay_d4(tap, k4, '--khong-anh' in o, SO_DE if '--ba-sonnet' in o else 1,
                       dict(khong_giai='--khong-giai' in o, khong_sb='--khong-sb' in o, chi_tiet='--chi-tiet' in o, khong_nho='--khong-nho' in o, giay=op('--giay')),
                       op('--doan', 'D1'))
    if a[0] not in KHAU: sys.exit(f'Khâu không hợp lệ: {a[0]} (chọn {", ".join(KHAU)}, 4.1–4.7, {", ".join(TEN4)}, thang, mien, xem4, tinh_trang)')
    if a[1:2] == ['gop']: return gop(tap, a[0]) or 0
    if '--them-vong' in o:   # CHỈ khi người dùng nói rõ cho thêm một vòng (vd. chọn phương án sửa + kiểm lại); ghi lại ai cho, lúc nào
        tt = doc_tt(tap); x = tt.setdefault(a[0], {}); x['tran'] = max(x.get('tran', TRAN_VONG), x.get('vong', 0) + 1)
        x.setdefault('them_vong', []).append(f'{gio()} người dùng cho thêm vòng {x["tran"]}'); ghi_tt(tap, tt)
    return chay_khau(tap, a[0], '--gia-hong' in o, '--khong-anh' in o, SO_DE if '--ba-sonnet' in o else 1)


if __name__ == '__main__': sys.exit(main())
