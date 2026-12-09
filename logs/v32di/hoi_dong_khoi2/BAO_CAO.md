# Hội đồng: khối 2 "Vẽ truyện tranh" V3.2_Di so với V4.2 (09/12/2026)

3 ghế Sonnet chấm độc lập, phiếu gốc cùng thư mục: [ghế 1 chất lượng](ghe1_chat_luong.md) · [ghế 2 tốc độ, token](ghe2_toc_do.md) · [ghế 3 cổng máy](ghe3_cong_may.md).

## Kết luận
- **V4.2 mạnh hơn** ở chất lượng đầu ra và chặn lỗi sớm. **V3.2_Di mạnh hơn** ở tốc độ, token, mức tự động.
- Nên **nâng cấp V3.2_Di**, nhưng chỉ lấy *luật* của V4.2 thành cổng máy rẻ trong K1. Không bê cả dây chuyền three.js sang.
- Lỗ lớn nhất của K1: `py_k1` chỉ gọi `chon_dong_tac.py` (`chay_di.py:234-242`). Nhịp, giờ shot, 8 ô, máy, đường đi không được kiểm.

| Ghế (thang 45) | V3.2_Di | V4.2 |
|---|---|---|
| 1 Chất lượng đầu ra | 20 | 34 |
| 2 Tốc độ, token, tự động | 36 | 24 |
| 3 Chặn lỗi sớm | 12 | 38 |

## So từng việc
Điểm ghi theo thứ tự ghế 1/2/3. `RX` = `tap_rua_xe_d1/`, `P` = `tools/phim/`, `di` = `tap_bong_bay_di/di/`.

| Việc | V3.2_Di | V4.2 | Bên mạnh hơn | Bằng chứng |
|---|---|---|---|---|
| Storyboard | Phiếu 8 ô chữ, không có hình (2/4/1) | Khung vẽ từng shot, đo che và mặt khuất (4/3/4) | **V4.2** | `tools/v32di/khuon/shot.luau`; `P/storyboard.py:1-4`, `P/luat_sb.py:20-49` |
| Hồ sơ vai | Chỉ ngoại hình (2/5/1) | Muốn, sợ, quan hệ, thói quen, mặt theo câu (4/4/4) | **V4.2** | `di/sinh_shot.py:172-177`; `P/ho_so.py:7-10,34-79` |
| Phân vai | Clip, đường đi, mặt viết thẳng trong shot (2/4/1) | Mỗi câu có hình chứng minh, mỗi vai có ý và đích nhìn; hơn 40 luật (4/2/4) | **V4.2** (V3 rẻ hơn) | `di/sinh_shot.py:51-65`; `P/phan_vai.py:206-297`, `P/kiem_vai.py` |
| Dope | `shot.luau` chính là dope; không kiểm giờ, mốc, nhịp (2/5/1) | Nhịp đủ tay, thân, đầu, mặt; máy soát; bản chạy thật vẫn thiếu nhịp (3/2/4) | **V4.2** về đúng, **V3** về giá | `di/shot.luau`; `P/luat_dope.py:133-352`, `RX/kiem/dope/luat.json` |
| Layout máy | Toạ độ gõ tay; có `do_khung.luau` đo bố cục nhưng chưa được gọi (3/4/1) | 50 mẫu máy, luật M1–M19; bản thật RX 6/6 máy đứng yên (4/2/5) | **V4.2** về cổng, đầu ra thật chênh ít hơn điểm | `tools/v32di/do_khung.luau:159,223`; `P/luat_may.py:340-461`, `RX/layout.json` |
| Chọn động tác | Chặn id lạ, clip bị Bỏ, động tác nhỏ ngoài cận; tự sinh kho (3/5/3) | Kho + hội đồng 3 Sonnet, khoảng 8,8 phút và 7M token (3/2/4) | **V3.2_Di** | `tools/v32di/chon_dong_tac.py:163-190`; `.claude/skills/phim-dai-2-dong-tac-vat-tieng/SKILL.md:32-33` |
| Chia shot | Luật "~2 shot/câu" chỉ trên giấy (2/3/1) | ⌈giây câu / 1,7⌉, cổng chặn (4/4/5) | **V4.2** (rõ nhất) | `tools/v32di/THE_LUAT_DI.md:5-6`; `P/animatic.py:100-120` |
| Cổng của khối | Chỉ động tác; khối sau không đòi K1 (3/4/2) | Cổng nhiều lớp, khoá băm, trần vòng, sổ nợ (4/2/4) | **V4.2** về chặn, **V3** về giá | `tools/v32di/chay_di.py:234-242`; `P/khoa_nhip.py:48-98` |
| Nhịp / animatic | Có giờ giọng thật, không so shot với câu, không xem trước (1/2/1) | Animatic có giọng, người duyệt, khoá nhịp (4/3/4) | **V4.2** | `di/cau.json`; `P/animatic.py:100-165`, `RX/khoa/nhip.json` |

## Lỗi thật đã lọt qua K1 (Bóng bay 30 s)
- 12 shot, trung vị 2,18 s, shot đầu 4,12 s (luật N1 đòi < 1,5 s). **Phiên này tính lại: đúng.**
- 7/8 câu thiếu shot so với ⌈giây/1,7⌉ (cần 21 shot). **Đã tính lại: đúng.** V4.2 sẽ chặn; K1 không báo gì.
- Ghế 3 thử `shot.luau` cố tình hỏng và `shot = {}` trên bản chép: `k1 xong` đều thoát 0 (phiên này không chạy lại).
- `gio.jsonl` ghi K1 = 0,0 phút, nên ngân sách 10 phút của K1 chưa từng được đo. **Đã kiểm: đúng.**
- Vai ngoài khung, cắt mép, quay lưng, trượt chân: chỉ lộ ở K3/K4 hoặc chấm mù.

