# 06 · NĂNG LỰC DIỄN, BÓC TÁCH, TỰ CHẤM, VFX, SFX, KIỂM KÊ, KIỂM MÁY (0b, 1F, 1G, 1H, 1H2, 1I, 1J)

0b làm trước khi viết truyện. 1F, 1G, 1H, 1I, 1J làm sau 1E. 1H2 làm sau 1S. Các luật nói tới vật liệu, hạt, mặt nước của Roblox được giữ vì chúng quyết định cột "mẫu dựng" của kịch bản; bộ này chỉ viết ra, không dựng.

## 1. 0b. Kho năng lực diễn (làm trước khi viết kịch bản)

- [VX-001] Đọc kho trên đĩa (`tools/kho_kit/DongTac.luau`, bộ mặt, kho đạo cụ) và ghi `nang_luc_dien.md`, khoảng 1 trang, đủ các mục dưới. (nguồn: V4 B0_B1_kich_ban dòng 15)
- [VX-002] **Diễn viên** đang có: tên model, dáng (`chuan`, `tre_em`, `hoc_sinh`, `nguoi_gia`), nhóm tuổi mặt. (nguồn: V4 B0_B1_kich_ban dòng 16)
- [VX-003] **Bộ mặt** = **Tuan Face Emoticon** (TFE): đủ **105 mã × 4 nhóm tuổi** (tên mã: `python -I -X utf8 tools/mat_dong/tfe_chung/sinh_ten.py --bang`, dán cả bảng vào `nang_luc_dien.md`; tập mới không cắt bớt mã), `TFE.dat` trả `true`; khoá cũ (`binh_thuong`, `vui`, `buon`, `gian`, `so`, `ngac_nhien`, `met`, `nghi_ngo`, `ngap`) vẫn dùng được. (nguồn: V4 B0_B1_kich_ban dòng 17)
- [VX-004] **Động tác** theo nhóm: đứng, đi, nói và cử chỉ, ngồi ghế, ngáp và mệt, nằm và ngủ. Mỗi động tác ghi tên thật và thời lượng (`P.thoiLuong`). (nguồn: V4 B0_B1_kich_ban dòng 18)
- [VX-005] **Đạo cụ** gắn tay hoặc đổi trạng thái được: thẻ luật, màn hình số, cửa, đèn. (nguồn: V4 B0_B1_kich_ban dòng 19)
- [VX-006] **Giới hạn đã biết**: không nắm tay hai người, không cầm–trao vật giữa hai người, quần áo không có cổ áo vật lý, không có khăn hay khối dính thân. (nguồn: V4 B0_B1_kich_ban dòng 20)
- [VX-007] Không có place sẵn (trường hợp mặc định của bộ này) thì ghi bộ mặc định (R6, sẽ dựng ở Bước 5) và đánh dấu "chưa kiểm". (nguồn: V4 B0_B1_kich_ban dòng 21)
- [VX-008] **Không chép `nang_luc_dien.md` từ tập khác.** Dòng đầu ghi "Đã quét <tên nguồn> <giờ>" hoặc "chưa kiểm". Ghi "chưa kiểm" thì khi sang dựng 5F phải quét bù và chụp lưới động tác thật (cổng cứng `kiem_b5.py` chặn ở cuối Bước 5). (nguồn: V4 B0_B1_kich_ban dòng 22)
- [VX-009] **Đạo cụ gắn ngoài (gấu bông trên balo…) không cần xương hay mặt;** ghi rõ trong mục nhân vật là đạo cụ, không đòi rig (nguồn: V4 B0_B1_kich_ban dòng 23)
- [VX-010] Tên động tác hợp lệ = mọi khoá `D.<tên>` trong `tools/kho_kit/DongTac.luau`, ví dụ walk, chay, step_backward, standing_idle, sitting_idle, sitting_talking, sitting_laughing, sitting_disbelief, sitting_dazed, looking_around, nervously_look_around, lying_down, thinking, acknowledging, hands_forward_gesture, thoughtful_head_shake, thoughtful_head_nod, hard_head_nod, head_nod_yes, dizzy_idle. Chưa có thì ghi `⚠ten_moi` và khai `dong_tac_moi: {ten_moi: {thay, lop, ghi}}`; không thay thầm. (nguồn: Fable, V4 kho động tác)

## 2. 1F. Bóc tách kịch bản

