"""Test trang duyệt M1 của skill phim-kich-ban-tu-sinh: đầu dải 1 (chưa có lời) vẫn ra đủ 11 thẻ, có lời thì điền dữ liệu.
Chạy: python -I -X utf8 -B tools/tap_phim/test_trang_duyet_m1.py   (thoát 0 = đạt)"""
import json, pathlib, re, shutil, subprocess, sys, tempfile
GOC = pathlib.Path(__file__).resolve().parents[2]
TOOL = GOC / 'tools/tap_phim/trang_duyet_m1.py'
THE = ['Lời theo nhịp', 'Hồ sơ vai', 'Nghe thử', 'Duyệt 2', 'Duyệt 3', 'Lời', 'So lời cũ', 'Bảng xương', 'Đọc mù', 'Trạng thái', 'Máy soát', 'Sơ đồ khối', 'Sơ đồ hệ thống']
loi = []

def chay(tap, ra):
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(TOOL), '--tap', tap, '--ra', str(ra)], cwd=GOC, capture_output=True, text=True, encoding='utf8')
    if r.returncode: loi.append(f'{tap}: thoát {r.returncode}\n{r.stderr[-800:]}'); return ''
    return ra.read_text(encoding='utf8')

def the(h):
    return re.findall(r'<button data-i=\d+>([^<]+)</button>', h)

tmp = pathlib.Path(tempfile.mkdtemp(prefix='m1_'))
ten = 'logs/thu_skill/_test_trang_m1_rong'
rong = GOC / ten
try:
    # 1. Tập rỗng: chỉ có tap.json + phiếu niêm phong + de.md
    shutil.rmtree(rong, ignore_errors=True)
    (rong / 'b0').mkdir(parents=True); (rong / 'b1/thi_cot').mkdir(parents=True)
    (rong / 'tap.json').write_text('{}', encoding='utf8')
    (rong / 'b0/phieu_dau_vao.json').write_text(json.dumps({'nhanh': 'A', 'niem_phong': {'sha': 'x'}}), encoding='utf8')
    (rong / 'b1/thi_cot/de.md').write_text('Ở thị trấn này…', encoding='utf8')
    h = chay(ten, tmp / 'rong.html')
    if h:
        if the(h) != THE: loi.append(f'rỗng: thẻ {the(h)}')
        for k in ('✅ 0 Nhận tập', '✅ 1 Nhận đề', '⬜ 2 Vòng 1', '⬜ 6 Viết cả bài', '⬜ Duyệt 2', '⬜ Duyệt 3', 'Sơ đồ khối dải 1'):
            if k not in h: loi.append(f'rỗng: thiếu dòng bước "{k}"')
        if 'const D=' in h: loi.append('rỗng: không được nhúng khung phát khi chưa có lời')
        if 'Chưa có lời' not in h: loi.append('rỗng: thiếu chữ "Chưa có lời"')
    # 2. Tập Cây (đã có lời, giọng, đọc mù, khoá): đủ 10 thẻ + có dữ liệu
    h = chay('tap_cay_tren_dau', tmp / 'cay.html')
    if h:
        if the(h) != THE: loi.append(f'Cây: thẻ {the(h)}')
        for k in ('const D=', '✅ 5c Soát xương', '✅ 6 Viết cả bài', '✅ 10 Khoá lời', '11 Hồ sơ vai', 'Hàng gai', 'Sơ đồ khối dải 1'):
            if k not in h: loi.append(f'Cây: thiếu "{k}"')
finally:
    shutil.rmtree(rong, ignore_errors=True); shutil.rmtree(tmp, ignore_errors=True)
print('\n'.join(loi) if loi else 'ĐẠT: trang M1 rỗng và đầy đều đủ 11 thẻ')
sys.exit(1 if loi else 0)
