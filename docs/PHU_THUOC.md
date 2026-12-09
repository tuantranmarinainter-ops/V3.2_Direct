# Bảng phụ thuộc V3.2_Direct (nguồn -> có chép không, lý do)

Nguồn = kho dự án phim Roblox gốc (đọc, không sửa). Cây đường dẫn tương đối giữ nguyên để mã dùng `parents[N]` vẫn đúng. Dò bằng import thật + chuỗi đường dẫn trong mã + SKILL.md.

## A. Lõi V3.2_Di
| Nguồn | Chép | Lý do |
|---|---|---|
| `tools/v32di/**` (mã, Luau, `nguong.json`, `thu/`, `khuon/`, `direct/`, `lune/`, `dt/`, tài liệu luật) | CÓ, nguyên | Lõi. Bỏ `__pycache__`, `skill_nhap/` cũ giữ làm tài liệu |
| `tools/phim/mau_may.py`, `gio_shot.py` | CÓ | `kho_v42.py` (50 mẫu máy), `nap_kich_ban.py` (giờ câu) |
| `tools/khoi_mau.lua` (+ `khoi_xam.lua`) | CÓ | `kho_v42.py` đọc 4 khối mẫu |
| `tools/kho_kit/**` (DongTac.luau, may_kho, loi_kit...) | CÓ | `direct/DongTac.luau` chép từ đây; nhóm kho động tác |
| `kho_kit/loi/**`, `kho_kit/loi.json` (4 thân `.rbxm`, `so_do.json`) | CÓ | `k0.luau` nạp thân R6 `kho_kit/loi/than/<dạng>.rbxm` |
| `tools/mat_dong/tfe_chung/**` (bảng mặt, Tuan Emotion Face) | CÓ | `kiem_mat.py` đọc `bang_mat_ngan.md`; mặt kiểm `IsLoaded` |
| `tools/anim_tu_tinh/AnimTuTinh.luau` | CÓ | 20 động tác chép từ đây (tham chiếu) |
| `tools/tap_phim/giu_luot.py`, `giong_vieneu.py` | CÓ | `chup_nhanh.py`/`chup_studio.py` import `giu_luot`; `giong_di.py` chép lõi từ `giong_vieneu` |
| `tools/v32/kiem_luau/**` (lune, KIEM_*.luau) | CÓ | cổng máy chấm bằng lune (T26) |
| `tools/kho/thu10_khop.py` | CÓ | sinh lại khối động tác; cần ổ 3JS Studio (biến `R6_BOBJ`) nên chỉ để tham chiếu |
| `tools/buoc_timer.py`, `tools/timing_report.py` | CÓ | luật đo giờ + token |
| `quy_trinh_v42/kho/*.json` (dong_tac 3,7 MB, bo_cuc_may, khoi_dien...) | CÓ | `chon_dong_tac.py` đọc `dong_tac.json` (mixamo42, id_viet) |
| `logs/kho/toan_kho_v42/{khoi,trang}` (35 MB) | CÓ | `chon_dong_tac.py` đọc khối chuyển động `khoi/<id_viet>.json`, `trang/c<i>.js` |
| `logs/kho_vfx/KHO_HIEU_UNG_du977.rbxlx`, `muc_luc.json`, `muc_luc_giu.json`, `p3/dieu_phoi.luau` | CÓ | K1 (`kho_v42`, `tach_kho_vfx`) |
| `logs/v32di/{ke_hoach,hoi_dong_khoi2,kho_vfx_luau}`, `ket_qua_thu_*.md` | CÓ | tài liệu/kết quả; `kho_vfx_luau` là bản tách sẵn (tái sinh bằng `tach_kho_vfx.py`) |
| `logs/kho_vfx/` còn lại (`anh/`, `h1`-`h3` ảnh, `db_duyet`, `p1`, `p2`, `quet*`, ảnh png/jpg ~390 MB) | KHÔNG | ảnh duyệt, vượt giới hạn; K1 không đọc |
| `tap_bong_bay_di/`, `tap_rua_xe_di/` | CÓ (nguồn/kết quả nhỏ) | `shot.luau`, `cau.json`, json khoá, `loi.txt`, `giong.mp3` (<5 MB), `ban_giao.md`, `do/*.json`, `tap.json`. KHÔNG: `khung/`, `luoi/anh`, `tam/`, mp4, rbxl, `doi_chung/v32.mp4` (440 MB ảnh/video sinh lại được; `.gitignore` chặn) |
| `S:/vieneu/**` (VieNeu TTS, venv + model HF) | KHÔNG | devtool tự lồng tiếng, nặng; đặt `VIENEU_PY`/`VIENEU_HF`, thiếu thì `chay_di.py dev giong` in 1 dòng "DỪNG giong: không thấy python VieNeu" |
| `S:/3JS Studio/**` (bobj R6, tuan-emotion) | KHÔNG | chỉ cần để SINH LẠI dữ liệu (`sinh_ten.py`, `sinh_dac_ta.py`, `thu10_khop.py`); kết quả sinh sẵn đã chép. Biến `TFE_NGUON`, `R6_BOBJ` |
| `lune.exe` | KHÔNG (không tải) | `cai_dat.py` tìm theo `LUNE` -> PATH -> `%LOCALAPPDATA%\lune\0.11.1`; thiếu thì in lệnh tải tay |
| ffmpeg/ffprobe | KHÔNG | cài hệ thống (`DI_FFMPEG`, `DI_FFPROBE` đổi đường dẫn) |
| `tools/to_tinh/`, `tools/chup_studio.py`, `tools/direct/` | KHÔNG | `v32di/direct/` đã có bản chép riêng (`chup_nhanh.py`, `chup_studio.py`); mã dùng bản trong `v32di` |

