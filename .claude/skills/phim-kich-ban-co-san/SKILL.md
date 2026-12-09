---
name: phim-kich-ban-co-san
description: Chạy dải 1 (khâu 1.1–1.3, và 1.4 `am_tam` ở bảng 2) cho tập phim V4.2 nhánh B - đầu vào là video mẫu, sub (chữ) và file lồng tiếng; giữ y nguyên lời theo file lồng tiếng, giờ lấy từ tiếng, máy soát và đọc mù chỉ báo, rồi Nghe thử, Duyệt 2, hồ sơ vai. Dùng khi phim-tu-dong gọi dải 1 với phiếu nhanh B, hoặc người dùng nói "nhập video + sub + giọng", "kịch bản có sẵn", "dùng lời có sẵn" cho một thư mục tập. Có thêm **kiểu dịch**: chỉ có mp4 + sub tiếng nước ngoài, không giọng → dịch sát sang kịch bản Việt, chấm như skill A, chụp 10 khung mỗi shot làm phiếu tham khảo ("dịch sub", "sub tiếng Anh ra kịch bản Việt").
---

# Dải 1, kiểu có sẵn: video + sub + lồng tiếng → lời khoá → hồ sơ vai

Phiên bản: 1.2 (07/12/2026) · cài/kiểm: `python -I -X utf8 -B tools/skills_phim/cai_skill.py --kiem`

Skill chỉ nói bước nào, lệnh nào, lúc nào. Luật ở `quy_trinh_v42/md/02_TRUYEN.md` mục 2 (nhánh B), `quy_trinh_v42/md/03_LOI.md` và `quy_trinh_hop_nhat/KICH_BAN.md` mục 5–6; đọc trước khi làm, không chép vào đây. Tiếng Việt toàn bộ. Mọi lệnh chạy từ gốc kho.

**Người dùng đã chốt (03/12): giữ y nguyên lời theo file lồng tiếng.** Máy chỉ báo, không sửa lời, không viết thêm câu. Bỏ hẳn thi cốt. **Ngoại lệ duy nhất, đè TR-019** ("không sửa một chữ"): tiếng đứng trên sub, nên được sửa lỗi chính tả hoặc lỗi nghe nhầm của sub cho khớp tiếng, ghi từng chỗ, xong trước niêm phong.

## 0. Nhận tập
- `<tập>` = thư mục có `tap.json`. **Chạy thử**: `python -I -X utf8 -B tools/phim/chep_tap_thu.py <tập>`, rồi làm trên bản chép `logs/thu_skill/<tên>_thu` mà lệnh in ra. **Không niêm phong bản chép** (sổ mốc dùng chung, niêm phong thử sẽ chặn tập thật): chạy thử dừng ở `phieu kiem`, hoặc chỉ chép tập đã niêm phong sẵn.
- Phiếu `<tập>/b0/phieu_dau_vao.json` phải có `nhanh` = B và đủ `b.giong` (file lồng tiếng), `b.chu` (sub .txt hoặc .srt); `b.video_mau` tuỳ chọn. Không hỏi chế độ trong chat.
- Đo giờ: `python tools/buoc_timer.py <tập> start "kich_ban" --khau kich_ban` ở đầu, `end` ở cuối; tương tự `ho_so`, `cam_xuc`, `am_tam` (tên khâu, mã bảng 2: 1.1–1.4).
- Lệnh nhập (gọi tắt `NB`): `python -I -X utf8 tools/tap_phim/nhap_nhanh_b.py --phim <tập> <bước>`. Thoát 1 = có LỖI, 2 = phiếu không phải nhánh B.