- [VX-011] Danh sách cho Bước 2–5: (nguồn: V4 B0_B1_kich_ban dòng 190)
- [VX-012] **Bối cảnh** và câu dùng nó. (nguồn: V4 B0_B1_kich_ban dòng 191)
- [VX-013] **Diễn viên**: vai chính, phụ, nền, và câu nào. (nguồn: V4 B0_B1_kich_ban dòng 192)
- [VX-014] **Đạo cụ có trạng thái**: các trạng thái và câu đổi. Ghi id mọi món thấy trong khung vào `b1/ds_dao_cu.json` (mảng id). (nguồn: V4 B0_B1_kich_ban dòng 193)
- [VX-015] **Thẻ đạo cụ** `b1/the_dao_cu.json` (mẫu khuôn: `tools/the_dao_cu/tap/gio_ngu_the.py`), mỗi món trong danh sách một thẻ, thiếu một ô là LỖI. Các nhóm ô ở các mã dưới. (nguồn: V4 B0_B1_kich_ban dòng 194)
- [VX-016] chất liệu từng phần theo bảng chuẩn `tools/the_dao_cu/chat_lieu.json`, kèm texture và nguồn. Giấy, ảnh in, đồ ăn: Roblox không có sẵn, phải có ảnh thật. Chữ và SurfaceGui KHÔNG tính là texture; (nguồn: V4 B0_B1_kich_ban dòng 195)
- [VX-017] cỡ thật và độ dày (giấy ≤ 0,03, vải ≤ 0,1 stud); cứng hay mềm và cách làm mềm. Giấy, vải không ghi cứng trừ phần nhỏ có `mem_vi`; (nguồn: V4 B0_B1_kich_ban dòng 196)
- [VX-018] mọi trạng thái (mới, cũ, rách, mở, đã ký…) kèm chữ và hình phải có; câu dùng; shot cận; ảnh mẫu; (nguồn: V4 B0_B1_kich_ban dòng 197)
- [VX-019] mỗi shot chỉ hiện MỘT bản của món (`mot_ban`), bản tĩnh và bản cử động không cùng hiện. (nguồn: V4 B0_B1_kich_ban dòng 198)
- [VX-020] **Học sinh lớp 5 nhìn hình phải hiểu:** món có chữ hoặc số ghi `hieu` (ai, làm gì, còn bao nhiêu: các câu trả lời đúng; ô không hợp thì `khong_co` kèm lý do). Có số thì ghi `so` (câu nào, số gì, về ai, lời nào); hai món nói khác số về cùng một người trong cùng câu, hoặc khác lời thoại, là LỖI. (nguồn: V4 B0_B1_kich_ban dòng 199)
- [VX-021] Duyệt danh sách đạo cụ ở K2, duyệt thẻ kèm ảnh mẫu ở K9, trên thẻ "Đạo cụ" của Hồ sơ tập, gộp vào lần dừng sẵn có; không thêm lần duyệt, không mở Studio. (nguồn: V4 B0_B1_kich_ban dòng 200)
- [VX-022] **Động tác cần**: có sẵn, hay ⚠ kèm cách xử lý đề xuất (thay động tác khác, làm animation mới, hay đổi kịch bản). (nguồn: V4 B0_B1_kich_ban dòng 201)
- [VX-023] **Mặt cần**: theo nhóm tuổi, đã có hay thiếu. (nguồn: V4 B0_B1_kich_ban dòng 202)
- [VX-024] **Âm thanh cần**. (nguồn: V4 B0_B1_kich_ban dòng 203)
- [VX-025] **Việc phải thêm vào thế giới** (đồng hồ treo tường, bảng giá, máy quẹt…). (nguồn: V4 B0_B1_kich_ban dòng 204)
- [VX-026] **Ảnh trong ảnh** (ảnh gia đình, ảnh ba mẹ, ảnh thờ, ảnh kỷ niệm, ảnh trên thẻ): khung nào, ai trong ảnh, chụp ở đâu, câu nào thấy. Người trong ảnh mà kịch bản chưa có thì đề xuất luôn diễn viên (3i). (nguồn: V4 B0_B1_kich_ban dòng 205)
- [VX-027] Một thẻ có các trường: `id, ten, cau[], shot_can[], model[], phan[{ten, khoi, chat_lieu, texture?, day?, nguon, mem_vi?, tuy?}], co[x,y,z], do_cung ("cung"|"mem"), mem_cach?, mem_vi?, trang_thai[{ten, chu[], hinh[{ten,vat}], luc_chay?}], hieu{ai, lam, con}, so?, anh_mau, mot_ban`. (nguồn: V4 mẫu thẻ đạo cụ)
- [VX-028] Chất liệu hay dùng: giấy không có vật liệu sẵn (phải có ảnh thật, dày ≤ 0,03); xấp giấy ≤ 0,3; bìa dùng Cardboard; ảnh in phải có ảnh, ≤ 0,1; vải Fabric/Carpet ≤ 0,1; bao tải Fabric; da thuộc Leather; gỗ Wood/WoodPlanks; tre Wood. Đủ bảng: `tools/the_dao_cu/chat_lieu.json`. Vật liệu ngoài bảng là LỖI. (nguồn: V4 bảng chất liệu)

## 3. 1G. Tự chấm Bước 1 (mọi dòng phải ĐẠT)

