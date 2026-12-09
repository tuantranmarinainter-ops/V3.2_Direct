---
name: phim-kich-ban-tu-sinh
description: Chạy dải 1 (khâu 1.1–1.3, và 1.4 `am_tam` ở bảng 2) cho tập phim V4.2 nhánh A - từ một đồ vật hoặc ý tưởng tới lời đã khoá, truyen.json, hồ sơ vai; gồm thi cốt hai vòng, dựng xương, viết cả bài, máy soát lời, đọc mù, Nghe thử, Duyệt 1 và Duyệt 2. Dùng khi phim-tu-dong gọi dải 1 với phiếu nhanh A, hoặc người dùng nói "viết kịch bản từ <đồ vật>", "tự sinh kịch bản", "làm lời từ ý tưởng" cho một thư mục tập.
---

# Dải 1, kiểu tự sinh: đồ vật hoặc ý tưởng → lời khoá → hồ sơ vai

Phiên bản: 1.2 (07/12/2026) · cài/kiểm: `python -I -X utf8 -B tools/skills_phim/cai_skill.py --kiem`

Skill chỉ nói bước nào, lệnh nào, lúc nào. Luật ở `quy_trinh_hop_nhat/KICH_BAN.md` (mục 1–6, Duyệt 1, Duyệt 2) và phiếu `quy_trinh_hop_nhat/thi_cot/phieu/`; đọc mục của bước trước khi làm, không chép vào đây. Tiếng Việt toàn bộ. Mọi lệnh chạy từ gốc kho.

## 0. Nhận tập
- `<tập>` = thư mục có `tap.json`. **Chạy thử**: `python -I -X utf8 -B tools/phim/chep_tap_thu.py <tập>`, rồi làm mọi bước trên bản chép `logs/thu_skill/<tên>_thu` mà lệnh in ra. Không niêm phong bản chép.
- Phiếu `<tập>/b0/phieu_dau_vao.json` phải có khoá `niem_phong` và `nhanh` = A. Chưa niêm phong: DỪNG, báo lệnh `python -I -X utf8 tools/tap_phim/phieu_dau_vao.py --phim <tập> tao`, `dat`, `kiem`, `niem_phong`. Không hỏi chế độ trong chat.
  - Phiếu đã trả lời sẵn độ dài, kiểu mở, tốc độ giọng, nên Duyệt 1 **không hỏi lại ô phiếu**, chỉ duyệt đề và cốt. (KB-018 cho niêm phong sau Duyệt 1: lệch với cách này, ghi nợ để người dùng quyết, không sửa md.)
- Đầu vào trên phiếu: `y_tuong` (hoặc file `kich_ban_chu`, hoặc `may_chon_luat`), `do_dai`, `kieu_mo`, `toc_do_giong`, `giong.nguon`. `do_dai` dưới 60 giây: máy soát luôn báo LỖI độ dài, DỪNG báo người dùng trước khi thi cốt.
- Chế độ `che_do`: `tu_dong` thì Duyệt 1 và Duyệt 2 **tự duyệt** (ghi lý do vào `<tập>/nhat_ky_test.md`, không hỏi), nhưng không tự chọn cốt ĐỔI LÕI. `thu_cong` hoặc `ban`: mỗi lần duyệt gửi người dùng **một tin**, chờ trả lời.
- Điều phối: đầu dải `python -I -X utf8 tools/tap_phim/dieu_phoi.py --phim <tập> tiep`; JSON trả `HOI` hoặc `CHO_HAN_MUC` thì DỪNG. Cuối dải báo kết quả: `... dieu_phoi.py --phim <tập> bao --luot <lượt mà tiep trả> --ban <file lời>`, rồi `tiep` lại.
- Đo giờ: `python tools/buoc_timer.py <tập> start "kich_ban" --khau kich_ban` ở đầu, `end` ở cuối; tương tự `ho_so`, `cam_xuc`, `am_tam` (tên khâu, mã bảng 2: 1.1–1.4).
- **Trang duyệt M1 (chốt 04/12/2026, y chang M1 + thẻ Duyệt 3 = 11 thẻ):** ngay sau khi nhận tập chạy `python -I -X utf8 -B tools/tap_phim/trang_duyet_m1.py --tap <tập>` → `<tập>/b1/duyet_m1.html` đủ 11 thẻ, còn rỗng (Nghe thử · Duyệt 2 · Duyệt 3 · Lời · So lời cũ · Bảng xương · Đọc mù · Trạng thái · Máy soát · Sơ đồ khối · Sơ đồ hệ thống). Chạy thật: đăng artifact một lần, ghi link vào khoá `trang_m1` của `tap.json`; **mỗi bước 1–11 hay mỗi lần duyệt xong thì chạy lại lệnh, đổ lại CÙNG link**. Thẻ Sơ đồ khối là **sơ đồ dải 1 đánh số 0–11 (số bước của trang M1, khác mã khâu 1.1–1.3) + Duyệt 1, 2, 3**, xếp chữ Z (hàng ngang, trái sang phải, trên xuống), mỗi ô ghi ai làm, ra file gì, nhánh quay lại, tô theo trạng thái (✅ ⏳ ⬜); chỉ vẽ luồng đang dùng, không vẽ khối đã bỏ. Thẻ Trạng thái liệt kê cùng các bước. Trạng thái dò theo file, nên đặt tên đúng: `b1/thi_cot/de.md`, `vong1_6_cot.md`, `chon_2.md`, `b1/duyet_1.md`, `vong2_*.md`, `cham_xy.md`. Câu chờ người dùng ghi `b1/cho_duyet.md` (hiện đầu thẻ Trạng thái). Test: `tools/tap_phim/test_trang_duyet_m1.py`.

