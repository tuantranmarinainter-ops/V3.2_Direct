# V3.2_Di T9 · Phép thử 2: Bóng bay 30 s, dựng từ đầu (09/12/2026)

**Kết luận: CHƯA ĐẠT.** Đạt (a) giờ. (b) đạt phần lỗi chặn của máy đo, nhưng phiếu soát còn 4 VỪA (trần là 3). (d) không đạt: chấm mù ra 4,97/10 (cần ≥ 7). Phép thử này **không có bản V3.2 đối chứng**: chấm tuyệt đối.

- Phim: `tap_bong_bay_di/di/phim.mp4` (1080×1920, 24 fps, 30,0 s, có giọng, 16 cụm phụ đề, 31,2 MB)
- Bản nhỏ: `tap_bong_bay_di/di/phim_nho.mp4` (540×960, 1,45 MB)
- Place: `tap_bong_bay_di/di/place.rbxl` (đã lưu). Bản tự khôi phục: `logs/khoi_phuc/bong_bay_di_place_AutoRecovery_0912_T9.rbxl`
- Bàn giao máy: `tap_bong_bay_di/di/ban_giao.md` · sổ nợ: `tap_bong_bay_di/di/no.jsonl`

## Các điều kiện

| # | Điều kiện | Số đo | Kết quả |
|---|---|---|---|
| a | ≤ 110 phút | Đồng hồ T9: 05:06:40–05:52, khoảng 45 phút (B1 sửa mặt 13,3 + K0 2,25 + K1 5,4 + K2 4,95 + K3 1,77 + K4 12,08 + K5 2,38 + chấm/báo cáo) | ✅ |
| b | A1, A3, A4, F1 có 0 lỗi chặn; phiếu 0 NẶNG, VỪA ≤ 3 | Máy đo sau sửa: 0 lỗi C (chỉ A2B 13 và F2B 8, đều NHẸ). Phiếu v1: 5 NẶNG + 20 VỪA. **Phiếu v2: 0 NẶNG + 4 VỪA** (S03 dây dắt, S06 dây đứt/sách, S08 kéo dây, S11 khom) | ⚠️ lỗi chặn đạt; VỪA vượt trần 1 |
| d | chấm mù ≥ 7/10 (ảnh thật, thước 7 tiêu chí) | Sonnet chấm 18 khung: t1 5,06 · t2 5,28 · t3 mặt 4,06 · t5 5,39 · t4 5 · t6 5 · t7 5 → **4,97** | ❌ |

## Gốc thua

1. **Mặt không đổi theo mã.** Phiếu ghi mã 06/21 (buồn, kiệt sức) cho S07, S08, nhưng ảnh vẫn ra mặt cười. Nghi TFE vẫn vẽ mặt mặc định: `MatHien` luôn nil, và sửa mặt ở B1 chỉ hàn dải mặt, chưa kiểm mã → ảnh. Đây là chỗ t3 thấp nhất (4,06). **Việc kế:** kiểm từng mã → ảnh trên vai thật trước K4 (một ô lưới cho mỗi mã dùng trong phiếu).
2. **Động tác Lua tự viết quá nhỏ.** cui_sau, cui_di_theo (khom), nam_tay (bắt tay), pulling_a_rope đặt ở cỡ trung không đọc được. Ken và bảo vệ "đứng thẳng"; không thấy bắt tay, kéo dây, trao sách. Đúng như bài học T8 mục 2 nhưng chưa áp ở K1.
3. **Lưới soát lệch với khung chấm.** Phiếu v2 báo S02, S04 không lỗi, nhưng chấm mù thấy A bị cắt mép trái và Ken che mặt. Agent soát báo tờ lưới v2 bị cắt mất ô góc trái (nhãn cụt). Vậy `luoi_di.py` / crop đang làm mất mép trái nên che lỗi cắt khung. **Việc kế:** kiểm crop của lưới so với khung quay thật.
4. **Vòng sửa chạy ngoài `chay_di`.** Vòng 1 (v1 → v2) chạy tay trước khi gọi `k4 xong`, nên máy đếm nhầm là chưa sửa vòng nào. Đã khép theo đúng ý "tối đa 1 vòng" (chạy lại `k4 xong` → no.jsonl). Skill cần nói rõ: phiếu đầu tiên phải qua `k4 xong` thì máy mới mở vòng.

## Giờ theo khối (ngân sách)

| Khối | Phút | Ngân sách | |
|---|---|---|---|
| B1 sửa mặt | 13,25 | — | (bước riêng, commit 09edaf4d) |
| K0 | 2,25 | 5 | ✅ |
| K1 | 5,37 | 10 | ✅ (gio.jsonl ghi 0,0 vì bat/xong liền nhau; số theo buoc_timer) |
| K2 thế giới | **4,95** | 15 | ✅ (gồm dựng thân vai R6) |
| K3 vai | **1,77** | 20 | ✅ |
| K4 | 12,08 | 12 | ⚠️ vượt 1% (soát v1 + sửa + chụp v2 + soát v2) |
| K5 | 2,38 | 8 | ✅ (quay seek 720 khung, 0 lỗi manifest) |

## Token

- Phiên chính, từ 05:06:40 (gồm B1): 363 lượt · input 746 · cache ghi 949.578 · cache đọc 71.091.051 · output 292.258 · **tổng 72,33 triệu** (đếm trực tiếp từ transcript)
- Agent cham-ab (Sonnet): soát v1 (~40k), soát v2 36.446, chấm mù (~40k)

## Việc kế (đề xuất)

1. Kiểm mã mặt → ảnh trên vai thật (gốc 1), mỗi mã một ô, trước khi soát K4.
2. K1: động tác cốt truyện (bắt tay, kéo dây, khom nặng) dùng clip Mixamo biên độ lớn, hoặc đặt máy cận khi bắt buộc dùng Lua.
3. Sửa crop lưới soát cho khớp khung quay (gốc 3).
4. Ghi vào skill phim-v32 / brief v32di: phiếu đầu phải qua `k4 xong` (gốc 4).
