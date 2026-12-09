# kiem_luau — máy chấm V3.2 bằng Luau (một bản luật)

Kế hoạch: `docs/superpowers/plans/2026-12-09-kiem-luau.md` · spec: `docs/superpowers/specs/2026-12-09-kiem-luau-design.md`.

## Cài lune (ghim bản 0.11.1)
- Tệp: `lune-0.11.1-windows-x86_64.zip` từ GitHub releases `lune-org/lune`, tag `v0.11.1` (21/10/2026), 5.389.923 byte.
- Cài (PowerShell):
  ```powershell
  $d = "$env:LOCALAPPDATA\lune\0.11.1"; New-Item -ItemType Directory -Force $d | Out-Null
  Invoke-WebRequest https://github.com/lune-org/lune/releases/download/v0.11.1/lune-0.11.1-windows-x86_64.zip -OutFile "$d\lune.zip"
  Expand-Archive "$d\lune.zip" $d -Force; & "$d\lune.exe" --version   # lune 0.11.1
  ```
- Công cụ tìm lune theo thứ tự: biến môi trường `LUNE` → `lune` trên PATH → `%LOCALAPPDATA%\lune\0.11.1\lune.exe`.
- Đã kiểm 09/12: `string.format("%.2f")` làm tròn như Python `round` (2.675→2.67, 2.5→2, 0.125→0.12); `@lune/datetime` `fromLocalTime` = `time.mktime`.

## Chạy trên máy
`lune run tools/v32/kiem_luau/kiem.luau <b2|b3|b4|b8|km|b5> <tập> [--ra <thư mục|tệp>] [--cfg f] [--t1 f] [--chi S005,S009]`

## Chạy trong Studio (qua cầu 8786)
1. `python -I -X utf8 tools/kho_kit/may_kho.py --cong 8786 --tap-goc .`
2. `python -I -X utf8 tools/v32/kiem_luau/nap_kiem.py` → dán đoạn in ra vào execute_luau (Edit).
3. `require(game.ServerStorage.KIEM_LUAU.KIEM).chay("b2", "<tập>", {thu = true?})` (`thu=true` ghi `.studio.json` cạnh bản chính để so).

Tên tệp cửa vào Studio là `KIEM_CAU.luau` (nap_kiem đặt tên module `KIEM`): `KIEM.luau` trùng `kiem.luau` (CLI lune) trên hệ tệp Windows không phân biệt hoa thường. Cầu thêm đường `GET /gio` (giờ máy cho `doc.gio_dia_phuong`).

**Lưu ý require trong Studio** (kiểm 09/12, place Rửa xe): module dùng `require("./KIEM_CHUNG")` theo chuỗi, chạy được khi `require(module)` trực tiếp; `require(module:Clone())` HỎNG (bản clone không có anh em). Studio nhớ đệm module theo Instance, nên `nap_kiem` xoá và tạo lại cả Folder `ServerStorage.KIEM_LUAU` mỗi lần nạp.

**Lưu ý lune** (09/12): `serde.decode("json")` của lune lệch 1 ulp ở số thực 17 chữ số (123456789.12345679 → ...81), nên `doc_lune` dùng `KC.json_giai` (thuần Luau, số đúng từng bit, 2 MB trong 0,2 s). `lune run <script> <đối số> --cờ` truyền đủ đối số, không cần `--`.
