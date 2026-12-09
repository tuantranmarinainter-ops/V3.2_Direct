"""Báo cáo thời gian Claude xử lý và token tiêu tốn cho từng bước và từng tập.

Đọc transcript các phiên Claude Code của thư mục dự án này
(~/.claude/projects/<slug>/*.jsonl, kèm agent phụ trong <session>/subagents/).

- Bước: lấy từ tiêu đề phiên ("Bước 2: ..." -> "Bước 2"). Phiên không có số bước
  được gom theo tiêu đề (ví dụ phiên điều phối).
- Tập: cấu hình trong tools/episodes.json, dạng
      {"Tập 1": "2026-11-20T00:00", "Tập 2": "2026-11-25T08:00"}
  (mỗi tập bắt đầu từ mốc giờ đó, theo giờ máy). Không có file thì tất cả là "Tập 1".
- Thời gian xử lý: cộng các lượt, mỗi lượt tính từ lúc nhận tin đến lúc Claude trả lời xong.
  Thời gian chờ người dùng không tính, dòng hệ thống đến sau khi đã trả lời xong cũng không tính.
- Theo khâu: mã khâu hệ thống ở tools/phim/ma_khau.py. Mỗi tập là một thư mục quy_trinh_hop_nhat/thu_vai/<tập>
  có tap.json; nhật ký là <tập>/timing.jsonl (tập ghi nhật ký ở chỗ khác thì khai "nhat_ky" trong tap.json:
  [{"file": ..., "loc": regex tên việc, "tu": mốc giờ}]). Giờ = các cặp start→end của buoc_timer.py (bỏ lúc chờ
  người dùng), hai việc cùng khâu chạy chồng nhau chỉ tính một lần. Token = lượt gọi mô hình của đúng phiên đã
  bấm giờ (kèm agent phụ) nằm trong các đoạn đó.

Chạy:  python tools/timing_report.py            (in bảng và ghi logs/timing_report.md)
       python tools/timing_report.py --tap "Tập 1"
       python tools/timing_report.py --thu-muc quy_trinh_hop_nhat/thu_vai/cai_loa_d16   (bảng khâu của một tập)
"""
import argparse
import json
import re
import sys
from collections import defaultdict
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import buoc_timer as BT

ROOT = Path(__file__).resolve().parent.parent
TRANSCRIPTS = Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", str(ROOT))
EPISODES = ROOT / "tools" / "episodes.json"
OUT = ROOT / "logs" / "timing_report.md"
TOKEN_KEYS = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
THU_VAI = "quy_trinh_hop_nhat/thu_vai"
# Dữ liệu ghi TRƯỚC khi mỗi tập có nhật ký riêng. Tập mới không cần thêm gì ở đây.
NHAT_KY_CU = {
    f"{THU_VAI}/cai_loa_d16": [{"file": "logs/timing.jsonl", "loc": r"^I\.1\.2[ .]", "tu": "2026-11-30T16:15:00"}],
}
# Đoán khâu cho việc không ghi --khau (so trên tên bỏ dấu). Xếp từ cụ thể tới chung, khớp dòng đầu tiên.
KHONG_PHAI_KHAU = r"so do|chay_khau|thong ke|nhat ky"   # việc làm công cụ của hệ thống
TU_KHOA = [
    ("cham_sonnet", r"\b(ba|[13]) sonnet\b|sonnet cham|cham sonnet|cham_sonnet"),
    ("hoi_dong_dt", r"hoi dong dong tac|hoi_dong_dong_tac|hoi dong dt"),
    ("kiem_vai", r"kiem vai|kiem_vai"),
    ("thu_vai", r"thu vai|thu_vai"),
    ("storyboard", r"storyboard"),
    ("layout", r"layout|may quay"),
    ("phat_thu", r"phat thu|phat_thu"),
    ("dope", r"dope"),
    ("bat_loi", r"bat loi|bat_loi"),
    ("boi_canh", r"boi canh|boi_canh|mat bang|phan canh"),
    ("phan_vai", r"phan vai|phan_vai|hoi dong pv|truc do"),
    ("dao_cu", r"dao cu|dao_cu"),
    ("am_vfx", r"am_vfx|am vfx|tieng va vfx|\bvfx\b"),
    ("dong_tac", r"dong tac|dong_tac|khuon mat|hien mat|doi mat"),
    ("cam_xuc", r"duong cam xuc|cam_xuc"),
    ("ho_so", r"ho so(?! tap)|ho_so"),
    ("duyet", r"doc duyet|ban duyet"),
    ("trang", r"dung trang|tao trang|dang trang|cap nhat trang|tao_trang|artifact 2\.test"),
    ("kich_ban", r"kich ban|kich_ban|nhan loi"),
]