## 1. Thi cốt và viết (agent gọn, dán phiếu vào lời giao, không cho đọc cả kho luật)
- **Khung Rô (chốt 04/12/2026):** mọi bước viết và chấm theo `quy_trinh_hop_nhat/thi_cot/phieu/khung_ro_10_khoi.md` — tai hoạ từ ngoài (không người thân thành kẻ ác), tật bị chê thành vũ khí, trả bằng hình, phản diện trả giá, câu đảo; không giấu bí mật, không hiểu lầm. Dán file này kèm phiếu vào **mọi** lời giao vòng 1, 2, bước 5b, 6. Bản khuôn cũ có câu lật: các file `*_khuon_lat.md`.
- **Khung xương cá 13 (chốt 04/12/2026):** dán thêm `quy_trinh_hop_nhat/thi_cot/phieu/khung_xuong_ca_13.md` vào lời giao vòng 1, 2, bước 4, 5b, 6. Khung Rô giữ câu tự kiểm; thứ tự, ngân sách câu và dây gài–trả theo 13 xương. Cơ chế cứu là một trong 6 (ô `Cơ chế:`), không bắt buộc là cái tật. Nhịp 1–11 chỉ là nhãn thời gian cho máy; nghĩa nhịp theo bảng ánh xạ mục 7 của phiếu (KB-087, KB-090, KB-219 chỉ cho khuôn lật).
Agent chỉ có quyền đọc và trả bài trong câu trả lời; **phiên này ghi file**. Lưu mọi bài, phiếu chấm vào `<tập>/b1/thi_cot/`, kể cả bảng X/Y ↔ agent (`vong2_bang.md`) để bước 6 giao đúng người.
| Bước | Ai làm | Giao gì | Ra |
|---|---|---|---|
| 1 Nhận đề | phiên này | KICH_BAN.md mục 1: phiếu KHOÁ/MỞ, so đề với phim nhà; câu hỏi gom vào Duyệt 1. Ô KHOÁ ghi sẵn "người kể = Gà". **Đề là đồ vật (P5):** phiên này viết **3 câu "Ở thị trấn này…"** biến đồ vật thành vật mang luật của cả thị trấn (không phải đồ trong nhà), ghi vào `de.md` để dán vào lời giao vòng 1 | `b1/thi_cot/de.md` |
| 2 Vòng 1 | 1 agent `viet-kich-ban` (Opus) | `quy_trinh_hop_nhat/thi_cot/phieu/1_viet_6_cot.md` + đề + 3 câu "Ở thị trấn này…" (nếu có) + **dòng cứng P13** + `quy_trinh_hop_nhat/thi_cot/phieu/cam_37_luat_ro.md` (danh sách CẤM) | 6 cốt, mỗi cốt 5 dòng + `Cơ chế:`, `Tật:`, `Phản diện nói:`, `Câu đảo:`, `Chuỗi lời giải:`, `Hệ phụ:`, `Luật hiện bằng:`; cốt trống `Luật hiện bằng:` hoặc hệ phụ > 1 thì không qua |
| 3 Chọn 2 | 1 agent `cham-kich-ban` (Sonnet 1) | `quy_trinh_hop_nhat/thi_cot/phieu/2_chon_2_cot.md` (thang /130, có GÃY) + `cam_37_luat_ro.md` + 6 cốt giấu tên | 2 cốt; cốt có luật lạ tự giải lớp 2 bị GÃY (TR-111) |
| Duyệt 1 | người dùng, hoặc tự duyệt | nội dung tin theo mục Duyệt 1 của KICH_BAN.md; chưa ưng thì về bước 2 | cốt được đi tiếp |
| 4 Vòng 2 | 2 agent `viet-kich-ban` song song, mỗi agent một cốt | `quy_trinh_hop_nhat/thi_cot/phieu/3_cot_10_dong_cao_trao.md` (cốt 13 dòng theo xương) + **dòng cứng P13** + `cam_37_luat_ro.md` | cốt + cao trào, nối bằng VÌ VẬY / NHƯNG |
| 5 Chấm X, Y | 1 agent `cham-kich-ban` (Sonnet 2) | `quy_trinh_hop_nhat/thi_cot/phieu/4_cham_chon_1.md` (/80), hai bài bốc ngẫu nhiên X, Y | 1 bài thắng |
| 5b Dựng xương | đúng agent Opus thắng | `khung_xuong_ca_13.md` + cốt thắng + KICH_BAN.md mục 3.1–3.3 (luật, vai, sổ gài); **không dùng nghĩa nhịp ở 3.4**, số nhịp theo bảng ánh xạ | bảng xương 13 dòng + các dòng dưới bảng (mục 6 của phiếu); phiên này ghi `b1/bang_xuong.md` và `b1/kinh_thanh.md` |
| 5c Soát bảng xương | phiên này (không agent) | 7 điều ở mục 6 `khung_xuong_ca_13.md`; trượt điều nào thì trả đúng agent Opus thắng sửa, tối đa 2 lần, rồi **DỪNG** báo người dùng. Đây là cổng chặn | ghi kết quả 7 điều vào cuối `b1/bang_xuong.md` |
| 6 Viết cả bài | đúng agent Opus thắng | `b1/bang_xuong.md`; viết theo thứ tự xương 08–11 (giữ đoạn cao trào vòng 2) → 02–05 → 01 → 06–07 → 12–13 (KICH_BAN.md mục 4); mỗi câu Mở phải là đầu một dây | phiên này ghi file lời + truyen.json |

