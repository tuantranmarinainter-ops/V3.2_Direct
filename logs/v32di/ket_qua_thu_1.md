# V3.2_Di T8 · Phép thử 1: Rửa xe 30 s (09/12/2026)

**Kết luận: CHƯA ĐẠT.** Đạt (a) giờ và (b) lỗi chặn. Không đạt (d) động tác: chấm mù ra 6,32/10, thua V3.2 (7,38). (c) đạt một phần.

- Phim: `tap_rua_xe_di/di/phim.mp4` (1080×1920, 24 fps, 30,0 s, có giọng + phụ đề 18 cụm)
- Đối chứng: `tap_rua_xe_di/doi_chung/v32.mp4`
- Place: `tap_rua_xe_di/di/place_phim.rbxl` (đã lưu; bản tự khôi phục ở `logs/khoi_phuc/place_phim_AutoRecovery_0912_T8.rbxl`)

## Bốn điều kiện

| # | Điều kiện | Số đo | Kết quả |
|---|---|---|---|
| a | ≤ 110 phút | đồng hồ T8 38,1 phút (00:54–01:10 + 01:12–01:34); các khối cộng lại 30,8 phút | ✅ |
| b | A1, A3, A4, F1 0 lỗi chặn; phiếu 0 NẶNG, VỪA ≤ 3 | máy đo: 0 A1/A3/A4/F1 (A2 23 + F2 3, đều NHẸ). Phiếu soát mắt sau vòng sửa: 0 NẶNG nhưng **22 VỪA** | ⚠️ lỗi chặn đạt; VỪA vượt trần 3 (hết 1 vòng sửa, 22 VỪA ghi vào `di/no.jsonl`) |
| c | lỗi cũ tập R không tái diễn (`29.11 …/ton_dong.md`) | c10 (mặt phản ứng sau khi lộ xe): khung 29,7 s thấy mặt Tôi + Nó ✅. c9 shot 17: soát còn "Tôi bị che và tối" ❌. 3,9–5,1 Tôi ngoái: vẫn quay lưng ❌. Nhấp nháy map: chưa soát (map giữ nguyên bản đã sửa) | ⚠️ một phần |
| d | động tác ≥ 7/10 và ≥ V3.2 (chấm mù bằng ảnh thật) | Sonnet chấm 18 cột, A/B bốc riêng từng cột: **Di 6,32 · V3.2 7,38**; Di thắng 2 cột, V3.2 thắng 10, ngang 6 | ❌ |

Điểm chấm mù theo tiêu chí (1 đúng lời · 2 đọc được · 3 mặt · 5 bố cục):

| Bản | t1 | t2 | t3 mặt | t5 |
|---|---|---|---|---|
| V3.2_Di | 6,61 | 6,83 | **5,00** | 6,83 |
| V3.2 | 7,39 | 7,56 | 7,00 | 7,56 |

Di chỉ thắng 2 cột (đã giải khoá): 11,0 s (Bạn gái cười, clip Mixamo bbs_emote_laughing: 8–9/10) và 18,6 s (Nó cười sặc, mặt mã 03). Ở 18,6 s, bản V3.2 lại bị mặt trống.

## Gốc thua (đã đo được)

1. **Mặt trống.** Sau khi giải khoá, mặt Nó của Di "không có mắt / trống" ở 2,2 / 6,0 / 8,0 / 23,2 s (khung 18,6 s mặt trống là của V3.2). Mã mặt có đổi theo dope (97 → ảnh …81620495, 110 → …51640166). Nhưng mã 02 và lúc chưa đặt mã đều ra ảnh …87067070, nghi là ảnh mặt trơn của TFE cũ trong KIT_LOI. V3.2 dùng RX_Dien.maMat nên không gặp lỗi này. **Việc kế:** đặt mặt bằng `RX_Dien.maMat` hoặc nạp TFE bản mới (có `.ma`), rồi kiểm từng mã ≠ ảnh trơn.
2. **Máy giữ y V3.2 nhưng động tác đổi.** Khung của V3.2 dựng cho động tác của V3.2. Động tác Lua nhỏ (chi_tay, khoanh_tay, chap_tay) không đọc được ở cỡ trung/xa. Phiếu viết theo lời nên lệch với vai thật sự có trong khung. Vòng sửa đã chỉnh phiếu theo vai lọt khung (tính chiếu từ bake), nhưng vẫn còn 10 VỪA ở mục 1.
3. **Dời máy làm tệ hơn.** Thử dời S6 (35%) và S14 (45%) về điểm nhìn: soát ra NẶNG (máy chui vào khối, cắt mặt), nên đã trả về như cũ. Đổi S5 sang angry_point / pointing_forward thì máy đo báo A3 98° (ngưỡng 90°), nên đã trả về chi_tay.

## Giờ theo khối (ngân sách)

| Khối | Phút | Ngân sách | |
|---|---|---|---|
| K1 | 0,58 | 10 | ✅ |
| K0 | 4,25 | 5 | ✅ |
| K2 | 1,38 | 15 | ✅ |
| K3 | 0,0 | 20 | ✅ (gộp chung lúc dựng vai, xem ghi chú) |
| K4 | 15,2 | 12 | ⚠️ vượt 27% (soát + vòng sửa + đo lại) |
| K5 | 9,35 | 8 | ⚠️ vượt 17% (quay lại 2 lần: lần đầu theo shot cũ, bù khung 343–344) |

Ghi chú: các phút theo khối chỉ đo phần chạy trong `chay_di`. Phần dựng DI_VAI (Motor6D) và sửa hướng nằm ngoài các khối, tính trong đồng hồ T8.

Token T8 (phiên chính + 3 agent cham-ab, trong 2 khoảng giờ trên): 185 lượt · input 392 · cache ghi 449.521 · cache đọc 32.076.657 · output 124.212 · **tổng 32,65 triệu** (đếm trực tiếp từ transcript; `timing_report.py` không tách được T8).

## Việc kế (đề xuất cho phép thử 2)

1. Sửa mặt (mục 1 phần Gốc thua), đây là chỗ mất điểm lớn nhất (t3 5,0).
2. K1: chọn động tác theo **cỡ khung của V3.2**: cỡ trung/xa chỉ dùng clip Mixamo biên độ lớn; Lua nhỏ chỉ cho cận.
3. Phiếu ô 3 sinh tự động từ phép chiếu "vai nào lọt khung" (script trong vòng sửa), không viết tay theo lời.
4. Người dùng chấm `tap_rua_xe_di/cham_mu/` (video_A/B, thước 7 tiêu chí, `HUONG_DAN.md`) để đối chiếu với chấm máy.
