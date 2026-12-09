# -*- coding: utf-8 -*-
"""MÁY KHO CHUNG (gộp 8 bản chuyen_tep.py). Studio (HttpService) và Python trao dữ liệu qua cổng cố định, chỉ nghe 127.0.0.1.

  python -I -X utf8 tools/kho_kit/may_kho.py --cong 8786 [--goc <thư mục kho>] [--toi-da-mb 64]

  GET  /get/<tên>   đọc tệp trong kho (tên có thể có thư mục con a/b.txt)
  POST /put/<tên>   ghi thân yêu cầu vào kho (ghi nguyên tử: tệp tạm cùng thư mục rồi os.replace)
  GET  /tep/<tên>   đọc tệp .luau/.json/.txt nằm cạnh may_kho.py (nap_kit.luau, rai_do.luau...)
  GET  /ping        trả "ok"
Đường tập cho máy chấm V3.2 (chỉ bật khi có --tap-goc <gốc dự án>; không có cờ thì 404):
  GET  /tap/<tập>/<rel>          byte tệp trong thư mục tập (<tập> = một thư mục trực tiếp dưới gốc dự án)
  GET  /stat/<tập>/<rel>         JSON {"co","co_byte","mtime"} (thiếu -> co=false, 200)
  GET  /ls/<tập>/<thư mục>?mau=  JSON mảng tên (glob * ? ở tên cuối, không phân biệt hoa thường), sắp theo byte
  GET  /goc/<rel>                tệp gốc dự án trong danh sách trắng GOC_TRANG (ngoài danh sách 403)
  GET  /kiem/<ten>.luau          nguồn trong tools/v32/kiem_luau/ (nạp vào Studio)
  GET  /gio?y=&mo=&d=&h=&mi=&s=  time.mktime giờ máy (cho doc.gio_dia_phuong)
  POST /cong/<tập>/<b>[?thu=1]   ghi <tập>/<b>/kiem_<b>.json (b2 b3 b4 b8 km) hoặc logs/kiem_kich_ban/<tập>_b5.md (b5);
                                 ?thu=1 ghi cạnh dưới tên .studio.json / _b5.studio.md. Không ghi tệp nào khác.
Mặc định gốc = <dự án>/kho_kit/du_lieu. Chặn: tên rỗng, "..", đường tuyệt đối, ổ đĩa (C:), dấu \\, byte NUL, symlink trên đường đi,
đường sau khi resolve thoát khỏi gốc. Quá --toi-da-mb thì 413. Lỗi trả mã 400/403/404/413, không lộ đường dẫn thật.
"""
import argparse, json, os, re, sys, tempfile, time, urllib.parse
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass

AQUI = Path(__file__).resolve().parent
TEP_OK = {".luau", ".json", ".txt"}
GOC_TRANG = {  # tệp gốc dự án máy chấm được đọc qua /goc (Quyết định 4 của kế hoạch kiem_luau)
    "Roblox_Story_Director_Prompt_V3_2_Ro.md", "tools/v32/khoi_gon.json",
    "tools/kho_kit/mat_cam.json", "tools/mat_dong/kiem_hien/render_ok.json",
}
KHAU_JSON = {"b2", "b3", "b4", "b8", "km"}


class Cam(Exception):
    def __init__(self, ma, msg): self.ma, self.msg = ma, msg


def duong_an_toan(goc, ten, cho_phep_chua_co=True):
    """Trả Path an toàn trong gốc hoặc ném Cam."""
    if not ten or "\x00" in ten or "\\" in ten or ":" in ten or ten.startswith("/") or ten.startswith("~"):
        raise Cam(400, "tên không hợp lệ")
    phan = ten.split("/")
    if any(p in ("", ".", "..") for p in phan): raise Cam(400, "tên không hợp lệ")
    if any(p.endswith((" ", ".")) for p in phan): raise Cam(400, "tên không hợp lệ")  # Windows bỏ dấu cách/chấm cuối
    g = Path(goc).resolve(); cur = g
    for p in phan:
        cur = cur / p
        if os.path.islink(cur): raise Cam(403, "cấm symlink")
    kq = (g / ten).resolve()
    try: kq.relative_to(g)
    except ValueError: raise Cam(403, "ngoài gốc")
    return kq


def _ghi_nguyen_tu(f, body):
    f.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=str(f.parent))
    try:
        with os.fdopen(fd, "wb") as o: o.write(body); o.flush(); os.fsync(o.fileno())
        os.replace(tmp, f)
    except Exception:
        try: os.unlink(tmp)
        except OSError: pass
        raise


