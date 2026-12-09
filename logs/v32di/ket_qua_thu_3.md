# Kết quả phép thử 3 (T10) · Bóng bay · V3.2_Di

**Kết luận: CHƯA ĐẠT.** Chấm mù được **5,1/10** (T9 là 4,97, tăng 0,13; cần ≥ 7). Lưới K4 sau 1 vòng sửa còn **3 NẶNG, 10 VỪA**. Lỗi chặn: 0. Máy đo: 0 lỗi C.

- **Dùng lại:** thế giới (K2) và vai (K3) của T9, nên K2 và K3 = 0 phút. Vai được dựng lại một lần để vào mũ BaoVe mới, tóc nâng lên và bỏ `MatTex`.
- **Dựng mới:** shot (K1, `sinh_shot.py` T10) và toàn bộ K4, K5.
- Không có bản V3.2 đối chứng, nên chấm tuyệt đối với cùng prompt và thước 7 tiêu chí như T9.

## Tiêu chí đạt

| Tiêu chí | Cần | T10 | T9 | Đạt |
|---|---|---|---|---|
| Chấm mù | ≥ 7/10 | **5,1** (t1 4,9 · t2 5,2 · t3 5,0 · t5 5,4 · t4 5 · t6 5 · t7 5) | 4,97 (t3 mặt 4,06) | ❌ |
| Phiếu soát K4 | 0 NẶNG, VỪA ≤ 3 | v1: 4 NẶNG / 10 VỪA → v2 (sau vòng sửa): **3 NẶNG / 10 VỪA** | 0 NẶNG / 4 VỪA | ❌ |
| Lỗi chặn | 0 | 0 (đo 0 lỗi C; kiểm mặt 15/15) | 0 | ✅ |
| Phim + bản nhỏ | có | `tap_bong_bay_di/di/phim.mp4` (1080×1920, 24 fps, 30 s), `phim_nho.mp4` 1,6 MB | có | ✅ |

## Kết quả của 4 chỗ sửa

| Chỗ sửa | Trước (T9) | Đã làm | Sau (T10) |
|---|---|---|---|
| 1. Mặt | `MatHien` là nil. TFE chung không có `.ma` và lỗi bị pcall nuốt, nên mặt không bao giờ được đặt. Chấm mù t3 = 4,06 | `DV.mat` chuẩn hoá mã và tự ghi `MatHien`. Bỏ `MatTex`. Thêm cổng `kiem_mat.py` + `kiem_mat.luau` chạy trước K4 | Kiểm mặt **15/15** (qua 5 lần chụp, xem bài học). Chấm mù t3 = **5,0** (+0,94) |
| 2. K1 cỡ khung | Lua nhỏ dùng cho động tác chính ở cỡ trung hoặc xa | `chon_dong_tac.kiem_co` (bắt đúng 7 lỗi trên shot T9). Shot T10 đổi sang Mixamo biên độ lớn | Cổng K1 đạt. Mắt soát vẫn thấy thiếu: bắt tay (S02), kéo dây (S08) và khom (S01) không đọc ra |
| 3. Crop `luoi_di` | Ô 192 px, mốc tím đè nhãn (16 lỗi) | Viền 30 px, 3 cột ô 241 px | `thu_luoi_di` 0 lỗi |
| 4. Luật vòng sửa | T9 chạy vòng sửa tay trước `k4 xong` | Ghi luật vào brief. Cổng mặt chặn `k4 xong` | Máy tự mở vòng 1/1 sau phiếu v1, rồi khép vòng và ghi nợ đúng luật |

## Giờ

Đồng hồ T10 chạy 06:00:31–06:25:15, khoảng **25 phút** (gồm cả sửa 4 chỗ, 5 lần kiểm mặt và chấm mù). T9 khoảng 45 phút.

| Khối | T10 | Ngân sách | T9 |
|---|---|---|---|
| K1 | 0,02 phút (shot sinh sẵn) | 10 | 5,4 |
| K2 | 0 (dùng lại) | 15 | 4,95 |
| K3 | 0 (dùng lại) | 20 | 1,77 |
| K4 | **14,13** (quá ngân sách vì kiểm mặt 5 lần + 1 vòng sửa) | 12 | 12,08 |
| K5 | 2,37 | 8 | 2,38 |

**Token:** `timing_report` gộp cả phiên vào dòng "V3.2_Di · làm code T0–T10" (160,6M, phần lớn là đọc cache), nên không tách riêng được T10. Agent phụ của T10 gồm 7 lượt cham-ab Sonnet: 5 lượt kiểm mặt, 2 lượt soát K4, 1 lượt chấm mù, mỗi lượt khoảng 31–45k token, tổng khoảng 270k.

## Lỗi còn lại (no.jsonl, 36 mục; NẶNG đứng đầu)

| Shot | Lỗi | Mức |
|---|---|---|
| S02 | Không thấy hai bàn tay bắt vào nhau. Bóng trắng không thấy mọc | NẶNG + VỪA |
| S07 | Bóng hoá xám không rõ, bóng bị cắt khung. Tay và mũ che mặt B | NẶNG + VỪA |
| S08 | Không thấy tay kéo dây, chỉ thấy cận mặt B khóc. Dây xám không thấy | NẶNG + VỪA |
| S01, S03, S04, S05, S06, S11, S12 | B không khom; A ra khỏi khung; bút ở hông; cỡ khung sai; không có khoảnh khắc dây đứt; mặt X không khớp "khổ sở"; chùm bóng che cổng | VỪA |

Chấm mù cũng chỉ ra ba chỗ cần sửa đầu tiên: S02 và S06 (hành động then chốt), S07–S08 (lùi máy ra cỡ trung, thêm khom và kéo dây), S03–S04 (giữ hai người cùng khung).

## Bài học

| Học được | Áp dụng vào | Đạt được |
|---|---|---|
| Vai vừa dựng lại thì đứng chồng một chỗ, nên máy cận chụp lẫn mặt vai khác. Lần 3 được 10/15, lần 4 chỉ 5/15 | `kiem_mat.luau` tạm cất các vai khác và chờ tải texture rồi mới chụp | Lần 5: 15/15. Code đã commit `c5a4f8dc` |
| `chay_di k4 xong` đọc `luoi/ma_o.json` ở gốc. Sang lưới v2 mà quên chép thì cả 29 dòng phiếu bị tính "chưa soát" | Việc tiếp theo: cổng nên đọc `ma_o.json` của lưới mới nhất (`luoi/vN`) | Chưa sửa. Lần này đã chép tay |
| Vòng sửa chỉ chỉnh máy quay và mã mặt thì không cứu được hành động. Bắt tay, kéo dây, khom đều cần clip hoặc tư thế riêng | K1 cần một clip ghép tay hai người (bắt tay) và một clip kéo dây hai tay | Lý do chấm mù chỉ tăng 0,13 |
| Mặt X (21) không đọc ra "khổ sở hay ông cụ" | Dùng mã 13 (mệt mỏi) hoặc 38 (gắng sức) cho cảnh khom lết | Chưa áp dụng |
