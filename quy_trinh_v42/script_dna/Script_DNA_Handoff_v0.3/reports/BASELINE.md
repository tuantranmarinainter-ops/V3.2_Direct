# Baseline — kiểm định v0.3

**PASS: 9 kịch bản, 785 cue.** Đối chiếu từng cue JSON với SRT gốc và payload HTML.

| Bài | Cue | Mốc cuối (s) | Tổng cue (s) | Mở/Thân/Kết (s, span) |
|---|---:|---:|---:|---|
| Quả bóng nằm sau hàng rào | 79 | 141.692 | 141.692 | 47.900 / 75.992 / 17.800 |
| Nhắm mắt đi xuyên tường | 89 | 156.292 | 156.292 | 63.700 / 67.992 / 24.600 |
| Ngôi nhà biết đi | 93 | 172.812 | 172.812 | 40.360 / 104.132 / 28.320 |
| Chuyện cười hoá đá | 90 | 164.892 | 164.892 | 78.100 / 75.692 / 11.100 |
| Cần được gọi tên | 88 | 161.252 | 161.252 | 19.440 / 123.372 / 18.440 |
| Tờ báo ngày mai | 87 | 156.592 | 156.592 | 27.100 / 118.992 / 10.500 |
| Cái hố trên bầu trời | 96 | 172.692 | 172.692 | 23.000 / 134.192 / 15.500 |
| Lời nói đóng băng | 89 | 162.892 | 162.792 | 83.900 / 51.992 / 26.900 |
| Bùn quý hơn vàng | 74 | 134.192 | 134.192 | 55.300 / 44.600 / 34.292 |

## Tần suất và thống kê nhánh

| Mã | Nhánh | Bài có nhánh | Số lần nhóm | Tổng cue | TB span/bài có nhánh (s) | TB cue (s) |
|---|---|---:|---:|---:|---:|---:|
| 01 | Hook | 9/9 | 9 | 24 | 4.507 | 1.690 |
| 02 | Quy luật | 9/9 | 14 | 75 | 14.998 | 1.800 |
| 03 | Mở rộng thế giới | 9/9 | 12 | 99 | 19.364 | 1.760 |
| 04 | Khuyết điểm / vị thế bất lợi | 5/9 | 5 | 29 | 10.120 | 1.745 |
| 05 | Cài đặt tiền đề | 9/9 | 14 | 82 | 16.628 | 1.825 |
| 06 | Biến cố | 9/9 | 11 | 73 | 14.551 | 1.794 |
| 07 | Rào cản / cái giá | 8/9 | 16 | 92 | 20.503 | 1.783 |
| 08 | Nhận ra / đảo ngược | 9/9 | 11 | 56 | 11.218 | 1.803 |
| 09 | Thực hiện | 9/9 | 15 | 69 | 13.730 | 1.791 |
| 10 | Hồi hộp / trì hoãn | 6/9 | 6 | 22 | 7.003 | 1.910 |
| 11 | Cao trào | 9/9 | 10 | 62 | 12.584 | 1.827 |
| 12 | Xác nhận kết quả | 9/9 | 10 | 45 | 9.104 | 1.821 |
| 13 | Khép vòng lặp | 9/9 | 9 | 57 | 12.935 | 2.042 |

## Biến thể và ghi chú
- **Quả bóng nằm sau hàng rào** — Khuyết điểm → năng lực. Cơ chế cổng bật không giải thích rõ trong SRT.
- **Nhắm mắt đi xuyên tường** — Nỗi sợ → năng lực. Khuyết điểm là lợi thế trực tiếp.
- **Ngôi nhà biết đi** — Bí ẩn → khám phá → đoàn tụ. Không có khuyết điểm trung tâm của nhân vật; nhà tự hành động.
- **Chuyện cười hoá đá** — Hy sinh → cứu em → hồi phục. Nhân vật hài hước, không phải kém cỏi; cố ý kể câu không ai cười. Cao trào gồm cứu em và giải hóa đá qua hồi tưởng.
- **Cần được gọi tên** — Hy sinh nối tiếp → cứu mẹ → mất tên. Danh tính người hàng xóm được gợi qua ký ức và biệt danh; SRT không xác nhận quan hệ cụ thể.
- **Tờ báo ngày mai** — Tiên tri → đảo nghĩa → cứu cộng đồng. Không thích bơi chỉ là chi tiết phản bác, không phải năng lực cứu người.
- **Cái hố trên bầu trời** — Tình thân → tìm kiếm → cứu cộng đồng. Tìm ông thành công giữa truyện, nhưng đưa ông xuống mới là bài toán chính.
- **Lời nói đóng băng** — Hy sinh tiếng nói → cứu bà. Tính nói nhiều làm tăng giá phải trả, không phải năng lực giải cứu.
- **Bùn quý hơn vàng** — Đảo giá trị tài nguyên → đảo vị thế. Có kết quả lần một, rồi mưa kích hoạt đảo giá trị lần hai.

## Giới hạn
- PASS xác nhận toàn vẹn dữ liệu, không xác nhận nhãn ngữ nghĩa là duy nhất đúng.
- 100 ms đầu của Lời nói đóng băng không có cue; không bỏ sót lời kể.
- Chưa biết số shot thực.
- Chỉ có 9 mẫu; tần suất là quan sát của bộ mẫu, không phải quy luật tác giả.