## Đề xuất nâng cấp (xếp theo lợi / chi phí)
Phút là công viết code một lần, do ghế ước, chưa đo.

| # | Việc lấy về | Lợi | Phút | File sẽ đụng |
|---|---|---|---|---|
| 1 | Đo giờ K1 đúng: bật đồng hồ khi in hướng dẫn, `xong` mới khép | Ngân sách K1 có số thật | 10 | `chay_di.py` |
| 2 | Cổng nhịp theo `cau.json`: chặn hở/chồng giờ và câu không có shot; báo ⌈giây/1,7⌉, shot ngoài 0,6–3,5 s, shot đầu | Bắt 100% lỗi nhịp Bóng bay, 0 token | 30 | `kiem_k1.py` (mới), `chay_di.py`, `nguong.json` |
| 3 | `k1 khung`: in sẵn id, `t0/t1` theo câu, 8 ô rỗng | Hết tính giờ tay | 20 | `chay_di.py`, `khuon/shot.luau` |
| 4 | Kiểm cấu trúc `shot.luau` (rỗng, id trùng, giờ, ô rỗng, vai lạ, mã mặt); K2 từ chối khi K1 chưa đạt | Lỗi dữ liệu không đi tới Studio | 40 | `kiem_k1.py`, `chay_di.py` |
| 5 | Nối `do_khung.luau` (bố cục, quãng = tốc × giờ) vào K3, mức báo | Tool đã viết, đang không ai gọi | 25 | `chay_di.py`, `THE_LUAT_DI.md` |
| 6 | Băm `shot.luau` + giọng; đổi thì huỷ số đo và phiếu cũ | Tránh sót `vong_sua.json` (đã xảy ra ở T11) | 45 | `chay_di.py` |
| 7 | Ô `chung_minh` (thứ bắt buộc thấy) và `y` (vai muốn gì, nhìn ai) | Đúng truyện hơn, soát K4 có chuẩn so | 60 | `khuon/shot.luau`, `kiem_k1.py`, `brief/soat_mat.md` |
| 8 | Truyện tranh thật: sau K2 chụp 1–2 khung mỗi shot trong Studio + mp4 có giọng, `cham-ab` chấm trước K3 | Lợi lớn nhất cho phim: bắt shot không đọc ra khi sửa còn rẻ. Thêm 3–5 phút/tập | 60–90 | `chay_di.py`, `luoi_di.py`, `brief/` |
| 9 | Chiếu máy 9:16 ngoài Studio (chủ thể trong khung, lề, cỡ đầu, góc mặt) | Bắt S03 vai ngoài khung ngay ở K1 | 120 | `kiem_k1.py`, `khuon/shot.luau` |
| 10 | 6–8 mẫu máy tối giản (toàn, trung, cận, đôi, qua vai) | Hết gõ toạ độ máy tay | 60 | `may_mau.py` (mới) |

**Thứ tự nên làm:** 1 → 2 → 3 → 4 (khoảng 100 phút), chạy một tập để đo, rồi mới 5 → 8. Mục 9, 10 để sau; mục 8 có thể đã đủ thay mục 9.

**Một quyết định cần người dùng:** chia theo ⌈giây/1,7⌉ làm Bóng bay tăng từ 12 lên khoảng 21 shot, phim nhanh hơn và tốn thêm công ở K1–K3. Đề xuất: tập đầu chỉ báo, xem phim rồi mới quyết có chặn không.

## V3.2_Di nên GIỮ (đang mạnh hơn)
- Một file `shot.luau` sinh bằng script, gộp storyboard, phân vai, dope, layout: một nguồn, không lệch bản.
- `chon_dong_tac.py`: chặn thật, có gợi ý thay, tự sinh kho đúng clip dùng; luật cỡ khung cho động tác nhỏ.
- Tiếng trước hình; giờ câu lấy từ độ dài giọng thật.
- Soát trên khung Studio thật bằng người soát độc lập, cổng kiểm mặt trên vai thật.
- K1 không hội đồng, không chờ người; 1 vòng sửa rồi ghi nợ; luật "giá thời gian" cho mỗi luật mới.

## Không nên chép từ V4.2
- `storyboard.py`, `luat_sb.py`, `luat_may.py`, `thu_vai.py` đọc cảnh three.js: mang sang phải dựng đôi bối cảnh. Chỉ chép hàm thuần (nhịp, chiếu khung).
- Khoá nhiều khâu, `nhat_ky.md`, trang M2 từng khâu, hội đồng động tác: đắt so với K1.

## Giới hạn của đánh giá
- Tốc độ: V3 khoảng 1,8 phút và 1,5M token mỗi 10 s phim (K1 Bóng bay); V4 khoảng 36 phút và 24M (Rửa xe Đ1, gồm cả cổng và vòng sửa). Mỗi bên một mẫu, khác tập: **chỉ tham khảo**.
- Không ai xem `phim.mp4` hai bên; điểm chất lượng dựa trên file, log và vài lưới ảnh.
- Chưa có kết quả chấm cho phép thử T14 (`do_khung`).

## Việc ngoài phạm vi (chưa sửa)
- V4.2: `RX/kiem/animatic/cong.json` ghi CHẶN (07/12 09:54) mà `RX/khoa/nhip.json` vẫn được ghi lúc 10:01. `khoa_nhip.py` hàm `kiem()` không xét lại cổng; hàm chặn `_cong_dat` chỉ chạy lúc khoá. `tools/phim/khoa_nhip.py` đang có sửa chưa commit (có thể `_cong_dat` được thêm sau lần khoá đó).