- **Dòng cứng P13** (dán nguyên vào lời giao vòng 1, vòng 2 và bước 5b, 6): "Người kể tên Gà, xưng tôi, 11–12 tuổi; cấm mọi tên khác. Câu 1 là luật lạ của cả thị trấn/thế giới." Máy chặn tên người kể ≠ Gà (`soat_loi.py`, M1); không bắt câu "Tôi tên là".
- File lời: dòng `số|nhịp|cảm xúc|ai|lời` và dòng `G|chi tiết|câu gài|chữ gài|câu trả|chữ trả`, khuôn mẫu `quy_trinh_hop_nhat/thu_vai/cai_loa_d16/nguon_chup/BAI_LOA_DAI.txt`. Nhánh A thêm 13 dòng `X|số xương|câu đầu|câu cuối` (xương hai khúc thì hai dòng; bỏ thì `X|10|0|0`). Ghi đường dẫn vào khoá `loi` của `tap.json` (bỏ trống thì `nguon/loi.txt`).
- `<tập>/tap/nguon/truyen.json` (đúng chỗ tool đọc): khuôn `quy_trinh_v42/skill/mau/mau_truyen.json`, `quy_trinh_v42/skill/mau/CU_PHAP.md` (chỉ theo KHUÔN, cấm lấy cốt, tên, câu). `cau` = `[số, nhịp, cảm xúc, lời]`; câu lật = câu đầu nhịp 8. `truyen.json` phải có `vat_luat`, `dao_cu`, `canh`; nhánh A thêm khoá `xuong` = `{"01": [[1,1]], "02": [[2,6]], "08": [[28,31],[34,35]], …}` (nguồn máy đọc cho kiểm X1–X10, chỉ báo), bỏ xương ghi `"bo_10": "<lý do>"`, và `nghia_moi` của mỗi dây gài dạng "X thành Y"; `soat_loi.py` đã gọi luôn `tools/phim/soat_de_dung.py` (luật dễ dựng DD-1…DD-10, chặn cứng).

