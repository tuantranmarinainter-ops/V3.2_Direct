# Tự kiểm ngoài Studio (không cần Roblox). Chạy: python -I -X utf8 tools/mat_dong/tfe_chung/kiem_tu.py
# 1) Sinh dữ liệu đủ 4 tuổi × mọi mã; 2) parse RECT/CLIP/mat_cam đúng cách TFE parse; 3) duyệt mã × tuổi: mã không cấm thì phải có ô mắt, clip,
#    mọi ô trỏ trang có id thật (khác "0"), trang trong dải ids, có chớp + 9 miệng của nhóm g/h; ánh xạ nhóm g/h đúng trang goc37/bo105;
# 4) kiểm TFE Luau: cân bằng khối + có đủ API (dat, kiemMa, taiTruoc, kiemTai, DU_PHONG, IsLoaded, CHO_TAI) + không còn mượn g/tấm hỏng.
# CHƯA CÓ trình luau/luajit/stylua: cú pháp Luau và hành vi trong Studio CHƯA chạy thật.
import json, re, sys, tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import gen_mat

VIS = ("a", "e", "fv", "i", "lth", "mbp", "nghi", "o", "u")
loi = []


def ck(c, m):
    if not c:
        loi.append(m)


def strlit(t):
    m = re.search(r"\[==\[\n?(.*?)\n?\]==\]", t, re.S)
    return m.group(1) if m else ""


def parse(d):
    RECT, IDS, CLIP, CAM = {}, {}, {}, {}
    tu = None
    for i in range(1, 1 + len(list(d.glob("mat_rect_*.luau")))):
        for ln in strlit((d / f"mat_rect_{i}.luau").read_text(encoding="utf8")).split("\n"):
            for w in ln.split():
                if w.startswith("@"):
                    tu = w[1:]
                    RECT[tu] = {}
                elif ":" not in w:
                    IDS[tu] = w.split(",")
                else:
                    n, s = w.split(":", 1)
                    RECT[tu][n] = [float(x) for x in s.split(",")]
        for ln in strlit((d / f"mat_clip_{i}.luau").read_text(encoding="utf8")).split("\n"):
            if ln.strip():
                CLIP[ln.split()[0]] = ln
    for ln in strlit((d / "mat_cam.luau").read_text(encoding="utf8")).split("\n"):
        w = ln.split()
        if w and w[0] == "cam":
            CAM.setdefault(w[1], set()).update(w[2:])
    return RECT, IDS, CLIP, CAM


def balance(src):
    s = re.sub(r"--\[==?\[.*?\]==?\]", "", src, flags=re.S)
    s = re.sub(r"\[==\[.*?\]==\]", '""', s, flags=re.S)
    s = re.sub(r'"(\\.|[^"\\\n])*"', '""', s)
    s = re.sub(r"'(\\.|[^'\\\n])*'", "''", s)
    s = re.sub(r"--[^\n]*", "", s)
    t = re.findall(r"\b(function|if|do|repeat|end|until|for|while)\b", s)
    mo = t.count("function") + t.count("if") + t.count("repeat") + t.count("do") - t.count("for") - t.count("while") + t.count("for") + t.count("while")
    # for/while mở khối cùng với 'do' của nó: tổng mở = function + if + repeat + do (do của for/while đã gồm)
    mo = t.count("function") + t.count("if") + t.count("repeat") + t.count("do")
    return mo, t.count("end") + t.count("until")


