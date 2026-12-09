"""Khâu nhận của 3.2 Bối cảnh dựng từ ảnh (skill dung-boi-canh-tu-anh) — chỉ đọc, không ghi file nào.
Đầu ra 3.2 cố định: <tập>/b3/boi_canh/canh.json (khoá = tên nơi, trùng khoá trong tap/nguon/canh.json của 3.1).
Kiểm: mỗi nơi có trong mặt bằng 3.1, có goc/hop/khoi đúng khuôn mà thu_vai.boi_canh đọc (khối [tên, ?, x0, x1, y0, y1, z0, z1, màu?]),
khung x (hop) chồng khung nơi cùng tên, và báo thiếu `mark` (mốc chỗ đứng: phải lấy từ mặt bằng 3.1 khi ghép).
Dải 4 chỉ đọc tap/nguon/canh.json: bước nối `tools/phim/noi_canh.py` (KC-062, cửa boi_canh gọi) chép khối sang đó; dòng NỢ `noi_boi_canh_anh` in khi chưa nối.
Chạy: python -I -X utf8 -B tools/phim/kiem_boi_canh_anh.py --tap <tập>
Thoát: 0 khớp khuôn · 1 lệch khuôn (dòng LỖI) · 2 không có file bối cảnh từ ảnh (dùng mặt bằng 3.1 + khối xám, nợ 3.2)."""
import argparse, json, pathlib, sys

GOC = pathlib.Path(__file__).resolve().parents[2]
ANH = 'b3/boi_canh/canh.json'
MB = 'tap/nguon/canh.json'


def so(x):
    return isinstance(x, (int, float)) and not isinstance(x, bool)


def kiem(T):
    """-> (mã thoát, [dòng in])."""
    fa, fm = T / ANH, T / MB
    if not fa.exists():
        return 2, [f'không có {ANH}: dải 4 dùng {MB} (mặt bằng 3.1 + khối xám), giữ nợ 3.2']
    out, loi = [], 0
    try:
        A = json.loads(fa.read_text(encoding='utf8'))
    except ValueError as e:
        return 1, [f'LỖI {ANH} hỏng JSON: {e}']
    try:
        M = json.loads(fm.read_text(encoding='utf8')) if fm.exists() else {}
    except ValueError as e:
        out.append(f'LỖI {MB} hỏng JSON: {e}'); loi += 1; M = {}
    if not isinstance(M, dict): out.append(f'LỖI {MB} phải là dict theo tên nơi'); loi += 1; M = {}
    if not M: out.append(f'LỖI thiếu {MB} (chạy 3.1 phan_vai.py trước)'); loi += 1
    if not isinstance(A, dict) or not A:
        return 1, out + [f'LỖI {ANH} phải là dict {{tên nơi: bối cảnh}} không rỗng']
    for k, c in A.items():
        if M and k not in M:
            out.append(f'LỖI nơi "{k}" không có trong {MB} (khoá phải trùng tên nơi của mặt bằng: {", ".join(M)})'); loi += 1; continue
        if not (isinstance(c, dict) and isinstance(c.get('khoi'), list) and c['khoi']):
            out.append(f'LỖI nơi "{k}": thiếu danh sách khoi'); loi += 1; continue
        hong = [i for i, b in enumerate(c['khoi']) if not (isinstance(b, list) and len(b) >= 8 and all(so(v) for v in b[2:8]))]
        if hong: out.append(f'LỖI nơi "{k}": {len(hong)} khối sai khuôn [tên, ?, x0, x1, y0, y1, z0, z1] (vd khối {hong[0]})'); loi += 1
        for o in ('goc', 'hop'):
            if not (isinstance(c.get(o), list) and len(c[o]) >= 2 and all(so(v) for v in c[o])):
                out.append(f'LỖI nơi "{k}": thiếu hoặc sai ô {o}'); loi += 1
        h = c.get('hop'); mh = M[k].get('hop') if isinstance(M.get(k), dict) else None
        if isinstance(h, list) and len(h) >= 2 and all(so(v) for v in h[:2]) and isinstance(mh, list) and len(mh) >= 2:
            a0, a1 = h[:2]; m0, m1 = mh[:2]
            if a1 < m0 or a0 > m1: out.append(f'LỖI nơi "{k}": khung x {a0:g}..{a1:g} không chồng mặt bằng {m0:g}..{m1:g} (đặt sai ox)'); loi += 1
        if 'mark' not in c: out.append(f'báo: nơi "{k}" chưa có mark (mốc chỗ đứng) — ghép phải lấy mark từ mặt bằng 3.1')
    nho = [k for k in A if isinstance(M.get(k), dict) and not (isinstance(M[k].get('nguon_anh'), dict) and M[k]['nguon_anh'].get('tep') == ANH)]
    if nho: out.append(f'NỢ noi_boi_canh_anh: nơi {", ".join(nho)} chưa nối vào {MB}; chạy `python -I -X utf8 -B tools/phim/noi_canh.py --tap <tập>` (cửa boi_canh tự nối)')
    out.append(f'bối cảnh từ ảnh: {len(A)} nơi — ' + ('KHỚP KHUÔN' if not loi else f'LỆCH KHUÔN {loi} LỖI'))
    return (1 if loi else 0), out


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--tap', required=True)
    T = pathlib.Path(ap.parse_args().tap); T = T if T.is_absolute() else GOC / T
    rc, dong = kiem(T)
    print('\n'.join(dong)); sys.exit(rc)