- [VX-029] **Lời** · ĐẠT khi: Số từ, giây, câu trung bình, Hook xong trước giây 5, móc mỗi ~25 giây (ngưỡng ở `md/03_LOI.md` mục 1, giữ từ bản 3.1). (nguồn: V4 B0_B1_kich_ban dòng 210)
- [VX-030] **Kiểu mở** · ĐẠT khi: Ghi kiểu A hoặc B. Kiểu B: câu 1 có thật trong nhịp 9–10, câu cuối lặp đúng câu 1, luật vẫn hiện trong 5 giây đầu, câu 1 không lộ lời giải. (nguồn: V4 B0_B1_kich_ban dòng 211)
- [VX-031] **Hài** · ĐẠT khi: Nhịp 2 có 1–2 ví dụ hài đời thường, mỗi cái có hình ở 1D và mặt phản ứng. (nguồn: V4 B0_B1_kich_ban dòng 212)
- [VX-032] **Kinh thánh** · ĐẠT khi: Đủ 6 mục 1A; 0 câu mâu thuẫn kinh thánh (liệt kê từng câu đã đối chiếu). (nguồn: V4 B0_B1_kich_ban dòng 213)
- [VX-033] **Chứng minh** · ĐẠT khi: Mọi danh từ, động từ chính và con số trong lời có hình ở 1D (0 ô trống). (nguồn: V4 B0_B1_kich_ban dòng 214)
- [VX-034] **Số đổi** · ĐẠT khi: Mỗi con số được nhắc hiện trên màn và **đổi** ít nhất 1 lần; có ít nhất 1 giao dịch thấy số giảm ở nhịp 2. (nguồn: V4 B0_B1_kich_ban dòng 215)
- [VX-035] **Khoảnh khắc** · ĐẠT khi: Mọi câu thói quen đã chọn khoảnh khắc hoặc cắt lặp. (nguồn: V4 B0_B1_kich_ban dòng 216)
- [VX-036] **Diễn được** · ĐẠT khi: Mọi hành động ở 1E có trong kho hoặc mang ⚠ có cách xử lý; 0 hành động ngoài kho mà không có ⚠. (nguồn: V4 B0_B1_kich_ban dòng 217)
- [VX-037] **Cảm xúc** · ĐẠT khi: Mỗi câu có mặt cho mọi nhân vật trong khung; người kể ≥ 3 (THỬ) hoặc ≥ 6 (ĐẦY ĐỦ) khoá khác nhau; mỗi lần đổi có điểm chuyển gắn chữ. (nguồn: V4 B0_B1_kich_ban dòng 218)
- [VX-038] **Phản ứng** · ĐẠT khi: Mỗi câu thoại người lớn và mỗi khoảnh khắc lộ luật có ghi mặt người nghe. (nguồn: V4 B0_B1_kich_ban dòng 219)
- [VX-039] **Chuyển cảnh** · ĐẠT khi: Mỗi lần đổi nơi hay đổi thời điểm có cầu nối (hoặc lý do). (nguồn: V4 B0_B1_kich_ban dòng 220)
- [VX-040] **Thoại duyệt** · ĐẠT khi: 1C+ có đủ trong tin duyệt K2; mọi câu có cụm sub. (nguồn: V4 B0_B1_kich_ban dòng 221)
- [VX-041] **Chữ đỏ** · ĐẠT khi: 6–12 từ/phút (**H9**); ≤ 1 từ đỏ/cụm; mỗi từ khoá luật 1A được tô đỏ ≥ 2 lần; mọi từ đỏ có đỉnh hình ở 1D. (nguồn: V4 B0_B1_kich_ban dòng 222)
- [VX-042] **Chốt trước dựng** · ĐẠT khi: Bảng chốt (nội dung ở mã cuối mục này, 1 lần hỏi) đã được người dùng trả lời; 0 vật, chữ hay ảnh còn mơ hồ. (nguồn: V4 B0_B1_kich_ban dòng 223)
- [VX-043] **Máy chấm kịch bản (K3 đóng, không chặn K2)** · ĐẠT khi: `kiem_b1.py --phim <thư mục chạy>` ra 0 `LOI` trên toàn bộ câu duyệt (mục **1J**). Máy bản đầy đủ cần `b6/`, `b2/` nên không chấm ở đây: xem "Cổng sau Bước 6" dưới 1J. (nguồn: V4 B0_B1_kich_ban dòng 224)
- [VX-044] **Kiểm kê** · ĐẠT khi: `kiem_ke.json` có dòng cho mọi vật (mục 1I). Phần "0 vật `truyen` còn là khối trơn" chấm ở cổng sau Bước 2 và Bước 6, không chấm ở đây. (nguồn: V4 B0_B1_kich_ban dòng 225)
- [VX-045] Tự kiểm thêm: người xem lần đầu có nói được điều gì đang bị đe doạ không? Bí mật gài sớm có được trả lời không? Câu cuối có lặp hay lật nghĩa câu 1 không? (Bộ câu hỏi giữ từ bản 3.1.) (nguồn: V4 B0_B1_kich_ban dòng 227)
- [VX-046] **DỪNG:** gửi người dùng bảng lời (câu / lời / số từ / giây / nhịp / mốc %), ba dòng (điều gì bị đe doạ / vì sao dừng lướt ở câu 1 / vì sao xem đến hết), và 1A–1G. Bản HTML của tập phải có thẻ duyệt kịch bản (mỗi câu một thẻ: lời, hình, số, bảng diễn), để người dùng duyệt từng câu. (nguồn: V4 B0_B1_kich_ban dòng 229)
- [VX-047] **Dòng "Con số có lý do":** mọi con số trong truyện (nợ giờ, giá, mốc giờ) phải có lý do nằm trong truyện; kiểm trước khi đăng artifact (lý do: agent tự thêm nợ giờ 16:00 không có lý do) (nguồn: V4 B0_B1_kich_ban dòng 230)
- [VX-048] **Bảng chốt trước dựng** liệt kê mọi chỗ mơ hồ, hỏi một lần: mỗi vật làm bằng gì, lấy mẫu nào hay tự dựng; chữ hay số trên biển ở từng câu; mỗi ảnh treo là ảnh gì và ai cung cấp; con vật hiện cả thân hay chỉ hiện bóng; ai cầm vật gì suốt phim; vật nào gãy hay đổi, đổi lúc nào. (nguồn: V4 cổng kiểm sớm)

## 4. 1H. Kịch bản VFX

