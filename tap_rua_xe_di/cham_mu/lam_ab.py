"""T8 · bộ chấm mù A/B: V3.2 (doi_chung/v32.mp4) với V3.2_Di (di/phim.mp4).
Mỗi giây mốc lấy 1 khung của cả hai, đặt A/B ngẫu nhiên theo từng dòng; khoá giấu ở khoa.json.
Ra: luoi_ab_1.jpg, luoi_ab_2.jpg (mỗi tờ 6 dòng × 2 cột, ~800 px rộng), video_A.mp4 / video_B.mp4 (gán ngẫu nhiên cả phim).
Dùng: python -I -X utf8 tap_rua_xe_di/cham_mu/lam_ab.py
"""
import json, pathlib, random, secrets, shutil, subprocess, tempfile

from PIL import Image, ImageDraw, ImageFont

GOC = pathlib.Path(__file__).resolve().parent
TAP = GOC.parent
NGUON = {"v32": TAP / "doi_chung" / "v32.mp4", "di": TAP / "di" / "phim.mp4"}
MOC = [0.8, 2.2, 4.4, 6.0, 8.0, 9.6, 11.0, 13.2, 15.4, 18.6, 21.5, 23.2, 24.5, 26.6, 27.4, 28.0, 28.8, 29.7]  # giữa các shot
W = 260


def khung(mp4, t, ra):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(mp4), "-frames:v", "1",
                    "-vf", f"scale={W}:-2", str(ra)], check=True)
    return Image.open(ra).convert("RGB")


def font(co):
    for f in ("arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, co)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    rng = random.Random(secrets.randbits(64))
    tmp = pathlib.Path(tempfile.mkdtemp())
    khoa = {"video": {}, "dong": []}
    ab = ["v32", "di"]; rng.shuffle(ab)
    khoa["video"] = {"A": ab[0], "B": ab[1]}
    for nhan, ten in khoa["video"].items():
        shutil.copyfile(NGUON[ten], GOC / f"video_{nhan}.mp4")
    f = font(18)
    nua = len(MOC) // 3
    for to in range(3):
        moc = MOC[to * nua:(to + 1) * nua]
        anh = []
        for t in moc:
            cap = ["v32", "di"]; rng.shuffle(cap)
            khoa["dong"].append({"giay": t, "A": cap[0], "B": cap[1]})
            anh.append((t, khung(NGUON[cap[0]], t, tmp / f"a{t}.jpg"), khung(NGUON[cap[1]], t, tmp / f"b{t}.jpg")))
        h = anh[0][1].height
        cot = len(anh)
        tam = Image.new("RGB", (cot * (W + 8) + 8, 2 * (h + 30) + 8), (16, 16, 16))
        d = ImageDraw.Draw(tam)
        for i, (t, a, b) in enumerate(anh):
            x = 8 + i * (W + 8)
            for j, (nhan, im) in enumerate((("A", a), ("B", b))):
                y = 8 + j * (h + 30)
                d.text((x, y), f"{t:.1f}s  {nhan}", fill=(255, 210, 0), font=f)
                tam.paste(im, (x, y + 24))
        tam.save(GOC / f"luoi_ab_{to + 1}.jpg", quality=88)
    (GOC / "khoa.json").write_text(json.dumps(khoa, ensure_ascii=False, indent=1), encoding="utf8")
    print("xong:", ", ".join(f"luoi_ab_{i}.jpg" for i in (1, 2, 3)), "+ video_A/B.mp4; khoá ở khoa.json (không mở trước khi chấm)")


if __name__ == "__main__":
    main()
