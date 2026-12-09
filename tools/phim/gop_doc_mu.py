"""Gộp phiếu đọc mù của 3 người đọc (phiếu 5 bản 3, 04/12/2026) thành 9 dòng CỔNG mỗi bài. CHỈ ĐỌC phiếu, không sửa gì.
  python -I -X utf8 -B tools/phim/gop_doc_mu.py <phiếu1.md> <phiếu2.md> <phiếu3.md> [--json ra.json] [--bai B01,B02] [--nhanh B]
Khuôn phiếu: logs/hoi_dong_luat_de/hieu_chuan/_khuon_ket_qua.md (khối "### <mã>" với L1a, L1b, Hướng, KQ, NGHEN, DEM, NQ, VOLY, CỔNG 1..7).
Luật gộp (HOI_DONG.md mục 3, bước 4):
  C1  trung vị điểm (b) < NGUONG['b'] (điểm = % nếu đoán ĐÚNG/GẦN, 0 nếu SAI); và trung vị số câu đổi nghĩa ≥ 2. Hướng giả và C1a chỉ báo (hiệu chuẩn 04/12: hướng giả làm phim thật trượt 7/10).
  C2  trung vị nghẹn ≥ 7.
  C3, C5  theo đa số phiếu của người đọc.
  C4  CHỈ BÁO (hiệu chuẩn 04/12: 7/10 phim thật qua): trung vị từng số đếm ≤ ngưỡng (gượng ≤ 2, giải thích ≤ 3, cảm xúc ≤ 1, châm ngôn ≤ 1).
  C6  ĐỨT và TRÙNG HỢP GỠ NÚT chỉ tính khi ≥ 2 người cùng nêu (lệch ±1 câu); đạt khi ĐỨT ≤ 1 và gỡ nút = 0. Gây nút chỉ ghi.
  C7  VÔ LÝ chỉ tính khi ≥ 2 người cùng nêu (±1 câu); đạt khi 0.
  C8  VIRAL (bản 3, hội đồng vibe Rô): trung vị L0 ≥ 7; "có thật: KHÔNG" ở ≥ 2/3 người; ≥ 2/3 người nêu câu cười ở nhịp 2 (Cười: …@2) và có dòng Kể.
      Phiếu cũ không có L0 → C8 CHƯA ĐO (không chặn, C2 vẫn chặn). Nhánh B (--nhanh B): C8 chỉ báo.
  C9  KHUNG RÔ (04/12, phiếu khung_ro_10_khoi.md): dòng "KHUNG: ngoai=CÓ; vu_khi=CÓ; hinh=CÓ; tra_gia=CÓ; dao=CÓ".
      Mỗi ý trượt khi ≥ 2/3 người ghi KHÔNG. Có dòng KHUNG thì C9 chặn và C1 hạ chỉ báo (khung Rô cho khán giả biết món,
      không giấu bí mật). Phiếu không có dòng KHUNG → C9 CHƯA ĐO, C1 vẫn chặn. Nhánh B: C9 chỉ báo.
  CX  XƯƠNG CÁ 13 (04/12, khung_xuong_ca_13.md), CHỈ BÁO tới khi hiệu chuẩn: dòng "XUONG: gia_luat=CÓ; …" (9 ý),
      cùng "L1c: … | hiểu=CÓ" và "Cách dễ: … | đã đóng: CÓ". Ý nào ≥ 2/3 người ghi KHÔNG thì báo. Không có → CHƯA ĐO.
Cổng chặn: 1, 2, 3, 5, 6, 7, 8, 9; C2 hạ chỉ báo khi C8 đạt; C1 hạ chỉ báo khi có C9.
Thoát: 0 mọi bài đạt mọi cổng chặn · 1 có bài trượt · 2 đọc hỏng."""
import argparse, json, re, statistics, sys

