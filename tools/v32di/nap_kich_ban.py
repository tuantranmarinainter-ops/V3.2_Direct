"""V3.2_Di T25.1 · Khối 0: nhận lời + giọng từ khâu kịch bản V4.2 (cách C). Tập V4.2 chỉ đọc.
Dùng: python -I -X utf8 tools/v32di/nap_kich_ban.py <tập_di> <tập_v42> [--cat a b] [--ghi_de]
Thoát: 0 xong · 2 thiếu file lẻ (giong_ghep/ca_bai.mp3 hoặc giong.json), thiếu/hỏng ffmpeg, hoặc không còn câu nào để nạp
(giong.json hỏng hết / --cat bỏ hết; khi đó không ghi file nào) · 3 chưa có giong_ghep/.
Nhánh B (T25.3, phần rẻ): file lời lấy theo tap.json khoá `loi` của tập V4.2 (tương đối so với tập), không có thì nguon/loi.txt;
mục giong.json có `t0` (số ≥ 0) thì dùng t0 thật (t1 = t0 + dai) thay cho cộng dồn.
Chữ đỏ: loi.txt dùng bản có dấu * của tap/nguon/truyen.json `cau[n][3]` khi bỏ * ra thì trùng đúng chữ giong.json; không thì giữ chữ giong.json + BÁO.
cau.json chỉ có {cau, t0, t1} (như bản tay tap_bong_bay_di/di/cau.json), không chứa chữ.
tap.json đã có: gộp khoá, chỉ đặt giong, giong_goc, cat_s, dai_s, quy_trinh (khoá chưa có thì ghi, có rồi thì chỉ ghi khi --ghi_de), khoá khác giữ nguyên.
Biến môi trường: DI_FFMPEG, DI_FFPROBE (đường dẫn; đuôi .py thì chạy bằng python, như chay_di.py).

NGHĨA CỦA `o` TRONG giong.json (đã kiểm với tap_bong_bay_loi_hua, 54 câu):
  `o` = độ dài giọng GỐC trước khi tăng tốc `toc` (o / dai = toc ≈ 1,62 ở mọi câu), KHÔNG phải giờ bắt đầu.
  Giờ bắt đầu câu theo cách V4.2 ghép ca_bai.mp3 (tools/phim/gio_shot.py `lich`): các câu nối liền,
  t0[n] = Σ(dai[k] + nghi) với k < n, nghi = (độ dài ca_bai.mp3 − Σ dai) / số câu (≈ 0,25; mặc định 0,25).
  t1 = t0 + dai (tiếng thật thường dừng sớm hơn ≈ 0,06 s vì đuôi lặng nằm trong dai).
  Kiểm chéo với gio_cau.py (silencedetect) trên ca_bai.mp3 cho cả 54 câu: sai số t0 lớn nhất 0,056 s
  (tiếng bắt đầu muộn hơn t0 ≈ 0,04 s đều), t1 lệch ≤ 0,14 s (câu 1) còn lại ≤ 0,07 s phần lớn. Dùng t0 cộng dồn."""
import argparse
import json
import os
import re
import subprocess
import sys

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
DANG_HOP_LE = ("tre_em", "hoc_sinh", "chuan", "nguoi_gia")
NGHI_MAC_DINH = 0.25
VAI_LA = dict(dang="chuan", ao="808080", quan="505050", da="e3b48c", toc="2b2320", tuoi="nguoi-lon", dau="toc_ngan")


def _so(x):
    """float hợp lệ (hữu hạn, > 0) hoặc None."""
    try:
        v = float(x)
    except (TypeError, ValueError):
        return None
    return v if v == v and 0 < v < 1e6 else None


def _lenh(ten_env, mac_dinh):
    d = os.environ.get(ten_env) or mac_dinh
    return [sys.executable, "-I", "-X", "utf8", d] if d.lower().endswith(".py") else [d]