- [VX-049] Làm sau 1G và trước khi dựng bất kỳ hiệu ứng nào. Rà mọi câu có va chạm nước/đất, vật vỡ, sinh vật lớn xuất hiện, khói/mùi, sợi đứt: mỗi câu như thế phải có VFX hoặc ghi rõ "cố ý không VFX" kèm lý do. (nguồn: V4 B0_B1_kich_ban dòng 233)
- [VX-050] **Sinh kịch bản VFX và dope sheet VFX** · `python -I -X utf8 tools/tap_phim/sinh_vfx.py --phim <thư mục chạy>` · 1H; chạy lại khi đổi lời và khi có giờ thật; dữ liệu viết ở `b1/vfx/vfx.json` (khuôn: `--mau`) · ra b1/vfx/kich_ban_vfx.md và b1/vfx/dope_sheet_vfx.json (nguồn: V4 B0_B1_kich_ban dòng 87)
- [VX-051] **Mô tả mỗi hiệu ứng** (một dòng = một track): loại · mẫu dựng · **nguồn phát** (gắn vào xương nào: gót = đáy Left/Right Leg, Head, Torso, ngọn cần; hay đạo cụ/vật nào; hay điểm cố định trên mặt nước) · hướng · cỡ (stud) · màu (RGB) · số lượng (Emit n mỗi khoá / Rate) · giây và frame bắt đầu/kết thúc · khoá (frame có lệnh). (nguồn: V4 B0_B1_kich_ban dòng 234)
- [VX-052] **Phân vai bắt buộc:** *sinh* = ai/vật gì gây ra (cá quẫy, khách vẩy xô, bố đóng cửa); *phản ứng* = ai phản ứng, động tác gì, lúc nào. Người biết trước phản ứng **trước** frame chạm 3–4 frame (lead); người bất ngờ phản ứng **sau** 4–6 frame; người "không sợ" thì **không** phản ứng (cài → trả phải đối hình: cùng màu nước, cùng cỡ giọt). (nguồn: V4 B0_B1_kich_ban dòng 235)
- [VX-053] **Nhóm:** N nước (tia, giọt, gợn vòng, bọt), K kéo lê (vệt hằn, khói bụi, bụi chân chạy), B bọt/particle (sủi bọt, khói thơm, ánh, sương, mảnh vỡ, sợi đứt), Q sinh vật lớn xuất hiện (bóng dưới nước, trồi, thác chảy khỏi thân, nuốt, chìm). (nguồn: V4 B0_B1_kich_ban dòng 236)
- [VX-054] **Cách làm trong Roblox:** hạt = ParticleEmitter Rate 0 + `:Emit(n)` đúng khoá; chảy = Rate trong cửa sổ track; vệt hằn = Part mỏng 0,05 kéo dài theo gót (2 vệt song song); gợn = vòng đoạn Part tween theo giờ; vệt bay = Trail + Beam tĩnh cho ảnh; ánh = PointLight. Thứ phải **khớp hệt khi quay lại** (gợn, vệt hằn, sóng, ánh) làm **tất định theo giờ phim**, không `task.wait`, không ngẫu nhiên. (nguồn: V4 B0_B1_kich_ban dòng 237)
- [VX-055] **Dope sheet VFX:** file riêng `dope_sheet_vfx.json`, mỗi hiệu ứng một track `VFX_<id>` có `shot, tu, den, tu_f, den_f, khoa[], nguon, sinh, phan_ung, mau`; giờ **theo câu** (giây tính từ đầu câu, `shot` ghi tạm `c<câu>`); sau Bước 6 mới đổi `shot` sang mã thật và lấy giờ từ dope sheet diễn của Bước 6, không gõ tay (xem "Hai pha giờ" dưới 1H2). Một nguồn dữ liệu (`b1/vfx/vfx.json`, đọc bởi `sinh_vfx.py`) sinh cả kịch bản VFX (.md) lẫn dope sheet; script kiểm in `LOI` khi shot/giờ/khoá lệch (phải rỗng). Bản xem HTML phải hiện mục VFX đọc thẳng từ dope sheet này (bản 32 cũ: tool `tao_artifact_kich_ban.py`, không dùng ở bộ này). (nguồn: V4 B0_B1_kich_ban dòng 238)
- [VX-056] **Ảnh tham khảo duyệt TRƯỚC:** mỗi nhóm 2–3 ảnh, ghép lưới ~800 px (`vfx/refs/`), soát trước rồi gửi người dùng. **DỪNG chờ duyệt, chưa dựng.** Không có ảnh thì tả bằng chữ: hình dạng, màu RGB, cỡ stud, thời gian sống. (nguồn: V4 B0_B1_kich_ban dòng 239)
- [VX-057] **Nước và VFX nước (27/11).** Nước thật có thể là Terrain (y ≈ −2), không phải part `Dat.Nuoc`: neo theo mặt nước đo bằng tia. Camera không thấy nước thì dừng báo, không làm animation dưới nước (37.1: 0/153 tia chạm nước). (nguồn: V4 B0_B1_kich_ban dòng 241)
- [VX-058] Khuôn `b1/vfx/vfx.json` (máy in lại bằng `--mau`); mọi ô bắt buộc trừ `ghi`; `tu`, `den`, giờ khoá = giây từ đầu câu, `"het"` = hết câu; 30 khung/giây:

  ```json
  {"nhom": {"N": "Nước"}, "mau": {"M1": ["Tia nước", "ParticleEmitter Rate 120 …"]},
   "vfx": [{"id": "N1", "nhom": "N", "cau": 1, "tu": 0, "den": "het", "loai": "vòi xịt", "mau": ["M1"], "nguon": "đầu vòi", "huong": "chéo xuống", "co": "4 stud",
            "mau_sac": "(225,242,255)", "so": "Rate 120", "sinh": "Tôi xịt", "phan_ung": "không ai", "khoa": [[0, "bật M1"]], "ghi": ""}],
   "khong_vfx": {"3": "lý do cố ý không VFX"}}
  ```

  (nguồn: V4 khuôn máy sinh VFX)


## 5. 1H2. Kịch bản SFX

