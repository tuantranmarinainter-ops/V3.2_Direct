# 08 · MỖI TẬP PHẢI RA NHỮNG FILE NÀO

- [KF-001] Máy `skill/kiem_day.py` đọc đúng bảng này: thiếu file hoặc nhỏ hơn số byte tối thiểu là LỖI. Số byte chỉ chặn file rỗng; chất lượng do luật ở cột cuối quyết định. "Mô hình" = Opus viết tay; "máy" = chương trình sinh, không sửa tay. (nguồn: V4 B0_B1_kich_ban; Opus)

| Cổng | File | Byte tối thiểu | Ai viết | Nội dung, luật |
|---|---|---|---|---|
| G1 | `nhat_ky.md` | 300 | mô hình | file đã đọc, mã luật sẽ áp (LC-010) |
| G1 | `b0/phieu_dau_vao.md` | 300 | mô hình | vật, chế độ, câu hỏi đã trả lời |
| G1 | `b0/nang_luc_dien.md` | 2000 | mô hình | VX-001 tới VX-010 |
| G1 | `nguon/truyen.json` | 9000 | mô hình | ý, luật, gài–trả, vai, lời |
| G1 | `b1/kinh_thanh.md` | 1500 | mô hình | 1A đủ 6 mục, 1B đường cảm xúc từng vai, điểm chuyển gắn chữ |
| G1 | `b1/bang_duyet_thoai.md` | 2500 | mô hình | 1C+: câu, cụm, chữ đỏ, số từ, giây, nhịp, mốc % |
| G1 | `b1/boc_tach.md` | 2500 | mô hình | 1F, VX-011 tới VX-028 |
| G1 | `b1/the_dao_cu.json` | 800 | mô hình | thẻ từng món, VX-015, VX-027 |
| G1 | `b1/vfx/vfx.json` | 500 | mô hình | 1H, VX-058 |
| G1 | `b1/vfx/kich_ban_vfx.md` | 800 | mô hình | bảng người đọc của VFX |
| G1 | `b1/sfx/sfx.json` | 500 | mô hình | 1H2, VX-071 (giờ ĐOÁN) |
| G1 | `b1/sfx/kich_ban_sfx.md` | 800 | mô hình | bảng người đọc của SFX |
| G1 | `b1/kiem_ke.md` | 800 | mô hình | 1I, mọi vật thấy trong khung |
| G1 | `b1/tu_cham_1G.md` | 1500 | mô hình | từng dòng 1G: ĐẠT hay không, bằng chứng số câu |
| G1 | `b1/bang_chot.md` | 400 | mô hình | chỗ còn mơ hồ, hỏi một lần (VX-048) |
| G2 | `nguon/canh.json` | 1500 | mô hình | cảnh, khối, mốc (VD-230) |
| G2 | `nguon/dien.txt` | 8000 | mô hình | diễn và shot theo chữ (VD-231) |
| G2 | `nguon/phan_vai_day.json` | 60000 | mô hình | KF-002 |
| G2 | `b1/kich_ban_phan_vai.md` | 8000 | máy | bản kịch bản rút gọn |
| G2 | `b1/phan_vai_day.md` | 60000 | máy (`--xuat`) | bản người đọc của KF-002 |
| G2 | `b1/ho_so_nhan_vat.json` | 1500 | máy | hồ sơ vai |
| G2 | `b2/mat_bang.md` | 1200 | mô hình | từng cảnh: mốc, khoảng cách, trục, phía máy, lối đi, vật chắn |
| G2 | `b5/thu_vai_specs.json` | 3000 | máy | thông số thử vai |
| G2 | `b5/thu_vai.md` | 2500 | mô hình và máy | 5F: từng vai, câu thử, phải thấy gì, kết quả |
| G3 | `b6/layout.json` | 5000 | máy | chỗ đứng và máy |
| G3 | `b6/dope_sheet.json` | 5000 | máy | dope theo shot |
| G3 | `b6/dope_chi_tiet.json` | 5000 | máy | đỉnh động tác đo trên khung nướng |
| G3 | `b6/shotlist.md` | 3000 | máy | bảng shot |
| G3 | `b6/storyboard.md` | 4000 | mô hình | 6A: từng shot, trong khung có gì, phải thấy gì, nối shot sau |
| G3 | `b1/story_reel.md` | 1500 | mô hình | nhịp phim theo giây: hình, lời, VFX, SFX cạnh nhau |
| G3 | `b6/tu_cham_B6.md` | 1500 | mô hình | bảng tự chấm mục 13 của `md/05_DOPE_SHOT_MAY.md` |
| G3 | `xem.html` | 100000 | máy | trang phát thử |
| G3 | `tu_kiem.md` | 1500 | mô hình | ba vòng và kết quả lệnh (`md/07_TU_KIEM_CONG.md`) |

