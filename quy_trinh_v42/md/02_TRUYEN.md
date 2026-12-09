# 02 · TRUYỆN: ý tưởng, kinh thánh luật (1A), dàn nhân vật và đường cảm xúc (1B), gài–trả

Làm file này trước `md/03_LOI.md`. Thứ tự: phiếu → kho năng lực diễn (0b, ở `md/06_VFX_SFX_BOC_TACH.md`) → ba phương án từ đồ vật → chọn 1 → 1A → 1B → gài–trả → sang lời 1C.
Trong bộ này "người dùng" là người đặt phim; "tôi" trong lời phim là người kể. "Thư mục chạy" = thư mục của tập. H5, H9, H12, H14, H15 là các hàng của bảng hằng số H (thắng mọi chỗ khác). Tên khâu: A = ý tưởng, K2 = viết, K3 = kiểm máy kịch bản, K4 = giọng và sub, K5 = khối xám và chỗ đứng, K8 = diễn viên và thử vai, K9 = layout, shot, dope; từ K10 trở đi là kiểm, dựng, quay, hậu kỳ (ngoài phạm vi).

## 1. Vào việc: phiếu và điều phối

- [TR-001] Bộ file bàn giao luôn cùng một khuôn (H15), dù vào bằng ý tưởng (đồ vật, năng lực, câu luật) hay bằng kịch bản chữ có sẵn; K5 trở đi không cần biết lối vào. (nguồn: V4 B0_B1_kich_ban dòng 5)
- [TR-002] **Tạo phiếu** `python -I -X utf8 tools/tap_phim/phieu_dau_vao.py --phim <thư mục chạy> tao`, ngay sau khi tạo thư mục tập (`tools/tap_phim/tao_tap.py`); ra `b0/phieu_dau_vao.json`. Gửi người dùng **một tin** gồm: chọn lối vào, chọn chế độ (H14) và mọi ô của phiếu; điền bằng lệnh `dat`. (nguồn: V4 B0_B1_kich_ban dòng 6)
- [TR-003] Làm 0b (kho năng lực diễn) TRƯỚC khi niêm phong phiếu. Ô `dieu_kien.studio_khoi_do` của phiếu ghi "không dùng": bản này không mở Studio. (nguồn: V4 B0_B1_kich_ban dòng 7)
- [TR-004] **Kiểm phiếu** bằng lệnh `kiem`: báo THIẾU, LỆCH, RỦI RO, LỜI YẾU; ra `b0/phieu_dau_vao.md`. Ở Tự động, thứ gì còn thiếu là LỖI ngay trên phiếu, vì sau đó không được hỏi nữa. (nguồn: V4 B0_B1_kich_ban dòng 8)
- [TR-005] **Niêm phong** bằng lệnh `niem_phong` (chỉ khi 0 LỖI), rồi **điều phối** `python -I -X utf8 tools/tap_phim/dieu_phoi.py --phim <thư mục chạy> tiep` trước và sau MỌI việc của mọi khâu. Đang làm dở một lượt thì xem lại bằng `xem`; hỏi `tiep` lại dưới 10 phút không trừ lượt nối. Máy ra việc kế, lượt, câu hỏi; báo kết quả bằng `bao`. (nguồn: V4 B0_B1_kich_ban dòng 9)
- [TR-006] **VÀO** của khâu A: phiếu `b0/phieu_dau_vao.json` (ý tưởng, hoặc file kịch bản chữ có sẵn; độ dài, kiểu mở, tốc độ giọng, nguồn giọng, trần ký tự); file giọng mp3 của người dùng (nếu có) để trong `b0/dau_vao/`. (nguồn: V4 B0_B1_kich_ban dòng 26)
- [TR-007] **RA** của khâu A: `b0/nang_luc_dien.md` (dòng đầu "Đã quét <tên nguồn> <giờ>" hoặc "chưa kiểm"), `b0/kho_dong_tac.json` và `b5/src/DongTac.luau` (tên động tác được phép dùng), `b0/dau_nhanh.json` (máy ghi lúc niêm phong) và, khi người dùng đưa giọng mp3, `b0/dau_vao/loi_mp3.json` (giờ từng từ, tạo bằng `chep_loi.py`). (nguồn: V4 B0_B1_kich_ban dòng 27)
- [TR-008] **ĐẠT** của khâu A khi: file năng lực diễn có dòng "Đã quét" hoặc "chưa kiểm", phiếu 0 LỖI đã niêm phong, và đã chốt một luật, một độ dài, tốc độ giọng. (Bỏ phần chụp khối đỏ 4x4x4 vì không mở Studio.) (nguồn: V4 B0_B1_kich_ban dòng 28)
- [TR-009] **DỪNG:** chờ người dùng chọn một luật, một độ dài và xác nhận tốc độ giọng (trạm và cách gom theo H14; ô nào đã điền trên phiếu thì không hỏi lại). (nguồn: V4 B0_B1_kich_ban dòng 29)
- [TR-010] **BÀN GIAO:** Bước 1 (K2) nhận luật đã chọn, độ dài, kiểu mở và kho năng lực diễn để viết 1A đến 1I. (nguồn: V4 B0_B1_kich_ban dòng 30)
- [TR-011] **Kho động tác** `python -I -X utf8 tools/tap_phim/kho_dong_tac.py --phim <thư mục chạy>`: cả hai lối vào; thêm động tác ở K8 thì chạy lại; ra `b0/kho_dong_tac.json`, `b5/src/DongTac.luau`. Nguồn chung: `tools/kho_kit/DongTac.luau`. (nguồn: V4 B0_B1_kich_ban dòng 32)
- [TR-012] **Gác hạn mức** `python -I -X utf8 tools/tap_phim/han_muc.py --con <% còn lại> --nguong 30` ở đầu mỗi khối (số lấy từ get_usage): mã thoát 0 làm được, 2 không mở bước nặng, 3 ghi bàn giao. (nguồn: V4 B0_B1_kich_ban dòng 33)
- [TR-013] **Đo giờ** `python tools/buoc_timer.py <thư mục chạy> start "A"` ở đầu mỗi bước, kết thúc bằng `end`; ra `timing.jsonl` trong thư mục chạy. (nguồn: V4 B0_B1_kich_ban dòng 34)
- [TR-014] **Nghe lại giọng mp3 lấy giờ từng từ**: khi người dùng đưa file giọng mp3, chạy `python -I -X utf8 tools/tap_phim/chep_loi.py` (mẫu của tập 28/11, gốc `tap_moi_2811`); ra `b0/dau_vao/loi_mp3.json` khuôn `{"tu":[{"w","t0","t1"}]}`. Mẫu gốc nằm cùng thư mục `b0/dau_vao/`, kiểm 0 từ thiếu giờ. (nguồn: V4 B0_B1_kich_ban dòng 36)
- [TR-015] **Hai lối vào:** (1) ý tưởng hoặc đồ vật → máy viết lời ở K2; (2) **kịch bản chữ có sẵn** (`kich_ban_chu`): giữ nguyên lời 100%, K2 không viết lại, máy chỉ tạo giọng ở K4; lỗi luật lời ở K3 thành cảnh báo. (nguồn: V4 B0_B1_kich_ban dòng 38)
- [TR-016] **Giọng ElevenLabs:** 1 lượt đọc + 1 lượt sửa câu lỗi, trong trần ký tự người dùng duyệt trên phiếu; máy đếm chặn trước khi gọi API. Chưa có khoá hay chưa duyệt trần thì phiếu báo trước khi chạy. (nguồn: V4 B0_B1_kich_ban dòng 40)
- [TR-017] Chế độ của lệnh từ đồ vật: `tu_dong` chạy một mạch, không hỏi, tự chọn phương án cao điểm nhất. `ban_tu_dong` dừng đúng 3 cổng: **G1** ý tưởng, luật, gài/trả, lời và nhịp; **G2** hồ sơ, phân vai, thử vai; **G3** dope, shotlist, mặt bằng, trục đo, phát thử. Duyệt gắn với băm nội dung: sửa nội dung của cổng nào thì chỉ cổng đó mất duyệt. (nguồn: Opus; Fable cùng nghĩa với C1–C3)
- [TR-018] Viết `truyen.json` trước, chạy máy kiểm lời, sạch rồi mới viết `canh.json` và `dien.txt`. Không tự viết toạ độ máy, giây, SVG, JSON b1–b6: máy sinh. Muốn đổi thì sửa `nguon/` rồi chạy lại. Lệnh: `python -I -X utf8 -B skill/chay.py --vat "<đồ vật>" --phim <thư mục tập> --che_do tu_dong`. Mã thoát: 0 xong · 1 kiểm còn lỗi · 2 chờ mô hình viết/sửa `nguon/` · 3 chờ người duyệt. Thoát 2 thì sửa đúng dòng máy báo, chạy lại; quá 4 lần cùng một lỗi thì dừng và báo. (nguồn: Opus)

