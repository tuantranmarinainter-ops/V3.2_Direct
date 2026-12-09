"""Gợi ý mẫu bố cục cho từng câu ở khâu 3.1 (I.1.2.t v2 05/12): đọc <tập>/nguon/phan_vai.txt (C câu, S shot có cỡ, V vai có mặt, P/A + ý diễn),
chọn mẫu kho (bo_cuc.chon theo số người + cỡ + tương tác đoán từ chữ) và ghi <tập>/b3/bo_cuc_cau.json {câu: {mau, ten, so_nguoi, co, tuong_tac, cu_ly, vai, y}}.
  python -I -X utf8 -B tools/phim/bo_cuc/goi_y_cho.py --tap <tập> [--thu]        (--thu: chỉ in, không ghi)
  python -I -X utf8 -B tools/phim/bo_cuc/goi_y_cho.py --tap <tập> --kiem         (sau phan_vai.py: đo cự ly thật trong tap/nguon/phan_vai_day.json so với cu_ly mẫu, chỉ báo)
File ra dùng ở ba chỗ:
  - người viết mốc 3.1 đặt chỗ đứng theo cự ly + quan hệ của mẫu (mẫu ghi đè sàn 4,3 stud, người dùng duyệt 05/12);
  - phan_vai.gian_cach: câu có mẫu thì sàn giãn cách = cu_ly tối thiểu của mẫu (không đẩy xa quá khung 9:16); tay vẫn kiểm lồng ở thử vai / do_gian_cham;
  - 4.3: shot không ghi ô bo_cuc thì kiem_bo_cuc / giai_may lấy mẫu theo câu.
Muốn đổi mẫu một câu: sửa ô "mau" trong file (mã BC-xxx hoặc B01–B14), chạy lại phan_vai.py. Chạy lại tool này giữ nguyên câu có "khoa": true."""
import json, pathlib, re, sys
_DAY = pathlib.Path(__file__).resolve().parent
sys.path[:0] = [str(_DAY)]
import bo_cuc as B


def doc_phan_vai(tap):
    """-> {câu: dict(noi, co=[cỡ các shot S], vai=[mã], chu='chữ để đoán tương tác')} từ nguon/phan_vai.txt."""
    f = pathlib.Path(tap) / 'nguon' / 'phan_vai.txt'
    if not f.exists(): return None
    C = {}; c = None
    for d in f.read_text(encoding='utf8').splitlines():
        if m := re.match(r'C (\d+) (\w+)', d): c = C[int(m[1])] = dict(noi=m[2], co=[], co_nguoi=[], vai=[], chu=[])
        elif c is None: continue
        elif m := re.match(r'S (?:"[^"]+" )?(\w+) (\S+)', d):
            c['co'].append(m[1])
            if not m[2].startswith('vat:'): c['co_nguoi'].append(m[1])
            c['chu'].append(d.split('|', 1)[-1])
        elif m := re.match(r'V (\w+) ', d): c['vai'].append(m[1]); c['chu'].append(d.rsplit('|', 1)[-1])
        elif m := re.match(r'[PA]: (.+)$', d): c['chu'].append(m[1])
    for c in C.values(): c['chu'] = ' '.join(c['chu'])
    return C


def goi_y(C, cu=None, kho=None):
    kho = kho or B.nap_kho(); cu = cu or {}; ra = {}
    for n, c in sorted(C.items()):
        if (cu.get(n) or {}).get('khoa'): ra[n] = cu[n]; continue
        sn = len(c['vai'])
        if sn == 0: continue
        co = (c['co_nguoi'] or c['co'] or ['trung'])[0]; tt = B.doan_tuong_tac(c['chu'], kho)
        M = B.chon(kho, sn, co, tt)
        if not M: continue
        m = M[0]
        ra[n] = dict(mau=m['ma'], ten=m['ten'], so_nguoi=sn, co=co, tuong_tac=tt, cu_ly=m.get('cu_ly') or ([B.LUAT['cu_ly_min'], B.LUAT['cu_ly_max'].get(co) if B.LUAT['cu_ly_max'].get(co, 1e9) < 1e6 else None] if sn >= 2 else None),
                     vai=c['vai'], y=m.get('y', ''))
    return ra


def kiem(tap, G):
    """cự ly thật giữa hai vai không nền ở nhịp đầu mỗi câu (phan_vai_day.json) so với cu_ly mẫu -> [dòng báo]."""
    f = pathlib.Path(tap) / 'tap' / 'nguon' / 'phan_vai_day.json'
    if not f.exists(): return [f'chưa có {f}: chạy phan_vai.py trước']
    D = json.loads(f.read_text(encoding='utf8')); K = {}
    for k in D['khoi']:
        if not k['nen'] and k['nhip']: K.setdefault(k['cau'], []).append(k)
    xyz = lambda q: [float(a) for a in q.split(';')]; ra = []
    for n, g in G.items():
        cl = g.get('cu_ly'); ks = K.get(int(n), [])
        if not cl or len(ks) < 2: continue
        for i, a in enumerate(ks):
            for b in ks[i + 1:]:
                p, q = xyz(a['nhip'][0]['toa_do']), xyz(b['nhip'][0]['toa_do']); d = ((p[0] - q[0]) ** 2 + (p[2] - q[2]) ** 2) ** .5
                if d < cl[0] or (cl[1] and d > cl[1]): ra.append(f"VUA câu {n} {a['vai']}–{b['vai']} đứng cách {d:.2f} stud, mẫu {g['mau']} ({g['ten']}) cần {cl[0]:g}–{cl[1] or '∞'}")
    return ra


def main():
    a = sys.argv
    if '--tap' not in a: sys.exit('thiếu --tap <thư mục tập>')
    tap = pathlib.Path(a[a.index('--tap') + 1]).resolve(); f = tap / 'b3' / 'bo_cuc_cau.json'
    cu = {int(k): v for k, v in json.loads(f.read_text(encoding='utf8')).items()} if f.exists() else {}
    if '--kiem' in a:
        L = kiem(tap, cu)
        for x in L: print(x)
        print(f'== kiểm cự ly theo mẫu: {len(L)} dòng báo (chỉ báo, không chặn)'); return
    C = doc_phan_vai(tap)
    if C is None: print(f'thiếu {tap / "nguon/phan_vai.txt"}'); sys.exit(2)
    G = goi_y(C, cu)
    for n, g in G.items(): print(f"câu {n:3} {g['so_nguoi']} người {g['co']:6} {str(g['tuong_tac'] or '-'):11} → {g['mau']} {g['ten']}" + (f" (cự ly {g['cu_ly'][0]:g}–{g['cu_ly'][1] or '∞'})" if g.get('cu_ly') else ''))
    if '--thu' in a: return
    f.parent.mkdir(parents=True, exist_ok=True); f.write_text(json.dumps({str(k): v for k, v in G.items()}, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    print(f'== {len(G)} câu có mẫu -> {f}')


if __name__ == '__main__':
    main()
