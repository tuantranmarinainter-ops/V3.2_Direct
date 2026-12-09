"""Một lệnh từ đồ vật tới xem.html.
python -I -X utf8 -B skill/chay.py --vat "tàng hình" --phim tap --che_do tu_dong
python -I -X utf8 -B skill/chay.py --vat "tàng hình" --phim tap --che_do ban_tu_dong [--duyet G1|G2|G3]
  --viet_bang "LỆNH"  lệnh gọi mô hình; được nối thêm đường dẫn file giao bài, phải ghi ba file vào <phim>/nguon. Tối đa 3 lần.
Thoát: 0 xong và kiểm sạch · 1 còn lỗi · 2 chờ mô hình viết hoặc sửa nguon/ · 3 chờ người duyệt (bán tự động)."""
import argparse, hashlib, json, pathlib, shlex, subprocess, sys, time
TAI = pathlib.Path(__file__).resolve().parent; sys.path[:0] = [str(TAI / 'may')]
import doc as D
FILE = ('truyen.json', 'canh.json', 'dien.txt')
CONG = dict(G1=('ý tưởng, luật, gài/trả, lời và nhịp', ('y_tuong', 'loi')), G2=('hồ sơ nhân vật, phân vai, thử vai', ('vai', 'dien')), G3=('dope, shotlist, mặt bằng, trục đo, phát thử', ('layout', 'dope')))


def bam(P, phim, g):
    T = P['T']
    if g == 'G1': o = [T[k] for k in ('ten', 'vat', 'insight', 'luat', 'co_che', 'gai', 'nhip', 'cau')]
    elif g == 'G2': o = [T['vai'], [[c['n'], v['ma'], v['ghi'], v['nhin'], [[b['neo'], b['anim'], b['mat'], b['muc'], b['hinh']] for b in v['bs']]] for c in P['cau'] for v in c['vai']]]
    else: o = [(phim / f).read_text(encoding='utf8') for f in ('b6/layout.json', 'b6/dope_sheet.json', 'b2/khoi_xam.json')]
    return hashlib.sha1(json.dumps(o, ensure_ascii=False, sort_keys=True).encode()).hexdigest()[:12]


def giao_bai(phim, vat, loi=()):
    p = phim / 'GIAO_BAI.md'; m = TAI / 'mau'; phim.mkdir(parents=True, exist_ok=True); (phim / 'nguon').mkdir(exist_ok=True)
    p.write_text(f"# Giao bài cho mô hình viết\n\nMô hình viết: Claude Opus. Đọc và làm theo `quy_trinh_v42/md/00_LENH_CHINH.md` trước; viết xong phải qua `skill/kiem_day.py`.\n\nĐồ vật hoặc năng lực: **{vat}**\nGhi đúng ba file: {', '.join(str(phim / 'nguon' / f) for f in FILE)}\nKhuôn và luật: {m / 'CU_PHAP.md'}; mẫu đầy đủ: {m / 'mau_truyen.json'}, {m / 'mau_canh.json'}, {m / 'mau_dien.txt'} (chỉ theo KHUÔN, cấm lấy cốt, tên vai, câu).\n"
                 + ('' if not loi else '\n## Lỗi máy báo ở lần trước, sửa đúng các dòng này\n' + '\n'.join(f'- {x}' for x in loi) + '\n'), encoding='utf8', newline='\n'); return p


def kiem_truyen(P, vat):
    """Lỗi nguồn báo sớm, trước khi nướng, để mô hình sửa một lượt."""
    L = list(P['loi']); T = P['T']
    if T.get('vat', '').strip().lower() != vat.strip().lower(): L.append(f"truyen.json: vat = \"{T.get('vat')}\" khác yêu cầu \"{vat}\"")
    a, b = D.khoang_tu(T)
    if not a <= P['so_tu'] <= b: L.append(f"truyen.json: {P['so_tu']} từ, phải {a}–{b}")
    if len(T['phuong_an']) < 3: L.append('truyen.json: cần ít nhất 3 phương án có điểm')
    for s in P['shot']:
        if not .595 <= s['t1'] - s['t0'] <= 3.5: L.append(f"dien.txt dòng {s['dong']}: shot câu {s['cau']} dài {s['t1'] - s['t0']:.2f} s, phải 0,6–3,5: dời neo hoặc bỏ shot")
    return L


