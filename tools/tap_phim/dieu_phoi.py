"""Điều phối tập: nói việc kế tiếp, ghi kết quả, hỏi đúng trạm, hạ bậc, ghi nợ; đứt giữa chừng chạy lại là tiếp đúng chỗ.

Không có trạng thái riêng: mọi quyết định suy ra từ sổ của may_dem.py (H5, H14, H15), nên chạy lại lệnh `tiep` luôn an toàn.
Lệnh:  python -I -X utf8 tools/tap_phim/dieu_phoi.py --phim <tập> <lệnh>
  tiep                                  việc kế: LÀM / SỬA / HỎI / KẾT (lượt đang dở thì trả lại đúng lượt đó)
  bao --luot L7 [--loi "S12:che mặt:3[:K9]"]... [--ban <file>]...   kết quả lượt: lỗi còn lại (vật:lỗi:nặng 1–3[:khâu nên quay về])
                                        và file của bản này; máy tự chạy cổng của khâu, tự chép bản, tự giữ bản tốt nhất
  dap --chon nhan|sua --loi-nguoi-dung "<nguyên văn>" [--khau K5]
  chet --loai mat_studio|thieu_giong|quay_den      lỗi chết: thử lại 2 lần, lần 3 dừng và báo
  noi-lai --loi-nguoi-dung "<nguyên văn>"           người dùng đã sửa xong lỗi chết
  han-muc --vao 1|0                     bắt đầu / hết chờ hạn mức (giờ chờ không tính vào giờ làm)
  xem                                   chỉ đọc
  no                                    sinh lại bảng nợ nặng → nhẹ + lưới shot yếu
Thoát 0 còn việc hoặc xong, 2 tập cũ (không có phiếu), 3 đang chờ người dùng, 4 sổ hỏng, 5 bị từ chối.
"""
import argparse, json, os, pathlib, re, shutil, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import duong_dan as DD
import may_dem as MD
import so_cong as SC

GOC = MD.GOC


def chay_cong(P, khau, L):
    """Máy chạy cổng của khâu; trả lỗi [(vat, loi, nang, chi)]. Không tin lời báo 'ĐẠT'."""
    ra = []; truoc = SC.bam(P, khau)
    for f in L['ban_giao'].get(khau, []):
        if not (P / f).exists() or (P / f).is_file() and not (P / f).stat().st_size:
            ra.append({'vat': '-', 'loi': 'thieu_ban_giao_' + f, 'nang': 3, 'chi': 'thiếu hoặc rỗng: ' + f})
    phim = str(P.relative_to(GOC)) if GOC in P.parents else str(P)
    for c in L['cong_may'].get(khau, []):
        r = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(GOC / c), '--phim', phim], capture_output=True, text=True,
                           encoding='utf8', errors='replace', cwd=str(GOC), timeout=1800, env=dict(os.environ, V4_KHAU=khau))
        if r.returncode:
            d = [x for x in (r.stdout + r.stderr).strip().splitlines() if x.strip()]
            ra.append({'vat': '-', 'loi': 'cong_' + pathlib.Path(c).stem, 'nang': 3, 'chi': ' | '.join(d[-3:])[:300]})
    SC.ghi(P, khau, not ra, truoc)   # E8: xanh chỉ đúng với đúng bộ file này
    return ra


def _cap_ngung(so):
    s = so.tt
    if not s.ngung and not s.ket and s.t_lam >= s.t['gio_lam'] * 3600:
        so.ghi('ngung')


def _viec(so):
    s = so.tt; lu = s.luot[s.mo]
    v = {'viec': 'LAM' if lu['loai'] == 'lam' else 'SUA', 'khau': s.khau, 'luot': s.mo, 'nhanh': s.nhanh, 'noi_lai_lan': s.noi[s.mo],
         'lan_lam': s.lam[s.khau], 'muc': lu.get('muc', []), 'ghi_chu': s.ghi_chu}
    if s.ngung: v['ngung_mai'] = 'đã chạm trần %s giờ làm: làm một lượt, không mài' % s.t['gio_lam']
    elif s.het_sua_tap(): v['ngung_mai'] = 'đã chạm trần %d lượt sửa cả tập: mỗi khâu còn lại làm một lượt, không mài' % s.t['luot_sua_tap']
    if s.tot and s.tot['ban']: v['ban_tot'] = {'luot': s.tot['id'], 'diem_no': s.tot['diem'], 'file': s.tot['ban']}
    return v


