"""Hợp đồng tên file của tập phim (C3 hội đồng V4 kit, 29/11/2026).

Mọi tool đọc file của tập qua:  duong_dan(phim, khoa)  -> pathlib.Path
  phim : tên thư mục tập tương đối từ gốc dự án, hoặc đường dẫn tuyệt đối (dùng khi thử)
  khoa : tên loại file, xem BANG bên dưới (python duong_dan.py --phim X in cả bảng)

Quy tắc dò (không đoán bừa):
  - Mỗi loại có danh sách "bậc" tên/vị trí; bậc 1 là tên chuẩn, bậc sau là tên hai tập mẫu từng dùng.
  - Chỉ bậc đầu tiên có file mới được xét. Trong bậc đó nếu thấy nhiều file KHÁC NỘI DUNG
    thì báo NhieuUngVien (liệt kê hết), không chọn; nhiều file giống hệt nhau thì lấy file đầu.
  - Không thấy thì báo KhongThay kèm các chỗ đã dò.
  - Bỏ qua bản lưu (.truoc_*, .bak*, cu_*).

Lệnh:  python -I -X utf8 tools/tap_phim/duong_dan.py --phim "<thư mục tập>" [--khoa <khoa>]
Thoát 0 nếu không có loại NHIEU (hoặc --khoa tìm được), 2 nếu --khoa thiếu, 3 nếu có NHIEU.
"""
import argparse, glob, hashlib, os, pathlib, re, sys

GOC = pathlib.Path(__file__).resolve().parents[2]


class LoiDuongDan(Exception):
    pass


class KhongThay(LoiDuongDan):
    pass


class NhieuUngVien(LoiDuongDan):
    pass


# khoa: (mô tả, [bậc 1, bậc 2, ...]) mỗi bậc là danh sách mẫu glob tương đối từ thư mục tập
BANG = {
    'kich_ban':         ('kịch bản phân vai (md)',               [['b1/kich_ban_phan_vai.md']]),
    'phan_canh':        ('phân cảnh theo câu (1E)',              [['b1/phan_canh.json']]),
    'the_mat':          ('thẻ mặt/nơi/tên (the.json)',           [['b1/the.json']]),
    'the_boi_canh':     ('thẻ bối cảnh',                         [['b1/the_boi_canh.json']]),
    'danh_muc_dao_cu':  ('danh mục đạo cụ',                      [['b1/danh_muc_dao_cu.json']]),
    'bang_duyet_thoai': ('bảng duyệt thoại',                     [['b1/bang_duyet_thoai.json']]),
    'kiem_ke':          ('bảng kiểm kê đạo cụ (b1)',             [['b1/kiem_ke.json']]),
    'nang_luc_dien':    ('năng lực diễn (b0)',                   [['b0/nang_luc_dien.md']]),
    'khoi_xam':         ('khối xám B2',                          [['b2/khoi_xam.json', 'b2/khoi_xam_b2.json']]),
    'thu_vai':          ('bảng thử vai 5F',                      [['b5/thu_vai.md']]),
    'thu_vai_specs':    ('specs thử vai (json)',                 [['b5/thu_vai_specs.json']]),
    'thu_vai_specs_lua': ('specs thử vai (lua)',                 [['b5/thu_vai_specs*.lua']]),
    'cham_anh_5f':      ('chấm ảnh 5F',                          [['b5/cham_anh_5f.md']]),
    'layout':           ('layout shot',                          [['b6/layout.json']]),
    'dope_sheet':       ('dope sheet',                           [['b6/dope_sheet.json', 'b6/dope_sheet_b6.json']]),
    'cat_shot':         ('cắt shot (id, cau, t0, t1)',           [['b6/cat_shot.json']]),
    'shotlist_json':    ('shotlist (json)',                      [['b6/shotlist.json']]),
    'shotlist_luau':    ('ShotList.luau',                        [['b6/ShotList.luau', 'b7/ShotList.luau']]),
    'am_thanh':         ('cue âm thanh',                         [['b6/am_thanh.json', 'b6/am_thanh_b6.json']]),
    'place':            ('place .rbxl của tập',                  [['*.rbxl', 'places/*.rbxl']]),
    'phim_final':       ('video phim cuối',                      [['b9/phim_final_b9_1080.mp4'], ['b9/phim_final_b9.mp4']]),
    'trang_thai':       ('trạng thái tập',                       [['trang_thai.md']]),
    'luat_cho':         ('luật chờ',                             [['luat_cho.md']]),
}
BO_QUA = re.compile(r'\.(truoc|bak)|(^|[\\/])cu_|~$|\.lock$')


def _goc_tap(phim):
    p = pathlib.Path(str(phim))
    return p if p.is_absolute() else GOC / p


def _bam(p):
    return hashlib.sha1(p.read_bytes()).hexdigest()