- [KF-002] Khuôn `nguon/phan_vai_day.json`. `khoi` có đúng một mục cho mỗi vai có mặt trong mỗi câu (theo `dien.txt`). `t` lấy đúng giây của chữ neo; `toa_do` là `x; y; z` ở giây đó, y là độ nâng. Giây và toạ độ tra ở `b1/sub.json`, `b2/cho_dung.json` sau lần chạy `skill/chay.py`; máy báo lệch bao nhiêu thì sửa theo. Động tác lớn ghi thêm `"lon": true`. (nguồn: Opus, mẫu Rửa xe)

```json
{"cau": {"1": {"boi_canh": "", "hinh_chung_minh": "", "trang_thai": "", "dao_cu": "", "chuyen_vao": "", "am_thanh": "", "shot_goi_y": "", "tu_do_dinh": "", "su_kien": ""}},
 "khoi": [{"cau": 1, "vai": "MA", "moc": "moc_1", "nen": false, "nhin": "", "y": "", "giu_mat_ly_do": "", "giu_nhin_ly_do": "",
   "nhip": [{"t": 0.0, "chu": "", "anim": "", "tay_trai": "", "tay_phai": "", "than": "", "dau": "", "mat": "22·3", "nhin": "@MA", "cam": "P -, T -", "toa_do": "0; 0; 0", "pha": "da"}]}]}
```

- [KF-003] Không viết tay file của máy. Muốn đổi thì sửa trong `nguon/` rồi chạy lại. (nguồn: Opus)
- [KF-004] **Khuôn `khoa/nhip.json` (bảng 2, do `tools/phim/khoa_nhip.py` ghi, không viết tay):** `{shot: [[cau, i, co, chu, goc]...], doan, nguoi, phieu, bam}`; `bam` băm `dong_shot`, `gio_shot` (`animatic/gio_shot.json`), `giong` (`giong.json`), `sb_anh` (ảnh các shot trong đoạn). Không băm phân vai dày. Đoạn đầu: `nguoi_dung` + `phieu` (lưới ảnh storyboard đã duyệt); đoạn sau `cham-ab`. `mo` dời khoá cũ sang `khoa/nhip_cu_<n>.json`. (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
- [KF-005] **Thư mục `animatic/`:** `gio_shot.json`, `doan_NN.mp4`, `luoi_doan_NN.png`, `phieu_doan_NN.txt`; cổng CB ghi `kiem/animatic/cong.json` (SM-249). (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
- [KF-006] **Thư mục `proxy/`:** `_dong_tac_ghep.luau`, `vat_lieu.json`, `dao_cu_3d.js` do `proxy.py` sinh khi thiếu file thật; chỉ dùng trước khoá nhịp, không ghi đè file thật (SM-248). (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
- [KF-007] **Ô `giu`:** dòng `G <vai> dung|ngoi|cam|nam|di` trong `nguon/phan_vai.txt`, tuỳ chọn, chọn dáng đóng của vai ở câu đó cho nhịp giữ (pha `giu`) của bản thô ở 2.1; 3.5 `phan_vai` ghi đè bằng nhịp thật. (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