def _hoi(so):
    c = so.tt.cho; v = {'viec': 'HOI', 'ma': c['ma'], 'loai': c['loai'], 'khau': so.tt.khau}
    if c['loai'] == 'vat_goc':
        v.update(noi=c['noi'], loi=c.get('loi', []), tra_loi='sua = đã bổ sung, làm lại khâu · nhan = người dùng tự quyết đi tiếp dù thiếu, máy mới ghi nợ')
    elif c['loai'] == 'chet': v['noi'] = 'LỖI CHẾT %s: đã thử %d lần; mốc đã lưu trong sổ' % (c['noi'], so.tt.t['chet_thu_lai'])
    else: v.update(noi=c.get('noi', ''), gom=c.get('gom', []), no_moi=c.get('no_moi', []))
    return v


def _tra_ban(so):
    """Bản chốt của khâu = bản TỐT NHẤT; bản mới nhất kém hơn thì chép bản tốt về."""
    s = so.tt; t = s.tot
    if not t or t['id'] == s.cuoi: return
    for b in t['ban']:
        a = so.P / 'ban_tot' / t['id'] / b
        if a.exists():
            (so.P / b).parent.mkdir(parents=True, exist_ok=True); shutil.copy2(a, so.P / b)


def _ghi_no(so):
    s = so.tt; goc = s.vat_goc()
    if goc:   # thiếu vật gốc: không chế độ nào được ghi nợ rồi đi tiếp
        return so.ghi('hoi', ma='vat_goc:' + s.khau, loai='vat_goc', loi=[x.get('chi') or x['loi'] for x in goc],
                      noi='DỪNG ở %s, đã hết lượt mà còn thiếu: %s' % (s.khau, '; '.join(x.get('chi') or x['loi'] for x in goc)))
    ds = s.tot['loi'] if s.tot else [{'vat': '-', 'loi': 'het_luot_lam', 'nang': 3}]
    ds = [x for x in ds] or s.loi or [{'vat': '-', 'loi': 'het_luot_lam', 'nang': 3}]
    so.ghi('no', no=[{'khau': s.khau, 'vat': x['vat'], 'loi': x['loi'], 'nang': x['nang'], 'chi': x.get('chi', ''),
                      'thu': s.thu[(s.khau, x['vat'])] or ['làm khâu'], 'ban': (s.tot or {}).get('id', '')} for x in ds])