## 1. Nhập (trước niêm phong: `phieu kiem` đòi đã khớp; `dat` sau niêm phong bị từ chối)
| Bước | Lệnh | Đạt khi | Không đạt thì |
|---|---|---|---|
| B.1 | `NB kiem` | thoát 0 | thiếu file, tiếng im: DỪNG, báo người dùng |
| B.2 | `NB khop` | `b0/dau_vao/b_khop.json` có tỉ lệ khớp ≥ 0,80 | mục "Sub lệch tiếng"; sửa sub xong **trước** B.4 |
| B.3 | `NB mo` (chỉ khi có video mẫu) | ra `b0/mau/nhip.json`, `so_do.json` | đọc lỗi. Rồi điền tên riêng của phim mẫu vào `b0/mau/ten_cam.txt` (file `mo` sinh ra rỗng) |
| B.4–B.5 | `NB khung` lần 1 sinh `b0/dau_vao/b_suy_nguoc.json`; phiên này điền (xem dưới); `NB khung` lần 2 để kiểm | lần 2 thoát 0 | sửa đúng mục bị báo, không đổi lời |
- Điền `b_suy_nguoc.json`: luật thế giới, vai, bối cảnh, đồ vật dạng `{"ten", "cau": [số câu bằng chứng]}`, twist, vai trò từng câu, và **`tu_do` (chữ đỏ)**, vì `NB xuat` lấy chữ đỏ từ đây. Mục trống ghi "không có". Đã có khung mà phải sửa sub: cập nhật cột `loi` trong khung rồi chạy `NB khung` lại.
- Rồi `python -I -X utf8 tools/tap_phim/phieu_dau_vao.py --phim <tập> kiem`. 0 LỖI mà chưa có `niem_phong`: DỪNG, gửi người dùng **một tin** gồm danh sách chỗ lệch còn lại (whisper hầu như luôn có), lời nhờ `dat b.da_xem_lech=true` sau khi xem, rồi tự chạy `niem_phong` (niêm phong chốt chế độ). Đã niêm phong thì đi tiếp.

### Sub lệch tiếng
- Đọc từng chỗ lệch trong `b_khop.json`. Lệch vì sub gõ sai chính tả hoặc nghe nhầm: chép sub sang file mới **cùng khuôn** (sub .srt thì `b0/dau_vao/chu_sua.srt` giữ số thứ tự và giờ; .txt thì `chu_sua.txt` mỗi câu một dòng), sửa đúng chữ cho khớp tiếng, ghi từng chỗ (câu, chữ cũ → chữ mới, lý do) vào `b0/dau_vao/sua_sub.md`, chạy `phieu_dau_vao.py --phim <tập> dat b.chu=<file mới>`, rồi `NB khop` lại.
- Lệch khác (tiếng có câu mà sub không có, hay ngược lại; đoạn thừa/thiếu ≥ 8 từ): không tự thêm, không tự bỏ. DỪNG, báo người dùng kèm số câu.

## 2. Xuất và kiểm bàn giao
- `NB xuat` → `b1/bang_duyet_thoai.json`, `b1/sub.json`, `b0/dau_vao/loi_mp3.json`. Báo "MẤT CHỮ" thì DỪNG: sub khác file chữ. **Không chạy `sinh_sub.py`** (`tools/tap_phim/sinh_sub.py`, sẽ ghi đè `b1/sub.json` của `xuat`).
- `python -I -X utf8 tools/tap_phim/kiem_ban_giao.py --phim <tập>` (chữ giữ 100%, sub lệch tiếng ≤ 0,1 s; chưa niêm phong thì nó bỏ qua); thoát 1 thì đọc dòng LOI, sửa đúng chỗ, chạy lại.
- Có video mẫu: `python -I -X utf8 tools/tap_phim/kiem_khong_chep.py --phim <tập>`; tên trong `ten_cam.txt` lọt vào b1 là LỖI.

## 3. Đầu ra chung (phiên này viết, chưa có lệnh sinh)
- File lời `số|nhịp|cảm xúc|ai|lời` (+ dòng `G|...`), khuôn mẫu `quy_trinh_hop_nhat/thu_vai/cai_loa_d16/nguon_chup/BAI_LOA_DAI.txt`. Lời và nhịp **chép nguyên văn** từ `b1/bang_duyet_thoai.json`; vai trò câu, gài, ai nói lấy từ `b_suy_nguoc.json`. Ghi đường dẫn vào khoá `loi` của `tap.json`.
- `<tập>/tap/nguon/truyen.json` theo khuôn `quy_trinh_v42/skill/mau/mau_truyen.json`; `giay` = độ dài file lồng tiếng; `cau` = `[số, nhịp, cảm xúc, lời]`, lời y nguyên, chữ đỏ `*...*` chép theo `cum` của bảng.
- Giọng cho dải sau: chép file lồng tiếng thành `giong_ghep/ca_bai.mp3`; viết `giong_ghep/giong.json` từ `b1/bang_duyet_thoai.json` (mỗi câu: `loi`, `dai` = t1 − t0). **Chưa có lệnh tách từng câu `cNN.mp3`**: người dùng đưa sẵn thì trỏ khoá `giong` của `tap.json` (tính từ gốc kho); không có thì ghi nợ `thieu_giong`, báo **trước thử vai (4.2)**.

