# Đọc 3 nguồn V4.2 cho V3.2_Di (chỉ đọc): 50 mẫu máy, 4 khối mẫu, kho hiệu ứng.
import importlib.util, json, os, re

_GOC = os.path.dirname(os.path.abspath(__file__))
_ROOT = os.path.dirname(os.path.dirname(_GOC))
_MM = None


def _mm():
    global _MM
    if _MM is None:
        p = os.path.join(_ROOT, "tools", "phim", "mau_may.py")
        s = importlib.util.spec_from_file_location("mau_may_v42", p)
        m = importlib.util.module_from_spec(s)
        s.loader.exec_module(m)
        _MM = m
    return _MM


def mau_may():
    """id -> mẫu của DS (50 mẫu)."""
    return dict(_mm().DS)


def can_vai():
    return set(_mm().CAN_VAI)


def khoi_mau(duong=None):
    """{"hoc_sinh": {"cao","rong","sau"}, ...} từ tools/khoi_mau.lua. Thiếu file/không đủ 4 mẫu -> ValueError."""
    p = duong or os.path.join(_ROOT, "tools", "khoi_mau.lua")
    if not os.path.isfile(p):
        raise ValueError("thiếu file khối mẫu: " + str(p))
    with open(p, encoding="utf-8") as f:
        t = f.read()
    kq = {}
    for m in re.finditer(r"^\s*(\w+)\s*=\s*\{\s*cao\s*=\s*([\d.]+)\s*,\s*rong\s*=\s*([\d.]+)\s*,\s*sau\s*=\s*([\d.]+)", t, re.M):
        kq[m.group(1)] = {"cao": float(m.group(2)), "rong": float(m.group(3)), "sau": float(m.group(4))}
    can = {"tre_em", "hoc_sinh", "chuan", "nguoi_gia"}
    if not can <= set(kq):
        raise ValueError("khoi_mau.lua thiếu mẫu: " + ", ".join(sorted(can - set(kq))))
    return {k: kq[k] for k in sorted(can)}


def _duong_vfx():
    with open(os.path.join(_GOC, "nguong.json"), encoding="utf-8") as f:
        d = json.load(f)
    return d["k1_kho_vfx"]["duong"]


def kho_vfx(duong=None):
    """id -> mục của logs/kho_vfx/muc_luc_giu.json (mặc định theo nguong.json k1_kho_vfx.duong)."""
    p = duong or _duong_vfx()
    if not os.path.isabs(p):
        p = os.path.join(_ROOT, p)
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return {m["id"]: m for m in d}


def kho_vfx_du(duong=None):
    """id -> mục của muc_luc.json (bản đủ 977, cùng thư mục với bản giữ); để báo "chưa duyệt"."""
    p = duong or _duong_vfx()
    if not os.path.isabs(p):
        p = os.path.join(_ROOT, p)
    p = os.path.join(os.path.dirname(p), "muc_luc.json")
    with open(p, encoding="utf-8") as f:
        d = json.load(f)
    return {m["id"]: m for m in d}
