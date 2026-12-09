"""Trang tập theo khuôn M2 (luật 04/12/2026, người dùng): chạy tập nào thì trang tập đó lấy khuôn y chang trang M2
(https://claude.ai/artifact/8mmeDdYWXpW3jhbYASy5Nh): đủ thẻ, đủ nhóm, đủ sơ đồ; khâu chưa chạy chỉ hiện khung (Chưa làm).
Chạy tới khâu nào thì điền khâu đó rồi đổ lại CÙNG link. Không tự dựng trang kiểu khác, không bớt thẻ.
Khuôn gốc = M2 bản 40 (người dùng chốt 04/12) ở tools/phim/khuon_m2/ (ban40/ + khung.json): `kiem` so thẻ, nhóm, 6 chỗ gắn 3D
và khung 3D Gà R6 ở thẻ Hồ sơ với khung.json. Trang sinh bằng tools/phim/tao_trang.py + lop_3d.py; thẻ ↔ khâu từ ma_khau.THE_KHAU.
python -I -X utf8 -B tools/phim/trang_m2.py khuon                            # rút lại khung.json từ khuon_m2/ban40/index.html

python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> rong                 # đầu tập: tap_m2.json {xong: []} + ket_qua.html rỗng
python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> dien 2.1 2.2 [--dai 3]  # khâu xong: thêm mã, sinh lại
python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> dang 2.1 [--phien <tên>]  # khâu vừa mở phiên/đang chờ duyệt: chấm xanh đầu hàng cột trái
python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> bo 2.1                # người dùng duyệt Đạt (hoặc đóng phiên): bỏ chấm xanh
python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> link <url>           # ghi link artifact của tập (đổ lại cùng link)
python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> kiem                 # so số thẻ/nhóm với khuôn M2, in mã đã điền + link
Trang có trình phát (audio/video src tương đối, vd nghe thử 2.4, animatic doan_NN.mp4 ở thẻ 2.3/2.4) thì `kiem` in danh sách file phải publish kèm (files, cùng đường dẫn).
Ra: <tập>/ket_qua.html (publish_files vào link trong tap_m2.json; chưa có link thì tạo artifact mới rồi chạy `link`).
Thoát 0 xong · 1 trang lệch khuôn M2 · 2 sai lệnh/mã khâu."""
import json, pathlib, re, subprocess, sys

MA_DIR = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(MA_DIR))
import ma_khau  # noqa: E402

TAO_TRANG = MA_DIR / 'tao_trang.py'


def doc(tap):
    f = tap / 'tap_m2.json'
    return json.loads(f.read_text(encoding='utf8')) if f.exists() else None


def ghi(tap, d):
    (tap / 'tap_m2.json').write_text(json.dumps(d, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n')


def sinh(tap):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(TAO_TRANG), '--tap', str(tap)], capture_output=True, text=True, encoding='utf8')
    if r.returncode: sys.stderr.write(r.stdout + r.stderr); sys.exit(f'tao_trang.py lỗi (mã {r.returncode})')
    return tap / 'ket_qua.html'


THE_MOI = ['am-tam', 'chia-shot', 'animatic', 'duyet-nhip', 'quay']   # 5 thẻ của 5 khâu chỉ có ở bảng 2 (Task 19)
NHOM_2 = ['Xem trước', 'Dải 1 · Câu chuyện', 'Dải 2 · Tiền kỳ hình, khoá nhịp', 'Dải 3 · Tài sản', 'Dải 4 · Layout, diễn, cổng, quay', 'Theo dõi']
KHUON = MA_DIR / 'khuon_m2'   # khuôn gốc: M2 bản 40 (04/12, người dùng chốt "bảng 40 đúng ý"): ban40/ (trang + d/ + dt/), khung.json rút từ trang


def rut_khung(html):
    """Khung UI của một trang: thẻ, nhóm, chỗ gắn 3D {chỗ: thẻ}, có người Gà R6 3D (GA_R6 + NGUOI_3D + chỗ Hồ sơ) không."""
    ids, nhom, _ = do_trang(html)
    cho = {c: t for t, c in re.findall(r'<article id="the-([a-z-]+)"[^>]*><div class="gn-them" id="([a-z-]+)"', html)}
    return dict(the=ids, nhom=nhom, cho=cho, nguoi_3d=bool('GA_R6' in html and 'function NGUOI_3D' in html and cho.get('gn-nhan-vat') == 'ho-so'))


def khuon_day():
    """khung.json của khuôn (rút từ ban40/index.html bằng lệnh `khuon`)."""
    return json.loads((KHUON / 'khung.json').read_text(encoding='utf8'))


