"""Máy soát luật DỄ DỰNG (DD-1…DD-10) cho lời nhánh A. CHỈ ĐỌC, không sửa gì. Chốt 04/12/2026, bài mẫu ĐẠT = phim Giờ ngủ + Vua câu cá (trần tinh vi); ngưỡng học từ 37 video Rô (tools/phim/mau_de_dung/ro/).
  python -I -X utf8 -B tools/phim/soat_de_dung.py --tap <tập>          đọc <tập>/tap/nguon/truyen.json
  python -I -X utf8 -B tools/phim/soat_de_dung.py --file <truyen.json>  (vd tools/phim/mau_de_dung/gio_ngu.json)
Cần trong truyen.json ngoài "cau": "vat_luat" (chữ; nhiều từ cách nhau dấu phẩy), "dao_cu" [{ten, khoi}], "canh" [chữ], "vai" [{ten, nen?}], "gai" (như soat_loi).
Từ khoá: tools/phim/tu_kho_dung.json. Động từ → kho: tools/phim/dong_tu_kho.json (thiếu thì DD-1 ghi CHƯA ĐO).
soat_loi.py gọi soat_dd() nên LỖI ở đây chặn luôn máy soát lời. Thoát: 0 sạch · 1 còn LỖI · 2 đọc hỏng · 3 còn CHƯA ĐO."""
import argparse, json, pathlib, re, sys

D = pathlib.Path(__file__).resolve().parent
# Ngưỡng học từ 37 video Rô + Giờ ngủ + Vua câu cá (04/12/2026): mỗi số ~ phân vị 90–95 của 37 bài; *_lan = số lần được phép lọt trong cả tập.
NGUONG = dict(dao_cu=12, khoi=5, chu_vat=2, nguoi_lon=2, dong_tac_kho=4, canh=6, vai=8, tu_cau=22, cum_cau=4, cau_vuot=1, ty_le_hanh_dong=.5, nhip_vat=2,
              tinh_vi_lan=2, chu_nho_lan=1, hieu_ung_lan=2, gai_xau=1, canh_kho_lan=1)
NHIP_VAT = (1, 5, 8, 10)
CANH_KHO = ('sập', 'nước dâng', 'dâng lên', 'biến thành', 'sụp đổ')   # DD-11 (M7, 04/12): cảnh phá hoại, nước, biến hình liên tục: khó dựng


def _co(cum, s):
    return re.search(r'(?<!\w)' + re.escape(cum) + r'(?!\w)', s) is not None


def _tu(s):
    try:
        from underthesea import word_tokenize
        return [w for w in word_tokenize(s) if re.search(r'\w', w)]
    except Exception:
        return re.findall(r'\w+', s)


