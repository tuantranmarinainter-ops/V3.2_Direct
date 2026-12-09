"""Phiếu đầu vào: chọn nhánh A/B, chế độ, trả lời hết mọi câu hỏi MỘT LẦN trước khi chạy, rồi niêm phong (H14, H15).

Lệnh:  python -I -X utf8 tools/tap_phim/phieu_dau_vao.py --phim <tập> <lệnh>
  tao                          phiếu trống b0/phieu_dau_vao.json (chế độ mặc định Bán tự động)
  dat khoa=giá_trị ...         điền; khoá lồng dùng dấu chấm (giong.tran_ky_tu=6000, b.chu=b0/dau_vao/loi.txt)
  kiem                         báo THIẾU / LỆCH / RỦI RO; ra b0/phieu_dau_vao.md cho người dùng đọc. Mã 1 nếu còn LỖI
  doi_che_do "<nhãn>" "<lời>"  phiếu đã niêm phong: đổi chế độ theo lời người dùng nguyên văn, ghi vào sổ lượt (04/12/2026)
  niem_phong                   chỉ khi 0 LỖI: khoá phiếu, ghi dấu nhánh b0/dau_nhanh.json, mở sổ lượt. Sau đó phiếu không sửa được.
Chế độ chỉ khoá khi `che_do_nguyen_van` đúng bằng MỘT nhãn "Tự động" | "Bán tự động" | "Thủ công" (không kể dấu, hoa thường, dấu câu
đuôi) và khớp `che_do`; mọi câu khác (phủ định, "ok", "chạy đủ", câu dài) bị từ chối: hỏi lại người dùng. Bỏ trống cả hai = Bán tự động.
"""
import argparse, json, os, pathlib, re, sys, uuid
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import may_dem as MD

TRONG = {
    'phien_ban': 1, 'nhanh': '', 'che_do': '', 'che_do_nguyen_van': '',
    'y_tuong': '', 'kich_ban_chu': '', 'may_chon_luat': False, 'do_dai': '', 'kieu_mo': '', 'toc_do_giong': '',
    'giong': {'nguon': '', 'file': '', 'duyet': False, 'tran_ky_tu': 0},
    'b': {'video_mau': '', 'giong': '', 'chu': '', 'da_xem_lech': False},
    'kit_thieu': 'dung_tam_ghi_no', 'trang_phuc': 'bo_dat_san',
    'dieu_kien': {'studio_khoi_do': ''},
}


def giay(s):
    """Ô ĐỘ DÀI → (ít nhất, nhiều nhất) giây; không hiểu hoặc ngoài 30–180 thì None. Trống = ĐẦY ĐỦ 150–170."""
    x = MD._bo_dau(str(s or '')).lower().strip()
    if x in ('', 'day du'): return 150, 170
    m = re.fullmatch(r'(?:thu\s+)?(?:(\d+):)?(\d+)\s*(?:s|giay)?', x)
    n = int(m[1] or 0) * 60 + int(m[2]) if m else 0
    return (round(n * .95), round(n * 1.05)) if 30 <= n <= 180 else None


NHAN = {'Tự động': 'tu_dong', 'Bán tự động': 'ban', 'Thủ công': 'thu_cong'}


def nhan_che_do(s):
    """Nhãn → mã chế độ; không đúng bằng một trong ba nhãn thì None."""
    g = lambda x: ' '.join(MD._bo_dau(x).split()).rstrip(' .!,;:…')
    return next((m for n, m in NHAN.items() if g(n) == g(s)), None)


def f_phieu(P):
    return P / 'b0' / 'phieu_dau_vao.json'


def doc(P):
    return json.loads(f_phieu(P).read_text(encoding='utf8'))