## 2. Nhập kịch bản chữ có sẵn

- [TR-019] Quyền: **chữ > giọng > video mẫu**. Chữ người dùng đưa giữ 100%, không sửa một chữ, một dấu. Giọng không kéo giãn, không cắt, không đọc lại. Người dùng cho xem video mẫu thì chỉ được lấy: nhịp cắt, cỡ cảnh, kiểu máy, mật độ chữ, loại VFX/SFX. (nguồn: V4 B0_B1_kich_ban dòng 70)
- [TR-020] Suy ngược từ chữ có sẵn (B.4): luật thế giới, vai, bối cảnh, đạo cụ, twist, từ đỏ. Mỗi mục ghi **số câu làm bằng chứng**; không thêm thứ chữ không nói. Từ đỏ không có trong chữ, mục không có câu làm bằng chứng là LỖI. (nguồn: V4 B0_B1_kich_ban dòng 74)
- [TR-021] Gán KIỂU shot theo vai trò câu (mở, luật, gài, leo thang, đáy, twist, giải, kết), không theo giây của mẫu (B.5). **Câu twist nhắc lại khung của câu gài, câu kết nhắc lại khung câu mở.** (nguồn: V4 B0_B1_kich_ban dòng 75)
- [TR-022] Phiếu của lối chữ có sẵn (B.6) ghi: thiếu, lệch, rủi ro, lời yếu. **Lời yếu chỉ báo một lần, không sửa.** (nguồn: V4 B0_B1_kich_ban dòng 76)
- [TR-023] **Không chép:** không lấy nhân vật, hình, nhạc, tiếng, lời, tên của phim khác; không dựng lại y nguyên chuỗi shot. Tự soát trước khi nộp K2 và K9 (máy `kiem_khong_chep.py`, chạy kiểu `python -I -X utf8`, soát ảnh, đoạn tiếng, tên, chuỗi shot ở K10 và K17, ngoài phạm vi). (nguồn: V4 B0_B1_kich_ban dòng 77)
- [TR-024] Với kịch bản chữ sẵn: không viết lời, không duyệt lời; 1A và 1B suy từ chữ, 1C chép nguyên văn từ `b1/bang_duyet_thoai.json`, 1C+ chỉ chốt cụm sub và từ đỏ. Vẫn chia shot, diễn, VFX, SFX (1D–1I) đủ như khi tự viết. Có giờ thật từ đầu thì 1H và 1H2 gắn giờ thật ngay. Luật lời của bảng 1G thành cảnh báo. **Cách hỏi (mọi lối vào):** 1C+ không hỏi riêng; bảng thoại và sub chữ đỏ gửi **cùng bản đầy đủ** ở trạm K2 một lần (người dùng duyệt ý, thoại, sub, VFX, SFX trong một tin). Thủ công gom vào đợt 1; Tự động máy tự duyệt (H14). (nguồn: V4 B0_B1_kich_ban dòng 93)

## 3. Ba phương án từ đồ vật, thử "bỏ đồ vật", chọn một

- [TR-025] Từ đồ vật hoặc năng lực, viết **ít nhất 3 phương án**, mỗi phương án một câu, kèm điểm 0–10 và vì sao. Chọn phương án mà **luật tự sinh ra nguy hiểm và điểm yếu của vai chính tự thành lời giải**. (nguồn: Opus)
- [TR-026] Mỗi phương án phải cho kết quả **nhìn thấy được bằng hình**, cho nhân vật **một quyết định khó**, có **vật chứng ở đoạn kết**, và dựng được bằng sáu khối R6. (nguồn: Astra)
- [TR-027] **Thử bỏ đồ vật:** gạch hạt giống khỏi truyện rồi kể lại. Cách giải vẫn chạy như cũ thì viết lại cơ chế. Ghi ô `bo_do_vat` trong `truyen.json`: bỏ đồ vật ra thì truyện gãy ở câu số mấy, vì sao. Không nêu được câu gãy là KHÔNG ĐẠT. (nguồn: Astra)
- [TR-028] Insight là một nỗi lòng thật của trẻ con hoặc của cha mẹ, không phải bài học. Ghi bốn ô: `insight`, `noi_long`, `cho_lai` (người xem được bù lại gì), `mot_cau` (tóm cả phim một câu). (nguồn: Fable)
- [TR-029] Sáu nhóm insight hay dùng (nỗi lòng → điều được cho lại): sợ người thương biến mất hay mình bị quên → có một người không thôi tìm; mặc cảm vì vụng, nhát, nghèo → không cần đổi mình, chỉ cần đúng chỗ; thấy mình nhỏ, nói không ai nghe → đứa trẻ là người quyết định lúc nguy nhất; gia đình ít nói lời yêu → hành động cũ được hiểu ra, dù muộn; bị dán nhãn, bị số đông gạt → chính người từng chê phải nhìn lại; có thứ mất không lấy lại được → không trả lại tất cả, nhưng còn người ở bên. (nguồn: Script DNA v0.3)
- [TR-030] Ba dòng bắt buộc của tập: `de_doa` (điều gì bị đe doạ) · `dung_luot` (vì sao dừng lướt ở câu 1) · `xem_het` (vì sao xem đến hết). (nguồn: Opus)
- [TR-031] Tự hỏi khi viết: mỗi chi tiết gài có được trả với nghĩa mới chưa; **vì sao người ta không làm cách dễ hơn**; hành động (không phải lời giảng) có giải được bài toán không. (nguồn: Opus)
- [TR-032] Ghi tên tập, luật kích hoạt, ngoại lệ, cái giá. Viết điều người xem nhận ra được **qua hành vi**. Chốt: người kể, người thực sự nói, người nghe, người nền. Câu ở ranh giới nhịp phải kết thúc được khi đọc. (nguồn: Astra)
- [TR-033] Được mở bằng hành động, bỏ nhịp trì hoãn, đổi người kể hoặc kết bằng một tiếng động, miễn có lý do ghi ở `y_tuong.khung_dna`. Có thể dùng một phòng nếu vị trí và các góc đủ kể chuyện. Riêng luật mở của nhịp 1 và câu kết (nhịp 11) ở `md/03_LOI.md` vẫn thắng. (nguồn: Astra, Fable)
- [TR-034] Truyện phải MỚI: không lấy cốt, tên, luật thế giới, tình tiết hay câu của bài mẫu hoặc tập có sẵn; máy chặn trùng **≥ 6 từ liền** với 785 cue mẫu. Số đo ghi ĐO, số ước ghi ĐOÁN. Không ghi ĐẠT khi `skill/kiem.py` chưa thoát 0. Giờ câu là ĐOÁN cho tới khi có giọng thật. (nguồn: Opus, Fable)
- [TR-035] Khuôn `nguon/truyen.json`: `vat, ten, giay` (90), `toc_do` (4,9), `kieu_mo`, `insight, ba_dong{de_doa,dung_luot,xem_het}, phuong_an[≥3 {y,diem,vi_sao}], bo_do_vat, luat{don_vi,tang_giam,gioi_han,ai_thay,gia[3],mau_thuan}, co_che, gai[], nhip{"1".."11"}, vai[], noi{}, cau[]`. Mỗi phần tử `cau` là `[số, nhịp, cảm xúc −5..5, "lời với *từ đỏ*"]`; `noi` ghi `{"9": "MA"}` = câu nào vai nào nói thành tiếng. Cú pháp đủ: `skill/mau/CU_PHAP.md`. (nguồn: Opus)