NGUONG = dict(l0=7, b=60, huong_gia=2, doi_nghia=2, nghen=7, guong=2, giai_thich=3, cam_xuc=1, cham_ngon=1, dut=1, dong_y=2, lech=1)
CHAN = (1, 2, 3, 5, 6, 7)   # C4 chỉ báo
Y_KHUNG = ('ngoai', 'vu_khi', 'hinh', 'tra_gia', 'dao')   # C9 khung Rô
Y_XUONG = ('gia_luat', 'gioi_han', 'khong_luat_moi', 'nhan_ra', 'mot_co_che', 'khong_dau', 'hinh_luc_nguy', 'tu_luat', 'gia_con_lai')   # cổng X, 13 xương, CHỈ BÁO


def _so(s, mac=0):
    m = re.search(r'-?\d+', s or '')
    return int(m.group()) if m else mac


def _cau(s):
    """'12, 30' / '21→22, 31->32' / '-' → danh sách số câu hoặc cặp."""
    s = (s or '').strip()
    if not s or s in '-–—': return []
    ra = []
    for p in re.split(r'[,;]', s):
        n = [int(x) for x in re.findall(r'\d+', p)]
        if len(n) >= 2 and re.search(r'→|->|sang', p): ra.append((n[0], n[1]))
        elif n: ra.append(n[0])
    return ra


def doc_phieu(txt):
    """→ {mã bài: dict}"""
    B = {}
    for khoi in re.split(r'^###\s+', txt, flags=re.M)[1:]:
        dong = khoi.splitlines(); ma = dong[0].strip().split()[0]
        d = dict(ma=ma, cong={})
        for ln in dong[1:]:
            k, _, v = ln.partition(':'); k = k.strip(); v = v.strip()
            if k in ('L1a', 'L1b'):
                cau, _, pt = v.rpartition('|'); d[k] = dict(cau=cau.strip(), pt=_so(pt))
            elif k == 'Hướng': d['huong'] = v
            elif k == 'KQ':
                kv = dict(x.split('=', 1) for x in [y.strip() for y in v.split(';')] if '=' in x)
                d['a'] = kv.get('a', '').upper(); d['b'] = kv.get('b', '').upper()
                d['huong_gia'] = kv.get('huong_gia', '').upper().startswith('C')
                d['doi_nghia'] = _cau(kv.get('doi_nghia', ''))
            elif k == 'NGHEN':
                m = re.search(r'(\d+)\s*/\s*10', v); d['nghen'] = int(m.group(1)) if m else _so(v.split()[-1] if v.split() else '')
            elif k == 'DEM':
                d['dem'] = {x.split('=')[0].strip(): _so(x.split('=')[1]) for x in v.split(';') if '=' in x}
            elif k == 'NQ':
                kv = {x.split('=', 1)[0].strip(): x.split('=', 1)[1] for x in v.split(';') if '=' in x}
                d['dut'] = _cau(kv.get('dut')); d['gay_nut'] = _cau(kv.get('gay_nut')); d['go_nut'] = _cau(kv.get('go_nut'))
            elif k == 'VOLY': d['voly'] = _cau(v)
            elif k == 'L0':
                diem, _, ct = v.partition('|'); d['l0'] = _so(diem, None)
                d['co_that'] = 'KHÔNG' not in ct.upper() if ct.strip() else None
            elif k == 'Cười':
                d['cuoi'] = [] if v.upper().startswith('KH') else [(_so(a), _so(b)) for a, _, b in (x.partition('@') for x in v.split(',')) if b]
            elif k == 'Kể': d['ke'] = v
            elif k == 'XUONG':
                d['xuong'] = {x.split('=', 1)[0].strip(): not x.split('=', 1)[1].strip().upper().startswith('KH') for x in v.split(';') if '=' in x}
            elif k == 'L1c':
                d['l1c_hieu'] = not v.rpartition('=')[2].strip().upper().startswith('KH') if 'hiểu' in v else None
            elif k == 'Cách dễ':
                d['cach_de_dong'] = not v.rpartition(':')[2].strip().upper().startswith('KH') if 'đã đóng' in v else None
            elif k == 'KHUNG':
                d['khung'] = {x.split('=', 1)[0].strip(): not x.split('=', 1)[1].strip().upper().startswith('KH') for x in v.split(';') if '=' in x}
            else:
                m = re.match(r'CỔNG\s*(\d+)', k)
                if m: d['cong'][int(m.group(1))] = v.upper().startswith('ĐẠT')
        B[ma] = d
    return B


