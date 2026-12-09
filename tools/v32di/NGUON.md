# Nguồn gốc tools/v32di

**Câu người dùng gỡ cấm (08/12/2026, nguyên văn):** "gỡ cấm"

Phạm vi được gỡ: sửa, commit và đụng Studio cho V3.2_Di. Chỉ ghi vào `tools/v32di/`, `tap_rua_xe_di/`, `logs/v32di/`.

## direct/ — chép từ gói Direct người dùng gửi (DIRECT_va_BENCH02C_0812.zip)

Giải nén ở `logs/doc_benchmark_02/direct_goc/` (không commit: có rbxl, mp4). Commit nguồn: nhánh `claude/direct-foundation` **5b070e1**.

| File | Lấy từ (`direct_goc/…`) | Sửa |
|---|---|---|
| nap.luau, dien.luau, kiem_khung.luau, quay.luau, ghep.py, test_ghep.py, HUONG_DAN.md | `1_DIRECT_FOUNDATION/tools/direct/` | đường dẫn (dưới) |
| chup_nhanh.py | `2_TOOL_DUNG_CHUNG/tools/to_tinh/` (7.601 byte, có `--seek`) | đường dẫn (dưới) |
| chup_studio.py | `2_TOOL_DUNG_CHUNG/tools/` | đường dẫn (dưới); đổi CRLF → LF |
| DongTac.luau | `2_TOOL_DUNG_CHUNG/tools/kho_kit/` | không sửa |
| chup_seek.py, test_chup_seek.py | **viết mới** (gói thiếu `chup_seek.py` mà `chup_nhanh.py` import) | giao diện suy từ chỗ gọi: `parse_chup`, `bam`, `la_cu` |

Không ghi đè bản trong repo (`tools/to_tinh/`, `tools/kho_kit/`, `tools/chup_studio.py`): V3.2/V4.2 đang dùng.

### Từng dòng đã sửa
- Mọi file: chuỗi `tools/direct/` → `tools/v32di/direct/` (chú thích, `_G.DF_NAP(...)` trong ví dụ, usage của `ghep.py`).
- `dien.luau:66`: `_G.DF_NAP("tools/kho_kit/DongTac.luau")` → `_G.DF_NAP("tools/v32di/direct/DongTac.luau")`; dòng 6 (chú thích) tương tự.
- `quay.luau:3`, `HUONG_DAN.md`: `tools/to_tinh/chup_nhanh.py` → `tools/v32di/direct/chup_nhanh.py`.
- `ghep.py` hàm `do_khung`: bỏ `goc = parents[2]` + `sys.path.insert(goc/"tools")`, thay bằng `sys.path.insert(0, thư mục của ghep.py)` để import `chup_studio` bản chép.
- `chup_nhanh.py`: `GOC = parents[2]` + `sys.path.insert(GOC/"tools")` → `GOC = parents[3]` (gốc repo), `chup_studio`/`chup_seek` lấy từ cùng thư mục (dòng `sys.path.insert(... parent)` có sẵn); `giu_luot`: `parents[1]/"tap_phim"` → `parents[2]/"tap_phim"` (= `tools/tap_phim`); usage và chú thích `/tep` đổi đường dẫn. `/tep/<tên>` nay đọc `.luau` trong `tools/v32di/direct/`.
- `chup_nhanh.py` (sửa sau rà soát, 08/12): `POST /ghi/<đường tương đối>` ghi tới `<gốc repo>/<đường>`; chỉ nhận đường `.json` dưới một thư mục `di/` của một tập (vd `tap_rua_xe_di/di/do/S01.json`), cấm `..`, đường tuyệt đối, ổ đĩa, gạch ngược, ra ngoài gốc: trả 403; tự tạo thư mục cha, trả `ok <số byte>`. Tên trần (không có `/`) vẫn ghi vào thư mục ra như cũ. Cổng mặc định 8795 -> **8895** (V3.2_Di; 8896 vẫn là `http.server` nạp module). Thêm `--khong_cua_so` (bỏ tìm cửa sổ, chỉ để thử `/ghi`), `--goc <thư mục>` (gốc ghi, dùng cho phép thử), `--key` không còn bắt buộc khi có `--khong_cua_so`. Phép thử: `thu/thu_ghi.py`.
- `chup_studio.py`: `giu_luot`: `parents[0]/"tap_phim"` → `parents[2]/"tap_phim"`; usage đổi đường dẫn.
- `test_ghep.py`: `test_tra_asset_…` in "BỎ QUA" và thoát khi không có `kit2/tra_asset.py` (máy này không có Kit `Character Kit.rbxl`/catalog đầy đủ, không chép `kit2/`).
- `dien.luau` `M.dat` (T4, 08/12): thêm bậc xoắn dọc trục. Tay: `xoay(j, quay(XUONG, d.Unit) * A(0, g(S, "twA"..n), 0))`, khoá mới `twAL`/`twAR`; chân: `... * A(hp + cui, 0, 0) * A(0, g(S, "twH"..n), 0)`, khoá mới `twHL`/`twHR`. Mặc định 0 nên động tác Lua cũ giữ nguyên. Không dùng tên `twL`/`twR` vì `D.thinking` (DongTac.luau:61) đã đặt `twR = .2` mà trước đây dien bỏ qua; đọc nó sẽ đổi hình `thinking`/`nghieng_dau`.

## Kiểm T0 (08/12)
- `cd tools/v32di/direct && python -X utf8 test_ghep.py` → 0 hỏng (tra_asset bỏ qua). `test_chup_seek.py` đạt.
- Studio riêng `tap_rua_xe_di/di/DI_rua_xe.rbxlx` (place XML tối thiểu: StreamingEnabled tắt, CharacterAutoLoads tắt, HttpEnabled bật), máy chủ `python -m http.server 8896`. Nạp `nap.luau` rồi `_G.DF_NAP` dien, kiem_khung, quay (DongTac nạp kèm): không lỗi. FNV Studio = `ghep.py fnv`: dien 24b4ec78 (T0; sau T4 đĩa là 0d3e56fd vì thêm khoá xoắn, xem dòng `dien.luau` M.dat; luôn kiểm lại bằng `ghep.py fnv`), DongTac 8745fd99, quay 1a2501fc, kiem_khung f881bef3.
