"""V3.2_Direct · kiểm "máy khác": chạy tuần tự, ghi từng lệnh + mã thoát. Chạy từ gốc gói:
  python -I -X utf8 kiem_may_khac.py [--ra docs/KIEM_MAY_KHAC_chay.md]
Không cần Roblox Studio. Thoát 0 khi mọi bước đều như mong đợi."""
import glob
import json
import os
import re
import shutil
import subprocess
import sys

GOC = os.path.dirname(os.path.abspath(__file__))
os.chdir(GOC)
PY = [sys.executable, "-I", "-X", "utf8"]
KQ = []  # (lệnh, mã thoát, mong đợi, ghi chú)


def chay(ten, lenh, mong=0, timeout=600):
    r = subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=timeout)
    ok = r.returncode == mong
    KQ.append((ten, r.returncode, mong, ok, (r.stdout + r.stderr)))
    print("%-4s exit=%s  %s" % ("ĐẠT" if ok else "LỖI", r.returncode, ten))
    return r


chay("python -I -X utf8 cai_dat.py", PY + ["cai_dat.py"])
for f in sorted(glob.glob("tools/v32di/thu/thu_*.py")):
    chay("python -I -X utf8 " + f.replace("\\", "/"), PY + [f])

r = chay("chay_di.py tap_bong_bay_di k1 xong", PY + ["tools/v32di/chay_di.py", "tap_bong_bay_di", "k1", "xong"])
dem = {m: len(re.findall(r"^BÁO " + m, r.stdout, re.M)) for m in ("K1-11", "K1-12", "K1-13")}
chan = len(re.findall(r"^CHẶN ", r.stdout, re.M))
ok = dem == {"K1-11": 5, "K1-12": 3, "K1-13": 1} and chan == 0
KQ.append(("  -> đếm BÁO tập Bóng bay: %s, CHẶN %d (mong 5/3/1, 0)" % (dem, chan), 0 if ok else 1, 0, ok, ""))
print("%-4s %s" % ("ĐẠT" if ok else "LỖI", KQ[-1][0]))

# tập giả định: khuôn + tập V4.2 mẫu có trong gói
GD = "tap_gia_dinh_di"
shutil.rmtree(GD, ignore_errors=True)
os.makedirs(GD)
json.dump({"quy_trinh": "v32di", "ten": "Tập giả định (kiểm máy khác)"}, open(GD + "/tap.json", "w", encoding="utf-8"), ensure_ascii=False)
chay("k0 kich_ban (tập V4.2 mẫu thu/mau_v42)", PY + ["tools/v32di/chay_di.py", GD, "k0", "kich_ban", "tools/v32di/thu/mau_v42"])
chay("k1 khung (sinh shot.luau khung từ cau.json)", PY + ["tools/v32di/chay_di.py", GD, "k1", "khung"])
sl = GD + "/di/shot.luau"
s = open(sl, encoding="utf-8", newline="").read()
ph = lambda h: '{ y_do = "giới thiệu", cam_xuc = "vui", hanh_dong = "%s", vat_chung = "không", phia_truc = "trái", co_canh = "trung", anh_sang = "sáng", noi_sau = "cắt" }' % h
body = ('return {\n\tfps = 24, dai_s = 4.2,\n\tvai_dung = { K = { dang = "hoc_sinh" }, SU = { dang = "chuan" } },\n\tshot = {\n'
        '\t\t{ id = "S01", t0 = 0, t1 = 1.25, phieu = %s, vai = { K = { dt = { { "standing_idle", 0 } }, moc = { 0.5 } } }, may = {} },\n'
        '\t\t{ id = "S02", t0 = 1.25, t1 = 3, phieu = %s, vai = { K = { dt = { { "standing_idle", 1.25 } }, moc = { 2 } }, SU = { dt = { { "standing_idle", 1.25 } }, moc = {} } }, may = {} },\n'
        '\t\t{ id = "S03", t0 = 3, t1 = 4.2, phieu = %s, vai = { K = { dt = { { "standing_idle", 3 } }, moc = { 3.5 } } }, may = {} },\n\t},\n}\n') % (ph("K chào"), ph("K nói chuyện"), ph("tạm biệt"))
open(sl, "w", encoding="utf-8", newline="").write(s[:s.rindex("\nreturn {") + 1] + body)
chay("k1 xong (tập giả định, phiếu đã điền)", PY + ["tools/v32di/chay_di.py", GD, "k1", "xong"])
chay("phu_de (sinh cau_phu_de.json)", PY + ["tools/v32di/chay_di.py", GD, "phu_de"])
chay("trang_thai", PY + ["tools/v32di/chay_di.py", GD, "trang_thai"])
chay("k2 bat (chỉ ghi giờ + in lệnh; phần Studio bỏ qua)", PY + ["tools/v32di/chay_di.py", GD, "k2", "bat"])
chay("k4 xong (cần Studio: phải DỪNG vì chưa qua kiểm mặt)", PY + ["tools/v32di/chay_di.py", GD, "k4", "xong"], mong=1)

sai = [k for k in KQ if not k[3]]
out = ["# Kết quả chạy kiem_may_khac.py", ""] + ["- %s `%s` -> exit %s (mong %s)" % ("ĐẠT" if k[3] else "LỖI", k[0], k[1], k[2]) for k in KQ]
if "--ra" in sys.argv:
    p = sys.argv[sys.argv.index("--ra") + 1]
    open(p, "w", encoding="utf-8", newline="\n").write("\n".join(out) + "\n")
print("\n%s: %d bước, %d lỗi" % ("ĐẠT" if not sai else "LỖI", len(KQ), len(sai)))
sys.exit(1 if sai else 0)
