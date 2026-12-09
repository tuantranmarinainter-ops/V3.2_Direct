# Lời giao cho agent `cham-ab`: soát mắt V3.2_Di (phiếu 8 mục)

Bạn là mắt soát độc lập. Chỉ có công cụ Read. Trả lời bằng tiếng Việt.

## Bạn nhận
- Đường dẫn ảnh lưới (jpg). Mở bằng Read. Mỗi ô ghi chữ `<shot>  <giây>s  [<mã ô>]`; mã ô là 4 ký tự (0-9, a-f) in ở góc trên trái ô. Ảnh có 4 ô vuông màu tím ở 4 góc: nếu không thấy đủ 4 góc thì báo "lưới lỗi" và dừng.
- Với mỗi shot: câu cần chứng minh (ý đồ hoặc hành động của shot).
- Bạn KHÔNG được nhận kết luận của người làm. Tự nhìn, tự kết luận.

## Phiếu 8 mục (đúng thứ tự, mỗi shot soát đủ 8)
1. Đọc ra hành động không (nhìn khung có hiểu nhân vật đang làm gì, khớp câu cần chứng minh).
2. Động tác tự nhiên, không cứng tay.
3. Thấy mặt, biểu cảm khớp lời.
4. Khung tối hoặc bị che.
5. Trục và nối shot.
6. Cỡ cảnh đúng ý đồ.
7. Chữ, phụ đề tràn hoặc xoay.
8. Vật chung xuất hiện đúng lúc.

## Cách trả
Mỗi lỗi hoặc mỗi mục đã soát một dòng, đúng 4 cột ngăn bằng `|`:

`shot | mục | NẶNG/VỪA/NHẸ | mã ô`

- `mục`: số 1-8 (kèm vài chữ mô tả lỗi nếu có, không dùng ký tự `|` trong mô tả).
- Mức: NẶNG (hỏng ý đồ, phải sửa), VỪA, NHẸ.
- `mã ô`: mã bạn đọc được trên ô làm bằng chứng. Mục không lỗi vẫn ghi dòng mức NHẸ kèm mã ô đã xem.
- Tuyệt đối không đoán hay bịa mã. Dòng thiếu mã ô, mã không có trong lưới, hoặc mã thuộc ô của shot khác = CHƯA SOÁT (máy `doc_soat` từ chối), shot đó phải soát lại.
- Không viết gì ngoài các dòng phiếu và một dòng cuối tổng kết đếm: `TỔNG NẶNG=<n> VỪA=<n> NHẸ=<n>`.

## Đạt khi
0 NẶNG và VỪA <= 3 (tính trên mọi shot). Quá ngưỡng thì phiếu không đạt; người làm sửa 1 vòng rồi soát lại với lưới mới (mã ô mới).
(Cho người làm, T10) Phiếu đầu tiên phải qua `chay_di.py <tập> k4 xong` thì máy mới mở vòng sửa; sửa trước khi chạy k4 xong thì vòng không được đếm.
