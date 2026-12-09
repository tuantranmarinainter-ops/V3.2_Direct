# Thẻ luật V3.2_Di bản 2 (số ở tools/v32di/nguong.json, không chép số vào mã)
Giá phút = ước phút/tập 30 s (thêm vào ngân sách ~70, trần 85). Thiếu giá thì chỉ là ghi chú.

## 14 luật nghiệp vụ (nguồn ke_hoach_nghiep_vu.md:113-126)
- N1. Hook 5 giây: câu 1 nêu luật kèm cơ chế game, xong trước giây 5; luật đọc được ngay giây đầu; cảnh 1 <1,5 s, có chuyển động. [P:555, B1.012] ~2 ph, soát mục 1.
- N2. Mỗi câu một hình mới, ~2 shot/câu, cắt ±0,3 s quanh cuối câu. [P:573] ~1 ph, mục 8.
- N3. Hình chứng minh lời, tắt tiếng vẫn hiểu; giao dịch thấy số đổi. [P:560, P:599] ~1 ph, mục 1.
- N4. Chữ đỏ: ≤1 từ/cụm, 8-10 từ/phút, mỗi từ đỏ là một đỉnh hình; động từ chữ trước hành động 0-300 ms. [B1.032, KT.055] ~2 ph, mục 7.
- N5. Luật nhìn thấy và thấy THAY ĐỔI (vật mang chữ/số; thẻ đọc ≥0,6 s ở shot then chốt). [P:507, P:762] ~1 ph, mục 8.
- N6. Mặt người nói phải thấy, đọc đúng cảm xúc; che ≤35% khung; máy phía mặt người nói. [P:1801] ~2 ph, mục 3, máy F2.
- N7. Shot phản ứng: câu thoại người lớn và lúc lộ luật có mặt người nghe ngay sau chữ khoá. [P:1138] ~1 ph, mục 3.
- N8. Trục 180° ghi trước khi đặt máy. [P:1000] ~1 ph, mục 5.
- N9. Khung dọc 9:16: chủ thể giữa, mắt ~46%, 20% dưới cho phụ đề, FOV theo cỡ cảnh. [P:1154, P:1337] ~2 ph, mục 6.
- N10. Phiếu shot 8 ô trước dựng (ý đồ, cảm xúc, hành động, vật chung, phía trục, cỡ cảnh, ánh sáng, nối sau). [P:1769] ~4 ph, chon_dong_tac.py.
- N11. Layout trước, trang trí theo khung; shot khó làm trước, ghi khung dự phòng. [P:385, P:980] ~0 ph (thứ tự).
- N12. Thử vai trước khi đặt máy: dấu ấn (mũ, tóc) không che mày/mắt/miệng. [P:945] ~2 ph, mục 2.
- N13. Một Sonnet soát, khác người làm, 3 khung/shot; sửa 1 vòng (vong_sua_toi_da=1) chỉ shot bẩn và shot kề, còn lỗi ghi no.jsonl, không dừng chờ người. [P:1771; TK:56] ~8 ph.
- N14. Mức lỗi dưới đây. Đạt = 0 NẶNG, VỪA ≤3. [U:8, P:1801] 0 ph.

## Mức lỗi
- NẶNG (không bao giờ nhẹ): chồng mảng, nháy, cú mở yếu, mặt người nói bị che, xuyên người, sai lời/vật/hướng, lộ sớm, chữ đè chữ. Mọi phép mức C (A1-A4, F1, và phép Q3 còn dùng) lỗi = NẶNG.
- VỪA: đọc được nhưng gượng (bố cục lệch, nối shot, sáng chênh). NHẸ: chỉ báo mức B (A5, A6, F2); vào nợ để xem nhưng KHÔNG tính trần "VỪA ≤3" và không mở vòng sửa.
- (T10) Vòng sửa chỉ đếm khi phiếu soát đầu tiên đã qua `k4 xong`: soát 1 -> k4 xong (mở vòng) -> sửa -> soát lại -> k4 xong. Trước K4 phải qua cổng kiểm mặt `kiem_mat.py <tập> xong`.
- Sau 1 vòng sửa còn NẶNG: ghi no.jsonl, vẫn quay; ban_giao.md in nợ đầu tiên, mục 1 "đọc ra hành động" và mục 3 "thấy mặt" lên đầu.
- Phiếu 8 mục (TK:96): 1 đọc ra hành động, 2 động tác tự nhiên, 3 thấy mặt + biểu cảm khớp lời, 4 khung tối/che, 5 trục + nối shot, 6 cỡ cảnh, 7 chữ/phụ đề, 8 vật chung đúng lúc. Mỗi dòng: shot + giây + mã ô trên lưới.

