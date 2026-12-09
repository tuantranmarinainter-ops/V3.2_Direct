"""Máy soát lời chung (dải 1, khâu 1.1). CHỈ ĐỌC <tập>/tap/nguon/truyen.json, không sửa gì.
  python -I -X utf8 -B tools/phim/soat_loi.py --tap <tập> [--chi-bao] [--ra FILE.json]
Đo theo trang M1 (thẻ Máy soát) và KICH_BAN.md mục 5 (KB-120, KB-078): 60–180 giây; số tiếng = giây × tốc độ ± 5%; câu dài nhất ≤ 22;
câu 1 ≤ 20 tiếng và xong trước giây 5; trung bình 13–15 tiếng/câu; từ nối 2,9–4,2/100 tiếng; đủ 11 nhịp đúng thứ tự; câu lật (câu đầu
nhịp 8) ở 52–72%; cảm xúc chênh ≥ 8; số gài theo giây, gài/trả đúng nguyên văn; không trùng 6 tiếng liền với mẫu và tập nhà;
không địa danh thật, không tự đặt tên nơi chốn + mở "Ở cái xứ/làng… này" (LO-148), M1 vai TOI tên Gà + tự xưng (thay TR-108); KB-VR1; chống chép 37 bài Rô (M5); luật dễ dựng DD-1…10 qua soat_de_dung.py (TR-109);
kèm kiem_nhanh của quy_trinh_v42/skill/chay.py; có b1/bang_duyet_thoai.json thì so lời giữ y nguyên. Đo không được thì ghi CHƯA ĐO, không giả ĐẠT.
Thoát: 0 sạch · 1 còn LỖI, hoặc lời lệch bảng duyệt thoại (lệch bảng chặn cả khi --chi-bao) · 2 thiếu truyen.json hoặc đọc hỏng ·
3 không LỖI nhưng còn CHƯA ĐO. --chi-bao (kiểu có sẵn, giữ y nguyên lời): LỖI thường chỉ báo, thoát 0.
Dòng cuối luôn: "soát lời: N LỖI, M CHƯA ĐO — ĐẠT|CHƯA ĐẠT|TRƯỢT"."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, GOC
import argparse, json, re, sys

NOI = r'\b(vì|nên|nhưng|thế là|vậy là|cho đến khi|đến khi|khi|để|nếu|bởi|hóa ra|thế nhưng|vậy mà|rồi|và)\b'
MAU = GOC / 'quy_trinh_v42/script_dna/Script_DNA_Handoff_v0.3/data/script_dna_data.json'
tu = lambda s: re.findall(r'\w+', s.replace('*', ''))

# ---- M1–M6 (04/12/2026, hội đồng vibe Rô): tên Gà, luật thế giới KB-VR1, chống chép 37 bài Rô, chỉ báo ----
def _w(*ds): return r'(?<!\w)(?:' + '|'.join(ds) + r')(?!\w)'
_SO = re.compile(r'\d|' + _w('hai', 'ba', 'bốn', 'sáu', 'bảy', 'tám', 'chín', 'mười', 'trăm', 'nghìn', 'ngàn', 'triệu'), re.I)   # KHÔNG tính "một"
_GIA_DINH = re.compile(_w('ngoại', r'nội(?!\s+(?:dung|bộ|thất|thành|tâm|tạng))', 'ông bà', 'nhà tôi', 'nhà ngoại', 'nhà nội'), re.I)
_TU_XUNG = re.compile(r'(?:[Tt]ên tôi là|[Tt]ôi tên là|[Tt]ôi tên|[Tt]ôi là|[Gg]ọi tôi là)\s+(\w+)')
_BAI_HOC = re.compile(_w('bài học', 'học được', 'hiểu ra rằng', 'từ đó tôi', 'đáng giá'), re.I)
_MOC_GIO = re.compile(_w('giờ', 'ngày', 'đêm', 'năm', 'tuần', 'phút', 'tiếng', 'nửa đêm', 'hoàng hôn', 'bình minh', 'sinh nhật', 'trước khi', 'hạn'), re.I)
_PHUONG_NGU = re.compile(_w('hổng', 'nghen', 'chớ', 'má', 'mày'), re.I)
_TEN_RO = ('Ro', 'Rô', 'Row', 'Rose', 'Boomerang')
_HU = set('tôi là và này có của một thì đã không cái những các cho được ở mà với người nó đó khi nên rồi cũng để ra vào lại đi thế như ai nào gì sao mới còn chỉ cả mọi bị bằng trên dưới trong ngoài đến từ về'.split())
_RO = {}


def _nap_ro():
    """37 bài Rô: (danh sách lời từng bài, tập tên cấm). Nạp một lần."""
    if _RO: return _RO['loi'], _RO['ten']
    loi, ten = [], set(_TEN_RO)
    chung = {'Tôi', 'Bố', 'Mẹ', 'Bà', 'Ông', 'Người', 'Bạn', 'Một', 'Thật', 'Hạt', 'Cả', 'Ba', 'Sáu', 'Giáo', 'Dân', 'Lính', 'Tính', 'Chất', 'Gấu', 'Hoa', 'Mai', 'Lan', 'Nam', 'Lý', 'Tư', 'Anh', 'Chị', 'Cô', 'Chú', 'Bác', 'Em', 'Nhờn', 'Bự', 'Bình', 'Thanh', 'Tâm', 'Sơn', 'Hùng', 'Minh', 'Linh', 'Phú', 'Tú', 'Na'}   # từ thường / tên quá phổ thông: không cấm riêng
    for f in sorted((GOC / 'tools/phim/mau_de_dung/ro').glob('*.json')):
        d = json.loads(f.read_text(encoding='utf8'))
        loi.append(' '.join(str(x[3]).replace('*', '') for x in d.get('cau') or []))
        for v in d.get('vai') or []:
            for m in re.findall(r'(?<!\w)\w+', str(v.get('ten', '') if isinstance(v, dict) else v)):
                if m[0].isupper() and len(m) > 1 and m not in chung: ten.add(m)
    _RO['loi'], _RO['ten'] = loi, ten
    return loi, ten


def kiem_vai_toi(vai, nguon='truyen.json'):
    """M1: vai ma=="TOI" phải ten=="Gà". Trả danh sách thông báo lỗi (rỗng = đạt)."""
    return [f'{nguon}: vai TOI tên "{v.get("ten")}" ≠ "Gà" (M1)' for v in vai or [] if isinstance(v, dict) and v.get('ma') == 'TOI' and v.get('ten') != 'Gà']


def tu_xung(c):
    """M1: các lần tự xưng "tôi là/tên tôi là/tôi tên (là)/gọi tôi là X" (X viết hoa) → [(câu, nhịp, X)]."""
    return [(q['n'], q['nhip'], m.group(1)) for q in c for m in _TU_XUNG.finditer(q['loi']) if m.group(1)[0].isupper()]


def kb_vr1(c):
    """M4 (KB-VR1): 3 phép thử thế giới. Trả [(tên, trượt?, ghi chú)]."""
    v1 = [q['n'] for q in c[:3] if _GIA_DINH.search(q['loi'])]
    v2 = any(_SO.search(q['loi']) for q in c if q['nhip'] <= 2)
    n3 = len(re.findall(r'\w+', c[-1]['loi'])) if c else 0
    return [('V1 câu 1–3 không nhắc ngoại/nội/ông bà/nhà tôi', bool(v1), f'câu {v1}' if v1 else ''),
            ('V2 nhịp 1–2 có ≥1 câu chứa số', not v2, ''),
            ('V3 câu cuối ≤ 16 tiếng', n3 > 16, f'{n3} tiếng' if n3 > 16 else '')]


def chong_chep_ro(c):
    """M5: (6-gram trùng bài Rô, 5-gram trùng bài Rô không chỉ hư từ, tên cấm lọt)."""
    loi, ten = _nap_ro()
    def ng(s, n):
        w = [a.lower() for a in re.findall(r'\w+', s.replace('*', ''))]
        return {tuple(w[i:i + n]) for i in range(len(w) - n + 1)}
    r6, r5 = set(), set()
    for l in loi: r6 |= ng(l, 6); r5 |= ng(l, 5)
    mine = ' '.join(q['loi'] for q in c)
    g6 = sorted(' '.join(x) for x in ng(mine, 6) & r6)
    g5 = sorted(' '.join(x) for x in ng(mine, 5) & r5 if not all(a in _HU for a in x) and ' '.join(x) not in ' '.join(g6))
    g5 = [x for x in g5 if not any(x in y for y in g6)]
    lot = set()
    for q in c:
        t = q['loi']
        for m in ten:
            if m in _TEN_RO: hit = re.search(_w(re.escape(m)), t)
            else: hit = re.search(r'[Tt]ôi là\s+' + re.escape(m) + r'(?!\w)', t) or re.search(r'(?<=[\w,;:])\s' + re.escape(m) + r'(?!\w)', t)   # tên vai khác: chỉ khi viết hoa giữa câu hoặc sau "tôi là"
            if hit: lot.add(f"{m} (câu {q['n']})")
    lot = sorted(lot)
    return g6, g5, lot


def chi_bao_m6(c):
    """M6: các chỉ báo (không tính LỖI)."""
    cb = []
    if _BAI_HOC.search(c[-1]['loi']): cb.append('câu cuối có từ bài học')
    if _MOC_GIO.search(' '.join(q['loi'] for q in c if 3 <= q['nhip'] <= 6)): cb.append('có mốc giờ/hạn ở nhịp 3–6')
    ns = sum(bool(_SO.search(q['loi'])) for q in c)
    if ns >= 8: cb.append(f'{ns} câu có số (≥ 8)')
    pn = sorted({m.group(0).lower() for q in c for m in _PHUONG_NGU.finditer(q['loi'])})
    if pn: cb.append('từ phương ngữ: ' + ', '.join(pn))
    return cb


# ---- X1–X10 (04/12/2026, hội đồng 13 xương cá, DE_XUAT.md G7): CHỈ BÁO, không bao giờ LỖI / CHƯA ĐO ----
_XUONG_BAT_BUOC = ('01', '02', '03', '05', '06', '07', '08', '09', '11', '12', '13')
_HE_QUA = re.compile(_w('mất', 'biến mất', 'hoá', 'hóa', 'tan', 'vĩnh viễn', 'đắt', 'không bao giờ'), re.I)
_HIEN_TUONG = re.compile(_w('sương', 'bão', 'lũ', 'lốc', 'động đất', 'cháy', 'mưa đá', 'nước dâng'), re.I)
_BAN_SAO = ('lớp 1', 'lớp một', 'dã ngoại', 'thứ sáu', 'xe buýt', 'con dốc', 'hồ nước')


def doc_xuong(xg):
    """Khoá `xuong` -> ({'01': [(đầu, cuối), ...]}, {'04': lý do}). Sai khuôn thì ném ValueError."""
    if not isinstance(xg, dict): raise ValueError('xuong phải là từ điển')
    kh, bo = {}, {}
    for key, v in xg.items():
        if re.fullmatch(r'bo_\d\d', str(key)): bo[str(key)[3:]] = v; continue
        if not re.fullmatch(r'\d\d', str(key)): continue
        kh[str(key)] = sorted((int(a), int(b)) for a, b in v)
        if any(a > b for a, b in kh[str(key)]): raise ValueError(f'xương {key} có khúc đầu > cuối')
    return kh, bo


def kiem_xuong(T, c, t):
    """X1–X10: trả [(đạt?, 'Xn …')]. Chỉ báo. Không có khoá `xuong` -> đúng một dòng 'chưa có khoá xuong'."""
    if 'xuong' not in T: return [(False, 'xương: chưa có khoá xuong trong truyen.json, bỏ qua X1–X10')]
    kh, bo = doc_xuong(T['xuong'])
    Q = {q['n']: q for q in c}; ns = sorted(Q); t = t or 1.0
    xo = {}; chong = set()
    for ma, ks in kh.items():
        for a, b in ks:
            for n in range(a, b + 1):
                if n in xo and xo[n] != ma: chong.add(n)
                xo[n] = ma
    dau = lambda ma: kh[ma][0][0]; cuoi = lambda ma: kh[ma][-1][1]
    dem = lambda ma: sum(b - a + 1 for a, b in kh.get(ma, []))
    pc = lambda n: Q[n]['t0'] / t if n in Q else 0.0
    out = []
    def r(ten, loi): out.append((not loi, f'{ten} ' + ('; '.join(loi) if loi else 'đạt')))
    # X1
    l = [f'thiếu xương {m}' for m in _XUONG_BAT_BUOC if m not in kh]
    if '04' not in kh and '04' not in bo: l.append('thiếu xương 04 mà không có bo_04')
    l += [f'câu {n} chưa thuộc xương nào' for n in ns if n not in xo][:5] + [f'câu {n} thuộc hai xương' for n in sorted(chong)][:5]
    r('X1 đủ xương, mọi câu thuộc đúng một xương:', l)
    # X2
    l = []
    if kh.get('01') and ns and not any(a <= ns[0] <= b for a, b in kh['01']): l.append('01 không chứa câu đầu')
    if kh.get('13') and ns and not any(a <= ns[-1] <= b for a, b in kh['13']): l.append('13 không chứa câu cuối')
    if '06' in kh and '07' in kh and dau('06') >= dau('07'): l.append('06 không bắt đầu trước 07')
    if '08' in kh and '09' in kh and kh['08'][-1][0] >= dau('09'): l.append('khúc cuối 08 không trước 09')
    if '10' in kh and '09' in kh and dau('10') <= cuoi('09'): l.append('10 không sau câu cuối 09')
    if '10' in kh and '11' in kh and cuoi('10') >= dau('11'): l.append('10 không trước câu đầu 11')
    if '12' in kh and '11' in kh and dau('12') <= cuoi('11'): l.append('12 không sau câu cuối 11')
    l += [f'{m} có {len(k)} khúc (≤ 2)' for m, k in sorted(kh.items()) if len(k) > 2]
    for m, k in sorted(kh.items()):
        if len(k) < 2: continue
        for m2, k2 in sorted(kh.items()):
            if m2 != m and {m, m2} != {'07', '08'} and any(k[0][1] < a and b < k[-1][0] for a, b in k2): l.append(f'{m} và {m2} đan nhau (chỉ 07/08 được)')
    r('X2 thứ tự xương:', l)
    # X3
    l = []
    for m, ok, mo in (('01', lambda x: x <= 2, '≤ 2'), ('02', lambda x: x >= 3, '≥ 3'), ('03', lambda x: x >= 3, '≥ 3'), ('05', lambda x: x <= 5, '≤ 5'),
                      ('08', lambda x: x >= 2, '≥ 2'), ('10', lambda x: x <= 2, '≤ 2'), ('11', lambda x: 4 <= x <= 9, '4–9'), ('12', lambda x: x <= 4, '≤ 4'), ('13', lambda x: 2 <= x <= 5, '2–5')):
        if m in kh and not ok(dem(m)): l.append(f'{m} có {dem(m)} câu (cần {mo})')
    mo_cuoi = [cuoi(m) for m in ('01', '02', '03', '04', '05') if m in kh and cuoi(m) in Q]
    if mo_cuoi:
        p = Q[max(mo_cuoi)]['t1'] / t
        if not .25 <= p <= .45: l.append(f'Mở kết thúc ở {p:.0%} (25–45%)')
    if '06' in kh and not pc(dau('06')) < .5: l.append(f'06 bắt đầu ở {pc(dau("06")):.0%} (< 50%)')
    ket = [dau(m) for m in ('12', '13') if m in kh and dau(m) in Q]
    if ket:
        p = 1 - pc(min(ket))
        if not .07 <= p <= .20: l.append(f'Kết (12–13) chiếm {p:.0%} (7–20%)')
    r('X3 số câu và tỉ lệ:', l)
    # X4
    c8 = next((q['n'] for q in c if q['nhip'] == 8), None)
    r('X4 câu đầu nhịp 8 = câu đầu khúc cuối của 08:', [] if '08' not in kh or c8 == kh['08'][-1][0] else [f'câu đầu nhịp 8 là {c8}, khúc cuối 08 mở ở câu {kh["08"][-1][0]}'])
    # X5
    g = [x for x in (T.get('gai') or []) if isinstance(x, dict)]; l = []
    def so(x, k):
        try: return int(x[k])
        except (KeyError, ValueError, TypeError): return None
    for m in ('02', '03', '05', '04'):
        if m in kh and not any(xo.get(so(x, 'gai')) == m for x in g): l.append(f'xương {m} không có câu gài')
    if not any(xo.get(so(x, 'gai')) in ('02', '03') and xo.get(so(x, 'tra')) == '11' for x in g): l.append('không có dây gài ở 02–03 trả trong 11')
    if not any(xo.get(so(x, 'kich_hoat')) == '08' for x in g): l.append('không có dây kích hoạt trong 08')
    if not any(xo.get(so(x, 'tra')) == '13' for x in g): l.append('không có dây trả trong 13')
    for x in g:
        a, b = so(x, 'gai'), so(x, 'tra')
        if a in Q and b in Q and xo.get(b) in ('08', '11', '13') and pc(b) - pc(a) < .25: l.append(f'dây {x.get("id")} cách {pc(b) - pc(a):.0%} (≥ 25%)')
        if isinstance(x.get('nghia_moi'), str) and ' thành ' not in x['nghia_moi']: l.append(f'dây {x.get("id")} nghia_moi thiếu chữ "thành"')
    r('X5 dây theo xương:', l)
    # X6
    l = []
    if '06' in kh:
        nan = next((q for n, q in sorted(Q.items()) if xo.get(n) == '06' and _SO.search(q['loi'])), None)
        if nan is None: l.append('06 không có câu chứa con số')
        elif '12' in kh:
            t12 = ' '.join(Q[n]['loi'].lower() for n in ns if xo.get(n) == '12')
            if not any(m.lower() in t12 for m in _SO.findall(nan['loi'])): l.append(f'số ở câu {nan["n"]} không xuất hiện lại trong 12')
    hs = [n for n in ns if xo.get(n) == '11' and re.search(r'hôm sau|về sau', Q[n]['loi'], re.I)]
    if hs: l.append(f'xương 11 có "hôm sau/về sau" (câu {hs[0]})')
    dao = [so(x, 'tra') for x in g if x.get('nghia_moi')]
    if dao and ns and ns[-1] not in dao: l.append('câu trả của dây đảo không phải câu cuối bài')
    r('X6 con số, đảo:', l)
    # X7
    dich = T.get('dich') or []; dich = [dich] if isinstance(dich, str) else [str(d) for d in dich]
    mg = [n for n in ns if xo.get(n) in ('06', '07', '08', '09', '10') and (_MOC_GIO.search(Q[n]['loi']) or any(d.lower() in Q[n]['loi'].lower() for d in dich))]
    r('X7 đồng hồ:', [] if len(mg) >= 2 else [f'chỉ {len(mg)} câu trong 06–10 có mốc giờ/hạn (≥ 2)'])
    # X8
    l = []
    if not any(_HE_QUA.search(q['loi']) for q in c[:3]): l.append('câu 1–3 không có chữ hệ quả')
    ng = [n for n in ns if xo.get(n) == '02' and re.search(_w('tôi'), Q[n]['loi'], re.I)]
    if ng: l.append(f'xương 02 có "tôi" (câu {ng[0]})')
    r('X8 hệ quả ở đầu, 02 không "tôi":', l)
    # X9
    allt = ' '.join(q['loi'].lower() for q in c); trung = [x for x in _BAN_SAO if x in allt]
    r('X9 bản sao tình huống:', [f'có {len(trung)} cụm bài mẫu ({", ".join(trung)}), ≥ 3 là sao chép'] if len(trung) >= 3 else [])
    # X10
    l = []
    if '05' in kh:
        sau = [(n, m.group(0)) for n in ns if n > cuoi('05') for m in [_HIEN_TUONG.search(Q[n]['loi'])] if m]
        truoc = {m.group(0).lower() for n in ns if n <= cuoi('05') for m in _HIEN_TUONG.finditer(Q[n]['loi'])}
        l = sorted({f'"{w}" lần đầu ở câu {n}' for n, w in sau if w.lower() not in truoc})[:5]
    r('X10 hiện tượng mới sau xương 05:', l)
    return out


def soat(T):
    kq = []
    def k(ok, s): kq.append(['ĐẠT' if ok else 'LỖI', s])
    def chua(s): kq.append(['CHƯA ĐO', s])
    def bao(s): kq.append(['CHỈ BÁO', s])
    c = []
    for i, x in enumerate(T.get('cau') or [], 1):
        try: c.append(dict(n=int(x[0]), nhip=int(x[1]), cx=x[2], loi=str(x[3]).replace('*', '')))
        except (IndexError, ValueError, TypeError, KeyError): k(False, f'cau dòng {i} sai khuôn [số, nhịp, cảm xúc, lời]: {str(x)[:60]}')
    if not c: k(False, 'cau rỗng: không có câu nào đọc được'); return kq, 0.0
    try: toc = float(str(T.get('toc_do') or 4.9).replace(',', '.'))
    except ValueError: chua(f'toc_do "{T.get("toc_do")}" không phải số: dùng 4,9'); toc = 4.9
    giay = T.get('giay')
    if isinstance(giay, str):
        try: giay = float(giay.replace(',', '.'))
        except ValueError: pass
    t = 0.0
    for q in c: q['t0'] = t; t += len(tu(q['loi'])) / toc; q['t1'] = t
    tong = sum(len(tu(q['loi'])) for q in c)
    if not isinstance(giay, (int, float)): chua('truyen.json thiếu "giay": không đo được số tiếng, số gài'); giay = None
    else:
        k(60 <= giay <= 180, f'dài {giay} giây (máy nhận 60–180)')
        can = giay * toc; k(abs(tong - can) <= .05 * can, f'{tong} tiếng (cần {can * .95:.0f}–{can * 1.05:.0f} cho {giay} giây × {toc})')
    dai = max(c, key=lambda q: len(tu(q['loi'])))
    k(len(tu(dai['loi'])) <= 22, f"câu dài nhất {len(tu(dai['loi']))} tiếng (≤ 22) [câu {dai['n']}]")
    k(len(tu(c[0]['loi'])) <= 20, f"câu 1 dài {len(tu(c[0]['loi']))} tiếng (≤ 20)"); k(c[0]['t1'] <= 5, f"câu 1 xong giây {c[0]['t1']:.1f} (≤ 5)")
    ca = ' '.join(q['loi'] for q in c)
    CL = [y for y in re.split(r'[.!?…][”"]?\s+', ca) if tu(y)]
    k(13 <= tong / len(CL) <= 15, f'trung bình {tong / len(CL):.1f} tiếng/câu (13–15)')
    nr = len(re.findall(NOI, ca.lower())) / tong * 100; k(2.9 <= nr <= 4.2, f'từ nối {nr:.1f}/100 tiếng (2,9–4,2)')
    nh = [q['nhip'] for q in c]; k(set(nh) == set(range(1, 12)) and nh == sorted(nh), 'đủ 11 nhịp, đúng thứ tự')
    la = next((q for q in c if q['nhip'] == 8), None)
    if la: k(.52 <= la['t0'] / t <= .72, f"câu lật {la['n']} (câu đầu nhịp 8) ở {la['t0'] / t:.0%} (52–72%)")
    else: k(False, 'câu lật: không có câu nào ở nhịp 8')
    e = [q['cx'] for q in c]
    if all(isinstance(x, (int, float)) for x in e): k(max(e) - min(e) >= 8, f'cảm xúc chênh {max(e) - min(e)} (≥ 8, người viết tự khai)')
    else: chua('cảm xúc: cột 3 của cau không phải số')
    # LO-148: không địa danh thật, câu nêu luật mở bằng "Ở cái xứ/làng/vùng đất này…"; TR-108: nhịp 2 có "Tôi tên là …"
    try:
        DD = [x.strip() for x in (GOC / 'tools/phim/dia_danh_that.txt').read_text(encoding='utf8').splitlines() if x.strip() and not x.startswith('#')]
        thay = sorted({f"{d} (câu {q['n']})" for q in c for d in DD if re.search(r'(?<!\w)' + re.escape(d) + r'(?!\w)', q['loi'])})
        k(not thay, 'không địa danh thật (LO-148)' + (': ' + '; '.join(thay[:8]) if thay else ''))
    except OSError: chua('địa danh thật: thiếu tools/phim/dia_danh_that.txt')
    # LO-148 (04/12): không tự đặt tên riêng cho nơi chốn: danh từ nơi chốn + từ viết hoa không phải tên vai → LỖI
    ten_vai = {str(v.get('ten') if isinstance(v, dict) else v).split()[0].lower() for v in (T.get('vai') or []) if v}
    ten_vai |= {m.lower() for q in c for m in re.findall(r'[Tt]ôi tên (?:là\s+)?(\w+)', q['loi'])}
    NOI_CHON = r'(?<!\w)(?:[Đđ]ảo|[Bb]ến|[Hh]òn|[Cc]ồn|[Ll]àng|[Xx]óm|[Cc]hợ|[Ss]ông|[Nn]úi|[Xx]ứ|[Pp]hố|[Tt]hị trấn|[Vv]ịnh|[Mm]ũi|[Đđ]ồi|[Ss]uối|[Hh]ồ|[Đđ]èo|[Bb]ãi)\s+([A-ZÀ-Ỹ]\w*(?:\s+[A-ZÀ-Ỹ]\w*)?)'
    bia = sorted({f"{m.group(0)} (câu {q['n']})" for q in c for m in re.finditer(NOI_CHON, q['loi']) if m.group(1)[0].isupper() and m.group(1).split()[0].lower() not in ten_vai})
    k(not bia, 'không tự đặt tên riêng cho nơi chốn (LO-148)' + (': ' + '; '.join(bia[:8]) if bia else ''))
    MO = r'^\W*ở\s+(cái\s+)?(xứ|làng|vùng đất|vùng|xóm|thị trấn|bến|đảo|phố|miền|hòn đảo|thành phố|cái chợ|chợ|thế giới|trường|ngôi trường|ngôi làng|vương quốc|nơi)\b[^.!?]*\bnày\b'
    mo = [q['n'] for q in c[:2] if re.search(MO, q['loi'].lower())]
    k(bool(mo), 'câu nêu luật (câu 1, kiểu B thì câu 2) mở bằng "Ở cái xứ / làng / thế giới / trường / vương quốc … này" (LO-148)' + ('' if mo else f": câu 1 là \"{c[0]['loi'][:40]}…\""))
    # M1 (04/12): vai TOI tên Gà; tự xưng khác Gà → LỖI; tự xưng Gà ở nhịp > 3 → LỖI; không bắt buộc tự xưng (thay TR-108)
    bt = kiem_vai_toi(T.get('vai'))
    k(not bt, 'M1 vai TOI tên "Gà" trong truyen.json' + (': ' + '; '.join(bt) if bt else ''))
    tx = tu_xung(c); sai = [f"{x} (câu {n})" for n, _, x in tx if x != 'Gà']; muon = [f'câu {n} nhịp {h}' for n, h, x in tx if x == 'Gà' and h > 3]
    k(not sai, 'M1 tự xưng chỉ được là Gà' + (': ' + '; '.join(sai) if sai else ''))
    k(not muon, 'M1 tự xưng tên Gà chỉ ở nhịp 1–3' + (': ' + '; '.join(muon) if muon else ''))
    D = {q['n']: q['loi'].lower() for q in c}; g = T.get('gai') or []
    if not isinstance(g, list): k(False, '"gai" phải là danh sách'); g = []
    if giay is None: chua('số gài: thiếu "giay"')
    else:
        toi = 4 + max(0, int((giay - 90) // 30))   # cùng công thức doc.so_gai (quy_trinh_v42/skill/may/doc.py), KB-078
        k(len(g) >= toi, f'{len(g)} chi tiết gài (cần ≥ {toi} cho {giay:.0f} giây, KB-078)')
    for x in g:
        if not isinstance(x, dict): k(False, f'gài sai khuôn (không phải dict): {str(x)[:60]}'); continue
        try: ok = int(x['gai']) < int(x['kich_hoat']) <= int(x['tra']) and str(x['tu_gai']).lower() in D[int(x['gai'])] and str(x['tu_tra']).lower() in D[int(x['tra'])]
        except (KeyError, ValueError, TypeError): ok = False
        k(ok, f"gài {x.get('id')} \"{x.get('tu_gai')}\" câu {x.get('gai')} → trả câu {x.get('tra')}, đúng nguyên văn")
    M = {}
    def them(s, n):
        w = [a.lower() for a in tu(s)]
        for i in range(len(w) - 5): M[tuple(w[i:i + 6])] = n
    goc_ban = TAP.name[:-4] if TAP.name.endswith('_thu') else None   # bản chép logs/thu_skill/<tên>_thu: bỏ cả tập gốc
    nha = [p for p in list(GOC.glob('*/b1/bang_duyet_thoai.json')) + list(GOC.glob('quy_trinh_hop_nhat/thu_vai/*/b1/bang_duyet_thoai.json'))
           if TAP not in p.parents and p.parts[-3] != goc_ban]
    try:
        for s in json.loads(MAU.read_text(encoding='utf8'))['stories']: them(' '.join(x['text'] for x in s['cues']), 'mẫu')
        for p in nha: them(' '.join(x['loi'] for x in json.loads(p.read_text(encoding='utf8'))['cau']), p.parts[-3])
        w = [a.lower() for q in c for a in tu(q['loi'])]; tr = sorted({' '.join(w[i:i + 6]) for i in range(len(w) - 5) if tuple(w[i:i + 6]) in M})
        k(not tr, f"không trùng 6 tiếng liền với mẫu và {len(nha)} tập nhà {('; '.join(tr[:5])) if tr else ''}".rstrip())
    except Exception as ex: chua(f'trùng 6 tiếng: không đọc được mẫu ({type(ex).__name__})')
    vr = kb_vr1(c); tr = [t for t, x, _ in vr if x]
    ghi = '; '.join(f'{t}{": " + g if g else ""}' for t, x, g in vr if x)
    if len(tr) >= 2: k(False, f'KB-VR1 luật thế giới: trượt {len(tr)}/3 → {ghi}')
    elif tr: bao(f'KB-VR1 luật thế giới: trượt 1/3 → {ghi}')
    else: k(True, 'KB-VR1 luật thế giới: qua 3/3')
    try:
        g6, g5, lot = chong_chep_ro(c)
        k(not g6, f'không trùng 6 tiếng liền với 37 bài Rô (M5)' + (': ' + '; '.join(g6[:5]) if g6 else ''))
        if g5: bao('trùng 5 tiếng liền với bài Rô (M5): ' + '; '.join(g5[:5]))
        k(not lot, 'không dùng tên Ro/Rô/Row/Rose/Boomerang hay tên vai của 37 bài Rô (M5)' + (': ' + '; '.join(lot[:6]) if lot else ''))
    except Exception as ex: chua(f'chống chép 37 bài Rô: không đọc được ({type(ex).__name__}: {ex})')
    for x in chi_bao_m6(c): bao('M6 ' + x)
    try:   # X1–X10: chỉ báo, không đổi mã thoát
        for ok, s in kiem_xuong(T, c, t): kq.append(['ĐẠT' if ok and 'chưa có khoá' not in s else 'CHỈ BÁO', s])
    except Exception as ex: bao(f'xương X1–X10: không đọc được khoá xuong ({type(ex).__name__}: {ex})')
    bd = TAP / 'b1/bang_duyet_thoai.json'
    if bd.exists():
        try:
            B = [str(x['loi']).replace('*', '').strip() for x in json.loads(bd.read_text(encoding='utf8'))['cau']]
            lech = [q['n'] for q, b in zip(c, B) if q['loi'].strip() != b] + ([f'số câu {len(c)}≠{len(B)}'] if len(c) != len(B) else [])
            kq.append(['LỆCH BẢNG' if lech else 'ĐẠT', 'lời giữ y nguyên b1/bang_duyet_thoai.json' + (f" (lệch câu {', '.join(map(str, lech[:10]))})" if lech else '')])
        except Exception as ex: chua(f'so với bang_duyet_thoai.json: đọc hỏng ({type(ex).__name__})')
    try:   # luật dễ dựng DD-1…DD-10 (TR-109, LB-114)
        from soat_de_dung import soat_dd
        kq += soat_dd(T)
    except Exception as ex: chua(f'dễ dựng (soat_de_dung.py) không chạy được ({type(ex).__name__}: {ex})')
    if not T.get('vat'): chua('kiem_nhanh (chay.py): truyen.json không có "vat"')
    else:
        try:
            sys.path[:0] = [str(GOC / 'quy_trinh_v42/skill'), str(GOC / 'quy_trinh_v42/skill/may')]
            import chay
            L = chay.kiem_nhanh(T, T['vat'])
            k(not L, 'kiem_nhanh (chay.py): ' + ('ĐẠT' if not L else f'{len(L)} lỗi: ' + ' | '.join(map(str, L[:8]))))
        except Exception as ex: chua(f'kiem_nhanh (chay.py) không nhận bài ({type(ex).__name__}: {ex})')
    return kq, t


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--chi-bao', action='store_true'); ap.add_argument('--ra'); a = ap.parse_args()
    f = TAP / 'tap/nguon/truyen.json'
    if not f.exists(): print(f'DỪNG: không có {f}'); return 2
    try:
        T = json.loads(f.read_text(encoding='utf8')); kq, t = soat(T)
        hs = TAP / 'nguon/ho_so.json'   # M1: hồ sơ vai cũng phải có TOI tên Gà
        if hs.exists():
            bt = kiem_vai_toi(json.loads(hs.read_text(encoding='utf8')), 'nguon/ho_so.json')
            kq.append(['LỖI' if bt else 'ĐẠT', 'M1 vai TOI tên "Gà" trong nguon/ho_so.json' + (': ' + '; '.join(bt) if bt else '')])
    except Exception as ex: print(f'DỪNG: đọc hỏng {f} ({type(ex).__name__}: {ex})'); return 2
    for m, s in kq: print(f'{m:8} {s}')
    nl = sum(m == 'LỖI' for m, _ in kq); nc = sum(m == 'CHƯA ĐO' for m, _ in kq); lb = any(m == 'LỆCH BẢNG' for m, _ in kq)
    if a.ra: pathlib_ra = _pl.Path(a.ra); pathlib_ra.write_text(json.dumps(dict(kq=kq, giay_uoc=round(t, 1)), ensure_ascii=False, indent=1), encoding='utf8')
    if a.chi_bao: print('(chỉ báo: kiểu có sẵn giữ y nguyên lời, không sửa)')
    print(f"soát lời: {nl} LỖI, {nc} CHƯA ĐO{', LỆCH BẢNG DUYỆT THOẠI' if lb else ''} — {'TRƯỢT' if nl or lb else 'CHƯA ĐẠT' if nc else 'ĐẠT'}")
    if lb: return 1                      # lời chép sai bảng: luôn chặn, kể cả --chi-bao
    if a.chi_bao: return 0
    return 1 if nl else 3 if nc else 0


if __name__ == '__main__': sys.exit(main())