### Ý tưởng để trống: 10 luật

- [TR-036] Không có đồ vật lẫn Ý TƯỞNG: đề xuất **10 luật** trong một bảng 5 cột (năm mã ngay dưới). (nguồn: V4 B0_B1_kich_ban dòng 42)
- [TR-037] Cột 1 · **Luật**: một câu mở bằng "Ở thị trấn này…" hoặc "Ở thế giới này…". Luật giống cơ chế game (con số, thanh, đếm ngược, màu) và **vẽ được** bằng chữ hoặc số trên người hay vật: tag số trên đầu, thẻ tên trên ngực, băng rôn, biển tiệm, máy đếm số 4 chữ số, giấy tờ, dấu X đỏ trên cửa, chấm vàng đếm mạng. (nguồn: V4 B0_B1_kich_ban dòng 43)
- [TR-038] Cột 2 · **Điểm yếu** luật gây ra cho người kể, và **người thân chính** (Rô hay dùng: bạn bè 13/37, mẹ-con 11/37, ông-cháu 5/37). (nguồn: V4 B0_B1_kich_ban dòng 44)
- [TR-039] Cột 3 · **Twist** (ghi loại): kẽ hở của luật, bí mật người lớn, điểm yếu thành lời giải, đảo ngược luật, nguồn gốc luật. Không chỉ là "quái vật xuất hiện". (nguồn: V4 B0_B1_kich_ban dòng 45)
- [TR-040] Cột 4 · **Kết** (ghi loại): ấm áp hoà giải, hài lật ngược, đắng chua, chiến thắng. (nguồn: V4 B0_B1_kich_ban dòng 46)
- [TR-041] Cột 5 · **Vẽ luật thế nào**: vật nào mang chữ/số, đặt ở đâu. (nguồn: V4 B0_B1_kich_ban dòng 47)
- [TR-042] Ít nhất 5 trong 10 luật phải dùng một tổ hợp **chưa có** trong 37 video của Rô (các mã ngay dưới). (nguồn: V4 B0_B1_kich_ban dòng 49)
- [TR-043] thần chú kích hoạt × đảo ngược luật × chiến thắng (nguồn: V4 B0_B1_kich_ban dòng 50)
- [TR-044] cảm xúc thành vật lý × nguồn gốc luật × ấm áp (nguồn: V4 B0_B1_kich_ban dòng 51)
- [TR-045] mất trí nhớ × bí mật người lớn × ấm áp (nguồn: V4 B0_B1_kich_ban dòng 52)
- [TR-046] nghi thức tập thể × kẽ hở luật × chiến thắng (nguồn: V4 B0_B1_kich_ban dòng 53)
- [TR-047] năng lực ban tặng × bí mật người lớn × đắng chua (nguồn: V4 B0_B1_kich_ban dòng 54)
- [TR-048] giới hạn tài nguyên × người thân là mắt xích × ấm áp (nguồn: V4 B0_B1_kich_ban dòng 55)
- [TR-049] (tránh tổ hợp Rô đã dùng nhiều: bí mật người lớn × đắng chua/ấm áp, kẽ hở × ấm áp, điểm yếu thành lời giải × chiến thắng) (nguồn: V4 B0_B1_kich_ban dòng 56) **(Hạ thành chỉ báo 04/12/2026: cái mới nằm ở nội dung luật, không ở việc tránh tổ hợp; hội đồng vibe Rô.)**
- [TR-050] **DỪNG:** người dùng chọn một luật, một độ dài và xác nhận tốc độ giọng. (nguồn: V4 B0_B1_kich_ban dòng 58)

## 4. Khung Script DNA: 11 nhịp và 13 mã chức năng

