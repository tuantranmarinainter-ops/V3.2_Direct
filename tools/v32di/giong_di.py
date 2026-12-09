"""V3.2_Di · lồng tiếng VieNeu cho một tập: <tập>/di/loi.txt (mỗi dòng 1 câu) -> <tập>/di/giong.mp3 + cau.json + giong/giong.json.
Chọn (a) 09/12: tiếng có trước, giờ câu (cau.json) theo tiếng mới; shot chia lại theo cau.json.
Chạy qua chay_di (tự gọi venv VieNeu):  python -I -X utf8 tools/v32di/chay_di.py <tập> giong [--giong "Đức Trí"] [--toc 4.9] [--nghi 0.35]
Chạy tay:  HF_HOME=<thư mục hf> HF_HUB_OFFLINE=1 $VIENEU_PY -X utf8 tools/v32di/giong_di.py <tập> [...]
Lõi (cắt lặng hai đầu, thử lại 3 lần khi rỗng/cụt/nhịp lạ, một hệ số tua chung cho cả bài) chép từ tools/tap_phim/giong_vieneu.py.
Ra: cau.json [{"cau","t0","t1"}] tính đúng từ độ dài từng câu (không dò lặng); thoát 1 nếu có câu rỗng."""
import argparse
import json
import pathlib
import re
import subprocess
import sys

GOC = pathlib.Path(__file__).resolve().parents[2]


def doc_loi(p):
    """loi.txt -> [(n, lời đọc)]: bỏ '*' nhấn, '/' ngắt nhịp thành dấu phẩy, bỏ ngoặc kép."""
    ra = []
    for dong in pathlib.Path(p).read_text(encoding="utf8").splitlines():
        s = dong.strip()
        if not s or s.startswith("#"):
            continue
        s = s.replace("*", "")
        s = re.sub(r"\s*/\s*", ", ", s)
        s = re.sub(r",\s*,", ",", s)
        s = re.sub('[“”"]', "", s).strip()
        ra.append((len(ra) + 1, s))
    return ra


def dur(p):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(p)],
                                capture_output=True, text=True).stdout)


def tinh_cau(dai, nghi):
    """độ dài từng câu (giây) + nghỉ -> [{"cau","t0","t1"}]: câu nối nhau, nghỉ sau mỗi câu."""
    t, ra = 0.0, []
    for i, d in enumerate(dai, 1):
        ra.append({"cau": i, "t0": round(t, 3), "t1": round(t + d, 3)})
        t += d + nghi
    return ra


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tap")
    ap.add_argument("--giong", default="Đức Trí")
    ap.add_argument("--toc", type=float, default=4.9, help="tiếng/giây trung bình cả bài")
    ap.add_argument("--nghi", type=float, default=0.35, help="giây lặng sau mỗi câu")
    a = ap.parse_args()
    di = GOC / a.tap / "di"
    O = di / "giong"
    R = O / "raw"
    R.mkdir(parents=True, exist_ok=True)
    cau = doc_loi(di / "loi.txt")
    if not cau:
        sys.exit("DỪNG: %s/loi.txt rỗng" % di)

    import numpy as np
    import soundfile as sf
    from vieneu import Vieneu
    v = Vieneu()
    V = dict(v.list_preset_voices())
    ds = [V[k] for k in V if k.split(" —")[0] == a.giong]
    if not ds:
        sys.exit("DỪNG: không có giọng %s: %s" % (a.giong, list(V)[:10]))
    DT = ds[0]

    def nl(x, sr, w=.01):
        k = int(w * sr); m = len(x) // k
        return 20 * np.log10(np.sqrt((x[:m * k].reshape(m, k) ** 2).mean(1)) + 1e-9)

    def sinh(n, loi):
        am = len(re.findall(r"\w+", loi)); why = "rỗng"; z = None; sr = 24000; lan = 0
        for lan in range(3):
            au = v.infer(loi, voice=DT); tmp = R / ("_t%02d.wav" % n); v.save(au, str(tmp))
            x, sr = sf.read(str(tmp), dtype="float32"); tmp.unlink()
            if x.ndim > 1: x = x.mean(1)
            e = nl(x, sr); on = np.where(e > e.max() - 40)[0]
            if len(on) == 0: why = "rỗng"; continue
            s0 = max(0, int((on[0] / 100 - .07) * sr)); s1 = min(len(x), int(((on[-1] + 1) / 100 + .07) * sr)); z = x[s0:s1].copy()
            m = int(.005 * sr); z[:m] *= np.linspace(0, 1, m); z[-m:] *= np.linspace(1, 0, m)
            Lg = len(z) / sr; r = Lg / am; why = ""
            if Lg < .5: why = "rỗng"
            elif r < .13 or r > .42: why = "nhịp lạ %.2f" % r
            elif e[0] > e.max() - 20 or e[-1] > e.max() - 20: why = "cụt mép"
            if not why: break
        if z is None:
            return dict(loi=loi, am=am, o=0.0, loi_kiem="rỗng", lan=lan + 1)
        sf.write(str(R / ("c%02d.wav" % n)), z, sr)
        return dict(loi=loi, am=am, o=round(len(z) / sr, 3), loi_kiem=why or None, lan=lan + 1)

    so = {}
    for n, loi in cau:
        so[n] = sinh(n, loi)
        print(n, so[n]["o"], so[n]["loi_kiem"] or "ok", flush=True)
    rong = [n for n, s in so.items() if s["o"] <= 0]
    if rong:
        sys.exit("DỪNG: câu rỗng %s" % rong)
    tong_am = sum(s["am"] for s in so.values()); tong_o = sum(s["o"] for s in so.values())
    tempo = min(2.0, max(0.8, tong_o / (tong_am / a.toc)))
    ds_file, out, dai = [], {}, []
    for n, s in so.items():
        p = O / ("c%02d.mp3" % n)
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(R / ("c%02d.wav" % n)), "-filter:a", "atempo=%.4f" % tempo,
                        "-ar", "48000", "-ac", "1", "-b:a", "64k", str(p)], check=True)
        d = dur(p); dai.append(d)
        out[str(n)] = dict(loi=s["loi"], giong="VieNeu " + a.giong, toc=round(tempo, 3), dai=round(d, 3), o=s["o"], loi_kiem=s["loi_kiem"], lan=s["lan"])
        ds_file.append(p)
    lang = O / "_lang.mp3"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "lavfi", "-i", "anullsrc=r=48000:cl=mono", "-t", "%.3f" % a.nghi, "-b:a", "64k", str(lang)], check=True)
    ls = O / "_ds.txt"
    ls.write_text("".join("file '%s'\nfile '%s'\n" % (p.as_posix(), lang.as_posix()) for p in ds_file), encoding="utf8")
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", str(ls), "-ar", "48000", "-ac", "1", "-b:a", "64k", str(di / "giong.mp3")], check=True)
    ls.unlink(); lang.unlink()
    cj = tinh_cau(dai, a.nghi)
    (di / "cau.json").write_text(json.dumps(cj, ensure_ascii=False), encoding="utf8")
    (O / "giong.json").write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf8")
    can = [k for k, s in out.items() if s["loi_kiem"]]
    print("XONG %d câu · tua %.3f · giong.mp3 %.2f s · cau.json t1 cuối %.2f s · câu cần nghe lại: %s"
          % (len(out), tempo, dur(di / "giong.mp3"), cj[-1]["t1"], can or "không"))


if __name__ == "__main__":
    main()