def tim(phim, khoa):
    """Trả (trang_thai, [Path]) với trang_thai in 'co' | 'thieu' | 'nhieu'. 'co' -> list 1 phần tử."""
    if khoa not in BANG:
        raise KeyError(f'khoá lạ "{khoa}"; có: {", ".join(sorted(BANG))}')
    P = _goc_tap(phim)
    if khoa == 'place': f = place(P); return ('co', [f]) if f else ('thieu', [])
    for bac in BANG[khoa][1]:
        thay = []
        for mau in bac:
            for f in sorted(glob.glob(str(pathlib.Path(glob.escape(str(P))) / mau))):
                f = pathlib.Path(f)
                if f.is_file() and not BO_QUA.search(f.name) and f not in thay:
                    thay.append(f)
        if not thay:
            continue
        if len({_bam(f) for f in thay}) == 1:
            return 'co', [thay[0]]
        return 'nhieu', thay
    return 'thieu', []


def place(phim, chon=None):
    """Một cách chọn place cho mọi tool: chỉ định → khai ở place_dang_dung.txt của tập → file mới nhất (places/ rồi gốc tập). None = chưa có."""
    P = _goc_tap(phim); k = P / 'place_dang_dung.txt'
    c = chon or (k.read_text(encoding='utf8').strip() if k.exists() else '')
    if c: f = pathlib.Path(c); f = f if f.is_absolute() or chon and f.is_file() else P / c; return f if f.is_file() else None
    for ds in (P.glob('places/*.rbxl'), P.glob('*.rbxl'), P.glob('places/*/**/*.rbxl')):
        ds = sorted((f for f in ds if not BO_QUA.search(f.name)), key=lambda f: f.stat().st_mtime)
        if ds: return ds[-1]
    return None


def duong_dan(phim, khoa, thoat=False):
    """Đường dẫn file loại `khoa` của tập `phim`. Lỗi: KhongThay / NhieuUngVien (hoặc sys.exit nếu thoat=True)."""
    tt, ds = tim(phim, khoa)
    if tt == 'co':
        return ds[0]
    P = _goc_tap(phim)
    cho = ' ; '.join(m for bac in BANG[khoa][1] for m in bac)
    if tt == 'thieu':
        e = KhongThay(f'[duong_dan] THIẾU "{khoa}" ({BANG[khoa][0]}) trong {P.name}: đã dò {cho}')
    else:
        e = NhieuUngVien(f'[duong_dan] NHIỀU ỨNG VIÊN cho "{khoa}" trong {P.name} (nội dung khác nhau, không đoán): '
                         + ', '.join(str(f.relative_to(P)) if P in f.parents else str(f) for f in ds))
    if thoat:
        sys.exit(str(e))
    raise e


TAP_CU = 'bao_test_v32'


def nguon(phim, khoa, cu=None, bat_buoc=True):
    """Dùng trong tool: tập cũ bao_test_v32 giữ tên cứng `cu` (tương thích), tập khác dò qua hợp đồng.
    bat_buoc=False: không thấy/nhiều thì trả None; bat_buoc=True: in lỗi rõ và thoát."""
    P = _goc_tap(phim)
    if cu and P.name == TAP_CU:
        return P / cu
    try:
        return duong_dan(phim, khoa)
    except LoiDuongDan as e:
        if bat_buoc:
            sys.exit(str(e))
        return None


def bang(phim):
    out = []
    for k, (mo_ta, _) in BANG.items():
        tt, ds = tim(phim, k)
        P = _goc_tap(phim)
        out.append((k, mo_ta, tt, [str(f.relative_to(P)) for f in ds]))
    return out


def main():
    ap = argparse.ArgumentParser(description='Bảng hợp đồng tên file của một tập')
    ap.add_argument('--phim', required=True)
    ap.add_argument('--khoa')
    a = ap.parse_args()
    P = _goc_tap(a.phim)
    if not P.is_dir():
        sys.exit(f'[duong_dan] không có thư mục tập: {a.phim}')
    if a.khoa:
        try:
            print(duong_dan(a.phim, a.khoa)); return 0
        except LoiDuongDan as e:
            print(e); return 2
    n = {'co': 0, 'thieu': 0, 'nhieu': 0}
    print(f'Hợp đồng tên file · {P.name}')
    for k, mo_ta, tt, ds in bang(a.phim):
        n[tt] += 1
        nhan = {'co': 'CÓ   ', 'thieu': 'THIẾU', 'nhieu': 'NHIỀU'}[tt]
        print(f'{nhan} {k:18s} {mo_ta:34s} {" | ".join(ds)}')
    print(f'Tổng: có {n["co"]}, thiếu {n["thieu"]}, nhiều {n["nhieu"]}')
    return 3 if n['nhieu'] else 0


if __name__ == '__main__':
    sys.exit(main())
