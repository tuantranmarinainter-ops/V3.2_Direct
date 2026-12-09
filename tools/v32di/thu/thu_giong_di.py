"""Phép thử giong_di (phần không cần VieNeu): doc_loi bỏ * và đổi / thành phẩy; tinh_cau nối câu + nghỉ.
Dùng: python -I -X utf8 tools/v32di/thu/thu_giong_di.py   (thoát 0 = đạt)"""
import pathlib, sys, tempfile
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import giong_di as G

loi = 0
with tempfile.TemporaryDirectory() as d:
    p = pathlib.Path(d) / "loi.txt"
    p.write_text('Ở thị trấn này, mỗi lời hứa / mọc thành một *quả bóng*.\n\n# ghi chú\nVừa hứa “xong” / rồi đi.\n', encoding="utf8")
    c = G.doc_loi(p)
    mong = [(1, "Ở thị trấn này, mỗi lời hứa, mọc thành một quả bóng."), (2, "Vừa hứa xong, rồi đi.")]
    if c != mong: print("SAI doc_loi:", c); loi += 1
cj = G.tinh_cau([2.0, 1.5, 3.0], 0.35)
mong = [{"cau": 1, "t0": 0.0, "t1": 2.0}, {"cau": 2, "t0": 2.35, "t1": 3.85}, {"cau": 3, "t0": 4.2, "t1": 7.2}]
if cj != mong: print("SAI tinh_cau:", cj); loi += 1
print("thu_giong_di: %d lỗi" % loi)
sys.exit(1 if loi else 0)