## B. Skill kịch bản (A `phim-kich-ban-tu-sinh`, B `phim-kich-ban-co-san`)
| Nguồn | Chép | Lý do |
|---|---|---|
| `.claude/skills/phim-kich-ban-tu-sinh|co-san/SKILL.md`, `.claude/agents/{cham-ab,cham-kich-ban,viet-kich-ban}.md` | CÓ | skill + agent soát/viết |
| `tools/phim/{am_vfx,cam_xuc,chep_tap_thu,gop_doc_mu,gop_hoi_dong_ho_so,ho_so,soat_de_dung,soat_loi,trang_m2,...}.py` + import của chúng (dò bằng AST) | CÓ | skill gọi trực tiếp; kèm `tools/phim/mau_de_dung/` (kịch bản mẫu), `bo_cuc/` |
| `tools/phim/khuon_m2/ban40/`, `khung.json`, `sinh_ban41.py` (27 MB) | CÓ | khuôn trang M2 (`trang_m2.py`); `ban41/` (13 MB) KHÔNG: không ai đọc |
| `tools/tap_phim/{dieu_phoi,duyet_3,phieu_dau_vao,trang_duyet_m1,trinh_duyet_2,kiem_ban_giao,kiem_khong_chep,nhap_nhanh_b,sinh_sub,sub_dich}.py` + test | CÓ | skill gọi |
| `tools/elevenlabs_sub.py`, `tools/mat_dong/tfe_chung/sinh_dac_ta.py` | CÓ | skill gọi |
| `quy_trinh_v42/md/` (00-08), `quy_trinh_v42/skill/` (mau, chay.py, kiem.py), `script_dna` (data), `du_lieu_mat/tuan-emotion/data.json`, `kit/r6/dang_tuoi.json` | CÓ | luật khâu + mẫu + dữ liệu skill đọc |
| `quy_trinh_v42/kit/r6/` còn lại (85 MB) | KHÔNG | kit hiển thị, không cần cho kịch bản/K1 |
| `tools/chay_khau.py`, `tools/phim/{thu_vai,kiem_anh,dong_tac,layout,...}.py`, `tools/tap_phim/{tran_dai4,may_dem}.py` | CÓ (kèm theo chuỗi import) | kéo theo bởi `nhap_nhanh_b`/`ma_khau`; phần dải 3-4 V4.2 (`thu_vai`, `kiem_anh`, `dong_tac`) thiếu `ga_r6`, `nguoi`, `ve3d`: KHÔNG chạy độc lập, ngoài phạm vi V3.2_Di |
| `tools/ho_so_tap/**` (Hồ sơ tập artifact, `cong_ho_so`) | KHÔNG | `dieu_phoi.py` chỉ import lười khi mở Hồ sơ tập; gắn artifact riêng máy |
| `tools/skills_phim/cai_skill.py` | CÓ | công cụ cài skill (không cần: skill đã nằm sẵn `.claude/skills/`) |
| `logs/thu_skill/`, `logs/hoi_dong_luat_de/` | KHÔNG (trừ `_khuon_ket_qua.md`) | nhật ký thử |
| pip: `opencv-python`, `faster-whisper`, `underthesea`, `pydantic`, `playwright` | KHÔNG (tuỳ chọn) | chỉ nhánh B (video->sub) / soát đề dựng; cài khi dùng |

## C. Skill phim-v32 và v32-direct
`phim-v32` ở gói viết lại cho V3.2_Di (dùng `tools/v32di/chay_di.py`); bản V3.2 cũ (`khoa_quay.py`, `tools/v32/*`, `tools/kiem_kich_ban`, B0-B9) KHÔNG chép. `v32-direct` là skill mới gộp cửa vào.

## D. Đã sửa trong gói (không đụng kho gốc)
- `chay_di.py`: `VIENEU_PY`/`VIENEU_HF` không còn mặc định `S:/vieneu/...`; thiếu thì in 1 dòng, thoát 1.
- `giong_di.py`, `tap_phim/giong_vieneu.py`, `tap_phim/phieu_dau_vao.py`: bỏ đường dẫn `S:/vieneu`.
- `mat_dong/tfe_chung/{sinh_ten,sinh_dac_ta}.py`: nguồn đọc từ biến `TFE_NGUON`; `kho/thu10_khop.py`: biến `R6_BOBJ`.
