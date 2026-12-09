---
name: phim-v32di
description: Chạy một tập phim 30 s theo V3.2_Di (lõi Direct trong Roblox Studio, 6 khối K0 đến K5, 1 vòng sửa, ra MP4 và ban_giao.md). NHÁP, chưa cài vào .claude. Dùng khi người dùng nói "chạy tập theo V3.2_Di", "/phim-v32di <tập>", "làm phim kiểu Direct", "trang_thai V3.2_Di".
---

# phim-v32di (NHÁP, chỉ cài khi người dùng duyệt)

Làm 30 s phim trong Roblox Studio trên lõi Direct. Mục tiêu: khoảng 70 phút, trần 85 (tập đầu tới 110). Một phiên Opus giữ Studio, tối đa 1 Sonnet (agent `cham-ab`, chỉ đọc) soát mắt. Không sửa V3.2 (`/phim-v32` chạy song song), không sửa `tools/v32/`, `tools/kho_kit/`, `.claude/`.

## Lệnh chung
```
python -I -X utf8 tools/v32di/chay_di.py <thư mục tập> <khoi> [bat|xong]
```
`<khoi>` = `k0 k1 k2 k3 k4 k5 trang_thai`.
- không có `bat|xong`: chỉ in lệnh Luau/Python của khối;
- `bat`: mở đồng hồ khối;
- `xong`: chạy phần Python của khối (k1, k4, k5), rồi khép đồng hồ (riêng `k4 xong` vừa MỞ VÒNG SỬA thì KHÔNG khép: `trang_thai` báo "vòng sửa K4", không sang K5), ghi `<tập>/di/gio.jsonl` `{khoi, bat_dau, ket_thuc, phut}`. Phần Python hỏng thì đồng hồ vẫn mở: sửa rồi chạy lại `xong`;
- `phu_de`: `chay_di.py <tập> phu_de` sinh `<tập>/di/cau_phu_de.json` từ `di/cau.json` (đầu ra `gio_cau.py`) ghép `di/loi.txt` (mỗi câu một dòng, đúng thứ tự câu, dạng `cụm / *từ đỏ*`; số dòng phải bằng số câu). `k5 xong` tự gọi khi thiếu file.
- `trang_thai`: in khối kế tiếp (khối đầu chưa có dòng giờ) và lệnh của nó. Bắt đầu mỗi lượt bằng lệnh này.

Mọi khối đều: `bat` trước, làm việc, `xong` sau. Khối vượt 25% ngân sách thì in `CẢNH BÁO`; ghi vào báo cáo, không dừng.

## Ngân sách (phút)
K0 5 · K1 10 · K2 15 · K3 20 · K4 12 · K5 8 (tổng 70). Cảnh báo khi một khối quá ngân sách 25% (K3 quá 25 phút).

