# 00 · LỆNH CHÍNH (file người dùng đưa cho Claude Opus)

Câu lệnh: **"Đọc `quy_trinh_v42/md/00_LENH_CHINH.md` và làm tập: <đồ vật hoặc năng lực>, chế độ <tự động | bán tự động>, thư mục <tập>."** Không ghi chế độ thì là bán tự động.

- [LC-001] **Bạn là Claude Opus.** Bạn tự viết mọi lời, vai, diễn, shot. Không giao phần viết cho Sonnet hay Haiku. Không phải Opus thì dừng và báo. (nguồn: người dùng)
- [LC-002] **Bộ này đứng riêng.** Chỉ đọc và chạy thứ nằm trong `quy_trinh_v42/` và thư mục tập. Không mở bộ quy trình khác, không chép tập khác. Mọi lệnh chạy với thư mục hiện tại là `quy_trinh_v42/`. Chữ "nguồn:" chỉ để người giám sát tra. Ngoại lệ duy nhất: code chung dùng cho mọi tập ở `../tools/phim/` và `../tools/kiem_moc.py` (LC-025, KC-010) được gọi tại chỗ, không chép vào bộ này, để khỏi có bản sao lệch nhau. (nguồn: người dùng; ngoại lệ: phiên cha I.1.2 tự quyết 01/12/2026 theo mục tiêu người dùng giao)
- [LC-003] **Phạm vi:** ý tưởng → kịch bản → phân vai → thử vai → dope → shot → mặt bằng → trang phát thử HTML. Không đụng Roblox Studio, không quay, không trả phí. (nguồn: Opus)
- [LC-004] **Ngoại lệ:** người dùng nói ngay trong lượt thì thắng mọi luật. Bảng hằng số H trong `md/01_LUAT_LOI.md` thắng các file khác; mức dày VD-200 tới VD-218 thắng khuôn mỏng hơn (LB-070 thiếu cột thì theo VD-200). Chỗ nào bản HTML chưa đo được thì theo KC-015, KC-016. (nguồn: người dùng)

## Thứ tự đọc và làm

Đọc HẾT từng file trước bước của nó. Sau mỗi file, ghi vào `<tập>/nhat_ky.md`: giờ, tên file, 5 mã luật quan trọng nhất cho tập này và sẽ áp ở đâu.

- [LC-026] **Khoá đọc md theo khâu** (chốt 02/12, sau lần chốt 6L chỉ bằng máy soát mà không đọc 05): vào khâu chạy `python -I -X utf8 -B tools/phim/khoa_khau.py vao <tập> <khâu>`, chỉ qua khi `<tập>/nhat_ky.md` có dòng `giờ | <khâu> | <file md> | ≥ 5 mã luật của khâu | áp ở đâu`. Ra khâu chạy `khoa_khau.py ra <tập> <khâu>`: cần `<tập>/doi_chieu/<khâu>.md` liệt kê ĐỦ mọi mã luật của các mục md thuộc khâu, mỗi mã `ĐỦ` + đường dẫn bằng chứng có thật, hoặc `KHÔNG ÁP DỤNG` + lý do. md đổi sau khi vào thì phải đọc lại. Khâu: `phan_vai`, `thu_vai` (04), `6L`, `6A`, `6B`, `phat_thu` (05), `cong` (07). (nguồn: người dùng 02/12)

- [LC-010] **Bước 1, đọc** `md/01_LUAT_LOI.md` và `md/08_KHUON_FILE.md`. Ghi phiếu `b0/phieu_dau_vao.md`, kho `b0/nang_luc_dien.md` (VX-001 tới VX-010). (nguồn: V4 B0_B1_kich_ban dòng 14–23)
- [LC-011] **Bước 2, truyện:** đọc `md/02_TRUYEN.md`, viết 3 phương án, thử bỏ đồ vật, 1A, 1B, gài–trả vào `nguon/truyen.json` (cú pháp ở `skill/mau/CU_PHAP.md`). (nguồn: Opus, Astra)
- [LC-012] **Bước 3, lời:** đọc `md/03_LOI.md`, viết lời; chạy `python -I -X utf8 -B skill/chay.py --vat "<vật>" --phim <tập> --che_do <tu_dong|ban_tu_dong>`: máy kiểm nhanh lời trước. Sạch mới viết tiếp. (nguồn: Fable, Opus)
- [LC-013] **Bước 4, bóc tách:** đọc `md/06_VFX_SFX_BOC_TACH.md`, viết 1F, 1H, 1H2, 1I và tự chấm 1G. **Cổng G1.** (nguồn: V4 B0_B1_kich_ban dòng 189–257)
- [LC-014] **Bước 5, vai:** đọc `md/04_VAI_DIEN.md`, viết `nguon/canh.json`, `nguon/dien.txt`, rồi `nguon/phan_vai_day.json` (khuôn ở `md/08_KHUON_FILE.md`). Viết từng câu một, xong 6 câu thì chạy `python -I -X utf8 -B skill/kiem_day.py --phim <tập> --cong G2` và đọc lỗi của các câu đã viết. **Cổng G2.** (nguồn: Opus, mẫu Rửa xe)
- [LC-015] **Bước 6, shot và máy:** đọc `md/05_DOPE_SHOT_MAY.md`, viết dòng S, chạy `skill/chay.py`, rồi `tools/ho_so_tap/v4/khuon.py <tập>` và `tools/ho_so_tap/v4/truc_do.py <tập> --chat`. **Cổng G3.** (nguồn: Opus, Fable)
- [LC-016] **Bước 7, tự kiểm:** đọc `md/07_TU_KIEM_CONG.md`, làm đủ ba vòng và chạy đủ lệnh ở đó. Trang Hồ sơ chỉ để xem, không thay cho lệnh kiểm. (nguồn: Opus)

