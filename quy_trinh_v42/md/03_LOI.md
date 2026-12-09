# 03 · LỜI: lời dẫn (1C), duyệt thoại và chữ đỏ (1C+), phân cảnh theo câu (1D), phân vai theo câu (1E), sub nhịp (1S)

Chỉ làm file này khi `md/02_TRUYEN.md` đã xong 1A và 1B. Thứ tự: 1C → kiểm nhanh lời → 1C+ → 1D → 1E → (`md/06_VFX_SFX_BOC_TACH.md`: 1F, 1G, 1H, 1I, 1J) → 1S.

## 1. 1C. Lời dẫn

- [LB-001] Viết như các video viral: mỗi hàng là một câu nói ngắn, ngôi thứ nhất, thì hiện tại, lời một đứa trẻ sống ở đó, từ ngữ đơn giản. Câu trung bình **14 từ** (Hook ~18); cả phim ĐẦY ĐỦ khoảng 57 câu (36–83). Xưng hô: tôi, mẹ, ba, ông, bà. Từ nối: và, rồi, thì, nhưng. (nguồn: V4 B0_B1_kich_ban dòng 122)
- [LB-002] Theo **khung 11 nhịp** (mốc % thời lượng) ở các mã dưới; định nghĩa sâu từng nhịp ở `md/02_TRUYEN.md` mục 4. (nguồn: V4 B0_B1_kich_ban dòng 124)
- [LB-003] **Nhịp 1** · 0–5% · **Hook**: câu 1 nêu luật như chuyện bình thường, kèm cơ chế game, mở bằng "Ở thế giới này / thị trấn này / vùng đất này…" (không tên thật, LO-148), luật của cả nơi (TR-113); nói xong trước giây thứ 5. Câu này phải đọc được dưới dạng biển hiệu, tag hoặc thẻ tên trên màn hình ngay giây đầu. (nguồn: V4 B0_B1_kich_ban dòng 125)
- [LB-004] **Chọn 1 trong 2 kiểu mở, ghi rõ ở bảng lời:** (nguồn: V4 B0_B1_kich_ban dòng 126)
- [LB-005] **Kiểu A – nêu luật** (mặc định, kiểu Rô): như trên. (nguồn: V4 B0_B1_kich_ban dòng 127)
- [LB-006] **Kiểu B – mở bằng cao trào:** câu 1 là một câu sốc lấy nguyên từ nhịp 9–10 (lời hoặc thoại lúc căng nhất), shot là một khoảnh khắc của cảnh đó; câu 2 quay về đầu truyện và nêu luật (biển hiệu hoặc thẻ vẫn phải xuất hiện trong 5 giây đầu). Câu cuối **lặp lại đúng câu 1** khi khán giả đã hiểu nghĩa thật của nó. Không lộ lời giải trong câu 1. (nguồn: V4 B0_B1_kich_ban dòng 128)
- [LB-007] Kiểu lấy từ ô **KIỂU MỞ** trên phiếu đầu vào; ô trống thì hỏi người dùng trước khi viết lời, kèm 1 câu mở mẫu cho mỗi kiểu. (nguồn: V4 B0_B1_kich_ban dòng 129)
- [LB-008] **Nhịp 2** · 3–10% · Câu 2 giải thích luật trong một hơi ("Bạn thấy đấy, …"), rồi cái giá của luật và đời thường dưới luật bằng hình ảnh cụ thể: nơi chốn cụ thể (không gọi tên thật, LO-148), nghề thật, việc mọi người làm. **Có ít nhất một giao dịch thấy số đổi.** Kèm **1–2 ví dụ hài đời thường** về luật (một chuyện nhỏ phi lý mà mọi người coi là bình thường, ví dụ trả giờ để mua kẹo, xếp hàng nạp giờ như đổ xăng), mỗi ví dụ 1 câu, có hình chứng minh và một mặt phản ứng; không đùa ở nhịp 6–8. (nguồn: V4 B0_B1_kich_ban dòng 130)
- [LB-113] **(BỎ 04/12/2026, thay bằng LB-115: người kể luôn tên Gà, không bắt "Tôi tên là"; nguồn hội đồng vibe Rô)** **Nhịp 2 có câu tự giới thiệu** "Tôi tên là <tên>…" kèm một nét riêng (TR-108), ví dụ "Tôi tên là Gà, vì sáng nào tôi cũng dậy trước con gà trống." Câu này tính vào nhịp 2, không thay câu giải thích luật. (nguồn: người dùng 04/12/2026)
- [LB-114] Lời phải qua máy soát dễ dựng `python -I -X utf8 -B tools/phim/soat_de_dung.py --tap <tập>` (DD-1…DD-10, TR-109); `tools/phim/soat_loi.py` gọi luôn máy này, còn LỖI DD thì soát lời TRƯỢT. Ngưỡng chỉnh theo hai bài mẫu Giờ ngủ và Vua câu cá (trần tinh vi được phép, người dùng chốt 04/12) và học từ 37 video Rô (`tools/phim/mau_de_dung/ro/PHAN_TICH.md`): máy phải cho cả hai bài mẫu ĐẠT; muốn đổi ngưỡng thì hỏi người dùng. (nguồn: người dùng 04/12/2026, sau tập Cây trên đầu khó dựng; mẫu Giờ ngủ + Vua câu cá)
- [LB-009] **Nhịp 3** · 10–25% · Điểm yếu của người kể do luật gây ra; giới thiệu người thân chính. Có một cảnh người lớn **nói trực tiếp** một câu (Rô: 24/37 video có cảnh mẹ/ba/ông/bà nói). (nguồn: V4 B0_B1_kich_ban dòng 131)
- [LB-010] **Nhịp 4** · 25–35% · Thử lần đầu: một kẽ hở hoặc cố gắng đầu tiên, thất bại nhẹ. **Gài bí mật** ở đây (một vật có chữ: thư, sổ, biển, giấy tờ; Rô 21/37). (nguồn: V4 B0_B1_kich_ban dòng 132)
- [LB-011] **Nhịp 5** · 35–50% · Leo thang: chuyện lớn hơn, đồng hồ hoặc đếm ngược ép, người lớn giấu điều gì đó. (nguồn: V4 B0_B1_kich_ban dòng 133)
- [LB-012] **Nhịp 6** · 50–60% · Đáy: khủng hoảng, thường có khóc hoặc mất mát. (nguồn: V4 B0_B1_kich_ban dòng 134)
- [LB-013] **Nhịp 7** · 58–66% · Manh mối: người kể thấy lại vật đã gài nhưng **hiểu sai hoặc mới hiểu một nửa**; câu cuối nhịp củng cố hiểu lầm, không nói trúng bí mật (TR-058, TR-110). (nguồn: V4 B0_B1_kich_ban dòng 135; người dùng 04/12/2026, hội đồng `logs/hoi_dong_luat_de/HOI_DONG.md` + hiệu chuẩn `logs/hoi_dong_luat_de/hieu_chuan/KET_QUA.md`)
- [LB-014] **Nhịp 8** · 62–72% · **TWIST** (trung vị 68%), cách lúc gài bí mật 25–45% thời lượng (bản ĐẦY ĐỦ: khoảng 77 giây, 56–102; bản 90 giây: 23–40). (nguồn: V4 B0_B1_kich_ban dòng 136)
- [LB-015] **Nhịp 9** · 70–85% · Giải quyết bằng MỘT hành động vật lý thông minh, dùng chính điểm yếu hoặc cách thế giới vận hành. Không phải một bài diễn văn. (nguồn: V4 B0_B1_kich_ban dòng 137)
- [LB-016] **Nhịp 10** · 80–90% · Cao trào cảm xúc: người lớn hy sinh hoặc tỏ lòng. (nguồn: V4 B0_B1_kich_ban dòng 138)
- [LB-017] **Nhịp 11** · 90–100% · Kết: trật tự mới và cái giá còn lại; **câu cuối lặp lại hoặc lật nghĩa câu 1**. Không bài học, không "và đó là lúc tôi học được", không kêu gọi đăng ký. (nguồn: V4 B0_B1_kich_ban dòng 139)
- [LB-018] Mỗi khoảng 25 giây có một **móc giữ chân**: câu hỏi, "nhưng…", "cho đến khi…". (nguồn: V4 B0_B1_kich_ban dòng 141)
- [LB-019] **Số từ = số giây × tốc độ giọng** (mặc định 4,9), lệch ≤ 5%: ĐẦY ĐỦ 150–170 giây ≈ 735–835 từ · 90 giây ≈ 420–460 từ · THỬ 30 giây ≈ 145–150 từ. Từ 60 giây trở lên đủ 11 nhịp theo %; dưới 60 giây chỉ nhịp 1–3 cộng một móc ở câu cuối. Chỗ khác ghi ngưỡng ĐẦY ĐỦ / THỬ thì nội suy theo giây (90 giây: ~54 shot, 4–5 nơi, 4 người có tên, người kể ≥ 4 mặt). (nguồn: V4 B0_B1_kich_ban dòng 142)
- [LB-020] Nhịp: mỗi cụm 1,5–1,8 giây lời có một hình ảnh mới; câu từ 4 giây trở lên phải có ≥ 3 hình (ghi ở `H:`) để `chia_shot` cắt được ≥ 3 shot (SM-130, SM-136). (chốt 07/12/2026, hội đồng ép nhịp). (nguồn: V4 B0_B1_kich_ban dòng 143, sửa hội đồng ép nhịp)
- [LB-021] **Câu thói quen** ("mỗi sáng", "lúc nào cũng", "đêm nào") phải ghi rõ cách quay ở 1D. Hoặc chọn **một khoảnh khắc** cụ thể (sáng nay, đêm nay, mấy giờ), hoặc chọn **cắt lặp** (3 lần nhanh, mỗi lần khác một chi tiết). (nguồn: V4 B0_B1_kich_ban dòng 144)
- [LB-022] **Thoại người lớn**: ghi ai đọc (giọng người kể nhại lại hay giọng riêng), người nói nhìn ai, làm gì khi nói, và mặt người nghe. (nguồn: V4 B0_B1_kich_ban dòng 145)
- [LB-023] Mỗi động từ hành động trong lời phải diễn được bằng kho năng lực. Nếu không, đổi chữ (ví dụ "giật lại" → "chặn lại") hoặc đánh dấu ⚠ ở 1F. (nguồn: V4 B0_B1_kich_ban dòng 146)
- [LB-024] Cỡ tập 90 giây: 420–460 từ tách bằng khoảng trắng, 26–32 câu, mỗi câu ≤ 22 từ; nhắm trung bình 14 từ, không vượt 17. Câu 1 nhắm xong trước giây 3, muộn nhất trước giây 5. (nguồn: Opus, Fable; ngưỡng V4 thắng khi khác)
- [LB-025] Mỗi câu gắn `nhip` (1–11), `dna` (1–13), điểm cảm xúc −5..+5, nơi, giờ. Dấu `*từ đỏ*` đặt ngay trong lời. (nguồn: Opus, Fable)
- [LB-026] Đọc thành tiếng cả lời một lượt trước khi nộp; câu vấp, câu phải lấy hơi giữa chừng, câu người lớn nói như sách thì sửa. (nguồn: Astra)
- [LB-027] Khuôn bảng lời trình duyệt:

  | Câu | Lời | Vai (Kể / Kể, nhại X / X nói) | Từ | Giây | Cụm (*đỏ*) | Nghe (chắc cao / chưa nghe lại; mốc đo hay ước) |
  |---|---|---|---|---|---|---|

  (nguồn: mẫu dày Rửa xe)


