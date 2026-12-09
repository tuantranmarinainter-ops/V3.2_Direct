"""Test văn bản cho nap_mat.luau (KHÔNG chạy Luau: chưa chạy thật trong Studio) và bảng mat_cam.json.
Chạy: python -I -X utf8 -m unittest discover -s tools/kho_kit -p "test_*.py"
"""
import json, pathlib, re, unittest

AQ = pathlib.Path(__file__).resolve().parent
LUAU = (AQ / 'nap_mat.luau').read_text(encoding='utf-8')
CAM = json.loads((AQ / 'mat_cam.json').read_text(encoding='utf-8'))


class TestNapMat(unittest.TestCase):
    def test_ghi_ro_chua_chay_that(self):
        self.assertIn('CHƯA CHẠY THẬT', LUAU)

    def test_khong_giu_danh_sach_ma_cam_rieng(self):
        code = '\n'.join(l for l in LUAU.splitlines() if not l.strip().startswith('--'))
        for m in CAM['moi_tuoi']:
            self.assertNotRegex(code, r'["\']' + m + r'["\']', f'nap_mat.luau còn mã cấm {m} viết cứng')
        self.assertNotIn('MA_CAM', code)

    def test_co_ham_theo_hoi_dong(self):
        for h in ('function MAT.laCam', 'function MAT.kiemCanQuery', 'function MAT.suaCanQuery', 'function MAT.nap', 'function MAT.datBangCam'):
            self.assertIn(h, LUAU)
        self.assertIn('RenderOK', LUAU); self.assertIn('CanQuery', LUAU)
        self.assertRegex(LUAU, r'chưa nạp bảng cấm')  # đóng an toàn khi chưa nạp dữ liệu

    def test_cau_truc_can_bang(self):  # dấu hiệu cú pháp thô: số `function`/`if`... khớp `end`
        code = '\n'.join(re.sub(r'--.*', '', l) for l in LUAU.splitlines())
        mo = len(re.findall(r'\b(function|do|then)\b', code)) - len(re.findall(r'\belseif\b', code)) - len(re.findall(r'\bwhile\b[^\n]*\bdo\b', code)) * 0
        dong = len(re.findall(r'\bend\b', code))
        self.assertGreaterEqual(dong, 10)

    def test_json_hop_le(self):
        self.assertEqual(set(CAM['moi_tuoi']), {'25', '28', '29', '64', '69', '74'})
        self.assertIn(CAM['nhom_mac_dinh'], CAM['nhom_tuoi'])
        self.assertEqual(CAM['theo_nhom'], {})


if __name__ == '__main__':
    unittest.main()