- [TR-051] **11 nhịp là khung thời gian** (đặt câu vào mốc %, số % và ngưỡng ở `md/03_LOI.md`); **13 mã DNA là chức năng** của một câu. Hai lớp độc lập: mỗi câu ghi `nhip` (1–11) và `dna` (1–13). Một mã được lặp, đổi chỗ, vắng mặt. Khung rút từ 9 bài cùng một nguồn kể: là quan sát, không phải công thức cứng; không có tỷ lệ mở/thân/kết cố định (mẫu: mở 12–52%, thân 32–78%, kết 7–26%). (nguồn: Fable, Script DNA v0.3)
- [TR-052] **Nhịp 1 · Hook** (mã 01). Việc: nêu quy luật lạ của một nơi chốn như chuyện bình thường, ngay câu 1. Phải có: nơi chốn, hiện tượng, hệ quả nhìn thấy được. Nơi chốn nói dạng chung "Ở thế giới này / thị trấn này / vùng đất này…", không tên thật (LO-148); luật là luật của cả nơi (TR-113). Người xem: tò mò, "đây là nơi nào vậy?". Trượt khi mở bằng giới thiệu bản thân, bằng bài học, hoặc phải nghe câu 2 mới hiểu câu 1. (nguồn: Script DNA v0.3, Fable)
- [TR-053] **Nhịp 2 · Luật, đời thường, hài** (mã 02, 03). Việc: điều kiện để luật xảy ra, giới hạn và ngoại lệ, cái giá khi phạm; rồi đời thường dưới luật, ví dụ hài, phóng đại. Đây là **nơi hay giấu chi tiết gài** (gài như chuyện vui). Người xem: vui và an toàn, mất cảnh giác. Người kể luôn tên Gà (TR-112); không bắt câu "Tôi tên là" (TR-108 đã BỎ). Nhịp 2 phải có ≥3 ví dụ người khác sống dưới luật, có số, ≥1 câu cười (TR-114). Trượt khi luật chỉ được nói mà không ai làm cho thấy. (nguồn: Script DNA v0.3)
- [TR-108] **(BỎ 04/12/2026, thay bằng TR-112: người kể luôn tên Gà, không bắt "Tôi tên là"; nguồn hội đồng vibe Rô)** **Người kể giới thiệu tên ở nhịp 2 (chốt 04/12/2026).** Sau Hook, trong nhịp 2, có một câu "Tôi tên là <tên>…" kèm một nét riêng gắn với luật hoặc với cái tên (ví dụ: "Tôi tên là Gà, vì sáng nào tôi cũng dậy trước con gà trống."). Tên là tên gọi ở nhà, ngắn, dễ nhớ, tự đặt, không chép tên trong video mẫu. Không mở phim bằng câu giới thiệu (Hook vẫn là câu 1, TR-052). Từ đó người khác trong bài gọi người kể bằng tên này ít nhất một lần. Máy soát: câu có "tôi tên là" phải nằm ở nhịp 2. (nguồn: người dùng 04/12/2026)
- [TR-109] **Dễ dựng, dễ hiểu cho lớp 5–9 (luật DD, máy chặn cứng `tools/phim/soat_de_dung.py`; bài mẫu ĐẠT: lời phim Giờ ngủ `tools/phim/mau_de_dung/gio_ngu.json` và Vua câu cá (thị trấn câu cá) `tools/phim/mau_de_dung/vua_cau_ca.json`; **mức tinh vi của hai bài này là trần được phép**; ngưỡng học từ 37 video Rô `tools/phim/mau_de_dung/ro/` (25/37 ĐẠT, 12 bài vượt đúng một luật), ví dụ quẹt thẻ, lật thẻ, ký sổ, xé một trang, ngã quỵ, số nhấp nháy trên thẻ, sợi bún đứt, lược gãy, dán giấy lên bảng tin):** DD-1 ≥ 50% câu có động từ tra ra kho động tác (`tools/phim/dong_tu_kho.json` → `quy_trinh_v42/kho/dong_tac.json`) · DD-2 ≤ 12 đạo cụ có vai, mỗi cái ≤ 5 khối, mỗi lần dùng một thao tác đơn (cầm, đưa, đặt, ném, mở, đóng, chỉ, quẹt, ký, lật/xé một trang); thao tác tinh vi (trùm bao lên cây, chọc thủng, lau một vệt, rót, khâu, đan, xé) ≤ 2 lần cả tập; dán, gói, buộc dây giày, lau mặt là thao tác thường · DD-3 chữ nhỏ (ố, chữ mờ, chỉ đọc được vài chữ, góc lòi ra) ≤ 1 lần · DD-4 hiệu ứng tinh vi (vệt, đọng sương trên kính, phản chiếu, mùi, hơi nước) ≤ 2 lần · DD-5 chuyện gần học trò (nhà, trường, xóm, bạn, trò chơi, thú nuôi, ông bà); chủ đề người lớn (ép giá, nợ, thuốc, đài báo) ≤ 2 câu · DD-6 câu đơn ≤ 22 từ (tách từ underthesea), ≤ 4 cụm, lọt ≤ 1 câu · DD-7 trèo, chui, bò, té, leo, bơi ≤ 4 câu · DD-8 gài bằng vật to hoặc hành động lặp lại thấy rõ (lọt ≤ 1 gài) · DD-9 một vật luật trung tâm thấy được luật (như thẻ giờ trên ngực), khai `vat_luat` (một hoặc vài từ, cách nhau dấu phẩy, như "cá, cần"), có mặt ở ≥ 2 trong 4 nhịp 1, 5, 8, 10 · DD-10 ≤ 6 bối cảnh, ≤ 8 vai có tên (vai nền một lần không tính). `truyen.json` phải có thêm `vat_luat`, `dao_cu` [{ten, khoi}], `canh` [tên], `vai` [{ten, nen?}]. (nguồn: người dùng 04/12/2026, sau tập Cây trên đầu khó dựng; mẫu Giờ ngủ + Vua câu cá) **Bổ sung 04/12/2026 (A9, TR-120): trần tinh vi chỉ giới hạn thao tác, chữ nhỏ, hiệu ứng mảnh; không giới hạn độ lạ của luật. Máy chặn thêm DD-11.** (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-110] **Bí mật hai lớp (chốt 04/12/2026).** Lớp 1 = chuyện gì (sự thật bị giấu); lớp 2 = vì sao, ai trả giá, trả bằng gì. Người xem được phép đoán lớp 1 trước câu lật; **câu lật phải mang lớp 2**, và lớp 2 không được lộ trước nhịp 8. Phiếu 1 ghi riêng dòng `Lớp 2:` và `Hướng giả cuối nhịp 7:` (điều người xem sẽ tin trước câu lật). (nguồn: người dùng 04/12/2026, hội đồng `logs/hoi_dong_luat_de/HOI_DONG.md` + hiệu chuẩn `logs/hoi_dong_luat_de/hieu_chuan/KET_QUA.md`)
- [TR-111] **Luật lạ không được tự giải bí mật (chốt 04/12/2026).** Nếu luật lạ hoạt động đúng mà chỗ bất thường của nó chỉ có **một** cách giải thích, và cách đó trùng lớp 2, thì loại cốt ngay ở phiếu 2 (người đọc chỉ cần luật là đoán ra lớp 2). Ví dụ trượt: "ngọn cây trên đầu chỉ nơi sinh" + ngọn chỉ ra biển → đoán ngay "sinh trên thuyền". Phiếu 2: dòng `Đoán:` trùng `Lớp 2:` của phiếu 1 thì loại cốt. (nguồn: người dùng 04/12/2026, hội đồng `logs/hoi_dong_luat_de/HOI_DONG.md` + hiệu chuẩn `logs/hoi_dong_luat_de/hieu_chuan/KET_QUA.md`)
- [TR-054] **Nhịp 3 · Điểm yếu, người thân, gài** (mã 04 nếu có, 05). Việc: khuyết điểm hoặc vị thế thấp của người kể do chính luật gây ra; người thân chính; gieo đồ vật, thói quen, câu nói, địa hình hoặc người vắng mặt. Người xem: thương, "mình cũng từng như vậy". Điểm yếu thành năng lực chỉ rõ ở 2/9 bài; phổ biến hơn (9/9) là **lời giải nằm sẵn trong luật hoặc vật đã kể ở phần trước**. (nguồn: Script DNA v0.3)
- [TR-055] **Nhịp 4 · Thử lần đầu** (mã 05, mã 09 cỡ nhỏ). Việc: thử một kẽ hở hay một cố gắng đầu tiên, thất bại nhẹ; gài bí mật bằng một vật nhìn thấy. Người xem: hy vọng rồi hụt. Trượt khi lần thử không cho biết thêm gì về luật. (nguồn: Script DNA v0.3, Fable)
- [TR-056] **Nhịp 5 · Leo thang** (mã 06, 07). Việc: biến cố đẩy luật vào người thân hay cộng đồng, thường có hạn giờ; cách thường dùng, người lớn hay số đông thất bại; nói ra cái giá nếu làm; đồng hồ siết dần. Người xem: lo, "ai cứu được bây giờ?". Phải trả lời: vì sao không làm cách dễ hơn. (nguồn: Script DNA v0.3, Opus)
- [TR-057] **Nhịp 6 · Đáy** (mã 07). Việc: cách cuối cùng hỏng, mất mát thấy được. Người xem: bất lực, "hết cách rồi"; điểm cảm xúc thấp nhất phim. Trượt khi chỉ nói buồn mà không có vật hay người mất đi trên hình. (nguồn: Script DNA v0.3)
- [TR-058] **Nhịp 7 · Manh mối** (mã 08 phần đầu). Việc: nhân vật nhìn lại một chi tiết đã gài, bằng mắt, tai hay tay, không bằng lời giảng, nhưng **hiểu sai hoặc mới hiểu một nửa**; câu cuối nhịp 7 củng cố hiểu lầm đó. Cấm người kể hỏi trúng hay nói trúng bí mật ở nhịp 7. Người xem: sững lại, đoán trước nửa bước (thường đoán đúng lớp 1, sai lớp 2). Trượt khi manh mối là thứ mới lấy ra. (nguồn: Script DNA v0.3; người dùng 04/12/2026, hội đồng `logs/hoi_dong_luat_de/HOI_DONG.md` + hiệu chuẩn `logs/hoi_dong_luat_de/hieu_chuan/KET_QUA.md`)
- [TR-059] **Nhịp 8 · TWIST** (mã 08 nhận ra / đảo ngược). Việc: chi tiết cũ hiện ra **nghĩa khác**. Người xem: vỡ lẽ, "à, thì ra là vậy!". Bất ngờ mà công bằng: mọi thứ cần để đoán đã nằm trên hình. **Đo bằng đọc mù cổng 1** (phiếu 5, 3 người đọc, `tools/phim/gop_doc_mu.py`): đọc tới hết nhịp 7, người đọc đoán (a) chuyện gì và (b) vì sao / ai trả giá; ĐẠT khi trung vị % đoán đúng (b) < 60% và có ≥ 2 câu đổi nghĩa. Đoán trúng (a) không sao (phim Rô hay bị đoán trúng (a) 60–85%). Mốc theo lời 1C (62–72%); máy chặn cứng ngoài 52–72%. (nguồn: Script DNA v0.3, Opus)
- [TR-060] **Nhịp 9 · Giải quyết** (mã 09, có thể 10). Việc: chính nhân vật tự tay làm, dùng đúng thứ đã có, biết mình có thể mất gì; được dừng một nhịp hồi hộp (mã 10) khi cần. Người xem: can đảm, "cố lên". Trượt khi người khác hay may mắn giải hộ, hoặc giải bằng diễn văn. (nguồn: Script DNA v0.3)
- [TR-061] **Nhịp 10 · Cao trào cảm xúc** (mã 11, 12). Việc: luật cũ giải bài toán, thứ gài được trả; xác nhận ai an toàn, phản ứng của mọi người. Người xem: vỡ oà, "may quá". Trượt khi thiếu mặt người nghe, chỉ có mặt người làm. (nguồn: Script DNA v0.3)
- [TR-062] **Nhịp 11 · Kết, khép vòng lặp** (mã 13). Việc: hình hoặc lời cũ trở lại, nghĩa đã đổi, cái giá còn lại. Người xem: dư âm, muốn kể cho người mình thương. Không dừng ở "cứu xong": phải có ảnh lặp hoặc cái giá còn lại. (nguồn: Script DNA v0.3)
- [TR-063] Bảng 13 mã (tần suất và giây trung bình mỗi bài có nhánh: ĐO trong 9 bài; chỉ tham khảo, không phải ngưỡng):

  | Mã | Ý chính | Mục đích | Có thể gồm | Có ở | TB giây |
  |---|---|---|---|---|---|
  | 01 | Hook | gây tò mò | nơi chốn có luật lạ, nói ngay câu đầu | 9/9 | 4,5 |
  | 02 | Quy luật | điều kiện, hậu quả | điều kiện, giới hạn, ngoại lệ, cái giá khi phạm | 9/9 | 15,0 |
  | 03 | Mở rộng thế giới | minh hoạ | đời thường dưới luật, hài, phóng đại, chỗ giấu gài | 9/9 | 19,4 |
  | 04 | Khuyết điểm / vị thế bất lợi | đồng cảm | điểm yếu hoặc vị thế thấp; không bắt buộc | 5/9 | 10,1 |
  | 05 | Cài đặt tiền đề | gieo thứ có giá trị về sau | đồ vật, thói quen, câu nói, địa hình, người vắng mặt | 9/9 | 16,6 |
  | 06 | Biến cố | kích hoạt bài toán | luật quay sang đe doạ người thân hay cộng đồng, có hạn giờ | 9/9 | 14,6 |
  | 07 | Rào cản / cái giá | ngăn giải pháp, tăng sức nặng | cách thường dùng thất bại, cái giá nếu làm, đồng hồ siết | 8/9 | 20,5 |
  | 08 | Nhận ra / đảo ngược | đổi cách hiểu | nhìn lại chi tiết đã gài, hiểu nghĩa khác | 9/9 | 11,2 |
  | 09 | Thực hiện | làm theo phương án | tự tay làm, dùng đúng thứ đã có | 9/9 | 13,7 |
  | 10 | Hồi hộp / trì hoãn | chờ đợi, bất ngờ | dừng một nhịp; không bắt buộc | 6/9 | 7,0 |
  | 11 | Cao trào | giải quyết xung đột | luật cũ giải bài toán, gài được trả | 9/9 | 12,6 |
  | 12 | Xác nhận kết quả | kết quả | ai an toàn, phản ứng của mọi người | 9/9 | 9,1 |
  | 13 | Khép vòng lặp | thu hồi, chuyển biến | hình hoặc lời cũ trở lại, nghĩa đổi, cái giá còn lại | 9/9 | 12,9 |

  (nguồn: Script DNA v0.3)

