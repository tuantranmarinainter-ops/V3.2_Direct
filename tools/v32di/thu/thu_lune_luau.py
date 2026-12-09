"""V3.2_Di T26.3 · phép thử: chạy thu_dong_tac.luau bằng lune (không cần Studio).
Hai chiều: bản thật phải in `THU dong_tac DAT` (thoát 0); bản hỏng có chủ ý (--hong) phải in `THU dong_tac HONG` (thoát 1).
Chạy: python -I -X utf8 tools/v32di/thu/thu_lune_luau.py"""
import pathlib
import re
import subprocess
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import lune_chay  # noqa: E402

SCRIPT = "tools/v32di/lune/thu_dong_tac.luau"


def main():
    try:
        r = lune_chay.chay(SCRIPT)
    except FileNotFoundError as e:
        print("KHONG CO LUNE:", e)
        return 1
    except subprocess.TimeoutExpired:
        print("HONG: thu_dong_tac chạy quá giờ")
        return 1
    print(r.stdout.strip())
    if r.stderr.strip():
        print(r.stderr.strip())
    if r.returncode != 0 or "THU dong_tac DAT" not in r.stdout:
        print("HONG: bản thật không đạt (mã %d)" % r.returncode)
        return 1
    m = re.search(r"^so_dt (\d+)$", r.stdout, re.M)
    if not m or int(m.group(1)) < 58:
        print("HONG: so_dt thiếu hoặc < 58")
        return 1
    try:
        h = lune_chay.chay(SCRIPT, "--hong")
    except subprocess.TimeoutExpired:
        print("HONG: thu_dong_tac --hong chạy quá giờ")
        return 1
    if h.returncode != 1 or "THU dong_tac HONG" not in h.stdout or "zz_hong" not in h.stdout:
        print("HONG: ca hỏng có chủ ý không bị bắt:", h.returncode, h.stdout.strip(), h.stderr.strip())
        return 1
    print("OK thu_lune_luau (bản thật DAT, bản hỏng HONG)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
