"""Tạo khung thư mục tập (G5+G6 hội đồng Hollywood, 29/11/2026).

Dùng:  python -I -X utf8 tools/tap_phim/tao_tap.py <thư mục chạy> --tien-to "Ten tap 29.11"
Ra:    <thư mục chạy>/b0..b9, logs/, places/, trang_thai.md (có SỔ NỢ cố định), luat_cho.md, tien_to_place.txt;
       đăng ký thư mục vào .gitignore (chỉ giữ chữ + code, bỏ ảnh/video/place) để lưu mốc bằng luu_moc.py.
Chạy lại an toàn: không ghi đè file đã có.
"""
import argparse, pathlib, sys
GOC = pathlib.Path(__file__).resolve().parents[2]
BO = ['b0', 'b1', 'b2', 'b3', 'b4', 'b5', 'b6', 'b7', 'b8', 'b9', 'logs', 'places']
TRANG_THAI = """# Trạng thái tập {ten}

## Khối vừa xong
(chưa có)

## File kết quả · quyết định · việc kế
(chưa có)

## SỔ NỢ
<!-- Mỗi nợ một hàng. Không xoá hàng: trả xong thì đổi cột Trạng thái thành `da_tra`. kiem_so_sach.py đọc bảng này. -->
| Mã | Khâu | Shot/câu | Nợ gì | Vì sao để lại | Trả ở khâu | Trạng thái |
|---|---|---|---|---|---|---|

## Thời gian chờ người dùng
<!-- buoc_timer.py ... note "cho duyet Kx" lúc bắt đầu chờ và "het cho Kx" lúc có trả lời -->
"""
LUAT_CHO = """# Luật chờ ghi vào V4 (luật 5 của 00_LOI)
| Mã luật | Chữ định ghi | Lý do | Khâu |
|---|---|---|---|
"""
GIU = ['json', 'luau', 'lua', 'md', 'txt', 'py', 'mjs', 'ass', 'srt', 'jsonl', 'csv']


def dang_ky_git(ten):
    gi = GOC / '.gitignore'; s = gi.read_text(encoding='utf8')
    if f'!/{ten}/' in s: return False
    khoi = ['\n# Dữ liệu tập (G6): chỉ chữ + code; lưu mốc bằng tools/tap_phim/luu_moc.py', f'!/{ten}/', f'/{ten}/**', f'!/{ten}/**/']
    khoi += [f'!/{ten}/**/*.{d}' for d in GIU] + [f'/{ten}/**/__pycache__/', f'/{ten}/**/node_modules/']
    gi.write_text(s.rstrip('\n') + '\n' + '\n'.join(khoi) + '\n', encoding='utf8', newline='\n'); return True


def ghi_so_do(P):
    """tập MỚI dùng bảng khâu 2 (thứ tự C): ghi tap.json {"so_do": 2}. Đã có tap.json thì giữ nguyên (không đè; bản chép tập cũ giữ so_do của gốc)."""
    f = pathlib.Path(P) / 'tap.json'
    if not f.exists(): f.write_text('{"so_do": 2}\n', encoding='utf8', newline='\n'); return True
    return False


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('thu_muc'); ap.add_argument('--tien-to', default=''); ap.add_argument('--chi-git', action='store_true')
    a = ap.parse_args(); ten = a.thu_muc.replace(chr(92), '/').strip('/')
    if '/' in ten: sys.exit('thư mục chạy phải nằm ngay dưới gốc dự án (không có dấu /)')
    P = GOC / ten
    if a.chi_git:  # tập đã có: chỉ đăng ký git, không tạo file nào trong thư mục tập
        if not P.is_dir(): sys.exit(f'không có thư mục {ten}')
        print('[tao_tap]', ten, 'đã đăng ký git' if dang_ky_git(ten) else 'đã có trong .gitignore'); return
    sys.path.insert(0, str(GOC / 'tools/kho_kit')); import loi_kit
    loi = loi_kit.kiem()  # N8: thiếu thân / tuổi / mã = không tạo tập
    if loi: sys.exit('\n'.join('LỖI lõi kit: ' + x for x in loi) + '\n[tao_tap] DỪNG: lõi kit thiếu, chưa tạo gì')
    moi = not P.exists()
    for d in BO: (P / d).mkdir(parents=True, exist_ok=True)
    tao = []
    for f, nd in [('trang_thai.md', TRANG_THAI.format(ten=ten)), ('luat_cho.md', LUAT_CHO)] + (
            [('tien_to_place.txt', a.tien_to + '\n')] if a.tien_to else []):
        if not (P / f).exists(): (P / f).write_text(nd, encoding='utf8', newline='\n'); tao.append(f)
    if moi or (P / 'kit_loi').exists():  # tập cũ chạy lại: không chép, không hồi tố
        loi = loi_kit.chep(P)
        if loi: sys.exit('\n'.join('LỖI lõi kit: ' + x for x in loi))
    if moi and ghi_so_do(P): tao.append('tap.json (so_do: 2)')
    g = dang_ky_git(ten)
    print(f'[tao_tap] {ten}: tạo {", ".join(tao) or "không file mới"}; .gitignore {"đã đăng ký" if g else "đã có"}')
    if not a.tien_to and not (P / 'tien_to_place.txt').exists(): print('  NHỚ: chưa có tien_to_place.txt (H13), chạy lại với --tien-to')


if __name__ == '__main__': main()
