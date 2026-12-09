---
name: phim-v32
description: Chạy một tập phim 30 s theo V3.2_Direct (bản "Di": lõi Direct trong Roblox Studio, 6 khối K0 đến K5, 1 vòng sửa, ra MP4 và ban_giao.md; điều khiển bằng tools/v32di/chay_di.py). Dùng khi người dùng nói "chạy tập theo V3.2", "/phim-v32 <tập>", "làm tiếp V3.2", "trang_thai V3.2_Di". Cửa vào gộp cả kịch bản là skill v32-direct.
---

# phim-v32 (bản Di, gói V3.2_Direct)

Gói này CHỈ chạy V3.2_Di (lõi Direct). Không có `tools/v32/khoa_quay.py` của V3.2 cũ: mọi việc đi qua **`tools/v32di/chay_di.py`**. Tiếng Việt toàn bộ. Cửa vào từ kịch bản tới phim: skill `v32-direct`.

Đọc trước: `tools/v32di/THE_LUAT_DI.md` (14 luật, mức lỗi, máy đo), `tools/v32di/LUAT_K1_V42.md` (mã K1-xx), `tools/v32di/direct/HUONG_DAN.md`, `tools/v32di/nguong.json` (mọi ngưỡng số; không viết cứng số vào mã).

## Lệnh chung
```
python -I -X utf8 tools/v32di/chay_di.py <thư mục tập> <khoi> [bat|xong]
```
`<khoi>` = `k0 k1 k2 k3 k4 k5 trang_thai`. Không có `bat|xong`: chỉ in hướng dẫn + lệnh Luau/Python của khối. `bat` mở đồng hồ khối. `xong` chạy phần Python của khối rồi khép đồng hồ (ghi `<tập>/di/gio.jsonl`). Bắt đầu mỗi lượt bằng `trang_thai`.

## Sáu khối
| Khối | Việc | Cần Studio |
|---|---|---|
| K0 | Nhận lời + giọng + hồ sơ vai từ khâu kịch bản V4.2: `chay_di.py <tập> k0 kich_ban <tập_v42> [--cat a b] [--ghi_de]` (ra `di/giong.mp3`, `cau.json`, `loi.txt`, `vai_dung_mau.luau`, `tap.json`). Thoát 3 = tập V4.2 chưa có `giong_ghep/`. | Phần mở place/nạp module: có |
| K1 | Phiếu 8 ô mỗi shot (`di/shot.luau`, chép từ `tools/v32di/khuon/shot.luau` hoặc `chay_di.py <tập> k1 khung` sinh khung từ `cau.json`); `k1 xong` chạy chọn động tác + cổng `kiem_k1.py` (mã K1-01..23) + sinh máy từ 50 mẫu. CHẶN thì dừng, sửa. | Không |
| K2 | Vai R6 + map khối + bộ sáng (đo sáng F1) | Có |
| K3 | Máy, diễn, mặt, sáng theo t; đo animation (A1-A6), quét khung (F2) | Có |
| K4 | Quét cả phim, lưới, soát mắt (agent `cham-ab`), 1 vòng sửa, `k4 xong` gộp nợ | Có |
| K5 | Quay, ghép, `ban_giao.md` | Có |

Các khối cần Studio: dán nội dung `tools/v32di/direct/nap.luau` vào `execute_luau` một lần mỗi phiên (rồi mới có `_G.DF_NAP`); chạy hai máy chủ ở gốc repo (`python -m http.server 8896 --bind 127.0.0.1 --directory .` và `tools/v32di/direct/chup_nhanh.py ... --cong 8895`). Chi tiết từng khối: chạy `chay_di.py <tập> <khoi>` (in lệnh Luau mẫu).

## Luật dừng
- Chờ người tối đa 1 lần, ở K0 và chỉ khi `tap.json` thiếu. Từ K1 chạy liền.
- `k1 xong` thoát 1 (CHẶN) thì dừng K1. `ghep.py kiem` thoát 2 ở K5 thì dừng, không ghép.
- Vùng cấm Studio: không tạo part trong x 300..1030 và quanh (0,0,0). Đồ của tập ở `workspace.DI_<tập>` (x = -9000).
- Lưu place khi xong mốc: chép `%LOCALAPPDATA%\Roblox\RobloxStudio\AutoSaves\*_AutoRecovery_0.rbxl` vào `logs/khoi_phuc/` rồi `save_place` kèm ghi chú; không lưu giữa chừng.
- Đo giờ mọi việc: `python tools/buoc_timer.py <thư mục chạy> start|end "<tên việc>"`; cuối bước `python tools/timing_report.py`. Báo cáo cuối bước dạng bảng 3 khối (Trước | Trong | Sau, hoặc Input | Process | Output).

## Phép thử
`for f in tools/v32di/thu/thu_*.py: python -I -X utf8 $f` (thoát 0 = đạt); `python -I -X utf8 cai_dat.py` kiểm môi trường. Xem `docs/KIEM_MAY_KHAC.md`.
