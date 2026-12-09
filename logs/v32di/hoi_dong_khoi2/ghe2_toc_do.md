# Ghế 2 · Tốc độ, token, mức tự động: K1 "vẽ truyện tranh" V3.2_Di so với V4.2 (09/12/2026)

## Số đo thật, cùng đơn vị (mỗi 10 s phim)
| | V3.2_Di K1 (Bóng bay T9: 30 s, 12 shot) | V4.2 các khâu tương ứng (Rửa xe Đ1: 14,3 s, 6 shot) |
|---|---|---|
| Phút | 5,4 → **1,8/10 s** (0,45/shot) | ≈ 51 → **≈ 36/10 s** (≈ 8,5/shot) |
| Token tổng (gồm đọc cache) | 4,6M → **1,5M/10 s** | ≈ 34,8M → **≈ 24M/10 s** |
| Token ra | 26,9k → 9k/10 s | ≈ 239k → ≈ 167k/10 s |

- Nguồn: V3 `logs/v32di/ket_qua_thu_2.md:14,31` + `logs/v32di/timing.jsonl` (token tính từ transcript phiên 4b4c8405). V4 `tap_rua_xe_d1/timing.jsonl` + transcript 7a8a4629; `logs/thu_rua_xe_d1/KET_QUA.md`.
- Khâu V4 đã cộng (phút / M token): ho_so .5/.4 · cam_xuc .5/.6 · chia_shot 1,6/2,3 · storyboard 1,2/1,9 · animatic 6,2/5,2 · duyet_nhip .2/.6 · phan_vai 8/2,3 · kiem_vai 3/3,2 · layout 19,8/8,3 · thu_vai 3/1,5 · dope 7,5/8,5.
- **Không so thẳng được:** V4 đã gồm cổng kiểm và vòng sửa; V3 dời kiểm sang K4 (T9: 12,1 ph, `gio.jsonl`). Mỗi bên 1 mẫu ngắn; chi phí cố định của V4 nặng hơn ở tập 14 s. V4 vẫn ra BẢN NỢ, chấm mù cảnh/máy 3/10; V3_Di thử 4 được 5,8/10. Khác tập nên không so chất lượng chéo.
- Tập Cây (106 shot) trộn việc làm tool (layout 147 ph/4 lượt, storyboard 52 ph/2 lượt), không dùng làm đơn giá.
- `gio.jsonl` ghi K1 = 0,0 phút vì `bat`/`xong` chạy liền nhau (`ket_qua_thu_2.md:31`): ngân sách K1 hiện **không được đo thật**.

## So 9 việc (điểm 1–5 theo: nhanh, ít token, ít tay người/Opus)
| # | Việc | V3.2_Di | V4.2 | V3 | V4 | Bằng chứng V3 | Bằng chứng V4 |
|---|---|---|---|---|---|---|---|
| 1 | Storyboard | Phiếu 8 ô chữ, không khung hình; thấy hình ở K4 | Máy vẽ khung Gà R6 từ phân vai (1,2 ph) + Sonnet chấm + gop | 4 | 3 | `khuon/shot.luau:2,9-11`; `chay_di.py:196` | `tools/phim/storyboard.py:1-4`; skill dải 4 `SKILL.md:23` |
| 2 | Hồ sơ vai | Một dòng `vai_dung` mỗi vai, không soát | `ho_so.txt` theo khuôn, máy soát ra json (0,5 ph), thêm Duyệt 3 | 5 | 4 | `sinh_shot.py:212`; `di/shot.luau:5` | `tools/phim/ho_so.py:1`; skill co-san `SKILL.md:55` |
| 3 | Phân vai | Toạ độ, đường đi, mặt viết thẳng trong code shot | 3 file nguồn chữ do Opus viết + soát + thẻ (8 ph) | 4 | 2 | `khuon/shot.luau:4-6`; `sinh_shot.py:57-142` | skill dải 3 `SKILL.md:30` + bảng khâu `phan_vai` |
| 4 | Dope | Không có khâu riêng: `shot.luau` chính là dope | Máy ghép từ nguồn đã duyệt, không điền tay; nhưng cửa + Sonnet + phát thử nháp (7,5 ph, 8,5M) | 5 | 2 | `khuon/shot.luau:1-8` | `tools/phim/dope_sheet.py:1-6`; skill dải 4 `SKILL.md:48,78` |
| 5 | Layout máy | Viết tay `pos/nhin/fov`; đo bố cục sau (`do_khung.luau`) | 50 mẫu máy + luật máy + bộ giải; tốn nhất (19,8 ph, 8,3M) | 4 | 2 | `khuon/shot.luau:4`; `do_khung.luau:1-18` | skill dải 4 `SKILL.md:46,57,63` |
| 6 | Chọn động tác | AI ghi id, máy kiểm id/clip bị bỏ/cỡ khung, tự sinh kho clip (vài giây) | `dong_tac` (4 ph) + hội đồng 3 Sonnet (8,8 ph, 7M) | 5 | 2 | `chon_dong_tac.py:123-140,406-427` | skill dải 2 `SKILL.md:32-33` |
| 7 | Chia shot | Tay, luật "~2 shot/câu" không máy kiểm | Công thức ⌈giây/1,7⌉, máy chặn (1,6 ph) | 3 | 4 | `THE_LUAT_DI.md:6`; `chay_di.py:234-243` | skill dải 4 `SKILL.md:22` |
| 8 | Cổng kiểm của khối | Chỉ id động tác + CỠ_KHUNG; không soát 8 ô, giờ, câu | Nhiều cổng, đếm vòng, trần, sổ nợ; chậm và đọc nhiều chữ | 4 | 2 | `chay_di.py:234-243`; `chon_dong_tac.py:172-187` | skill dải 4 `SKILL.md:42,45-48` |
| 9 | Nhịp / animatic | Không có; nhịp chỉ lộ ở phim cuối | Animatic có giọng + cổng số `nhip_doan` + dừng chờ người 1 lần (6,2 ph, 5,2M) | 2 | 3 | `chay_di.py:196-197`; `THE_LUAT_DI.md:6` | `tools/phim/animatic.py:100-117`; skill dải 4 `SKILL.md:24-25` |

