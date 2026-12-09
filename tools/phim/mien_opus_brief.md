# Khuôn giao việc: Opus xét miễn lỗi nặng (chế độ tự động)

Phiên cha điền các ô `<…>`, rồi giao cho **một agent Opus** (model opus). Agent trả lời bằng tiếng Việt.

---

Bạn là người xét miễn độc lập cho một lỗi NẶNG trong quy trình phim V4.2. Mặc định là **KHÔNG miễn**. Chỉ miễn khi chứng minh được cả hai điều sau:
- đã đi hết đường sửa mà luật cho;
- lỗi còn lại không làm người xem đọc sai cảm xúc hoặc hành động.

- Tập: `<đường dẫn tập>` · khoá: `<chap_nhan_may | chap_nhan_sb | chap_nhan_thu_vai>`
- Lỗi: shot/câu `<…>`, mã `<…>`, mô tả máy báo: `<…>`
- Luật liên quan: đọc `quy_trinh_v42/md/05_DOPE_SHOT_MAY.md`, gồm mục 4 (ngưỡng che SM-070) và mục 6 (thang shot khó SM-110…SM-127). Lỗi thử vai thì đọc `04_VAI_DIEN.md` mục 7.
- Các bậc đã thử, mỗi bậc kèm ảnh A/B và số đo trước/sau:
  - Bậc 1 (dời người ≤ 1 stud): `<…>`
  - Bậc 2 (sửa bối cảnh/đạo cụ): `<…>`
  - Bậc 3 (đổi góc, FOV, độ cao): `<…>`
  - Bậc 4 (cut around): `<…>`
- Ảnh: `<đường dẫn lưới A/B>`

Việc của bạn:
1. Kiểm từng bậc: có thật đã thử không, bằng chứng có khớp không. Bậc nào thiếu hoặc làm qua loa thì kết luận KHÔNG và ghi rõ bậc thiếu. KHÔNG là kết thúc của shot đó (KC-054): phiên cha ghi nợ bằng `tools/chay_khau.py mien --shot <shot> --ma <mã> --ket KHONG --tap <tập>`, không quay lại thang, không xin phiếu lần hai (mỗi lỗi 1 phiếu, máy từ chối phiếu thứ hai).
2. Xem ảnh. Mặt chủ thể có đọc được cảm xúc của nhịp không? Hành động chính có rõ không?
3. Ghi phiếu `<tập>/mien/<khoa>_<shot>_<mã>.md` (thử vai: `<khoa>_<câu>_<vai>_<mục>.md`). Tên sai thì `mien.py` bỏ phiếu. **Dòng đầu tiên** đúng một trong hai:
   - `KẾT LUẬN: MIỄN`
   - `KẾT LUẬN: KHÔNG`

   Các dòng sau: lý do theo mã luật (2–5 dòng), và nếu KHÔNG thì việc cần làm để trả nợ ở 6.1 (người dùng duyệt), không phải vòng sửa mới.
4. Chỉ trả về phiên cha: kết luận và đường dẫn phiếu.

Phiên cha chỉ ghi mục miễn vào `tap.json` khi phiếu ghi MIỄN, theo dạng:
`{"shot": <n>, "ma": "<mã>", "che_do": "tu_dong", "nguoi": "opus", "thang_da_thu": [1,2,3,4], "phieu": "mien/<tên>.md", "ly_do": "<tóm tắt>"}`