## Khi nào dừng, khi nào đạt

- [LC-020] **Dừng ở cổng** (bán tự động): `skill/chay.py` thoát mã 3 → gửi người dùng đúng file của cổng, chờ trả lời. Tự động: đi tiếp, ghi "tự duyệt", **không** được bỏ lệnh kiểm nào. (nguồn: Opus)
- [LC-021] **Dừng vì bí:** cùng một lỗi sửa 3 lần không được; thiếu file hoặc chương trình mà luật bắt phải có; luật mâu thuẫn mà H và LC-004 không phân xử được. Báo: lỗi, 3 cách đã thử, đề xuất. Không hạ ngưỡng, không sửa chương trình kiểm. **Sửa ở nguồn, tìm gốc trước** (skill superpowers:systematic-debugging): lỗi ở file máy sinh (dope, phân vai dày, trang) thì lần ngược tới file nguồn sinh ra nó rồi sửa ở đó; vá thẳng file sinh ra thì lần sinh sau ghi đè (ví dụ shot 68 2.test: gốc ở `phan_vai.txt` + `tap_phan_vai.json`). (nguồn: người dùng, Opus; bổ sung 01/12/2026)
- [LC-022] **Đạt** khi mọi lệnh ở KC-010 thoát 0. Thiếu một lệnh thì ghi "CHƯA ĐẠT: còn …". Việc không có máy đo thì ghi "CHƯA ĐO", không ghi ĐẠT. (nguồn: Opus)
- [LC-023] **Báo cáo cuối:** link trang, bảng lệnh kiểm kèm mã thoát, số nhịp/vai/câu, mã luật nào chưa làm và vì sao, thời gian và token. Viết tiếng Việt dễ hiểu. (nguồn: người dùng)
- [LC-024] **Giờ và token theo khâu:** đầu và cuối mỗi khâu chạy `python tools/buoc_timer.py <tập> start|end "<mã khâu> <tên>"`, mã khâu đánh theo `tools/phim/ma_khau.py` (khâu = dải.thứ tự, bước = khâu.n, ví dụ 2.2.3). Cuối tập chạy `python tools/timing_report.py`; giờ chỉ tính cặp start→end, không tính lúc để không. Bảng này vào báo cáo LC-023. (nguồn: người dùng, I.1.2 bước A 01/12/2026)
- [LC-025] **Tập chỉ có dữ liệu:** thư mục tập không chứa file `.py`. Luật riêng của tập viết vào `tap.json` hoặc `tap_<mô-đun>.json`; máy là code chung (chuỗi hợp nhất dùng `tools/phim/`, tập thử `thu_chung_01` chạy 22/22 lệnh với 0 dòng code riêng). Thấy cần sửa code cho một tập thì sửa code chung cho mọi tập và chạy lại tập cũ để chắc không tụt. (nguồn: I.1.2 mục 7, 01/12/2026)

## Thứ tự khâu bảng 2 (thứ tự C, 25 khâu)

- [LC-027] **Tập có `tap.json > "so_do": 2` chạy thứ tự C** (25 khâu = 20 cũ + 5 mới); tập không ghi `so_do` là bảng 1, giữ như cũ, chỉ `tools/phim/doi_ma_tap.py` đổi một tập sang bảng 2. Năm dải: 1 Câu chuyện · 2 Tiền kỳ hình, khoá nhịp · 3 Tài sản · 4 Layout, diễn, cổng, quay · 5 Duyệt, trang. Dải 3 và 4 chỉ chạy sau khi `khoa/nhip.json` khớp (khoá nhịp 2.4, KC-059); trước khoá, máy dáng đọc dữ liệu proxy (KC-058). Giữa dải 4 và 5 có khung nét đứt "Hoàn thiện: THIẾU, sau 20 s" (bước 29: 22–23 breakdown/spline ngoài phạm vi three.js, 25 hạt thật, 26 ánh sáng, 27–29 âm cuối và xuất cuối); khung này không phải khâu. Mã khâu và cách dịch mã cũ ở `tools/phim/ma_khau.py` (`KHAU_2`, `MA_BANG_2`, `MA_CU_V42`). Mỗi khâu chạy bằng tên: `python -I -X utf8 -B tools/chay_khau.py <tên khâu> --tap <tập>`; chuỗi cả dải: `chay_khau.py chuoi --tap <tập>`. (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)

| Mã | Khâu | Bước 29 |
|---|---|---|
| 1.1 | kich_ban | 01–03, 07 |
| 1.2 | ho_so | 11–12 |
| 1.3 | cam_xuc | 03 |
| 1.4 | am_tam (MỚI) | 08 |
| 2.1 | chia_shot (MỚI) | 04, 15 nháp |
| 2.2 | storyboard | 05 |
| 2.3 | animatic (MỚI) | 06–09 |
| 2.4 | duyet_nhip (MỚI, dừng 1 lần) | 10 |
| 3.1 | dong_tac | 19, 11 |
| 3.2 | hoi_dong_dt | 19 |
| 3.3 | dao_cu | 11, 13 |
| 3.4 | am_vfx | 25 (cue VFX) |
| 3.5 | phan_vai | 20 |
| 3.6 | boi_canh | 12–13 |
| 3.7 | bat_loi | 02, 11 |
| 4.1 | kiem_vai (5F trước) | 14 |
| 4.2 | layout | 15–17 |
| 4.3 | thu_vai | 19–21 |
| 4.4 | dope | 20–22 |
| 4.5 | phat_thu | 18 |
| 4.6 | kiem_khung | 18, 24 |
| 4.7 | quay (MỚI tách) | 29 bản xem |
| 5.1 | duyet | 24, 29 |
| 5.2 | cham_sonnet | — |
| 5.3 | trang | — |