def tiep(so):
    """Việc kế tiếp. Vòng trong hữu hạn: mỗi vòng ghi một sự kiện có trần ở cửa ghi."""
    while True:
        s = so.tt
        if s.ket: return {'viec': 'KET', 'ly_do': s.ket, 'no': len(s.no)}
        if s.cho: return _hoi(so)
        if s.dang_han: return {'viec': 'CHO_HAN_MUC', 'khau': s.khau}
        _cap_ngung(so); s = so.tt; k = s.khau
        if s.mo:
            if s.noi[s.mo] < s.t['noi_moi_luot']:
                so.ghi('noi', id=s.mo); return _viec(so)
            so.ghi('bao', id=s.mo, dut=1, ban=[], loi=(s.loi if s.luot[s.mo]['loai'] != 'lam' else
                   [{'vat': '-', 'loi': 'luot_dut', 'nang': 3, 'chi': 'lượt đứt quá %d lần' % s.t['noi_moi_luot']}]))
        elif s.het == 'cho_hoi':
            if s.cuoi_phim(): bang_no(so)
            gom = [x for x in s.dot(k) if x in s.xong] or [k]
            moi = ['[%s] %s: %s (nặng %d, đã thử %s)' % (x['khau'], x['vat'], x.get('chi') or x['loi'], x['nang'], ', '.join(x['thu'])) for x in s.no if (x['khau'], x['vat'], x['loi']) not in s.no_bao]
            so.ghi('hoi', ma='duyet:' + k, loai='duyet', gom=gom, no_moi=moi,
                   noi='Duyệt %s; %d nợ mới từ trạm trước (đã hạ bậc, giữ bản tốt nhất), tổng %d nợ%s' % (', '.join(gom), len(moi), len(s.no), '; file shot đổi ngoài lượt: ' + ', '.join(s.ngoai) if s.ngoai else ''))
        elif s.het == 'no':
            _tra_ban(so); so.ghi('xong', cach='no')
        elif not s.lam_roi:
            if s.lam[k] >= s.t['lam_moi_khau']: _ghi_no(so)
            else:
                so.ghi('mo_luot', id='L%d' % (s.so_luot_mo + 1), loai='lam'); return _viec(so)
        elif not s.loi:
            so.ghi('xong', cach='dat')
        else:
            ve = next((x['ve'] for x in s.loi if x.get('ve') and (k, x['ve']) in s.vong() and not s.ngung and not s.het_sua_tap()
                       and s.quay[(k, x['ve'])] < s.t['quay_lui_moi_duong'] and sum(s.quay.values()) < s.t['quay_lui_tap']), None)
            if ve:
                so.ghi('quay_lui', tu=k, ve=ve, ghi_chu='; '.join('%s: %s' % (x['vat'], x.get('chi') or x['loi']) for x in s.loi if x.get('ve') == ve)); continue
            muc = []
            for v, xs in s.theo_vat().items():
                ls = sorted({x['loi'] for x in xs}); b = s.bac_ke(v, ls)
                if b: muc.append({'vat': v, 'loi': ls, 'bac': b})
            if muc:
                so.ghi('mo_luot', id='L%d' % (s.so_luot_mo + 1), loai='sua', muc=muc); return _viec(so)
            _ghi_no(so)


def tiep_gan(so, phut=10):
    """H21: hỏi lại `tiep` khi lượt vừa mở/vừa nối dưới `phut` phút thì chỉ đọc lại việc, không trừ lượt nối (đứt thật thì lâu hơn)."""
    s = so.tt
    return _viec(so) if s.mo and not s.cho and not s.ket and not s.dang_han and time.time() - s.t_cuoi < phut * 60 else tiep(so)


def bao(so, luot, loi, ban=(), cong=chay_cong):
    s = so.tt
    if s.mo != luot: raise MD.TuChoi('lượt %s không đang mở (đang mở: %s)' % (luot, s.mo))
    ds, thay = [], set()
    for x in list(loi) + (cong(so.P, s.khau, s.L) if cong else []) + (so.loi_ngoai() if hasattr(so, 'loi_ngoai') else []):
        y = {'vat': MD.chuan(x.get('vat', '-')), 'loi': MD.chuan(x['loi']), 'nang': int(x.get('nang', 2))}
        if x.get('ve'): y['ve'] = x['ve']
        if x.get('chi'): y['chi'] = x['chi']
        if (y['vat'], y['loi']) not in thay: thay.add((y['vat'], y['loi'])); ds.append(y)
    ten = []
    for b in ban:
        p = pathlib.Path(b); p = p if p.is_absolute() else so.P / p
        if not p.is_file() or so.P not in p.resolve().parents: raise MD.TuChoi('--ban phải là file trong thư mục tập: %s' % b)
        r = p.resolve().relative_to(so.P).as_posix(); d = so.P / 'ban_tot' / luot / r
        d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(p, d); ten.append(r)
    return so.ghi('bao', id=luot, loi=ds, ban=ten)


def _phieu_ho_so(so):
    """Mục người dùng đã gửi 'Sửa' trên Hồ sơ tập mà dữ liệu chưa đổi thì chưa được nhận trạm. Không thêm cổng nào khác."""
    sys.path.insert(0, str(GOC / 'tools/ho_so_tap/v4')); import cong_ho_so as CH
    a = so.tt.L['khau']; k = a[:a.index(so.tt.khau) + 1]; sua, het = CH.phieu(so.P, None if so.tt.cuoi_phim() else {t for x in k for t in so.tt.L['ho_so']['the'].get(x, [])})
    if het: print('[dieu_phoi] %d phiếu cũ hết hiệu lực (dữ liệu đã đổi): %s' % (len(het), ', '.join(het[:8])))
    if sua: raise MD.TuChoi('Hồ sơ tập còn %d mục người dùng bấm Sửa mà dữ liệu chưa đổi: %s' % (len(sua), ', '.join(sua[:8])))


