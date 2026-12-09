# HANDOFF V3.2_Direct (đóng gói 09/12/2026)

## Mục tiêu
Gói này đưa **V3.2_Di** (V3.2 chạy lõi Direct trong Roblox Studio, 30 s/tập, ~70 phút, trần 85) sang máy khác, kèm kho V4.2 mà K1 đọc và hai skill kịch bản (A tự sinh, B có sẵn). Đạt khi: máy khác `cai_dat.py` thoát 0, mọi `tools/v32di/thu/thu_*.py` thoát 0, `chay_di.py tap_bong_bay_di k1 xong` thoát 0, tập giả định chạy K0 -> K1 xong. Kết quả kiểm: `docs/KIEM_MAY_KHAC.md`. Bảng phụ thuộc/không chép: `docs/PHU_THUOC.md`.

## Hai quy trình song song
- **V4.2**: tạo phim bằng three.js (nguồn `quy_trinh_v42/md/` 00-08). Chỉ khâu kịch bản (dải 1: lời, giọng, hồ sơ vai) được chép sang đây.
- **V3.2_Di**: dùng kịch bản đó, dựng trong Roblox Studio theo lõi Direct (`tools/v32di/`). Hai bên cùng kịch bản, độc lập phần dựng.
- V3.2 cũ (khoa_quay, B0-B9) KHÔNG nằm trong gói.

## Sáu khối K0..K5 (`python -I -X utf8 tools/v32di/chay_di.py <tập> <khoi> [bat|xong]`)
K0 nhận lời+giọng từ khâu kịch bản V4.2 · K1 phiếu 8 ô + chọn động tác + cổng `kiem_k1` (mã K1-01..23, máy 50 mẫu, 4 khối mẫu, kho hiệu ứng) · K2 vai R6 + map + sáng · K3 máy/diễn/mặt + đo animation · K4 quét lưới + soát mắt + 1 vòng sửa · K5 quay + ghép + `ban_giao.md`. K2..K5 cần Studio. Đọc `tools/v32di/THE_LUAT_DI.md`, `LUAT_K1_V42.md`, `nguong.json`.

## Việc đã xong (commit ở kho gốc, `git log tools/v32di`)
| Đợt | Nội dung | Commit gốc |
|---|---|---|
| T4-T14 | cầu Mixamo, đo animation, 6 khối, phép thử Rửa xe/Bóng bay, máy đo độ mượt | dc0b3ca4 .. 723dddce |
| T23 | K1 cấu trúc + nhịp: `doc_luau`, `kiem_k1`, khoá `k1_*` trong nguong | f687c5c2, bb411cbd, b5d1e3fe, a5e994f8, b636e461, 5ea68ef0..., 653bbafa, abace3f5 |
| T24 | nối 3 bộ V4.2: 50 mẫu máy (`sinh_may`), 4 khối mẫu, kho hiệu ứng (`tach_kho_vfx`, `phat_vfx`) | 5ea68ef0, e36608a1, b6956e93, c0abbe5a, 6e197784, 48fd3892, 49fc7199, c00b7c79 |
| T25 | K0 chính thức `k0 kich_ban` (`nap_kich_ban`), giọng VieNeu thành devtool | 1184a116, af66b96e, ae045d40 |
| T26 | lune 0.11.1 thay bộ đọc tự viết: đọc `shot.luau`, phép thử động tác + Mixamo, tách kho hiệu ứng | df4ca580, 8d2a8051, 2f256a77..., d554a7ed, 601154cf, c7f44f86, d8b858ae (T26.5, sửa sau rà cuối) |

## Luật dự án áp dụng cho V3.2_Di (rút từ CLAUDE.md gốc; bản đầy đủ ở `CLAUDE.md` của gói)
- Nói tiếng Việt toàn bộ. Kết quả trả bằng bảng 3 khối (Trước|Trong|Sau, Học được|Áp dụng|Đạt được, Input|Process|Output).
- Đo giờ + token mọi bước: `tools/buoc_timer.py` đầu/cuối, `tools/timing_report.py` cuối bước.
- Test pass thì tự commit; không push/merge khi chưa được bảo.
- Vùng cấm Studio: x 300..1030 và quanh (0,0,0); tập ở `workspace.DI_<tập>` x = -9000. Lưu place theo mốc, chép AutoRecovery trước.
- Ngưỡng số chỉ ở `tools/v32di/nguong.json`.
- Bước lớn: kiểm điều kiện, đưa kế hoạch ngắn; bế tắc thử tối đa 3 cách rồi dừng báo.

## Việc còn nợ
1. **Studio chưa kiểm**: `phat_vfx` hạt thật (T24.5), máy sinh từ mẫu chạy trong Studio (T24.4); trong gói mới chỉ kiểm bằng lune/Python.
2. Kho hiệu ứng: bộ **p2 + h1-h3 chưa nối** (chỉ `p1`, `p3` có `phat_vfx`; hằng `BO_PHAT` trong `kiem_k1.py`); còn 302/774 mục kho chưa nối.
3. Minor T26: các sửa nhỏ sau rà cuối đã vào T26.5 (d8b858ae: thiếu lune báo riêng thoát 3, timeout, tên module kho hiệu ứng, DF_GET chặn `..`); mục nhỏ còn lại chưa ghi ra trong kho gốc, rà lại khi chạy tập thật. Trạng thái làm việc ở kho gốc có thêm sửa chưa commit (DongTac.luau, do_khung.luau, dong_tac_moi.luau, 2 skill kịch bản): gói lấy đúng bản đó.
4. Gói không kèm ảnh/video sinh ra của hai tập mẫu (`khung/`, `luoi/anh`, mp4, rbxl): sinh lại bằng K4/K5 trong Studio.
5. VieNeu (tự lồng tiếng) là devtool, không kèm: chính thức dùng giọng từ khâu kịch bản V4.2.

## Cách tiếp tục trên máy mới
1. `git clone` rồi `python -m pip install -r requirements.txt` và `python -I -X utf8 cai_dat.py` (cần lune 0.11.1, ffmpeg; script in lệnh tải tay nếu thiếu).
2. Mở bằng skill `v32-direct` (kịch bản -> K0 -> K1) và `phim-v32` (K2..K5 trong Studio).
3. Tập mẫu để tham khảo: `tap_bong_bay_di/di/` (shot.luau, cau.json, ban_giao.md), `tap_rua_xe_di/di/`.
4. Việc kế tiếp theo ưu tiên: kiểm Studio các mục nợ 1; làm tập thật đầu tiên trên máy mới; nối p2/h1-h3.