## 2. Máy soát lời (bước 7)
- `python -I -X utf8 -B tools/phim/soat_loi.py --tap <tập>`. Đọc **dòng cuối** `soát lời: … — ĐẠT|CHƯA ĐẠT|TRƯỢT`. Thoát 0 sạch · 1 còn LỖI · 3 chỉ còn CHƯA ĐO · 2 thiếu hoặc hỏng truyen.json.
- Còn LỖI: giao lại **đúng agent Opus đã viết** sửa đúng câu bị nêu, sửa dây chuyền mọi câu nhắc chi tiết đó, rồi chạy lại máy. Cùng một lỗi tối đa 3 lần; vẫn còn thì **DỪNG**, báo người dùng lỗi, 3 cách đã thử và đề xuất. Không sang Duyệt 2 khi máy chưa sạch.
- Thoát 3: giữ nguyên chữ CHƯA ĐO trong báo cáo, đi tiếp. Không hạ ngưỡng.

## 3. Đọc mù và các cổng chặn (bước 8)
- Mỗi vòng **3 agent Sonnet mới chạy song song** (không phải người viết, không xem xương, không xem phiếu của nhau), theo `quy_trinh_hop_nhat/thi_cot/phieu/5_doc_mu_cong_cam_xuc.md` và khuôn `logs/hoi_dong_luat_de/hieu_chuan/_khuon_ket_qua.md`:
  - **lượt 0**: chỉ đưa câu 1–3; người đọc ghi `L0: <điểm> | có thật: CÓ/KHÔNG`;
  - lượt 1: chỉ đưa lời tới hết nhịp 7 (ngay trước câu lật); người đọc ghi `L1a`, `L1b`, `Hướng`, `Cười`, `Kể` rồi mới được mở cả bài;
  - lượt 1b (nhánh A có dòng `X|08|…`): đưa thêm các câu xương 08, người đọc ghi `L1c`;
  - lượt 2: cả bài, ghi đủ khối theo khuôn.
- Gộp: `python -I -X utf8 -B tools/phim/gop_doc_mu.py <phiếu1> <phiếu2> <phiếu3> --json <tập>/b1/doc_mu_gop.json`. Cổng 1 = trung vị % đoán đúng lớp 2 (vì sao / ai trả giá) < 60% và ≥ 2 câu đổi nghĩa; ĐỨT, VÔ LÝ, TRÙNG HỢP GỠ NÚT chỉ tính khi ≥ 2/3 người cùng nêu; cổng 4 chỉ báo. Phiếu nhánh A có thêm lượt 1b (đọc xương 08) và dòng `XUONG:`; script in thêm dòng `CỔNG X (chỉ báo)` theo 13 xương, chưa chặn tới khi hiệu chuẩn. Báo theo 9 dòng CỔNG của script (cổng 8 Viral chặn: L0 trung vị ≥7, "có thật" = KHÔNG, ≥1 câu cười nhịp 2; cổng 8 đạt thì cổng 2 chỉ báo; **cổng 9 Khung Rô** chặn khi phiếu có dòng `KHUNG:`, lúc đó cổng 1 hạ chỉ báo; cổng 3, 6 vẫn chặn), không theo kết luận riêng của từng người đọc.
- Trượt: gộp mọi lỗi được ≥ 2/3 người nêu vào **một lần sửa**, chỉ sửa câu bị nêu; lỗi thuộc cấu trúc (thiếu xương, xương sai chỗ, cao trào không thấy được, thêm luật mới) thì **sửa `b1/bang_xuong.md` trước**, viết lại các xương liên quan, không vá từng câu; tối đa 2 vòng, mỗi vòng **3 người đọc mới**; chạy lại máy soát sau mỗi lần sửa.
- Sau 2 vòng vẫn trượt một cổng nằm trong dòng CỔNG chặn của `tools/phim/gop_doc_mu.py` (hằng `CHAN`, hiện cổng 1, 2, 3, 5, 6, 7 và 8 khi có điểm Viral; cổng 2 chỉ báo khi cổng 8 đạt; đọc file để lấy đúng danh sách, kể cả cổng 3 và cổng 5): **DỪNG**, báo người dùng kèm con số, không sang Duyệt 2. Bộ lọc chặn người đọc: ghi CHƯA ĐỌC MÙ, người viết không tự chấm thay.