def dap(so, chon, loi, khau=None):
    s = so.tt
    if s.cho and s.cho['loai'] == 'duyet' and chon == 'sua' and not khau:
        khau = s.L['khi_neu_loi'] if s.cuoi_phim() else s.khau
    if s.cho and s.cho['loai'] == 'duyet' and chon == 'nhan' and s.L.get('ho_so'): _phieu_ho_so(so)
    return so.ghi('dap', chon=chon, loi=loi, khau=khau)


def chet(so, loai):
    s = so.tt; het = s.chet[(s.khau, loai)] >= s.t['chet_thu_lai']
    if het and s.chet_bao >= s.t['chet_bao_tap']: return so.ghi('ket', ly_do='chet_het_lan')
    return so.ghi('chet', loai=loai, dung=1 if het else 0)


def bang_no(so):
    """Gói cuối: logs/bang_no.md (nặng → nhẹ: shot, giây, lỗi, đã thử gì), lưới shot yếu, dòng SỔ NỢ trong trang_thai.md."""
    P, no = so.P, sorted(so.tt.no, key=lambda x: (-x['nang'], x['khau'], x['vat']))
    gio = {}
    try:
        for x in json.loads(DD.tim(P, 'cat_shot')[1][0].read_text(encoding='utf8')):
            gio[MD.chuan(x['id'])] = (float(x['t0']), float(x['t1']))
    except Exception: pass
    nang = {3: 'NẶNG', 2: 'VỪA', 1: 'NHẸ'}
    md = ['# Bảng nợ · %s' % P.name, '', '%d nợ · %d lượt đã mở · quay lui %d · giờ làm %.2f' % (
        len(no), so.tt.so_luot_mo, sum(so.tt.quay.values()), so.tt.t_lam / 3600), '',
        '| Mức | Khâu | Shot/vật | Giây | Lỗi | Đã thử | Bản giữ |', '|---|---|---|---|---|---|---|']
    for x in no:
        g = gio.get(x['vat'])
        md.append('| %s | %s | %s | %s | %s | %s | %s |' % (nang[x['nang']], x['khau'], x['vat'].upper(), '%.2f–%.2f' % g if g else '—',
                  (x.get('chi') or x['loi']).replace('|', '/'), ', '.join(x['thu']), x['ban']))
    (P / 'logs').mkdir(parents=True, exist_ok=True)
    (P / 'logs/bang_no.md').write_text('\n'.join(md) + '\n', encoding='utf8', newline='\n')
    yeu = [(x, gio[x['vat']]) for x in no if x['vat'] in gio][:12]
    video = (DD.tim(P, 'phim_final')[1] or [P / 'b9' / 'chua_co.mp4'])[0]
    if yeu and video.exists():
        o = []
        for i, (x, g) in enumerate(yeu):
            f = P / 'logs' / ('_yeu_%d.png' % i)
            subprocess.run(['ffmpeg', '-y', '-v', 'error', '-ss', '%.2f' % ((g[0] + g[1]) / 2), '-i', str(video), '-frames:v', '1', '-vf', 'scale=200:356', str(f)])
            if f.exists(): o.append((f, '%s %s' % (x['vat'].upper(), nang[x['nang']])))
        if o:
            from PIL import Image, ImageDraw
            w, c = Image.new('RGB', (4 * 206, ((len(o) + 3) // 4) * 380), '#222'), 4
            for i, (f, t) in enumerate(o):
                with Image.open(f) as im: w.paste(im.resize((200, 356)), ((i % c) * 206, (i // c) * 380 + 22))
                ImageDraw.Draw(w).text(((i % c) * 206 + 4, (i // c) * 380 + 4), t, fill='#fff'); f.unlink()
            w.save(P / 'logs/luoi_shot_yeu.jpg', quality=88)
    tt = P / 'trang_thai.md'
    if tt.exists() and '## SỔ NỢ' in tt.read_text(encoding='utf8'):
        d = tt.read_text(encoding='utf8').split('\n'); i = d.index(next(x for x in d if x.startswith('## SỔ NỢ')))
        j = next((n for n in range(i + 1, len(d)) if d[n].startswith('|---')), None)
        if j is not None:
            co = '\n'.join(d)
            moi = ['| MD-%s-%s-%s | %s | %s | %s | hết lượt (H5): %s | K18 | mo |' % (x['khau'], x['vat'], x['loi'][:24], x['khau'], x['vat'].upper(),
                   (x.get('chi') or x['loi']).replace('|', '/'), ', '.join(x['thu'])) for x in no]
            d[j + 1:j + 1] = [m for m in moi if m.split('|')[1] not in co]
            tt.write_text('\n'.join(d), encoding='utf8', newline='\n')
    return P / 'logs/bang_no.md'


def main():
    ap = argparse.ArgumentParser(description='Điều phối tập', formatter_class=argparse.RawDescriptionHelpFormatter, epilog=__doc__)
    ap.add_argument('--phim', required=True)
    ap.add_argument('lenh', choices=['tiep', 'bao', 'dap', 'chet', 'noi-lai', 'han-muc', 'xem', 'no'])
    ap.add_argument('--luot'); ap.add_argument('--loi', action='append', default=[]); ap.add_argument('--ban', action='append', default=[])
    ap.add_argument('--chon', choices=['nhan', 'sua']); ap.add_argument('--loi-nguoi-dung', default=''); ap.add_argument('--khau')
    ap.add_argument('--loai'); ap.add_argument('--vao', type=int, choices=[0, 1])
    a = ap.parse_args()
    try:
        so = MD.So(a.phim)
        if a.lenh == 'bao':
            ds = []
            for x in a.loi:
                p = [y.strip() for y in x.split(':')]
                if len(p) < 2: ap.error('--loi phải là "vật:lỗi:nặng[:khâu quay về]"')
                ds.append({'vat': p[0], 'loi': p[1], 'chi': p[1], 'nang': int(p[2]) if len(p) > 2 and p[2] else 2, 've': p[3] if len(p) > 3 else None})
            e = bao(so, a.luot, ds, a.ban); print('[dieu_phoi] đã ghi %s: %d lỗi còn lại' % (a.luot, len(e['loi'])))
            for x in e['loi']: print('  -', x['vat'], x['loi'], x['nang'], x.get('chi', ''))
        elif a.lenh == 'dap': dap(so, a.chon, a.loi_nguoi_dung, a.khau)
        elif a.lenh == 'chet':
            e = chet(so, a.loai); print('[dieu_phoi] lỗi chết %s: %s' % (a.loai, 'DỪNG, báo người dùng' if so.tt.cho or so.tt.ket else 'lưu mốc (luu_moc.py), thử lại lần %d/%d' % (so.tt.chet[(so.tt.khau, a.loai)], so.tt.t['chet_thu_lai'])))
        elif a.lenh == 'noi-lai': so.ghi('noi_lai', loi=a.loi_nguoi_dung)
        elif a.lenh == 'han-muc': so.ghi('han_muc', vao=a.vao)
        elif a.lenh == 'no': print(bang_no(so))
        if a.lenh == 'tiep':
            v = tiep_gan(so); print(json.dumps(v, ensure_ascii=False, indent=1))
        s = so.tt
        print('[dieu_phoi] %s · %s/%s · khâu %s · xong %d/%d · lượt %d%s%s' % (so.P.name, s.nhanh, s.che_do, s.khau, len(s.xong), len(s.L['khau']), s.so_luot_mo,
              ' · CHỜ ' + s.cho['ma'] if s.cho else '', ' · KẾT ' + s.ket if s.ket else ''))
        return 3 if s.cho else 0
    except MD.TapCu as e:
        print('[dieu_phoi]', e, '→ tập cũ, chạy như trước'); return 2
    except MD.SoHong as e:
        print('[dieu_phoi] SỔ HỎNG:', e); return 4
    except MD.TuChoi as e:
        print('[dieu_phoi] TỪ CHỐI:', e); return 5


if __name__ == '__main__':
    sys.exit(main())
