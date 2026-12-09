# Phương pháp nghiên cứu

## Hệ phân cấp
Chủ đề → Mở/Thân/Kết → Ý chính (mã chức năng) → Ý bổ trợ → Chi tiết → Cue SRT → lời kể; shot camera là lớp độc lập nếu có video.

Ý chính thúc đẩy cốt truyện. Ý bổ trợ giải thích, chứng minh, cài cắm, gia vị (hài hước/phóng đại), chuyển tiếp hoặc tăng rủi ro. Keyword chỉ là chỉ mục, không thay lời kể. Một nhóm có nhiều cue. Một mã có thể xuất hiện trong nhiều nhóm và nhiều phase.

## Các bước
1. Đọc toàn bộ SRT, ghi variant và các quy luật, điều kiện, giới hạn, hậu quả.
2. Phân tách các nhịp kể theo chức năng; giữ đúng trình tự nguồn. Gán code và phase độc lập. Không áp tỷ lệ mở/thân/kết trước khi đọc.
3. Lưu keyword có đủ các chi tiết của nhóm; giữ mọi cue nguyên văn. Đánh dấu các ranh giới mơ hồ. Chỉ gán một mã chính mỗi cue để không đếm hai lần; tag phụ riêng nếu cần.
4. Đo số cue và thời lượng. Dùng integer millisecond. Span nhóm = end−start, tổng cue = tổng (end−start) từng cue, trung bình cue = tổng cue / số cue. Gap/overlap có thể làm các chỉ số khác nhau. Tỷ lệ phase dùng mẫu số được ghi rõ.
5. So sánh theo mã chức năng để thấy nhánh chung, đồng thời xem timeline gốc để thấy nhánh lặp hoặc khác thứ tự. Không diễn giải thứ tự đã căn hàng thành thứ tự thực.
6. Phân tích setup/payoff: nối các chi tiết cụ thể, ghi cue nguồn, cue kích hoạt, cue thu hồi; phân biệt liên hệ trực tiếp và diễn giải. Ví dụ quả bóng: 11.000 bóng (10–14) → nhớ kho bóng (40–45) → dòng bóng cứu xe (60–70). Xuyên tường: sợ tối (29–34) → nhận ra lợi thế (53–56) → giữ mắt nhắm (60–67). Các khoảng cue là nhóm tham chiếu chứ không phải ranh giới câu tuyệt đối.
7. Thống kê số bài có nhánh / N; số nhóm lặp; duration và mật độ cue theo từng bài; trung bình có điều kiện trên bài có nhánh (vắng không tính là 0 giây trừ khi có báo cáo riêng). Thống kê bổ trợ cần bộ tag chuẩn hóa trước khi đếm.
8. QA tự động rồi audit ngữ nghĩa thủ công. PASS tự động chỉ xác nhận toàn vẹn cấu trúc và nguồn; không bảo chứng cách phân loại.

## Mục tiêu mở rộng
Tăng mẫu, kiểm chứng nhánh thường gặp, xem các cơ chế thay thế (đảo ngược điểm yếu, bí ẩn/đoàn tụ, hy sinh, đảo nghĩa tiên tri, đảo giá trị). Không đánh đồng tất cả với cấu trúc giải cứu bằng khuyết điểm. Sau khi ổn định mới xây thư viện ý, quy tắc liên kết, phân bổ thời lượng theo biến thể và prompt sáng tác. Chưa có dữ liệu retention, hình ảnh, âm thanh hoặc shot thực; không suy ra các chỉ số đó từ SRT.