def kiem_nhanh(T, vat):
    """Chỉ cần truyen.json, dưới 1 giây, trước khi viết cảnh và diễn (lấy từ bài Fable). Kèm phép thử bỏ đồ vật (lấy từ bài Astra)."""
    import re
    L = []; loi = {c[0]: c[3].replace('*', '') for c in T['cau']}; w = [(D.chuan(a), n) for n, s in loi.items() for a in re.sub(r'["“”*.,:;?!…–-]', ' ', s).split() if D.chuan(a)]
    if T.get('vat', '').strip().lower() != vat.strip().lower(): L.append(f"truyen.json: vat = \"{T.get('vat')}\" khác yêu cầu \"{vat}\"")
    a, b = D.khoang_tu(T)
    if not D.giay_hop(T): L.append(f"truyen.json: {T['giay']} giây, máy nhận 60–180")
    if not a <= len(w) <= b: L.append(f'truyen.json: {len(w)} từ, phải {a}–{b}')
    if len(T['gai']) < D.so_gai(T): L.append(f"truyen.json: {len(T['gai'])} chi tiết gài, cần ít nhất {D.so_gai(T)}")
    if {c[1] for c in T['cau']} != set(range(1, 12)): L.append(f'truyen.json: thiếu nhịp {set(range(1, 12)) - {c[1] for c in T["cau"]}}')
    if len(T['phuong_an']) < 3: L.append('truyen.json: cần ít nhất 3 phương án có điểm')
    for g in T['gai']:
        if not g['gai'] < g['kich_hoat'] <= g['tra']: L.append(f"{g['id']}: thứ tự gài, kích hoạt, trả sai")
        for k, n in (('tu_gai', 'gai'), ('tu_tra', 'tra')):
            if g[k].lower() not in loi.get(g[n], '').lower(): L.append(f"{g['id']}: chữ \"{g[k]}\" không có ở câu {g[n]}")
    if len(str(T.get('bo_do_vat', '')).split()) < 12: L.append('truyen.json: thiếu "bo_do_vat" (ít nhất 12 từ): bỏ đồ vật ra thì truyện gãy ở câu nào; truyện vẫn chạy thì viết lại')
    import sinh as S
    M = set()
    for s in json.loads((S.GOC / 'script_dna/Script_DNA_Handoff_v0.3/data/script_dna_data.json').read_text(encoding='utf8'))['stories']:
        for c in s['cues']:
            q = [D.chuan(a) for a in re.sub(r'["“”*.,:;?!…–-]', ' ', c['text']).split() if D.chuan(a)]; M |= {tuple(q[i:i + 6]) for i in range(len(q) - 5)}
    L += [f'câu {w[i][1]}: trùng 6 từ liền với kho mẫu: ' + ' '.join(a for a, _ in w[i:i + 6]) for i in range(len(w) - 5) if tuple(a for a, _ in w[i:i + 6]) in M]
    return L


