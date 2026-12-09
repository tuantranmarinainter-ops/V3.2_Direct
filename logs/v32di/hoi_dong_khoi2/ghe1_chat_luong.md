# GHẾ 1 · Chất lượng đầu ra: khối "Vẽ truyện tranh" V3.2_Di (K1) so V4.2

Viết tắt: `di/` = tap_bong_bay_di/di/ · CD = tools/v32di/chay_di.py · TL = tools/v32di/THE_LUAT_DI.md · P = tools/phim/ · md05 = quy_trinh_v42/md/05_DOPE_SHOT_MAY.md · RX = tap_rua_xe_d1/

## Kết luận
V4.2 mạnh hơn hẳn ở phần "nghĩ trước khi dựng": chia shot, storyboard thấy được, animatic khoá nhịp, ý đồ diễn. V3.2_Di mạnh hơn ở phần "soát sau trên khung thật".
K1 hiện gần như không phải truyện tranh: là phiếu chữ + toạ độ, cổng chỉ soát tên động tác (CD:234-242). Lỗi đọc truyện lọt tới K4/chấm mù (4,97 → 5,1 → 5,8; cần ≥ 7).
Điểm trung bình 9 việc: **V3.2_Di 2,2 · V4.2 3,7**.

## 9 việc
| # Việc | V3.2_Di làm | V4.2 làm | V3 | V4 | Bằng chứng V3 | Bằng chứng V4 |
|---|---|---|---|---|---|---|
| 1 Storyboard | Phiếu 8 ô chữ mỗi shot, không có hình | Khung vẽ mỗi shot từ máy nháp, máy đo che/vật chốt trên điểm ảnh, `cham-ab` xem | 2 | 4 | tools/v32di/khuon/shot.luau:11-13; TL:14 | P/storyboard.py:1-4; P/luat_sb.py:20-42,70-88; RX/kiem/storyboard/luat.json |
| 2 Hồ sơ vai | Chỉ ngoại hình: dáng, màu, tuổi, phụ kiện | Muốn, sợ, thiệt, quan hệ, biến đổi, thói quen, dáng đi, nét mặt theo câu; ghi bằng chứng lời | 2 | 4 | di/sinh_shot.py:172-177 | P/ho_so.py:7-10; RX/nguon/ho_so.txt |
| 3 Phân vai | Mỗi vai: clip, đường đi, mã mặt; không ghi vai muốn gì | Mỗi câu có hình chứng minh (H:), đạo cụ, chuyển cảnh; mỗi vai có chỗ đứng, đích nhìn, ý | 2 | 4 | di/sinh_shot.py:51-53,57-65 | RX/nguon/phan_vai.txt (dòng H:, V); quy_trinh_v42/md/04_VAI_DIEN.md VD-144, VD-145 |
| 4 Dope | shot.luau = dope: clip + giây, mặt; không tách tay/thân/đầu; 6/12 shot mỗi vai chỉ 1 clip (S02,05,08,09,11,12) | Nhịp 0,5–0,9 s đủ tay/thân/đầu/mặt/nhìn, máy soát luot, di_tai_cho, tay chạm vật. Bản chạy thật vẫn còn thiếu nhịp | 2 | 3 | di/shot.luau (S02, S05, S08, S09, S11, S12) | md05 SM-080, SM-084, SM-230..238; P/dope_chuan.py:152; RX/kiem/dope/luat.json (mat_do_cau: 2–3 nhịp, cần ≥ 6–7) |
| 5 Layout máy | Toạ độ gõ tay, nội suy; T14 đo bố cục 9:16 trên Studio và nạp đè máy, nhưng chưa nằm trong CD | layout.json một nguồn, 50 mẫu máy, luật M1–M19 (trục, mặt, che, shot chết, shot mở tĩnh) | 3 | 4 | di/sinh_shot.py:198; tools/v32di/do_khung.luau:3-14,159 (grep CD, TL: không gọi) | P/luat_may.py:1-12; P/layout.py:1-6; thực tế RX/layout.json 6/6 static, còn M3 lệch mặt 64–67° (RX/kiem/may/luat.json); Cây 43/106 shot máy chạy |
| 6 Chọn động tác | Máy soát id có thật/không bị Bỏ, sinh kho Mixamo; Lua nhỏ chỉ cho cận; clip tương tác 2 người | Danh sách kho, đổi theo chữ neo, hội đồng 3 Sonnet + Opus | 3 | 3 | tools/v32di/chon_dong_tac.py:163-190,406-427; logs/v32di/ket_qua_thu_4.md:36-41 (bắt tay, kéo dây vẫn không đọc ra) | 04_VAI_DIEN.md VD-085, VD-091; RX/nguon/dong_tac.txt; P/hoi_dong_dong_tac.py (tool chỉ dựng trang kết quả) |
| 7 Chia shot | Tay, luật "~2 shot/câu" không có tool thi hành. Bóng bay: 12 shot/30 s, trung vị 2,2 s, 3 shot > 3 s, S01 4,12 s trái N1 (< 1,5 s) | Công thức ⌈giây câu/1,7⌉, cổng nhip_doan chặn | 2 | 4 | TL:5-6; di/shot.luau (t0/t1); CD:234-242 | md05 SM-130, SM-136; P/animatic.py:100-110. Lưu ý RX D1 (6 shot/14,3 s) chạy trước cổng này, chưa được đo |
| 8 Cổng của khối | K1 chỉ chặn id hỏng + cỡ khung. Cổng thật ở K4: khung Studio, phiếu 8 mục, máy A/F, kiểm mặt; 1 vòng sửa rồi ghi nợ | Chặn ngay trước khi dựng (storyboard, animatic, khoá nhịp, layout). Hết trần thì ghi nợ, nhiều khâu RX còn nợ | 3 | 4 | CD:196-197,234-242,352-358; di/no.jsonl; di/ban_giao.md | P/animatic.py:12,120; P/khoa_nhip.py:69-98; RX/trang_thai.md (sổ nợ D4-2.1…4.4) |
| 9 Nhịp/animatic | Có giờ giọng thật (cau.json) nhưng không xem được nhịp trước khi quay | Animatic có giọng + phụ đề, người duyệt, khoá nhịp bằng băm | 1 | 4 | CD:190-193; TL mục "Lồng tiếng" (không có bước animatic) | RX/animatic/doan_01.mp4, phieu_duyet_D1.txt; RX/khoa/nhip.json. Người duyệt khoá dù cham-ab chỉ chấm hình 4/10 |