- [TR-064] Tốc độ chữ của mẫu rất đều, 4,76–5,06 tiếng/giây; độ dài 134–173 s; luật lạ ra trong 4 cue đầu ở 9/9. Thói quen riêng của nguồn mẫu (một năm cụ thể, một tên nhân vật lặp lại) KHÔNG phải cấu trúc, không dùng. (nguồn: Script DNA v0.3)
- [TR-065] Chọn rõ một loại lực cản: luật, thiên nhiên, tình huống, cộng đồng, địa vị (được ghép hai). Mỗi vai phụ có một chức năng: người gác luật, đồng minh giấu mặt, người làm mẫu hy sinh, người xa lánh rồi công nhận, người thử cách dễ mà thất bại. Ghi thay đổi của vai chính một câu "từ … thành …". (nguồn: Script DNA v0.3)

## 5. Bảng gài → kích hoạt → trả

- [TR-066] Ít nhất **6 dòng** gài (máy chặn cứng dưới 4). Mỗi dòng `{id, chi_tiet, gai, kich_hoat, tra, nghia_moi, tu_gai, tu_tra}`; `gai`, `kich_hoat`, `tra` là số câu, `gai < kich_hoat ≤ tra`. (nguồn: Opus, Fable)
- [TR-067] **Ba số câu, ba cụm chữ bằng chứng:** với từng thứ gài, ghi số câu và cụm chữ nguyên văn ở câu gài, câu kích hoạt, câu trả. `tu_gai` phải có nguyên văn trong câu gài, `tu_tra` trong câu trả. Thiếu một cụm là chưa gài. (nguồn: Astra, Opus)
- [TR-068] `nghia_moi` viết bằng một mệnh đề "X thành Y" (ví dụ dạng: lời chê thành lời thương). Trả mà nghĩa không đổi thì chỉ là nhắc lại, không tính. (nguồn: Opus)
- [TR-069] Khuôn bảng trình duyệt:

  | id | Chi tiết gài (hình thấy) | Câu gài · cụm chữ | Câu kích hoạt · cụm chữ | Câu trả · cụm chữ | Nghĩa mới | Khung hình lặp lại ở đâu |
  |---|---|---|---|---|---|---|

  (nguồn: Opus, Astra)


## 6. Bước 1: vào, ra, thứ tự