## 2. Kiểm nhanh lời (tách sớm, trước khi viết diễn và shot)

- [LB-028] Duyệt lời **tách riêng và sớm**: ngay khi có lớp 1 (truyện, luật, gài–trả, lời; chưa cần vai, shot), in phiếu ý tưởng + lời để duyệt; lời sạch mới làm 1D trở đi. Sửa lời sau khi đã có diễn và shot là làm lại hai lớp sau. (nguồn: Fable)
- [LB-029] Máy kiểm nhanh lời (`skill/chay.py` khi mới có `truyen.json`) soát: số từ 420–460; câu ≤ 22 từ; từ khoá gài có trong câu gài, từ khoá trả có trong câu trả, trả sau gài; nhịp 8 đúng mốc; chữ đỏ 6–12 mỗi phút (90 giây: 9–18 từ); cảm xúc chênh ≥ 8; trùng ≥ 6 từ liền với mẫu. Chỉ sửa đúng câu bị báo, không viết lại cả file; tối đa 3 lần cho một lỗi, không được thì dừng và báo. (nguồn: Fable, Opus)
- [LB-030] Lỗi hay gặp: "gài không trả" → thêm câu trả hoặc bỏ dòng gài; "ngoài 420–460 từ" → cắt hoặc thêm đúng một câu; "chữ đỏ ngoài 6–12" → bỏ từ ở cụm yếu nhất; "không đặt được máy" → dời mốc cho hai người xa nhau hoặc đổi phương vị. (nguồn: Fable)