## 4. Máy soát và đọc mù: chỉ báo
- `python -I -X utf8 -B tools/phim/soat_loi.py --tap <tập> --chi-bao`. Thoát 0, trừ: 2 thiếu `truyen.json`; 1 khi dòng `lời giữ y nguyên b1/bang_duyet_thoai.json` ra LỆCH BẢNG, nghĩa là lời bị chép sai: sửa file lời và `truyen.json` cho đúng bảng, không sửa bảng.
- Các LỖI khác (câu dài, từ nối, mốc lật…) chỉ ghi vào báo cáo và Duyệt 2, **không sửa lời**. Dòng CHƯA ĐO giữ nguyên chữ CHƯA ĐO.
- Đọc mù: 1 agent `cham-kich-ban` (Sonnet) theo `quy_trinh_hop_nhat/thi_cot/phieu/5_doc_mu_cong_cam_xuc.md`: **lượt 0** chỉ câu 1–3, lượt 1 chỉ lời tới trước câu lật, lượt 2 cả bài. Chỉ để báo, không có vòng sửa. Người giao đếm lại 8 dòng CỔNG trên phiếu gốc. **Lượt 0 và cổng 8 Viral chỉ báo, không chặn.**
- **Tên người kể:** file lồng tiếng có người kể tên khác Gà thì **báo ở Duyệt 2, không sửa** (tiếng đứng trên chữ).
- **Sau niêm phong** (đọc mù cần `truyen.json`, có sau bước nhập): báo người dùng "điểm viral đầu vào" (`L0` trung vị, "có thật", câu cười nhịp 2, trạng thái cổng 8) trong tin Duyệt 2 để người dùng quyết có làm tiếp không.

## 5. Nghe thử, Duyệt 2, hồ sơ vai, cảm xúc, Duyệt 3
- Nghe thử dùng chính file lồng tiếng; bảng sub có giờ lập từ `b1/sub.json`.
- Duyệt 2 gửi **một tin**: bảng sub có giờ + file giọng, chỗ đã sửa sub (`sua_sub.md`), kết quả máy soát, phiếu đọc mù (có `L0` và cổng 8), cảnh báo tên người kể ≠ Gà nếu có. `che_do` = `tu_dong` thì tự duyệt, ghi lý do vào `<tập>/nhat_ky_test.md`.
- Duyệt 2 xong khoá lời: ghi `<tập>/b1/khoa_loi.md` gồm sha256 của file lời (dạng ``sha256: `<64 hex>` ``), ngày, ai duyệt, dòng `Duyệt 2: đạt`; phim-tu-dong chỉ bỏ qua dải 1 khi file này có và sha256 khớp.
- Hồ sơ vai (1.2): viết `<tập>/nguon/ho_so.txt` theo khuôn chung `quy_trinh_v42/skill/mau/mau_ho_so.txt` (vai TOI tên Gà, cột `da=`, `trang_phuc=`, `mu=`). Vai người kể: ô `ten` hồ sơ ghi "Gà" dù giọng gọi tên khác (cảnh báo tên lệch chỉ nằm ở Duyệt 2), rồi `python -I -X utf8 -B tools/phim/ho_so.py --tap <tập>`; thoát 1 thì sửa, chạy lại. Mặt: `python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --tim "<ý>"`.
- Đường cảm xúc (1.3, sau hồ sơ): chép khuôn `quy_trinh_v42/skill/mau/mau_cam_xuc.txt` → `<tập>/nguon/cam_xuc.txt`, viết mọi vai × câu có mặt, rồi `python -I -X utf8 -B tools/phim/cam_xuc.py --tap <tập>`; thoát 1 thì sửa mặt, không sửa lời.
- **Duyệt 3 (cổng chặn trước `chia_shot` (bảng 2) / dải 2 (bảng 1), như skill tự sinh):** `python -I -X utf8 -B tools/tap_phim/duyet_3.py --tap <tập>` → `b1/duyet_3.md` (hồ sơ vai, chữ đỏ, đường cảm xúc, nợ), gửi người dùng **một tin** (Tự động thì tự duyệt, ghi lý do). Đạt thì thêm dòng `Duyệt 3: đạt` vào `b1/khoa_loi.md`, rồi `... duyet_3.py --tap <tập> --kiem` phải thoát 0; thoát 1 = CHẶN, không sang dải 2.

