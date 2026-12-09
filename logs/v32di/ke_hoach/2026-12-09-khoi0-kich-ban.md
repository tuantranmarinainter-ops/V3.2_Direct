# Khối 0 Kịch bản V3.2_Di (cách C: nhận kịch bản + giọng từ khâu kịch bản V4.2) — Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** Một lệnh `chay_di.py <tập_di> k0 kich_ban <tập_v42> [--cat a b]` nhận đầu ra của khâu kịch bản V4.2 (lời đã khoá + giọng đã thu + hồ sơ vai) thành đủ đầu vào K1; đường tự lồng tiếng VieNeu của V3.2_Di chuyển thành tool phụ chế độ devtool.

**Architecture:** Khâu kịch bản V4.2 (skill `phim-kich-ban-tu-sinh` / `phim-kich-ban-co-san`) đã có bước thu giọng: ra `giong_ghep/ca_bai.mp3` + `giong_ghep/giong.json` (mỗi câu `loi`, `dai`, `o`…). `nap_kich_ban.py` chỉ đọc các file đó, cắt đoạn giọng, lập `cau.json` từ `giong.json` (không dò lại tiếng). `chay_di.py giong` (VieNeu) + `gio_cau.py` giữ nguyên code nhưng xếp vào nhóm `dev` (test bất chợt khi chưa có tập V4.2).

**Tech Stack:** Python 3 `-I -X utf8`, ffmpeg, test `tools/v32di/thu/thu_*.py`.

**Spec:** Chốt người dùng 09/12/2026: "chọn C" cho Khối 0; "khâu kịch bản đã có luôn phần thu giọng… đầu vào là kịch bản, có cả âm thanh giọng đọc… quy trình này (tự lồng tiếng) xếp vào 1 tool phụ dùng cho chế độ devtool khi cần test bất chợt". Nguồn luật: `.claude/skills/phim-kich-ban-tu-sinh/SKILL.md` mục 4 (giọng `giong_ghep/`), `.claude/skills/phim-kich-ban-co-san/SKILL.md` dòng 42 (`ca_bai.mp3` + `giong.json` từ `b1/bang_duyet_thoai.json`), dòng 66 (bộ bàn giao).

## Global Constraints
- Chỉ ghi `tools/v32di/`, `logs/v32di/`, `<tập_di>/`. Tập V4.2 chỉ đọc. Không sửa `.claude/skills/`.
- Không ghi đè file đã có trong `<tập_di>/di/` trừ khi `--ghi_de`; in danh sách file bỏ qua.
- Lời lấy từ `giong.json` (`loi` từng câu) — đúng chữ đã thu giọng; `nguon/loi.txt` chỉ dùng lấy `mã_vai` từng câu.
- Commit kết thúc `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`.

## Nguồn V4.2 (bộ bàn giao khâu kịch bản)
- `<v42>/giong_ghep/ca_bai.mp3`, `<v42>/giong_ghep/giong.json`: `{"1": {"loi", "giong", "toc", "dai", "o", ...}, ...}`. **Task 1 bước đầu phải xác định nghĩa `o`** (giờ bắt đầu câu trong `ca_bai.mp3`? hay khoảng lặng?) bằng cách so với `gio_cau.py` chạy trên `ca_bai.mp3`; ghi kết luận vào docstring.
- `<v42>/nguon/loi.txt`: dòng đầu `BAI`, mỗi dòng `câu|đoạn|thứ_tự|mã_vai|lời`.
- `<v42>/nguon/ho_so.json`: list `{ma, ten, ao, quan, toc, dang:[...], o:{...}}`; `<v42>/tap/nguon/truyen.json`: `vai` list `{ma, ten, dang, nhom_tuoi, tuoi}`.
- Thiếu `giong_ghep/` → tập V4.2 chưa xong khâu kịch bản: thoát 3, in "chạy skill kịch bản tới bước thu giọng, hoặc test nhanh bằng `chay_di.py <tập> dev giong`".

## Review Focus
1. `giong.json` có câu thiếu `dai`/`o` hoặc khoá không phải số → BÁO, bỏ câu, không văng.
2. Vai trong `loi.txt` không có trong `ho_so.json` → vẫn sinh vai màu mặc định, BÁO.
3. `--cat 0 30` cắt giữa một câu → giữ câu nếu ≥ 50% nằm trong đoạn, BÁO câu bị cắt.
4. Đường dẫn có dấu cách và chữ Việt → ffmpeg chạy được.
5. Chạy lần 2 không `--ghi_de` → không đổi file nào, thoát 0.