## 3. 1C+. Duyệt thoại và sub chữ đỏ (gộp vào tin duyệt K2)

- [LB-031] Luật mục này rút từ 2 video mẫu cùng kênh; số đo nằm ở cuối mục. (nguồn: V4 B0_B1_kich_ban dòng 149)
- [LB-032] **Bảng duyệt**, mỗi câu một hàng: câu / lời / **cụm sub** (1–3 chữ, ngắt theo nhịp đọc) / **từ đỏ** / giây ước tính / nhịp. Bảng này đi trong tin duyệt K2, không dừng riêng; làm tiếp 1D. (nguồn: V4 B0_B1_kich_ban dòng 150)
- [LB-033] **Chọn từ đỏ** theo thứ tự ưu tiên: (nguồn: V4 B0_B1_kich_ban dòng 151)
- [LB-034] Ưu tiên 1 · từ khoá luật trong kinh thánh 1A: tô đỏ **mọi lần** xuất hiện để thành mô-típ (mẫu: "thị trường" ×4, "hàng rào" ×6, là tên tập); (nguồn: V4 B0_B1_kich_ban dòng 152)
- [LB-035] Ưu tiên 2 · con số: giá, thời hạn, năm; (nguồn: V4 B0_B1_kich_ban dòng 153)
- [LB-036] Ưu tiên 3 · động từ bước ngoặt (bật tung, trôi đi, dừng hẳn); (nguồn: V4 B0_B1_kich_ban dòng 154)
- [LB-037] Ưu tiên 4 · so sánh nhất (tệ nhất, dốc nhất); (nguồn: V4 B0_B1_kich_ban dòng 155)
- [LB-038] Ưu tiên 5 · đạo cụ quyết định. (nguồn: V4 B0_B1_kich_ban dòng 156)
- [LB-039] KHÔNG tô đỏ đại từ, tên nhân vật, từ cảm thán, hư từ hay cả câu. (nguồn: V4 B0_B1_kich_ban dòng 158)
- [LB-040] **Liều lượng** gồm ba luật ngay dưới. (nguồn: V4 B0_B1_kich_ban dòng 159)
- [LB-041] mỗi cụm sub có tối đa 1 từ đỏ, dài 1–2 chữ, phần còn lại của cụm để trắng ("dám **ngồi xuống**", "đủ **5.000**"); (nguồn: V4 B0_B1_kich_ban dòng 160)
- [LB-042] mật độ 8–10 từ đỏ mỗi phút (mục tiêu; ngưỡng ĐẠT **H9**: 6–12 từ/phút), khoảng 5 giây một từ; (nguồn: V4 B0_B1_kich_ban dòng 161)
- [LB-043] không để 2 từ đỏ cách nhau dưới khoảng 1 giây, trừ cặp đối lập. (nguồn: V4 B0_B1_kich_ban dòng 162)
- [LB-044] **Mỗi từ đỏ là một đỉnh hình:** ở 1D và dope sheet, từ đỏ phải có một khoảnh khắc trên hình (máy đẩy vào, mặt đổi hoặc cử chỉ bật ra), đặt **giữa shot**, không đặt ở vết cắt. (nguồn: V4 B0_B1_kich_ban dòng 163)
- [LB-045] Từ đỏ là động từ: chữ hiện trước hành động 0–300 ms. (nguồn: V4 B0_B1_kich_ban dòng 164)
- [LB-046] Từ đỏ là tên nơi chốn hoặc đạo cụ: hình ra trước, chữ hiện sau 0,5–1,5 giây. (nguồn: V4 B0_B1_kich_ban dòng 165)
- [LB-047] **Whisper bịa chữ và nghe lệch** ("mồi" → "mùi", "đồ" → "đổ", chèn câu quảng cáo): nghe lại khúc lặng, không tin chữ máy; nhờ người dùng nghe lại các từ nghi ngờ trước khi duyệt thoại (nguồn: V4 B0_B1_kich_ban dòng 166)
- [LB-048] Số đo của hai mẫu: 27 và 19 chữ đỏ, mật độ 9,6 và 8,1/phút; khoảng cách trung vị 5,2 và 5,3 s; ở lại trung vị 0,53 s (IQR 0,47–0,77) và 0,80 s (IQR 0,43–1,77). Rơi trong ±0,15 s quanh điểm cắt chỉ 2/27 và 7/19. Lệch giữa chữ đỏ và hành động gần nhất khoảng ±150 ms. (nguồn: V4 luật sub chữ đỏ)
- [LB-049] Kiểu chữ: chữ đỏ dùng chung kiểu với sub trắng (sans đậm, viền đen dày, một dòng), chỉ khác màu; không phóng to, không rung. Vùng sub ở y 0,64–0,72 chiều cao khung. Cụm thường 1–3 chữ giữ 0,3–0,5 s; từ đỏ 0,4–0,8 s; shot giữ hình sự kiện lớn tới khoảng 3 s (H12). (nguồn: V4 luật sub chữ đỏ, bảng H)
- [LB-050] Khuôn `b1/bang_duyet_thoai.json` (`vai`: `K` kể, `K+X` kể nhại X; `*…*` bọc từ đỏ, mỗi cụm tối đa một cặp; `do` = từ đỏ của câu):

  ```json
  {"kq": {"tong_giay": 90.0, "so_cau": 30, "so_tu": 440, "tu_do": 13, "tu_do_moi_phut": 8.7},
   "nhip": {"1": "Hook", "2": "Đời thường + hài"},
   "cau": [{"cau": 1, "nhip": 1, "vai": "K", "loi": "…", "so_tu": 18, "t0": 0.0, "t1": 3.7,
            "cum": [{"cum": "dám", "t0": 0.0}, {"cum": "*ngồi xuống*", "t0": 0.4}], "do": ["ngồi xuống"], "nghe_lai": ""}]}
  ```

  (nguồn: V4 khuôn b1 đọc bởi máy kiểm)