- [TR-070] **VÀO:** đọc `b0/nang_luc_dien.md` (kho năng lực diễn), luật, độ dài, kiểu mở đã chốt ở Bước 0, và giọng mp3 trong `b0/dau_vao/` nếu người dùng đưa. (nguồn: V4 B0_B1_kich_ban dòng 80)
- [TR-071] **RA:** ghi `b1/kich_ban_phan_vai.md` (1A đến 1G), `b1/phan_canh.json` (1D, 1E theo câu), `b1/bang_duyet_thoai.json` (1C+), `b1/the.json`, `b1/kiem_ke.json` (1I), `b1/ds_dao_cu.json` và `b1/the_dao_cu.json` (1F), `b1/vfx/dope_sheet_vfx.json` và `b1/vfx/kich_ban_vfx.md` (1H, giờ theo câu). Nhánh A chưa có giọng: `t0`, `t1` trong bảng thoại là giờ ước; 1S ghi lại giờ thật. 1H2 (SFX) làm ở K4. (nguồn: V4 B0_B1_kich_ban dòng 81)
- [TR-072] **ĐẠT:** đạt khi mọi dòng bảng 1G ĐẠT (trừ hàng "Máy chấm kịch bản": hàng đó do K3 chạy máy rồi đóng, K2 không chờ) và bảng thoại, sub chữ đỏ (1C+) nằm trong tin duyệt K2. (nguồn: V4 B0_B1_kich_ban dòng 82)
- [TR-073] **DỪNG:** một lần ở cuối K2, một tin gồm: thoại và sub chữ đỏ (1C+), bảng lời cùng 1A đến 1G, danh sách đạo cụ (1F), lưới VFX (1H); bảng SFX gửi ở K4; chờ người dùng nói "go" mới sang bước kế (hỏi thật khi K2 là trạm của chế độ đang chạy, H14). (nguồn: V4 B0_B1_kich_ban dòng 83)
- [TR-074] **BÀN GIAO:** 1J (K3) nhận phan_canh, the, bang_duyet_thoai để kiểm máy; 1S (K4) nhận bảng lời đã duyệt; Bước 2 (K5) nhận bảng kiểm kê và đạo cụ ở 1F, 1I. (nguồn: V4 B0_B1_kich_ban dòng 84)
- [TR-075] Chọn món đạo cụ có sẵn: đọc `kho_kit/ung_vien.json` (danh sách món miễn phí theo 20 chủ đề, trạng thái `thu`), chọn chủ đề kit hợp truyện. Đọc để viết, không tải. (nguồn: V4 B0_B1_kich_ban dòng 86)
- [TR-076] Bước này ra **7 phần**, theo thứ tự 1A → 1G, lưu trong một file `kich_ban_phan_vai.md`. Viết 1A và 1B **trước** lời dẫn: lời dẫn phải phục vụ luật và đường cảm xúc, không ngược lại. **Thoại là xương sống:** sau 1C chốt lời, cụm sub và từ đỏ ở **1C+ Duyệt thoại** rồi mới làm 1D → 1G; không dừng hỏi riêng, gộp vào tin của trạm K2 (chế độ nào dừng ở K2 do H15). Cỡ cảnh, camera, phân vai, hồ sơ nhân vật và dope sheet đều lấy cụm sub đã duyệt làm trục thời gian. (nguồn: V4 B0_B1_kich_ban dòng 95)
- [TR-077] **Vượt ngưỡng độ dài thì chỉ báo, người dùng quyết; không tự cắt kịch bản.** Người dùng đã chấp nhận thì ghi "đã chấp nhận" để bước sau không báo lại (lý do: giữ 178,7 s, phiên đã đề xuất cắt ba câu) (nguồn: V4 B0_B1_kich_ban dòng 96)

## 7. 1A. Kinh thánh luật (5–10 dòng, viết đầu tiên)

- [TR-078] **Đơn vị và định dạng hiển thị**: ví dụ `08:00` (giờ:phút). Hiển thị ở đâu trên người hay vật (cùng chỗ suốt phim). Màu theo mức: bình thường, thấp, bằng 0. Bằng 0 thì hiện gì (`00:00` đỏ nhấp nháy, hay trống). Không để mơ hồ. (nguồn: V4 B0_B1_kich_ban dòng 99)
- [TR-079] **Khi nào tăng, khi nào giảm**, bằng thiết bị hay cử chỉ gì: máy quẹt, chạm tay, chuông. Âm báo là gì. Mỗi lần số đổi thì trên màn thấy gì: số nhảy, đếm lùi, chớp màu. (nguồn: V4 B0_B1_kich_ban dòng 100)
- [TR-080] **Giới hạn**: tối đa, tối thiểu, có nạp lại không và khi nào. (nguồn: V4 B0_B1_kich_ban dòng 101)
- [TR-081] **Ai thấy được số của ai**, và ai có thể che thẻ (bằng cách nào, trong giới hạn kho năng lực). (nguồn: V4 B0_B1_kich_ban dòng 102)
- [TR-082] **Giá 3 món cụ thể** trong thế giới, đủ để lời dẫn nhắc tới. (nguồn: V4 B0_B1_kich_ban dòng 103)
- [TR-083] **Kiểm mâu thuẫn**: đọc từng câu lời dẫn đối chiếu kinh thánh. Ví dụ lỗi V3.1: "tiền là giờ ngủ" mà lại "đổi giờ ngủ lấy tiền". (nguồn: V4 B0_B1_kich_ban dòng 104)
- [TR-084] Viết thêm cho từng mục: **dấu hiệu trên hình**, khi nào xảy ra, giới hạn, cái giá, ai thấy được, ba món cụ thể, tự kiểm mâu thuẫn. Mỗi dòng luật phải có ít nhất một câu lời và một hình chứng minh. (nguồn: Fable)
- [TR-085] Khuôn 1A dày (điền số câu, giây, chỗ hiện; không bỏ ô):
  1. **Thước đo:** đo bằng gì; khoá luật là chữ nào, tô đỏ mấy lần, ở câu nào; hiện ở vật nào, chỗ nào.
  2. **Đổi khi nào, bằng cử chỉ gì:** từng lần đổi thế ghi câu, giây, cử chỉ, nghĩa (đỉnh thế / bắt đầu đổi / mất hẳn); âm của mỗi lần.
  3. **Giới hạn:** vạch, vùng, người không được vượt, kèm toạ độ khi đã có mặt bằng; ai không rời chỗ nào.
  4. **Ai thấy, ai che:** vật nào bị khung hình che tới giây nào; ai biết trước nên thái độ ra sao từ câu nào; ai che chỗ yếu bằng gì, ở câu nào.
  5. **Giá ba món:** ba thứ có giá trong thế giới, câu nào nhắc; không có con số thì nói rõ là không có.
  6. **Kiểm mâu thuẫn:** liệt kê TỪNG câu đã đối chiếu, vì sao không mâu thuẫn; kết bằng "0 mâu thuẫn".

  (nguồn: mẫu dày Rửa xe)


## 8. 1B. Dàn nhân vật, hồ sơ, đường cảm xúc

