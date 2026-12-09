"""Test sub_dich.py (kiểu dịch sub, nhánh B không giọng) bằng mp4 + srt tự dựng. Chạy: python -I -X utf8 -m pytest tools/tap_phim/test_sub_dich.py"""
import json, pathlib, shutil, subprocess, sys, tempfile, unittest

AQ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQ))
import sub_dich as SD

SRT = '1\n00:00:00,000 --> 00:00:01,500\nIn this town, every kid has a tree.\n\n2\n00:00:01,600 --> 00:00:03,000\nMine was a cactus.\n\n3\n00:00:03,100 --> 00:00:04,800\nTom laughed at it.\n'


@unittest.skipUnless(shutil.which('ffmpeg') and shutil.which('ffprobe'), 'cần ffmpeg')
class TestSubDich(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory(); P = self.P = pathlib.Path(self.t.name)
        (P / 'b0/dau_vao').mkdir(parents=True)
        subprocess.run(['ffmpeg', '-v', 'error', '-f', 'lavfi', '-i', 'testsrc=size=160x90:rate=10:duration=5', '-f', 'lavfi', '-i', 'sine=frequency=440:duration=5',
                        '-shortest', '-pix_fmt', 'yuv420p', str(P / 'b0/dau_vao/mau.mp4')], check=True)
        (P / 'b0/dau_vao/sub_en.srt').write_text(SRT, encoding='utf8')
        self.ph = {'nhanh': 'A', 'toc_do_giong': '4.9', 'b': {'video_mau': 'b0/dau_vao/mau.mp4', 'chu': 'b0/dau_vao/sub_en.srt'}}
        (P / 'b0/phieu_dau_vao.json').write_text(json.dumps(self.ph), encoding='utf8')

    def tearDown(self):
        self.t.cleanup()

    def viet(self, loi, doi):
        (self.P / 'nguon').mkdir(exist_ok=True); (self.P / 'b1').mkdir(exist_ok=True)
        (self.P / 'nguon/loi.txt').write_text(loi, encoding='utf8'); (self.P / 'b1/doi_chieu_dich.txt').write_text(doi, encoding='utf8')

    def test_goc(self):
        r, d = SD.goc(self.P, self.ph)
        self.assertEqual([m for m, _ in r if m == 'LOI'], [])
        self.assertEqual(len(d['cau']), 3); self.assertAlmostEqual(d['cau'][1]['t0'], 1.6)
        self.assertTrue((self.P / 'b0/dau_vao/mau.srt').exists())   # chép cạnh mp4 cho nhap_nhanh_b.mo

    def test_thieu_srt(self):
        ph = dict(self.ph, b={'video_mau': 'b0/dau_vao/mau.mp4', 'chu': ''})
        r, d = SD.goc(self.P, ph)
        self.assertIsNone(d); self.assertTrue(any('sub gốc' in x for _, x in r))

    def test_kiem_dat(self):
        SD.goc(self.P, self.ph)
        self.viet('1|1|tò mò|TOI|Ở thị trấn này, đứa nào cũng có một cái cây.\n2|1|ngượng|TOI|Cây của tôi là xương rồng.\n3|2|buồn|TOI|Thằng Bin cười nó.\n', '1|1|1\n2|2|2\n3|3|3\n')
        self.assertEqual([x for m, x in SD.kiem(self.P, self.ph) if m == 'LOI'], [])

    def test_kiem_bo_cau_va_ten_cam(self):
        SD.goc(self.P, self.ph)
        (self.P / 'b0/mau').mkdir(parents=True, exist_ok=True); (self.P / 'b0/mau/ten_cam.txt').write_text('# tên\nTom\n', encoding='utf8')
        self.viet('1|1|tò mò|TOI|Ở thị trấn này ai cũng có cây.\n2|2|buồn|TOI|Tom cười cây xương rồng của tôi.\n', '1|1|1\n2|3|3\n')
        loi = [x for m, x in SD.kiem(self.P, self.ph) if m == 'LOI']
        self.assertTrue(any('chưa dịch' in x and '2' in x for x in loi))
        self.assertTrue(any('tên cấm' in x for x in loi))

    def test_kiem_bo_co_ly_do(self):
        SD.goc(self.P, self.ph)
        self.viet('1|1|tò mò|TOI|Ở thị trấn này ai cũng có cây.\n2|2|buồn|TOI|Thằng Bin cười cây xương rồng.\n', '1|1|1\n0|2|2|bỏ: gộp vào câu 3\n2|3|3\n')
        self.assertEqual([x for m, x in SD.kiem(self.P, self.ph) if m == 'LOI'], [])

    def test_kiem_dao_thu_tu(self):
        SD.goc(self.P, self.ph)
        self.viet('1|1|a|TOI|Một.\n2|1|a|TOI|Hai.\n3|1|a|TOI|Ba.\n', '1|3|3\n2|1|1\n3|2|2\n')
        self.assertTrue(any('thứ tự' in x for m, x in SD.kiem(self.P, self.ph) if m == 'LOI'))

    def bang_xuong(self, ket):
        (self.P / 'b1').mkdir(exist_ok=True)
        (self.P / 'b1/bang_xuong.md').write_text('# Bảng xương\n## Tự soát 7 điều\nKết quả: %s\n## Việt hoá (gốc → Việt)\n| Gốc | Việt |\n|---|---|\n| Tom | Bin |\n' % ket, encoding='utf8')

    def test_duyet_va_dat(self):
        SD.goc(self.P, self.ph)
        self.viet('1|1|a|TOI|Ở thị trấn này ai cũng có cây.\n2|2|b|TOI|Cây của tôi là xương rồng.\n3|3|c|TOI|Thằng Bin cười nó.\n', '1|1|1\n2|2|2\n3|3|3\n')
        self.bang_xuong('5/7 ĐẠT, 2 TRƯỢT')
        f, ok5, _ = SD.duyet(self.P, self.ph)
        self.assertFalse(ok5); self.assertIn('Việt hoá', f.read_text(encoding='utf8'))
        self.assertIn('5c', SD.dat(self.P, 'tự duyệt', 'thử'))          # 5c trượt: không cho duyệt
        self.bang_xuong('7/7 ĐẠT')
        SD.duyet(self.P, self.ph); self.assertIsNone(SD.trang_thai_duyet(self.P))
        self.assertEqual(SD.dat(self.P, 'người dùng', 'ổn', chua='câu 2'), ''); self.assertFalse(SD.trang_thai_duyet(self.P))
        SD.duyet(self.P, self.ph)                                          # soạn lại vẫn giữ lịch sử duyệt
        self.assertEqual(SD.dat(self.P, 'người dùng', 'đã sửa'), ''); self.assertTrue(SD.trang_thai_duyet(self.P))
        self.assertEqual(f.read_text(encoding='utf8').count('Duyệt dịch: '), 2)

    def test_trang_m1_kieu_dich(self):
        SD.goc(self.P, self.ph)
        self.viet('1|1|a|TOI|Một.\n', '1|1|3\n')
        self.bang_xuong('7/7 ĐẠT')
        (self.P / 'tap.json').write_text('{"loi": "nguon/loi.txt"}', encoding='utf8')
        ra = self.P / 'm1.html'
        subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(AQ / 'trang_duyet_m1.py'), '--tap', str(self.P), '--ra', str(ra)], check=True, capture_output=True)
        h = ra.read_text(encoding='utf8')
        for the in ('Duyệt dịch', 'So Anh ↔ Việt', 'Việt hoá', 'Video mẫu', 'D4 Kiểm dịch sát', 'kiểu dịch'): self.assertIn(the, h)
        self.assertNotIn('Vòng 1: 6 cốt', h)


if __name__ == '__main__':
    unittest.main()