def ghi(P, ph):
    f = f_phieu(P); f.parent.mkdir(parents=True, exist_ok=True); t = f.with_suffix('.tam')
    t.write_text(json.dumps(ph, ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); os.replace(t, f)


def kiem(P, ph, env=os.environ):
    """[(mức LOI|CB, nhóm THIẾU|LỆCH|RỦI RO|LỜI YẾU, nội dung)]"""
    L = MD.luat(); r = []
    loi = lambda n, x: r.append(('LOI', n, x))
    cb = lambda n, x: r.append(('CB', n, x))
    cd = ph.get('che_do') or L['mac_dinh']; td = cd == 'tu_dong'
    nang = loi if td else cb   # Tự động không được hỏi giữa chừng nên thiếu là LỖI ngay trên phiếu
    co = lambda x: bool(x) and (P / x).is_file() if not os.path.isabs(str(x or '')) else pathlib.Path(x).is_file()
    if ph.get('nhanh') not in L['nhanh']: loi('THIẾU', 'nhanh: chọn A (kết nối và ý tưởng) hoặc B (nhập video và giọng)')
    if cd not in L['che_do']: loi('THIẾU', 'che_do: tu_dong | ban | thu_cong (bỏ trống = ban)')
    nv = str(ph.get('che_do_nguyen_van') or '')
    if (nv.strip() or cd != 'ban') and nhan_che_do(nv) != cd:
        loi('THIẾU', 'che_do_nguyen_van "%s": phải đúng bằng một nhãn %s và khớp che_do=%s; mọi câu khác thì hỏi lại người dùng (H14)' % (nv[:60], ' | '.join(NHAN), cd))
    if not (ph.get('dieu_kien') or {}).get('studio_khoi_do'):
        nang('THIẾU', 'dieu_kien.studio_khoi_do: chưa ghi kết quả thử khối đỏ (tên place + giờ)')
    if ph.get('trang_phuc', 'bo_dat_san') not in ('bo_dat_san', 'da_upload'): loi('THIẾU', 'trang_phuc: bo_dat_san | da_upload (tập không upload asset; thiếu áo thì người dùng upload trước niêm phong)')
    if td and ph.get('kit_thieu') != 'dung_tam_ghi_no': loi('THIẾU', 'kit_thieu: Tự động chỉ dùng đồ đã duyệt, thiếu thì dung_tam_ghi_no')
    if ph.get('nhanh') == 'A':
        ks = ph.get('kich_ban_chu')
        if ks and not co(ks): loi('THIẾU', 'kich_ban_chu: không thấy file ' + ks)
        if not (ph.get('y_tuong') or ks or ph.get('may_chon_luat')):
            (cb if cd == 'ban' else loi)('THIẾU', 'y_tuong hoặc kich_ban_chu trống: điền, hoặc may_chon_luat=true để máy chọn 1 trong 10 luật (Bán tự động thì hỏi ở trạm A)')
        for k in ['do_dai', 'kieu_mo', 'toc_do_giong']:
            if not ph.get(k) and not (ks and k == 'kieu_mo'): nang('THIẾU', k + ': trống')
        if giay(ph.get('do_dai')) is None: loi('THIẾU', 'do_dai "%s": ghi ĐẦY ĐỦ, THỬ 30 giây, hoặc số giây 30–180 (ví dụ 90)' % ph.get('do_dai'))
        g = ph.get('giong') or {}
        if g.get('nguon') == 'mp3':
            if not co(g.get('file')): loi('THIẾU', 'giong.file: không thấy file giọng')
        elif g.get('nguon') == 'elevenlabs':
            if not env.get('ELEVENLABS_API_KEY'): loi('RỦI RO', 'chưa đặt khoá ELEVENLABS_API_KEY trong biến môi trường: K4 sẽ không có giọng')
            if not g.get('duyet') or int(g.get('tran_ky_tu') or 0) <= 0: loi('RỦI RO', 'giong.duyet / giong.tran_ky_tu: người dùng chưa duyệt trần ký tự trả phí')
        elif g.get('nguon') == 'vieneu':   # giọng VieNeu chạy máy nhà, sinh SAU khoá lời nên không đòi file trước niêm phong
            if not pathlib.Path(env.get('VIENEU_PY') or 'khong_dat_VIENEU_PY').is_file(): loi('RỦI RO', 'giong.nguon=vieneu: không thấy python VieNeu (S:/vieneu/venv hoặc biến VIENEU_PY)')
        else: loi('THIẾU', 'giong.nguon: elevenlabs | mp3 | vieneu')
    if ph.get('nhanh') == 'B':
        import nhap_nhanh_b as NB
        for m, n, x in NB.kiem_cho_phieu(P, ph): r.append((m, n, x))
    return r


def viet_md(P, ph, r):
    L = MD.luat(); cd = ph.get('che_do') or L['mac_dinh']; C = L['che_do'].get(cd, {})
    d = ['# Phiếu đầu vào · %s' % P.name, '',
         '- Nhánh: **%s** · Chế độ: **%s**' % (' · '.join([ph.get('nhanh') or '?', L['nhanh'].get(ph.get('nhanh'), 'chưa chọn')]), C.get('ten', cd)),
         '- Sẽ hỏi bạn ở: ' + (' → '.join('[' + ', '.join(ph.get('nhanh', '?') if x == '0' else x for x in ds) + ']' for ds in C.get('dot', []))) + ' (K18 chỉ khi bạn nêu lỗi)',
         '- Trần: %(luot_moi_loi)d lượt mỗi lỗi · quay lui %(quay_lui_tap)d cả tập · %(luot_sua_tap)d lượt sửa cả tập · %(gio_lam)s giờ làm' % L['tran'], '',
         '| Mức | Nhóm | Nội dung |', '|---|---|---|']
    d += ['| %s | %s | %s |' % ('LỖI' if m == 'LOI' else 'Cảnh báo', n, x.replace('|', '/')) for m, n, x in sorted(r, key=lambda z: z[0] != 'LOI')] or ['| — | — | không thiếu, không lệch |']
    (P / 'b0').mkdir(parents=True, exist_ok=True)
    (P / 'b0/phieu_dau_vao.md').write_text('\n'.join(d) + '\n', encoding='utf8', newline='\n')


def niem_phong(P, env=os.environ, dong_ho=None):
    ph = doc(P)
    if ph.get('niem_phong'): raise MD.TuChoi('phiếu đã niêm phong lúc chạy: không niêm phong lại, không mở sổ mới')
    if not ph.get('che_do'): ph['che_do'] = MD.luat()['mac_dinh']
    r = kiem(P, ph, env); viet_md(P, ph, r)
    n = [x for x in r if x[0] == 'LOI']
    if n: raise MD.TuChoi('phiếu còn %d LỖI, chưa chạy: %s' % (len(n), ' ; '.join(x[2] for x in n[:4])))
    cu, m = MD._guong_cua(P), MD.nhan_ra(P, ph)
    if m and not cu:
        cu = MD.kho_guong(P) / (m['id'] + '.jsonl')
        if not cu.exists(): raise MD.SoHong('tập này đã từng chạy (mốc %s, %d dòng sổ): không mở sổ mới. Cùng đầu vào, cùng thư mục hoặc cùng tên là cùng một tập' % (m['id'], m['n']))
    if cu:   # đứt giữa lúc niêm phong (sổ đã mở, phiếu chưa kịp khoá): nối lại đúng sổ đó, không mở sổ mới
        e0 = MD.So._doc1(cu)[0][0]
        if e0['bam_phieu'] != MD.bam_phieu(ph): raise MD.SoHong('tập đã có sổ với phiếu khác: không mở sổ mới; làm lại thì tạo tập mới')
        ev = MD.So._doc1(cu)[0]
        if not MD.doc_moc(P, e0['id']):
            if len(ev) > 1: raise MD.SoHong('mất mốc sổ của tập đã chạy %d dòng' % len(ev))
            MD.ghi_moc(P, dict(n=0, bam=e0['bam'], id0=e0['id']), MD.van_tay(P, ph))
        if m and (m['id'] != e0['id'] or len(ev) < m['n'] or ev[m['n'] - 1]['bam'] != m['bam']): raise MD.SoHong('sổ bị chép lùi hoặc thuộc tập khác: mốc %s đã tới dòng %d' % (m['id'], m['n']))
        ph['niem_phong'] = {'id': e0['id']}
    else:
        ph['niem_phong'] = {'id': uuid.uuid4().hex[:12]}
        MD.mo_tap(P, ph, *([dong_ho] if dong_ho else []))
    (P / 'b0/dau_nhanh.json').write_text(json.dumps({'nhanh': ph['nhanh'], 'che_do': ph['che_do'], 'phieu': ph['niem_phong']['id']}, ensure_ascii=False), encoding='utf8')
    ghi(P, ph)
    return ph


def doi_che_do(P, nhan, loi_nd, dong_ho=None):
    """Đổi chế độ của phiếu ĐÃ niêm phong (người dùng chốt 04/12/2026). Cần nhãn đúng một trong NHAN và lời người dùng
    nguyên văn. Ghi sự kiện doi_che_do vào sổ lượt (cũ, mới, nguyên văn, lời, băm phiếu mới) rồi mới ghi phiếu: sổ vẫn bắt
    mọi sửa tay khác (nhánh, trần, nội dung)."""
    ph = doc(P)
    if not ph.get('niem_phong'): raise MD.TuChoi('phiếu chưa niêm phong: dùng lệnh dat')
    moi = nhan_che_do(nhan)
    if not moi: raise MD.TuChoi('nhãn "%s" không phải đúng một trong %s' % (nhan, ' | '.join(NHAN)))
    so = MD.So(P, *([dong_ho] if dong_ho else []))
    cu = so.tt.che_do
    ph2 = dict(ph, che_do=moi, che_do_nguyen_van=nhan)
    so.ghi('doi_che_do', cu=cu, moi=moi, nguyen_van=nhan, loi_nguoi_dung=loi_nd, bam_phieu=MD.bam_phieu(ph2))
    ghi(P, ph2)
    (P / 'b0/dau_nhanh.json').write_text(json.dumps({'nhanh': ph2['nhanh'], 'che_do': moi, 'phieu': ph2['niem_phong']['id']}, ensure_ascii=False), encoding='utf8')
    return cu, moi


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--phim', required=True); ap.add_argument('lenh', choices=['tao', 'dat', 'kiem', 'niem_phong', 'doi_che_do']); ap.add_argument('gia_tri', nargs='*')
    a = ap.parse_args(); P = MD.goc_tap(a.phim)
    if not P.is_dir(): sys.exit('[phieu] không có thư mục tập: %s (tạo bằng tools/tap_phim/tao_tap.py)' % a.phim)
    if a.lenh == 'tao':
        if f_phieu(P).exists(): print('[phieu] đã có, không ghi đè'); return 0
        if MD._guong_cua(P) or MD.nhan_ra(P): print('[phieu] TỪ CHỐI: tập này đã từng có sổ lượt'); return 5
        ghi(P, TRONG); print('[phieu] tạo', f_phieu(P)); return 0
    if not f_phieu(P).exists(): sys.exit('[phieu] chưa có phiếu: chạy lệnh tao')
    ph = doc(P)
    if a.lenh == 'dat':
        if ph.get('niem_phong'): print('[phieu] TỪ CHỐI: phiếu đã niêm phong'); return 5
        for x in a.gia_tri:
            k, _, v = x.partition('='); d = ph; *cha, la = k.split('.')
            for c in cha: d = d[c]
            if la not in d: sys.exit('[phieu] khoá lạ: ' + k)
            cu = d[la]
            d[la] = v.lower() in ('true', '1', 'co', 'có') if isinstance(cu, bool) else int(v) if isinstance(cu, int) else v
        ghi(P, ph)
    if a.lenh == 'doi_che_do':
        if len(a.gia_tri) != 2: sys.exit('[phieu] dùng: doi_che_do "<Tự động|Bán tự động|Thủ công>" "<lời người dùng nguyên văn>"')
        try: cu, moi = doi_che_do(P, *a.gia_tri)
        except (MD.TuChoi, MD.SoHong) as e: print('[phieu] TỪ CHỐI:', e); return 5
        print('[phieu] đổi chế độ %s → %s (ghi vào sổ lượt kèm lời người dùng)' % (cu, moi)); return 0
    if a.lenh == 'niem_phong':
        try: ph = niem_phong(P)
        except (MD.TuChoi, MD.SoHong) as e: print('[phieu] TỪ CHỐI:', e); return 5
        print('[phieu] đã niêm phong %s · nhánh %s · %s. Việc kế: dieu_phoi.py --phim %s tiep' % (ph['niem_phong']['id'], ph['nhanh'], ph['che_do'], a.phim)); return 0
    r = kiem(P, ph); viet_md(P, ph, r)
    for m, n, x in r: print(m, n, '·', x)
    n = sum(m == 'LOI' for m, _, _ in r)
    print('[phieu] %d LỖI, %d cảnh báo → b0/phieu_dau_vao.md' % (n, len(r) - n)); return 1 if n else 0


if __name__ == '__main__':
    sys.exit(main())
