# Quy tắc dự án V3.2_Direct (gói chuyển máy)

Rút từ CLAUDE.md của dự án phim Roblox, chỉ phần áp dụng cho V3.2_Di. Đọc `HANDOFF.md` trước.

- **Nói tiếng Việt toàn bộ**: câu trả lời, tóm tắt, câu hỏi, chú thích, báo cáo agent phụ. Chỉ giữ nguyên tên file, lệnh, mã, đường dẫn.
- **Quy trình**: kịch bản đi qua khâu V4.2 (skill `phim-kich-ban-tu-sinh` nhánh A, `phim-kich-ban-co-san` nhánh B), dựng phim theo V3.2_Di (`tools/v32di/chay_di.py`, skill `phim-v32`). Cửa vào gộp: skill `v32-direct`. Nguồn luật V4.2: `quy_trinh_v42/md/`.
- **Đo giờ và token mọi bước** (kể cả việc nhỏ): đầu/cuối `python tools/buoc_timer.py <thư mục chạy> start|end "<tên việc>"` (chờ người dùng thì `note`); cuối bước `python tools/timing_report.py`; báo cáo cuối bước có 1 dòng giờ + token.
- **Kết quả trả bằng bảng 3 khối**: Trước | Trong | Sau (sửa/thay đổi); Học được | Áp dụng vào | Đạt được (bài học, luật); Input | Process | Output (chạy khâu/tool). Mỗi dòng một việc, có số liệu/commit. Câu hỏi nhanh thì không cần bảng.
- **Giữ nguyên byte tệp**: gói đặt `.gitattributes` là `* -text`; đừng bật `core.autocrlf` (các test đếm CR). Chép tệp bằng công cụ giữ byte.
- **Studio**: không tạo part trong x 300..1030 và quanh (0,0,0); đồ của tập ở `workspace.DI_<tập>` (x = -9000). Lưu place khi xong mốc: chép `%LOCALAPPDATA%\Roblox\RobloxStudio\AutoSaves\*_AutoRecovery_0.rbxl` vào `logs/khoi_phuc/` rồi lưu kèm ghi chú; không lưu giữa chừng.
- **Ngưỡng số** chỉ ở `tools/v32di/nguong.json`; không viết cứng vào mã.
- **Công việc**: test pass thì tự commit với thông điệp hợp lý; không push, không merge khi chưa được bảo. Bế tắc thử tối đa 3 cách rồi dừng báo. Việc lớn: kiểm điều kiện (đăng nhập, kết nối, công cụ, file), đưa kế hoạch ngắn để duyệt. Câu mơ hồ: hỏi lại đúng 1 câu.
- **Ảnh**: so bằng số trước, ảnh lưu ra file chứ không đưa vào phiên chính; nhìn bằng mắt thì giao agent `cham-ab` (chỉ trả kết luận chữ).
- **Chụp tĩnh Studio** bằng `tools/v32di/direct/chup_nhanh.py`; VieNeu chỉ là devtool (biến `VIENEU_PY`).
- **Cuối mọi câu trả lời dán 4 link** (artifact riêng của tài khoản chủ dự án, có thể mở nếu có quyền):
  - Quy trình V4.2: https://claude.ai/artifact/6f8kfZbwbfnciS3ftmqTXM
  - M1 (kịch bản + giọng): https://claude.ai/artifact/W3yVt7su94haGwaHuMNn6T
  - M2 (hồ sơ nhân vật -> dope): https://claude.ai/artifact/8mmeDdYWXpW3jhbYASy5Nh
  - Quy trình V3.2: https://claude.ai/artifact/DKNqFoZY1X41zAkbA4ob5W
