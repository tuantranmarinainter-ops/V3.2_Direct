"""Kiểm bộ file bàn giao Khối 1: hai nhánh A/B phải ra CÙNG lược đồ, K5 trở đi không cần biết nhánh (cổng máy của K4).

Nhánh B kiểm thêm: chữ giữ 100% so với bản chụp chữ gốc và dấu băm giọng trong sổ (sửa đồng loạt file chữ + bảng + sub vẫn bị bắt), mỗi cụm lệch giọng ≤ 0,1 s so với giờ từng từ đã đo.
Lệnh:  python -I -X utf8 tools/tap_phim/kiem_ban_giao.py --phim <tập>
Thoát 0 ĐẠT hoặc tập cũ, 1 có LỖI.
"""
import argparse, json, pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import may_dem as MD
import nhap_nhanh_b as NB

SO = (int, float)
BANG = {'cau': int, 'nhip': (str, int, float), 'vai': str, 'loi': str, 't0': SO, 't1': SO, 'cum': list}
SUB = {'cau': int, 'cum': str, 'tu_do': str, 't0_ms': int, 't1_ms': int, 't_do_ms': (int, type(None)), 'loai': str, 'nhip': (str, int, float, type(None))}


def luoc_do(P):
    """Tên khoá của hai file (để so hai nhánh); bỏ khoá ghi chú riêng `lech_uoc_tinh_ms`; kèm kiểu của `nhip`."""
    RIENG = {'lech_uoc_tinh_ms'}
    b = json.loads((P / 'b1/bang_duyet_thoai.json').read_text(encoding='utf8')); s = json.loads((P / 'b1/sub.json').read_text(encoding='utf8'))
    s = s['cum'] if isinstance(s, dict) else s
    return {'bang': sorted(set.intersection(*[set(x) for x in b['cau']]) - RIENG), 'cum': sorted(set.intersection(*[set(y) for x in b['cau'] for y in x['cum']])), 'sub': sorted(set.intersection(*[set(x) for x in s]) - RIENG),
            'kieu_nhip': sorted({type(x.get('nhip')).__name__ for x in b['cau'] + s})}


def kiem(P):
    loi = []
    try:
        b = json.loads((P / 'b1/bang_duyet_thoai.json').read_text(encoding='utf8')); s = json.loads((P / 'b1/sub.json').read_text(encoding='utf8'))
    except (OSError, ValueError) as e:
        return ['thiếu/hỏng file bàn giao: %s' % e]
    s = s['cum'] if isinstance(s, dict) else s   # elevenlabs_sub.py bọc trong {"cum": [...]}
    for ten, ds, mau in (('bang_duyet_thoai', b.get('cau') or [], BANG), ('sub', s, SUB)):
        if not ds: loi.append(ten + ': rỗng')
        for i, x in enumerate(ds):
            for k, t in mau.items():
                if k not in x or not isinstance(x[k], t) or isinstance(x[k], bool): loi.append('%s[%d].%s thiếu hoặc sai kiểu' % (ten, i, k))
    if loi: return loi[:20]
    for x, y in zip(s, s[1:]):
        if y['t0_ms'] < x['t1_ms'] - 1: loi.append('sub chồng giờ: câu %d "%s" → "%s"' % (x['cau'], x['cum'], y['cum']))
    for x in s:
        if x['t0_ms'] >= x['t1_ms']: loi.append('cụm rỗng giờ: câu %d "%s"' % (x['cau'], x['cum']))
    chu = lambda t: [NB.bd(w) for w in t.replace('*', '').split() if NB.bd(w)]
    for c in b['cau']:
        if chu(c['loi']) != [w for x in s if x['cau'] == c['cau'] for w in chu(x['cum'])]: loi.append('câu %d: sub khác lời' % c['cau'])
    ph = MD.phieu_cua(P) or {}; B = ph.get('nhanh') == 'B'; b_ = ph.get('b') or {}
    try: G = MD.goc_cua(P)
    except MD.SoHong as e: return loi + ['sổ hỏng: %s' % e]
    for ten, k, f in (('chữ', 'bam_chu', b_.get('chu') if B else ph.get('kich_ban_chu')), ('giọng', 'bam_giong', b_.get('giong') if B else (ph.get('giong') or {}).get('file'))):
        if not G.get(k): continue
        f = NB.duong(P, f)
        if not f.is_file() or NB.bam(f) != G[k]: loi.append('file %s của người dùng đã đổi hoặc mất sau khi niêm phong: %s' % (ten, f.name))
    if not (P / 'b0/dau_nhanh.json').exists(): loi.append('thiếu dấu nhánh b0/dau_nhanh.json')
    elif ph.get('kich_ban_chu') and ph.get('nhanh') == 'A':
        goc = G.get('chu_goc') or NB.doc_chu(NB.duong(P, ph['kich_ban_chu']))[0]
        if ' '.join(goc).split() != ' '.join(c['loi'] for c in b['cau']).split(): loi.append('lời khác kịch bản chữ có sẵn: chữ giữ 100%')
    if ph.get('nhanh') == 'B':
        if ph.get('niem_phong') and not G.get('chu_goc'): loi.append('sổ không có bản chụp chữ gốc')
        for ten, ds in (('bang_duyet_thoai', b['cau']), ('sub', s)):
            if any(not isinstance(x['nhip'], int) for x in ds): loi.append(ten + ': nhip phải là số như tập mẫu')
        if any('nghe_lai' not in c for c in b['cau']): loi.append('bang_duyet_thoai thiếu khoá nghe_lai')
        goc = G.get('chu_goc') or NB.doc_chu(NB.duong(P, ph['b']['chu']))[0]
        if [' '.join(c.split()) for c in goc] != [' '.join(c['loi'].split()) for c in b['cau']]: loi.append('chữ khác file chữ của người dùng: chữ giữ 100%')
        if ' '.join(goc).split() != ' '.join(x['cum'].replace('*', '') for x in s).split(): loi.append('sub khác file chữ của người dùng (kể cả dấu câu)')
        f = P / 'b0/dau_vao/b_khop.json'
        if not f.exists(): loi.append('thiếu b0/dau_vao/b_khop.json')
        else:
            k = json.loads(f.read_text(encoding='utf8')); T = k['tu']; i = 0; lech = 0
            if G.get('bam_giong') and k.get('bam_giong') != G['bam_giong']: loi.append('b_khop.json là bản khớp của giọng khác')
            for x in s:
                n = len(x['cum'].replace('*', '').split())
                if i < len(T): lech = max(lech, abs(x['t0_ms'] / 1000 - T[i]['t0']))
                i += n
            if lech > 0.1: loi.append('sub lệch giọng %.2f s (> 0,1 s)' % lech)
    return loi


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--phim', required=True); a = ap.parse_args(); P = MD.goc_tap(a.phim)
    if not MD.co_phieu(P): print('[kiem_ban_giao] tập không có phiếu: bỏ qua, chạy như trước'); return 0
    r = kiem(P)
    for x in r: print('LOI', x)
    print('[kiem_ban_giao] %s: %d LỖI' % (P.name, len(r))); return 1 if r else 0


if __name__ == '__main__':
    sys.exit(main())