## Máy đo bản 2 (Studio; ngưỡng ở nguong.json)
- C chặn: A1 đứng yên >a1_dung_yen_s trong shot có lời (~1 ph); A2 chân trượt/lơ lửng (~1 ph); A3 bước góc >a3_buoc_goc_do giữa 2 tick (~0,5 ph); A4 gối/khuỷu bẻ ngược (~0,5 ph); F1 khung tối, ngưỡng f1_sang_min = q6_sang_min (~1 ph).
- B báo: A5 tay bám đạo cụ a5_bam_tay_stud; A6 hành động khớp mốc lời ±a6_lech_moc_s; F2 quay lưng >f2_lung_do.
- Q1, Q2, Q4, Q5: không dùng ở bản 2 (giữ mã trong nguong.json, khong_dung=true). Q3 (quét phim) và Q6 còn dùng.

## K0 Kịch bản (T25.2, 09/12)
Đầu vào K0 = bộ bàn giao khâu kịch bản V4.2 (lời đã khoá `giong_ghep/giong.json` + giọng `giong_ghep/ca_bai.mp3` + hồ sơ vai `nguon/ho_so.json`, `tap/nguon/truyen.json`). Chạy `chay_di.py <tập> k0 kich_ban <tập_v42> [--cat a b] [--ghi_de]` (gọi `nap_kich_ban.py`): ra `di/giong.mp3`, `di/cau.json`, `di/loi.txt`, `di/vai_dung_mau.luau`, `tap.json` và ghi giờ khối k0. Không ghi đè file có sẵn trừ `--ghi_de`. Thoát 0 xong, 2 thiếu file lẻ hoặc ffmpeg, 3 tập V4.2 chưa có `giong_ghep/`. Tiếng có trước, hình theo tiếng: K1 chia shot theo `cau.json`. Giờ câu cộng dồn từ `dai` + nghỉ đều (giả định nghỉ đều giữa các câu).

## Devtool (test bất chợt, chưa có tập V4.2)
- `chay_di.py <tập> dev giong [--giong "Đức Trí"] [--toc 4.9] [--nghi 0.35]`: viết `di/loi.txt` (mỗi câu 1 dòng, `/` ngắt nhịp, `*từ đỏ*`) trước; gọi `giong_di.py` bằng venv VieNeu, ra `di/giong.mp3`, `di/cau.json`, `di/giong/giong.json` (câu có `loi_kiem` khác rỗng thì nghe lại; câu rỗng thì thoát 1). Lệnh cũ `giong` còn chạy, in nhắc chuyển sang `dev giong`.
- `chay_di.py <tập> dev gio_cau`: `gio_cau.py <tập>/di/giong.mp3 <tập>/di/cau.json`, cho mp3 có sẵn. ~2–4 ph/tập (máy).

## Cổng K1 (T23.4)
- `chay_di.py <tập> k1 khung` sinh `di/shot.luau` khung giờ từ `cau.json` (không ghi đè). `k1 xong` chạy `chon_dong_tac.py` rồi `kiem_k1.py`: còn CHẶN thì thoát 1, đạt thì ghi `di/k1_dat.json` (sha1 bytes `shot.luau`); `k2|k3|k4|k5 bat` đòi dấu này khớp sha1, sửa `shot.luau` là phải chạy lại `k1 xong`. `k1` (hướng dẫn) tự mở đồng hồ K1. Giá thời gian ~0 ph (máy).

## Động tác
Chọn clip Lua trước (có sẵn trong Studio). Không có thì lấy Mixamo V4.2 (`mixamo42:`). Không dùng clip bị Bỏ, không dùng bản Mixamo thô (`mixamo:`). Trộn ≥tron_s giữa hai clip. Tương đương three.js/Studio lệch ≤tuong_duong_do độ. [TK:72-79] ~3 ph.

## Mâu thuẫn vùng sub (KM:38 so B8.014)
- KM:38 giữ vùng phụ đề 83-88% khung; B8.014 giữ 64-72%. Hai số lệch: không số nào làm chặn.
- Giải: chặn là hộp phụ đề GIAO hộp mặt hoặc hộp chữ trong cảnh = 0 (nguồn ke_hoach_chat_luong.md:263). q3_sub_vung = 0,20 chỉ là vùng 20% dưới chừa cho sub (N9). ~0,5 ph.

## Luật giá thời gian (HĐ 6.8)
1. Luật/phép đo/mục phiếu mới ghi 4 ô: phút/tập · lỗi thật nó chặn (tập, file:dòng) · ai thực thi · khối chạy.
2. Ngân sách khối cứng (~70, trần 85; tập đầu ≤110): thêm luật vượt thì gỡ luật có giá ≥ phần thêm.
3. Giữ khi phút tốn < phút sửa lỗi nó chặn × tần suất lỗi.
4. Không bắt lỗi nào sau 3 tập thì đề xuất gỡ.
5. chay_di.py cảnh báo khối vượt 25%.

## Luật mã K1 (T24)
K1-00, K1-14..23 (mẫu máy, vfx, khối mẫu, xếp vai), sinh máy, phát hạt: xem `tools/v32di/LUAT_K1_V42.md`. shot.luau qua lune 0.11.1.
