# Kiểm "máy khác" (09/12/2026)

Cách làm: `git clone S:/V3.2_Direct` ra thư mục sạch (không có kho gốc trên đường dẫn, `PYTHONPATH` trống), rồi chạy `python -I -X utf8 kiem_may_khac.py`. Vòng kiểm cuối chạy trên commit `1fe1139`; vòng 1 (clone riêng, chạy tay) cũng đạt, không có lỗi thiếu tệp nên không cần bổ sung. Chép/clone giữ đúng byte (`.gitattributes`: `* -text`; so sánh toàn bộ tệp gói với bản clone: 0 khác).

| # | Lệnh | Thoát | Mong |
|---|---|---|---|
| 1 | `python -I -X utf8 cai_dat.py` | 0 | 0 (Python 3.12.8, lune 0.11.1, ffmpeg/ffprobe ĐẠT; VieNeu THIẾU nhưng không bắt buộc) |
| 2 | 16 tệp `tools/v32di/thu/thu_*.py` (chay_di, chon_dt, doc_luau, ghi, giong_di, kho_v42, kiem_k1, lune_doc, lune_luau, luoi_di, ma_o_moi, nap_kich_ban, nguong, ria, sinh_may, tach_kho_vfx) | 0 cả 16 | 0 |
| 3 | `chay_di.py tap_bong_bay_di k1 xong` | 0 | 0; đúng 9 BÁO (5 K1-11, 3 K1-12, 1 K1-13), 0 CHẶN |
| 4 | `chay_di.py tap_gia_dinh_di k0 kich_ban tools/v32di/thu/mau_v42` (tập giả định: `tap.json` tối thiểu + tập V4.2 mẫu trong gói) | 0 | 0 |
| 5 | `chay_di.py tap_gia_dinh_di k1 khung` (khuôn `shot.luau` từ `cau.json`, 3 shot) rồi điền phiếu 8 ô + id `standing_idle` | 0 | 0 |
| 6 | `chay_di.py tap_gia_dinh_di k1 xong` (phiếu đã điền; trước khi điền: 21 CHẶN K1-04, đúng như cổng yêu cầu) | 0 | 0; 0 lỗi, 0 chặn |
| 7 | `chay_di.py tap_gia_dinh_di phu_de`, `trang_thai`, `k2 bat` | 0 | 0 |
| 8 | `chay_di.py tap_gia_dinh_di k4 xong` | 1 | 1 (cần Studio: dừng vì chưa qua kiểm mặt; đúng thiết kế) |

Khối **cần Studio, bỏ qua**: K2 (dựng vai/map), K3 (diễn, đo animation), K4 (lưới, soát mắt, vòng sửa), K5 (quay, ghép). Phần Studio của K0 (`k0.luau`) cũng cần Studio; `k0 kich_ban` (Python) đã chạy.

Gói: 2853 tệp, ~81 MB thư mục làm việc (pack git  27.30 MiB); không tệp nào > 14 MB (lớn nhất `tools/phim/khuon_m2/ban40/index.html` 13,1 MB). Không còn chuỗi `ROBLOX STUDIO QUY TRINH CLAUDE` ngoài hai tài liệu trong `logs/v32di/ke_hoach/`.

Chạy lại bất cứ lúc nào: `python -I -X utf8 kiem_may_khac.py` (thoát 0 = đạt; tạo `tap_gia_dinh_di/`, đã .gitignore).