- [VX-059] Làm ngay sau 1H và sau 1S (cần giờ giọng thật), ngay trong K4. VFX là thấy, SFX là nghe, nên hai bên phải khớp nhau. (nguồn: V4 B0_B1_kich_ban dòng 245)
- [VX-060] **Sinh kịch bản SFX và bảng cue** · `python -I -X utf8 tools/tap_phim/sinh_sfx.py --phim <thư mục chạy>` · 1H2, sau 1S; dữ liệu viết ở `b1/sfx/sfx.json` (khuôn: `--mau`); in LOI, phải 0 · ra b1/sfx/kich_ban_sfx.md và b1/sfx/am_thanh_b1.json (nguồn: V4 B0_B1_kich_ban dòng 88)
- [VX-061] **Một nguồn:** `<thư mục chạy>/b1/sfx/sfx.json`, `sinh_sfx.py` đọc nó rồi sinh `kich_ban_sfx.md` (bảng người đọc) + `am_thanh_b1.json` (đúng khuôn cue ở cuối mục này, rút từ schema v3_1; `trang_thai: de_xuat`). Mỗi cue: mã · câu · giây · dài · loại (`nhac` / `nen` / `sfx` / `foley` / `tho`) · mô tả · `tu_khoa` tiếng Anh (để tìm kho ở B9) · âm lượng · lặp · `vfx` đi cùng · vì sao có tiếng. (nguồn: V4 B0_B1_kich_ban dòng 246)
- [VX-062] **Nguồn ý:** cột Âm thanh 1D + mọi track VFX 1H + từ đỏ 1C+. Giờ đặt theo giờ giọng thật của 1S (xem `b1/sub.json`: mốc câu, mốc từ đỏ, hoặc mốc `tu` của track VFX); sau B6 đổi `shot` sang mã shot thật và chạy lại (Pha C dưới). (nguồn: V4 B0_B1_kich_ban dòng 247)
- [VX-063] **Nhạc nền:** chia khúc theo đường cảm xúc 1B (vào, căng, lật, kết); **khoảng lặng có chủ ý ghi rõ giây** (ví dụ "nhạc tắt" lúc bị xúc phạm, lặng trước cú hài). Nền không khí (`nen`) chạy suốt để không có khoảng chết. (nguồn: V4 B0_B1_kich_ban dòng 248)
- [VX-064] **Máy kiểm trong `sinh_sfx.py` (in `LOI`, phải 0):** mọi track VFX có ≥ 1 SFX nằm trong cửa sổ của nó (−0,35 s … +0,05 s) hoặc ghi lý do ở `khong_sfx`; mọi câu 1D có ghi âm thì có cue ("lặng" là cue hợp lệ); dài > 0; từ khoá tiếng Anh thường. Tiếng "nhấn" đặt đúng giây từ đỏ. (nguồn: V4 B0_B1_kich_ban dòng 249)
- [VX-065] **DỪNG duyệt (K4):** gửi lưới VFX đã gắn giờ + bảng SFX (`kich_ban_sfx.md`). Người dùng chốt thì đổi `trang_thai` thành `da_duyet`; Bước 6B (`boc_am_thanh.py`) và Bước 9 dùng file này, không soạn lại. (nguồn: V4 B0_B1_kich_ban dòng 250)
- [VX-066] **Chưa làm ở B1:** chưa tìm hay tải file âm (B9 tìm theo `tu_khoa`, thiếu file thì báo). Muốn nghe thử sớm thì ghép nháp giọng mp3 + tiếng có sẵn trong repo, không tải từ ngoài. (nguồn: V4 B0_B1_kich_ban dòng 251)
- [VX-067] **Hai pha giờ (1H và 1H2 tách theo dữ liệu có sẵn):** (nguồn: V4 B0_B1_kich_ban dòng 252)
- [VX-068] **Pha A, theo câu (làm trong Bước 1, trước 1S):** 1H ra track VFX với giờ tính từ đầu câu và `shot` tạm `c<câu>`; chưa cần giọng, chưa cần layout. 1H2 chưa làm. (nguồn: V4 B0_B1_kich_ban dòng 253)
- [VX-069] **Pha B, giờ thật (làm ngay trong K4, sau 1S):** có giờ giọng thật thì chạy lại `sinh_vfx.py` để gắn giờ cụm cho VFX, và chạy `sinh_sfx.py` để làm 1H2 (SFX cần giờ này). Duyệt lưới VFX và bảng SFX trong một cổng DỪNG, trước Bước 2. (nguồn: V4 B0_B1_kich_ban dòng 254)
- [VX-070] **Pha C, shot thật (làm ngay trong K9, sau khi cắt shot):** đổi `shot` tạm `c<câu>` sang mã shot thật, lấy giờ từ dope sheet diễn; chạy lại hai tool, `LOI` phải 0. (nguồn: V4 B0_B1_kich_ban dòng 255)
- [VX-071] Khuôn `b1/sfx/sfx.json`: `moc` = dau | do | cuoi | vfx | số giây; `lech` giây cộng thêm; nhạc để `dai` null thì kéo tới `het` = [câu, dau|cuoi], không ghi `het` thì tới khúc nhạc kế hoặc hết phim:

  ```json
  {"cue": [{"id": "S01", "cau": 1, "moc": "dau", "lech": 0, "dai": 1.2, "loai": "foley", "mo_ta": "vòi nước xịt", "tu_khoa": "water hose spray",
            "am_luong": 0.5, "lap": false, "y_cam_xuc": "mở phim", "vfx": "N1"}], "khong_sfx": {"N2": "lý do"}}
  ```

  (nguồn: V4 khuôn máy sinh SFX)

- [VX-072] Trường một cue đầu ra: `id, shot, cau, bat_dau` (giây trục phim), `dai, loai` (sfx tiếng luật/tít/chuông · nen không khí · nhac · tho giọng người không lời: ngáp, thở dài, cười · foley vật chạm), `mo_ta` tiếng Việt, `tu_khoa` tiếng Anh, `am_luong` 0..1 (0 = lặng hoặc cắt nhạc), `lap, y_cam_xuc, ghep, asset`. Tiếng luật (lúc số đổi) phải to rõ. Đầu file: `trang_thai` de_xuat → da_duyet (người dùng) → da_gan; `shot_khong_cue` phải rỗng. Lời dẫn và thoại không nằm trong bảng cue. (nguồn: V4 khuôn cue âm thanh)

## 6. 1I. Bảng kiểm kê đạo cụ và khối xám