def ts(s):
    return datetime.fromisoformat(s.replace("Z", "+00:00"))


def is_prompt(d):
    """Tin mở đầu một lượt: tin người dùng/hệ thống, không phải kết quả công cụ."""
    if d.get("type") != "user" or d.get("isMeta"):
        return False
    c = d.get("message", {}).get("content")
    if isinstance(c, str):
        return True
    return isinstance(c, list) and not any(x.get("type") == "tool_result" for x in c)


def read_jsonl(path):
    with open(path, encoding="utf-8") as f:
        for line in f:
            try:
                yield json.loads(line)
            except json.JSONDecodeError:
                continue


def usage_of(entries, seen):
    tok = dict.fromkeys(TOKEN_KEYS, 0)
    for d in entries:
        if d.get("type") != "assistant":
            continue
        m = d.get("message", {})
        mid = m.get("id")
        if not mid or mid in seen or not m.get("usage"):
            continue
        seen.add(mid)
        for k in TOKEN_KEYS:
            tok[k] += m["usage"].get(k) or 0
    return tok


def analyse(path):
    entries = list(read_jsonl(path))
    stamped = [d for d in entries if d.get("timestamp")]
    if not stamped:
        return None
    title = None
    for d in entries:
        if d.get("type") == "custom-title":
            title = d.get("customTitle") or title
    # Lượt: từ một prompt đến mục có timestamp cuối cùng trước prompt kế tiếp.
    # Đã trả lời xong (end_turn) thì khoá lượt: dòng hệ thống đến sau đó không kéo dài giờ.
    busy, turns, start, last, het = 0.0, 0, None, None, False
    for d in stamped:
        t = ts(d["timestamp"])
        loai = d.get("type")
        if is_prompt(d) or (start and het and loai == "user"):
            if start and last:
                busy += (last - start).total_seconds()
            turns += is_prompt(d)
            start, last, het = t, t, False
        elif start and not het and loai in ("assistant", "user"):
            last = t
            het = loai == "assistant" and d.get("message", {}).get("stop_reason") == "end_turn"
    if start and last:
        busy += (last - start).total_seconds()

    seen = set()
    tok = usage_of(entries, seen)
    sub_dir = path.with_suffix("") / "subagents"
    n_sub = 0
    if sub_dir.is_dir():
        for sp in sub_dir.glob("*.jsonl"):
            n_sub += 1
            st = usage_of(read_jsonl(sp), seen)
            for k in TOKEN_KEYS:
                tok[k] += st[k]
    return {
        "id": path.stem,
        "title": title or path.stem[:8],
        "first": ts(stamped[0]["timestamp"]),
        "busy": busy,
        "turns": turns,
        "subagents": n_sub,
        **tok,
    }


def step_of(title):
    m = re.search(r"B[ưu]ớc\s*(\d+)", title, re.IGNORECASE)
    return (int(m.group(1)), f"Bước {m.group(1)}") if m else (99, title)


def episode_of(first, episodes):
    name = "Tập 1"
    for ep, since in episodes:
        if first >= since:
            name = ep
    return name


def load_episodes():
    if not EPISODES.exists():
        return []
    raw = json.loads(EPISODES.read_text(encoding="utf-8"))
    local = datetime.now().astimezone().tzinfo
    eps = [(k, datetime.fromisoformat(v).replace(tzinfo=local) if "+" not in v else datetime.fromisoformat(v))
           for k, v in raw.items()]
    return sorted(eps, key=lambda x: x[1])


def fmt_time(sec):
    sec = int(round(sec))
    h, r = divmod(sec, 3600)
    m, s = divmod(r, 60)
    return f"{h}:{m:02d}:{s:02d}" if h else f"{m}:{s:02d}"


def fmt_k(n):
    return f"{n/1000:,.1f}k" if n >= 1000 else str(n)


