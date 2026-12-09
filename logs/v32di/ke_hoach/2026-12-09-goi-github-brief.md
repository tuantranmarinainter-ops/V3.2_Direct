# Brief: đóng gói V3.2_Direct để đẩy GitHub (chạy được trên máy khác)

Người dùng duyệt 09/12/2026: "Cập nhật lên github V3.2_Direct, để chuyển sang máy khác dùng được skill này, gộp skill kịch bản vào, đạt khi qua máy khác làm mượt không lỗi như máy này, thông tin dự án cũ vẫn còn để làm tiếp, sau đó chạy giả định để kết thúc qua tests."
Chọn: gói **V3.2_Di + kho V4.2 cần cho K1**; gộp **cả hai skill kịch bản A (phim-kich-ban-tu-sinh) + B (phim-kich-ban-co-san)**; repo private.

## Nơi làm
- Gốc nguồn (CHỈ ĐỌC): `S:/ROBLOX STUDIO QUY TRINH CLAUDE` (gọi là GOC).
- Thư mục gói (tạo mới, git repo riêng): `S:/V3.2_Direct`. Remote: `https://github.com/tuantranmarinainter-ops/V3.2_Direct` (đang trống). **KHÔNG push** — điều phối tự push sau khi kiểm.
- Thư mục kiểm "máy khác": clone gói ra `S:/Temp/claude/s/486190781619/scratchpad/may_khac/` (bằng `git clone S:/V3.2_Direct ...`).

## Giới hạn GitHub
- Không tệp nào > 50 MB; cả gói nên < 300 MB. `tap_*_di/di/` nặng 440 MB (ảnh/video sinh ra) → chỉ chép tệp nguồn/kết quả nhỏ cần cho K0–K1 và test (shot.luau, cau.json, *.json khoá, loi/giọng mp3 nếu < 5 MB), KHÔNG chép ảnh chụp/mp4/thư mục render. Ghi .gitignore cho các thư mục sinh lại.
- `logs/kho_vfx/` 390 MB → chỉ chép tệp K1 đọc: `KHO_HIEU_UNG_du977.rbxlx`, `muc_luc.json`, `muc_luc_giu.json`, `p3/dieu_phoi.luau`, và thứ khác mà grep trong `tools/v32di` cho thấy được đọc. Không chép anh/, h1–h3 ảnh, db_duyet.

## Việc
1. **Dò phụ thuộc** của `tools/v32di/**` và của SKILL.md các skill: `.claude/skills/phim-v32`, `phim-kich-ban-tu-sinh`, `phim-kich-ban-co-san` (đọc SKILL.md, liệt kê mọi tool/đường dẫn chúng gọi). Ra bảng phụ thuộc trong `S:/V3.2_Direct/docs/PHU_THUOC.md` (nguồn → có chép không, lý do).
   - Đã biết tools/v32di đụng: `tools/phim/mau_may.py`, `tools/phim/gio_shot.py`, `tools/kho_kit/`, `tools/khoi_mau.lua`, `tools/tap_phim/` (giu_luot, giong_vieneu), `tools/to_tinh/`, `tools/direct/`, `tools/v32/kiem_luau/`, `tools/buoc_timer.py`, `tools/timing_report.py`, `tools/anim_tu_tinh/`, `tools/mat_dong/`, `logs/kho_vfx/…`, `S:/vieneu/…` (VieNeu = devtool tự lồng tiếng, KHÔNG chép; tool phải báo một dòng khi thiếu).
   - Skill kịch bản dùng nhiều `tools/phim/` (47 MB): chép đúng các tệp skill gọi + phụ thuộc import của chúng (dò bằng import thật, không chép cả thư mục nếu có tệp lớn không dùng).