## Khâu `am_tam` (1.4, bảng 2): cue tiếng theo lời, chưa cần asset
- Chỉ cho tập bảng 2 (`"so_do": 2` trong `tap.json`); tập cũ bảng 1 bỏ qua mục này (cue làm ở khâu `am_vfx` của dải 2 cũ). Làm SAU `cam_xuc` và Duyệt 3 nhưng TRƯỚC `chia_shot`: animatic cần cue để tính giờ.
- Việc: từ lời đã khoá, viết cue mức sơ (mỗi va chạm, bước chân, cửa, nước, nhạc đổi... một cue, có câu và giờ ước trong câu) vào `am_vfx/nguon_sfx.txt` (khuôn `quy_trinh_v42/skill/mau/mau_nguon_sfx.txt`), rồi chạy `python -I -X utf8 -B tools/phim/am_vfx.py --tap <tập>` để ra `am_vfx/sfx.json` mức cue. Chữ CHỈ Opus viết (LC-001). Chưa chọn asset, chưa làm VFX hạt: phần đó của `am_vfx` (dải 3, skill phim-dai-2-dong-tac-vat-tieng) làm sau khoá nhịp, giữ id và giờ cue.
- Đạt khi: mọi cue có `cau` và giờ nằm trong câu; mọi câu có va chạm trong lời đều có cue; `am_vfx.py` thoát 0. Hiện chưa có cửa `chay_khau.py am_tam` và chưa có máy soát riêng: ghi `am_tam` là "làm tay + am_vfx.py" trong báo cáo, và thiếu cue thì ghi nợ, không chặn `chia_shot`.
- Đo giờ: `python tools/buoc_timer.py <tập> start "am_tam" --khau am_tam`, `end` ở cuối. Đổ trang M2: `trang_m2.py --tap <tập> dien am_tam` (nếu khâu có thẻ).

## 6. Xong khi
- Có đủ: file lời, `<tập>/tap/nguon/truyen.json`, `nguon/ho_so.json`, `nguon/cam_xuc.txt`, `b1/sub.json`, `giong_ghep/giong.json`; `kiem_ban_giao` thoát 0; dòng "giữ y nguyên" ĐẠT; Duyệt 2 đã qua; `duyet_3.py --kiem` thoát 0.
- Báo: bảng ✅ ▶️ ⬜ ⏸️ theo bước, 1 dòng giờ + token, điểm viral đầu vào, chỗ sửa sub, các LỖI máy chỉ báo, CHƯA ĐO, nợ (`thieu_giong`…).
- Không đăng artifact, không commit dữ liệu tập khi chạy thử.