---

### Task 1: `nap_kich_ban.py`

**Files:** Create `tools/v32di/nap_kich_ban.py`; Test `tools/v32di/thu/thu_nap_kich_ban.py` (fixture nhỏ `tools/v32di/thu/mau_v42/` có `giong_ghep/giong.json` + mp3 3 câu sinh bằng ffmpeg sine/lặng)

**Interfaces — Produces:**
- `doc_giong(duong_json) -> list[dict]` `{cau:int, loi:str, t0:float, t1:float}` (theo nghĩa `o` đã xác định; `t1 = t0 + dai`).
- `doc_vai_cau(loi_txt) -> dict[int, str]` (câu → mã vai).
- `vai_dung(ho_so, truyen) -> dict[str, dict]` → `{dang, ao, quan, da, toc, tuoi, dau}`; `dang` = `ho_so.dang[0]` nếu thuộc `tre_em|hoc_sinh|chuan|nguoi_gia`, không thì `"chuan"`; `da` mặc định `"e3b48c"`; `tuoi` từ `truyen.vai.nhom_tuoi`; `dau` mặc định `"toc_ngan"`.
- `nap(tap_di, tap_v42, cat=(0, None), ghi_de=False) -> dict` `{ghi, bo_qua, bao}`: ghi `di/giong.mp3` (ffmpeg `-ss a -to b` từ `ca_bai.mp3`), `di/cau.json` (`[{cau, t0, t1}]` dời về 0 theo `a`, khuôn như `tap_bong_bay_di/di/cau.json`), `di/loi.txt` (1 dòng lời mỗi câu trong đoạn), `di/vai_dung_mau.luau` (`return { <ma> = {...} }`), `tap.json` nếu chưa có (`quy_trinh = "v32di"`, `giong`, `giong_goc`, `cat_s`, `dai_s`).
- CLI `nap_kich_ban.py <tập_di> <tập_v42> [--cat a b] [--ghi_de]`; thoát 0 xong, 2 thiếu file lẻ, 3 chưa có `giong_ghep/`.
- [ ] Test: fixture 3 câu 2 vai → `cau.json` 3 câu đúng giờ ±0,01; `vai_dung_mau.luau` đọc được bằng `doc_luau.doc_file` có 2 vai; mỗi dòng Review Focus 1, 2, 3, 5 một ca. FAIL → viết → đạt → commit `V3.2_Di T25.1: nap_kich_ban nhận lời + giọng từ khâu kịch bản V4.2`.

### Task 2: `chay_di.py`: `k0 kich_ban` chính thức, `dev giong` là tool phụ

**Files:** Modify `tools/v32di/chay_di.py` (main, `huong_dan` k0 dòng ~192–197, docstring dòng 21–25), `tools/v32di/THE_LUAT_DI.md`, `tools/v32di/thu/thu_chay_di.py`
- `chay_di.py <tập_di> k0 kich_ban <tập_v42> [--cat a b] [--ghi_de]` gọi `nap`, ghi giờ khối k0 (`_bat`/`_khep`).
- `huong_dan` k0: đường chính = `k0 kich_ban`; xoá câu "Giọng (chính thức từ 09/12)… VieNeu"; thêm 1 dòng "Devtool (test bất chợt, chưa có tập V4.2): `chay_di.py <tập> dev giong` rồi `dev gio_cau`".
- Lệnh `dev giong` = `py_giong` cũ; `dev gio_cau` gọi `gio_cau.py <tập>/di/giong.mp3 <tập>/di/cau.json`. Lệnh cũ `giong` vẫn chạy nhưng in 1 dòng "đã chuyển sang `dev giong` (devtool)".
- THE_LUAT_DI.md: K0 đầu vào = bộ bàn giao khâu kịch bản (lời + giọng + hồ sơ); mục "Devtool" liệt kê `dev giong`, `dev gio_cau`.
- [ ] Chạy thật vào thư mục nháp `logs/v32di/thu_k0/bong_bay` với `tap_bong_bay_loi_hua --cat 0 30`: thoát 0, `cau.json` 8 câu, `t0` từng câu lệch bản tay `tap_bong_bay_di/di/cau.json` ≤ 0,15 s (bản tay là giọng VieNeu riêng nên có thể lệch hơn: nếu lệch > 0,15 s thì so với `gio_cau.py` trên đoạn cắt mới, ghi cả hai số vào báo cáo). Test cũ + mới thoát 0. Commit `V3.2_Di T25.2: k0 kich_ban chính thức, giọng VieNeu thành devtool`.