def doc_duyet(phim, f):
    """Phiếu xuất từ thẻ Duyệt của xem.html. Có ghi chú thì không duyệt: ghi vào GIAO_BAI.md để sửa."""
    q = json.loads(pathlib.Path(f).read_text(encoding='utf8')); return q.get('bam'), bool(q.get('ung')), [f"{k}: {v}" for k, v in (q.get('ghi') or {}).items() if v.strip()]


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--vat', required=True); ap.add_argument('--phim', required=True); ap.add_argument('--che_do', choices=('tu_dong', 'ban_tu_dong'), default='tu_dong'); ap.add_argument('--duyet', choices=list(CONG)); ap.add_argument('--viet_bang'); ap.add_argument('--phieu', help='phiếu duyệt G3 xuất từ thẻ Duyệt của xem.html'); a = ap.parse_args()
    phim = pathlib.Path(a.phim).resolve(); t0 = time.time(); P = None
    for lan in range(1, 5):
        thieu = [f for f in FILE if not (phim / 'nguon' / f).exists()]; loi = []
        if not thieu:
            try: P = D.doc(phim / 'nguon'); loi = kiem_truyen(P, a.vat)
            except Exception as e: loi = [f'không đọc được nguồn: {type(e).__name__}: {e}']
        if not loi and 'truyen.json' not in thieu:
            try:
                tq = time.time(); T = json.loads((phim / 'nguon/truyen.json').read_text(encoding='utf8')); loi = kiem_nhanh(T, a.vat); print(f'kiểm nhanh lời: {"ĐẠT" if not loi else str(len(loi)) + " lỗi"} ({time.time() - tq:.1f} s)')
            except Exception as e: loi = [f'truyen.json: {type(e).__name__}: {e}']
        if not thieu and not loi: break
        g = giao_bai(phim, a.vat, loi); print(f'CHỜ MÔ HÌNH VIẾT (lần {lan}):', 'thiếu ' + ', '.join(thieu) if thieu else f'{len(loi)} lỗi nguồn'); [print('  ', x) for x in loi[:20]]; print('   đọc', g)
        if not a.viet_bang or lan > 3: return 2
        subprocess.run(a.viet_bang.split() + [str(g)] if not any(q in a.viet_bang for q in '"\'') else shlex.split(a.viet_bang, posix=True) + [str(g)], check=False)
    if a.phieu:
        h, ung, ghi = doc_duyet(phim, a.phieu)
        if ghi: print('PHIẾU CÓ GHI CHÚ, chưa duyệt:', *ghi, sep='\n   '); print('   đọc', giao_bai(phim, a.vat, ghi)); return 2
        if ung and h == bam(P, phim, 'G3'): a.duyet = 'G3'
        else: print('KHÔNG NHẬN PHIẾU: chưa đánh dấu ưng, hoặc bản dựng đã đổi sau khi xuất phiếu'); return 3
    ban = a.che_do == 'ban_tu_dong'; so = phim / 'duyet.json'; du = json.loads(so.read_text(encoding='utf8')) if so.exists() else {}

    def cong(g):
        if not ban: return True
        h = bam(P, phim, g)
        if a.duyet == g and du.get('cho_' + g) != h: print(f'KHÔNG NHẬN DUYỆT {g}: nội dung này chưa từng được trình (sửa xong phải chạy lại không kèm --duyet để xem trước)')
        elif a.duyet == g: du[g] = h; so.write_text(json.dumps(du, indent=1), encoding='utf8'); print(f'ĐÃ DUYỆT {g} ({h})')
        if du.get(g) == h: return True
        du['cho_' + g] = h; so.write_text(json.dumps(du, indent=1), encoding='utf8'); moi = (phim / 'xem.html').exists() and (phim / 'xem.html').stat().st_mtime > max((phim / 'nguon' / f).stat().st_mtime for f in FILE)
        print(f"DỪNG Ở CỔNG {g}: {CONG[g][0]}." + (' Nội dung đã đổi từ lần duyệt trước.' if g in du else '')); print(f'   xem: {phim / "xem.html"}' if moi else f'   xem: {phim / "b1/kich_ban_phan_vai.md"} và {phim / "b5/thu_vai.md"}'); print(f'   ưng thì chạy lại kèm --duyet {g}; chưa ưng thì bảo mô hình sửa nguon/ rồi chạy lại không kèm --duyet'); return False
    import sinh as S
    if ban: S.viet_b1(P, phim); S.viet_b2_b5(P, phim)
    if not cong('G1') or not cong('G2'): return 3
    P, K, con = S.chay(phim)
    if con: giao_bai(phim, a.vat, [c if isinstance(c, str) else f"{c['shot']} {c['chu']}" for c in con]); print('CHỜ MÔ HÌNH SỬA: lỗi dàn cảnh đã ghi vào GIAO_BAI.md'); return 2
    import xem
    n = xem.goi(P, phim, bam(P, phim, 'G3')); print(f'xem.html {n / 1e6:.1f} MB, máy chạy {time.time() - t0:.1f} s'); k = next(q for q in (TAI.parent / 'kiem.py', TAI / 'kiem.py') if q.exists())
    r = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(k), '--phim', str(phim)]).returncode
    if r: return 1
    if not cong('G3'): return 3
    print(f'XONG: mở {phim / "xem.html"} (tổng {time.time() - t0:.1f} s máy)'); return 0


if __name__ == '__main__': sys.exit(main())
