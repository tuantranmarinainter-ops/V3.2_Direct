"""Cổng trước quay (E4, gồm E6 và E8): mọi số đo rẻ phải xanh TRƯỚC khi bật máy quay. Vẫn soát ảnh sau quay.

Lệnh:  python -I -X utf8 tools/tap_phim/kiem_truoc_quay.py --phim <tập>      (quay_doc.py bat, quay_obs.py start có --phim tự gọi)
Kiểm: 1) kiem_dien b6 và b7; 2) b7/do_truoc_quay.json đo 24 khung/giây lúc Play bằng tools/tap_phim/do_truoc_quay.luau:
tay không xuyên người khác, hông không sụp, khớp hông không hở, mặt đúng dope sheet từng khung, số đo mới hơn mã đang chạy;
3) lỗi bị chê đã nghiệm thu độc lập; 4) cổng khâu trước còn xanh với file hiện tại (đổi thì tự chạy lại cổng đó).
Ngưỡng khoá trong file này. Cố ý thì khai trong b6/dope_sheet.json, ở vai: "hong_thap_co_y": "lý do" · "cham_co_y": ["tên vai kia"].
Ba kết quả: ĐẠT (thoát 0) · LỖI CÓ TÊN (thoát 1; đỏ với 3 bộ số đo khác nhau theo H5 thì được quay bản ghi nợ, cổng K16 vẫn đỏ) ·
THIẾU ĐẦU VÀO (thoát 2: thiếu số đo, dope, layout, giọng, place, hoặc mã trong place khác mã trên đĩa): không bao giờ được quay.
Được quay thì ghi phép vào logs/truoc_quay.json kèm dấu băm b6, b7; K17 từ chối video không có phép khớp, dù quay bằng nút nào.
"""
import argparse, hashlib, json, os, pathlib, subprocess, sys, time
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nghiem_thu as NT, so_cong as SC
GOC = pathlib.Path(__file__).resolve().parents[2]
FPS, XUYEN, HONG, HO = 24, .05, 1.7, .3      # khung/giây, stud tay xuyên người, stud hông thấp nhất, stud hở khớp hông
DO = 'b7/do_truoc_quay.json'
j = lambda p: json.loads(p.read_text(encoding='utf8'))
ma = lambda m: str(m).split('+')[0].split('·')[0].split('_')[0].strip()


def so_do(P):
    f = P / DO
    if not f.exists(): return ['thiếu %s (đo bằng tools/tap_phim/do_truoc_quay.luau lúc Play)' % DO]
    r = []
    moi = max((x for m in ('b6/dope_sheet.json', 'b6/layout.json', 'b7/*.luau') for x in P.glob(m)), key=lambda x: x.stat().st_mtime, default=None)
    if moi and f.stat().st_mtime < moi.stat().st_mtime: r.append('%s cũ hơn %s: đo lại' % (DO, moi.name))
    d, dope = j(f), j(P / 'b6/dope_sheet.json')
    if d.get('nguon') != 'play_client': r.append('nguon phải là play_client')
    theo = {}
    for m in d['mau']: theo.setdefault(str(m['shot']), []).append(m)
    for s in dope:
        M = theo.get(str(s['shot']), []); n = round((s['end'] - s['start']) * FPS); n = max(n - 1, 1)
        if len({m['k'] for m in M}) < n: r.append('shot %s: %d/%d khung đo' % (s['shot'], len({m['k'] for m in M}), n))
        thay = {}
        def ghi(loi, t, gt):
            if loi not in thay or abs(gt) > abs(thay[loi][1]): thay[loi] = (t, gt)
        for ten, v in s['vai'].items():
            co = 0
            for m in M:
                o = m['vai'].get(ten)
                if not o or not o.get('hien'): continue
                co += 1; t = m['t']
                if o['hong'] < HONG and not v.get('hong_thap_co_y') and not v.get('tren_xe'): ghi('%s hông sụp < %.1f stud' % (ten, HONG), t, HONG - o['hong'])
                if o['ho'] > HO: ghi('%s hở khớp hông > %.1f stud' % (ten, HO), t, o['ho'])
                nh = v['nhip']; tr = t - s['start']; i = max((i for i, x in enumerate(nh) if x['t'] <= tr + 1e-6), default=0)
                gan = any(abs(tr - x['t']) < 1.5 / FPS for x in nh[1:])
                if not gan and ma(o['mat']) != ma(nh[i]['mat']): ghi('%s mặt %s, dope %s' % (ten, o['mat'], nh[i]['mat']), t, 1)
            if not co: r.append('shot %s: %s không có khung nào đang hiện' % (s['shot'], ten))
        for m in M:
            for u, b, w, c, sau in m.get('va', []):
                if sau > XUYEN and w not in ((s['vai'].get(u) or {}).get('cham_co_y') or []): ghi('%s %s xuyên %s %s' % (u, b, w, c), m['t'], sau)
        r += ['shot %s · %.2f s · %s' % (s['shot'], t, x) for x, (t, _) in thay.items()]
    return r


def dien(P):
    r = []
    for b in ('b6', 'b7'):
        k = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(GOC / 'tools/kiem_kich_ban/kiem_dien.py'), '--phim', str(P), '--buoc', b],
                           capture_output=True, text=True, encoding='utf8', errors='replace', timeout=600)
        if k.returncode: r.append('kiem_dien %s: %s' % (b, ' '.join((k.stdout + k.stderr).split())[:220]))
    return r