def _glob_re(g):  # chỉ * và ? là đặc biệt; không phân biệt hoa thường (như pathlib.glob trên Windows)
    return re.compile("^" + "".join(".*" if c == "*" else "." if c == "?" else re.escape(c) for c in g) + "$", re.I | re.S)


def tao_may(goc, cong=8786, toi_da=64 * 1024 * 1024, tap_goc=None):
    goc = Path(goc); goc.mkdir(parents=True, exist_ok=True)
    tap_goc = Path(tap_goc).resolve() if tap_goc else None

    class H(BaseHTTPRequestHandler):
        def log_message(self, *a): pass

        def tra(self, data, ma=200):
            if isinstance(data, str): data = data.encode("utf-8")
            self.send_response(ma); self.send_header("Content-Type", "application/octet-stream")
            self.send_header("Content-Length", str(len(data))); self.end_headers(); self.wfile.write(data)

        def tach(self):
            if self.path[:7].lower() == "http://":  # request-target dạng tuyệt đối (một số client HTTP): lấy phần đường + query
                u = urllib.parse.urlsplit(self.path)
                self.path = u.path + ("?" + u.query if u.query else "")
            p = self.path.split("?", 1)[0]
            return urllib.parse.unquote(p).lstrip("/").split("/", 1) if p.count("/") else [p, ""]

        def tach_tap(self):
            """/<lệnh>/<tập>/<rel> -> (tập, rel, query dict). <tập> là đúng một đoạn (tách TRƯỚC khi giải mã %2F)."""
            raw, _, q = self.path.partition("?")
            parts = raw.lstrip("/").split("/", 2)
            tap = urllib.parse.unquote(parts[1]) if len(parts) > 1 else ""
            rel = urllib.parse.unquote(parts[2]) if len(parts) > 2 else ""
            if "/" in tap: raise Cam(400, "tên tập không hợp lệ")
            return tap, rel, urllib.parse.parse_qs(q)

        def thu_muc_tap(self, tap, ghi=False):
            """Tập = thư mục dưới gốc dự án, tên không bắt đầu bằng '.', và có tap.json hoặc một thư mục khâu (b2 b3 b4 b5 b8 km).
            Không đạt: GET 404, POST /cong 403 (không tạo thư mục)."""
            ma = 403 if ghi else 404
            if tap.startswith("."): raise Cam(ma, "khong phai tap")
            d = duong_an_toan(tap_goc, tap)
            if not d.is_dir(): raise Cam(404, "khong co tap")
            if not ((d / "tap.json").is_file() or any((d / k).is_dir() for k in ("b2", "b3", "b4", "b5", "b8", "km"))):
                raise Cam(ma, "khong phai tap")
            return d

        def duong_tap_get(self, lenh):
            if lenh == "gio":
                q = urllib.parse.parse_qs(self.path.partition("?")[2])
                try:
                    v = [int(q[k][0]) for k in ("y", "mo", "d", "h", "mi", "s")]
                    return self.tra(str(int(time.mktime(tuple(v) + (0, 0, -1)))))
                except (KeyError, ValueError, OverflowError, OSError): raise Cam(400, "tham số giờ không hợp lệ")
            if lenh == "goc":
                rel = urllib.parse.unquote(self.path.partition("?")[0].lstrip("/").split("/", 1)[1] if "/" in self.path.lstrip("/") else "")
                if rel not in GOC_TRANG: raise Cam(403, "ngoài danh sách trắng")
                f = duong_an_toan(tap_goc, rel)
                return self.tra(f.read_bytes()) if f.is_file() else self.tra("khong co", 404)
            if lenh == "kiem":
                ten = urllib.parse.unquote(self.path.partition("?")[0].lstrip("/").split("/", 1)[1] if "/" in self.path.lstrip("/") else "")
                if "/" in ten or not ten.endswith(".luau"): raise Cam(400, "tên không hợp lệ")
                f = duong_an_toan(tap_goc / "tools" / "v32" / "kiem_luau", ten)
                return self.tra(f.read_bytes()) if f.is_file() else self.tra("khong co", 404)
            tap, rel, q = self.tach_tap()
            d = self.thu_muc_tap(tap)
            if lenh == "tap":
                f = duong_an_toan(d, rel)
                if not f.is_file(): return self.tra("khong co", 404)
                if f.stat().st_size > toi_da: return self.tra("qua lon", 413)
                return self.tra(f.read_bytes())
            if lenh == "stat":
                f = duong_an_toan(d, rel)
                if not f.exists(): return self.tra(json.dumps({"co": False, "co_byte": 0, "mtime": 0}))
                st = f.stat()
                return self.tra(json.dumps({"co": True, "co_byte": st.st_size, "mtime": st.st_mtime}))
            if lenh == "ls":
                sub = d if rel == "" else duong_an_toan(d, rel)
                if not sub.is_dir(): return self.tra("[]")
                rx = _glob_re(q.get("mau", ["*"])[0])
                return self.tra(json.dumps(sorted(x.name for x in sub.iterdir() if rx.match(x.name)), ensure_ascii=False))

        def do_GET(self):
            try:
                lenh, ten = (self.tach() + [""])[:2]
                if lenh == "ping": return self.tra("ok")
                if lenh in ("tap", "stat", "ls", "goc", "kiem", "gio") and tap_goc is not None:
                    return self.duong_tap_get(lenh)
                if lenh == "get":
                    f = duong_an_toan(goc, ten)
                    if not f.is_file(): return self.tra("khong co", 404)
                    if f.stat().st_size > toi_da: return self.tra("qua lon", 413)
                    return self.tra(f.read_bytes())
                if lenh == "tep":
                    f = duong_an_toan(AQUI, ten)
                    if f.suffix not in TEP_OK or not f.is_file(): return self.tra("khong co", 404)
                    return self.tra(f.read_bytes())
                self.tra("?", 404)
            except Cam as e: self.tra(e.msg, e.ma)
            except Exception: self.tra("loi", 500)

        def ghi_cong(self):
            try: n = int(self.headers.get("Content-Length", "-1"))
            except ValueError: n = -1
            if n < 0: return self.tra("thieu Content-Length", 400)
            if n > toi_da: return self.tra("qua lon", 413)
            body = self.rfile.read(n)  # đọc hết thân trước khi từ chối, để client không bị ngắt kết nối giữa chừng
            tap, b, q = self.tach_tap()
            if b not in KHAU_JSON and b != "b5": raise Cam(403, "khâu không được ghi")
            d = self.thu_muc_tap(tap, True)
            thu = q.get("thu", [""])[0] == "1"
            if b == "b5":
                f = duong_an_toan(tap_goc, "logs/kiem_kich_ban/%s_b5%s.md" % (tap, ".studio" if thu else ""))
            else:
                f = duong_an_toan(d, "%s/kiem_%s%s.json" % (b, b, ".studio" if thu else ""))
            _ghi_nguyen_tu(f, body)
            self.tra(str(len(body)))

        def do_POST(self):
            try:
                lenh, ten = (self.tach() + [""])[:2]
                if lenh == "cong" and tap_goc is not None: return self.ghi_cong()
                if lenh != "put": return self.tra("?", 404)
                try: n = int(self.headers.get("Content-Length", "-1"))
                except ValueError: n = -1
                if n < 0: return self.tra("thieu Content-Length", 400)
                if n > toi_da: return self.tra("qua lon", 413)
                f = duong_an_toan(goc, ten)
                body = self.rfile.read(n)
                f.parent.mkdir(parents=True, exist_ok=True)
                # chặn symlink ở thư mục cha vừa tạo
                duong_an_toan(goc, ten)
                fd, tmp = tempfile.mkstemp(prefix=".tmp_", dir=str(f.parent))
                try:
                    with os.fdopen(fd, "wb") as o: o.write(body); o.flush(); os.fsync(o.fileno())
                    os.replace(tmp, f)
                except Exception:
                    try: os.unlink(tmp)
                    except OSError: pass
                    raise
                self.tra(str(len(body)))
            except Cam as e: self.tra(e.msg, e.ma)
            except Exception: self.tra("loi", 500)

    return ThreadingHTTPServer(("127.0.0.1", cong), H)


def main(argv=None):
    ap = argparse.ArgumentParser(description="Máy kho chung")
    ap.add_argument("--cong", type=int, default=8786)
    ap.add_argument("--goc", default=str(AQUI.parents[1] / "kho_kit" / "du_lieu"))
    ap.add_argument("--toi-da-mb", type=float, default=64)
    ap.add_argument("--tap-goc", default=None, help="gốc dự án: bật đường /tap /stat /ls /goc /kiem /gio /cong cho máy chấm V3.2")
    a = ap.parse_args(argv)
    sv = tao_may(a.goc, a.cong, int(a.toi_da_mb * 1024 * 1024), a.tap_goc)
    print("SẴN 127.0.0.1:%d gốc=%s" % (a.cong, Path(a.goc).resolve()), flush=True)
    try: sv.serve_forever()
    except KeyboardInterrupt: pass


if __name__ == "__main__":
    main()
