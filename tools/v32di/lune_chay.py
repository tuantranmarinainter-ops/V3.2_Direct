r"""V3.2_Di T26.1 · tìm và chạy lune 0.11.1 (không tải lune; máy đã có).
tim() -> đường lune.exe: biến môi trường LUNE -> `lune` trên PATH -> %LOCALAPPDATA%\lune\0.11.1\lune.exe.
  Không có -> FileNotFoundError nêu đủ 3 chỗ đã tìm (không rơi về bộ đọc cũ).
chay(script, *doi, timeout=60) -> subprocess.CompletedProcess  (text, utf-8, cwd = gốc kho)."""
import os
import pathlib
import shutil
import subprocess

GOC = pathlib.Path(__file__).resolve().parents[2]


def tim():
    da_tim = []
    e = os.environ.get("LUNE")
    if e:
        if os.path.isfile(e):
            return e
        da_tim.append("biến môi trường LUNE=%s (không có file)" % e)
    else:
        da_tim.append("biến môi trường LUNE (chưa đặt)")
    p = shutil.which("lune")
    if p:
        return p
    da_tim.append("`lune` trên PATH (không thấy)")
    la = os.environ.get("LOCALAPPDATA", "")
    q = os.path.join(la, "lune", "0.11.1", "lune.exe") if la else ""
    if q and os.path.isfile(q):
        return q
    da_tim.append("%s (không có file)" % (q or r"%LOCALAPPDATA%\lune\0.11.1\lune.exe (LOCALAPPDATA chưa đặt)"))
    raise FileNotFoundError("không tìm thấy lune 0.11.1; đã tìm: " + "; ".join(da_tim))


def chay(script, *doi, timeout=60):
    return subprocess.run([tim(), "run", str(script), *map(str, doi)], capture_output=True, text=True,
                          encoding="utf-8", errors="replace", cwd=str(GOC), timeout=timeout)
