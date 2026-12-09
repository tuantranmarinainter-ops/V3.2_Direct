# -*- coding: utf-8 -*-
"""CHỤP NHANH TỪNG SHOT (tô tinh). Studio và máy chụp bắt tay qua HTTP: Studio đặt xong shot mới gọi, máy chụp
chờ HÌNH ĐỨNG YÊN rồi chụp, không chờ cố định 4 giây.

  python -I tools/v32di/direct/chup_nhanh.py <thư mục ra> --key D3-D5 [--crop x0,y0,x1,y1] [--xoay 90] [--phut 10]

Đường dẫn:  /chup/<tên>  chụp 1 ảnh (trả JSON: ms, số lần so, lệch cuối)
            /tep/<tên>   đọc tệp .luau trong tools/v32di/direct
            /ghi/<tên>   (POST) ghi JSON vào thư mục ra (tên trần, không có "/")
            /ghi/<đường tương đối>  (POST) ghi JSON tới <gốc repo>/<đường>; CHỈ nhận đường nằm dưới một thư mục `di/` của một tập
                         (vd tap_rua_xe_di/di/do/S01.json); có "..", đường tuyệt đối, ra ngoài gốc, hoặc không dưới `di/` thì trả 403.
                         Tự tạo thư mục cha, trả 200 kèm số byte. Cổng mặc định 8895 (V3.2_Di); 8896 là http.server nạp module.
            /hong/<tên>|<lý do>  Studio báo không chụp được (mặt chưa tải)
            /xong        in thống kê, ghi chup.json, dừng
"""
import argparse, ctypes, json, sys, time, urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
import numpy as np

GOC = Path(__file__).resolve().parents[3]  # v32di: tools/v32di/direct -> gốc repo
sys.path.insert(0, str(Path(__file__).resolve().parent))  # -I bỏ thư mục script khỏi sys.path
import chup_studio as CS
import chup_seek as SK
sys.stdout.reconfigure(encoding="utf-8")

__import__("sys").path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tap_phim")); import giu_luot; giu_luot.tu_argv("chup_nhanh")  # H5: có --phim tập mới thì phải có lượt đang mở
ap = argparse.ArgumentParser()
ap.add_argument("ra"); ap.add_argument("--key", default="")
ap.add_argument("--crop", default="1158,232,1766,1312"); ap.add_argument("--cong", type=int, default=8895)
ap.add_argument("--can", type=int, default=0, help="số ảnh phải có; thiếu thì thoát mã 1 (T.chup chia lô 45 s, dễ quên lô sau)")
ap.add_argument("--nguong", type=float, default=0.35, help="lệch trung bình (0-255) giữa 2 khung để coi là đứng yên")
ap.add_argument("--toi_da", type=float, default=2.5, help="giây chờ tối đa 1 shot")
ap.add_argument("--xoay", type=int, default=0, help="xoay ảnh ngược chiều kim đồng hồ (90 khi camera xoay như Show)")
ap.add_argument("--seek", action="store_true", help="chụp ngay không chờ đứng yên; Studio gọi /chup/<tên>?ma=<số khung> sau RenderStepped:Wait()")
ap.add_argument("--khong_cua_so", action="store_true", help="không tìm cửa sổ Studio (chỉ để thử /ghi); /chup bị tắt")
ap.add_argument("--goc", default="", help="gốc để ghi /ghi/<đường tương đối> (mặc định gốc repo; dùng cho phép thử)")
ap.add_argument("--chat_luong", type=int, default=88); ap.add_argument("--phut", type=float, default=10)
A = ap.parse_args()
RA = Path(A.ra).resolve(); RA.mkdir(parents=True, exist_ok=True)
HOP = tuple(int(v) for v in A.crop.split(","))
if A.goc: GOC = Path(A.goc).resolve()
if A.khong_cua_so: CS_W = [(None, "(không cửa sổ)")]
else:
    if not A.key: sys.exit("Thiếu --key (hoặc dùng --khong_cua_so để chỉ thử /ghi)")
    ctypes.windll.user32.SetProcessDPIAware()
    CS_W = CS.find_window(A.key)
    if len(CS_W) != 1: sys.exit(f"Cần đúng 1 cửa sổ khớp '{A.key}', thấy {len(CS_W)}: {[t for _, t in CS_W]}")
HWND = CS_W[0][0]


def duong_ghi_hop_le(rel):
    """Trả Path đích nếu rel (đường tương đối từ GOC) nằm dưới một thư mục `di/` của một tập, ngược lại None."""
    if not rel or rel.startswith(("/", "\\")) or "\\" in rel or ":" in rel or "\x00" in rel: return None
    parts = rel.split("/")
    if any(x in ("", ".", "..") for x in parts) or not parts[-1].endswith(".json"): return None
    if "di" not in parts[1:-1]: return None  # `di` phải là thư mục của một tập (không phải thư mục gốc), và chứa file
    dich = (GOC / rel).resolve()
    try: dich.relative_to(GOC)
    except ValueError: return None
    return dich


def khung():
    ok, im = CS.grab(HWND)
    if not ok: raise RuntimeError("PrintWindow thất bại")
    return im.crop(HOP)


def nho(im): return np.asarray(im.convert("L").reduce(4), dtype=np.int16)


KQ = {}; HONG = {}; T0 = time.time(); XONG = False