## Kiểu dịch: mp4 + sub tiếng nước ngoài, không giọng (người dùng chốt 05/12/2026)
Dùng khi chỉ có video mẫu + sub gốc (.srt, tiếng Anh…), không có file giọng. **Dịch sát + Việt hoá**: giữ cốt và thứ tự câu của sub, đổi tên/chi tiết sang Việt, người kể = Gà; lời **được sửa** khi cổng trượt. Mục 1–5 ở trên không áp dụng; đi theo các bước sau.
- **Phiếu**: nhánh **A** (để lời sửa được) + `b.video_mau` = mp4, `b.chu` = sub gốc .srt; `y_tuong` ghi "Dịch sát + Việt hoá từ <sub>"; `do_dai` = số giây video; `giong.nguon` = `vieneu` hoặc `elevenlabs` (giọng Việt lồng sau khoá lời). Không dùng `kich_ban_chu` (khoá giữ 100% chữ). Niêm phong như skill A mục 0.
- **Trang duyệt M1 (bắt buộc, như skill A mục "Trang duyệt M1")**: ngay sau phiếu chạy `python -I -X utf8 -B tools/tap_phim/trang_duyet_m1.py --tap <tập>` → `b1/duyet_m1.html`, đăng artifact một lần, ghi link vào khoá `trang_m1` của `tap.json`; sau mỗi bước D1–D5 trở đi và mỗi lần duyệt thì chạy lại, đổ lại CÙNG link. Người dùng xem và duyệt kịch bản trên trang này.
- **D1 Gốc**: `python -I -X utf8 -B tools/tap_phim/sub_dich.py --phim <tập> goc` → `b0/dau_vao/sub_goc.json` (câu, giờ srt, độ dài video).
- **D2 Mổ video, 10 khung mỗi shot**: `... sub_dich.py --phim <tập> mo` → `b0/mau/so_do.json`, `b0/mau/khung10/sNN.jpg` (mỗi ảnh = 10 khung một shot), khuôn `b0/mau/tham_khao.md`. 1 agent `general-purpose` (Sonnet) xem các tờ lưới, điền phiếu tham khảo (bối cảnh, cỡ + góc máy, chuyển động máy, nhân vật, đạo cụ, ánh sáng, VFX, ghi chú dựng Roblox) và chép tên riêng vào `b0/mau/ten_cam.txt`; trả bài trong câu trả lời, phiên này ghi file. Ảnh chỉ tham khảo (TR-019), không đưa vào tập, không gửi vào phiên cha.
- **D3 Dịch**: 1 agent `viet-kich-ban` (Opus), giao: `sub_goc.json` + phiếu tham khảo + `khung_ro_10_khoi.md` + `khung_xuong_ca_13.md` + **dòng cứng P13** (skill A mục 1) + `cam_37_luat_ro.md`. Ra: bảng xương 13 dòng ánh xạ từ cốt gốc (phiên này ghi `b1/bang_xuong.md`, soát 7 điều như skill A bước 5c), file lời Việt (khuôn skill A), `tap/nguon/truyen.json`, và `b1/doi_chieu_dich.txt` mỗi dòng `câu Việt|câu gốc đầu|câu gốc cuối` (bỏ câu gốc: `0|a|b|bỏ: lý do`).
- **D4 Kiểm dịch sát**: `... sub_dich.py --phim <tập> kiem`; thoát 1 thì trả đúng agent Opus sửa. Kiểm: mọi câu gốc được dịch hoặc ghi bỏ, giữ thứ tự, tỉ lệ câu 0,6–1,6, tên cấm không lọt, ước giờ đọc (chỉ báo).
- **Cổng duyệt theo chế độ (người dùng chốt 05/12/2026: Bán tự động dừng 3 cổng)**: kiểu dịch có 3 cổng **Duyệt dịch** (sau 5c, trước đọc mù) · **Duyệt 2** (sau đọc mù + nghe thử) · **Duyệt 3** (hồ sơ vai). `che_do` = `tu_dong`: phiên tự duyệt cả 3, ghi lý do vào `<tập>/nhat_ky_test.md`. `ban` hoặc `thu_cong`: dừng ở từng cổng, đổ lại trang M1 rồi hỏi người dùng **một câu AskUserQuestion có nút** (Đạt / Chưa ưng + ghi chỗ sửa), kèm link trang M1 và tên thẻ cần xem; không hỏi trống.
- **D4b Duyệt dịch**: 5c đạt và D4 0 LỖI thì `... sub_dich.py --phim <tập> duyet` → `b1/duyet_dich.md` (số liệu, câu bỏ, Việt hoá, 7 điều xương, việc cần xem), đổ lại trang M1 (thẻ Duyệt dịch, So Anh ↔ Việt, Việt hoá, Video mẫu). Duyệt xong ghi `... sub_dich.py --phim <tập> dat --ai "<người dùng|tự duyệt>" --ly-do "<…>"` (chưa ưng thì thêm `--chua "<chỗ sửa>"`, trả Opus sửa D3, chạy lại D4, 5c, `duyet`). Chưa có dòng `Duyệt dịch: đạt` thì không sang đọc mù.
- **D5 trở đi = skill A**: máy soát lời (bước 7, chặn), đọc mù 3 Sonnet + 9 cổng (bước 8, sửa ≤ 2 vòng), Nghe thử + Duyệt 2 + khoá lời (bước 9–10), hồ sơ vai + hội đồng hồ sơ (bước 11, 11b) + Duyệt 3 (mục "5b. Duyệt 3"). Đọc và làm theo `phim-kich-ban-tu-sinh` các mục đó, không chép luật vào đây.
- Test: `tools/tap_phim/test_sub_dich.py` (có test `duyet`/`dat`); trang M1 kiểu dịch nằm trong cùng file (`test_trang_m1_kieu_dich`); trang M1 chung: `tools/tap_phim/test_trang_duyet_m1.py`.

## Trang tập
- Giống hệt mục "Trang tập" của skill `phim-kich-ban-tu-sinh` (`.claude/skills/phim-kich-ban-tu-sinh/SKILL.md`): khuôn M2 bản 40, `tools/phim/trang_m2.py --tap <tập> dien <mã khâu>`, `kiem` ĐẠT, publish cùng link trong `tap_m2.json`.
