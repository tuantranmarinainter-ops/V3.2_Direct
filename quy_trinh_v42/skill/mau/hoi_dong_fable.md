# Giao bài cho hội đồng Fable (chấm sau khi kiem.py thoát 0)

Trong bài thi này hội đồng CHƯA chạy: đề cấm mở agent con. File này là bài giao sẵn.

Ba ghế độc lập, không đọc ý kiến nhau, mỗi ghế chỉ đọc file được giao:
1. Ghế truyện: `b1/kich_ban_phan_vai.md`.
2. Ghế diễn và máy: `b6/shotlist.md`, `b6/dope_chi_tiet.json`, `ban_ve/`.
3. Ghế người xem: chỉ mở `xem.html`, phát một lần, không đọc gì trước.

Mỗi ghế trả đúng bảng: | mục | điểm 0–10 | bằng chứng (số câu/shot) | sửa dòng nào trong nguon/ |
Mục: móc 5 giây đầu; luật rõ; điểm yếu thành lời giải; twist bất ngờ mà công bằng; mặt và thân đọc được khi tắt tiếng; shot nào thừa; chỗ muốn lướt; câu cuối.

Gộp: lấy điểm thấp nhất từng mục. Mục <7 thì sửa rồi chạy lại `chay.py`; tối đa 2 vòng, rồi trình người dùng kèm điểm cả trước và sau. Cấm sửa theo ý không có bằng chứng số câu/shot.
Chế độ tự động: hội đồng chạy một lần sau G3. Bán tự động: ghế truyện ở G1, hai ghế kia ở G3.