def table(rows, label):
    head = (f"| {label} | Phiên | Lượt | Thời gian xử lý | Input | Cache ghi | Cache đọc | Output | Tổng token |\n"
            "|---|---:|---:|---:|---:|---:|---:|---:|---:|\n")
    lines = []
    for name, r in rows:
        total = sum(r[k] for k in TOKEN_KEYS)
        lines.append(f"| {name} | {r['sessions']} | {r['turns']} | {fmt_time(r['busy'])} | {fmt_k(r['input_tokens'])} | "
                     f"{fmt_k(r['cache_creation_input_tokens'])} | {fmt_k(r['cache_read_input_tokens'])} | "
                     f"{fmt_k(r['output_tokens'])} | {fmt_k(total)} |")
    return head + "\n".join(lines) + "\n"


def add(acc, s):
    acc["sessions"] += 1
    for k in ("busy", "turns", *TOKEN_KEYS):
        acc[k] += s[k]


def doan_khau(ten, khau=None):
    """Tên khâu của một việc: lấy khâu đã ghi, không có thì đoán từ tên; không đoán được trả None."""
    if khau:
        return khau
    s = BT.khong_dau(ten)
    if re.search(KHONG_PHAI_KHAU, s):
        return None
    return next((k for k, mau in TU_KHOA if re.search(mau, s)), None)


def giay_hop(doan):
    """Số giây của hợp các đoạn (chồng nhau chỉ tính một lần)."""
    tong, het = 0.0, None
    for a, b in sorted(doan):
        if het is None or a > het:
            tong, het = tong + (b - a).total_seconds(), b
        elif b > het:
            tong, het = tong + (b - het).total_seconds(), b
    return tong


def chia_token(viec, tin):
    """viec: [{phien, doan}], tin: {phien: [(mã tin, giờ, giá trị)]}. Trả danh sách giá trị cho từng việc.
    Mỗi lượt gọi mô hình tính một lần, vào đoạn bắt đầu muộn nhất đang phủ nó."""
    kq, thay = [[] for _ in viec], set()
    for phien in sorted({v["phien"] for v in viec if v["phien"]}):
        for mid, t, gt in tin.get(phien, []):
            phu = [(a, i) for i, v in enumerate(viec) if v["phien"] == phien for a, b in v["doan"] if a <= t <= b]
            if phu and mid not in thay:
                thay.add(mid)
                kq[max(phu)[1]].append(gt)
    return kq


def gio_may(s):
    return ts(s).astimezone().replace(tzinfo=None)


def tep_phien(goc):
    """(mã phiên, tệp) gồm transcript chính và agent phụ; phiên tạo trước đứng trước (bản fork chép lại lịch sử)."""
    for p in sorted(goc.glob("*.jsonl"), key=lambda x: x.stat().st_ctime):
        yield p.stem, p
        for sp in sorted((p.with_suffix("") / "subagents").rglob("*.jsonl")):
            yield p.stem, sp


def lenh_bam_gio():
    """Mọi lệnh buoc_timer còn trong transcript: (mã phiên, giờ gọi, nội dung lệnh)."""
    ra = []
    for phien, p in tep_phien(TRANSCRIPTS):
        with open(p, encoding="utf-8", errors="replace") as f:
            for line in f:
                if "buoc_timer" not in line:
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError:
                    continue
                c = d.get("message", {}).get("content") if d.get("type") == "assistant" else None
                for x in c if isinstance(c, list) else []:
                    lenh = str(x.get("input", {}).get("command", "")) if x.get("type") == "tool_use" else ""
                    if "buoc_timer" in lenh and d.get("timestamp"):
                        ra.append((phien, gio_may(d["timestamp"]), lenh))
    return ra


def tim_phien(rec, lenh):
    """Phiên đã bấm một mốc giờ: lấy mã ghi sẵn, hoặc tìm lệnh buoc_timer có đúng tên việc gần mốc đó."""
    if rec.get("phien"):
        return rec["phien"]
    t = datetime.fromisoformat(rec["t"]).replace(tzinfo=None)
    ung = []
    for phien, goi, noi in lenh:
        tre = (t - goi).total_seconds()
        if rec["buoc"] in noi and re.search(rf"\b{rec['ev']}\b", noi) and (rec.get("ghi_bu") or -60 <= tre <= 1200):
            ung.append((abs(tre), len(ung), phien))
    return min(ung)[2] if ung else None