## 4. Nghe thử, Duyệt 2, khoá lời (bước 9–10)
- Nghe thử = thẻ Nghe thử của trang M1 (gói sẵn giọng; chưa có giọng thì giờ ước theo tốc độ). Lồng tiếng xong gửi mp3 cả bài + trang.
- Giọng theo phiếu `giong.nguon`:
  - `elevenlabs`: có `b1/bang_duyet_thoai.json` thì `python -I -X utf8 tools/elevenlabs_sub.py thu <tập>/b1/bang_duyet_thoai.json` (không gọi mạng, đếm ký tự). Chỉ chạy `doc` khi phiếu có `giong.duyet` = true và `giong.tran_ky_tu` > 0; phiếu chỉ cho 1 lượt `doc`, nên đọc **sau khi khoá lời**. Chưa có bảng hay chưa được phép: ghi CHƯA CÓ GIỌNG.
  - `mp3`: giọng ghép ở `giong_ghep/` (giong.json + cNN.mp3) hoặc khoá `giong` của `tap.json` (tính từ gốc kho).
- Duyệt 2: **một tin**, nội dung theo mục Duyệt 2 của KICH_BAN.md (không khoá câu người dùng chưa thấy). Soạn bằng `python -I -X utf8 -B tools/tap_phim/trinh_duyet_2.py --tap <tập> --so <file lời bản trước>` → `b1/duyet_2.md` (thẻ Duyệt 2), rồi đổ lại trang M1. Tự động thì tự duyệt, ghi lý do.
- Duyệt xong khoá lời: ghi `<tập>/b1/khoa_loi.md` gồm sha256 của file lời (khoá `loi`, bỏ trống thì `nguon/loi.txt`), ngày, ai duyệt (người dùng hay tự duyệt), dòng `Duyệt 2: đạt` (thẻ Trạng thái đánh ✅). Phim-tu-dong chỉ bỏ qua dải 1 khi file này có và sha256 khớp. Sau khoá không tự sửa lời; câu khó ra hình thì đổi hình trước.

## 5. Vai, mặt, chữ đỏ (bước 11; khâu 1.2, 1.3)
- Hồ sơ: viết `<tập>/nguon/ho_so.txt` theo khuôn chung `quy_trinh_v42/skill/mau/mau_ho_so.txt` (vai TOI tên Gà, có cột `da=`, `trang_phuc=`, `mu=`; không chép khuôn dữ liệu Cái loa), rồi `python -I -X utf8 -B tools/phim/ho_so.py --tap <tập>`; thoát 1 = còn LỖI, sửa rồi chạy lại. Ra `nguon/ho_so.json`.
- **Hội đồng kiểm hồ sơ (bước 11b, chốt 05/12/2026):** `ho_so.py` 0 LỖI rồi mới chạy. **3 agent `cham-kich-ban` song song, độc lập: 2 Opus + 1 Sonnet**, mỗi agent chỉ đọc phiếu `quy_trinh_hop_nhat/thi_cot/phieu/6_kiem_ho_so_vai.md`, lời đã khoá, `nguon/ho_so.txt`, `tools/mat_dong/tfe_chung/bang_mat_ngan.md`; không xem bài của nhau. Phiên này lưu 3 bài vào `<tập>/b1/hoi_dong_ho_so/{opus1,opus2,sonnet}.md`, rồi `python -I -X utf8 -B tools/phim/gop_hoi_dong_ho_so.py <3 bài> --json <tập>/b1/hoi_dong_ho_so.json`.
  - Nhóm (vai, ô) **≥2/3 người nêu**: phiên này tự sửa `ho_so.txt` theo đề xuất (không sửa lời đã khoá), chạy lại `ho_so.py` tới 0 LỖI, ghi `sua_xong` trong `b1/hoi_dong_ho_so/da_sua.md` (nhóm nào, sửa gì).
  - Nhóm **1 người nêu**: chỉ báo, hiện ở thẻ Hồ sơ vai của trang M1 để người dùng chọn trong Duyệt 3.
  - Một vòng; sau sửa không chạy lại hội đồng (tránh vòng lặp). Thoát 2 (thiếu phiếu, thiếu dòng KET): giao lại đúng agent đó một lần.
- Mặt (bộ 105 mã): `python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --tim "<ý>"`. Chữ đỏ đánh `*...*` trong `cau` của `truyen.json`, làm sau khi khoá lời.
- **Đường cảm xúc (khâu 1.3, sau hồ sơ 1.2):** chép khuôn `quy_trinh_v42/skill/mau/mau_cam_xuc.txt` → `<tập>/nguon/cam_xuc.txt`, viết mọi vai × mọi câu vai có mặt (ô `xuat_hien` của hồ sơ), rồi `python -I -X utf8 -B tools/phim/cam_xuc.py --tap <tập>`; thoát 1 thì sửa, chạy lại. Cột cảm xúc của `cau` chỉ là nhãn nhịp (máy soát đo chênh). Dải 2 chỉ kiểm có file này, thiếu thì DỪNG.

