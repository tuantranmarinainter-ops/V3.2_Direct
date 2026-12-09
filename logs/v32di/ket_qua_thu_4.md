# Kết quả phép thử 4: Bóng bay (T11, 09/12/2026)

**Kết luận: CHƯA ĐẠT.**
- Chấm mù được **5,8/10**. Thử 3 được 5,1, tăng 0,7, nhưng ngưỡng cần ≥ 7.
- Phiếu soát K4 sau 1 vòng sửa còn **0 NẶNG, 3 VỪA**: ĐẠT. Thử 3 sau vòng sửa còn 3 NẶNG, 10 VỪA.
- Lỗi chặn: 0. Máy đo: 25 cờ, đều mức B, không chặn.
- Dừng theo điểm dừng của brief: đã có phim mới, bản nhỏ và bài so sánh.

## Dùng lại, không làm lại
- **Thế giới:** dùng lại `the_gioi.luau`, place `tap_bong_bay_di/di/place.rbxl`, chưa đổi bối cảnh.
- **Vai:** dùng lại `vai_bb.luau` (A, B, Ken, Su, BaoVe) và bộ mặt Tuan Emotion.
- **Giọng:** dùng lại `giong.mp3` VieNeu (commit `6eb9dee5`), 8/8 câu, dài 30,52 s.
  - Lệch độ dài so với tiếng cũ: câu 1 +0,53 s, câu 5 +0,31 s. Hai câu này vượt mức ≤ 0,3 s; các câu còn lại ≤ 0,19 s.
- **Đã chạy lại:**
  - K1: chọn động tác và thêm clip mới.
  - K4: mặt, đo, lưới, phiếu, vòng sửa.
  - K5: quay 720 khung, ghép phim.

## Bảng tiêu chí

| Tiêu chí | Ngưỡng | Thử 4 | Thử 3 | Đạt |
|---|---|---|---|---|
| Chấm mù 7 tiêu chí | ≥ 7/10 | **5,8**: t1 6 · t2 6 · t3 mặt 7 · t4 mượt 5 · t5 bố cục 5 · t6 nhịp 6 · t7 5,5 | 5,1 | ❌ |
| Phiếu soát K4 | 0 NẶNG, VỪA ≤ 3 | 0 NẶNG, 3 VỪA (S04 bút, S08 dây, S12 mặt chú) | 3 NẶNG, 10 VỪA | ✅ |
| Lỗi chặn | 0 | 0 (cổng mặt 14/14, manifest khớp, 24 fps, 30,0 s) | 0 | ✅ |

## Clip tương tác 2 người (commit `4bfe676c`)

Mỗi clip được thử tối đa 3 lần, chấm bằng ảnh ở đúng cỡ khung.

| Clip | Số đo | Ảnh | Kết quả |
|---|---|---|---|
| Khom đứng (`khom_dung`, S07) | gối và hông gập, thân cúi | ĐẠT ở lần 1 | ✅ dùng |
| Trao sách (`tuong_tac` trao, S06) | 3 tay đều nằm trên sách (0,00 stud); mép sách cách thân B 0,07 | ĐẠT ở lần 2 | ✅ dùng |
| Khom lết (`khom_let`, S01) | chân chạm đất (0,07) | lần 3 vẫn "khom chưa rõ ở cỡ toàn" | 💤 dừng, vẫn để trong phim |
| Bắt tay (`tuong_tac` bat_tay, S02) | hai tay chạm nhau 0,08 stud | lần 2 đọc ra hai tay chạm nhưng mặt B bị che; lần 3 đổi máy qua vai thì mất tay | 💤 dừng, giữ máy lần 2 |
| Kéo dây 2 tay (`keo_day_2tay`, S08) | dây 3 đoạn đi qua 2 tay; lưng ngả −17° | lần 3 vẫn "tay che mặt, không thấy dây" | 💤 dừng, vẫn để trong phim |

