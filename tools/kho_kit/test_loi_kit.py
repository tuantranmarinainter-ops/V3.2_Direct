"""Test lõi kit bắt buộc (N8). Chạy: python -I -X utf8 tools/kho_kit/test_loi_kit.py"""
import copy, json, pathlib, re, shutil, subprocess, sys, tempfile, unittest

AQ = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(AQ))
import loi_kit as L


class T(unittest.TestCase):
    def setUp(self):
        self.t = tempfile.TemporaryDirectory()
        self.D = pathlib.Path(self.t.name) / 'loi'
        shutil.copytree(L.KHO, self.D)
        self.addCleanup(self.t.cleanup)

    def bo_ma(self, ma, tuoi):
        for f in (self.D / 'mat').glob('mat_rect_*.luau'):
            t = f.read_bytes().decode()
            f.write_bytes('\n'.join(re.sub(rf' {ma}[a-z]:\S+', '', d) if d.startswith('@' + tuoi + ' ') else d for d in t.split('\n')).encode())

    def test_du(self):
        self.assertEqual(L.kiem(self.D), [])

    def test_bo_tung_than(self):
        for d in L.dang_can():
            f = self.D / 'than' / f'{d}.rbxm'; b = f.read_bytes(); f.unlink()
            self.assertEqual(L.kiem(self.D), [f'thiếu thân {d}'])
            f.write_bytes(b[:-1] + b'x')
            self.assertEqual(L.kiem(self.D), [f'thân {d} khác bản gốc (sha256)'])
            f.write_bytes(b)

    def test_bo_ma(self):
        for ma, tuoi in (('88', 'tre-em'), ('00', 'cao-tuoi'), ('119', 'trung-nien'), ('10', 'nguoi-tre')):
            shutil.rmtree(self.D); shutil.copytree(L.KHO, self.D); self.bo_ma(ma, tuoi)
            e = L.kiem(self.D)
            self.assertIn(f'thiếu mã mặt {ma} ở tuổi {tuoi}', e)
            self.assertEqual(sum('thiếu mã' in x for x in e), 1, e)

    def test_bo_tuoi_clip_tep(self):
        for f in (self.D / 'mat').glob('mat_rect_*.luau'):
            f.write_bytes('\n'.join(d for d in f.read_bytes().decode().split('\n') if not d.startswith('@tre-em ')).encode())
        self.assertIn('thiếu tuổi mặt tre-em', L.kiem(self.D))
        (self.D / 'mat/TuanFaceEmoticon.luau').unlink()
        self.assertIn('thiếu tệp mặt TuanFaceEmoticon.luau', L.kiem(self.D))
        f = next(f for f in (self.D / 'mat').glob('mat_clip_*.luau') if '\n03 ' in f.read_text(encoding='utf8'))
        f.write_bytes(re.sub(r'\n03 [^\n]*', '', f.read_bytes().decode()).encode())
        self.assertIn('thiếu clip mã mặt 03', L.kiem(self.D))

    def test_bat_buoc_va_bang_hong(self):
        b = self.D / 'bang.json'; d = json.loads(L.BANG.read_text(encoding='utf8'))
        self.assertTrue(all(m['bat_buoc'] is True for m in d['mon']))
        d['mon'][0]['bat_buoc'] = False; b.write_text(json.dumps(d), encoding='utf8')
        self.assertTrue(any('bat_buoc' in e for e in L.kiem(self.D, b)))
        b.write_text('{', encoding='utf8')
        self.assertIn('hỏng', L.kiem(self.D, b)[0])

    def kq(self):
        tep = L.tep_mat(); o, clip = L.lop_mat(tep)
        return {'than': {m['id'][5:]: copy.deepcopy(m['so_do']) for m in json.loads(L.BANG.read_text(encoding='utf8'))['mon'] if m['loai'] == 'THAN'},
                'module': {n[:-5]: L.bam(t) for n, t in tep.items()}, 'clip': sorted(clip),
                'ma': {t: sorted({re.match(r'\d+', k).group(0) for k in ks if k[0].isdigit()}) for t, ks in o.items()}}

    def test_place(self):
        self.assertEqual(L.kiem_place(self.kq()), [])
        for t in L.MC.doc()['nhom_tuoi']:
            self.assertEqual(len(self.kq()['ma'][t]), 105)
        k = self.kq(); del k['than']['hoc_sinh']; self.assertEqual(L.kiem_place(k), ['thiếu thân hoc_sinh'])
        k = self.kq(); k['than']['chuan'][0][1] += 0.1; self.assertIn('thân chuan', L.kiem_place(k)[0])
        k = self.kq(); k['than']['chuan'] = k['than']['tre_em']; self.assertTrue(any('thân chuan' in e for e in L.kiem_place(k)))
        k = self.kq(); k['than']['chuan'].pop(); self.assertIn('thân chuan', L.kiem_place(k)[0])
        k = self.kq(); k['ma']['tre-em'].remove('88'); self.assertEqual(L.kiem_place(k), ['thiếu mã mặt 88 ở tuổi tre-em'])
        k = self.kq(); k['module']['mat_rect_1'] = 1; self.assertIn('mat_rect_1', L.kiem_place(k)[0])
        self.assertTrue(L.kiem_place({'than': [], 'module': [], 'ma': [], 'clip': []}))  # Luau mã hoá bảng rỗng thành []
        self.assertIn('hỏng', L.kiem_place({})[0])

    def test_tap(self):
        P = pathlib.Path(self.t.name) / 'tap'; P.mkdir()
        self.assertIsNone(L.kiem_tap(P))                      # tập cũ: không hồi tố
        self.assertEqual(L.chep(P), [])
        self.assertIn('thiếu b5/kiem_loi_place.json', L.kiem_tap(P)[0])
        (P / 'b5').mkdir(); f = P / 'b5/kiem_loi_place.json'; f.write_text(json.dumps(self.kq()), encoding='utf8')
        self.assertEqual(L.kiem_tap(P), [])
        (P / 'kit_loi/than/nguoi_gia.rbxm').unlink()
        self.assertEqual(L.kiem_tap(P), ['thiếu thân nguoi_gia'])
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(L.ROOT / 'tools/kiem_kich_ban/kiem_b5.py'), '--phim', str(P), '--ra', self.t.name],
                           capture_output=True, text=True, encoding='utf8')
        self.assertIn('K10 lõi kit: thiếu thân nguoi_gia', r.stdout)
        self.assertEqual(r.returncode, 1)

    def test_tao_tap_chan(self):
        # chạy tao_tap trong bản sao dự án nhỏ: lõi thiếu 1 thân thì không tạo thư mục nào
        G = pathlib.Path(self.t.name) / 'du_an'
        for d in ('tools/tap_phim', 'tools/kho_kit', 'tools/mat_dong/tfe_chung', 'tools/mat_dong/AnimeFaceR6', 'tools/mat_dong/VillainFaceR6', 'kho_kit'):
            shutil.copytree(L.ROOT / d, G / d)
        (G / '.gitignore').write_text('/*\n', encoding='utf8')
        lenh = lambda: subprocess.run([sys.executable, '-I', '-X', 'utf8', str(G / 'tools/tap_phim/tao_tap.py'), 'tap_x', '--tien-to', 'X'],
                                      capture_output=True, text=True, encoding='utf8')
        f = G / 'kho_kit/loi/than/tre_em.rbxm'; b = f.read_bytes(); f.unlink()
        r = lenh()
        self.assertEqual(r.returncode, 1); self.assertIn('thiếu thân tre_em', r.stdout + r.stderr)
        self.assertFalse((G / 'tap_x').exists())
        f.write_bytes(b); r = lenh()
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        self.assertEqual(L.kiem(G / 'tap_x/kit_loi'), [])


if __name__ == '__main__':
    unittest.main()