def chup(ten):
    t = time.time(); a = khung(); na = nho(a); lan = 0; lech = 999.0; yen = 0
    while time.time() - t < A.toi_da:
        time.sleep(0.1); b = khung(); nb = nho(b); lan += 1
        lech = float(np.abs(na - nb).mean()); a, na = b, nb
        yen = yen + 1 if lech < A.nguong else 0
        if yen >= 2: break
    if CS.co_khung_ban_dung(a): print(f"LỖI KHUNG {ten}: ảnh dính khung plugin Bàn dựng shot, gọi _G.BanDungShot.nhuong(60) rồi chụp lại")
    if A.xoay: a = a.rotate(A.xoay, expand=True)
    a.save(RA / f"{Path(ten).name}.jpg", quality=A.chat_luong)
    KQ[ten] = dict(ms=round((time.time() - t) * 1000), lan=lan, lech=round(lech, 3), yen=yen >= 2,
                   tb=round(float(na.mean()), 1), std=round(float(na.std()), 1))
    return KQ[ten]


LAST = [None, None]  # băm + mã của khung chụp tốt gần nhất (seek)


def chup_seek(ten, ma):
    t = time.time(); cu = False
    for lan in range(3):  # chụp lại tối đa 2 lần nếu ra khung cũ
        a = khung(); h = SK.bam(a.tobytes()); cu = SK.la_cu(h, LAST[0], ma, LAST[1])
        if not cu: break
        time.sleep(0.03)
    r = dict(ten=ten, ma=ma, ms=round((time.time() - t) * 1000), sha=h, cu=cu)
    with open(RA / "seek_log.jsonl", "a", encoding="utf-8") as f: f.write(json.dumps(r, ensure_ascii=False) + "\n")
    if cu: return r  # không lưu, không cập nhật LAST: Studio gọi lại cùng mã
    LAST[0], LAST[1] = h, ma
    if CS.co_khung_ban_dung(a): print(f"LỖI KHUNG {ten}: ảnh dính khung plugin Bàn dựng shot, gọi _G.BanDungShot.nhuong(60) rồi chụp lại")
    na = nho(a)
    if A.xoay: a = a.rotate(A.xoay, expand=True)
    a.save(RA / f"{Path(ten).name}.jpg", quality=A.chat_luong)
    KQ[ten] = dict(ms=r["ms"], lan=lan, lech=0.0, yen=True, tb=round(float(na.mean()), 1), std=round(float(na.std()), 1), ma=ma)
    return r


class Ph(BaseHTTPRequestHandler):
    def log_message(self, *a): pass

    def tra(self, s, ma=200):
        b = s if isinstance(s, bytes) else s.encode("utf-8")
        self.send_response(ma); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        global XONG
        p = urllib.parse.unquote(self.path).strip("/").split("/", 1)
        try:
            if p[0] == "chup":
                ten, ma = SK.parse_chup(self.path)
                if not A.seek: self.tra(json.dumps(chup(ten)))
                else:
                    r = chup_seek(ten, ma)
                    self.tra(json.dumps(r), 409 if r["cu"] else 200)  # 409 = "cu": Studio gọi lại cùng mã
            elif p[0] == "tep":
                f = (Path(__file__).parent / p[1]).resolve()
                if f.parent != Path(__file__).resolve().parent or f.suffix != ".luau": return self.tra("cam", 403)
                self.tra(f.read_bytes())
            elif p[0] == "hong": k, _, v = p[1].partition("|"); HONG[k] = v; print("HỎNG", k, v, flush=True); self.tra("ok")
            elif p[0] == "xong": XONG = True; self.tra("ok")
            else: self.tra("?", 404)
        except Exception as e: self.tra(str(e), 500)

    def do_POST(self):
        p = urllib.parse.unquote(self.path).strip("/").split("/", 1)
        n = int(self.headers.get("Content-Length", 0)); b = self.rfile.read(n)
        if p[0] != "ghi" or len(p) < 2: return self.tra("?", 404)
        if "/" in p[1] or "\\" in p[1]:  # đường tương đối từ gốc repo, chỉ dưới <tập>/di/
            dich = duong_ghi_hop_le(p[1])
            if dich is None: return self.tra("cam: chi ghi duoi <tap>/di/, khong '..', khong duong tuyet doi", 403)
            try: dich.parent.mkdir(parents=True, exist_ok=True); dich.write_bytes(b)
            except OSError as e: return self.tra(str(e), 500)
            return self.tra(f"ok {len(b)}")
        ten = Path(p[1]).name  # kiểu cũ: tên trần -> thư mục ra
        if not ten.endswith(".json"): return self.tra("?", 404)
        (RA / ten).write_bytes(b); self.tra("ok")


class MayChu(HTTPServer): allow_reuse_address = False  # Windows cho hai phiên nghe cùng cổng: ảnh lẫn nhau. Mỗi phiên một cổng (E2)


try: sv = MayChu(("127.0.0.1", A.cong), Ph)
except OSError: sys.exit(f"Cổng {A.cong} đang có phiên khác giữ: dùng --cong khác, không tắt máy chủ của phiên khác")
sv.timeout = 1
print("SẴN", A.cong, CS_W[0][1], flush=True)
while not XONG and time.time() - T0 < A.phut * 60: sv.handle_request()
ms = [v["ms"] for v in KQ.values()]
for k in KQ: HONG.pop(k, None)  # chụp lại được thì hết hỏng
(RA / "chup.json").write_text(json.dumps(KQ, ensure_ascii=False, indent=0), encoding="utf-8")
print("XONG", len(ms), "ảnh; ms mỗi ảnh tb", round(sum(ms) / max(1, len(ms))), "max", max(ms, default=0),
      "· chưa đứng yên:", [k for k, v in KQ.items() if not v["yen"]], "· mặt chưa tải:", HONG, "· ảnh gần một màu:", [k for k, v in KQ.items() if v["std"] < 5])
(RA / "hong.json").write_text(json.dumps(HONG, ensure_ascii=False, indent=0), encoding="utf-8")
sys.exit(1 if HONG or len(KQ) < A.can or any(not v["yen"] for v in KQ.values()) else 0)
