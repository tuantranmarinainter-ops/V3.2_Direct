# Luật K1 nối kho V4.2 (T24, 09/12)
Mã luật K1 dành cho 3 bộ V4.2 nối vào V3.2_Di: 50 mẫu máy, 4 khối mẫu, kho hiệu ứng. Người thực thi: `kiem_k1.py` (máy), chạy trong `chay_di.py <tập> k1 xong`. Ngưỡng ở `nguong.json` (`k1_dung_sai`, `k1_cach_ngang_dau` = 1,2, `k1_dau_stud` = 1,36, `k1_kho_vfx`). Giá thời gian ~0 phút (máy). Mọi ô mới TUỲ CHỌN: shot cũ không có ô thì không lỗi.

## Bảng mã
| Mã | Mức | Điều kiện |
|---|---|---|
| K1-00 | CHẶN / BÁO | không đọc được kho V4.2 (mẫu máy, khối mẫu, mục lục hiệu ứng): CHẶN nếu bảng dùng `may_mau`, `vfx` hoặc `vai_dung[].dang`; bảng cũ không dùng ô nào thì chỉ BÁO "bỏ kiểm kho V4.2" |
| K1-14 | CHẶN | `may_mau` sai kiểu, hoặc `may_mau.id` không thuộc 50 mẫu (gợi ý tên gần đúng nếu chỉ sai hoa thường/khoảng trắng) |
| K1-15 | CHẶN | `sinh_may` sẽ bỏ shot này: mẫu cần vai mà `may_mau.vai` không có trong `shot.vai`; vai thiếu/sai `duong`; mẫu không cần vai mà không vai nào có `duong` hợp lệ; vai dùng đặt máy thiếu `dang` hoặc `dang` ngoài 4 khối; `p` không phải dict. Shot đã có `may` tay thì không kiểm (may tay thắng) |
| K1-16 | CHẶN | `vfx` sai kiểu; `vfx.ma` ngoài kho đã duyệt (`muc_luc_giu.json`), loại khỏi bản giữ thì ghi "chưa duyệt", thiếu tiền tố bộ thì gợi ý `<bộ>.<mã>`; `vfx.vai` không có trong `vai_dung` (trừ mã có neo `khung`/`man`, không cần vai) |
| K1-17 | BÁO | `vfx.tu`/`den` ngoài [t0 − dung sai, t1 + dung sai] của shot |
| K1-22 | BÁO | `vfx.ma` đã duyệt nhưng thuộc bộ chưa nối `phat_vfx` (T27.1: đã nối đủ 6 bộ `p1,p2,p3,h1,h2,h3` = 774/774 mã; hằng `BO_PHAT` trong `kiem_k1.py`, nay chỉ còn bắt mã thuộc bộ lạ) |
| K1-23 | BÁO | `sinh_may` bỏ shot có `may_mau` (id lạ, thiếu vai, thiếu `duong`...): `chay_di k1 xong` ghi vào `di/k1_kiem.json`, không đổi mã thoát. Phần lớn đã bị K1-14/15 chặn trước; K1-23 là lưới an toàn |
| K1-18 | CHẶN | `vai_dung[vai].dang` ngoài 4 khối mẫu `tre_em`, `hoc_sinh`, `chuan`, `nguoi_gia` (viết đúng chữ thường, không dấu cách) |
| K1-19 | CHẶN | hai vai chồng nhau: tâm cách < r1 + r2 (r = max(rộng, sâu)/2 của khối mẫu), mẫu tại t0, giữa, t1 và mọi t khoá `duong` của hai vai trong [t0, t1]; vai 1 điểm `duong` vẫn bị bắt |
| K1-20 | BÁO | shot có cả `may` (≥1 khoá) và `may_mau`: may tay thắng, nên bỏ `may_mau` |
| K1-21 | BÁO | đầu vai xa bị vai gần che/lệch: cách ngang khung máy < 1,2 × 1,36 stud; chỉ khi shot có `may` tay (key đầu); vai sau lưng máy hoặc lệch độ sâu ≤ 0,05 stud thì bỏ qua |

## Ô mới trong shot
- `may_mau = { id = "dolly_in", vai = "Ken", p = { tg = 1.5 } }`: id là MỘT trong 50 mẫu (35 vận kính + 15 cơ vị, `tools/phim/mau_may.py`); `vai` bắt buộc với mẫu cần vai; `p` = tham số mẫu. Ví dụ cơ vị: `front-medium`.
- `vfx = { { ma = "p3.bui_chan", vai = "Tuan", tu = 12.4, den = 14.0 }, ... }`: mã dạng `<bộ>.<mã>` trong kho đã duyệt (774 mục, `logs/kho_vfx/muc_luc_giu.json`); giờ TUYỆT ĐỐI như t0/t1; tuỳ chọn `co`, `manh`, `mau`.

## Sinh máy từ may_mau
`python -I -X utf8 tools/v32di/sinh_may.py <tập>` (tự chạy cuối `k1 xong`) ghi `<tập>/di/may_sinh.luau` cho shot có `may_mau` và chưa có `may` tay. `phim_khung.luau` dùng `E.may_sinh[shot.id]` khi `shot.may` rỗng. Máy đặt TRƯỚC mặt vai 12 stud theo hướng mặt (`huong`), cao 4,5 stud trên sàn của vai (tương đối y sàn). Shot hỏng (id lạ, thiếu vai/duong) bị bỏ qua kèm BÁO, không văng. File `may_sinh.luau` không bắt đầu bằng dấu SINH là file tay: không ghi đè, chỉ BÁO.

## Phát hạt thật (K4)
1. Chưa có `logs/v32di/kho_vfx_luau/` thì chạy `python -I -X utf8 tools/v32di/tach_kho_vfx.py` (tái sinh từ `logs/kho_vfx/KHO_HIEU_UNG_du977.rbxlx`).
2. Luau Studio: `local P = _G.DF_NAP("tools/v32di/phat_vfx.luau"); local R = P.mo(E, P.lich(shot_tbl))`; mỗi Heartbeat `R.chay(t, nhip)`; xong `R.don()`. Cần `workspace.DI_<tập>` đã dựng, không có thì ghi `R.loi` và không đổ hạt ra workspace gốc. Neo tính tại `vfx.tu` (gọi `E.dat(tu)` rồi lấy CFrame vai; người gọi `E.dat(giờ cũ)` lại sau `P.mo`); vai vắng mặt lúc `tu` thì ghi `R.loi`, bỏ mục. p3 tính lại neo mỗi lần theo pose hiện tại (gọi `E.dat(t)` rồi `R.chay(t, nhip)`); p1 neo Attachment gắn BasePart của vai nên bám vai. Chưa kiểm trong Studio.
3. Đủ 6 bộ phát được (774/774 mã trong bản giữ, T27.1): p1, p3 như cũ; p2 (ParticleEmitter), h1/h2/h3 (2D BillboardGui/SurfaceGui, lớp màn hình). Mọi bộ nằm dưới `DI_<tập>/VFX_<bộ>` (ngoại lệ h1 "mau": ColorCorrection+Blur ở Lighting, `R.don` xoá). Ảnh atlas h1/h2/h3 chưa tải lên Roblox (đặt `_G.DF_TEX` khi có). Mã lỗi/thiếu vào `R.loi`, lịch vẫn chạy tiếp.