def ma_place(P):
    """Mã trong place đã lưu phải giống mã trên đĩa: sửa trong Studio mà quên chép ra thì bị bắt."""
    import duong_dan as DD
    ds = [f for m in ('b7/*Show*.luau', 'b7/*Camera*.luau') for f in sorted(P.glob(m)) if '.truoc_' not in f.name]
    pl = DD.place(P)
    if not ds: return ['thiếu b7/*Show*.luau, b7/*Camera*.luau']
    if not pl: return ['thiếu place đã lưu']
    k = subprocess.run(['node', str(GOC / 'tools/tap_phim/doc_ma.mjs'), str(pl)], capture_output=True, text=True, encoding='utf8', errors='replace', timeout=300)
    if k.returncode: return ['không đọc được mã trong %s' % pl.name]
    g = lambda s: '\n'.join(x.rstrip() for x in s.replace('\r', '').strip().split('\n'))
    co = {g(x['ma']) for x in json.loads(k.stdout)}
    return ['mã trong place %s khác %s: chép cho khớp rồi lưu place' % (pl.name, f.name) for f in ds if g(f.read_text(encoding='utf8')) not in co]


def thieu(P):
    """Đầu vào bắt buộc: thiếu thì không có ngoại lệ ba vòng."""
    import kiem_vat_goc as VG
    r = ['thiếu ' + f for f in (DO, 'b6/dope_sheet.json', 'b6/layout.json') if not (P / f).exists() or not (P / f).stat().st_size]
    for khau in ('K4', 'K9', 'K16'): r += VG.kiem(P, khau)
    return r + ma_place(P)


def dau_bam(P):
    h = hashlib.sha256()
    for f in sorted(x for m in ('b6/dope_sheet.json', 'b6/layout.json', 'b6/ShotList.luau', 'b7/*.luau') for x in P.glob(m)):
        if '.truoc_' not in f.name: h.update(f.name.encode() + f.read_bytes())
    return h.hexdigest()[:16]


def co_phep(P, video=None):
    """K17: lý do video này không có phép quay (rỗng = có)."""
    f = P / 'logs/truoc_quay.json'; ph = j(f).get('phep') if f.exists() else None
    if not ph: return ['video không có phép quay: chạy kiem_truoc_quay.py trước khi quay (kể cả nút Quay MP4 của plugin)']
    if ph['bam'] != dau_bam(P): return ['b6/b7 đã đổi sau phép quay: kiểm lại và quay lại shot đổi']
    if video and video.stat().st_mtime < ph['luc']: return ['video cũ hơn phép quay']
    return []


def cong_cu(P):
    h = SC.het_han(P)
    if not h: return []
    import dieu_phoi as DP, may_dem as MD
    L = MD.So(P).tt.L if MD.co_phieu(P) else MD.luat()   # tập chưa niêm phong: bản V4.2 (giữ y phần con trỏ Lauren)
    r = []
    for k, f in h.items():
        loi = DP.chay_cong(P, k, L)
        if loi: r.append('cổng %s hết hạn (%s đổi), chạy lại vẫn đỏ: %s' % (k, ', '.join(f[:3]), loi[0]['chi'][:160]))
    return r


def kiem(P):
    r = []
    for ten, ham in (('diễn', dien), ('số đo', so_do), ('nghiệm thu', lambda P: NT.kiem(P)[0]), ('sổ cổng', cong_cu)):
        try: r += ham(P)
        except Exception as e: r.append('%s: dữ liệu sai khuôn: %s %s' % (ten, type(e).__name__, str(e)[:140]))
    f = P / 'logs/truoc_quay.json'; L = j(f) if f.exists() else {'do': []}
    h = hashlib.sha256((P / DO).read_bytes()).hexdigest()[:16] if (P / DO).exists() else ''
    if not r: L['do'] = []
    elif h and h not in L['do']: L['do'].append(h)
    L['loi'] = r; (P / 'logs').mkdir(exist_ok=True)
    f.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    return r


def cap_phep(P, kq):
    """Cùng bộ file đã có phép thì giữ giờ cũ: cổng K16 chạy lại sau khi quay không làm video thành 'cũ hơn phép'."""
    f = P / 'logs/truoc_quay.json'; L = j(f); b = dau_bam(P); cu = L.get('phep') or {}
    L['phep'] = {'kq': kq, 'bam': b, 'luc': cu['luc'] if cu.get('bam') == b else time.time()}
    f.write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


def can_quay(phim):
    """None = được quay; chuỗi = lý do chặn."""
    P = pathlib.Path(phim); P = P if P.is_absolute() else GOC / P
    r = kiem(P); t = thieu(P)
    if t: return 'THIẾU ĐẦU VÀO, không được quay: ' + '; '.join(t[:4])
    if not r: cap_phep(P, 'DAT'); return None
    if len(j(P / 'logs/truoc_quay.json')['do']) >= 3:
        print('[truoc_quay] CẢNH BÁO: đã đỏ 3 vòng đo, cho quay BẢN GHI NỢ:', '; '.join(r[:4])); cap_phep(P, 'GHI_NO'); return None
    return 'cổng trước quay còn %d lỗi: %s' % (len(r), '; '.join(r[:4]))


def main():
    a = argparse.ArgumentParser(); a.add_argument('--phim', required=True); a = a.parse_args()
    P = pathlib.Path(a.phim); P = P if P.is_absolute() else GOC / P
    r = kiem(P); t = thieu(P)
    print('\n'.join(['THIẾU ĐẦU VÀO ' + x for x in t] + ['LỖI ' + x for x in r]) or 'ĐẠT: được quay')
    if not t and (not r or len(j(P / 'logs/truoc_quay.json')['do']) >= 3): cap_phep(P, 'GHI_NO' if r else 'DAT')
    return 2 if t else 1 if r else 0


if __name__ == '__main__': sys.exit(main())
