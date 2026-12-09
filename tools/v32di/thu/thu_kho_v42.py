# Phép thử kho_v42 (T24.1): 50 mẫu máy, 4 khối mẫu, kho hiệu ứng.
# Chạy: python -I -X utf8 tools/v32di/thu/thu_kho_v42.py   (thoát 0 = đạt)
import sys, pathlib, importlib.util

GOC = pathlib.Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("kho_v42", str(GOC / "kho_v42.py"))
kv = importlib.util.module_from_spec(spec)
spec.loader.exec_module(kv)

loi = []
def kt(dk, m):
    if not dk: loi.append(m)

mm = kv.mau_may()
kt(len(mm) == 50, f"mau_may {len(mm)} != 50")
kt("dolly_in" in mm, "thiếu dolly_in")
kt("front-medium" in kv.can_vai(), "front-medium không trong can_vai")
km = kv.khoi_mau()
kt(km.get("chuan") == {"cao": 5.48, "rong": 2.0, "sau": 1.1}, f"khoi_mau chuan {km.get('chuan')}")
kt(km.get("hoc_sinh") == {"cao": 5.0, "rong": 1.75, "sau": 1.0}, "khoi_mau hoc_sinh")
kt(set(km) == {"tre_em", "hoc_sinh", "chuan", "nguoi_gia"}, f"khoi_mau khoá {set(km)}")
kv_ = kv.kho_vfx()
kt(len(kv_) == 774, f"kho_vfx {len(kv_)} != 774")
dau = next(iter(kv_))
kt(dau and kv_[dau].get("id") == dau, "kho_vfx id không khớp khoá")
kt(all("loai" in m for m in kv_.values()), "kho_vfx thiếu loai")
try:
    kv.khoi_mau(duong="khong_ton_tai.lua"); kt(False, "khoi_mau thiếu file không ném ValueError")
except ValueError: pass

if loi:
    print("HỎNG:")
    for m in loi: print(" -", m)
    sys.exit(1)
print(f"ĐẠT: {len(mm)} mẫu máy, {len(km)} khối mẫu, {len(kv_)} hiệu ứng")