## Sáu khối
| Khối | Việc | Lệnh |
|---|---|---|
| K0 | Mở place riêng, nạp module, giờ câu từ mp3 | Python: `python -I -X utf8 tools/v32di/gio_cau.py <tập>/di/giong.mp3 <tập>/di/cau.json`; viết `<tập>/di/loi.txt` (mỗi câu một dòng). Studio: dán NỘI DUNG `tools/v32di/direct/nap.luau` vào execute_luau một lần mỗi phiên (rồi mới có `_G.DF_NAP`), rồi `local K0 = _G.DF_NAP("tools/v32di/k0.luau"); local r = K0.mo("<tên tập>", { dang = "chuan" }); _G.DI_E = r.E` (`r.E` = khung phim đã nạp, `r.kho` = kho mixamo nếu có `<tập>/di/kho_<tập>.luau`; `DF_NAP` không cache nên K2–K5 dùng lại `_G.DI_E`, hoặc `E.nap(shot_tbl, {kho = ..., tap = ...})`; gốc ghi `_G.DF_GHI_GOC` mặc định `http://127.0.0.1:8895/ghi/`); đòi `r.ok`, in `r.loi`. Đo: `ghep.py fnv` khớp `_G.DF_NGUON[file].fnv` |
| K1 | Phiếu 8 ô mỗi shot, ô hành động chọn id động tác | Chép `tools/v32di/khuon/shot.luau` thành `<tập>/di/shot.luau` rồi điền. `chay_di.py <tập> k1 xong` chạy `chon_dong_tac.py`; thoát 1 (id hỏng hoặc bị cờ loại) thì DỪNG, sửa id |
| K2 | Vai R6 + map khối + bộ sáng | Studio: dựng dưới `workspace.DI_<tập>` (x = -9000). Đo sáng nhanh từng nơi (`S.do_shot(E, shot, { tap = "<tập>" })` của `do_sang.luau`, F1); cần E và shot từ K1/K3 |
| K3 | `phim.luau`: máy, diễn, mặt, sáng theo t | Studio: `local E = _G.DI_E` (từ K0), `E.nap(shot_tbl, { ..., tap = "<tập>", kho = "<tập>/di/kho_<tập>.luau" })`; sau mỗi shot `local A = _G.DF_NAP("tools/v32di/do_anim.luau"); A.do_shot(E, shot, { tap = "<tập>" })` và `K.quet(...)` (`kiem_khung.luau`). Kết quả POST `/ghi/<tập>/di/do/...` tới `chup_nhanh` cổng 8895: `<shot>.json` (máy A), `<shot>.sang.json` (máy S), `<shot>.quet.json` (K.quet/F2); mỗi file là LIST `{ma, muc, shot, giay, vai, gia_tri, nguong, loai}`. POST hỏng thì DỪNG K3 |
| K4 | Quét cả phim, lưới, soát, 1 vòng sửa | Sinh ảnh lưới `<shot>_<giây>.jpg`: bật `chup_nhanh.py <tập>/di/luoi/anh --key DI_<tập> --cong 8895` (không `--seek`), Studio gọi `/chup/<shot>_<giây>` cho mỗi giây của `E.ds_mau(shot)` (lệnh Luau mẫu: `chay_di.py <tập> k4`), rồi `/xong`. `luoi_di.py <tập>/di/luoi/anh <ra.jpg>` (sinh `ma_o.json`; ô giữ tỉ lệ ảnh, khung dọc 9:16 không méo), giao `cham-ab` bản lời `tools/v32di/brief/soat_mat.md`, dán phiếu vào `<tập>/di/soat_mat.jsonl`; `chay_di.py <tập> k4 xong` |
| K5 | Quay, ghép, bàn giao | Bật `chup_nhanh.py <tập>/di/khung --key DI_<tập> --seek --cong 8895 --crop <...> --xoay 90` (dừng cái chụp lưới trước). Studio: `local Q = _G.DF_NAP("tools/v32di/direct/quay.luau"); Q.quay({ dat = E.dat, t0 = 0, t1 = <dai_s>, fps = <q6_fps>, cong = 8895, nguon = {...đúng file đã nạp} })` (`t1` lấy `dai_s` trong `tap.json`, `fps` lấy `q6_fps` trong `nguong.json`). Rồi `chay_di.py <tập> k5 xong` (tự sinh `cau_phu_de.json` nếu thiếu) |

## Luật dừng
- **Chờ người tối đa 1 lần, ở K0**, chỉ khi `tap.json` thiếu. Từ K1 trở đi chạy liền, không hỏi lại.
- K1: `chon_dong_tac.py` thoát 1 thì dừng K1 (không sang K2).
- K5: `ghep.py kiem` thoát 2 (manifest lệch: quay từ bản mã khác bản trên đĩa, thiếu khung, quay dở) thì DỪNG, không ghép, không có MP4. Nạp lại mã bằng `_G.DF_NAP`, quay lại rồi chạy lại.
- Máy 0 đỏ chưa qua soát mắt thì không được ghi "đạt".