## 4. 1D. Bảng phân cảnh theo câu

- [LB-051] Mỗi câu một khối, gồm đủ các dòng dưới. (nguồn: V4 B0_B1_kich_ban dòng 169)
- [LB-052] **Bối cảnh · khoảnh khắc**: nơi nào, lúc nào (giờ, ánh sáng). (nguồn: V4 B0_B1_kich_ban dòng 170)
- [LB-053] **Hình chứng minh**: mỗi ý trong lời thấy bằng gì. Ví dụ "mua gì thì số tụt": khách quẹt thẻ, thẻ khách `06:00` → `05:30`. (nguồn: V4 B0_B1_kich_ban dòng 171)
- [LB-054] **Trạng thái số**: thẻ hay màn hình của từng người liên quan, đầu câu → cuối câu. (nguồn: V4 B0_B1_kich_ban dòng 172)
- [LB-055] **Đạo cụ và trạng thái**: vật nào, ở đâu, đổi gì (túi gạo đẩy qua quầy, thẻ lật úp). (nguồn: V4 B0_B1_kich_ban dòng 173)
- [LB-056] **Chuyển cảnh vào**: cầu nối khi đổi nơi hay đổi thời điểm: cửa, đi qua, tối sầm, đồng hồ, khớp hình, tiếng nối. Không có cầu nối thì phải ghi lý do. (nguồn: V4 B0_B1_kich_ban dòng 174)
- [LB-057] **Âm thanh**: tiếng động chính (tít máy, tiếng ngáp, gà gáy, côn trùng đêm), nhạc lên hay xuống. (nguồn: V4 B0_B1_kich_ban dòng 175)
- [LB-058] **Shot gợi ý**: 1–3 shot, mỗi shot ghi cỡ cảnh và chủ thể. Bước 6 sẽ chia thành shot chính xác. (nguồn: V4 B0_B1_kich_ban dòng 176)
- [LB-059] **Từ đỏ → đỉnh hình**: mỗi từ đỏ của câu (đã duyệt ở 1C+) có khoảnh khắc nào trên hình (đổi cỡ, đổi mặt, cử chỉ) và đặt ở đâu trong shot. (nguồn: V4 B0_B1_kich_ban dòng 177)
- [LB-060] Khuôn 1D dày của mỗi câu (viết đủ mọi dòng, không gộp):
  - **Bối cảnh, khoảnh khắc:** giờ, ánh sáng + lòng của từng người trong khoảnh khắc này (một câu).
  - **Hình chứng minh:** `cụm chữ trong lời = thấy gì trên hình` cho TỪNG danh từ, động từ, con số; ngăn bằng dấu chấm phẩy; có số stud, tay nào, vật nào khi cần.
  - **Trạng thái:** vật nào: trạng thái đầu câu → cuối câu.
  - **Đạo cụ:** mã vật, đặt ở toạ độ nào hoặc tay nào; vật nào đang ngoài khung và dựng ở đâu.
  - **Chuyển vào:** cầu nối cụ thể (máy ở đâu, cắt vào cái gì).
  - **Âm thanh:** từng tiếng; tiếng bất ngờ ghi giây; nhạc vào/ra.
  - **Shot gợi ý:** cỡ: chủ thể và việc → cỡ: … → …
  - **Từ đỏ → đỉnh hình:** `từ đỏ = khoảnh khắc trên hình`.
  - **VFX:** mã các hiệu ứng của câu.
  - **Sự kiện** `giây`: vật nào đổi `từ → sang` (vì ai làm gì).

  (nguồn: mẫu dày Rửa xe)

