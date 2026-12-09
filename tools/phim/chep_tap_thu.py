"""Chép một tập sang bản thử để chạy skill mà không đụng tập thật (hội đồng 3 Opus 03/12/2026, đề xuất 1).
python -I -X utf8 -B tools/phim/chep_tap_thu.py <tập> [--dich <thư mục>] [--ghi-de] [--giu-so]
- Đích mặc định logs/thu_skill/<tên>_thu: đúng độ sâu 3 cấp mà shim của tập cần (parents[2] = gốc kho).
- Đổi tên thành <tên>_thu: các tool ghi theo tên tập (logs/chup_phat_thu/<tên>, logs/cong_phat_thu/<tên>.json) không ghi đè tập thật.
- Bỏ trang_thai.json (vòng Sonnet cũ đã hết trần làm chay_khau trả rc 3) và timing.jsonl (giờ lần thử không lẫn giờ cũ).
- Mặc định BỎ sổ/trần tập gốc (so_luot/, b0/phieu_dau_vao.json; không chép .may_dem/.moc_so): --giu-so giữ như cũ.
- Giữ mtime (shutil.copy2) để cổng thử vai không báo "kết quả cũ" giả. Bỏ __pycache__.
In đường dẫn bản chép. Thoát 0 xong · khác 0: không phải tập, hoặc đích đã có mà không kèm --ghi-de."""
import argparse, pathlib, shutil, sys

GOC = pathlib.Path(__file__).resolve().parents[2]
DICH_MAC_DINH = GOC / 'logs' / 'thu_skill'
BO = ('trang_thai.json', 'timing.jsonl')


def chep(nguon, dich_goc=DICH_MAC_DINH, ghi_de=False, giu_so=False):
    """Chép <nguon> sang <dich_goc>/<tên>_thu. Trả đường dẫn bản chép."""
    nguon = pathlib.Path(nguon).resolve()
    if not (nguon / 'tap.json').exists(): sys.exit(f'Không phải thư mục tập (thiếu tap.json): {nguon}')
    d = pathlib.Path(dich_goc) / f'{nguon.name}_thu'
    if d.exists():
        if not ghi_de: sys.exit(f'Đã có {d}; thêm --ghi-de để chép lại từ đầu')
        shutil.rmtree(d)
    shutil.copytree(nguon, d, copy_function=shutil.copy2, ignore=shutil.ignore_patterns('__pycache__'))
    for f in BO: (d / f).unlink(missing_ok=True)
    if giu_so: _chep_so(nguon, d)
    else: _bo_so(d)
    return d


def _bo_so(d):
    """Task 18b A2: bản chép không mang sổ/trần của tập gốc (so_luot/, phiếu niêm phong -> sổ may_dem/moc_so của tập thật):
    bỏ so_luot/ và b0/phieu_dau_vao.json để sổ dải 4 của bản chép bắt đầu mới ở so_luot/dai4.jsonl."""
    shutil.rmtree(d / 'so_luot', ignore_errors=True)
    (d / 'b0' / 'phieu_dau_vao.json').unlink(missing_ok=True)


def _chep_so(nguon, d):
    """Sổ lượt: bản chép dùng kho gương/mốc riêng cạnh nó (may_dem._kho_that), chép gương + mốc của tập thật sang đó
    để sổ của bản chép đọc được mà không ghi vào sổ tập thật."""
    import json
    f = nguon / 'b0' / 'phieu_dau_vao.json'
    if not f.exists(): return
    i = (json.loads(f.read_text(encoding='utf8')).get('niem_phong') or {}).get('id')
    if not i: return
    for kho, ten in ((GOC / 'logs' / 'may_dem', f'{i}.jsonl'), (GOC / 'moc_so', f'{i}.json')):
        if (kho / ten).exists():
            (d.parent / ('.may_dem' if kho.name == 'may_dem' else '.moc_so')).mkdir(exist_ok=True)
            shutil.copy2(kho / ten, d.parent / ('.may_dem' if kho.name == 'may_dem' else '.moc_so') / ten)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('tap'); ap.add_argument('--dich', default=str(DICH_MAC_DINH)); ap.add_argument('--ghi-de', action='store_true'); ap.add_argument('--giu-so', action='store_true', help='giữ sổ/trần tập gốc (so_luot, niêm phong, .may_dem, .moc_so) như cũ')
    a = ap.parse_args()
    print('BẢN CHÉP:', chep(a.tap, a.dich, a.ghi_de, a.giu_so))


if __name__ == '__main__':
    main()
