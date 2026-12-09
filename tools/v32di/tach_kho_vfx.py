"""V3.2_Di T24.5 · Tách kho hiệu ứng V4.2 từ file .rbxlx ra các file .luau (chỉ đọc nguồn, không eval).
Đọc bằng @lune/roblox (T26.4, thay xml.etree). Lấy mọi ModuleScript dưới ReplicatedStorage/KHO (kể cả lồng nhau), ghi <ra>/<Tên>.luau (UTF-8, LF).
Nguồn rbxlx không có module tên `dieu_phoi`: máy phát hạt bộ p3 là `p3_may` (giống từng byte logs/kho_vfx/p3/dieu_phoi.luau),
nên ghi thêm `dieu_phoi.luau` = nội dung p3_may. Tên module trùng thì báo ra stderr và giữ bản đầu.
Chạy: python -I -X utf8 tools/v32di/tach_kho_vfx.py [--rbxlx <file>] [--ra <thư mục>]   (thoát 0 đạt, 2 lỗi nguồn)"""
import argparse, json, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import lune_chay

GOC = pathlib.Path(__file__).resolve().parent.parent.parent
RBXLX_MAC_DINH = GOC / "logs/kho_vfx/KHO_HIEU_UNG_du977.rbxlx"
RA_MAC_DINH = GOC / "logs/v32di/kho_vfx_luau"
LUNE_TACH = pathlib.Path(__file__).resolve().parent / "lune" / "tach_kho_vfx.luau"


def tach(rbxlx, ra, canh_bao=None):
    """Đọc .rbxlx bằng @lune/roblox (tools/v32di/lune/tach_kho_vfx.luau), ghi mọi ModuleScript dưới ReplicatedStorage/KHO ra <ra>/<Tên>.luau;
    trả danh sách tên đã ghi (theo thứ tự trong file). ValueError nếu thiếu file, rbxlx không đọc được, hoặc không có ReplicatedStorage/KHO."""
    rbxlx, ra = pathlib.Path(rbxlx), pathlib.Path(ra)
    canh_bao = canh_bao if canh_bao is not None else []
    if not rbxlx.is_file():
        raise ValueError(f"không có file rbxlx: {rbxlx}")
    ra.mkdir(parents=True, exist_ok=True)
    try:
        p = lune_chay.chay(LUNE_TACH, rbxlx, ra, timeout=300)
    except (FileNotFoundError, subprocess.TimeoutExpired) as e:
        raise ValueError(f"không chạy được lune để đọc {rbxlx}: {e}")
    try:
        j = json.loads(p.stdout.strip().splitlines()[-1])
    except (ValueError, IndexError):
        raise ValueError(f"lune lỗi khi đọc {rbxlx}: {(p.stderr or p.stdout).strip()[:300]}")
    if not j.get("ok"):
        raise ValueError(j.get("loi") or f"lune lỗi khi đọc {rbxlx}")
    canh_bao.extend(j.get("bo_qua") or [])
    return list(j["ten"])


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("--rbxlx", default=str(RBXLX_MAC_DINH))
    ap.add_argument("--ra", default=str(RA_MAC_DINH))
    a = ap.parse_args()
    cb = []
    try:
        ten = tach(a.rbxlx, a.ra, cb)
    except ValueError as e:
        print(f"LỖI: {e}", file=sys.stderr)
        return 2
    for m in cb:
        print("CẢNH BÁO:", m, file=sys.stderr)
    tong = sum(p.stat().st_size for p in pathlib.Path(a.ra).glob("*.luau"))
    print(f"đã tách {len(ten)} module vào {a.ra} ({tong/1024/1024:.2f} MB)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