- [VX-073] Lý do: khoảng 74 trên 110 lỗi ngày 26/11 là lời → hình, khối xám và đạo cụ mơ hồ. Không có bảng kiểm kê nên nhiều khối xám ở các cảnh sau không được thay bằng đồ thật hay thêm texture. (nguồn: V4 B0_B1_kich_ban dòng 258)
- [VX-074] **Bảng kiểm kê** `<thư mục chạy>/b1/kiem_ke.json`, lập ngay sau 1F, mỗi vật một dòng (đạo cụ có trạng thái, biển, vật giữ chỗ, ảnh treo): id · loại (`truyen` / `cau_tao` / `nen`) · câu và shot dùng · khối xám giữ chỗ (tên part) · phương án thay (asset id, mẫu trong `BTV32_VoMau`, hoặc tự dựng + texture gì) · trạng thái (`CHUA` / `DANG` / `XONG`) · bằng chứng (ảnh `to_tinh` hoặc số đo) · người làm. (nguồn: V4 B0_B1_kich_ban dòng 259)
- [VX-075] **Khối xám còn hiện trong khung mà không có dòng kiểm kê là LỖI.** Vật cấu tạo (dây, phao, sóng, bọt, vạch) ghi loại `cau_tao`: không cần đồ thật nhưng phải có màu và vật liệu. (nguồn: V4 B0_B1_kich_ban dòng 260)
- [VX-076] **Máy kiểm kịch bản đầy đủ** (đọc `b6/`, `b2/`). Chạy sau Bước 6 (cổng sau B6 và nhập về), không dùng ở cuối Bước 1: `kiem_kich_ban.py --phim <thư mục chạy> --den GIAY` (thư mục tools/kiem_kich_ban), 5 lượt: đủ ô · tham chiếu chéo · liên tục · hình học · hồi quy lời → hình. Ở cuối Bước 1, 1G ghi ĐẠT khi `kiem_b1.py` (mục 1J) ra 0 `LOI`; cổng sau B6 ghi ĐẠT khi `kiem_kich_ban.py` ra 0 `LOI` (`CB` là cảnh báo cho người xem). Lượt 5b: agent đọc mù, không xem kết luận của máy. Mỗi lỗi người dùng báo thêm một luật quét vào máy và một dòng vào `so_sanh_nguoi_dung.md`. (nguồn: V4 B0_B1_kich_ban dòng 262)
- [VX-077] Kết quả thử BẢO TEST V3.2 (câu 1–10): máy bắt 8/9 lỗi đạo cụ, biển, cá. Lượt liên tục và hình học chỉ bắt được cảnh báo (CB) khi dữ liệu có kích thước đạo cụ, thẻ bối cảnh và preset ánh sáng: sinh bằng (Chạy sau Bước 6, vì tool đọc `b6/`) `sinh_du_lieu.py` (thư mục tools/kiem_ke) ra `b1/kiem_ke.json`, `b1/danh_muc_dao_cu.json` (kích thước, 1 stud ≈ 28 cm), `b1/the_boi_canh.json` (vùng cảnh, giờ, preset); người phải duyệt các trường `duyet:false`. Đưa các cột này vào 1D, 1E để lần sau người viết kịch bản điền thẳng, không sinh ngược. (nguồn: V4 B0_B1_kich_ban dòng 263)
- [VX-078] **Một nguồn dữ liệu:** mọi thay đổi ở bản xem hay bản dựng phải ghi ngược vào dữ liệu (ShotList, layout, dope sheet hoặc `kiem_ke.json`), không để chỉ nằm trong một script áp dụng như `ap_dung.luau`. (nguồn: V4 B0_B1_kich_ban dòng 264)
- [VX-079] Khuôn một dòng trong mảng `vat` của `b1/kiem_ke.json`: `{"id","loai":"truyen|cau_tao|nen","cau":"1,5,7","mo_ta","khoi_xam":"tên khối trên mặt bằng","phuong_an","trang_thai":"CHUA|DANG|XONG","bang_chung","nguoi_lam"}`. (nguồn: V4 khuôn kiểm kê)
- [VX-102] **Đạo cụ có hoạt cảnh theo câu: khoá `chuyen`** (07/12, lỗi hệ thống 4 của phép thử Bóng bay: "bóng bay vút lên trời" và "nặng như bao cát, ghì sát đất" chỉ ra hộp đứng yên). Lời tả đạo cụ **chuyển động** (bay lên, rơi, trĩu, bị kéo theo ai) thì món trong `nguon/dao_cu.json` phải có ô `chuyen` = `{trạng thái: "kiểu tham=số …"}`, trạng thái là khoá trong `tt` (cột 4 của sổ); giờ bắt đầu = mốc chữ `câu@chữ` của dòng sổ mở trạng thái đó. Ba kiểu (`tools/phim/dao_cu_chuyen.py`, một nguồn):
  - `bay_len cao= giay= troi= xoay= an_sau=`: rời chỗ đang ở (vai, tay, mặt bằng) vút lên, nhanh dần; bay xong thì ẩn. Mặc định cao 16 stud, 1,4 s.
  - `trieu_xuong ha= giay= nay= lac= chu_ky= ngoai= ep=`: trĩu xuống chỗ đang bám (thường là vai), rơi nặng có nảy rồi đè, lắc chậm. Mặc định `ha=-1`: máy tự tính theo dáng người để đáy vật chạm đỉnh vai rồi ép thêm `ep` (0,3 stud), lệch ngang vừa đủ không chạm đầu; `ha ≥ 0` thì hạ đúng chừng đó. Không tự đặt `ha` cố định cho vật gắn vai (thử 07/12: ha cố định làm bóng lúc che mặt, lúc lơ lửng ngang đầu).
  - `theo_vai:<VAI> ben=vai_trai|vai_phai|tay_trai|tay_phai`: bám người đó, thay ô chỗ của sổ.
  Ví dụ: `"chuyen": {"bay": "bay_len cao=16 giay=1.4", "xam": "trieu_xuong ha=1.1 giay=0.6"}`. Món có `chuyen` thì sổ lái cả hiện/ẩn: dòng nơi `NGOAI` hay chỗ "ngoài khung / chưa có" thì khối ẩn (không còn hộp đứng sai chỗ ở câu chưa có hoặc đã bay mất). `dao_cu.py` soát ô (kiểu, tham, trạng thái có trong `tt`) và ghi `chuyen` vào mọi dòng `dao_cu/so_trang_thai.json` của món; `dope_sheet.py` mang `chuyen` vào mục đạo cụ của shot; `thu_vai.theo_nguoi` dời khối theo khoá, nên thử vai, phát thử, chụp, quay (`phat_thu.js`) cùng thấy. Test: `tools/phim/tests/test_dao_cu_chuyen.py`. Dáng người (khom, ghì) vẫn là việc của Phân vai, khoá này chỉ lo vật.

