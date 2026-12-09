# -*- coding: utf-8 -*-
"""Direct Foundation · ghep.py — công cụ máy cho quay/xuất. Gộp từ 02B b8/xuat.py, sub.py và 02C code/ghep.py, phu_de.py.

  python -I -X utf8 tools/v32di/direct/ghep.py fnv <file> ...
      Băm FNV-1a 32 giống nap.luau. So với _G.DF_NGUON trong Studio: khác = Studio chưa chạy bản trên đĩa.
  python -I -X utf8 tools/v32di/direct/ghep.py do-khung --key <tên cửa sổ> [--xoay 90] [--anh ra.png]
      Đo crop 9:16 khi Studio đang bật màn hiệu chỉnh (quay.luau Q.man(true)): tìm viewport (vùng magenta),
      tìm UI Studio đè lên viewport (View Selector...), chọn crop né UI. In --crop cho chup_nhanh và K.KHUNG cho kiem_khung.
  python -I -X utf8 tools/v32di/direct/ghep.py phu-de <cau.json> <ra.ass> [--dai 30]
      cau.json = [[t0, t1, "cụm / cụm / *từ đỏ*"], ...] (giây đoạn nói). Chia thời gian theo độ dài cụm.
  python -I -X utf8 tools/v32di/direct/ghep.py ghep <thư mục khung> <ra.mp4> [--am giong.mp3] [--ass phu_de.ass] [--dai 30]
             [--crop W:H:X:Y] [--goc <gốc repo>] [--cho-lech]
      Kiểm manifest.json (do quay.luau ghi): đủ khung, quay xong, không khung lỗi, bản mã đã nạp = bản trên đĩa.
      Lệch thì dừng (mã 2) trừ khi --cho-lech. Rồi ghép H.264 1080x1920.
"""
import argparse, json, re, subprocess, sys
from pathlib import Path

sys.stdout.reconfigure(encoding="utf-8")


def fnv(b: bytes) -> str:
    h = 2166136261
    for x in b:
        h = ((h ^ x) * 16777619) & 0xFFFFFFFF
    return f"{h:08x}"


# ---------- phụ đề ----------
def ts(x):
    cs = round(x * 100)
    return f"{cs // 360000}:{cs // 6000 % 60:02d}:{cs // 100 % 60:02d}.{cs % 100:02d}"


def chia_cum(cau, dai):
    cum = []
    for a, b, s in cau:
        ps = [x.strip() for x in s.split("/") if x.strip()]
        w = [max(len(x.strip("*")), 3) for x in ps]
        t = a
        for x, n in zip(ps, w):
            d = (b - a) * n / sum(w)
            cum.append([t, t + d, x])
            t += d
    for i, c in enumerate(cum):  # giữ tới cụm sau nếu hở < 0,45 s, tối thiểu 0,3 s
        nxt = cum[i + 1][0] if i + 1 < len(cum) else dai
        c[1] = min(max(c[1], min(nxt, c[1] + 0.45), c[0] + 0.3), nxt, dai)
    return cum


def ass(cum, font="Segoe UI Black", co=92, y=1640):
    def txt(x):
        return re.sub(r"\*(.+?)\*", r"{\\c&H2F3BFF&}\1{\\c&HFFFFFF&}", x)
    dau = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 2\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: Sub,{font},{co},&H00FFFFFF,&H00FFFFFF,&H00000000,&H64000000,1,0,0,0,100,100,0,0,1,8,2,5,40,40,0,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")
    return dau + "".join(f"Dialogue: 0,{ts(a)},{ts(b)},Sub,,0,0,0,,{{\\pos(540,{y})}}{txt(x)}\n" for a, b, x in cum)


