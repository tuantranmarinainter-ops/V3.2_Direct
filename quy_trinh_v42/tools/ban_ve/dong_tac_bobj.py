"""Động tác từ file .bobj (bộ Mixamo→R6 tên Việt, 'r6_roblox') cho máy dựng Python.
Dữ liệu: logs/kho/thu10/khoi_dope.json do tools/kho/thu10_khoi.mts sinh (20 khung/s, mỗi khung 6 khối đầu,thân,chân T,chân P,tay T,tay P × [px,py,pz,qx,qy,qz,qw]×1000, đơn vị stud,
khối ở hướng nhìn (0,1) của máy dựng; tay/chân/đầu đã gắn khớp trên thân). khoi(tên, t) -> mảng (6,7) nội suy; dong_tac.DongTac.tai trả {'khoi_bobj': mảng} khi tên có ở đây, nguoi.dung_nguoi đọc khoá đó."""
import json, os, pathlib, re
import numpy as np

FILE = pathlib.Path(os.environ.get('BOBJ_KHOI') or pathlib.Path(__file__).resolve().parents[3] / 'logs/kho/thu10/khoi_dope.json')
FPS = 20.0
_D = {}   # toàn kho (nạp lười)
_T = {}   # bộ thu10 (một file)
DIR = pathlib.Path(os.environ.get('BOBJ_KHOI_DIR') or pathlib.Path(__file__).resolve().parents[3] / 'logs/kho/toan_kho_v42/khoi')   # toàn kho V4.2: mỗi động tác 1 file <tên>.json (tools/kho/thu10_khop.py --toan), nạp lười
_OK = re.compile(r'^[a-z0-9_]+$')


def _nap():
    if not _T and FILE.exists():
        for k, v in json.loads(FILE.read_text(encoding='utf8')).items():
            _T[k] = np.array(v['d'], float).reshape(v['n'], 6, 7) / 1000.0
    return _T


def _dir(ten):
    """mảng (n,6,7) của động tác trong thư mục toàn kho (nạp lười, nhớ lại); None nếu không có."""
    if ten not in _D and _OK.match(ten or '') and (DIR / (ten + '.json')).exists():
        v = json.loads((DIR / (ten + '.json')).read_text(encoding='utf8')); _D[ten] = np.array(v['d'], float).reshape(v['n'], 6, 7) / 1000.0
    return _D.get(ten)


def _tim(ten):
    return _dir(ten) if _dir(ten) is not None else _nap().get(ten)


def co(ten):
    return _tim(ten) is not None


def giay(ten):
    return (len(_tim(ten)) - 1) / FPS


def khoi(ten, t):
    """t giây (kẹp 0..hết clip). Trả (6,7): vị trí 3 + quaternion x,y,z,w đã chuẩn hoá (slerp giữa 2 khung)."""
    a = _tim(ten); f = min(max(t, 0.0) * FPS, len(a) - 1); i = int(f); j = min(i + 1, len(a) - 1); w = f - i
    p = a[i, :, :3] * (1 - w) + a[j, :, :3] * w
    q0, q1 = a[i, :, 3:], a[j, :, 3:]; d = np.sum(q0 * q1, 1, keepdims=True); q1 = np.where(d < 0, -q1, q1)
    q = q0 * (1 - w) + q1 * w; q /= np.linalg.norm(q, axis=1, keepdims=True)
    return np.hstack([p, q])


def quat_ra_R(q):
    x, y, z, w = q
    return np.array([[1 - 2 * (y * y + z * z), 2 * (x * y - z * w), 2 * (x * z + y * w)],
                     [2 * (x * y + z * w), 1 - 2 * (x * x + z * z), 2 * (y * z - x * w)],
                     [2 * (x * z - y * w), 2 * (y * z + x * w), 1 - 2 * (x * x + y * y)]])


def R_ra_quat(R):
    """ma trận quay 3x3 -> (x,y,z,w) chuẩn hoá (ngược quat_ra_R)."""
    R = np.asarray(R, float); tr = R[0, 0] + R[1, 1] + R[2, 2]
    if tr > 0: S = np.sqrt(tr + 1) * 2; q = [(R[2, 1] - R[1, 2]) / S, (R[0, 2] - R[2, 0]) / S, (R[1, 0] - R[0, 1]) / S, S / 4]
    elif R[0, 0] > R[1, 1] and R[0, 0] > R[2, 2]: S = np.sqrt(1 + R[0, 0] - R[1, 1] - R[2, 2]) * 2; q = [S / 4, (R[0, 1] + R[1, 0]) / S, (R[0, 2] + R[2, 0]) / S, (R[2, 1] - R[1, 2]) / S]
    elif R[1, 1] > R[2, 2]: S = np.sqrt(1 + R[1, 1] - R[0, 0] - R[2, 2]) * 2; q = [(R[0, 1] + R[1, 0]) / S, S / 4, (R[1, 2] + R[2, 1]) / S, (R[0, 2] - R[2, 0]) / S]
    else: S = np.sqrt(1 + R[2, 2] - R[0, 0] - R[1, 1]) * 2; q = [(R[0, 2] + R[2, 0]) / S, (R[1, 2] + R[2, 1]) / S, S / 4, (R[1, 0] - R[0, 1]) / S]
    q = np.array(q); return q / np.linalg.norm(q)


def tron(a, b, w):
    """trộn hai mảng (6,7) cùng kiểu khoi(): vị trí lerp, quaternion slerp từng khối; w=0 -> a, w=1 -> b."""
    a, b = np.asarray(a, float), np.asarray(b, float); p = a[:, :3] * (1 - w) + b[:, :3] * w
    q0, q1 = a[:, 3:], b[:, 3:]; d = np.sum(q0 * q1, 1, keepdims=True); q1 = np.where(d < 0, -q1, q1); d = np.clip(np.abs(d), 0, 1)
    om = np.arccos(d); sn = np.sin(om); ok = sn > 1e-6
    k0 = np.where(ok, np.sin((1 - w) * om) / np.where(ok, sn, 1), 1 - w); k1 = np.where(ok, np.sin(w * om) / np.where(ok, sn, 1), w)
    q = q0 * k0 + q1 * k1; q /= np.linalg.norm(q, axis=1, keepdims=True)
    return np.hstack([p, q])
