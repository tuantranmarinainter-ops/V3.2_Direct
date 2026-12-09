"""Chụp cửa sổ Roblox Studio bằng PrintWindow (không cần đưa ảnh vào chat).

Cách dùng:
  python tools/v32di/direct/chup_studio.py <out.jpg>                 # cắt vùng 3D mặc định
  python tools/v32di/direct/chup_studio.py <out.jpg> --full          # lưu nguyên cửa sổ
  python tools/v32di/direct/chup_studio.py <out.jpg> --keep-full     # lưu vùng 3D + thêm <out>_full.jpg
  python tools/v32di/direct/chup_studio.py <out.jpg> --key "V2 Ro" --crop 372,175,2150,1335

Đặt camera trước bằng execute_luau (Camera Scriptable), rồi chạy lệnh này.
In ra: kích thước, độ sáng trung bình, độ lệch chuẩn (std thấp ~0 = ảnh xám/bị che).
Studio phải đang mở, không thu nhỏ; chuột ra khỏi khung 3D.
"""
import argparse
import ctypes
import os
import sys
try: sys.stdout.reconfigure(encoding="utf-8")
except Exception: pass
import sys
from ctypes import wintypes

from PIL import Image, ImageStat

DEFAULT_KEY = "V2 Ro"
DEFAULT_CROP = (372, 175, 2150, 1335)  # vùng 3D khi Studio phóng to trên màn 2576x1416


def find_window(key):
    u = ctypes.windll.user32
    found = []
    proc = ctypes.WINFUNCTYPE(ctypes.c_bool, ctypes.c_void_p, ctypes.c_void_p)
    u.GetWindowTextLengthW.argtypes = [ctypes.c_void_p]
    u.GetWindowTextW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p, ctypes.c_int]
    u.IsWindowVisible.argtypes = [ctypes.c_void_p]

    def cb(h, _):
        n = u.GetWindowTextLengthW(h)
        if n and u.IsWindowVisible(h):
            b = ctypes.create_unicode_buffer(n + 1)
            u.GetWindowTextW(h, b, n + 1)
            if key in b.value and "Roblox Studio" in b.value:
                found.append((h, b.value))
        return True

    u.EnumWindows(proc(cb), None)
    return found


def grab(h):
    u, g = ctypes.windll.user32, ctypes.windll.gdi32
    r = wintypes.RECT()
    u.GetWindowRect.argtypes = [ctypes.c_void_p, ctypes.POINTER(wintypes.RECT)]
    u.GetWindowRect(h, ctypes.byref(r))
    w, hh = r.right - r.left, r.bottom - r.top
    u.GetWindowDC.argtypes = [ctypes.c_void_p]
    u.GetWindowDC.restype = ctypes.c_void_p
    u.ReleaseDC.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    g.CreateCompatibleDC.argtypes = [ctypes.c_void_p]
    g.CreateCompatibleDC.restype = ctypes.c_void_p
    g.CreateCompatibleBitmap.argtypes = [ctypes.c_void_p, ctypes.c_int, ctypes.c_int]
    g.CreateCompatibleBitmap.restype = ctypes.c_void_p
    g.SelectObject.argtypes = [ctypes.c_void_p, ctypes.c_void_p]
    g.DeleteObject.argtypes = [ctypes.c_void_p]
    g.DeleteDC.argtypes = [ctypes.c_void_p]
    u.PrintWindow.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]
    g.GetDIBits.argtypes = [ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint, ctypes.c_uint,
                            ctypes.c_void_p, ctypes.c_void_p, ctypes.c_uint]

    hdc = u.GetWindowDC(h)
    mdc = g.CreateCompatibleDC(hdc)
    bmp = g.CreateCompatibleBitmap(hdc, w, hh)
    g.SelectObject(mdc, bmp)
    ok = u.PrintWindow(h, mdc, 2)  # PW_RENDERFULLCONTENT

    class BIH(ctypes.Structure):
        _fields_ = [("biSize", ctypes.c_uint32), ("biWidth", ctypes.c_int32), ("biHeight", ctypes.c_int32),
                    ("biPlanes", ctypes.c_uint16), ("biBitCount", ctypes.c_uint16),
                    ("biCompression", ctypes.c_uint32), ("biSizeImage", ctypes.c_uint32),
                    ("a", ctypes.c_int32), ("b", ctypes.c_int32), ("c", ctypes.c_uint32), ("d", ctypes.c_uint32)]

    bi = BIH(ctypes.sizeof(BIH), w, -hh, 1, 32, 0, 0, 0, 0, 0, 0)
    buf = ctypes.create_string_buffer(w * hh * 4)
    g.GetDIBits(mdc, bmp, 0, hh, buf, ctypes.byref(bi), 0)
    g.DeleteObject(bmp)
    g.DeleteDC(mdc)
    u.ReleaseDC(h, hdc)
    return ok, Image.frombuffer("RGB", (w, hh), buf, "raw", "BGRX", 0, 1)


def co_khung_ban_dung(img):
    """Chốt chặn: 4 góc chữ L xanh ngọc (61,214,187) của plugin Bàn dựng shot còn trong ảnh."""
    import numpy as np
    a = np.asarray(img.convert("RGB")).astype(int)
    return int((np.abs(a - (61, 214, 187)).max(2) <= 2).sum()) > 250


def main():
    ap = argparse.ArgumentParser(description="Chụp cửa sổ Roblox Studio ra file.")
    ap.add_argument("out")
    ap.add_argument("--key", default=DEFAULT_KEY, help="chuỗi có trong tiêu đề cửa sổ Studio")
    ap.add_argument("--crop", default=",".join(map(str, DEFAULT_CROP)), help="x0,y0,x1,y1")
    ap.add_argument("--full", action="store_true", help="không cắt, lưu nguyên cửa sổ")
    ap.add_argument("--keep-full", action="store_true", help="lưu thêm bản nguyên cửa sổ <out>_full")
    ap.add_argument("--quality", type=int, default=90)
    a = ap.parse_args()

    ctypes.windll.user32.SetProcessDPIAware()
    wins = find_window(a.key)
    if not wins:
        sys.exit(f"Không thấy cửa sổ Roblox Studio có '{a.key}' trong tiêu đề.")
    if len(wins) > 1:
        print("Nhiều cửa sổ khớp, dùng cái đầu:", [t for _, t in wins])
    ok, img = grab(wins[0][0])
    if co_khung_ban_dung(img):
        print("LỖI KHUNG: ảnh dính khung plugin Bàn dựng shot. Gọi _G.BanDungShot.nhuong(60) trước khi chụp, xong gọi tra().")
    if not ok:
        sys.exit("PrintWindow thất bại.")

    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if a.keep_full:
        root, ext = os.path.splitext(a.out)
        img.save(f"{root}_full{ext}", quality=a.quality)
    if not a.full:
        box = tuple(int(v) for v in a.crop.split(","))
        img = img.crop(box)
    img.save(a.out, quality=a.quality)
    st = ImageStat.Stat(img.convert("L"))
    mean, std = round(st.mean[0], 1), round(st.stddev[0], 1)
    print(f"{a.out} size={img.size[0]}x{img.size[1]} mean={mean} std={std}")
    if std < 5:
        print("CẢNH BÁO: ảnh gần như một màu — Studio bị che, thu nhỏ hoặc chưa vẽ xong.")


if __name__ == "__main__":
    __import__("sys").path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parents[2] / "tap_phim")); import giu_luot; giu_luot.tu_argv("chup_studio")  # H5: có --phim tập mới thì phải có lượt đang mở
    main()