# ---------- kiểm manifest ----------
def kiem_manifest(thu_muc: Path, goc: Path):
    """trả (danh sách lỗi, manifest)"""
    mf_p = thu_muc / "manifest.json"
    if not mf_p.exists():
        return ["không có manifest.json: không chứng minh được khung quay từ bản mã nào"], None
    mf = json.loads(mf_p.read_text(encoding="utf-8"))
    loi = []
    if not mf.get("xong"):
        loi.append("manifest: quay chưa xong hoặc bị dừng giữa chừng")
    if mf.get("loi"):
        loi.append(f"manifest: {len(mf['loi'])} khung chụp lỗi, ví dụ {mf['loi'][:5]}")
    thieu = [f for f in range(mf["khung_dau"], mf["khung_cuoi"] + 1) if not (thu_muc / (mf["ten"] % f + ".jpg")).exists()]
    if thieu:
        loi.append(f"thiếu {len(thieu)} khung, ví dụ {thieu[:5]}")
    if not mf.get("nguon"):
        loi.append("manifest không ghi bản mã đã nạp (chưa dùng _G.DF_NAP)")
    for f, v in (mf.get("nguon") or {}).items():
        p = goc / f
        if not p.exists():
            loi.append(f"{f}: không còn trên đĩa")
            continue
        h = fnv(p.read_bytes())
        if h != v["fnv"]:
            loi.append(f"{f}: Studio quay bằng bản {v['fnv']} (nạp {v.get('luc')}), đĩa hiện là {h} → khung KHÔNG phản ánh bản sửa trên đĩa")
    return loi, mf


# ---------- đo crop ----------
def do_khung(key, xoay, anh, le=40):
    import ctypes
    import numpy as np
    sys.path.insert(0, str(Path(__file__).resolve().parent))  # v32di: chup_studio chép cùng thư mục
    import chup_studio as CS
    ctypes.windll.user32.SetProcessDPIAware()
    w = CS.find_window(key)
    if len(w) != 1:
        sys.exit(f"cần đúng 1 cửa sổ khớp '{key}', thấy {len(w)}")
    ok, im = CS.grab(w[0][0])
    a = np.asarray(im.convert("RGB")).astype(int)
    mag = (a[..., 0] > 200) & (a[..., 1] < 80) & (a[..., 2] > 200)
    ys, xs = np.where(mag)
    if len(xs) < 10000:
        sys.exit("không thấy màn magenta: chạy Q.man(true) trong Studio trước")
    vx0, vx1, vy0, vy1 = xs.min(), xs.max() + 1, ys.min(), ys.max() + 1
    vung = mag[vy0:vy1, vx0:vx1]
    ui = ~vung  # phần không magenta trong viewport = UI Studio đè lên
    vh, vw = vung.shape
    # bỏ viền 2 px
    ui[:2, :] = ui[-2:, :] = False
    ui[:, :2] = ui[:, -2:] = False
    if xoay in (90, -90, 270):
        ch, cw = vh, int(round(vh * 16 / 9))
    else:
        ch, cw = vh, int(round(vh * 9 / 16))
    if cw > vw:
        cw, ch = vw, int(round(vw * (9 / 16 if xoay in (90, -90, 270) else 16 / 9)))
    y0 = (vh - ch) // 2
    cot = ui[y0:y0 + ch, :].any(axis=0)  # cột có UI trong dải hàng của crop
    tam = (vw - cw) // 2
    tot = None
    for d in range(0, vw - cw + 1):  # thử lệch dần quanh tâm
        for x0 in (tam - d, tam + d):
            if 0 <= x0 <= vw - cw and not cot[max(0, x0 - le):min(vw, x0 + cw + le)].any():
                tot = x0
                break
        if tot is not None:
            break
    if tot is None:
        print("CẢNH BÁO: không có vị trí crop đủ cỡ né hết UI; dùng crop giữa (UI sẽ lọt khung)")
        tot = tam
    X0, Y0 = vx0 + tot, vy0 + y0
    crop = f"{X0},{Y0},{X0 + cw},{Y0 + ch}"
    khung = dict(x0=round(tot / vw, 4), y0=round(y0 / vh, 4), x1=round((tot + cw) / vw, 4), y1=round((y0 + ch) / vh, 4))
    uy, ux = np.where(ui)
    print(f"viewport cửa sổ: {vx0},{vy0},{vx1},{vy1} ({vw}x{vh})")
    print("UI đè viewport:", f"x {vx0 + ux.min()}..{vx0 + ux.max()}, y {vy0 + uy.min()}..{vy0 + uy.max()}" if len(ux) else "không có")
    print(f"lệch khỏi tâm: {tot - tam} px")
    print(f"--crop {crop}")
    print("K.KHUNG = { x0 = %(x0)s, y0 = %(y0)s, x1 = %(x1)s, y1 = %(y1)s }" % khung)
    if anh:
        from PIL import ImageDraw
        d = ImageDraw.Draw(im)
        d.rectangle([X0, Y0, X0 + cw, Y0 + ch], outline=(0, 255, 0), width=8)
        if len(ux):
            d.rectangle([vx0 + ux.min(), vy0 + uy.min(), vx0 + ux.max(), vy0 + uy.max()], outline=(255, 0, 0), width=8)
        im.reduce(4).save(anh)
    return crop, khung