def _gan(x, y, lech):
    if isinstance(x, tuple) and isinstance(y, tuple): return abs(x[0] - y[0]) <= lech and abs(x[1] - y[1]) <= lech
    a = x[1] if isinstance(x, tuple) else x; b = y[1] if isinstance(y, tuple) else y
    return abs(a - b) <= lech


def dong_y(ds, n=NGUONG['dong_y'], lech=NGUONG['lech']):
    """ds: danh sách (mỗi người một list mục) → các mục được ≥ n người nêu (gom theo mục của người đầu nêu)."""
    ra = []
    for i, cua in enumerate(ds):
        for x in cua:
            if any(_gan(x, y, lech) for y in ra): continue
            so = 1 + sum(any(_gan(x, y, lech) for y in ds[j]) for j in range(len(ds)) if j != i)
            if so >= n: ra.append(x)
    return ra


def gop(phieu, chan8=True):
    """phieu: list {mã: dict} của từng người đọc → {mã: kết quả}. chan8=False (nhánh B): C8 chỉ báo."""
    ma = sorted(set().union(*phieu))
    KQ = {}
    for m in ma:
        P = [p[m] for p in phieu if m in p]; nn = len(P)
        diem_b = [(x.get('L1b') or {}).get('pt', 0) if x.get('b') in ('ĐÚNG', 'GẦN') else 0 for x in P]
        med_b = statistics.median(diem_b) if diem_b else 100
        hg = sum(bool(x.get('huong_gia')) for x in P)
        dn = statistics.median([len(x.get('doi_nghia') or []) for x in P]) if P else 0
        c1 = med_b < NGUONG['b'] and dn >= NGUONG['doi_nghia']
        a_dung = [x.get('a') for x in P]; med_a = statistics.median([(x.get('L1a') or {}).get('pt', 0) for x in P]) if P else 0
        med_ng = statistics.median([x.get('nghen', 0) for x in P]) if P else 0
        def da_so(c): return sum(bool(x['cong'].get(c)) for x in P) * 2 > nn
        dem = {k: statistics.median([(x.get('dem') or {}).get(k, 0) for x in P]) for k in ('guong', 'giai_thich', 'cam_xuc', 'cham_ngon')} if P else {}
        c4 = all(dem.get(k, 0) <= NGUONG[k] for k in dem)
        dut = dong_y([x.get('dut') or [] for x in P]); go = dong_y([x.get('go_nut') or [] for x in P]); gay = dong_y([x.get('gay_nut') or [] for x in P])
        vl = dong_y([x.get('voly') or [] for x in P])
        l0 = [x['l0'] for x in P if x.get('l0') is not None]
        if l0:
            med_l0 = statistics.median(l0); khong = sum(x.get('co_that') is False for x in P)
            cuoi2 = sum(any(n == 2 for _, n in (x.get('cuoi') or [])) and bool(x.get('ke')) for x in P)
            c8 = med_l0 >= NGUONG['l0'] and khong * 3 >= 2 * nn and cuoi2 * 3 >= 2 * nn
            bc8 = f'L0 trung vị {med_l0:g}/10; có thật KHÔNG {khong}/{nn}; cười nhịp 2 + Kể {cuoi2}/{nn}'
        else: c8, bc8 = None, 'CHƯA ĐO (phiếu không có L0)'
        kh = [x['khung'] for x in P if x.get('khung')]
        if kh:
            hong = [y for y in Y_KHUNG if sum(not k.get(y, True) for k in kh) * 3 >= 2 * nn]
            c9, bc9 = not hong, f"ý trượt (≥2/3 KHÔNG): {', '.join(hong) or '-'}; số phiếu có KHUNG {len(kh)}/{nn}"
        else: c9, bc9 = None, 'CHƯA ĐO (phiếu không có KHUNG)'
        xg = [x['xuong'] for x in P if x.get('xuong')]
        if xg:
            bao = [y for y in Y_XUONG if sum(not k.get(y, True) for k in xg) * 3 >= 2 * nn]
            if sum(x.get('l1c_hieu') is False for x in P) * 3 >= 2 * nn: bao.append('L1c hiểu')
            if sum(x.get('cach_de_dong') is False for x in P) * 3 >= 2 * nn: bao.append('Cách dễ đã đóng')
            cx, bcx = not bao, f"ý báo (≥2/3 KHÔNG): {', '.join(bao) or '-'}; số phiếu có XUONG {len(xg)}/{nn}"
        else: cx, bcx = None, 'CHƯA ĐO (phiếu không có XUONG)'
        cong = {1: c1, 2: med_ng >= NGUONG['nghen'], 3: da_so(3), 4: c4, 5: da_so(5), 6: len(dut) <= NGUONG['dut'] and not go, 7: not vl, 8: c8, 9: c9}
        bc = {1: f"trung vị (b) {med_b:g}% (đoán b: {', '.join(x.get('b') or '?' for x in P)}), hướng giả (chỉ báo) {hg}/{nn}, đổi nghĩa trung vị {dn:g} câu; C1a {', '.join(a or '?' for a in a_dung)} trung vị {med_a:g}%",
              2: f'nghẹn trung vị {med_ng:g}/10', 3: f'đa số {sum(bool(x["cong"].get(3)) for x in P)}/{nn} ĐẠT', 4: ', '.join(f'{k} {v:g}' for k, v in dem.items()),
              5: f'đa số {sum(bool(x["cong"].get(5)) for x in P)}/{nn} ĐẠT', 6: f'ĐỨT đồng ý {dut or "-"}; gỡ nút {go or "-"}; gây nút (chỉ báo) {gay or "-"}', 7: f'VÔ LÝ đồng ý {vl or "-"}', 8: bc8, 9: bc9}
        chan = [c for c in CHAN if not (c == 2 and c8 is True) and not (c == 1 and c9 is not None and chan8)] + ([8] if c8 is not None and chan8 else []) + ([9] if c9 is not None and chan8 else [])
        KQ[m] = dict(nguoi=nn, cong=cong, bang_chung=bc, chan=chan, xuong=cx, bang_chung_xuong=bcx, dat=all(cong[c] for c in chan), med_b=med_b, med_a=med_a)
    return KQ


