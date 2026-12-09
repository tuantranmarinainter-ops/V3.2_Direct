"""Cổng miễn lỗi duy nhất (V4.2, chốt người dùng 02/12). Mọi chỗ đọc tap.json chap_nhan_* phải lọc qua chi_hop_le().
Một mục miễn hợp lệ khi:
  - chế độ tự động: che_do='tu_dong', nguoi='opus', phieu='mien/<tên>.md' trong thư mục tập, dòng đầu 'KẾT LUẬN: MIỄN'
    (phiếu do agent Opus ghi theo khuôn tools/phim/mien_opus_brief.md);
  - chế độ thủ công: che_do='thu_cong', nguoi='nguoi_dung', tin_nhan='<ngày>: "<lời người dùng trong chat>"';
  - lỗi máy quay / storyboard (luật có đường sửa = thang shot khó SM-112..SM-115): thang_da_thu phải đủ [1, 2, 3, 4].
Mục không hợp lệ bị bỏ (lỗi giữ nguyên NẶNG) và in 'BỎ MIỄN'. Nhóm lỗi thấy được (NHOM_THAY) chỉ nhận chế độ thủ công của người dùng. Claude không tự ghi miễn."""
import pathlib

THANG = {'chap_nhan_may', 'chap_nhan_sb'}   # khoá có đường sửa theo thang shot khó
BAC = {1, 2, 3, 4}
# K3b: lỗi người xem thấy trong video. Chỉ người dùng (thu_cong + tin_nhan) mới miễn được; Opus không; hết trần thì video ra BẢN NỢ.
NHOM_THAY = frozenset({'TT01', 'GOC_MAT', 'TT02', 'TT03', 'M3_mat_xa_may', 'M3b_quay_lung', 'bi_che', 'xuyen'})


def ten_phieu(m, khoa):
    """Tên phiếu Opus của đúng một lỗi: <khoá>_<shot>_<mã>.md, thử vai: <khoá>_<câu>_<vai>_<mục>.md."""
    id_ = m['shot'] if 'shot' in m else f'{m.get("cau")}_{m.get("vai")}'
    return f'{khoa}_{id_}_{m.get("ma", m.get("muc"))}.md'


def hop_le(m, tap, khoa):
    """-> (True, '') hoặc (False, lý do)."""
    tap = pathlib.Path(tap); cd = m.get('che_do')
    if cd == 'tu_dong':
        if m.get('ma') in NHOM_THAY: return False, f'lỗi thấy được {m.get("ma")}: Opus không miễn được, chỉ người dùng; hết trần thì video ra BẢN NỢ'
        if m.get('nguoi') != 'opus': return False, 'tự động thì người quyết phải là opus'
        p = (tap / str(m.get('phieu', ''))).resolve()
        if not m.get('phieu') or (tap / 'mien').resolve() not in p.parents: return False, 'phiếu Opus phải nằm trong <tập>/mien/'
        if not p.exists(): return False, f'thiếu phiếu Opus {m.get("phieu")}'
        if p.name != ten_phieu(m, khoa): return False, f'phiếu phải tên {ten_phieu(m, khoa)} (một phiếu cho đúng một lỗi), đang {p.name}'
        dau = next((d.strip() for d in p.read_text(encoding='utf8').splitlines() if d.strip()), '')
        if dau.upper().replace(' ', '') != 'KẾTLUẬN:MIỄN': return False, f'phiếu Opus không kết luận MIỄN ("{dau}")'
    elif cd == 'thu_cong':
        if m.get('nguoi') != 'nguoi_dung': return False, 'thủ công thì người quyết phải là người dùng'
        if len(str(m.get('tin_nhan', '')).strip()) < 10: return False, 'thủ công cần tin_nhan trích lời người dùng'
    else: return False, 'thiếu che_do (tu_dong + phiếu Opus, hoặc thu_cong + tin nhắn người dùng)'
    if khoa in THANG and not BAC <= set(m.get('thang_da_thu') or []):
        return False, f'chưa đi đủ thang shot khó: thiếu bậc {sorted(BAC - set(m.get("thang_da_thu") or []))} (SM-112..SM-115)'
    return True, ''


def chi_hop_le(ds, tap, khoa):
    """Lọc danh sách miễn của khoá tap.json `khoa`; in mục bị bỏ."""
    ra = []
    for m in ds or []:
        ok, ly = hop_le(m, tap, khoa)
        if ok: ra.append(m)
        else: print(f'  BỎ MIỄN {khoa} {m.get("shot", m.get("cau", ""))} {m.get("ma", m.get("vai", ""))} {m.get("muc", "")}: {ly}')
    return ra
