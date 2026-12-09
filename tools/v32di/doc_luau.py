"""V3.2_Di T26.2 · đọc `return {...}` của một file Luau (shot.luau) sang dict/list bằng lune 0.11.1 (lune/doc_bang.luau).
doc_file(duong) -> dict | list ; doc_bang(van_ban) -> như doc_file nhưng từ chuỗi (ghi tệp tạm trong logs/v32di/_tam/, xoá sau).
Lỗi cú pháp/chạy/giá trị lạ/bảng vòng/quá giờ: LoiLuau(ValueError) 'dòng N: ...'. Thiếu lune: FileNotFoundError.
Bảng chỉ có phần tử mảng -> list; có khoá chữ -> dict; `{}` -> []; khoá lẫn mảng+chữ -> LoiLuau. Gán nil = khoá vắng."""
import json
import os
import subprocess
import sys
import tempfile

_AQ = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, _AQ)
import lune_chay  # noqa: E402

_TAM = os.path.join(os.path.dirname(os.path.dirname(_AQ)), "logs", "v32di", "_tam")


class LoiLuau(ValueError):
    pass


def doc_file(duong, timeout=60):
    try:
        r = lune_chay.chay(os.path.join(_AQ, "lune", "doc_bang.luau"), os.path.abspath(duong), timeout=timeout)
    except subprocess.TimeoutExpired:
        raise LoiLuau("dòng 0: shot.luau chạy quá %g s" % timeout)
    if r.returncode != 0:
        tt = ((r.stderr or r.stdout).strip().splitlines() or ["không rõ"])[0][:200]
        raise LoiLuau("dòng 0: lune thoát mã %d: %s" % (r.returncode, tt))
    try:
        kq = json.loads(r.stdout)
    except ValueError:
        raise LoiLuau("dòng 0: lune in JSON hỏng: %s" % r.stdout[:200])
    if not kq.get("ok"):
        raise LoiLuau(kq.get("loi", "dòng 0: lỗi không rõ"))
    return kq["bang"]


def doc_bang(van_ban, timeout=60):
    os.makedirs(_TAM, exist_ok=True)
    fd, p = tempfile.mkstemp(suffix=".luau", prefix="doc_", dir=_TAM)
    try:
        with os.fdopen(fd, "w", encoding="utf8", newline="\n") as f:
            f.write(van_ban)
        return doc_file(p, timeout)
    finally:
        try:
            os.remove(p)
        except OSError:
            pass
