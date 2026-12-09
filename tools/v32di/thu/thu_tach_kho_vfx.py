# Phép thử tach_kho_vfx (T24.5): tách ModuleScript kho hiệu ứng từ .rbxlx ra file .luau.
# Chạy: python -I -X utf8 tools/v32di/thu/thu_tach_kho_vfx.py   (thoát 0 = đạt)
import sys, pathlib, importlib.util, tempfile, hashlib, subprocess

GOC = pathlib.Path(__file__).resolve().parent.parent
REPO = GOC.parent.parent
RBXLX = REPO / "logs/kho_vfx/KHO_HIEU_UNG_du977.rbxlx"
spec = importlib.util.spec_from_file_location("tach_kho_vfx", str(GOC / "tach_kho_vfx.py"))
tk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(tk)

loi = []
def kt(dk, m):
    if not dk: loi.append(m)

def bam(d):
    return {p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(pathlib.Path(d).glob("*.luau"))}

with tempfile.TemporaryDirectory() as tmp:
    ra = pathlib.Path(tmp) / "ra"
    ten = tk.tach(RBXLX, ra)
    kt(isinstance(ten, list) and len(ten) >= 7, f"tach trả {len(ten)} tên")
    kt((ra / "dieu_phoi.luau").is_file(), "thiếu dieu_phoi.luau")
    kho = [p for p in ra.glob("*_kho_*.luau")]
    kt(len(kho) >= 6, f"file kho bộ {len(kho)} < 6")
    kt((ra / "p3_may.luau").is_file() and (ra / "p3_tex_1.luau").is_file(), "thiếu p3_may / p3_tex_1")
    kt(b"\r" not in (ra / "dieu_phoi.luau").read_bytes(), "dieu_phoi còn CR")
    kt("function M.mo" in (ra / "dieu_phoi.luau").read_text(encoding="utf8"), "dieu_phoi không có M.mo")
    b1 = bam(ra)
    ten2 = tk.tach(RBXLX, ra)
    kt(sorted(ten) == sorted(ten2) and b1 == bam(ra), "chạy lần 2 khác kết quả")
    # thiếu rbxlx: ValueError rõ + dòng lệnh không traceback
    try:
        tk.tach(pathlib.Path(tmp) / "khong_co.rbxlx", ra); kt(False, "thiếu rbxlx không ném ValueError")
    except ValueError as e:
        kt("khong_co.rbxlx" in str(e), "thông báo thiếu file không nêu tên file")
    # rbxlx hỏng / không có KHO: ValueError, không traceback
    hong = pathlib.Path(tmp) / "hong.rbxlx"; hong.write_text("<roblox><Item", encoding="utf8")
    try:
        tk.tach(hong, ra); kt(False, "rbxlx hỏng không ném ValueError")
    except ValueError as e:
        kt("hong.rbxlx" in str(e), "thông báo rbxlx hỏng không nêu tên file")
    rong = pathlib.Path(tmp) / "rong.rbxlx"; rong.write_text('<roblox version="4"><Item class="ReplicatedStorage" referent="R1"><Properties><string name="Name">ReplicatedStorage</string></Properties></Item></roblox>', encoding="utf8")
    try:
        tk.tach(rong, ra); kt(False, "rbxlx không KHO không ném ValueError")
    except ValueError as e:
        kt("KHO" in str(e), "thông báo thiếu KHO không nêu KHO")
    p = subprocess.run([sys.executable, "-I", "-X", "utf8", str(GOC / "tach_kho_vfx.py"), "--rbxlx", str(pathlib.Path(tmp) / "khong_co.rbxlx"), "--ra", str(ra)],
                       capture_output=True, text=True, encoding="utf8")
    kt(p.returncode == 2, f"CLI thiếu rbxlx thoát {p.returncode}, cần 2")
    kt("Traceback" not in p.stderr + p.stdout and "khong_co.rbxlx" in p.stderr + p.stdout, "CLI thiếu rbxlx: có traceback hoặc không nêu file")

if loi:
    print("HỎNG:")
    for m in loi: print(" -", m)
    sys.exit(1)
print(f"ĐẠT: tách {len(ten)} module, {len(kho)} file kho, chạy lại cùng kết quả")
