# Sinh dữ liệu mặt TFE bản gọn dùng chung: LUÔN đủ 105 mã × 4 tuổi của Tuan Emotion Face (không lọc theo danh sách tay, không theo vai).
# Nguồn: tools/mat_dong/AnimeFaceR6 + VillainFaceR6 (atlas đã có trên cloud, không upload) + ten_mat.json (105 mã) + tools/kho_kit/mat_cam.json (mã cấm).
# Ra: mat_rect_N.luau, mat_clip_N.luau (N >= 3, tự thêm module khi quá cỡ, không bớt mã), mat_cam.luau trong --ra (hoặc <--phim>/b5/src).
# Ví dụ: python -I -X utf8 tools/mat_dong/tfe_chung/gen_mat.py --phim "<thư mục tập>"
import argparse, json, re, sys
from pathlib import Path

G = Path(__file__).resolve().parents[3]
KIT = G / "tools" / "mat_dong"
HERE = Path(__file__).resolve().parent
TUOI = ("tre-em", "nguoi-tre", "trung-nien", "cao-tuoi")
TRAN = 150000  # ký tự mỗi ModuleScript (Roblox chặn Source trên 200000)
LOP = {"mouth": "m", "eyes": "e", "brow": "b", "fx": "f"}
NHOM = {"goc37": "g", "bo105": "h"}  # chớp + 9 miệng nói; TFE dùng g cho mã <= 36, h cho mã khác (và mượn g khi ô h hỏng)
DOC_RECT = r'\["([\w-]+)"\] = \{(\d[\d, .-]*)\}'


def doc_bo(bo):
    A = (KIT / bo / "Atlas.luau").read_text(encoding="utf8")
    C = (KIT / bo / "Clips.luau").read_text(encoding="utf8")
    ids = dict(re.findall(r'\["([\w-]+)"\] = "(\d+)"', (KIT / bo / "AtlasIds.luau").read_text(encoding="utf8")))
    pos = [(m.group(1), m.start()) for m in re.finditer(r'\["(tre-em|nguoi-tre|trung-nien|cao-tuoi)"\] = \{', A)]
    R = {}
    for (a, i), nx in zip(pos, [p[1] for p in pos[1:]] + [len(A)]):
        seg = A[i:nx]
        if "-eyes" in seg:
            R[a] = dict(re.findall(DOC_RECT, seg))
    return R, C, ids


def clips(C, codes):
    out = []
    for m in re.finditer(r'\n    \["(\d+)"\] = \{\n([\s\S]*?)\n    \},', C):
        if m.group(1) not in codes:
            continue
        b = m.group(2)
        dur = re.search(r'"duration"\] = ([\d.]+)', b).group(1)
        lp = re.search(r'"loopFrom"\] = (\S+),', b).group(1)
        tr = []
        for t in re.finditer(r'\["(fx|brow|eyes|mouth)"\] = \{\n([\s\S]*?)\n            \}', b):
            ks = re.findall(r'\{([^{}]+)\}', t.group(2))
            tr.append(t.group(1)[0] + "=" + ";".join(k.replace(" ", "").replace("0.", ".") for k in ks))
        out.append(m.group(1) + " " + dur + " " + ("-" if lp == "false" else lp) + " " + " ".join(tr))
    return out


def doc_cam():
    d = json.loads((G / "tools" / "kho_kit" / "mat_cam.json").read_text(encoding="utf8"))  # bảng cấm dùng chung duy nhất
    return {"*": sorted(d["moi_tuoi"]), **{t: sorted(v) for t, v in d["theo_nhom"].items()}}


def ma_chinh_thuc():
    return set(json.loads((HERE / "ten_mat.json").read_text(encoding="utf8"))["ma"])


def mat_cam_text(cam):
    L = ["cam " + t + " " + " ".join(cam[t]) for t in sorted(cam) if cam[t]]
    return "return [==[\n" + "\n".join(L) + "\n]==]\n"