- [LB-061] Khuôn `b1/phan_canh.json`, mỗi câu một mục; máy đòi đủ ô H, S, P, C, A, T và đủ 6 ô mỗi vai, ô trống ghi "—":

  ```json
  {"cau": 1, "noi": "SAN", "gio": "sáng, nắng", "H": "cụm = hình; cụm = hình", "S": "trạng thái số, không có thì —",
   "P": "đạo cụ", "C": "chuyển cảnh vào", "A": "âm thanh", "T": "TC … + C …", "R": ["từ đỏ: đỉnh hình"],
   "vai": [{"vai": "Tôi", "vt": "vị trí và hướng", "hd": "walk", "mat": "42·2→22·3 ở \"xích\"", "nhin": "ai/vật", "mieng": "ngậm", "ghi": "ý đồ"}]}
  ```

  `gio` phải chứa một chữ: mờ sáng, sáng, trưa, chiều, 16:00, 17:, hoàng hôn, ngày hội, sầm, đêm, tối, sepia. Đổi nơi thì ô `C` phải có chữ cắt, whip, chuyển hoặc qua. Câu chèn đặc tả vật không có vai thì `T` bắt đầu bằng "ĐT". Cỡ cảnh: ĐT đặc tả, C cận, TC trung cận, TR trung, T toàn. Mọi từ đỏ phải có mặt trong `H` hoặc `R`. `b1/the.json` khai `noi` (mã → tả nơi), `ten` (mã mặt → tên), `ten_cu`, `mat_cam`, `dien_vien`.

  (nguồn: V4 khuôn b1 đọc bởi máy kiểm)


## 5. 1E. Phân vai theo câu

- [LB-062] Mỗi câu một bảng, mỗi nhân vật có mặt trong khung là một hàng, **kể cả người nghe và người nền gần**. Cột: (nguồn: V4 B0_B1_kich_ban dòng 181)
- [LB-063] **Đổ hồ sơ** `python -I -X utf8 tools/ho_so_tap/v4/do_ho_so.py <tap>` sau khi ghi `phan_canh.json`: thẻ Kịch bản, Phân vai, Đạo cụ (HS8). `hd` và `mat` ghi theo `tools/ho_so_tap/v4/HOP_DONG.md`: động tác và mã mặt có thật, cái mới mang ⚠. (nguồn: V4 B0_B1_kich_ban dòng 180)
- [LB-064] **Vai** · **Vị trí và hướng**: đứng hay ngồi ở đâu, quay mặt về ai hay về đâu (dùng tên mốc trong bối cảnh: quầy, ghế, cửa). (nguồn: V4 B0_B1_kich_ban dòng 182)
- [LB-065] **Hành động**: tên động tác **có trong kho**, kèm phần đầu/giữa/cuối nếu dùng đoạn; ⚠ nếu chưa có. (nguồn: V4 B0_B1_kich_ban dòng 183)
- [LB-066] **Mặt**: khoá mặt lúc đầu → khoá lúc cuối, và **điểm chuyển** gắn với chữ nào trong lời (ví dụ "vui → ngạc nhiên ở chữ *chặn*"). (nguồn: V4 B0_B1_kich_ban dòng 184)
- [LB-067] **Nhìn**: nhìn ai hay vật gì. Mắt có nối với shot kế không. (nguồn: V4 B0_B1_kich_ban dòng 185)
- [LB-068] **Miệng**: nói (lớp miệng chạy) · ngậm · ngáp. (nguồn: V4 B0_B1_kich_ban dòng 186)
- [LB-069] **Ghi chú diễn**: ý đồ cảm xúc bằng một câu (ví dụ "ông giấu mệt, cười để bé yên tâm"). (nguồn: V4 B0_B1_kich_ban dòng 187)
- [LB-070] Khuôn dày mỗi vai trong mỗi câu (ba phần, đủ cả người nghe và người nền gần). Đây là khuôn gốc 8 cột; khi nộp dùng 12 cột của VD-200:

  **<Vai>** · `MỐC` (x; z) tả chỗ, hướng @ai → `MỐC2` (x; z) tả chỗ, cuối câu hướng @ai · cầm P <mã>, T <mã hoặc -> · đi t0→t1, vận tốc stud/s (nếu đi)
  Nhìn: đầu câu nhìn đâu, `giây` đổi sang đâu, vì nghe hay thấy gì. Ý: một câu ý đồ cảm xúc.

  | Giây | Chữ | Anim nền + lớp tay | Tay | Thân | Đầu | Mặt | Đà |
  |---|---|---|---|---|---|---|---|

  (nguồn: mẫu dày Rửa xe)

- [LB-071] Bảng giây của mỗi vai có **khoảng một hàng mỗi 0,5–0,9 s** (câu 4–5 s khoảng 6–8 hàng), mỗi hàng neo vào **một chữ** trong lời; hàng đổi mặt và hàng đổi vật phải trùng chữ làm điểm chuyển ở 1B. (nguồn: mẫu dày Rửa xe)
- [LB-072] Cột Anim: động tác nền có thật + các lớp tay dạng `tay_xoay(P, @đích)`, `tay_dua(T, hong)`, `tay_quet(P, từ>tới)`, `tay_can(P, mieng)`, `tay_bop(P, truoc_thap)`, `tay_lac(T, vai)`; P là tay phải, T là tay trái. Nền và lớp tay không được mâu thuẫn với vật đang cầm. (nguồn: mẫu dày Rửa xe)
- [LB-073] Cột Tay nói rõ **tay nào, từ đâu tới đâu, chạm gì**; tay rảnh cũng có việc. Cột Thân ghi độ: cúi, ngả, vặn, ưỡn. Cột Đầu ghi hướng và độ xoay về ai, lý do (nghe tiếng, thấy vật); trái/phải do máy tính từ toạ độ (right = look × up), không đoán. (nguồn: mẫu dày Rửa xe)
- [LB-074] Cột Đà: `lấy đà` ở hàng ngay trước cú chính, `dư đà` ở hàng ngay sau; cú chính để trống. Mỗi cú lớn phải có cả hai. (nguồn: mẫu dày Rửa xe)
- [LB-075] Người nghe và người nền có việc tay và mắt riêng ở mỗi hàng, không đứng im cả câu; phản ứng có lý do nghe hoặc thấy được và tới sau nguyên nhân. (nguồn: mẫu dày Rửa xe)
- [LB-076] Bảng shot dự kiến theo câu (Bước 6 chốt):

  | S | Câu | Giây | Cỡ | Máy (x; z; cao) → nhìn (x; z) | Trong khung | Phải thấy |
  |---|---|---|---|---|---|---|

  Shot phá luật (ví dụ máy cao bất thường) phải có một dòng lý do dưới bảng.

  (nguồn: mẫu dày Rửa xe)

