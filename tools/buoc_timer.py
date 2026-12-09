"""Đo thời gian từng bước của một lần chạy quy trình (wall-clock, gồm cả agent phụ chạy song song).

Ghi sự kiện vào <run>/timing.jsonl. Mỗi dòng: {"t": ISO, "ev": "start|end|note", "buoc": "...", "ghi_chu": "..."}

Chạy:
  python tools/buoc_timer.py v2_test start "Bước 2"
  python tools/buoc_timer.py v2_test end   "Bước 2"
  python tools/buoc_timer.py v2_test start "Agent: tìm asset"     (việc song song cũng đo riêng)
  python tools/buoc_timer.py v2_test note  "Bước 2" "chờ người dùng duyệt"
  python tools/buoc_timer.py v2_test report   (in bảng + ghi <run>/timing_report.md)
  python tools/buoc_timer.py v2_test cho   "Bước 2" "lý do"   (lối tắt = note chờ người dùng, ngừng tính giờ)
Tuỳ chọn --at "2026-11-20 15:28" để ghi bù mốc giờ.
BẮT BUỘC --khau khi start: thiếu thì in CANH BAO + gợi ý mã khâu (đặt BUOC_TIMER_BAT_BUOC=1 để dừng hẳn, mã thoát 2).
Tuỳ chọn --khau dope (hoặc --khau 4.5) để gắn việc vào khâu hệ thống (tools/phim/ma_khau.py); không ghi thì
timing_report.py đoán từ tên việc. Mã phiên Claude (CLAUDE_CODE_SESSION_ID) được ghi kèm để chia token đúng phiên.

Giờ của một việc = tổng các cặp start→end. Chờ người dùng: note "<đúng tên việc>" "chờ duyệt ..." thì ngừng tính
tới lần start lại (hoặc tới end nếu không start lại). Chờ agent phụ / phiên con vẫn tính vì máy đang làm.
"""
import importlib.util
import json
import os
import re
import sys
import unicodedata
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CHO_NGUOI = re.compile(r"cho (nguoi dung|nguoi|duyet|ban duyet|ban tra loi|user)\b|tam dung")


def fmt(sec):
    sec = int(sec)
    return f"{sec // 3600}:{sec % 3600 // 60:02d}:{sec % 60:02d}"


def khong_dau(s):
    s = unicodedata.normalize("NFD", s.lower().replace("đ", "d"))
    return "".join(c for c in s if unicodedata.category(c) != "Mn")


def bang_ma_khau():
    spec = importlib.util.spec_from_file_location("ma_khau", ROOT / "tools" / "phim" / "ma_khau.py")
    m = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(m)
    return m


def chuan_khau(x):
    """Nhận tên khâu (dope) hoặc mã (4.5), trả tên khâu."""
    m = bang_ma_khau()
    try:
        return m.chuan(x)   # tên, bí danh (cong), mã bảng 1: một nguồn dịch ở ma_khau.chuan
    except KeyError:
        sys.exit(f"Không có khâu '{x}'. Chọn một trong (tên hoặc mã bảng 1): " + ", ".join(f"{m.MA_CU_V42_NGUOC.get(k, '·')} {k}" for k in m.MA_BANG_2))


def canh_bao_thieu_khau(ten):
    """start mà thiếu --khau: trả MỘT đoạn cảnh báo ngắn + gợi ý mã khâu đoán từ tên việc (HD-015: cả lệnh in đúng 1 dòng).
    BUOC_TIMER_BAT_BUOC=1 thì dừng (mã thoát 2)."""
    try:
        ma = bang_ma_khau().MA_BANG_2   # mọi tên khâu (25, gồm 20 cũ); gợi ý bằng TÊN (định danh), không bằng mã
        kn = khong_dau(ten)
        goi_y = [k for k in ma if khong_dau(k).replace("_", " ") in kn or kn in khong_dau(k)]
    except Exception:
        goi_y = []
    txt = "CANH BAO thieu --khau" + (f" (goi y: --khau {goi_y[0]})" if goi_y else " (ma khau: tools/phim/ma_khau.py)")
    if os.environ.get("BUOC_TIMER_BAT_BUOC") == "1":
        print(txt, file=sys.stderr)
        sys.exit(2)
    return txt


def doc_nhat_ky(path):
    out = []
    for line in Path(path).read_text(encoding="utf-8-sig").splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if isinstance(d, dict) and {"t", "ev", "buoc"} <= d.keys():
            out.append(d)
    return out