def o_nhom(k):
    """'goc37-blink' → 'gk'; 'bo105-viseme-a' → 'hva'; khác → None."""
    h, _, l = k.partition("-")
    if h not in NHOM:
        return None
    if l == "blink":
        return NHOM[h] + "k"
    if l.startswith("viseme-"):
        return NHOM[h] + "v" + l[7:]
    return None


def sinh():
    """Đủ mọi mã chính thức × 4 tuổi. Trả (dict tên tệp → nội dung, báo cáo)."""
    RA, CA, IA = doc_bo("AnimeFaceR6")
    RV, CV, IV = doc_bo("VillainFaceR6")
    cam = doc_cam()
    need = {t: ma_chinh_thuc() for t in TUOI}
    dong, bc, tat_ca = {}, [], set()
    for tu in sorted(need):
        codes = need[tu]
        tat_ca |= codes
        e = {}
        for k, v in RA[tu].items():
            h, _, l = k.partition("-")
            if h in codes and l in LOP:
                e[h + LOP[l]] = v.replace(" ", "")
            elif o_nhom(k):
                e[o_nhom(k)] = v.replace(" ", "")
        for k, v in RV[tu].items():
            h, _, l = k.partition("-")
            if h in codes and l in LOP:
                p = v.replace(" ", "").split(",")
                p[0] = str(int(p[0]) + 5)  # trang villain đặt sau 5 ô anime
                e[h + LOP[l]] = ",".join(p)
        ids = [IA.get(f"{tu}-{i}", "0") for i in range(1, 6)] + [IV.get(f"{tu}-{i}", "0") for i in range(1, 3)]
        dong[tu] = "@" + tu + " " + ",".join(ids) + " " + " ".join(f"{k}:{v}" for k, v in sorted(e.items()))
        cam_tu = set(cam.get("*", [])) | set(cam.get(tu, []))
        thieu = sorted(c for c in codes if c + "e" not in e)
        bc.append(f"{tu}: {len(codes)} mã | thiếu ô mắt (không có trong kit): {thieu} | mã cấm: {sorted(c for c in codes if c in cam_tu)}")
    cl = clips(CA, tat_ca) + clips(CV, tat_ca)
    bc.append("thiếu clip: " + str(sorted(tat_ca - {x.split()[0] for x in cl})))
    n = 3
    while True:  # chia module tới khi mọi tệp dưới TRAN (không bớt mã)
        kho = [[] for _ in range(n)]
        for tu in sorted(dong, key=lambda t: -len(dong[t])):  # tham lam theo cỡ
            kho[min(range(n), key=lambda i: sum(map(len, kho[i])))].append(dong[tu])
        out = {}
        for i in range(n):
            for nm, ds in (("rect", kho[i]), ("clip", cl[i::n])):
                out[f"mat_{nm}_{i + 1}.luau"] = "return [==[\n" + "\n".join(ds) + "\n]==]\n" if ds else "return ''\n"
        if max(map(len, out.values())) <= TRAN:
            break
        n += 1
        if n > 60:
            sys.exit("LỖI: một dòng dữ liệu đã vượt trần module")
    out["mat_cam.luau"] = mat_cam_text(cam)
    return out, bc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ra")
    ap.add_argument("--phim")
    a = ap.parse_args()
    if bool(a.ra) == bool(a.phim):
        sys.exit("LỖI: cần đúng một trong --ra <thư mục> | --phim <thư mục tập>")
    ra = Path(a.ra) if a.ra else Path(a.phim) / "b5" / "src"
    ra.mkdir(parents=True, exist_ok=True)
    out, bc = sinh()
    for f in list(ra.glob("mat_rect_*.luau")) + list(ra.glob("mat_clip_*.luau")):
        if f.name not in out:
            f.unlink()  # module thừa của lần sinh trước
    for n, ct in out.items():
        (ra / n).write_text(ct, encoding="utf8", newline="\n")
    print("\n".join(bc))
    print("đã ghi", len(out), "tệp vào", ra)


if __name__ == "__main__":
    main()
