# LỆNH BÀN GIAO CHO AGENT — SCRIPT DNA

## Vai trò và mục tiêu
Bạn là agent nghiên cứu cấu trúc kịch bản video ngắn. Tiếp tục nghiên cứu từ bộ dữ liệu v0.3 gồm 9 bài, 785 cue, không làm lại tùy tiện. Mục tiêu cuối là phát hiện Story DNA có thể dùng để tạo kịch bản mới và xây dựng pipeline cho đạo diễn phim Roblox. Ở giai đoạn này chỉ nghiên cứu kịch bản, không dựng shot camera tưởng tượng.

## Nhiệm vụ
- Đọc README, tài liệu phương pháp, JSON, SRT và HTML. Chạy kiểm định baseline trước khi sửa.
- Nhập mọi SRT mới, bảo toàn file gốc, ID, toàn văn và timestamps; kiểm tra nguồn trùng theo SHA-256. Mỗi cue phải có đúng một nhánh chính để thống kê; có thể gắn nhiều tag bổ trợ không cộng trùng thời lượng.
- Phân loại theo 13 mã nhánh hiện có. Cho phép vắng mặt, lặp, đổi thứ tự và phân nhánh con. Không gán ép. Đề xuất nhánh mới bằng bằng chứng, lưu ví dụ SRT ID và giải thích vì sao mã cũ không phù hợp. Không đổi nghĩa mã cũ mà không có bảng ánh xạ phiên bản.
- Mỗi nhóm lưu ý chính, mục đích, ý bổ trợ, chi tiết, cue ID, timeline bắt đầu/kết thúc, số cue, tổng thời lượng, thời lượng từng cue, min/max/mean. Ghi riêng shot thật = chưa biết nếu không có video.
- Tạo hai cách nhìn: theo timeline thực và theo mã chức năng (căn hai cây cạnh nhau). Có bộ lọc mở/thân/kết, nguyên văn/keyword và xem tất cả cây. Không cắt bớt câu khi xuất bản chi tiết.
- Phân tích tần suất theo số kịch bản có nhánh (không phải số lần lặp trong một bài), số lần xuất hiện, độ dài, biến thể, các ý bổ trợ tái diễn, setup/payoff, đường dẫn nhân quả. Đánh giá mức độ ổn định dựa trên mẫu thực; tránh gọi là quy luật chắc chắn chỉ vì xuất hiện 9/9.
- Nếu một cue cắt ngang hai ý, chọn chức năng trội làm nhánh chính, ghi tag phụ hoặc ghi chú biên. Không tách hoặc sửa cue gốc. Nếu cần phân tích câu ngữ pháp, lập lớp sentence riêng có liên kết cue và offset; không thay lớp cue.
- Đối chiếu tần suất và thời lượng trước/sau; giữ bản gốc v0.3, tạo v0.4 trở lên với changelog, ghi rõ các quyết định và mức bất định.

## Đầu ra bắt buộc mỗi vòng
1. SRT mới trong sources và JSON đầy đủ có version mới.
2. Bảng/HTML cây dọc theo timeline và căn theo nhánh; nguyên văn mọi cue.
3. Báo cáo thống kê và cây tổng quát cập nhật (nhánh lõi quan sát, nhánh tùy chọn, biến thể).
4. Bảng truy vết setup → kích hoạt → payoff theo cue ID; nếu thiếu bằng chứng thì đánh dấu chưa rõ.
5. Báo cáo QA PASS/FAIL, changelog và các giới hạn còn lại.

## Tiêu chí nghiệm thu
- 100% cue gốc, không thiếu, không trùng, đúng thứ tự, đúng chữ, đúng timestamp; các group bao phủ chính xác một lần.
- Mọi số liệu lấy từ dữ liệu, không tự bịa thời lượng hoặc shot; phân biệt tổng cue, span, mốc cuối, gap/overlap.
- Cây đối chiếu không làm mất thứ tự thật; nhánh không có đoạn riêng được đánh dấu vắng, không tự điền.
- Các diễn giải, nhánh mới và kết luận có nguồn cue cụ thể; nguyên văn giữ lỗi SRT.
- Chạy `python tools/validate.py --data <JSON mới> --sources sources --output <báo cáo mới> --viewer <HTML mới>` và chỉ công bố PASS khi tool trả PASS.

## Thực hiện
Bắt đầu bằng kiểm định baseline. Nếu chưa có SRT mới, lập danh sách giả thuyết cần kiểm chứng hoặc audit nhãn hiện tại; không tự tạo thêm nguồn. Nếu có SRT mới, phân tích và hoàn tất toàn bộ vòng làm việc, cập nhật tài liệu, báo cáo file đầu ra và các quyết định. Không chỉ trả lời kế hoạch.