## Khác nền tảng
- Không chép được: storyboard.py, luat_sb.py, luat_may.py, thu_vai.py đọc canh.json + Gà R6 three.js. Mang sang Studio phải dựng đôi bối cảnh, dễ lệch.
- Mang được: luật (số shot, hình chứng minh, ý vai, shot mở không tĩnh) và cách làm "xem khung + giọng trước khi diễn". Studio tự chụp khung thật nên rẻ hơn vẽ lại.

## Đề xuất lấy về V3.2_Di (xếp theo lợi cho phim)
| # | Lấy gì | Lợi | Ước công (+phút/tập) | File đụng |
|---|---|---|---|---|
| 1 | Truyện tranh trong Studio: sau K2, chụp 1–2 khung/shot (tư thế đứng, máy thật), ghép lưới + mp4 có giọng, `cham-ab` chấm "đọc ra hành động" trước K3 | Bắt shot không đọc ra, vai ngoài khung (S03), máy sai khi sửa còn rẻ | 60–90 ph code (+3–5) | CD (bước mới giữa K2, K3), luoi_di.py, brief/ mới |
| 2 | Cổng K1 chia shot: mỗi câu ≥ ⌈giây/1,7⌉ shot, shot 0,6–3,5 s, S01 ngắn hoặc máy chạy, đủ mọi câu | Nhịp nhanh, đúng giọng; thực thi N1, N2 đang chỉ trên giấy | 30–45 ph (+1–3 do thêm shot) | kiem_k1.py mới, CD py_k1, nguong.json |
| 3 | Thêm ô `chung_minh` (vật/hành động bắt buộc thấy) và `y` mỗi vai (muốn gì, nhìn ai); K1 chiếu hình học kiểm vật/vai phải thấy nằm trong khung | Đúng truyện hơn; soát K4 có chuẩn so | 60 ph (+3) | khuon/shot.luau, kiem_k1.py, brief/soat_mat.md |
| 4 | Nối do_khung.luau (bố cục + độ mượt) vào K3 làm cổng báo | Tool đã viết, đang dễ bị quên | 20–30 ph (+1) | CD huong_dan k3, py_k4, TL |
| 5 | Cổng nhịp diễn nhẹ: shot > 1,5 s thì mỗi vai chính ≥ 2 mốc đổi (clip, mặt hoặc nhìn) | Bớt "tượng" | 30 ph (+3) | kiem_k1.py, khuon/shot.luau |
| 6 | Hồ sơ vai mini 4 ô (muốn, sợ, thói quen, mặt mặc định) trong tap.json | Chọn động tác và mặt có lý do, vai khác nhau | 20 ph (+3) | khuon mới, CD k0/k1 |
Giá: theo luật giá của TL, +11–16 phút/tập; còn trong trần 85 vì lần chạy Bóng bay tổng 37,7 ph (di/ban_giao.md).

## V3.2_Di nên GIỮ
- Giọng có trước, giờ câu tính từ độ dài thật.
- Soát trên khung Studio thật bằng người soát độc lập, mã ô bắt buộc (brief/soat_mat.md); máy A1–A6, F1 đo trên rig thật.
- Cổng kiểm mặt trên vai thật (CD:352-358) và luật cỡ khung cho động tác nhỏ (chon_dong_tac.py:163-190).
- Clip tương tác 2 người có số đo tay chạm; một vòng sửa có trần, nợ in ra bàn giao.
- Một nguồn sinh_shot.py → shot.luau; khối gọn, không đẻ thêm hàng chục file như V4.2.

## Chưa kiểm
- Không xem phim.mp4 của hai bên; chỉ xem 1 lưới chấm mù Bóng bay và 1 ô lưới RX. Lưới Bóng bay thấy phụ đề bị cụt hai mép: nên kiểm trên mp4 (ngoài phạm vi K1).
- Không thấy file kết quả phép thử 5 (T14) trong logs/v32di/, nên hiệu quả do_khung chưa có điểm chấm.