def tin_cua_phien(phien):
    """[(mã tin, giờ, usage)] của một phiên kèm agent phụ; mỗi tin lấy dòng có output lớn nhất."""
    R = {}
    for p in [TRANSCRIPTS / f"{phien}.jsonl", *(TRANSCRIPTS / phien / "subagents").rglob("*.jsonl")]:
        if not p.exists():
            continue
        for d in read_jsonl(p):
            m = d.get("message") if d.get("type") == "assistant" else None
            if not (m and m.get("id") and m.get("usage") and d.get("timestamp")):
                continue
            u = {k: m["usage"].get(k) or 0 for k in TOKEN_KEYS}
            cu = R.get(m["id"])
            if cu is None:
                R[m["id"]] = [gio_may(d["timestamp"]), u]
            elif u["output_tokens"] > cu[1]["output_tokens"]:
                cu[1] = u
    return [(i, t, u) for i, (t, u) in R.items()]


def doc_tap(thu_muc):
    """Việc đã đủ cặp start→end của một tập, kèm tên việc còn thiếu mốc."""
    cfg = json.loads((ROOT / thu_muc / "tap.json").read_text(encoding="utf-8-sig"))
    nguon = cfg.get("nhat_ky") or [{"file": f"{thu_muc}/timing.jsonl"}, *NHAT_KY_CU.get(thu_muc, [])]
    viec, mo, le = [], [], []
    for n in nguon:
        f = ROOT / n["file"]
        if not f.exists():
            continue
        loc, tu = n.get("loc", ""), n.get("tu", "")
        a, b, c = BT.cap_gio([d for d in BT.doc_nhat_ky(f) if re.search(loc, d["buoc"]) and d["t"] >= tu])
        viec += a
        mo += b
        le += c
    return viec, mo, le


def bang_khau(ten_tap, viec, lenh, kho_tin):
    MK = BT.bang_ma_khau()

    def ma_hien(k):   # mã cũ (bảng 1 đóng băng, MA_CU_V42) cho 20 khâu cũ; khâu chỉ có ở bảng 2 (am_tam...) hiện 'B2:<mã>'
        return MK.MA_CU_V42_NGUOC.get(k) or ('B2:' + MK.MA_BANG_2[k] if k in MK.MA_BANG_2 else '-')
    for v in viec:
        v["khau"] = doan_khau(v["buoc"], v["dau"].get("khau") or v["cuoi"].get("khau"))
        v["phien"] = tim_phien(v["dau"], lenh) or tim_phien(v["cuoi"], lenh)
        if v["phien"] and v["phien"] not in kho_tin:
            kho_tin[v["phien"]] = tin_cua_phien(v["phien"])
    for v, u in zip(viec, chia_token(viec, kho_tin)):
        v["tin"] = u

    def dong(ma, ten, L):
        tok = {k: sum(u[k] for v in L for u in v["tin"]) for k in TOKEN_KEYS}
        thieu = sum(1 for v in L if not v["phien"])
        return (f"| {ma} | {ten} | {fmt_time(giay_hop([d for v in L for d in v['doan']]))} | {len(L)} | "
                f"{sum(len(v['tin']) for v in L)} | " + " | ".join(fmt_k(tok[k]) for k in TOKEN_KEYS)
                + f" | {fmt_k(sum(tok.values()))} | {thieu or ''} |")

    nhom = defaultdict(list)
    for v in viec:
        nhom[v["khau"]].append(v)
    thu_tu = sorted((k for k in nhom if k), key=lambda k: (k not in MK.MA_CU_V42_NGUOC, tuple(map(int, ma_hien(k).replace("B2:", "").split(".")))))
    ra = [f"### {ten_tap}\n",
          "| Mã | Khâu | Giờ làm thật | Lần đo | Số lượt | Input | Cache ghi | Cache đọc | Output | Tổng token | Thiếu phiên |",
          "|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|"]
    ra += [dong(ma_hien(k), MK.TEN.get(k, k), nhom[k]) for k in thu_tu]
    if nhom.get(None):
        ra.append(dong("-", "chưa gắn khâu", nhom[None]))
    ra.append(dong("", "**CỘNG**", viec))
    ra += ["", "| Việc | Mã | Giờ | Số lượt | Phiên |", "|---|---|---:|---:|---|"]
    ra += [f"| {v['buoc'].replace('|', '/')} | {ma_hien(v['khau']) if v['khau'] else '-'} | {fmt_time(giay_hop(v['doan']))} | "
           f"{len(v['tin'])} | {(v['phien'] or 'không tìm thấy')[:8]} |"
           for v in sorted(viec, key=lambda v: v["dau"]["t"])]
    return "\n".join(ra) + "\n"