2. **Dựng gói giữ nguyên cây đường dẫn tương đối** (`tools/...`, `logs/kho_vfx/...`, `.claude/skills/...`, `tap_bong_bay_di/...`) để code dùng `parents[N]` vẫn đúng. Không sửa code nguồn ở GOC; sửa trong gói nếu cần (bỏ đường dẫn cứng `S:/...` → tương đối hoặc biến môi trường, báo một dòng khi thiếu).
3. **Skill**: trong gói `.claude/skills/` có `phim-v32` (bản Di: ghi rõ dùng `tools/v32di/chay_di.py`), `phim-kich-ban-tu-sinh`, `phim-kich-ban-co-san`. Thêm skill gộp `.claude/skills/v32-direct/SKILL.md` làm cửa vào: kịch bản (A hoặc B) → K0 `chay_di.py <tập> k0 kich_ban <tập_v42>` → K1… (đọc `tools/v32di/huong_dan` / THE_LUAT_DI.md / LUAT_K1_V42.md để ghi đúng lệnh). Nhắc tiếng Việt, đo giờ buoc_timer.
4. **Cài đặt**: `cai_dat.py` (Python 3.10+, chạy `python -I -X utf8 cai_dat.py`): kiểm python, kiểm/tìm lune 0.11.1 (LUNE → PATH → %LOCALAPPDATA%\lune\0.11.1); thiếu thì in đúng lệnh tải tay (link release lune 0.11.1 Windows) — KHÔNG tự tải; kiểm ffmpeg/ffprobe (cần cho K0, báo nếu thiếu); in bảng ĐẠT/THIẾU. Có `requirements.txt` nếu có gói pip cần.
5. **Bối cảnh dự án**: `HANDOFF.md` (< 120 dòng) ở gốc gói: mục tiêu V3.2_Di, quy trình V4.2 ↔ V3.2 song song, các khối K0–K5, việc đã xong T23–T26 kèm hash commit ở GOC (git log tools/v32di), luật đã chốt quan trọng (lấy từ GOC/CLAUDE.md phần liên quan V3.2/V4.2, tiếng Việt, bảng 3 khối, đo giờ), việc còn nợ (Studio chưa kiểm: phat_vfx hạt, máy sinh từ mẫu; p2+h1–h3 chưa nối 302/774; minor T26), cách tiếp tục. Thêm `CLAUDE.md` của gói (rút gọn các luật dự án áp dụng cho V3.2_Di, bỏ link artifact riêng máy nếu không cần; giữ 4 link artifact cuối chat).
6. **Kiểm máy khác** (bắt buộc, trong clone sạch, KHÔNG có GOC trên đường dẫn — đặt biến môi trường trỏ tránh GOC; grep gói không còn chuỗi `ROBLOX STUDIO QUY TRINH CLAUDE` ngoài HANDOFF/tài liệu):
   - `python -I -X utf8 cai_dat.py` thoát 0 (máy này có lune).
   - Tất cả `tools/v32di/thu/thu_*.py` thoát 0.
   - `tools/v32di/chay_di.py tap_bong_bay_di k1 xong` thoát 0, 9 BÁO (5 K1-11, 3 K1-12, 1 K1-13), 0 CHẶN.
   - **Tập giả định**: tạo `tap_gia_dinh_di/` (từ khuôn `tools/v32di/khuon/` + tập V4.2 mẫu có trong gói) và chạy K0 → K1 xong (và các khối sau chạy được không cần Studio, nếu có) — ghi từng lệnh + mã thoát vào `docs/KIEM_MAY_KHAC.md`. Khối cần Studio thì ghi "cần Studio, bỏ qua".
   - Có lỗi do thiếu tệp → bổ sung vào gói, kiểm lại (tối đa 3 vòng; quá thì dừng báo).
7. Commit trong `S:/V3.2_Direct` (nhánh main, tác giả theo git config), message kết thúc `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Thêm remote origin, KHÔNG push.

## Báo cáo
Ghi `S:/V3.2_Direct/docs/KIEM_MAY_KHAC.md` + trả về < 12 dòng tiếng Việt: dung lượng gói, số tệp, tệp lớn nhất, kết quả từng bước kiểm, những gì không chép và vì sao, lo ngại.