Tổng: V3.2_Di 36/45 · V4.2 24/45.

Số đáng chú ý: Bóng bay có 12 shot/30 s (trung vị 2,18 s, 24 shot/phút, 3 shot > 3 s; `sinh_shot.py:57-142`). Ngưỡng SM-136 là ≤ 1,65 s, ≥ 33 shot/phút, ≤ 1 shot > 3 s, nên bản này sẽ bị V4 chặn. K1 hiện không báo gì.

## Đề xuất lấy điểm hay V4.2 về V3.2_Di (toàn bộ là máy, không thêm Sonnet, không thêm điểm dừng)
Ước phút = công viết code một lần; chi phí mỗi tập đều < 0,1 phút máy.
| # | Việc | Lợi | Phút làm | File đụng |
|---|---|---|---|---|
| 1 | Cổng nhịp trong `k1 xong`: đọc `cau.json` + `t0/t1`; báo số shot từng câu, shot < 0,6 s / > 3,5 s, trung vị, shot/phút; câu thiếu shot và hở/chồng giờ thì chặn, nhịp chậm chỉ báo | Lấy được 90% lợi của animatic với 0 token; tránh sửa nhịp sau khi đã quay | 20 | `chay_di.py` (`py_k1`) |
| 2 | In sẵn khung shot từ `cau.json`: `k1 khung` sinh id, `t0/t1` theo ⌈giây/1,7⌉, 8 ô rỗng | Hết tính giờ tay, AI chỉ điền nội dung; bớt token ra | 20 | `chay_di.py`, `khuon/shot.luau` |
| 3 | Soát phiếu: ô rỗng, `phia_truc` đổi bên, vai trong `vai` thiếu ở `vai_dung`, vai có `dt` mà thiếu `mat`, mã mặt lạ | Lỗi dữ liệu bắt ở K1, không phải ở K4 (12 ph) | 20 | `chay_di.py` |
| 4 | Gợi ý động tác theo ô `hanh_dong` (dùng `goi_y` sẵn có, 3 id/shot) trước khi AI chọn | Không phải đọc kho, bớt vòng "id hỏng" | 25 | `chon_dong_tac.py` |
| 5 | Mẫu máy tối giản: 6–8 hàm (toàn, trung, cận, đôi, qua vai) trả `pos/nhin/fov` từ chỗ đứng, theo số bố cục đã ghi trong `do_khung.luau` | Hết gõ toạ độ máy tay, giảm lỗi cắt khung ở K4; không bê 50 mẫu + bộ giải của V4 | 60 | file mới `tools/v32di/may_mau.py` (sinh shot gọi) |
| 6 | Đo giờ K1 thật: `k1` (in hướng dẫn) tự bật đồng hồ, `xong` chỉ khép, không ghi 0 phút khi thiếu mốc | Ngân sách 10 phút mới có ý nghĩa; so được giữa các tập | 10 | `chay_di.py` |

Thứ tự nên làm: 6 → 1 → 3 → 2 (≈ 70 ph) rồi mới 4, 5. Có thể hạ `NGAN_SACH["k1"]` từ 10 xuống 7 (`chay_di.py:45`) sau khi có 2 tập đo thật.

## V3.2_Di nên GIỮ
- Một file `shot.luau` gộp storyboard + phân vai + dope + layout: một nguồn, không đồng bộ giữa bản (V4 phải đổi tên dope cũ khi lệch layout, skill dải 4 `SKILL.md:33`).
- Sinh shot bằng script (`sinh_shot.py`): sửa một số rồi sinh lại.
- Không Sonnet, không hội đồng, không chờ người trong K1; mắt soát dồn một lần ở K4, 1 vòng sửa, còn lỗi ghi nợ (`THE_LUAT_DI.md:17`).
- `chon_dong_tac.py`: cổng máy rẻ, tự sinh kho clip đúng số clip dùng.
- Luật giá thời gian (`THE_LUAT_DI.md`, mục cuối): thêm luật phải ghi phút/tập và lỗi thật nó chặn.
- Không bê về: animatic mp4, cổng khoá khâu + `nhat_ky.md`/`doi_chieu`, trang M2 từng khâu, thang shot khó.