def khuon(ban=1):
    """(id thẻ theo thứ tự, tên nhóm) của khuôn M2 bản 40; bảng 2 thêm 5 thẻ mới (khoá the_moi) và nhóm theo 5 dải (nhom_2)."""
    k = khuon_day()
    return (k['the'] + k['the_moi'], k['nhom_2']) if int(ban) == 2 else (k['the'], k['nhom'])


def so_khuon(html, ban=1):
    """Lỗi lệch khuôn bản 40 của một trang theo bảng mã `ban`: thẻ, nhóm, chỗ gắn 3D, người Gà R6 ở Hồ sơ."""
    k, t = khuon_day(), rut_khung(html); loi = []
    k_the, k_nhom = khuon(ban)
    if sorted(t['the']) != sorted(k_the): loi.append(f'thẻ lệch khuôn: thiếu {sorted(set(k_the) - set(t["the"]))}, thừa {sorted(set(t["the"]) - set(k_the))}')
    if t['nhom'] != k_nhom: loi.append(f'nhóm lệch khuôn: {t["nhom"]} ≠ {k_nhom}')
    if t['cho'] != k['cho']: loi.append(f'chỗ gắn 3D lệch khuôn: {t["cho"]} ≠ {k["cho"]}')
    if not t['nguoi_3d']: loi.append('thiếu khung 3D Gà R6 ở thẻ Hồ sơ (GA_R6 + NGUOI_3D + gn-nhan-vat)')
    cu = mo_hinh_cu(html)
    if cu: loi.append(f'mô hình R6 cũ (ảnh người không vẽ bằng Gà R6, thiếu data-mo-hinh="ga_r6"): ' + ', '.join(f'thẻ {k} {n} ảnh' for k, n in cu.items()) + ' — chạy lại tool sinh thẻ (dong-tac: tools/phim/dong_tac.py, storyboard: tools/phim/storyboard.py, --tap <tập>)')
    return loi


def mo_hinh_cu(html):
    """{thẻ: số ảnh người vẽ sẵn chưa có dấu data-mo-hinh="ga_r6"} (luật người Gà R6 95f1470, 04/12): img.ng (ảnh động 2.1 động tác + mặt, dong_tac.py)
    và img.sb (khung storyboard 4.4, storyboard.py: chup_3d + đo lưới Gà). Ảnh sinh bằng bản tool cũ (khối R6 + tóc) không có dấu."""
    ra = {}
    for the, s in re.findall(r'<article id="the-([a-z-]+)"(.*?)</article>', html, re.S):
        n = len([x for x in re.findall(r'<img class="(?:ng|sb)"[^>]*>', s) if 'data-mo-hinh="ga_r6"' not in x])
        if n: ra[the] = n
    return ra


def do_trang(html):
    """(id thẻ, tên nhóm, {id: trạng thái}) đọc từ ket_qua.html."""
    ids = re.findall(r'<article id="the-([a-z-]+)"', html)
    nhom = re.findall(r'<div class="nhom"><span>([^<]+?) <b', html)
    tt = dict(re.findall(r'<article id="the-([a-z-]+)"[^>]*>(?:<div class="gn-them" id="[a-z-]+"></div>)?<header><h2>(?:<span class="so-khau">[^<]*</span> )?[^<]*</h2><span class="tt (\w+)"', html))
    return ids, nhom, tt


def kiem(tap):
    f = tap / 'ket_qua.html'
    if not f.exists(): print('LỖI chưa có ket_qua.html, chạy `rong` trước'); return 1
    ht = f.read_text(encoding='utf8'); ids, nhom, tt = do_trang(ht)
    kem = sorted(set(re.findall(r'<(?:audio|video|source|script)[^>]*\ssrc="([^"#:]+)"', ht)))   # file trang nạp (nghe thử 2.4, d/gn_*.js lớp 3D): publish kèm, cùng đường dẫn
    kem = sorted(set(kem) | set(re.findall(r'<img[^>]*\ssrc="(animatic/[^"#:]+)"', ht)))   # 07/12: lưới animatic ở thẻ 2.3/2.4
    vid = sorted(set(re.findall(r'<video[^>]*\ssrc="([^"#:]+)"', ht)))
    ban = ma_khau.ban_tap(tap); B = ma_khau.bang(ban); TK = ma_khau.the_khau(ban)
    k_ids, _ = khuon(ban)
    loi = so_khuon(ht, ban)
    d = doc(tap) or {}
    xong = set(d.get('xong', []))
    for x in ids:
        k = TK.get(x) or {'gai-tra': 'kich_ban', 'kho-dien': 'phan_vai'}.get(x)
        if k and B['MA'][k] not in xong and tt.get(x) != 'cho': loi.append(f'thẻ {x} (khâu {B["MA"][k]} chưa điền) không ở Chưa làm')
    print(f'{len(ids)} thẻ / khuôn {len(k_ids)}, {len(nhom)} nhóm; đã điền: {", ".join(sorted(xong)) or "chưa khâu nào"}; link: {d.get("link") or "chưa có"}')
    loi += [f'thiếu file kèm {x}' for x in kem if not (tap / x).exists()]
    if kem: print('Publish kèm file (files, cùng đường dẫn): ' + ', '.join(kem))
    if vid: print('Video duyệt nhịp (publish kèm, cùng đường dẫn): ' + ', '.join(f'{x} ({(tap / x).stat().st_size / 1e6:.1f} MB)' if (tap / x).exists() else x for x in vid))
    for l in loi: print('LỖI', l)
    print('ĐẠT' if not loi else f'{len(loi)} LỖI')
    return 1 if loi else 0


