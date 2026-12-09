"""T9 · lưới chấm mù Bóng bay: 18 khung giữa các shot của di/phim.mp4 (không có bản V3.2 đối chứng).
Ra: luoi_1.jpg, luoi_2.jpg, luoi_3.jpg (mỗi tờ 6 khung, 3 cột x 2 dòng, ~800 px rộng, ghi giây).
Dùng: python -I -X utf8 tap_bong_bay_di/cham_mu/lam_luoi.py
"""
import pathlib, subprocess, tempfile
from PIL import Image, ImageDraw, ImageFont

GOC = pathlib.Path(__file__).resolve().parent
PHIM = GOC.parent / "di" / "phim.mp4"
MOC = [1.0, 3.0, 4.8, 5.8, 7.0, 8.2, 9.4, 10.2, 11.5, 13.2, 14.6, 17.6, 19.0, 20.3, 21.7, 23.6, 25.3, 28.2]
W = 260


def font(co):
    for f in ("arialbd.ttf", "arial.ttf"):
        try:
            return ImageFont.truetype(f, co)
        except OSError:
            pass
    return ImageFont.load_default()


def main():
    tmp = pathlib.Path(tempfile.mkdtemp())
    f = font(18)
    for to in range(3):
        moc = MOC[to * 6:(to + 1) * 6]
        o = []
        for i, t in enumerate(moc):
            ra = tmp / f"k{to}_{i}.jpg"
            subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(PHIM), "-frames:v", "1",
                            "-vf", f"scale={W}:-2", str(ra)], check=True)
            o.append((t, Image.open(ra).convert("RGB")))
        h = o[0][1].size[1]
        im = Image.new("RGB", (W * 3 + 16, (h + 26) * 2 + 8), (20, 20, 24))
        d = ImageDraw.Draw(im)
        for i, (t, k) in enumerate(o):
            x, y = 4 + (i % 3) * (W + 4), 4 + (i // 3) * (h + 30)
            d.text((x + 4, y), f"{t:.1f}s", fill=(255, 220, 90), font=f)
            im.paste(k, (x, y + 24))
        im.save(GOC / f"luoi_{to + 1}.jpg", quality=88)
    print("3 tờ ->", GOC)


if __name__ == "__main__":
    main()