def _thoi_luong(mp3):
    try:
        r = subprocess.run(_lenh("DI_FFPROBE", "ffprobe") + ["-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(mp3)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace")
        return _so(r.stdout.strip().splitlines()[0])
    except Exception:  # noqa
        return None


def doc_giong(duong_json, mp3=None, bao=None):
    """giong.json -> [{cau, loi, t0, t1}] (xem nghĩa `o` ở đầu file). Câu hỏng (khoá không phải số, thiếu/sai dai) bị BỎ và ghi vào `bao`.
    GIẢ ĐỊNH: nghỉ đều giữa các câu; bài có nghỉ không đều sẽ lệch cộng dồn về sau.
    Mục có `t0` (số ≥ 0) thì dùng t0 thật thay cộng dồn.
    mp3 (nếu có) dùng tính nghi = (độ dài mp3 − Σdai)/số câu, kẹp trong [0, 1]; không thì 0,25."""
    bao = bao if bao is not None else []
    try:
        with open(duong_json, encoding="utf-8") as f:
            g = json.load(f)
    except (OSError, ValueError) as e:
        bao.append("giong.json không đọc được: %s" % e)
        return []
    if not isinstance(g, dict):
        bao.append("giong.json không phải bảng khoá → câu")
        return []
    ok = []
    for k, v in g.items():
        if not re.fullmatch(r"\d+", str(k)) or not isinstance(v, dict):
            bao.append("giong.json: khoá %r không phải số câu → bỏ" % (k,))
            continue
        dai = _so(v.get("dai"))
        if dai is None:
            bao.append("giong.json: câu %s thiếu hoặc sai `dai` → bỏ câu (giờ các câu sau có thể lệch)" % k)
            continue
        if v.get("o") is None:
            bao.append("giong.json: câu %s thiếu `o` (không dùng để tính giờ, vẫn nhận)" % k)
        t0 = v.get("t0")
        t0 = float(t0) if isinstance(t0, (int, float)) and not isinstance(t0, bool) and t0 == t0 and 0 <= t0 < 1e6 else None
        ok.append((int(k), str(v.get("loi", "")).replace("\r", " ").replace("\n", " ").strip(), dai, t0))
    ok.sort()
    nghi = NGHI_MAC_DINH
    if ok and mp3 is not None and os.path.exists(str(mp3)):
        D = _thoi_luong(mp3)
        if D is not None:
            n = (D - sum(x[2] for x in ok)) / len(ok)
            if 0 <= n <= 1:
                nghi = n
            else:
                bao.append("giong.json: nghỉ tính từ mp3 = %.2f s ngoài [0,1] → dùng 0,25" % n)
        else:
            bao.append("không đo được độ dài ca_bai.mp3 (thiếu ffprobe?) → nghỉ mặc định 0,25 s")
    ra, t = [], 0.0
    for c, loi, dai, t0 in ok:
        if t0 is not None:
            t = t0
        ra.append({"cau": c, "loi": loi, "t0": round(t, 3), "t1": round(t + dai, 3)})
        t += dai + nghi
    return ra


def _chu_do(truyen, bao):
    """tap/nguon/truyen.json `cau` ([[câu, đoạn, thứ_tự, "lời có *đỏ*"], ...]) -> {câu: lời có *}. Thiếu `cau` -> {} + BÁO 1 lần."""
    ds = truyen.get("cau") if isinstance(truyen, dict) else None
    ra = {}
    for x in ds if isinstance(ds, list) else []:
        if isinstance(x, (list, tuple)) and len(x) >= 4 and isinstance(x[0], int) and isinstance(x[3], str):
            ra[x[0]] = x[3]
    if not ra:
        bao.append("truyen.json không có `cau` → loi.txt không có *chữ đỏ* (giữ chữ giong.json)")
    return ra


def _chuan(t):
    return " ".join(str(t).replace("*", "").replace(" / ", " ").split())


def doc_vai_cau(loi_txt, bao=None):
    """nguon/loi.txt (dòng đầu BAI; mỗi dòng `câu|đoạn|thứ_tự|mã_vai|lời`) -> {câu: mã_vai}. Dòng không đúng khuôn bị bỏ."""
    ra = {}
    try:
        with open(loi_txt, encoding="utf-8") as f:
            dong = f.read().splitlines()
    except OSError:
        if bao is not None:
            bao.append("không đọc được %s → vai mọi câu lấy mặc định" % loi_txt)
        return ra
    for d in dong:
        p = d.split("|", 4)
        if len(p) >= 4 and re.fullmatch(r"\d+", p[0].strip()) and p[3].strip():
            ra[int(p[0])] = p[3].strip()
    return ra


def _hex(x, mac_dinh):
    return x.lower().lstrip("#") if isinstance(x, str) and re.fullmatch(r"#?[0-9a-fA-F]{6}", x) else mac_dinh


def vai_dung(ho_so, truyen, bao=None):
    """-> {mã_vai: {dang, ao, quan, da, toc, tuoi, dau}}, khoá theo mã trong truyen.vai (cũng là mã trong loi.txt).
    Ghép hồ sơ: ho_so.ma == truyen.ma, không thì trùng `ten` (vd truyen K ↔ ho_so TOI cùng tên Gà). Không ghép được → màu mặc định + báo.
    dang = ho_so.dang[0] nếu thuộc tre_em|hoc_sinh|chuan|nguoi_gia, không thì "chuan"; da mặc định e3b48c; dau mặc định toc_ngan."""
    bao = bao if bao is not None else []
    hs = [h for h in (ho_so if isinstance(ho_so, list) else []) if isinstance(h, dict)]
    vai = truyen.get("vai", []) if isinstance(truyen, dict) else []
    ra = {}
    for v in vai:
        if not isinstance(v, dict) or not v.get("ma"):
            continue
        ma = str(v["ma"])
        h = next((x for x in hs if x.get("ma") == ma), None) or next((x for x in hs if x.get("ten") and x.get("ten") == v.get("ten")), None)
        r = dict(VAI_LA)
        r["tuoi"] = str(v.get("nhom_tuoi") or VAI_LA["tuoi"])
        if h is None:
            bao.append("vai %s không có trong ho_so.json → màu mặc định" % ma)
        else:
            d = h.get("dang")
            d0 = d[0] if isinstance(d, list) and d else d
            r["dang"] = d0 if d0 in DANG_HOP_LE else "chuan"
            for k in ("ao", "quan", "toc"):
                r[k] = _hex(h.get(k), VAI_LA[k])
            r["da"] = _hex(h.get("da"), "e3b48c")
        ra[ma] = r
    return ra


def _doc_json(p, bao, ten):
    try:
        with open(p, encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError) as e:
        bao.append("%s không đọc được (%s)" % (ten, type(e).__name__))
        return None


def _luau(vai):
    d = ["return {"]
    for ma, v in vai.items():
        khoa = ma if re.fullmatch(r"[A-Za-z_]\w*", ma) else '["%s"]' % ma.replace('"', "")
        d.append("\t%s = { %s }," % (khoa, ", ".join('%s = "%s"' % (k, v[k]) for k in ("dang", "ao", "quan", "da", "toc", "tuoi", "dau"))))
    d.append("}")
    return "\n".join(d) + "\n"


def _rel(p):
    try:
        return os.path.relpath(p, GOC).replace("\\", "/")
    except ValueError:
        return str(p).replace("\\", "/")


def _cat_mp3(nguon, dich, a, b):
    lenh = _lenh("DI_FFMPEG", "ffmpeg") + ["-y", "-hide_banner", "-loglevel", "error", "-i", str(nguon), "-ss", "%.3f" % a]
    if b is not None:
        lenh += ["-to", "%.3f" % b]
    try:
        p = subprocess.run(lenh + ["-c:a", "libmp3lame", "-q:a", "4", str(dich)], capture_output=True, text=True, encoding="utf-8", errors="replace")
    except OSError:
        return False, "không tìm thấy ffmpeg (cài ffmpeg và thêm vào PATH)"
    return p.returncode == 0 and os.path.exists(dich), p.stderr.strip()[-200:]


def nap(tap_di, tap_v42, cat=(0, None), ghi_de=False):
    """Nhận kịch bản + giọng V4.2 vào <tap_di>/di/. -> {ghi, bo_qua, bao}. Không ghi đè file có sẵn trừ ghi_de."""
    ghi, bo_qua, bao = [], [], []
    tap_di, tap_v42 = str(tap_di), str(tap_v42)
    gg = os.path.join(tap_v42, "giong_ghep")
    mp3_goc, gjson = os.path.join(gg, "ca_bai.mp3"), os.path.join(gg, "giong.json")
    a = _so(cat[0]) or 0.0 if cat and cat[0] else 0.0
    b = _so(cat[1]) if cat and len(cat) > 1 and cat[1] is not None else None
    if b is not None and b <= a:
        bao.append("--cat %s %s: điểm cuối không sau điểm đầu → bỏ qua cận cuối" % (a, b))
        b = None
    cau = doc_giong(gjson, mp3_goc, bao)
    giu, ngoai = [], []
    for c in cau:
        dai = c["t1"] - c["t0"]
        trong = max(0.0, min(c["t1"], b if b is not None else c["t1"]) - max(c["t0"], a))
        if trong < 0.5 * dai:
            if a > 0 or b is not None:
                ngoai.append(c["cau"])
            continue
        if trong < dai - 1e-6:
            bao.append("câu %d (%.2f–%.2f s) bị cắt giữa chừng (giữ %.0f%%) → giữ câu, tiếng có thể cụt" % (c["cau"], c["t0"], c["t1"], 100 * trong / dai))
        giu.append(c)
    if ngoai:
        bao.append("câu %s nằm ngoài đoạn cắt (<50%%) → bỏ (%d câu)" % (", ".join(map(str, ngoai)) if len(ngoai) <= 12 else "%d–%d" % (ngoai[0], ngoai[-1]), len(ngoai)))
    file_loi = os.path.join(tap_v42, "nguon", "loi.txt")
    tj42 = _doc_json(os.path.join(tap_v42, "tap.json"), [], "")
    if isinstance(tj42, dict) and isinstance(tj42.get("loi"), str) and tj42["loi"].strip():
        file_loi = os.path.join(tap_v42, tj42["loi"])
    vai_cau = doc_vai_cau(file_loi, bao)
    ho_so = _doc_json(os.path.join(tap_v42, "nguon", "ho_so.json"), bao, "nguon/ho_so.json")
    truyen = _doc_json(os.path.join(tap_v42, "tap", "nguon", "truyen.json"), bao, "tap/nguon/truyen.json")
    vd = vai_dung(ho_so, truyen or {}, bao)
    do = _chu_do(truyen, bao)
    for c in giu:
        co = do.get(c["cau"])
        if co is None:
            continue
        if _chuan(co) == _chuan(c["loi"]):
            c["loi"] = co.replace("\r", " ").replace("\n", " ").strip()
        else:
            bao.append("câu %d: lời truyen.json khác giong.json → loi.txt giữ chữ giong.json (không có *chữ đỏ*)" % c["cau"])
    mau = {}
    for c in giu:
        ma = vai_cau.get(c["cau"])
        if ma is None:
            bao.append("câu %d không có mã vai trong loi.txt → bỏ khỏi vai_dung_mau" % c["cau"])
            continue
        if ma not in mau:
            if ma not in vd:
                bao.append("vai %s (câu %d) không có trong truyen.json/ho_so.json → sinh vai màu mặc định" % (ma, c["cau"]))
            mau[ma] = vd.get(ma, dict(VAI_LA))
    if not giu:
        bao.append("không còn câu nào để nạp (giong.json hỏng hết hoặc --cat bỏ hết) → không ghi file nào")
        return {"ghi": ghi, "bo_qua": bo_qua, "bao": bao, "loi_ffmpeg": False, "rong": True}
    di = os.path.join(tap_di, "di")
    D = _thoi_luong(mp3_goc) if os.path.exists(mp3_goc) else None
    if b is not None:
        dai_cat = (min(b, D) if D is not None else b) - a
    else:
        dai_cat = (giu[-1]["t1"] if giu else 0.0) - a
    cj = []
    for c in giu:
        t1 = min(c["t1"], b) if b is not None else c["t1"]
        cj.append({"cau": c["cau"], "t0": round(max(c["t0"] - a, 0.0), 3), "t1": round(t1 - a, 3)})
    noi = {
        "cau.json": json.dumps(cj, ensure_ascii=False),
        "loi.txt": "".join(c["loi"] + "\n" for c in giu),
        "vai_dung_mau.luau": _luau(mau),
    }

    loi_ffmpeg = False

    def ghi_file(duong, nd=None, tao=None):
        ten = _rel(duong)
        if os.path.exists(duong) and not ghi_de:
            bo_qua.append(ten)
            return True
        if nd is not None:
            with open(duong, "w", encoding="utf-8", newline="\n") as f:
                f.write(nd)
            ghi.append(ten)
            return True
        ok, loi = tao()
        if ok:
            ghi.append(ten)
        else:
            bao.append("không cắt được giong.mp3 bằng ffmpeg: %s" % loi)
        return ok

    os.makedirs(di, exist_ok=True)
    if not os.path.exists(mp3_goc):
        bao.append("thiếu giong_ghep/ca_bai.mp3")
    elif not ghi_file(os.path.join(di, "giong.mp3"), tao=lambda: _cat_mp3(mp3_goc, os.path.join(di, "giong.mp3"), a, b)):
        return {"ghi": ghi, "bo_qua": bo_qua, "bao": bao, "loi_ffmpeg": True, "rong": False}
    for ten, nd in noi.items():
        ghi_file(os.path.join(di, ten), nd)
    moi = {"quy_trinh": "v32di", "giong": _rel(os.path.join(di, "giong.mp3")), "giong_goc": _rel(mp3_goc),
           "cat_s": [round(a, 3), round(b, 3) if b is not None else None], "dai_s": round(dai_cat, 3)}
    tj = os.path.join(tap_di, "tap.json")
    if not os.path.exists(tj):
        tap = {"quy_trinh": moi["quy_trinh"], "ten": os.path.basename(os.path.normpath(tap_di)),
               "giong": moi["giong"], "giong_goc": moi["giong_goc"], "cat_s": moi["cat_s"], "dai_s": moi["dai_s"],
               "_ghi_chu": "nhận từ khâu kịch bản V4.2 (nap_kich_ban.py), %d câu" % len(giu)}
        ghi_file(tj, json.dumps(tap, ensure_ascii=False, indent=1) + "\n")
    else:
        try:
            with open(tj, encoding="utf-8") as f:
                cu = json.load(f)
            if not isinstance(cu, dict):
                raise ValueError("không phải bảng khoá")
        except (OSError, ValueError) as e:
            bao.append("tap.json có sẵn nhưng không đọc được (%s) → giữ nguyên, không gộp" % e)
            bo_qua.append(_rel(tj))
            cu = None
        if cu is not None:
            moi_cu = dict(cu)
            for k, v in moi.items():
                if k not in moi_cu or ghi_de:
                    moi_cu[k] = v
                elif k == "cat_s" and cu[k] != v:
                    bao.append("tap.json có cat_s %s khác lần này %s → giữ cũ (thêm --ghi_de để đổi)" % (cu[k], v))
            if moi_cu != cu:
                with open(tj, "w", encoding="utf-8", newline="\n") as f:
                    f.write(json.dumps(moi_cu, ensure_ascii=False, indent=1) + "\n")
                ghi.append(_rel(tj))
            else:
                bo_qua.append(_rel(tj))
    return {"ghi": ghi, "bo_qua": bo_qua, "bao": bao, "loi_ffmpeg": False, "rong": False}


def main(argv=None):
    ap = argparse.ArgumentParser(description="Nhận lời + giọng từ khâu kịch bản V4.2 vào tập V3.2_Di")
    ap.add_argument("tap_di")
    ap.add_argument("tap_v42")
    ap.add_argument("--cat", nargs=2, type=float, metavar=("A", "B"), default=None, help="đoạn giọng lấy, giây")
    ap.add_argument("--ghi_de", action="store_true")
    ar = ap.parse_args(argv)
    gg = os.path.join(ar.tap_v42, "giong_ghep")
    if not os.path.isdir(gg):
        print("Tập V4.2 chưa có giong_ghep/: chạy skill kịch bản tới bước thu giọng, hoặc test nhanh bằng `chay_di.py <tập> dev giong`.")
        return 3
    thieu = [n for n in ("ca_bai.mp3", "giong.json") if not os.path.isfile(os.path.join(gg, n))]
    if thieu:
        print("Thiếu file trong giong_ghep/: " + ", ".join(thieu))
        return 2
    r = nap(ar.tap_di, ar.tap_v42, tuple(ar.cat) if ar.cat else (0, None), ar.ghi_de)
    for k, ten in (("ghi", "ĐÃ GHI"), ("bo_qua", "BỎ QUA (đã có, thêm --ghi_de để ghi đè)"), ("bao", "BÁO")):
        for x in r[k]:
            print("%s: %s" % (ten, x))
    print("Xong: %d file ghi, %d bỏ qua, %d báo." % (len(r["ghi"]), len(r["bo_qua"]), len(r["bao"])))
    return 2 if r.get("loi_ffmpeg") or r.get("rong") else 0


if __name__ == "__main__":
    sys.exit(main())
