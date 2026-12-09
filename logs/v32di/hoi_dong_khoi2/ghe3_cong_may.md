# Ghế 3 · Cổng máy chặn lỗi sớm: K1 V3.2_Di so với V4.2 (09/12/2026)

**Kết luận:** V3.2_Di **12/45**, V4.2 **38/45**. K1 hiện chỉ chặn 2 thứ: id động tác (không có / bị bỏ) và động tác Lua nhỏ ngoài cỡ cận. Mọi lỗi nhịp, máy, đường đi, mặt chỉ lộ ở K4 hoặc không lộ.

## Thử cổng K1 (trên bản chép ở scratchpad)
- shot.luau cố tình hỏng (id trùng, t1 < t0, hở 3 s, dt vào ở giây 20 của shot 0–9, đi 500 stud/s, mã mặt 999, phiếu rỗng, máy rỗng): `k1 xong` **thoát 0**.
- `shot = {}`: **thoát 0**. `k2 bat`, `k2 xong` khi chưa có K1: **chạy, thoát 0** (`chay_di.py:592-634` không đòi khối trước; `trang_thai` chỉ gợi ý).

## So 9 việc (V3 = V3.2_Di tại K1)
| Việc | Cổng V3.2_Di | Cổng V4.2 | V3 | V4 | Bằng chứng V3 · V4 |
|---|---|---|---|---|---|
| 1 Storyboard | Không có hình; 8 ô phiếu không bị kiểm rỗng (chỉ `co_canh`, `hanh_dong` được đọc) | Đo điểm ảnh: che, mặt khuất, chủ thể nhỏ; NẶNG thoát 1 | 1 | 4 | `chay_di.py:234` · `luat_sb.py:20-49,174` |
| 2 Hồ sơ vai | Không kiểm `vai_dung`; mã mặt chỉ kiểm ở K4 (chặn) | Đủ ô, bằng chứng theo câu, mã mặt, trùng màu áo; thoát 1. Skill gọi, cửa `chay_khau` không ép | 1 | 4 | `kiem_mat.py:56,77`; `chay_di.py:357` · `ho_so.py:34-79` |
| 3 Phân vai | Không | `soat` (ô mỏng, neo lời, thiếu mặt/động tác/tay) thoát 1; `kiem_vai` hơn 40 luật, thoát 1 | 1 | 4 | `khuon/shot.luau:10` · `phan_vai.py:206-297,631`; `kiem_vai.py:781` |
| 4 Dope | shot.luau là dope nhưng không kiểm giờ, `moc`, nhịp; A6 chỉ mức B ở K3 | Đi trượt, nhảy chỗ, phản ứng sớm, mật độ nhịp; thoát 1 | 1 | 4 | `THE_LUAT_DI.md:34` · `luat_dope.py:133-352,367` |
| 5 Layout máy | K1 không kiểm. `DK.bo_cuc`, `DK.sua_may` có code nhưng **không được chay_di / brief gọi**; F2 chỉ báo | M1–M19: trục, mặt lệch, lề, ngoài khung, cỡ đầu, shot chết; thoát 1 | 1 | 5 | `do_khung.luau:159,223` · `luat_may.py:340-461` |
| 6 Chọn động tác | **Chặn**: không có, bị bỏ, Lua nhỏ ngoài cận; có gợi ý thay | Có trong kho, đổi phải thấy khác (NẶNG); đo tay lún chỉ theo skill, không nằm trong cửa | 3 | 4 | `chon_dong_tac.py:172-190,406-426` · `kiem_vai.py:240-290`; `hoi_dong_dong_tac_kiem.py:55` |
| 7 Chia shot | Không. N1, N2 (cảnh 1 dưới 1,5 s, 2 shot/câu) **chỉ có trên giấy** | Số shot câu ≥ ⌈giây/1,7⌉, shot > 3,5 s NẶNG, nhịp đoạn | 1 | 5 | `THE_LUAT_DI.md:5-6` · `phan_vai.py:570-613,657`; `luat_may.py:223-255` |
| 8 Cổng khối | `k1 xong` chỉ chặn việc 6; khối sau không đòi K1; không băm shot.luau | Khoá nhịp băm; cửa dải 3–4 thoát 2 khi thiếu/lệch | 2 | 4 | `chay_di.py:627-632` · `chay_khau.py:960-983` |
| 9 Nhịp / animatic | Giọng có trước, giờ câu đúng; không so shot với câu; không animatic | Cổng CB (che, mặt, shot dài, nhịp, M3), chưa ĐẠT không khoá được | 1 | 4 | `chay_di.py` (py_giong) · `animatic.py:120-164`; `khoa_nhip.py` (`_cong_dat`) |

**Lỗ phía V4.2 (đừng chép y nguyên):** `tap_rua_xe_d1` có `kiem/animatic/cong.json` = CHẶN (07/12 09:54) mà `khoa/nhip.json` vẫn được ghi (10:01) và `khoa_nhip.py kiem` hôm nay in KHOÁ KHỚP, vì `kiem()` không xét lại cổng; `_cong_dat` đang là sửa chưa commit. `kiem/storyboard/luat.json` tập này còn 1 NẶNG (shot 5, `bi_che`). `bat_loi.py` chỉ dựng thẻ báo cáo, không phải cổng.