def theo_khau(chi_thu_muc=None):
    ds = [chi_thu_muc.replace("\\", "/").rstrip("/")] if chi_thu_muc else sorted(
        p.parent.relative_to(ROOT).as_posix() for p in ROOT.glob(f"{THU_VAI}/*/tap.json"))
    lenh, kho_tin, ra = lenh_bam_gio(), {}, ["## Theo khâu\n"]
    for tm in ds:
        viec, mo, le = doc_tap(tm)
        if viec:
            ra.append(bang_khau(Path(tm).name, viec, lenh, kho_tin))
        if mo or le:
            ra.append(f"{Path(tm).name}, không tính vì thiếu mốc. Chưa end: {'; '.join(mo) or 'không'}. "
                      f"Có end mà không có start: {'; '.join(le) or 'không'}.\n")
    ra.append("Giờ làm thật = các cặp start→end của buoc_timer, bỏ lúc chờ người dùng; việc cùng khâu chạy chồng "
              "chỉ tính một lần (nên CỘNG có thể nhỏ hơn tổng các dòng). Số lượt = lượt gọi mô hình trong các đoạn đó, "
              "kèm agent phụ. Thiếu phiên = số lần đo không tìm được phiên nên không có token. "
              "Khâu đoán từ tên việc; ghi chắc bằng `buoc_timer.py ... --khau <mã>`.\n")
    return "\n".join(ra)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--tap", help="chỉ báo cáo một tập")
    ap.add_argument("--thu-muc", help="bảng theo khâu chỉ cho một tập (thư mục có tap.json)")
    args = ap.parse_args()
    if not TRANSCRIPTS.is_dir():
        sys.exit(f"Không thấy thư mục transcript: {TRANSCRIPTS}")
    episodes = load_episodes()
    sessions = [s for s in (analyse(p) for p in TRANSCRIPTS.glob("*.jsonl")) if s]
    blank = lambda: dict(sessions=0, busy=0.0, turns=0, **dict.fromkeys(TOKEN_KEYS, 0))
    by_ep = defaultdict(lambda: defaultdict(blank))
    ep_tot = defaultdict(blank)
    detail = []
    for s in sessions:
        ep = episode_of(s["first"], episodes)
        if args.tap and ep != args.tap:
            continue
        key = step_of(s["title"])
        add(by_ep[ep][key], s)
        add(ep_tot[ep], s)
        detail.append((ep, key, s))

    out = [f"# Báo cáo thời gian và token\n\nCập nhật: {datetime.now():%Y-%m-%d %H:%M}\n"]
    out.append(theo_khau(args.thu_muc))
    out.append("## Theo tập\n\n" + table(sorted(ep_tot.items()), "Tập"))
    for ep in sorted(by_ep):
        rows = [(k[1], v) for k, v in sorted(by_ep[ep].items())]
        out.append(f"## {ep}: theo bước\n\n" + table(rows, "Bước"))
    out.append("## Chi tiết từng phiên\n\n| Tập | Bước | Tiêu đề | Bắt đầu | Thời gian xử lý | Tổng token | Agent phụ |\n"
               "|---|---|---|---|---:|---:|---:|\n" + "\n".join(
        f"| {ep} | {k[1] if k[0] != 99 else '-'} | {s['title']} | {s['first'].astimezone():%m-%d %H:%M} | "
        f"{fmt_time(s['busy'])} | {fmt_k(sum(s[t] for t in TOKEN_KEYS))} | {s['subagents']} |"
        for ep, k, s in sorted(detail, key=lambda x: x[2]["first"])) + "\n")
    out.append("\nGhi chú: thời gian xử lý chỉ tính lúc Claude đang làm (từ khi nhận tin đến khi trả lời xong), "
               "không tính lúc chờ bạn. Token gồm cả agent phụ của phiên. Cache đọc rẻ hơn nhiều so với input thường.\n")
    text = "\n".join(out)
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(text, encoding="utf-8")
    sys.stdout.reconfigure(encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()