def main():
    tens = ["k"] + ["v" + v for v in VIS]
    with tempfile.TemporaryDirectory() as td:
        d = Path(td)
        out, bc = gen_mat.sinh()
        for n, ct in out.items():
            (d / n).write_text(ct, encoding="utf8", newline="\n")
        RECT, IDS, CLIP, CAM = parse(d)
        ck(set(RECT) == set(gen_mat.TUOI), f"thiếu tuổi: {sorted(RECT)}")
        ck(CAM == {"*": {"25", "28", "29", "64", "69", "74"}}, f"CAM={CAM}")
        ck("hong" not in out["mat_cam.luau"], "mat_cam còn dòng hong")
        tong = 0
        for tu in gen_mat.TUOI:
            R, ids = RECT[tu], IDS[tu]
            ck(len(ids) == 7, f"{tu}: ids {len(ids)} != 7")
            dung, cam, khong_o = [], [], []
            for i in range(0, 132):
                ma = f"{i:02d}" if i < 100 else str(i)
                if ma in CAM["*"] or ma in CAM.get(tu, set()):
                    cam.append(ma)
                    continue
                if ma + "e" not in R:
                    khong_o.append(ma)
                    continue
                dung.append(ma)
                ck(ma in CLIP, f"{tu} {ma}: thiếu clip")
                for n in "bemf":
                    if ma + n in R:
                        pg = int(R[ma + n][0])
                        ck(1 <= pg <= 7 and ids[pg - 1] != "0", f"{tu} {ma}{n}: trang {pg} không có id")
                bo = "g" if i <= 36 else "h"
                for t in tens:
                    ck(bo + t in R, f"{tu} {ma}: thiếu ô {bo}{t}")
                ck(bo + "vnghi" in R, f"{tu} {ma}: thiếu miệng nghỉ")
            tong += len(dung)
            ck(set(dung) == gen_mat.ma_chinh_thuc() and len(dung) == 105, f"{tu}: {len(dung)} mã, phải đúng 105 mã chính thức")
            # ánh xạ nhóm: gk/gv* trang của mã 00–36; hk/hv* trang của mã 37–73; id thật
            pg = lambda lo, hi: {int(R[f"{i:02d}e"][0]) for i in range(lo, hi + 1) if f"{i:02d}e" in R}
            gp, hp = pg(0, 36), pg(37, 73)
            for t in tens:
                for b, tap in (("g", gp), ("h", hp)):
                    p = int(R[b + t][0])
                    ck(p in tap, f"{tu} {b}{t}: trang {p} không thuộc trang {'goc37' if b == 'g' else 'bo105'} {sorted(tap)}")
                    ck(ids[p - 1] != "0", f"{tu} {b}{t}: trang {p} không có id")
            print(f"[{tu}] dùng được {len(dung)} mã | cấm {cam} | không có ô mắt {len(khong_o)} mã | ids {[x[-4:] if x != '0' else '0' for x in ids]}")
        # mã 47 (cũ bị cấm nhầm) và 77 88 99 110 113 giờ phải dùng được với nguoi-tre
        for ma in ("47", "48", "58", "72", "77", "88", "99", "110", "113"):
            ck(ma + "e" in RECT["nguoi-tre"] and ma not in CAM["*"], f"nguoi-tre {ma} đáng lẽ dùng được")
        # hồi quy dữ liệu: ô sinh ra phải khớp bản cũ tập 29/11 (nguoi-tre)
        cu = HERE.parents[2] / "29.11 BAO TEST V3.2 MA BAT HON" / "b5" / "src" / "mat_rect_1.luau"
        if cu.exists():
            cu_r = {}
            for w in strlit(cu.read_text(encoding="utf8")).split():
                if w.startswith("@") or ":" not in w:
                    continue
                n, s = w.split(":", 1)
                cu_r[n] = [float(x) for x in s.split(",")]
            lech = [n for n, v in cu_r.items() if n[:2] not in ("25", "28", "29") and RECT["nguoi-tre"].get(n) != v]
            print("so với bản cũ 29/11: ô cũ", len(cu_r), "lệch", lech)
            ck(not lech, f"lệch bản cũ: {lech}")
        for n, ct in out.items():
            print(f"  {n}: {len(ct)} ký tự")
        tran, gen_mat.TRAN = gen_mat.TRAN, 9000  # ép trần nhỏ: phải tự chia module, không bớt mã
        nho, _ = gen_mat.sinh()
        gen_mat.TRAN = tran
        with tempfile.TemporaryDirectory() as t2:
            for n, ct in nho.items():
                (Path(t2) / n).write_text(ct, encoding="utf8", newline="\n")
            ck(max(map(len, nho.values())) <= 9000 and len(nho) > len(out) and parse(Path(t2))[:3] == (RECT, IDS, CLIP), "chia module làm mất dữ liệu")
        import sinh_ten
        if sinh_ten.NGUON.exists():
            ck(sinh_ten.sinh() == json.loads(sinh_ten.RA.read_text(encoding="utf8")), "ten_mat.json cũ so với quyet-dinh.json (chạy sinh_ten.py)")
    src = (HERE / "TuanFaceEmoticon.luau").read_text(encoding="utf8")
    mo, dong = balance(src)
    print("Luau cân bằng khối: mở", mo, "đóng", dong)
    ck(mo == dong, f"khối Luau lệch mở {mo} đóng {dong}")
    for tok in ("function M.dat", "function M.kiemMa", "function M.taiTruoc", "function M.kiemTai", "DU_PHONG", "IsLoaded", "CHO_TAI", "CHO_TOI_DA", "assetdelivery.roblox.com/v1/asset/?id=", "task.spawn", "mat_cam"):
        ck(tok in src, f"TFE thiếu {tok}")
    for tok in ("oBo", "tamHong", "HONG"):
        ck(not re.search(r"" + tok + r"", src), f"TFE còn {tok} (đã bỏ hẳn tấm hỏng/mượn g)")
    # dat/ve không được có task.wait: chỉ taiTruoc/kiemTai/giamSat được chờ
    for ten in ("M.dat", "M.ve", "M.kiemMa", "M.noi", "M.tat"):
        m = re.search(r"function " + re.escape(ten) + r"\(.*?\n(?=function |local function |M\.IDS)", src, re.S)
        ck(m and "task.wait" not in m.group(0), f"{ten} có task.wait")
    print(f"tổng mã×tuổi dùng được: {tong}")
    for x in loi:
        print("LỖI:", x)
    if loi:
        sys.exit(1)
    print("ĐẠT tất cả kiểm tra tự động (Luau CHƯA chạy thật: không có trình luau/luajit/stylua)")


if __name__ == "__main__":
    main()