def soat_dd(T):
    kq = []
    def k(ok, s): kq.append(['ĐẠT' if ok else 'LỖI', s])
    def chua(s): kq.append(['CHƯA ĐO', s])
    K = json.loads((D / 'tu_kho_dung.json').read_text(encoding='utf8'))
    c = [dict(n=int(x[0]), nhip=int(x[1]), loi=str(x[3]).replace('*', '')) for x in T.get('cau') or []]
    if not c: k(False, 'DD: cau rỗng'); return kq
    lo = {q['n']: q['loi'].lower() for q in c}
    def tim(nhom, bo=()):
        return [(q, w) for q in c for w in K[nhom] if _co(w, lo[q['n']]) and not any(_co(b, lo[q['n']]) for b in bo if w in b)]
    # DD-1 câu có hành động dựng được bằng kho
    f = D / 'dong_tu_kho.json'
    if f.exists():
        DT = json.loads(f.read_text(encoding='utf8')).get('dong_tu', {})
        co = [q['n'] for q in c if any(_co(v, lo[q['n']]) for v in DT)]
        tl = len(co) / len(c)
        k(tl >= NGUONG['ty_le_hanh_dong'], f"DD-1 {len(co)}/{len(c)} câu ({tl:.0%}) có động từ tra ra kho động tác (≥ {NGUONG['ty_le_hanh_dong']:.0%})"
          + ('' if tl >= NGUONG['ty_le_hanh_dong'] else f"; câu không có: {', '.join(str(q['n']) for q in c if q['n'] not in co)[:120]}"))
    else: chua('DD-1: thiếu tools/phim/dong_tu_kho.json')
    # DD-2 đạo cụ ít, to; thao tác một bước
    dc = T.get('dao_cu')
    if not isinstance(dc, list) or not dc: k(False, 'DD-2 truyen.json thiếu "dao_cu" [{ten, khoi}]')
    else:
        to = [x.get('ten') for x in dc if isinstance(x, dict) and int(x.get('khoi') or 99) > NGUONG['khoi']]
        k(len(dc) <= NGUONG['dao_cu'] and not to, f"DD-2 {len(dc)} đạo cụ (≤ {NGUONG['dao_cu']}), mỗi cái ≤ {NGUONG['khoi']} khối" + (f'; quá khối: {to}' if to else ''))
    tv = tim('thao_tac_tinh_vi', K['cho_phep_tinh_vi'])
    k(len(tv) <= NGUONG['tinh_vi_lan'], f"DD-2 thao tác tinh vi lên đạo cụ ≤ {NGUONG['tinh_vi_lan']} lần" + (': ' + '; '.join(f"\"{w}\" câu {q['n']}" for q, w in tv[:8]) if tv else ''))
    # DD-3 không chữ nhỏ
    cn = tim('chu_nho')
    k(len(cn) <= NGUONG['chu_nho_lan'], f"DD-3 chữ nhỏ ≤ {NGUONG['chu_nho_lan']} lần" + (': ' + '; '.join(f"\"{w}\" câu {q['n']}" for q, w in cn[:8]) if cn else ''))
    # DD-4 không hiệu ứng tinh vi
    hu = tim('hieu_ung_tinh_vi')
    k(len(hu) <= NGUONG['hieu_ung_lan'], f"DD-4 hiệu ứng tinh vi ≤ {NGUONG['hieu_ung_lan']} lần" + (': ' + '; '.join(f"\"{w}\" câu {q['n']}" for q, w in hu[:8]) if hu else ''))
    # DD-5 gần lứa lớp 5–9
    nl = sorted({q['n'] for q, _ in tim('nguoi_lon')})
    k(len(nl) <= NGUONG['nguoi_lon'], f"DD-5 {len(nl)} câu chủ đề người lớn (≤ {NGUONG['nguoi_lon']})" + (f': câu {nl}' if nl else ''))
    # DD-6 câu đơn
    dai = [(q['n'], len(_tu(q['loi']))) for q in c if len(_tu(q['loi'])) > NGUONG['tu_cau']]
    cum = [q['n'] for q in c if len([x for x in re.split(r'[,;:]', q['loi']) if x.strip()]) > NGUONG['cum_cau']]
    k(len({n for n, _ in dai} | set(cum)) <= NGUONG['cau_vuot'], f"DD-6 câu đơn: ≤ {NGUONG['tu_cau']} từ (tách từ underthesea), ≤ {NGUONG['cum_cau']} cụm; được lọt ≤ {NGUONG['cau_vuot']} câu" + (f'; dài: {dai[:6]}' if dai else '') + (f'; nhiều cụm: {cum[:6]}' if cum else ''))
    # DD-7 động tác khó
    dk = sorted({q['n'] for q, _ in tim('dong_tac_kho')})
    k(len(dk) <= NGUONG['dong_tac_kho'], f"DD-7 {len(dk)} câu động tác khó trèo/chui/bò/té (≤ {NGUONG['dong_tac_kho']})" + (f': câu {dk}' if dk else ''))
    # DD-8 gài bằng vật to / hành động, không chữ nhỏ, không tinh vi
    bad = []
    for g in T.get('gai') or []:
        s = f"{g.get('tu_gai', '')} {g.get('chi_tiet', '')}".lower()
        w = [x for n in ('chu_nho', 'hieu_ung_tinh_vi', 'thao_tac_tinh_vi') for x in K[n] if _co(x, s) and not any(_co(b, s) for b in K['cho_phep_tinh_vi'] if x in b)]
        if w: bad.append(f"{g.get('id')} ({', '.join(w)})")
    k(len(bad) <= NGUONG['gai_xau'], f"DD-8 gài bằng vật to hoặc hành động thấy rõ (lọt ≤ {NGUONG['gai_xau']})" + (': ' + '; '.join(bad) if bad else ''))
    # DD-9 vật luật trung tâm
    vl = [x.strip() for x in str(T.get('vat_luat') or '').lower().split(',') if x.strip()]
    if not vl: k(False, 'DD-9 truyen.json thiếu "vat_luat" (vật thấy được luật, như thẻ giờ)')
    else:
        thieu = [h for h in NHIP_VAT if not any(_co(v, lo[q['n']]) for v in vl for q in c if q['nhip'] == h)]
        k(len(NHIP_VAT) - len(thieu) >= NGUONG['nhip_vat'], f'DD-9 vật luật "{", ".join(vl)}" có mặt ở ≥ {NGUONG["nhip_vat"]}/{len(NHIP_VAT)} nhịp {", ".join(map(str, NHIP_VAT))}' + (f'; thiếu nhịp {thieu}' if thieu else ''))
    # DD-10 ít nơi, ít người
    cn_ = T.get('canh'); vai = [v for v in T.get('vai') or [] if isinstance(v, dict) and not v.get('nen')]
    if not isinstance(cn_, list) or not cn_: k(False, 'DD-10 truyen.json thiếu "canh" [tên bối cảnh]')
    else:
        # M7: cụm câu ví dụ ở nhịp 2 (người nền sống dưới luật) tính là 1 bối cảnh, trừ khi "canh" đã ghi nó (nhắc "ví dụ", "nhịp 2", "người nền")
        vd = any(q['nhip'] == 2 for q in c) and not any(re.search(r'ví dụ|nhịp 2|người nền', str(x).lower()) for x in cn_)
        nc = len(cn_) + (1 if vd else 0)
        k(nc <= NGUONG['canh'] and len(vai) <= NGUONG['vai'], f"DD-10 {nc} bối cảnh{' (kể cả cụm ví dụ nhịp 2)' if vd else ''} (≤ {NGUONG['canh']}), {len(vai)} vai có tên (≤ {NGUONG['vai']})")
    # DD-11 từ cấm cảnh khó dựng (M7)
    ck = sorted({(q['n'], w) for q in c for w in CANH_KHO if _co(w, lo[q['n']])} | {(q['n'], 'lũ') for q in c if re.search(r'(?<!\w)(?:cơn|trận|mùa|nước|trôi|bị)\s+lũ(?!\w)|(?<!\w)lũ\s+(?:lụt|quét|về|ập|tràn|cuốn)', lo[q['n']])})   # "lũ" riêng là "lũ trẻ": chỉ bắt lũ nước
    k(len(ck) <= NGUONG['canh_kho_lan'], f"DD-11 cảnh khó dựng sập/lũ/nước dâng/biến thành ≤ {NGUONG['canh_kho_lan']} lần" + (': ' + '; '.join(f'"{w}" câu {n}' for n, w in ck[:8]) if ck else ''))
    return kq


def main():
    ap = argparse.ArgumentParser(); g = ap.add_mutually_exclusive_group(required=True); g.add_argument('--tap'); g.add_argument('--file'); a = ap.parse_args()
    f = pathlib.Path(a.file) if a.file else D.parents[1] / a.tap / 'tap/nguon/truyen.json'
    try: kq = soat_dd(json.loads(f.read_text(encoding='utf8')))
    except Exception as ex: print(f'DỪNG: đọc hỏng {f} ({type(ex).__name__}: {ex})'); return 2
    for m, s in kq: print(f'{m:8} {s}')
    nl = sum(m == 'LỖI' for m, _ in kq); nc = sum(m == 'CHƯA ĐO' for m, _ in kq)
    print(f"soát dễ dựng: {nl} LỖI, {nc} CHƯA ĐO — {'TRƯỢT' if nl else 'CHƯA ĐẠT' if nc else 'ĐẠT'}")
    return 1 if nl else 3 if nc else 0


if __name__ == '__main__': sys.exit(main())