## Lỗi sinh ở khối 2 mà bị bắt muộn hoặc không bắt (Bóng bay, Rửa xe)
| Lỗi | Bắt ở đâu | Bắt được ngoài Studio ở K1? |
|---|---|---|
| Nhịp: 12 shot/30 s (24 shot/phút, V4 đòi ≥ 33), S01 4,12 s, S07 3,9, S12 3,6; 7/8 câu thiếu shot so ⌈giây/1,7⌉ | **Không bắt** | Được, 100% |
| Động tác Lua nhỏ ở cỡ trung/xa (T8, T9) | K4 + chấm mù; từ T10 chặn ở K1 | Đã có |
| Phiếu viết theo lời, vai không lọt khung (T8); S03 B ngoài khung (NẶNG) | K4 mắt | Được (chiếu máy) |
| Cắt mép đầu/bóng, mặt quá nhỏ (S02, S04, S05, S09, S10, S12) | K4 mắt, VỪA, ghi nợ | Được phần đầu người; bóng cần biết cỡ |
| Quay lưng máy (F2, 10 dòng) | K3 đo, NHẸ | Được (yaw + máy) |
| Trượt chân, đi không bước (A2, 14 dòng; T13 sửa tay) | K3 đo, NHẸ; `DK.svt` không được gọi | Được nếu có bảng tốc độ clip |
| Giật 135° (A3, S09, còn trong `loi_can_sua`) | K3/K4 | Một phần (clip Mixamo) |
| Mã mặt không ra đúng biểu cảm (T9, T10, T11) | Chấm mù, rồi cổng mặt K4 | Chỉ mã lạ; ảnh phải ở Studio |
| Tay che mặt, không thấy tay bắt/dây (S02, S08) | K4 mắt, hết 3 lần vẫn dừng | Không (cần ảnh) |
| Tay xuyên người (S02), mặt cắt đáy khi máy ngửa (S06) | **Chỉ chấm mù**, phiếu K4 đã ĐẠT | Cắt đáy: được; xuyên: không |
| `vong_sua.json` sót làm mất vòng sửa (T11) | Người phát hiện | Được (băm shot.luau) |

## Đề xuất đưa về K1 (xếp theo lợi/giá; "máy" = phút/tập, "viết" = ước công)
| # | Cổng | Máy / viết | File đụng | Tái dùng V4.2 |
|---|---|---|---|---|
| 1 | Cấu trúc shot.luau: không rỗng, id duy nhất, shot liền khít = `dai_s`, mọi t nằm trong shot, 8 ô không rỗng, vai ∈ `vai_dung`, mã mặt trong bảng. Đọc bằng LuaJIT, không regex. K2–K5 từ chối khi K1 chưa ĐẠT | <0,1 / 40 ph | mới `tools/v32di/kiem_k1.py`; `chay_di.py` | `kiem_mat.bang_mat`; kiểu cửa `cong_khoa` |
| 2 | Nhịp theo `cau.json`: số shot câu ≥ ⌈giây/1,7⌉, shot 0,6–3,5 s (miễn `tĩnh:`), nhịp đoạn, cảnh 1 < 1,5 s, cắt ±0,3 s | <0,1 / 30 ph (tăng khoảng 5 ph K1 vì phải chia thêm shot) | `kiem_k1.py` | `phan_vai.kiem_so_shot`, `animatic.nhip_doan`, `luat_may.nhip_cat_doan` (chép hàm thuần) |
| 3 | Chiếu máy 9:16 từ `may` + `duong`: chủ thể trong khung, lề, cỡ đầu theo `co_canh`, góc mặt ≤ 45°, trục, tránh 20% đáy. Chưa đo che vì chưa có map | 0,2 / 2 giờ | `kiem_k1.py`; `shot.luau` thêm ô `chu` | `luat_may.khung_xy`, `co_dau_khung`, `goc_mat` (M3, M6, M7, M10); ngưỡng `do_khung.luau` |
| 4 | S = V×T: đường đi đòi clip có bước, tỉ lệ 0,75–1,33; v0 mỗi clip đo một lần ở Studio, lưu JSON | <0,1 / 1 giờ | `kiem_k1.py`, mới `toc_clip.json` | logic `DK.svt`; ý `luat_dope` `di_truot`, `di_dung_yen` |
| 5 | Vật theo lời: mỗi `*từ đỏ*` trong `loi.txt` có shot mang `vat_chung` tương ứng và chủ thể là vật đó ít nhất 1 lần | <0,1 / 45 ph | `kiem_k1.py` | `luat_sb.vat_chot`, `kiem_dau_vao_d4` VAT_THIEU_KHOI |
| 6 | Băm shot.luau + giọng khi K1 ĐẠT; lệch thì tự huỷ `do/`, phiếu, `kiem_mat/ds.json`, `vong_sua.json` (nay `_shot_chua_do` chỉ xét file có tồn tại) | <0,1 / 45 ph | `chay_di.py:337-365` | `khoa_nhip.bam`/`kiem`, và phải xét lại cổng khi `kiem` |

## V3.2_Di nên GIỮ
- `chon_dong_tac`: chặn thật, tôn trọng phiếu Bỏ, kèm gợi ý; luật cỡ khung (V4.2 không có).
- Tiếng trước hình; `giong` / `phu_de` dừng khi thiếu hoặc lệch số câu.
- Một file shot.luau sinh bằng script: nguồn duy nhất, dễ gắn cổng.
- Cổng mặt chụp trên vai thật, đo thật trong Studio (A1–A4, F1), thiếu đo shot nào thì dừng K4.
- 1 vòng sửa rồi ghi nợ; ngân sách phút và luật "giá thời gian" (cổng mới chỉ nên chặn NẶNG, còn lại báo).
