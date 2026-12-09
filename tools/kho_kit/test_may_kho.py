# -*- coding: utf-8 -*-
"""Tự kiểm may_kho (không cần Studio). Chạy: python -I -X utf8 tools/kho_kit/test_may_kho.py"""
import os, sys, tempfile, threading, unittest, urllib.error, urllib.request
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI))
import may_kho as MK


def goi(cong, duong, data=None, method=None, raw_path=True):
    rq = urllib.request.Request(f"http://127.0.0.1:{cong}{duong}", data=data, method=method or ("POST" if data is not None else "GET"))
    try:
        with urllib.request.urlopen(rq, timeout=5) as r: return r.status, r.read()
    except urllib.error.HTTPError as e: return e.code, e.read()


class T(unittest.TestCase):
    @classmethod
    def setUpClass(c):
        c.tmp = Path(tempfile.mkdtemp()); c.goc = c.tmp / "goc"; c.goc.mkdir()
        (c.tmp / "bimat.txt").write_text("BI MAT", encoding="utf-8")
        c.sv = MK.tao_may(c.goc, 0, toi_da=1000)
        c.cong = c.sv.server_address[1]
        threading.Thread(target=c.sv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(c): c.sv.shutdown(); c.sv.server_close()

    def test_bind_local(self): self.assertEqual(self.sv.server_address[0], "127.0.0.1")

    def test_put_get(self):
        self.assertEqual(goi(self.cong, "/put/a.txt", b"xin chao")[0], 200)
        self.assertEqual(goi(self.cong, "/get/a.txt"), (200, b"xin chao"))
        self.assertEqual(goi(self.cong, "/put/sub/b.bin", bytes(range(256)))[0], 200)
        self.assertEqual(goi(self.cong, "/get/sub/b.bin")[1], bytes(range(256)))
        self.assertEqual(goi(self.cong, "/get/khongco")[0], 404)
        self.assertEqual(goi(self.cong, "/ping"), (200, b"ok"))

    def test_ghi_de_nguyen_tu(self):
        goi(self.cong, "/put/c.txt", b"v1"); goi(self.cong, "/put/c.txt", b"v2")
        self.assertEqual(goi(self.cong, "/get/c.txt")[1], b"v2")
        self.assertEqual([f for f in os.listdir(self.goc) if f.startswith(".tmp_")], [])

    def test_traversal(self):
        xau = ["/get/../bimat.txt", "/get/%2e%2e/bimat.txt", "/get/..%2fbimat.txt", "/get/a/../../bimat.txt",
               "/get//etc/passwd", "/get/C:/Windows/win.ini", "/get/C%3A%5CWindows%5Cwin.ini", "/get/..%5Cbimat.txt",
               "/get/%2fbimat.txt", "/get/a%00.txt", "/get/a./x", "/get/.", "/get/"]
        for d in xau:
            ma, body = goi(self.cong, d)
            self.assertIn(ma, (400, 403, 404), d); self.assertNotIn(b"BI MAT", body, d)
        for d in ("/put/../vuot.txt", "/put/%2e%2e/vuot.txt", "/put/..%5Cvuot.txt", "/put/C:/vuot.txt", "/put//tmp/vuot.txt"):
            self.assertIn(goi(self.cong, d, b"x")[0], (400, 403, 404), d)
        self.assertFalse((self.tmp / "vuot.txt").exists()); self.assertFalse(Path("C:/vuot.txt").exists())

    def test_gioi_han(self):
        self.assertEqual(goi(self.cong, "/put/lon.bin", b"x" * 1001)[0], 413)
        self.assertEqual(goi(self.cong, "/put/vua.bin", b"x" * 1000)[0], 200)
        self.assertFalse((self.goc / "lon.bin").exists())

    def test_symlink(self):
        ngoai = self.tmp / "ngoai"; ngoai.mkdir(); (ngoai / "s.txt").write_text("NGOAI", encoding="utf-8")
        try: os.symlink(ngoai, self.goc / "lk", target_is_directory=True)
        except (OSError, NotImplementedError) as e: self.skipTest(f"không tạo được symlink: {e}")
        self.assertIn(goi(self.cong, "/get/lk/s.txt")[0], (403, 404))
        self.assertIn(goi(self.cong, "/put/lk/moi.txt", b"x")[0], (403, 404))
        self.assertFalse((ngoai / "moi.txt").exists())

    def test_tep_cap_nhat_chi_trong_thu_muc_tool(self):
        self.assertEqual(goi(self.cong, "/tep/may_kho.py")[0], 404)  # .py không phục vụ
        self.assertIn(goi(self.cong, "/tep/../to_tinh/HUONG_DAN.md")[0], (400, 403, 404))
        self.assertIn(goi(self.cong, "/tep/%2e%2e/x.luau")[0], (400, 403, 404))

    def test_post_get_sai(self):
        self.assertEqual(goi(self.cong, "/get/a.txt", b"x", method="POST")[0], 404)
        self.assertEqual(goi(self.cong, "/put/a.txt", method="POST", data=b"")[0], 200)


if __name__ == "__main__":
    unittest.main(verbosity=2)