def main():
    ap = argparse.ArgumentParser()
    sp = ap.add_subparsers(dest="lenh", required=True)
    a = sp.add_parser("fnv"); a.add_argument("file", nargs="+")
    a = sp.add_parser("do-khung"); a.add_argument("--key", required=True); a.add_argument("--xoay", type=int, default=90); a.add_argument("--anh")
    a = sp.add_parser("phu-de"); a.add_argument("cau"); a.add_argument("ra"); a.add_argument("--dai", type=float, default=30)
    a = sp.add_parser("kiem"); a.add_argument("khung"); a.add_argument("--goc", default=".")
    a = sp.add_parser("ghep"); a.add_argument("khung"); a.add_argument("ra")
    a.add_argument("--am"); a.add_argument("--ass"); a.add_argument("--dai", type=float); a.add_argument("--crop")
    a.add_argument("--goc", default="."); a.add_argument("--cho-lech", action="store_true")
    A = ap.parse_args()
    if A.lenh == "fnv":
        for f in A.file:
            b = Path(f).read_bytes(); print(fnv(b), len(b), f)
    elif A.lenh == "do-khung":
        do_khung(A.key, A.xoay, A.anh)
    elif A.lenh == "phu-de":
        cum = chia_cum(json.loads(Path(A.cau).read_text(encoding="utf-8")), A.dai)
        Path(A.ra).write_text(ass(cum), encoding="utf-8"); print(len(cum), "cụm ->", A.ra)
    elif A.lenh in ("kiem", "ghep"):
        K = Path(A.khung).resolve()
        loi, mf = kiem_manifest(K, Path(A.goc).resolve())
        for x in loi:
            print("LỆCH:", x)
        if A.lenh == "kiem":
            print("manifest khớp" if not loi else f"{len(loi)} lệch"); sys.exit(2 if loi else 0)
        if loi and not A.cho_lech:
            sys.exit(2)
        fps = mf["fps"] if mf else 24
        ten = (mf["ten"] if mf else "k%04d") + ".jpg"
        dau = mf["khung_dau"] if mf else 0
        vf = ([f"crop={A.crop}"] if A.crop else []) + ["scale=1080:1920:flags=lanczos:in_range=pc:out_range=tv", "format=yuv420p", "setsar=1"]
        if A.ass:
            vf.append("ass=" + Path(A.ass).name)  # chạy ffmpeg trong thư mục ASS: tránh lỗi đường có dấu cách/ký tự Việt trong filter
        cmd = ["ffmpeg", "-y", "-hide_banner", "-loglevel", "error", "-framerate", str(fps), "-start_number", str(dau), "-i", str(K / ten)]
        if A.am:
            cmd += ["-i", str(Path(A.am).resolve())]
        cmd += ["-vf", ",".join(vf), "-c:v", "libx264", "-preset", "slow", "-crf", "18", "-pix_fmt", "yuv420p", "-r", str(fps)]
        if A.am:
            cmd += ["-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-af", "apad"]
        if A.dai:
            cmd += ["-t", str(A.dai)]
        ra = str(Path(A.ra).resolve())
        cmd += ["-movflags", "+faststart", ra]
        subprocess.run(cmd, check=True, cwd=Path(A.ass).resolve().parent if A.ass else None)
        print(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=codec_name,width,height,r_frame_rate:format=duration", "-of", "compact", ra],
                             capture_output=True, text=True).stdout.strip())


if __name__ == "__main__":
    main()
