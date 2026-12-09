"""Đóng gói Inventory: xuất 2 gói .rbxm (A thân trơn, B nhân vật mẫu), mỗi gói kèm đủ mặt TFE 105 mã x 4 tuổi.

Chạy: python -I -X utf8 tools/kho_kit/goi_inventory.py   (máy chủ nội bộ cổng 8878, tự tắt sau 15 phút)
Rồi dán tools/kho_kit/goi_inventory.luau vào execute_luau (Edit) ở place NHANVAT. Không đổi, không lưu place.
Ra: kho_kit/goi_inventory/*.rbxm và kiem_*.json (kiểm bằng loi_kit.py place).
"""
import threading
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

G = Path(__file__).resolve().parents[2]
L, RA, LUA = G / "kho_kit/loi", G / "kho_kit/goi_inventory", G / "tools/kho_kit/kiem_loi.luau"
DS = {p.relative_to(L).as_posix(): p for p in L.glob("*/*") if p.parent.name in ("than", "mat")}
DS["kiem_loi.luau"] = LUA
DS["goi.luau"] = G / "tools/kho_kit/goi_inventory.luau"
for t in ("KIT_LOI_A_THAN_TRON.rbxm", "KIT_LOI_B_NHAN_VAT_MAU.rbxm"): DS[t] = RA / t
RA_OK = {"KIT_LOI_A_THAN_TRON.rbxm", "KIT_LOI_B_NHAN_VAT_MAU.rbxm", "kiem_A.json", "kiem_B.json"}


class H(BaseHTTPRequestHandler):
    def tra(self, b, ma=200):
        self.send_response(ma); self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    def do_GET(self):
        p = DS.get(self.path.strip("/"))
        self.tra(p.read_bytes() if p else b"khong co", 200 if p else 404)

    def do_POST(self):
        t = self.path.strip("/")
        b = self.rfile.read(int(self.headers["Content-Length"]))
        if t not in RA_OK: return self.tra(b"cam", 403)
        RA.mkdir(exist_ok=True); (RA / t).write_bytes(b); self.tra(b"ok")


s = HTTPServer(("127.0.0.1", 8878), H)
threading.Timer(900, s.shutdown).start()
s.serve_forever()