- [LB-077] Đầu file `b1/kich_ban_phan_vai.md` ghi: nguồn giờ (mp3 khoá lời hay giờ ước), ba dòng (bị đe doạ / dừng lướt ở câu 1 / xem đến hết), và câu kết trả lời câu 1 thế nào bằng hình. (nguồn: mẫu dày Rửa xe)
- [LB-078] Viết 1E vào máy bằng `nguon/dien.txt`: mỗi câu ≥ 1 vai; số dòng `S` của câu = ⌈giây câu / 1,7⌉ (SM-130; câu dưới 1,7 giây được 1 shot; câu 4 giây = 3 shot), câu chỉ 1 shot mà dài hơn 1,7 giây là NẶNG (chốt 07/12/2026, hội đồng ép nhịp); mọi lần đổi mặt hoặc động tác gắn vào một chữ. Dòng `C<số> NƠI giờ | H: … | P: … | A: … | C: …`; dòng vai `MÃ mốc>mốc2 nhin=ai : động_tác/mã_mặt/mức ; "neo" động_tác/mã/mức | ý đồ diễn`; dòng `S ["neo"] cỡ chủ_thể góc cao chuyển | lý do`; `*` đầu dòng vai là nhịp thử vai. Có `>` thì phải có động tác đi (walk, chay, chay_hoang, bo_len, step_backward), tốc độ 1,2–16 stud/giây; từ đỏ của câu phải xuất hiện trong H. (nguồn: Opus)

## 6. 1S. Sub nhịp (giọng thật → sub.json, làm TRƯỚC Bước 6)