def main(a):
    if a[:1] == ['khuon']:   # rút lại khung.json từ ban40/index.html (chỉ khi người dùng chốt bản khuôn mới)
        k = rut_khung((KHUON / 'ban40/index.html').read_text(encoding='utf8'))
        k = {'_ghi_chu': 'Khuôn M2 bản 40 (người dùng chốt 04/12/2026). Mọi trang tập: đủ thẻ, nhóm, chỗ gắn 3D này; Hồ sơ luôn có người Gà R6. Tập bảng 2 (tap.json so_do 2): thêm the_moi và nhóm nhom_2. Rút bằng: trang_m2.py khuon', **k, 'the_moi': THE_MOI, 'nhom_2': NHOM_2}
        (KHUON / 'khung.json').write_text(json.dumps(k, ensure_ascii=False, indent=1) + '\n', encoding='utf8', newline='\n'); print(KHUON / 'khung.json'); return 0
    if '--tap' not in a: sys.exit(__doc__)
    i = a.index('--tap'); tap = pathlib.Path(a[i + 1]).resolve(); a = a[:i] + a[i + 2:]
    if not (tap / 'tap.json').exists(): print(f'Không phải thư mục tập: {tap}'); return 2
    lenh = a[0] if a else 'kiem'
    d = doc(tap)
    if lenh == 'rong':
        ghi(tap, {'_ghi_chu': 'trang_m2.py: mã khâu đã điền vào trang tập (khuôn M2) + link artifact của tập', 'xong': [], 'link': (d or {}).get('link', '')})
        print(sinh(tap)); return kiem(tap)
    if lenh == 'dien':
        if d is None: print('Chưa có tap_m2.json: chạy `rong` trước'); return 2
        B = ma_khau.bang(ma_khau.ban_tap(tap))   # mã khâu theo bảng của tập (bảng 2 = thứ tự 29 bước)
        ma = [x for x in a[1:] if re.fullmatch(r'\d\.\d', x)]
        if '--dai' in a: ma += [B['MA'][k] for k in B['KHAU'][int(a[a.index('--dai') + 1]) - 1]]
        sai = [x for x in ma if x not in B['MA'].values()]
        if sai or not ma: print(f'Mã khâu sai hoặc trống: {sai}'); return 2
        d['xong'] = sorted(set(d['xong']) | set(ma), key=lambda x: tuple(map(int, x.split('.'))))
        ghi(tap, d); print(sinh(tap)); return kiem(tap)
    if lenh in ('dang', 'bo'):
        if d is None: print('Chưa có tap_m2.json: chạy `rong` trước'); return 2
        ma = [x for x in a[1:] if re.fullmatch(r'\d\.\d', x)]
        sai = [x for x in ma if x not in ma_khau.bang(ma_khau.ban_tap(tap))['MA'].values()]
        if sai or not ma: print(f'Mã khâu sai hoặc trống: {sai}'); return 2
        dg = d.setdefault('dang', {}); ph = a[a.index('--phien') + 1] if '--phien' in a else ''
        for x in ma:
            if lenh == 'dang': dg[x] = ph
            else: dg.pop(x, None)
        ghi(tap, d); print(sinh(tap)); print('Chấm xanh (đang có phiên):', ', '.join(sorted(dg)) or 'không'); return kiem(tap)
    if lenh == 'link':
        if d is None: print('Chưa có tap_m2.json: chạy `rong` trước'); return 2
        d['link'] = a[1]; ghi(tap, d); print('Đã ghi link', a[1]); return 0
    if lenh == 'kiem': return kiem(tap)
    print(__doc__); return 2


if __name__ == '__main__':
    sys.exit(main(sys.argv[1:]))