**Nguyên nhân chung ba clip dừng:**
- Tay R6 là khối vuông, không có bàn tay, nên "nắm" hay "kéo" ở cỡ trung không đọc ra hình. Số đo thì đúng.
- Bóng xám ở S07–S08 tụt xuống ngang đầu B (y 5,9). Vì vậy tay kéo dây luôn nằm sát mặt.

## Vòng sửa K4 (1/1)
- **Phiếu lần 1:** 1 NẶNG (S08 không thấy dây) và 10 VỪA.
- **Đã sửa:**
  - Chỉnh máy 7 shot:
    - S02: ngửa máy cho thấy bóng mọc.
    - S05: hạ máy và đưa gần, để chân chạm đất và mặt to hơn.
    - S07: lùi ra cỡ trung.
    - S08: máy chéo trái, cự ly khoảng 10.
    - S09: mở rộng khung.
    - S10: đưa gần để thấy tay gãi đầu.
    - S12: khung cuối lùi và ngửa.
  - Bút ở S04 làm to hơn và dùng vật liệu Neon.
  - Mặt Ken đổi mã 42 → 02, vì soát mặt thấy mã 42 trên Ken ra cười toe.
- **Phiếu lần 2:** 0 NẶNG, 3 VỪA, ĐẠT.

## Lỗi nặng nhất theo chấm mù
1. **4,8–5,8 s (S02):** tay A xuyên qua người B, đầu A bị cắt mép trên, mặt B bị tóc che.
2. **7,0–8,2 s (S03):** dây dắt là một đường gấp cứng, đầu B bị cắt khỏi khung, B quay lưng.
3. **14,6 s (S06):** khi máy ngửa theo bóng, hai mặt bị cắt ở đáy khung.

## Bài học, ghi cho tool
1. **`vong_sua.json` còn sót từ lần chạy trước.** `k4 xong` đọc `{"da_sua": 1}` của T10 nên báo hết vòng ngay ở phiếu đầu của T11. Đã chép file sang `t11/` rồi chạy lại.
   - **Việc kế:** khi chạy lại K1 hoặc K4, `chay_di.py` phải tự dọn `vong_sua.json`, `loi_can_sua.jsonl` và `no.jsonl`.
2. **Crop của `chup_nhanh` lệch khi cửa sổ Studio đổi cỡ.** Hai lần chấm ảnh đầu hỏng vì lý do này. Phát hiện bằng `WorldToViewportPoint` và tấm Neon dò khung; crop đúng hiện là `921,175,1574,1336`.
   - **Việc kế:** máy tự dò khung trước mỗi lần chụp.
3. **Clip tương tác số đo đúng nhưng ảnh không đọc ra.** Phải chấm ảnh ở đúng cỡ khung ngay từ lần thử đầu; với R6, hành động bằng bàn tay cần cận cảnh hoặc đạo cụ to.
4. **Mã mặt khác nhau theo vai.** Cùng mã 42, A và Su ra cười má hồng, còn Ken ra cười toe. Cổng mặt bắt được lỗi này.

## Tệp
- Phim: `tap_bong_bay_di/di/phim.mp4`, bản nhỏ `phim_nho.mp4`, bàn giao `ban_giao.md`.
- Lưới K4: `tap_bong_bay_di/di/luoi/v3` (phiếu lần 1) và `luoi/v4` (phiếu đạt).
- Lưới chấm mù: `tap_bong_bay_di/cham_mu/luoi_1..3.jpg`; bản thử 3 cất ở `cham_mu/t10/`.
- Ảnh thử clip: `tap_bong_bay_di/di/t11/clip/`.
- Bản T10 cất ở `t11/cu_t10/`, `t11/do_t10/`, `t11/sinh_shot_truoc_vong1.py`.
- Place đã lưu; AutoRecovery chép vào `logs/khoi_phuc/t11_0718_*`.

## Giờ và token
- T11 theo đồng hồ: 30 phút, 149 lượt, 26,98M token (đọc cache 26,21M; agent phụ 0,5M).
- Phần làm trước khi tóm tắt phiên nằm ở mục "ngoài mốc" của `token_theo_buoc.py`.
- Gắn VieNeu: 3 phút, 3,17M token.