- [TR-086] **Bảng dàn vai**: vai · diễn viên hay dáng trong kho · tuổi · muốn gì · sợ gì · thẻ hiện bao nhiêu lúc mở đầu · nét diễn riêng (một thói quen nhìn thấy được, ví dụ ông xoa gáy, bé đứng kiễng chân). (nguồn: V4 B0_B1_kich_ban dòng 107)
- [TR-087] Ghi dàn vai vào `b1/the.json` khoá `dien_vien`: mỗi vai `{"dang": …, "nhom_tuoi": …}` theo bảng ghép dáng ↔ tuổi mặt ở Bước 5; ghép sai = LỖI ở `kiem_b1` (L2.dang_tuoi). Tập mới bắt buộc khai. (nguồn: V4 B0_B1_kich_ban dòng 108)
- [TR-088] Bảng dàn vai dày, đủ cột: Vai · Dáng / tuổi mặt · Muốn · Sợ · Cầm lúc mở (vật nào, tay nào) · Thói quen · Đồ mặc.
  Kèm bảng câu × vai, mỗi ô dạng `42·2→22·3 ở "xích"` (mã·mức, chữ làm điểm chuyển), được nối nhiều chặng; vai không có mặt ghi "—"; dưới bảng liệt kê tên mọi mã đã dùng.

  (nguồn: mẫu dày Rửa xe)

- [TR-089] Kèm bảng mốc chỗ đứng: | Mốc | x; z | Chỗ (tả bằng chữ: sát mép nào, trước/sau ai) | và hình mặt bằng. Cột vị trí ở 1E chỉ được gọi tên mốc trong bảng này. (nguồn: mẫu dày Rửa xe)
- [TR-090] Hồ sơ mỗi vai (cả vai nền, viết ngắn): `ma, ten, dang (tre_em|hoc_sinh|chuan|nguoi_gia), nhom_tuoi (tre-em|nguoi-tre|trung-nien|cao-tuoi), tuoi, mau (hex áo), huy_hieu, muon, so, thiet (chỗ thiệt), bi_mat, dang_di, mat_net, giong, thoi_quen, quan_he{}, bien_doi`. Ghép dáng ↔ tuổi mặt: tre_em → tre-em; hoc_sinh → nguoi-tre; chuan → nguoi-tre hoặc trung-nien; nguoi_gia → cao-tuoi. (nguồn: Opus, Fable, V4 bảng mặt cấm)
- [TR-091] Người kể xưng "tôi" là một đứa trẻ. Mã mặt cấm: 25, 28, 29, 64, 69, 74; mã 88 chỉ dùng cận cảnh. (nguồn: Opus, Fable)
- [TR-092] Mỗi câu có điểm cảm xúc của truyện từ −5 đến +5 do tác giả ước (ghi ĐOÁN); cả phim chênh ≥ 8 điểm; thấp nhất nằm ở nhịp 6, cao nhất ở nhịp 10 hoặc 11. (nguồn: Opus, Astra, Script DNA v0.3)
- [TR-093] **Đường cảm xúc**: bảng câu × nhân vật chính, mỗi ô là một khoá mặt **có trong kho** (chọn trong đủ 105 mã của Tuan Emotion Face theo tuổi của vai, không giới hạn theo mã tập trước), kèm cường độ 1–3. (nguồn: V4 B0_B1_kich_ban dòng 109)
- [TR-094] **Đọc đặc tả trước khi gán mặt:** đọc đủ `tools/mat_dong/tfe_chung/bang_mat_ngan.md` một lần ở 1B (105 mã, mỗi mã một dòng: tên, mức 1–3, cảm xúc), rồi với các mã định dùng chạy `python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --ma 22 31 …` để đọc mắt/mày/miệng, nhịp, dùng khi, không dùng khi, mã nhẹ hơn/mạnh hơn/gần nghĩa (bản đầy đủ: `tools/mat_dong/tfe_chung/dac_ta_mat.md`, không đọc cả file). Không chọn mã chỉ theo tên. (nguồn: V4 B0_B1_kich_ban dòng 110)
- [TR-095] Ở 1B mỗi ô ghi đủ; 1E chỉ ghi `mã·mức` (ví dụ `22·2`), vì sao đã nằm ở 1B. Thiếu mức, hay một vai lặp một mã quá nửa số ô: `kiem_b1.py` báo CB. (nguồn: V4 B0_B1_kich_ban dòng 111)
- [TR-096] Mỗi ô 1B ghi `mã tên · mức · vì sao` (vì sao = chữ hoặc việc trong câu). Câu rơi vào cột "Không dùng khi" thì đổi sang mã cột đó chỉ. Cùng cảm xúc mà khác độ mạnh thì lấy mã nhẹ hơn/mạnh hơn, không lặp một mã. (nguồn: V4 B0_B1_kich_ban dòng 112)
- [TR-097] **Tìm mã theo ý câu** · `python -I -X utf8 tools/mat_dong/tfe_chung/sinh_dac_ta.py --tim "<ý câu>"` (xem đủ một mã: `--ma 22`) · khi phân vân · ra 8 mã gần nhất (nguồn: V4 B0_B1_kich_ban dòng 113)
- [TR-098] Lời cần một nét mặt mà 105 mã không có thì sửa lời hoặc động tác cho hợp mặt có thật; không bịa mã. (nguồn: V4 B0_B1_kich_ban dòng 114)
- [TR-099] Mặt thường (87): 00 Bình thường · 01 Ơ thờ · 02 Cười răng thỏ · 03 Cười ra nước mắt · 04 Phấn khích · 05 Nài nỉ (mắt long lanh) · 06 Buồn rưng rưng · 07 Kinh hãi · 08 Quê đỏ mặt · 09 Rén, đổ mồ hôi · 10 Hoảng sợ · 11 Sốc há hốc · 12 La hét Cái gì thế này, Trời ơi · 13 Mệt mỏi · 14 Nghiến răng tức giận · 15 Quát · 16 Nghi ngờ · 17 Bối rối, What? · 18 Cười đắc ý · 19 Bĩu môi nghi ngờ · 20 Nhe răng cười gượng · 21 Kiệt sức · 22 Ngơ ngác · 23 Buồn ngủ · 24 Nghi ngờ 1 điều gì đó · 26 Ngẫm nghĩ · 27 Thiệt hả? · 30 Đảo mắt · 31 Bán tín bán nghi · 32 Nhịn cười · 33 Im lặng khó xử · 34 Thì thầm · 35 Thở phào · 36 Nháy mắt · 37 Lạnh run · 38 Gắng sức · 39 Khó chịu · 40 Sững sờ · 41 Cười toát mồ hôi · 42 Cười tủm tỉm má hồng · 43 Mắt trái tim · 44 Chu môi hôn · 45 Gửi nụ hôn · 46 Cười nham hiểm · 47 Lè lưỡi · 48 Nháy mắt lè lưỡi · 49 Liếm môi · 50 Chảy nước miếng · 51 Mắt hình tiền · 52 Phì hơi qua mũi · 53 Giận đỏ mặt · 54 Đang ngủ · 55 Choáng váng · 56 Chóng mặt mắt xoáy · 57 Buồn nôn · 58 Mắt ngôi sao · 59 Mặt nhí nhố · 60 Thâm quầng · 61 Nóng bức · 62 Lơ mơ · 63 Giả vờ vô tội · 65 Chợt hiểu ra · 66 Chột dạ bị bắt quả tang · 67 Nghiến răng cười xã giao · 68 Nén giận · 70 Ghen tị · 71 Quyết tâm (nhìn thẳng) · 72 Áy náy, muốn xin lỗi · 73 Mong chờ kết quả · 75 Trơn (vô cảm) · 76 Mắt lấp lánh · 77 Miệng mèo :3 · 78 Khóc thác · 79 Mắt T_T · 80 Ngủ có Bong bóng mũi hài hước · 81 Răng nhọn quát · 82 Mắt bóng tối · 83 Chibi la làng · 84 Đỏ mặt bốc hơi · 85 Xấu hổ nhắm chặt · 86 Vạch dọc trán · 87 Mắt trắng sốc · 88 Sốc Hàm rớt · 89 Mặt xanh tái · 90 Mắt -_- · 91 Kính loé cười gian xảo · 92 Gân bực kìm nén. (nguồn: V4 B0_B1_kich_ban dòng 115)
- [TR-100] Mặt phản diện (18): 93 Tử tế giả tạo · 94 Nhìn ra sơ hở · 95 Ra hiệu kín · 96 Thấy đối thủ mắc bẫy · 97 Khinh ra mặt · 98 Cười để dọa · 99 Lạnh mặt khi ra lệnh · 100 Nụ cười tắt ngấm · 101 Hoảng nhưng cố giữ uy · 102 Hù bật mặt · 104 Gằn lời cảnh cáo · 105 Thì thầm đe dọa · 110 Cười khẩy vào mặt · 113 Cười hùa, liếc đồng bọn · 119 Ra lệnh cụt lủn · 125 Sượng mặt khi bị cãi · 127 Quát dồn hai nhịp · 131 Đang quát thì khựng lại. (nguồn: V4 B0_B1_kich_ban dòng 116)
- [TR-101] Người kể phải có ít nhất 3 cảm xúc khác nhau trong bản THỬ, 6 trong bản ĐẦY ĐỦ. (nguồn: V4 B0_B1_kich_ban dòng 117)
- [TR-102] Mỗi nhịp đổi phải có lý do nằm trong câu đó. (nguồn: V4 B0_B1_kich_ban dòng 118)
- [TR-103] Người nghe hay người nền cũng có cảm xúc. Rô hay cắt sang mặt người nghe. (nguồn: V4 B0_B1_kich_ban dòng 119)

