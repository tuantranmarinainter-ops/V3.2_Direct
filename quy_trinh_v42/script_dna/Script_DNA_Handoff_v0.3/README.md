# Script DNA — Handoff v0.3

Bộ nghiên cứu cấu trúc kể chuyện của 9 kịch bản tiếng Việt, để tiếp tục với Codex, Claude hoặc agent phân tích khác. Mục tiêu: tìm cấu trúc chung có thể tái sử dụng, không ép dữ liệu mới vào một công thức cứng.

## Bắt đầu

1. Đọc `AGENTS.md` và `docs/METHODOLOGY.md`.
2. Mở `viewer/Script_DNA_v0.3_9_kich_ban.html` trong trình duyệt để đối chiếu hai cây hoặc tất cả cây.
3. Chạy `python tools/validate.py --viewer viewer/Script_DNA_v0.3_9_kich_ban.html` từ thư mục gói (Python 3, không cần pip).
4. Khi có SRT mới, đọc `docs/DATA_CONTRACT.md`, phân tích và tạo phiên bản mới; bảo tồn v0.3.

## Thành phần

- `sources/`: 9 SRT gốc, không sửa chữ, ID hoặc thời gian.
- `data/script_dna_data.json`: 785 cue gốc, nhóm nhánh, keyword, giai đoạn, biến thể và ghi chú.
- `viewer/`: HTML offline gốc và trình tạo HTML mở rộng từ JSON.
- `docs/`: cây tổng quát, phương pháp, hợp đồng dữ liệu, lịch sử quyết định.
- `reports/validation.json`: kiểm định máy đọc được, thống kê từng nhóm và từng bài, mã SHA-256 SRT.
- `reports/BASELINE.md`: báo cáo baseline cho người đọc.
- `tools/validate.py`: kiểm tra không thiếu/trùng/đảo cue, đối chiếu nguyên văn với SRT, biên timeline, đồng nhất JSON/HTML.
- `tools/build_viewer.py`: tạo viewer mới từ baseline HTML và JSON cập nhật.
- `AGENTS.md`: lệnh bàn giao, tiêu chí hoàn thành, quy tắc làm việc.

## Trạng thái

PASS kiểm định dữ liệu: 9/9 file, 785/785 cue. 10 nhánh xuất hiện 9/9, 3 nhánh không xuất hiện riêng ở mọi bài. Đây là baseline phân loại định tính, không phải chứng minh quy luật phổ quát.

Không có video gốc trong gói; cue SRT không đồng nghĩa shot camera hoặc câu ngữ pháp. Số shot thật chưa đo. Không tự diễn giải các lỗi nhận dạng lời nói thành lời kể mới. Bài Lời nói đóng băng có 100 ms trước cue đầu; phân biệt mốc cuối với tổng thời lượng phủ cue. Không dùng thống kê chat cũ thay cho JSON và báo cáo kiểm định.
