"""V3.2_Direct · kiểm môi trường. Chạy: python -I -X utf8 cai_dat.py
In bảng ĐẠT/THIẾU. KHÔNG tự tải gì. Thoát 0 khi mọi mục BẮT BUỘC đạt, 1 khi thiếu mục bắt buộc."""
import importlib.util
import os
import shutil
import subprocess
import sys

GOC = os.path.dirname(os.path.abspath(__file__))
LUNE_VER = "0.11.1"
LUNE_ZIP = "https://github.com/lune-org/lune/releases/download/v%s/lune-%s-windows-x86_64.zip" % (LUNE_VER, LUNE_VER)
bang = []  # (mục, trạng thái, ghi chú, bắt buộc)


def them(muc, ok, ghi, bat_buoc=True):
    bang.append((muc, "ĐẠT" if ok else "THIẾU", ghi, bat_buoc))


def chay(lenh):
    try:
        r = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=30)
        return r.returncode, (r.stdout or r.stderr).strip().splitlines()[:1]
    except Exception as e:
        return 1, [str(e)]


# 1. Python
v = sys.version_info
them("Python >= 3.10", v >= (3, 10), "đang chạy %d.%d.%d" % v[:3])

# 2. gói pip
for ten, mod in (("numpy", "numpy"), ("scipy", "scipy"), ("Pillow", "PIL")):
    ok = importlib.util.find_spec(mod) is not None
    them("pip: " + ten, ok, "" if ok else "python -m pip install -r requirements.txt")

# 3. lune 0.11.1: LUNE -> PATH -> %LOCALAPPDATA%\lune\0.11.1
cand = []
e = os.environ.get("LUNE")
if e:
    cand.append(e)
w = shutil.which("lune")
if w:
    cand.append(w)
la = os.environ.get("LOCALAPPDATA", "")
if la:
    cand.append(os.path.join(la, "lune", LUNE_VER, "lune.exe"))
lune = next((c for c in cand if os.path.isfile(c)), None)
if lune:
    rc, out = chay([lune, "--version"])
    ban = out[0] if out else ""
    them("lune " + LUNE_VER, rc == 0 and LUNE_VER in ban, "%s (%s)" % (lune, ban))
else:
    them("lune " + LUNE_VER, False, "không thấy (đã tìm LUNE, PATH, %%LOCALAPPDATA%%/lune/%s)" % LUNE_VER)
    print("Tải tay lune (PowerShell), rồi chạy lại cai_dat.py:")
    print(r'  $d = "$env:LOCALAPPDATA\lune\%s"; New-Item -ItemType Directory -Force $d | Out-Null' % LUNE_VER)
    print(r'  Invoke-WebRequest %s -OutFile "$d\lune.zip"' % LUNE_ZIP)
    print(r'  Expand-Archive "$d\lune.zip" $d -Force; & "$d\lune.exe" --version')
    print("  (hoặc đặt biến môi trường LUNE = đường dẫn lune.exe)\n")

# 4. ffmpeg / ffprobe (K0 nhận giọng, ghép phim)
for t in ("ffmpeg", "ffprobe"):
    env = {"ffmpeg": "DI_FFMPEG", "ffprobe": "DI_FFPROBE"}[t]
    p = os.environ.get(env) or shutil.which(t)
    them(t, bool(p and (os.path.isfile(p) or shutil.which(p))), p or "không thấy trên PATH (cài ffmpeg, hoặc đặt %s)" % env)

# 5. VieNeu (devtool, không bắt buộc)
vp = os.environ.get("VIENEU_PY", "")
them("VieNeu (devtool lồng tiếng)", bool(vp and os.path.isfile(vp)), vp or "không đặt VIENEU_PY: bỏ qua, K0 dùng giọng có sẵn từ tập V4.2", False)

# 6. gói có đủ tệp lõi
can = ["tools/v32di/chay_di.py", "tools/v32di/nguong.json", "tools/phim/mau_may.py", "tools/khoi_mau.lua",
       "logs/kho_vfx/muc_luc_giu.json", "quy_trinh_v42/kho/dong_tac.json", "tap_bong_bay_di/di/shot.luau"]
thieu = [c for c in can if not os.path.isfile(os.path.join(GOC, c))]
them("tệp lõi của gói", not thieu, "đủ %d tệp" % len(can) if not thieu else "thiếu: " + ", ".join(thieu))

w = max(len(b[0]) for b in bang)
print("%-*s  %-5s  %s" % (w, "Mục", "KQ", "Ghi chú"))
for muc, kq, ghi, bb in bang:
    print("%-*s  %-5s  %s%s" % (w, muc, kq, ghi, "" if bb else "  [không bắt buộc]"))
loi = [b for b in bang if b[1] == "THIẾU" and b[3]]
print("\n%s" % ("ĐẠT: đủ mục bắt buộc." if not loi else "THIẾU %d mục bắt buộc: %s" % (len(loi), ", ".join(b[0] for b in loi))))
sys.exit(1 if loi else 0)