- [LB-079] **VÀO:** đọc `b1/bang_duyet_thoai.json` (lời đã duyệt: cụm sub, từ đỏ, nhịp); giọng là file mp3 người dùng đưa (kèm `b0/dau_vao/loi_mp3.json`) hoặc bản ElevenLabs bằng khoá do người dùng đặt. (nguồn: V4 B0_B1_kich_ban dòng 291)
- [LB-080] **RA:** ghi `b1/sub.json` (mỗi cụm một dòng: giờ ms, từ đỏ, loại nhịp), `b1/sub.md` (bảng tự chấm 1S) và, chỉ khi đọc bằng ElevenLabs, thư mục `b1/giong_11/`; rồi Pha B: `b1/vfx/dope_sheet_vfx.json` gắn giờ thật, `b1/sfx/am_thanh_b1.json` và `b1/sfx/kich_ban_sfx.md` (1H2). (nguồn: V4 B0_B1_kich_ban dòng 292)
- [LB-081] **ĐẠT:** đạt khi bảng tự chấm 1S đủ 4 dòng ĐẠT: đủ cụm, khớp lời, từ đỏ, tổng giờ lệch ≤ 0,1 s. (nguồn: V4 B0_B1_kich_ban dòng 293)
- [LB-082] **DỪNG:** chạy **Story reel** `python -I -X utf8 tools/story_reel/tao_story_reel.py --phim <thư mục chạy>` ngay sau 1S, trước khi gửi duyệt; ra `b1/story_reel.mp4` (9:16, mỗi câu một thẻ: nơi, HÌNH cần thấy theo cột H, đạo cụ; phụ đề, từ đỏ, giọng thật) và `b1/story_reel.md` (câu thiếu hình = CẢNH BÁO). Có cảnh báo thiếu hình thì bổ sung ô HÌNH của câu trong `phan_canh.json` ngay tại K4 rồi chạy lại `kiem_b1.py`, không quay về K2; không đổi lời. Gửi người dùng story reel cùng bảng sub có giờ và file giọng để nghe thử, chờ duyệt rồi mới làm Bước 6. Lời tự viết mà đổi lời hoặc đọc lại giọng thì làm lại Pha B của 1H2 ngay trong K4. Không có giọng thật thì không qua được K4 (**H5**, vật gốc): bản xem thử HTML vẫn chạy được bằng giờ ước, nhưng mọi giờ phải ghi ĐOÁN. (nguồn: V4 B0_B1_kich_ban dòng 294)
- [LB-083] **BÀN GIAO:** Bước 6 (K9) nhận `sub.json` và bảng SFX; hậu kỳ Bước 9 (K17) sinh phụ đề từ chính file đó. Đổi từ đỏ thì sửa `tu_do` (một từ, hoặc danh sách từ) trong `b1/sub.json` rồi chạy lại máy sinh; không sửa tay ở bản xem, vì sửa ở đó không ghi ngược vào kịch bản. (nguồn: V4 B0_B1_kich_ban dòng 295)
- [LB-084] **Giọng ElevenLabs và mốc giờ từng chữ** · `python -I -X utf8 tools/elevenlabs_sub.py thu|doc|dung <bang_duyet_thoai.json> [--cau 1-3]` · sau khi người dùng duyệt 1C+; `thu` không gọi API, `doc` gọi API (khoá ở biến ELEVENLABS_API_KEY do người dùng đặt) · ra b1/sub.json và b1/giong_11/ (nguồn: V4 B0_B1_kich_ban dòng 297)
- [LB-085] **Sub từ giọng mp3 người dùng đưa** · `python -I -X utf8 tools/tap_phim/sinh_sub.py --phim <thư mục chạy>` · khi có file mp3 và b0/dau_vao/loi_mp3.json, thay cho ElevenLabs · ra b1/sub.json và b1/sub.md (nguồn: V4 B0_B1_kich_ban dòng 298)
- [LB-086] 1C+ chỉ có giây ước tính; layout và dope sheet cần mốc thật (chữ đi trước động tác 0–300 ms, danh từ hiện sau 0,5–1,5 s). Bước này biến lời đã duyệt thành một file thời gian dùng chung cho mọi bước sau. (nguồn: V4 B0_B1_kich_ban dòng 300)
- [LB-087] **TRẠNG THÁI: CHỜ TEST (27/11).** `tools/elevenlabs_sub.py` mới kiểm bằng lệnh `thu` (74 câu, cụm khớp lời) và dữ liệu giả lập 5 câu; **chưa gọi API thật**. Cần: bạn đặt `ELEVENLABS_API_KEY` + chọn `voice_id` → đọc thử `--cau 1-3` → nghe, kiểm model đọc tiếng Việt và mốc giờ → mới đọc cả phim. Chưa test xong thì không chọn nguồn này trên phiếu; giờ ước của 1C+ chỉ để phác thảo, không có giọng thật thì K4 chưa qua và Bước 6 không chạy. Test đạt thì xoá dòng này. (nguồn: V4 B0_B1_kich_ban dòng 302)
- [LB-088] **Đầu vào:** bảng 1C+ đã duyệt (cụm sub, từ đỏ, nhịp). (nguồn: V4 B0_B1_kich_ban dòng 303)
- [LB-089] **Giọng đọc bằng ElevenLabs** (tool `tools/elevenlabs_sub.py`, endpoint `with-timestamps`: trả audio kèm mốc giờ từng ký tự, không cần Whisper): (nguồn: V4 B0_B1_kich_ban dòng 304)
- [LB-090] khoá chỉ đặt ở biến môi trường `ELEVENLABS_API_KEY` (bạn tự đặt; Claude không nhập, không ghi khoá vào file); (nguồn: V4 B0_B1_kich_ban dòng 305)
- [LB-091] giọng, model, khoảng lặng giữa câu ở `tools/elevenlabs_cau_hinh.json`; chọn giọng bằng `python -I -X utf8 tools/elevenlabs_sub.py giong`; (nguồn: V4 B0_B1_kich_ban dòng 306)
- [LB-092] thứ tự: `thu <bang_duyet_thoai.json>` (không gọi API: kiểm cụm khớp lời, đếm ký tự sẽ tính tiền) → bạn đồng ý → `doc <bang> --cau 1-3` nghe thử → `doc <bang>` cả phim; (nguồn: V4 B0_B1_kich_ban dòng 307)
- [LB-093] mỗi câu một lần gọi, cache theo băm lời + giọng + model; chạy lại chỉ đọc câu đã đổi. `dung <bang>` dựng lại `sub.json` từ cache, không tốn tiền. (nguồn: V4 B0_B1_kich_ban dòng 308)
- [LB-094] ra `b1/giong_11/` (cNNN.mp3, narration.mp3, narration.json cùng dạng `giong_capcut_b7.py`) và `b1/sub.json`; tool in luôn bảng tự chấm 1S. (nguồn: V4 B0_B1_kich_ban dòng 309)
- [LB-095] **Giọng mp3 thật (người dùng đưa file, thay cho nhánh ElevenLabs ở trên):** chữ lấy từ `b1/bang_duyet_thoai.json` (lời đã duyệt); giờ lấy theo từng từ Whisper ở `b0/dau_vao/loi_mp3.json` (nghe lại file mp3, chỉ lấy GIỜ, không lấy chữ). Chạy `python -I -X utf8 tools/tap_phim/sinh_sub.py --phim <thư mục chạy>`. Ra `b1/sub.json` và `b1/sub.md` (bảng tự chấm 1S), cùng loại cụm `nhan` / `thoai` như nhánh ElevenLabs. (nguồn: V4 B0_B1_kich_ban dòng 310)
- [LB-096] **Chữ lấy từ lời đã duyệt.** ElevenLabs đọc đúng chuỗi gửi đi, nên mốc giờ khớp chữ; không chép chữ từ máy nghe lại (luật Whisper bịa chữ ở 1C+). (nguồn: V4 B0_B1_kich_ban dòng 311)
- [LB-097] **Ra `<thư mục chạy>/b1/sub.json`**, mỗi cụm một dòng: `cau`, `cum`, `tu_do`, `t0_ms`, `t1_ms`, `t_do_ms` (giờ từ đỏ bắt đầu), `loai` (`nhan` / `thoai` / `phan_ung`), `nhip`. (nguồn: V4 B0_B1_kich_ban dòng 312)
- [LB-098] **Ai đọc file này:** (nguồn: V4 B0_B1_kich_ban dòng 313)
- [LB-099] 6L: mốc dừng lia, đẩy máy đúng chữ đỏ; (nguồn: V4 B0_B1_kich_ban dòng 314)
- [LB-100] 6A: độ dài shot theo độ dài cụm và loại nhịp xem SM-137 (số đo thật ở V3.2: nhấn khoảng 1,0–1,2 s, phản ứng khoảng 1,2 s, mọi loại dồn vào 1,0–1,6 s; không dùng làm cớ kéo shot dài) (chốt 07/12/2026, hội đồng ép nhịp). (nguồn: V4 B0_B1_kich_ban dòng 315)
- [LB-101] 6B: giây đổi mặt, cử chỉ bật ra ở mỗi từ đỏ; (nguồn: V4 B0_B1_kich_ban dòng 316)
- [LB-102] Bước 9: `captions.txt` sinh từ `sub.json`, không gõ lại. (nguồn: V4 B0_B1_kich_ban dòng 317)
- [LB-103] **Đổi lời hoặc đọc lại giọng** thì chạy lại 1S và in shot nào lệch > 0,1 s so với dope sheet. (nguồn: V4 B0_B1_kich_ban dòng 318)
- [LB-104] `loai` tool chỉ tự gán `nhan` (cụm có từ đỏ) / `thoai`; cụm phản ứng thì sửa tay thành `phan_ung` trong `sub.json` trước Bước 6. (nguồn: V4 B0_B1_kich_ban dòng 319)
- [LB-105] Tự chấm 1S có các dòng dưới, mọi dòng phải ĐẠT. (nguồn: V4 B0_B1_kich_ban dòng 322)
- [LB-106] Tự chấm 1S · **Đủ cụm** · ĐẠT khi: Mọi cụm ở 1C+ có `t0_ms` < `t1_ms`; 0 cụm chồng giờ nhau. (nguồn: V4 B0_B1_kich_ban dòng 324)
- [LB-107] Tự chấm 1S · **Khớp lời** · ĐẠT khi: 0 chữ khác lời đã duyệt. (nguồn: V4 B0_B1_kich_ban dòng 325)
- [LB-108] Tự chấm 1S · **Từ đỏ** · ĐẠT khi: Mỗi từ đỏ có `t_do_ms` nằm trong cụm của nó; mật độ theo **H9** (6–12 từ/phút); 2 từ đỏ cách ≥ 1 s (trừ cặp đối lập). (nguồn: V4 B0_B1_kich_ban dòng 326)
- [LB-109] Tự chấm 1S · **Tổng giờ** · ĐẠT khi: Cụm cuối không vượt thời lượng ĐO ĐƯỢC của file giọng thật (ElevenLabs, mp3 hay giọng nhập sẵn đều như nhau) quá 0,1 s. (nguồn: V4 B0_B1_kich_ban dòng 327)
- [LB-110] **Kiểm bàn giao Khối 1** · `python -I -X utf8 tools/tap_phim/kiem_ban_giao.py --phim <thư mục chạy>` · cuối 1S, cả hai nhánh (điều phối tự chạy) · ra LỖI khi sai lược đồ, khác chữ, sub lệch giọng > 0,1 s (nguồn: V4 B0_B1_kich_ban dòng 330)
- [LB-111] **DỪNG:** gửi bảng sub có giờ kèm file giọng để nghe thử; người dùng duyệt rồi mới làm Bước 6. (nguồn: V4 B0_B1_kich_ban dòng 332)
- [LB-112] **Cổng soát câu chữ K2** · trước khi thu giọng, bắt buộc kể cả chế độ tự duyệt: phải có phiếu `b1/soat_cau.md` (cạnh `bang_duyet_thoai.json`) do agent **Opus** soát từng câu tiếng Việt (chính tả, ngữ pháp, từ lạ, câu cụt/tối nghĩa, tự nhiên khi đọc to), khuôn `BĂM LỜI` (sha256 lời theo số câu) / `NGƯỜI SOÁT: opus` / `câu N — NẶNG|NHẸ — lỗi — ĐỀ XUẤT: câu sửa` / `KẾT LUẬN: a NẶNG, b NHẸ`. Còn câu NẶNG, thiếu phiếu, lời đổi sau khi soát (băm lệch) hoặc đếm sai thì KHÔNG sang khâu giọng (`elevenlabs_sub.py doc` chặn; `tools/phim/soat_cau.py --tap <tập>`; mốc `soát câu chữ K2` trong `kiem_moc.py`). 1S chỉ kiểm kỹ thuật (khớp cụm, giờ), không thay soát câu chữ. (nguồn: người dùng 02/12/2026, câu 6 cái loa lọt vì tự duyệt + 1S chỉ kiểm kỹ thuật)