def cap_gio(records):
    """Ghép start→end. Trả (việc đã đủ cặp, tên việc chưa end, tên việc end mà không có start).

    Mỗi việc: {buoc, doan: [(từ, đến)], dau: dòng start, cuoi: dòng end}. note chờ người dùng cắt đoạn đang tính.
    start lặp khi chưa end (quên bấm) thì lấy mốc sau, không tính khoảng giữa.
    """
    mo, xong, le = {}, [], []
    for d in records:
        t = datetime.fromisoformat(d["t"]).replace(tzinfo=None)
        b, ev = d["buoc"], d["ev"]
        v = mo.get(b)
        if ev == "start":
            if v is None:
                mo[b] = {"buoc": b, "doan": [], "dau": d, "tu": t}
            else:
                v["tu"] = t
        elif ev == "note" and v and v["tu"] and CHO_NGUOI.search(khong_dau(d.get("ghi_chu", ""))):
            v["doan"].append((v["tu"], t))
            v["tu"] = None
        elif ev == "end":
            if v is None:
                le.append(b)
                continue
            del mo[b]
            tu = v.pop("tu")
            if tu:
                v["doan"].append((tu, t))
            v["cuoi"] = d
            xong.append(v)
    return xong, list(mo), le


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    at = None
    if "--at" in args:
        i = args.index("--at")
        at = datetime.fromisoformat(args[i + 1])
        del args[i:i + 2]
    khau = None
    if "--khau" in args:
        i = args.index("--khau")
        khau = chuan_khau(args[i + 1])
        del args[i:i + 2]
    run, ev = args[0], args[1]
    if ev == "cho":   # lối tắt: cho <run> "<việc>" ["lý do"] = note chờ người dùng, ngừng tính giờ tới lần start lại
        args = [run, "note", args[2], "chờ người dùng" + (": " + args[3] if len(args) > 3 else "")]
        ev = "note"
    log = ROOT / run / "timing.jsonl"
    log.parent.mkdir(parents=True, exist_ok=True)
    if ev in ("start", "end", "note"):
        rec = {"t": (at or datetime.now()).isoformat(timespec="seconds"), "ev": ev, "buoc": args[2]}
        if len(args) > 3:
            rec["ghi_chu"] = args[3]
        cb = ""
        if khau:
            rec["khau"] = khau
        elif ev == "start":
            cb = " · " + canh_bao_thieu_khau(args[2])
        if os.environ.get("CLAUDE_CODE_SESSION_ID"):
            rec["phien"] = os.environ["CLAUDE_CODE_SESSION_ID"]
        if at:
            rec["ghi_bu"] = True
        with open(log, "a", encoding="utf-8") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
        print(f"⏱ {ev} '{rec['buoc']}' {rec['t'][11:]}" + (f" [{khau}]" if khau else "") + cb)   # HD-015: đúng 1 dòng
        return
    # report
    rows, order = {}, []
    records = doc_nhat_ky(log)
    xong, chua_xong, _ = cap_gio(records)
    open_ = set(chua_xong)
    for d in records:
        b = d["buoc"]
        if b not in rows:
            rows[b] = {"tong": 0, "batdau": None, "ketthuc": None, "ghibu": False}
            order.append(b)
        r = rows[b]
        r["ghibu"] |= d.get("ghi_bu", False)
        if d["ev"] == "start":
            r["batdau"] = r["batdau"] or datetime.fromisoformat(d["t"])
        elif d["ev"] == "end":
            r["ketthuc"] = datetime.fromisoformat(d["t"])
    for v in xong:
        rows[v["buoc"]]["tong"] += sum((y - x).total_seconds() for x, y in v["doan"])
    first = datetime.fromisoformat(records[0]["t"]) if records else None
    last = datetime.fromisoformat(records[-1]["t"]) if records else None
    now = datetime.now()
    out = ["# Thời gian chạy quy trình", "", f"Cập nhật: {now:%Y-%m-%d %H:%M}", "",
           "| Bước / việc | Bắt đầu | Kết thúc | Thời lượng | Ghi chú |", "|---|---|---|---:|---|"]
    for b in order:
        r = rows[b]
        dur = r["tong"]
        note = ("chưa end (chưa tính)" if b in open_ else "") + (" · ghi bù (ước lượng)" if r["ghibu"] else "")
        s = f"{r['batdau']:%H:%M:%S}" if r["batdau"] else "-"
        e = f"{r['ketthuc']:%H:%M:%S}" if r["ketthuc"] and b not in open_ else "-"
        out.append(f"| {b} | {s} | {e} | {fmt(dur)} | {note.strip(' ·')} |")
    if first:
        out += ["", f"Tổng wall-clock từ mốc đầu tiên: {fmt(((now if open_ else last) - first).total_seconds())} "
                "(gồm cả thời gian chờ người dùng duyệt ở các điểm DỪNG)"]
    text = "\n".join(out)
    (ROOT / run / "timing_report.md").write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
