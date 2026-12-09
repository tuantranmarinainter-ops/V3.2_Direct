---
name: v32-direct
description: Cửa vào gói V3.2_Direct - từ kịch bản (nhánh A tự sinh hoặc nhánh B có sẵn video+sub+giọng) tới phim 30 s trong Roblox Studio theo V3.2_Di (K0 đến K5). Dùng khi người dùng nói "chạy V3.2_Direct", "/v32-direct <tập>", "làm phim từ kịch bản tới Studio", hoặc mở gói này trên máy mới.
---

# v32-direct (cửa vào gộp: kịch bản -> V3.2_Di)

Tiếng Việt toàn bộ. Đọc `HANDOFF.md` (bối cảnh, nợ) và `CLAUDE.md` (luật dự án) trước. Máy mới: `python -I -X utf8 cai_dat.py` phải thoát 0 (lune 0.11.1, ffmpeg, numpy/scipy/Pillow).

## Các bước
1. **Kịch bản** (khâu 1.1-1.4 của V4.2, ra lời + giọng + hồ sơ vai trong một thư mục tập V4.2 `<tập_v42>/`, có `giong_ghep/ca_bai.mp3` + `giong.json`):
   - Nhánh A (từ đồ vật/ý tưởng): skill `phim-kich-ban-tu-sinh`.
   - Nhánh B (có video mẫu + sub + file lồng tiếng, hoặc chỉ sub nước ngoài để dịch): skill `phim-kich-ban-co-san`.
   - Hai skill cần thêm gói pip/công cụ tuỳ chọn (xem `docs/PHU_THUOC.md`); ghi giờ bằng `tools/buoc_timer.py`.
2. **K0** (nhận lời + giọng): `python -I -X utf8 tools/v32di/chay_di.py <tập_di> k0 kich_ban <tập_v42>` (`<tập_di>` = thư mục mới dạng `tap_<tên>_di/` có `tap.json` khai `"quy_trinh": "v32di"`; mẫu: `tap_bong_bay_di/tap.json`). Thoát 3: tập V4.2 chưa có `giong_ghep/`. VieNeu (`chay_di.py <tập_di> dev giong`) chỉ là devtool, cần `VIENEU_PY`.
3. **K1**: chép `tools/v32di/khuon/shot.luau` thành `<tập_di>/di/shot.luau` (hoặc `chay_di.py <tập_di> k1 khung`), điền phiếu 8 ô + id động tác, rồi `chay_di.py <tập_di> k1 xong`. 0 CHẶN mới sang K2. `k1 xong` in BÁO (K1-11..13...) vào `di/k1_kiem.json`.
4. **K2-K5** cần Roblox Studio: theo skill `phim-v32` (lệnh, luật dừng, vòng sửa, ban_giao.md).
5. Cuối mỗi bước: `python tools/timing_report.py`, báo 1 dòng giờ + token, bảng 3 khối.

Luật cứng: không sửa ngoài thư mục tập và `logs/`; ngưỡng chỉ ở `tools/v32di/nguong.json`; không push/merge khi chưa được bảo; test pass thì tự commit.