## Luật lời mới 04/12/2026 · hội đồng vibe Rô (logs/hoi_dong_vibe_ro/DE_XUAT.md)

- [LB-115] **Người kể luôn tên Gà (bắt buộc, TR-112).** Xưng "tôi", 11–12 tuổi. Không bắt câu "Tôi tên là"; nếu tự xưng thì ở nhịp ≤3 ("Còn tôi, Gà, là đứa duy nhất…") hoặc người thân gọi "Gà ơi". Tên khác là LỖI, `soat_loi.py` chặn. Thay LB-113. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [LB-116] **Nhịp 2 thế giới hài (TR-114):** ≥3 ví dụ người khác sống dưới luật, có số, ≥1 câu cười, dựng chung một cảnh người nền. Người đọc kiểm. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
- [LB-117] **Câu 1 là luật của cả nơi (TR-113), câu cuối ≤16 tiếng (TR-118), giọng phổ thông, cho dùng "Bạn thấy đấy" và "Hóa ra…", cấm phương ngữ trong lời kể (TR-119).** Máy luật thế giới KB-VR1 trượt ≥2/3 là LỖI, 1/3 là chỉ báo. (nguồn: hội đồng vibe Rô, logs/hoi_dong_vibe_ro/DE_XUAT.md, 04/12/2026)