def main(argv=None):
    ap = argparse.ArgumentParser(); ap.add_argument('phieu', nargs='+'); ap.add_argument('--json'); ap.add_argument('--bai'); ap.add_argument('--nhanh', default='A'); a = ap.parse_args(argv)
    try: phieu = [doc_phieu(open(f, encoding='utf8').read()) for f in a.phieu]
    except Exception as ex: print(f'DỪNG: đọc hỏng ({type(ex).__name__}: {ex})'); return 2
    KQ = gop(phieu, chan8=a.nhanh.upper() != 'B')
    if a.bai: KQ = {k: v for k, v in KQ.items() if k in a.bai.split(',')}
    for m, r in KQ.items():
        print(f"### {m} ({r['nguoi']} người đọc) — {'ĐẠT' if r['dat'] else 'TRƯỢT'}")
        for c in range(1, 10):
            v = r['cong'][c]; print(f"CỔNG {c}{'' if c in r['chan'] else ' (chỉ báo)'}: {'CHƯA ĐO' if v is None else 'ĐẠT' if v else 'TRƯỢT'} · {r['bang_chung'][c]}")
        v = r['xuong']; print(f"CỔNG X (chỉ báo): {'CHƯA ĐO' if v is None else 'ĐẠT' if v else 'BÁO'} · {r['bang_chung_xuong']}")
    tong = {c: sum(bool(r['cong'][c]) for r in KQ.values()) for c in range(1, 10)}
    print('TỔNG: ' + ' · '.join(f'C{c} {tong[c]}/{len(KQ)}' for c in tong) + f" · đủ cổng chặn {sum(r['dat'] for r in KQ.values())}/{len(KQ)}")
    if a.json: open(a.json, 'w', encoding='utf8').write(json.dumps({m: {**r, 'cong': {str(k): v for k, v in r['cong'].items()}, 'bang_chung': {str(k): v for k, v in r['bang_chung'].items()}} for m, r in KQ.items()}, ensure_ascii=False, indent=1))
    return 0 if all(r['dat'] for r in KQ.values()) else 1


if __name__ == '__main__': sys.exit(main())
