"""Phép thử _ma_o_moi: chọn luoi/v<N lớn nhất>/ma_o.json; không có vN thì luoi/ma_o.json; trống thì None.
Dùng: python -I -X utf8 tools/v32di/thu/thu_ma_o_moi.py   (thoát 0 = đạt)"""
import os, pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import chay_di as C
loi = 0
with tempfile.TemporaryDirectory() as d:
    L = pathlib.Path(d, "di", "luoi"); L.mkdir(parents=True)
    if C._ma_o_moi(d) is not None: print("SAI: trống phải None"); loi += 1
    (L / "ma_o.json").write_text("{}")
    if C._ma_o_moi(d) != str(L / "ma_o.json"): print("SAI: phải ra ma_o gốc"); loi += 1
    for n in (1, 2, 10):
        (L / ("v%d" % n)).mkdir(); (L / ("v%d" % n) / "ma_o.json").write_text("{}")
    (L / "v11").mkdir()  # v11 chưa có ma_o -> bỏ
    if C._ma_o_moi(d) != os.path.join(str(L), "v10", "ma_o.json"): print("SAI: phải ra v10:", C._ma_o_moi(d)); loi += 1
print("thu_ma_o_moi: %d lỗi" % loi); sys.exit(1 if loi else 0)
