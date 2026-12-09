# Nguồn động tác Lua mới (V3.2_Di T3)

| File | Đường dẫn gốc | FNV-1a 32 | Byte |
|---|---|---|---|
| `dt/dong_tac_moi.luau` | `quy_trinh_hop_nhat/thu_vai/cai_loa_d16/dong_tac_moi.luau` (bản gốc) | `c1e956dc` | 12871 |
| `dt/dong_tac_moi.luau` | chép nguyên văn, không sửa (bản chép) | `c1e956dc` | 12871 |

Hai băm trùng (tính bằng `python -I -X utf8 tools/v32di/direct/ghep.py fnv <file>`).

Đây là mảnh mã 58 dòng `D.<ten> = {dur, f}`, không phải module: dùng biến cục bộ của `direct/DongTac.luau` (`D`, `sn`, `cong`, `T`, `V`, `k`, `buoc`...). `nap_dt.luau` chèn mảnh ngay trước dòng `M.D = D`, biên dịch bản ghép, rồi đăng ký các mục mới vào `DT.D`.

## Tên trùng (giữ bản cũ, quyết định 08/12)
3 tên đã có trong `DongTac.luau`: `tay_vao_tui`, `chap_tay`, `khoanh_tay`. Thêm thực 55 mục; `DT.D` từ 73 lên 128 (không phải 131).