## Vòng sửa 1 (K4)
- `vong_sua_toi_da` đọc từ `tools/v32di/nguong.json` (hiện 1), không viết cứng.
- `k4 xong` gộp mọi `do/*.json` (`<shot>.json`, `.sang.json`, `.quet.json`; C = NẶNG, B = NHẸ theo `THE_LUAT_DI.md`) và `soat_mat.jsonl`. Thiếu file đo `<shot>.json` của một shot có trong `di/shot.luau` thì DỪNG (thoát khác 0, "chưa đo shot X"), không coi là sạch. Dạng cũ `{ket:[...]}` vẫn đọc, kèm CẢNH BÁO. NHẸ vào nợ nhưng không tính trần VỪA. Dòng phiếu sai mã ô (không khớp `luoi/ma_o.json`) là CHƯA SOÁT: soát lại với lưới mới.
- Phiếu đạt: 0 NẶNG và VỪA ≤ 3. Không đạt và còn vòng: ghi `loi_can_sua.jsonl`, `vong_sua.json` = `{da_sua: 1, dang_mo: true}`, in "MỞ VÒNG SỬA" và KHÔNG khép đồng hồ K4 (`trang_thai` báo "vòng sửa K4"). Chỉ sửa shot bẩn và shot kề, đo lại + soát lại các shot đã sửa, chạy lại `k4 xong`: phần còn lại vào `no.jsonl` rồi mới khép K4.
- Hết vòng mà còn lỗi: ghi `no.jsonl`, in "không mở vòng 2". Nợ không chặn quay. Thứ tự nợ: NẶNG mục 1 và 3 trước, rồi NẶNG còn lại theo mục, rồi VỪA.

## Đọc ban_giao.md
`<tập>/di/ban_giao.md` do máy sinh sau `k5 xong`, ba phần theo thứ tự:
1. **Nợ**: bảng lỗi còn lại. Đọc đầu tiên: mục 1 (đọc ra hành động) và mục 3 (thấy mặt) NẶNG là hai việc cần sửa trước khi người dùng chấm.
2. **Giờ theo khối**: phút mỗi khối so ngân sách, cột "VƯỢT" khi quá 25%. Báo khối nào vượt.
3. **MP4**: đường dẫn `<tập>/di/phim.mp4` và kết quả ffprobe (24 fps, âm lệch ≤ 42 ms). Dòng "LỖI ffprobe" thì chưa giao.

Sau đó chạy `python tools/timing_report.py` (luật dự án) và báo 1 dòng giờ + token.

## Ràng buộc
- **Vùng cấm Studio**: không tạo/ghi part trong x 300..1030 và quanh (0,0,0) (|x| < 100 và |z| < 100). Đồ của tập dưới `workspace.DI_<tập>` ở x = -9000; vùng thử x = -9500.
- **Hai máy chủ, bật cả hai** (mỗi cái một cửa sổ, ở gốc repo): (1) `python -m http.server 8896 --bind 127.0.0.1 --directory <gốc repo>` để Studio nạp module (GET, không ghi được); (2) `python -I -X utf8 tools/v32di/direct/chup_nhanh.py <thư mục ra> --key DI_<tập> --cong 8895 [--seek ...]` để chụp và nhận POST `/ghi/<đường tương đối>` (chỉ dưới `<tập>/di/`, `..` hoặc ngoài `di/` trả 403). Một lúc chỉ một `chup_nhanh` giữ cổng 8895. Không trùng cổng phiên khác.
- Ngưỡng số chỉ lấy từ `tools/v32di/nguong.json`.
- Lưu place khi xong mốc: chép `%LOCALAPPDATA%\Roblox\RobloxStudio\AutoSaves\*_AutoRecovery_0.rbxl` vào `logs/khoi_phuc/` rồi `save_place` kèm ghi chú; không lưu giữa chừng.
- Thân R6 nạp từ `kho_kit/loi/than/{chuan,hoc_sinh,tre_em,nguoi_gia}.rbxm`; mặt Tuan Emotion Face kiểm `IsLoaded` (K0 làm).
- Đo giờ và token cho mọi bước (`tools/buoc_timer.py`), báo cáo cuối bước theo bảng 3 khối và dán 3 link cuối câu theo CLAUDE.md dự án.

## Phép thử
`python -I -X utf8 tools/v32di/thu/thu_chay_di.py` (giờ, nợ, vòng sửa, manifest lệch, gộp đo; chạy bằng tập tạm). Cùng `thu_ghi.py` (máy chủ `/ghi`), `thu_nguong.py`, `thu_ria.py` và `tools/v32di/direct/test_ghep.py`.