## 7. 1J. Kiểm máy sau Bước 1

- [VX-080] **VÀO:** đọc `b1/phan_canh.json`, `b1/the.json`, `b1/bang_duyet_thoai.json` (K2 đã ghi). (nguồn: V4 B0_B1_kich_ban dòng 267)
- [VX-081] **RA:** ghi báo cáo `logs/kiem_kich_ban/<phim>_b1.md` và `logs/kiem_kich_ban/<phim>_b1.json` (mã thoát 1 nếu có LOI). (nguồn: V4 B0_B1_kich_ban dòng 268)
- [VX-082] **ĐẠT:** đạt khi máy kịch bản Bước 1 ra 0 LOI và mọi CB có một dòng lý do; K3 tự tick hàng "Máy chấm kịch bản" của 1G bằng đúng báo cáo này. (nguồn: V4 B0_B1_kich_ban dòng 269)
- [VX-083] **DỪNG:** còn LOI thì sửa, hoặc quay lui về K2, số lượt theo **H5**; hết lượt thì H5 quyết (chờ người dùng chốt, hoặc ghi nợ ở Tự động); 0 LOI thì không dừng, đi tiếp 1S. (nguồn: V4 B0_B1_kich_ban dòng 270)
- [VX-084] **BÀN GIAO:** 1S (K4) nhận bản kịch bản đã qua máy; mọi CB còn lại chuyển cho người dùng xem ở 1G. (nguồn: V4 B0_B1_kich_ban dòng 271)
- [VX-085] **Máy kiểm kịch bản Bước 1** `python -I -X utf8 tools/kiem_kich_ban/kiem_b1.py --phim <thư mục chạy>`, chạy từ gốc bộ V4.2, sau 1G, trước khi gửi duyệt; mã thoát 1 nếu có LOI; ra `logs/kiem_kich_ban/<phim>_b1.md` và `logs/kiem_kich_ban/<phim>_b1.json`. (nguồn: V4 B0_B1_kich_ban dòng 273)
- [VX-086] Nguyên tắc Lauren: **kiểm chứng trước khi tin, luật nào đo được thì để máy đo và in ĐỎ/XANH**; chữ chỉ để người đọc. Chạy sau 1G, trước khi mở Studio và trước khi gửi bạn duyệt. Lệnh cuối Bước 1: `kiem_b1.py --phim <thư mục chạy>` (chạy bằng python -I -X utf8 từ gốc dự án, thư mục tools/kiem_kich_ban; đọc `b1/phan_canh.json`, `the.json`, `bang_duyet_thoai.json`, không mở Studio, không cần `b6/`). Ra `logs/kiem_kich_ban/<phim>_b1.md` + `.json`, mã thoát 1 nếu có `LOI`. Phạm vi B1: L1, L2, L3, L5 theo câu; L4 hình học chưa làm được nên ghi 1 dòng `CB`. Bản đầy đủ `kiem_kich_ban.py --den GIAY` chạy ở cổng sau B6 (dưới). **ĐỎ = `LOI`, phải sửa; VÀNG = `CB`, mắt người xem; XANH = 0 LOI.** (nguồn: V4 B0_B1_kich_ban dòng 275)
- [VX-087] Lượt 1 · **L1 Đủ ô** — hỏi: Mỗi câu, mỗi shot có đủ dữ liệu không. Tiêu chí: `L1.thieu_nguon` shot có trong dope sheet, cat_shot, ShotList · `L1.gio_ho`/`L1.gio_lech` giờ liền mạch, dope khớp cat_shot · `L1.thieu_o` mặt, anim, nhịp · `L1.anim_dai` anim không dài hơn shot · `L1.thieu_cau` câu có trong phan_canh. **ĐẠT khi:** 0 LOI. (nguồn: V4 B0_B1_kich_ban dòng 276)
- [VX-088] Lượt 2 · **L2 Tham chiếu chéo** — hỏi: Cái gọi tên có tồn tại không. Tiêu chí: `L2.canh_la` cảnh có trong the.json · `L2.mat_ngoai_kho`, `L2.mat_cam` mặt trong kho và không bị cấm · `L2.specs_sai_cau` anim trỏ đúng câu · `L2.phai_thay_vang`, `L2.phai_thay_bi_cat` vật phải thấy có trong dope sheet và không nằm trong cat. **ĐẠT khi:** 0 LOI. (nguồn: V4 B0_B1_kich_ban dòng 277)
- [VX-089] Lượt 3 · **L3 Liên tục** — hỏi: Giữa hai shot có đứt không. Tiêu chí: `L3.so_nhay_khong_tieng` số đổi phải có âm cue · `L3.anh_sang_doi_giua_shot` cùng câu không đổi preset · `L3.dich_chuyen` ≤ 20 stud/s (vượt là CB) · `L3.anh_sang_lech_gio` giờ câu khớp preset. **ĐẠT khi:** 0 LOI; mọi CB có ghi lý do. (nguồn: V4 B0_B1_kich_ban dòng 278)
- [VX-090] Lượt 4 · **L4 Hình học** — hỏi: Người, máy, vật có chỗ đứng thật không. Tiêu chí: `L4.may_trong_khoi`, `L4.may_trong_nguoi` (máy cách chủ thể ≥ 1 stud), `L4.may_nhin_sat` (điểm ngắm ≥ 1 stud) · `L4.hai_nguoi_chong`, `L4.nguoi_trong_khoi`, `L4.chu_the_ngoai_canh`, `L4.may_qua_xa` (≤ 90 stud), `L4.co_dao_cu_la`. **ĐẠT khi:** 0 LOI; mọi CB có ghi lý do. (nguồn: V4 B0_B1_kich_ban dòng 279)
- [VX-091] Lượt 5 · **L5 Hồi quy** — hỏi: Lỗi cũ có quay lại không. Tiêu chí: mỗi lỗi người dùng đã báo thành một luật quét (`L5.*`), ví dụ `L5.vat_khong_thay`; thêm luật mới vào máy và một dòng vào `so_sanh_nguoi_dung.md`. **ĐẠT khi:** 0 LOI. (nguồn: V4 B0_B1_kich_ban dòng 280)
- [VX-092] **Lượt 5b (agent đọc mù):** ở K3 một agent Sonnet đọc bảng 1D, 1E theo câu (chưa có dope sheet; phần theo shot làm ở K10) **không xem kết luận của máy**, liệt kê chỗ lời không ra hình. Đối chiếu với L1–L5: chỗ máy sót thì thành luật mới ở L5. (nguồn: V4 B0_B1_kich_ban dòng 282)
- [VX-093] **Cách chạy:** chạy cả 5 lượt; lượt nào ĐỎ thì sửa nguồn dữ liệu (không sửa báo cáo) rồi chạy lại từ lượt đó. Số lượt và lúc hết lượt: **H5**. (nguồn: V4 B0_B1_kich_ban dòng 283)
- [VX-094] **Lời do người dùng đưa** (lối kịch bản chữ có sẵn): luật về lời thành cảnh báo `CB`, máy không đòi sửa chữ; luật hình (ô, nơi, mặt, đạo cụ) vẫn là `LOI`. (nguồn: V4 B0_B1_kich_ban dòng 284)
- [VX-095] **Điều kiện ghi ĐẠT 1G:** hàng "Máy chấm kịch bản" chỉ tick khi báo cáo `kiem_b1.py` mới nhất ra 0 `LOI` và mọi `CB` có một dòng lý do. Một lệnh, một báo cáo, không tick bằng tay. (nguồn: V4 B0_B1_kich_ban dòng 285)
- [VX-096] **Cổng sau Bước 1S (dời từ 1G):** hàng "Kịch bản SFX" chỉ chấm sau 1S, cùng lúc duyệt lưới VFX: `sinh_sfx.py` ra 0 `LOI`; mọi track VFX có SFX đi cùng hoặc lý do; khoảng lặng nhạc có ghi giây; bảng SFX đã được người dùng duyệt cùng lưới VFX (mục **1H2**). (nguồn: V4 B0_B1_kich_ban dòng 286)
- [VX-097] **Cổng sau Bước 6 (dời từ 1G):** `kiem_kich_ban.py --den GIAY` ra 0 `LOI` trên toàn bộ câu (cần `b6/`, `b2/`). Phần `kiem_ke.py` (0 vật `truyen` còn là khối trơn trong shot dùng nó, 0 vật hiện mà không có dòng kiểm kê, mục 1I) chỉ chạy khi sang dựng Studio. (nguồn: V4 B0_B1_kich_ban dòng 287)
- [VX-098] **Chưa có máy đo (người xem, không tick được):** nhịp hài có buồn cười không; mặt phản ứng có đúng tâm trạng không; hook có dừng lướt không. Các mục này ở 1G, người duyệt. (nguồn: V4 B0_B1_kich_ban dòng 288)

