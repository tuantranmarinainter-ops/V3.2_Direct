"""Giờ câu từ mp3: ffmpeg silencedetect (-35 dB, lặng >= 0,25 s).
Dùng: python -I -X utf8 tools/v32di/gio_cau.py <mp3> <ra.json>
Ra: [{"cau": n, "t0": giây, "t1": giây}] (n từ 1)."""
import json
import re
import subprocess
import sys

NGUONG_DB = "-35dB"
LANG_TOI_THIEU = 0.25
DOAN_TOI_THIEU = 0.05  # bỏ mẩu tiếng < 50 ms (nhiễu mã hóa)


def phat_hien(mp3):
    p = subprocess.run(
        ["ffmpeg", "-hide_banner", "-nostats", "-i", mp3, "-af",
         "silencedetect=noise=%s:d=%s" % (NGUONG_DB, LANG_TOI_THIEU),
         "-f", "null", "-"],
        capture_output=True, text=True, encoding="utf-8", errors="replace")
    log = p.stderr
    m = re.search(r"Duration:\s*(\d+):(\d+):([\d.]+)", log)
    if not m:
        raise RuntimeError("ffmpeg không đọc được thời lượng: " + mp3)
    tong = int(m.group(1)) * 3600 + int(m.group(2)) * 60 + float(m.group(3))
    bat = [float(x) for x in re.findall(r"silence_start:\s*(-?[\d.]+)", log)]
    ket = [float(x) for x in re.findall(r"silence_end:\s*(-?[\d.]+)", log)]
    return tong, bat, ket


def tinh_cau(tong, bat, ket):
    cau = []
    con_tro = 0.0
    for i, s in enumerate(bat):
        s = max(s, 0.0)
        if s - con_tro >= DOAN_TOI_THIEU:
            cau.append((con_tro, s))
        con_tro = ket[i] if i < len(ket) else tong
    if tong - con_tro >= DOAN_TOI_THIEU:
        cau.append((con_tro, tong))
    return [{"cau": n, "t0": round(a, 3), "t1": round(b, 3)}
            for n, (a, b) in enumerate(cau, 1)]


def chay(mp3, ra):
    kq = tinh_cau(*phat_hien(mp3))
    with open(ra, "w", encoding="utf-8") as f:
        json.dump(kq, f, ensure_ascii=False, indent=1)
    return kq


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit("Dùng: gio_cau.py <mp3> <ra.json>")
    k = chay(sys.argv[1], sys.argv[2])
    print("%d câu -> %s" % (len(k), sys.argv[2]))
