# Hợp đồng dữ liệu v0.3

`data/script_dna_data.json` có `labels`, `goals` (mảng với phần tử 0 rỗng, code 1..13) và `stories`.

Mỗi story: `name` trùng phần tên trước ` [` của SRT; `cues` (mảng {id, start, end, text}); `groups` (mảng {code, first, last, keywords, phase, start, end}); `variant`, `note`, `duration` (mốc end của cue cuối), `bounds` (ID cue cuối mở và thân).

- Mọi thời gian là số nguyên ms; ID cue bắt đầu từ 1. `first`/`last` inclusive. `phase`: 0 mở, 1 thân, 2 kết. Code không quyết định phase: quy luật/cài đặt có thể xuất hiện ở thân, xác nhận có thể nằm trước kết.
- Group.start và end lấy từ cue đầu và cuối, không tự nội suy. Group sắp theo timeline. Tất cả group nối thành chính xác danh sách ID của source. Mỗi group một code chính. Không lẫn ID giữa các story.
- Text nguyên văn kể cả lỗi ASR, dấu câu, dấu hiệu âm thanh; giữ xuống dòng nếu nguồn có. Không coi cue là câu ngữ pháp hay shot thật.
- Phân biệt `duration`, `span_ms`, `cue_sum_ms`, `cue_mean_ms`; báo cáo `gap_net_ms` là mốc cuối trừ tổng cue (không phải độ dài hợp các khoảng nếu overlap). Với dữ liệu mới có overlap/gap, kiểm tra thêm union coverage nếu cần.
- Khi mở rộng, đề xuất trường `secondary_tags`, `evidence`, `confidence`, `setup_payoff_links` hoặc sidecar JSON; chưa có nhãn phụ chuẩn hóa trong baseline. Lưu cue ID và story name cho mọi liên kết. Không tuyên bố đã có annotation câu/shot nếu chưa tạo.
- Khi cần thêm bài, giữ cùng schema để viewer và validator chạy. Nếu đổi schema thì version, migration, cập nhật tool và test. Không ghi đè baseline.

Ví dụ trích từ dữ liệu:
```json
{"code": 1, "first": 1, "last": 2, "keywords": "Hiện tượng mất bóng", "phase": 0, "start": 0, "end": 3500}
```

Lệnh tạo HTML mới:
```
python tools/build_viewer.py --data data/script_dna_data_v0.4.json --output viewer/Script_DNA_v0.4.html --version v0.4
```