## 8. Bảng 2: cue tiếng 1.4, VFX 3.4, hạt thật

- [VX-099] **Khâu 1.4 `am_tam` (cue tiếng mức câu):** sau lời khoá, lập `am_vfx/sfx.json` mức cue (loại, giờ theo câu, chưa cần file âm) để animatic 2.3 phát có tiếng đúng nhịp. Máy soát duy nhất là "mọi cue có giờ trong câu" (trong skill kịch bản); **THIẾU** cửa `chay_khau.py am_tam` và máy soát riêng. Giờ cue là ĐOÁN tới khi có giọng thật (KC-040). (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
- [VX-100] **Khâu 3.4 `am_vfx` (VFX và tiếng đủ):** sau khoá nhịp, đổi `shot` tạm `c<câu>` sang mã shot thật (pha C, VX-070), bổ sung `am_vfx/sfx.json` đủ và `dope_sheet_vfx.json`; `tools/phim/tra_kho_vfx.py` chọn mã VFX từ kho và chỉ BÁO. Phần cue tiếng đã làm ở 1.4, 3.4 không viết lại. (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
- [VX-101] **Hạt thật THIẾU:** hiệu ứng hạt thật (ParticleEmitter, bước 25) và ánh sáng (bước 26) chưa có ở three.js; trong phát thử VFX chỉ là khối giữ chỗ theo kho. Ghi ở khung nét đứt "Hoàn thiện" của sơ đồ, thêm sau 20 s, và không được ghi ĐẠT. (nguồn: kế hoạch sắp lại khâu 29 bước, Task 21)
