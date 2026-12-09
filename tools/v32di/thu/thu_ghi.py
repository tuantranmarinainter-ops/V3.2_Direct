"""Phép thử máy chủ ghi của chup_nhanh.py (V3.2_Di): POST /ghi/<đường tương đối>.
Chạy: python -I -X utf8 tools/v32di/thu/thu_ghi.py  (thoát 0 = đạt)
Chạy chup_nhanh.py thật (--khong_cua_so --goc <thư mục tạm>) ở một cổng tạm; không đụng repo, không cần Studio."""
import http.client
import os
import socket
import subprocess
import sys
import tempfile
import threading
import time

V32DI = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHUP = os.environ.get("DI_CHUP") or os.path.join(V32DI, "direct", "chup_nhanh.py")


def cong_trong():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def post(cong, duong, than=b"[]"):
    c = http.client.HTTPConnection("127.0.0.1", cong, timeout=5)
    c.request("POST", duong, body=than)
    r = c.getresponse()
    return r.status, r.read().decode("utf-8", "replace")


def main():
    loi = []
    with tempfile.TemporaryDirectory() as tmp:
        goc = os.path.join(tmp, "goc")
        ra = os.path.join(tmp, "ra")
        os.makedirs(goc)
        cong = cong_trong()
        pr = subprocess.Popen([sys.executable, "-I", "-X", "utf8", CHUP, ra, "--khong_cua_so", "--goc", goc,
                               "--cong", str(cong), "--phut", "1"],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True, encoding="utf-8")
        dong = []
        threading.Thread(target=lambda: [dong.append(x) for x in pr.stdout], daemon=True).start()
        for _ in range(100):
            if any("SẴN" in x for x in dong) or pr.poll() is not None:
                break
            time.sleep(0.1)
        try:
            if not any("SẴN" in x for x in dong):
                loi.append("máy chủ không lên: %r" % dong[-5:])
            else:
                than = b'[{"ma":"A1"}]'
                st, tx = post(cong, "/ghi/tap_x_di/di/do/S01.json", than)
                f = os.path.join(goc, "tap_x_di", "di", "do", "S01.json")
                if st != 200:
                    loi.append("ghi hợp lệ: HTTP %d %r" % (st, tx))
                if str(len(than)) not in tx:
                    loi.append("ghi hợp lệ: thân trả lời thiếu số byte %d: %r" % (len(than), tx))
                if not os.path.isfile(f) or open(f, "rb").read() != than:
                    loi.append("ghi hợp lệ: file đích sai hoặc thiếu")
                st, _ = post(cong, "/ghi/tap_x_di/di/do/S01.sang.json", than)
                if st != 200:
                    loi.append(".sang.json: HTTP %d" % st)
                cam = [
                    ("dấu ..", "/ghi/tap_x_di/di/../../ngoai.json"),
                    ("%2e%2e", "/ghi/tap_x_di/di/%2e%2e/%2e%2e/ngoai.json"),
                    ("ngoài di/", "/ghi/tap_x_di/khac/S01.json"),
                    ("di ở gốc", "/ghi/di/S01.json"),
                    ("tuyệt đối", "/ghi//C:/Windows/x.json"),
                    ("ổ đĩa", "/ghi/C:/tap_x_di/di/x.json"),
                    ("gạch ngược", "/ghi/tap_x_di%5Cdi%5Cx.json"),
                    ("sai đuôi", "/ghi/tap_x_di/di/do/S01.txt"),
                ]
                for ten, d in cam:
                    st, tx = post(cong, d)
                    if st != 403:
                        loi.append("%s: cần 403, được %d %r" % (ten, st, tx))
                if os.path.exists(os.path.join(tmp, "ngoai.json")) or os.path.exists(os.path.join(goc, "ngoai.json")):
                    loi.append("file ngoài phạm vi đã bị ghi")
                st, _ = post(cong, "/ghi/manifest.json", b"{}")
                if st != 200 or not os.path.isfile(os.path.join(ra, "manifest.json")):
                    loi.append("tên trần (kiểu cũ) không còn ghi vào thư mục ra: %d" % st)
        finally:
            try:
                c = http.client.HTTPConnection("127.0.0.1", cong, timeout=3)
                c.request("GET", "/xong")
                c.getresponse().read()
            except OSError:
                pass
            try:
                pr.wait(timeout=8)
            except subprocess.TimeoutExpired:
                pr.kill()
    print("THU ghi %s %d" % ("DAT" if not loi else "HONG", len(loi)))
    for x in loi:
        print("   - " + x)
    sys.exit(1 if loi else 0)


if __name__ == "__main__":
    main()