## 5b. Duyệt 3: cổng chặn cuối trước tiền kỳ hình / dải 2 (chốt 04/12/2026)
- Sau bước 11: `python -I -X utf8 -B tools/tap_phim/duyet_3.py --tap <tập>` → `b1/duyet_3.md` (thẻ Duyệt 3: hồ sơ vai, chữ đỏ, đường cảm xúc, nợ), đổ lại trang M1, gửi người dùng **một tin**. Tự động thì tự duyệt, ghi lý do.
- Đạt thì thêm dòng `Duyệt 3: đạt` vào `b1/khoa_loi.md`. Kiểm: `python -I -X utf8 -B tools/tap_phim/duyet_3.py --tap <tập> --kiem`; thoát 1 = **CHẶN**, không sang `chia_shot` (bảng 2) hay dải 2 (bảng 1) (lời đổi sau khoá, thiếu Duyệt 2/3, hồ sơ vai cũ hơn lời).

## Khâu `am_tam` (1.4, bảng 2): cue tiếng theo lời, chưa cần asset
- Chỉ cho tập bảng 2 (`"so_do": 2` trong `tap.json`); tập cũ bảng 1 bỏ qua mục này (cue làm ở khâu `am_vfx` của dải 2 cũ). Làm SAU `cam_xuc` và Duyệt 3 nhưng TRƯỚC `chia_shot`: animatic cần cue để tính giờ.
- Việc: từ lời đã khoá, viết cue mức sơ (mỗi va chạm, bước chân, cửa, nước, nhạc đổi... một cue, có câu và giờ ước trong câu) vào `am_vfx/nguon_sfx.txt` (khuôn `quy_trinh_v42/skill/mau/mau_nguon_sfx.txt`), rồi chạy `python -I -X utf8 -B tools/phim/am_vfx.py --tap <tập>` để ra `am_vfx/sfx.json` mức cue. Chữ CHỈ Opus viết (LC-001). Chưa chọn asset, chưa làm VFX hạt: phần đó của `am_vfx` (dải 3, skill phim-dai-2-dong-tac-vat-tieng) làm sau khoá nhịp, giữ id và giờ cue.
- Đạt khi: mọi cue có `cau` và giờ nằm trong câu; mọi câu có va chạm trong lời đều có cue; `am_vfx.py` thoát 0. Hiện chưa có cửa `chay_khau.py am_tam` và chưa có máy soát riêng: ghi `am_tam` là "làm tay + am_vfx.py" trong báo cáo, và thiếu cue thì ghi nợ, không chặn `chia_shot`.
- Đo giờ: `python tools/buoc_timer.py <tập> start "am_tam" --khau am_tam`, `end` ở cuối. Đổ trang M2: `trang_m2.py --tap <tập> dien am_tam` (nếu khâu có thẻ).

## 6. Xong khi
- Có đủ: `b1/bang_xuong.md` (5c đạt), file lời, `<tập>/tap/nguon/truyen.json`, `nguon/ho_so.json`, `nguon/cam_xuc.txt` (cam_xuc.py thoát 0); máy soát thoát 0 hoặc 3; phiếu đọc mù có cổng 9 điều; Duyệt 2 đã qua; `duyet_3.py --kiem` thoát 0.
- Báo: bảng ✅ ▶️ ⬜ ⏸️ theo bước 1–11, 1 dòng giờ + token, các dòng CHƯA ĐO, nợ.
- Không đăng artifact, không commit dữ liệu tập khi chạy thử.

## Trang tập (khuôn M2 bản 40, người dùng chốt 04/12/2026)
- **Trang tập = M2 bản 40 rỗng, luôn có 3D Gà R6, chạy tới khâu nào điền khâu đó, không tự chế giao diện.** Khuôn gốc `tools/phim/khuon_m2/` (`ban40/` + `khung.json`). Xong khâu: `python -I -X utf8 -B tools/phim/trang_m2.py --tap <tập> dien <mã khâu>`, `... kiem` phải ĐẠT, rồi publish `<tập>/ket_qua.html` vào CÙNG link trong `tap_m2.json`, kèm mọi file `kiem` in ở dòng "Publish kèm file" (vd `d/gn_nv.js`). Không viết HTML trang tay, không làm trang duyệt riêng theo khâu.
