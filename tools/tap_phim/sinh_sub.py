"""1S từ giọng mp3 người dùng đưa (H20): chữ lấy từ lời đã duyệt, giờ lấy từ mốc từng từ. Thay cho nhánh ElevenLabs.

Lệnh:  python -I -X utf8 tools/tap_phim/sinh_sub.py --phim <tập> [--giong <file>]
Vào: b1/bang_duyet_thoai.json, b0/dau_vao/loi_mp3.json ({"tu":[{w,t0,t1}]}), giọng: --giong → phiếu → file tiếng duy nhất trong b0/dau_vao.
Ra:  b1/sub.json, b1/sub.md (tự chấm 1S). Thoát 0 đủ 4 dòng ĐẠT, 1 có dòng hỏng, 2 thiếu đầu vào.
"""
import argparse, json, pathlib, re, subprocess, sys, unicodedata
GOC = pathlib.Path(__file__).resolve().parents[2]
j = lambda p: json.loads(p.read_text(encoding='utf8'))


def bd(s):
    s = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    return re.sub(r'[^a-z0-9 ]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))


def tim_giong(P, chon=None):
    ph = j(P / 'b0/phieu_dau_vao.json') if (P / 'b0/phieu_dau_vao.json').exists() else {}
    for x in (chon, (ph.get('b') or {}).get('giong'), (ph.get('giong') or {}).get('file')):
        if x:
            f = pathlib.Path(x); f = f if f.is_absolute() else P / f
            if f.is_file(): return f
    ds = [f for f in sorted((P / 'b0/dau_vao').glob('*')) if f.suffix in ('.mp3', '.wav', '.m4a')]
    ds = [f for f in ds if f.name.startswith('giong')] or ds
    return ds[0] if len(ds) == 1 else None


def dung(bang, tu):
    sub = []
    for c in bang:
        cum = c['cum']
        for i, k in enumerate(cum):
            t0, cuoi = k['t0'], i + 1 == len(cum); nxt = c['t1'] if cuoi else cum[i + 1]['t0']
            trong = [w for w in tu if t0 - .01 <= w['t0'] < nxt - .01]
            t1 = c['t1'] if cuoi else min(max([w['t1'] for w in trong], default=nxt), nxt)
            do = re.findall(r'\*([^*]+)\*', k['cum']); t_do = None
            if do:
                hit = [w for w in trong if bd(w['w']).strip() == (bd(do[0]).split() or [''])[0]]; t_do = hit[0]['t0'] if hit else t0
            sub.append({'cau': c['cau'], 'cum': k['cum'].replace('*', ''), 'tu_do': do[0] if do else '', 't0_ms': round(t0 * 1000), 't1_ms': round(t1 * 1000),
                        't_do_ms': round(t_do * 1000) if t_do is not None else None, 'loai': 'nhan' if do else 'thoai', 'nhip': c.get('nhip', ''), 'vai': c.get('vai', '')})
    return sub


def cham(bang, sub, dai):
    loi = ['chồng giờ: câu %s "%s" → "%s"' % (a['cau'], a['cum'], b['cum']) for a, b in zip(sub, sub[1:]) if b['t0_ms'] < a['t1_ms']]
    loi += ['cụm rỗng giờ: câu %s "%s"' % (s['cau'], s['cum']) for s in sub if s['t0_ms'] >= s['t1_ms']]
    loi += ['từ đỏ ngoài cụm: câu %s "%s"' % (s['cau'], s['tu_do']) for s in sub if s['tu_do'] and not s['t0_ms'] <= s['t_do_ms'] < s['t1_ms']]
    chu = lambda x: ' '.join(re.sub('["“”]', '', x).split())   # dấu ngoặc kép không hiện trên sub
    khop = all(chu(c['loi']) == chu(' '.join(s['cum'] for s in sub if s['cau'] == c['cau'])) for c in bang)
    dos = [s for s in sub if s['tu_do']]; gan = [(a['tu_do'], b['tu_do']) for a, b in zip(dos, dos[1:]) if b['t_do_ms'] - a['t_do_ms'] < 1000]
    cuoi = sub[-1]['t1_ms'] / 1000; md = len(dos) / (cuoi / 60)
    return loi, [('Đủ cụm', '%d cụm · giờ hỏng: %d' % (len(sub), len(loi)), bool(sub) and not loi),
                 ('Khớp lời', 'cụm ghép lại đúng nguyên lời đã duyệt' if khop else 'cụm ghép lại KHÁC lời đã duyệt', khop),
                 ('Từ đỏ', '%d từ · %.1f/phút (H9 6–12) · cặp < 1 s: %s' % (len(dos), md, gan or 0), 6 <= md <= 12 and not gan),
                 ('Tổng giờ', 'cụm cuối %.2f s · giọng dài %.2f s' % (cuoi, dai), cuoi <= dai + .1)]


def main():
    a = argparse.ArgumentParser(); a.add_argument('--phim', required=True); a.add_argument('--giong'); a = a.parse_args(); P = GOC / a.phim
    for f in ('b1/bang_duyet_thoai.json', 'b0/dau_vao/loi_mp3.json'):
        if not (P / f).exists(): print('LỖI thiếu', f); return 2
    g = tim_giong(P, a.giong)
    if not g: print('LỖI không xác định được file giọng: thêm --giong <file>'); return 2
    bang = j(P / 'b1/bang_duyet_thoai.json')['cau']; tu = j(P / 'b0/dau_vao/loi_mp3.json')['tu']
    dai = float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(g)], capture_output=True, text=True).stdout.strip() or 0)
    sub = dung(bang, tu); loi, G = cham(bang, sub, dai)
    (P / 'b1/sub.json').write_text(json.dumps(sub, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    md = ['# 1S Sub nhịp · ' + P.name, '', 'Giọng: `%s`. Giờ: mốc từng từ; chữ: lời đã duyệt 1C+.' % g.name, '', '| Dòng | Kết quả | ĐẠT |', '|---|---|---|']
    md += ['| %s | %s | %s |' % (x, y, '✅' if z else '❌') for x, y, z in G] + ['', '| Câu | Cụm | Giờ (s) | Từ đỏ @ |', '|---|---|---|---|']
    md += ['| %s | %s | %.2f–%.2f | %s |' % (s['cau'], s['cum'], s['t0_ms'] / 1000, s['t1_ms'] / 1000, '%s @%.2f' % (s['tu_do'], s['t_do_ms'] / 1000) if s['tu_do'] else '') for s in sub]
    (P / 'b1/sub.md').write_text('\n'.join(md) + '\n', encoding='utf8', newline='\n')
    for x, y, z in G: print('✅' if z else '❌', x, '·', y)
    for x in loi[:10]: print('LOI', x)
    return 0 if all(z for *_, z in G) else 1


if __name__ == '__main__': sys.exit(main())