## 9. Kiểm truyện trước khi viết lời

- [TR-104] Chấm truyện theo 25 điểm: mới, móc mở, luật rõ, gài–trả, twist, cảm xúc, lời tự nhiên cho trẻ. Đọc hết lời, **trích câu dở nhất và câu hay nhất**. Mỗi mục ghi điểm + bằng chứng (số câu). (nguồn: luật chấm hội đồng)
- [TR-105] Ba ghế độc lập, không đọc ý kiến nhau: ghế truyện đọc `b1/kich_ban_phan_vai.md`; ghế diễn và máy đọc `b6/shotlist.md`, `b6/dope_chi_tiet.json`, bản vẽ; ghế người xem chỉ mở `xem.html`, phát một lần, không đọc gì trước. Mỗi ghế trả bảng | mục | điểm 0–10 | bằng chứng (số câu/shot) | sửa dòng nào trong nguồn |. Không được mở agent thì một mô hình lần lượt đóng ba ghế, ghi rõ là "tự chấm". (nguồn: Opus)
- [TR-106] Mục chấm: móc 5 giây đầu; luật rõ; điểm yếu thành lời giải; twist bất ngờ mà công bằng; mặt và thân đọc được khi tắt tiếng; shot nào thừa; chỗ muốn lướt; câu cuối. Gộp lấy điểm **thấp nhất** từng mục; mục < 7 thì sửa rồi chạy lại, tối đa 2 vòng, trình điểm cả trước và sau. Cấm sửa theo ý không có bằng chứng số câu/shot. Tự động: hội đồng chạy một lần sau G3. Bán tự động: ghế truyện ở G1, hai ghế kia ở G3. (nguồn: Opus)
- [TR-107] Ba vòng tự kiểm, mỗi vòng ghi lỗi + bằng chứng + đã sửa gì + kết quả chạy lại: (1) nội dung: nhân quả và giọng kể; (2) dữ liệu: tham chiếu, giờ, hình học; (3) mở `xem.html` phát từ đầu tới cuối như người xem lần đầu, tua tới cuối, tua ngược, chọn thử vai. (nguồn: Opus, Astra)

## Luật bắt buộc mới 04/12/2026 · hội đồng vibe Rô (logs/hoi_dong_vibe_ro/DE_XUAT.md, mục A)

- [TR-112] **A1 · Người kể luôn tên Gà (bắt buộc).** Người kể xưng "tôi", 11–12 tuổi, tên **Gà**. Cấm mọi tên khác. **Không bắt** câu "Tôi tên là"; nếu tự xưng thì ở nhịp ≤3, dạng "Còn tôi, Gà, là đứa duy nhất…", hoặc người thân gọi "Gà ơi". Thay TR-108. Máy chặn: `tools/phim/soat_loi.py` (vai `TOI` ở `truyen.json` và `ho_so.json` phải `ten=="Gà"`; câu "tôi là / tên tôi là / gọi tôi là X" với X khác Gà là LỖI; tự xưng ở nhịp >3 là LỖI). (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-113] **A2 · Luật của cả nơi.** Câu 1 mở "Ở thế giới (…) này / Ở thị trấn (…) này…". Luật áp lên **mọi người**, ngoài đời **không thể có**, hiện ra bằng vật thấy được trên người hoặc khắp nơi. Cấm tục lệ riêng một nhà; cấm câu 1 có tên người. Bỏ KB-065 ở nhánh A. Máy: luật thế giới KB-VR1 (xem KB-253) + đọc mù hỏi "có thật không?". (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-114] **A3 · Thế giới hài.** Nhịp 2 có ≥3 ví dụ người khác sống dưới luật, có số, ≥1 câu cười. Các ví dụ dựng chung **một cảnh người nền** (không thêm vai, không thêm bối cảnh, nên không đụng DD-10). Máy không chặn, người đọc kiểm. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-115] **A4 · Người thân bị đe doạ + hạn chót.** Trước 50% phim, luật đe doạ mẹ/ba/ông/bà/em. Hạn chót bằng số hoặc giờ, nhắc ≥2 lần. Máy: chỉ báo; người đọc kiểm. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-116] **A5 · Cú lật qua vật.** Câu lật mang một vật đã gài từ nhịp 2–4, đổi nghĩa luật hoặc lộ người thân đã trả giá từ lâu. Máy: dòng G; đọc mù cổng 1. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-117] **A6 · Cái giá thấy được.** Nhịp 8–10 có người mất thứ thấy được (sức, của, thứ dành dụm, bí mật lộ trước cả thị trấn). Giận hay xin lỗi không tính. Không cho người thân chết trên hình. Người đọc hỏi "ai mất gì?". (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-118] **A7 · Kết ngắn.** Câu cuối ≤16 tiếng (khuyên ≤12), gợi lại câu đã gài với nghĩa mới, không bài học. Máy chặn ≤16; người đọc kiểm phần còn lại. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-119] **A8 · Giọng.** Tiếng phổ thông, câu ngắn, nhiều con số (khuyên ≥2 số mỗi 30 s). Cho dùng "Bạn thấy đấy", "Hóa ra…". Sau câu lật được tối đa 2 câu nói thẳng cảm xúc. Cấm phương ngữ trong lời kể (hổng, nghen, chớ, má, mày). Máy danh sách từ: chỉ báo. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [TR-120] **A9 · Kỳ ảo mà dựng được.** Trần tinh vi (TR-109) chỉ giới hạn **thao tác, chữ nhỏ, hiệu ứng mảnh**, không giới hạn độ lạ của luật. Luật hiện bằng số hoặc tag trên người, đổi màu, mờ, to nhỏ, lơ lửng, nhân bản vật, hạt kho VFX. Tối đa 2 cảnh lớn, mỗi cảnh là nhiều vật giống nhau cùng đổi trạng thái. Cấm nước dâng, sụp đổ, biến hình. Máy: DD-11 mới ở `tools/phim/soat_de_dung.py`. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
