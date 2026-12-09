"""Luật máy (property) cho từng khung storyboard, đo bằng điểm ảnh có nhãn (storyboard.nhin_thay). Thay việc Sonnet xem ảnh.
Dùng trong storyboard.dung() để chọn góc máy, và chạy riêng: python -I -X utf8 -B luat_sb.py → kiem/storyboard/luat.json."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC   # code chung: dữ liệu ở thư mục tập TAP
import re
import kiem_anh as KA   # kiểm che mặt bằng ảnh (SM-070)
W, H = 180, 320; N = W * H   # khung dọc 9:16
NGUOI_IT = dict(dac_ta=.03, can=.05, trung=.03, toan=.015, rong=.006)   # toan: giữa trung và rong (SM-141 thêm cỡ toàn)
VAT_IT = dict(dac_ta=.06, can=.05, trung=.015, toan=.008, rong=.003)


def uoc_2d(k, m, add):
    """Ước lượng 2D từ điểm ảnh polygon (storyboard.nhin_thay), dùng ngưỡng SM-070 theo cỡ: cận/trung đầu ≥ 4%/1,0% khung (đầu to hơn mặt nên nới), phần lộ ≥ 90% (cận, trung), 80% (toàn), 70% (rộng).
    Không phải luật chấm: chỉ để diem() xếp hạng góc máy trước khi vẽ ảnh thật."""
    co = k['co']; t = k.get('_thay', {}); toan = k.get('_toan', {})
    if co in ('can', 'trung') and t.get(m + '#dau', 0) / N < (.04 if co == 'can' else .01): add('NANG', 'mat_khuat', f'{m}: đầu/mặt chỉ {t.get(m + "#dau", 0) / N:.1%} khung (ước lượng 2D)')
    lo = dict(can=.9, trung=.9, toan=.8, rong=.7).get(co)
    if lo and toan.get(m) and t.get(m, 0) / toan[m] < lo: add('NANG', 'bi_che', f'{m}: bị che {1 - t.get(m, 0) / toan[m]:.0%} (ước lượng 2D)')


def luat_khung(k):
    """-> [(mức, mã, lời)] cho máy k đã vẽ (k['_thay'], k['_toan'], k['co'], k['ct'])."""
    R = []; t = k.get('_thay', {}); toan = k.get('_toan', {}); co = k['co']; add = lambda mu, ma, l: R.append((mu, ma, l))
    P = [m for m in k['ct'] if not m.startswith('vat:')]; V = [m for m in k['ct'] if m.startswith('vat:')]
    phan = lambda m: t.get(m, 0) / N
    anh = k.get('_anh')   # số đo ảnh ve3d (kiem_anh.do_shot, SM-070): có thì mặt khuất/bị che đo bằng ảnh, không ước lượng
    if anh is not None:
        for r in KA.luat_anh(k, anh): add(*r)
    for m in P:
        if co == 'dac_ta':   # đặc tả người = bàn tay + món cầm
            tay, cam = t.get(m + '#tay', 0) / N, t.get('cam', 0) / N
            if tay + cam < .05: add('NANG', 'tay_khong_ro', f'{m}: tay + món cầm chỉ {tay + cam:.1%} khung (cần ≥ 5%)')
            if tay > .35: add('NANG', 'tay_ao_phu', f'{m}: tay áo phủ {tay:.0%} khung, không đọc ra bàn tay')
            if phan(m) > .6: add('NANG', 'than_phu', f'{m}: người phủ {phan(m):.0%} khung, mảng áo che việc tay làm')
            if 0 < cam < .03: add('NANG', 'mon_nho', f'món cầm chỉ {cam:.1%} khung (cần ≥ 3%)')
        elif phan(m) < NGUOI_IT[co]: add('NANG', 'chu_the_it', f'{m}: thấy {phan(m):.1%} khung (cần ≥ {NGUOI_IT[co]:.0%})')
        if anh is None: uoc_2d(k, m, add)   # chưa có ảnh: ước lượng 2D theo số SM-070 (chỉ để xếp hạng góc máy khi dò; luật thật chạy bằng ảnh ở main)
        h = k.get('_dau', {}).get(m)
        if h is not None and co in ('rong', 'trung') and not re.search(r'lying|xiu|ngoi|sitting|nam|quay_vach', k.get('_anim', {}).get(m, '')) and h < .55 * k.get('_cao', {}).get(m, 5): add('NANG', 'dang_thap', f'{m}: đầu chỉ cao {h:.1f} stud (nằm/cúi sát đất) — kiểm Phân vai')
    for v in V:
        if phan(v) < VAT_IT[co]: add('NANG', 'chu_the_it', f'{v}: thấy {phan(v):.1%} khung (cần ≥ {VAT_IT[co]:.1%})')
        if phan(v) > .55: add('NANG', 'vat_qua_to', f'{v}: phủ {phan(v):.0%} khung, mất hình và mất bối cảnh')
        if toan.get(v) and t.get(v, 0) / toan[v] < .5: add('NANG', 'bi_che', f'{v}: bị che {1 - t.get(v, 0) / toan[v]:.0%}')
    if co in ('dac_ta', 'can', 'trung'):
        chu = set(k['ct']) | ({'cam'} if co == 'dac_ta' or V else set())
        che = any(toan.get(m) and t.get(m, 0) / toan[m] < .85 for m in k['ct'])   # khối cảnh chỉ tính khi thật sự đứng trước chủ thể
        for m, n in t.items():
            if '#' in m or m in chu or (m.startswith('khoi:') and not che and not (V and co in ('dac_ta', 'can') and n / N > .5)): continue   # vật nhỏ trên nền khối to: mất hình
            if n / N > {'dac_ta': .25, 'can': .3}.get(co, .4): add('NANG', 'che_phu', f'{m} phủ {n / N:.0%} khung (không phải chủ thể)')
    return R


VAT_CHOT_MIN = .20   # SM-251: vật chốt phải chiếm ≥ 20% khung 9:16 ở ít nhất 1 shot


def _ten_vat(m):
    """'vat:DONG_LA_V' / 'loa' -> 'dong_la' (khóa so khớp giữa chủ thể ct và sổ đạo cụ)."""
    return re.sub(r'_[VDCGS]$', '', m[4:] if m.startswith('vat:') else m).casefold()


def doc_vat_chot(O):
    """tập vật chốt = vật trong sổ đạo cụ (dao_cu/so_trang_thai.json) có dòng gắn từ đỏ (tu_chu > 0). Không có sổ -> None (CHƯA ĐO)."""
    import json
    f = O / 'dao_cu/so_trang_thai.json'
    if not f.exists(): return None
    try: so = json.loads(f.read_text(encoding='utf8'))
    except Exception: return None
    return {_ten_vat(v) for v, dong in so.items() if any((x.get('tu_chu') or 0) > 0 for x in dong)}


def vat_chot(S, chot):
    """SM-251 (VỪA, cấp tập): mỗi vật chốt có ≥ 1 shot mà vật chiếm ≥ 20% khung. S = [{'s':{'shot'},'q':{'n'},'k':{ct,_thay}}], chot = tập tên vật hoặc None.
    -> [(muc, ma, shot, cau, lời)]; chot rỗng/None hoặc khung không đo được (không shot nào có _thay) = CHUA_DO."""
    if not chot: return [('CHUA_DO', 'vat_chot_do', 0, 0, 'vật chốt: chưa có dữ liệu (sổ đạo cụ không có vật gắn từ đỏ) → CHƯA ĐO')]
    if not any('_thay' in z['k'] for z in S): return [('CHUA_DO', 'vat_chot_do', 0, 0, 'vật chốt: chưa chiếu được khung → CHƯA ĐO')]
    best = {}
    for z in S:
        k = z['k']; t = k.get('_thay') or {}
        for m in k.get('ct', []):
            if not m.startswith('vat:'): continue
            n = _ten_vat(m)
            for c in chot:   # khớp tên vật: bằng nhau hoặc ct là biến thể có đuôi (choi_dung ← choi, dep_cot ← dep)
                if (n == c or n.startswith(c + '_')) and t.get(m, 0) / N > best.get(c, (0, 0, 0))[0]: best[c] = (t.get(m, 0) / N, z['s']['shot'], z['q']['n'])
    R = []
    for v in sorted(chot):
        b = best.get(v)
        if b is None or b[0] < VAT_CHOT_MIN:
            sh, cau = (b[1], b[2]) if b else (0, 0)
            R.append(('VUA', 'vat_chot_nho', sh, cau, f'vật chốt {v}: lớn nhất ' + (f'{b[0]:.0%} khung (shot {b[1]})' if b else 'không là chủ thể shot nào') + f', cần ≥ {VAT_CHOT_MIN:.0%} ở ≥ 1 shot (SM-251)'))
    return R


def diem(k):
    """điểm để so góc máy: ít lỗi trước, rồi chủ thể thấy nhiều (không quá 60%)."""
    R = luat_khung(k); t = k.get('_thay', {}); v = min([t.get(m, 0) / N for m in k['ct']] or [0])
    return (sum(1 for r in R if r[0] == 'NANG'), -min(v, .6))


def chap_nhan(out, ds):
    """Hạ lỗi người dùng đã chấp nhận (tap.json khoá chap_nhan_sb: shot + mã) thành muc CHAP_NHAN, kèm lý do/ngày/người chốt.
    Luật không đổi: chỉ đúng cặp (shot, mã) có trong danh sách mới hạ; lỗi khác vẫn NẶNG."""
    cn = {(int(c['shot']), c['ma']): c for c in ds or []}
    for x in out:
        c = cn.get((x['shot'], x['ma']))
        if c and x['muc'] == 'NANG': x.update(muc='CHAP_NHAN', ly_do=c.get('ly_do', ''), ngay=c.get('ngay', ''), chot=c.get('chot', ''))
    return out


def doc_chap_nhan(O):
    import json
    f = O / 'tap.json'
    return json.loads(f.read_text(encoding='utf8')).get('chap_nhan_sb', []) if f.exists() else []


NHAP = 'NHÁP — không tính cổng 6L'


def ghi_ket_qua(O, out, nhap=False):
    """ghi kiem/storyboard/luat.json. nhap=True (máy tự tính --nhap, không phải layout.json 6L): mọi dòng gắn "nhap": true, thêm dòng NHAP, in cảnh báo; kiem_moc coi là trượt."""
    import json
    if nhap: print(NHAP); out = [dict(x, nhap=True) for x in out] + [dict(muc='NHAP', ma='nhap', shot=0, cau=0, loi=NHAP, nhap=True)]
    (O / 'kiem/storyboard').mkdir(parents=True, exist_ok=True)
    (O / 'kiem/storyboard/luat.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')


def kiem(O=None, shots=None, nho=True, tien_trinh=None):
    """chạy luật storyboard -> (out, S). out = [dict(muc, ma, shot, cau, loi)] (đã hạ chấp nhận), S = danh sách shot đã dựng (storyboard.dung).
    shots = danh sách số shot (trong dope) chỉ đo những shot đó (None = cả tập); out chỉ có các shot đó. Số đo ảnh lấy từ bộ nhớ kiem/storyboard/do_anh_cache.json
    theo băm hình học shot (kiem_anh.do_nhieu): shot không đổi thì không vẽ lại. nho=False: bỏ bộ nhớ (đo lại hết, vẫn song song). Không ghi luat.json (main làm)."""
    import sys
    O = O or TAP; sys.path.insert(0, str(O))
    import storyboard as SB
    cho = None if shots is None else {int(x) for x in shots}
    S, _ = SB.dung(cho); out = []   # --shot: chỉ dựng shot cần đo (luật khung + đo ảnh đều theo từng shot; việc 1.2 giai đoạn 1)
    kq = KA.do_nhieu(S, cho, nho=nho, tien_trinh=tien_trinh, O=O)   # mặt lộ đo bằng ảnh ve3d, 3 mốc thời gian (kiem_anh.py)
    for i, z in enumerate(S):
        if i in kq: z['k']['_anh'] = kq[i]
    for i, z in enumerate(S):
        if cho is not None and z['s']['shot'] not in cho: continue
        for mu, ma, l in luat_khung(z['k']): out.append(dict(muc=mu, ma=ma, shot=z['s']['shot'], cau=z['q']['n'], loi=l))
    if cho is None:   # SM-251 cấp tập (chỉ VỪA): chạy khi dựng cả tập, không chạy khi đo riêng vài shot
        for mu, ma, sh, cau, l in vat_chot(S, doc_vat_chot(O)): out.append(dict(muc=mu, ma=ma, shot=sh, cau=cau, loi=l))
    import mien as _MI
    chap_nhan(out, _MI.chi_hop_le(doc_chap_nhan(O), O, 'chap_nhan_sb'))  # tap.json khoá chap_nhan_sb, chỉ mục hợp lệ (mien.py, 02/12)
    return out, S


def dem_ma(out):
    dem = {}
    for x in out: dem[x['ma']] = dem.get(x['ma'], 0) + 1
    return dem


def main():
    import json, pathlib, sys
    a = sys.argv[1:]; v = '-v' in a or '--dai' in a; nho = '--khong-nho' not in a; shots = None
    if '--shot' in a:
        j = a.index('--shot'); shots = [int(x) for x in a[j + 1].replace(';', ',').split(',') if x.strip()]
    import time as _tm; t0 = _tm.time(); O = TAP
    out, S = kiem(O, shots, nho=nho)
    print(f'kiểm ảnh {KA.TK["tong"]} shot: {_tm.time() - t0:.0f} s · {KA.dong_tk()}')
    if shots is not None:   # chạy riêng vài shot: ghép vào luat.json cũ (shot khác giữ nguyên)
        f = O / 'kiem/storyboard/luat.json'; cu = json.loads(f.read_text(encoding='utf8')) if f.exists() else []
        thu = {s['shot']: j for j, s in enumerate(s for q in SB_P()['cau'] for s in q['shot'])}; cho = set(shots)   # thứ tự shot cả tập (S chỉ có shot đo)
        out_ghi = sorted([x for x in cu if x['shot'] not in cho and x.get('ma') != 'nhap'] + out, key=lambda x: thu.get(x['shot'], 9999))
    else: out_ghi = out
    n = sum(1 for x in out if x['muc'] == 'NANG'); ncn = sum(1 for x in out if x['muc'] == 'CHAP_NHAN'); dem = dem_ma(out)
    print(f'luật storyboard: {n} NẶNG, {ncn} chấp nhận, ở {len({x["shot"] for x in out})} shot', dem)
    for x in out:
        if x['muc'] == 'NANG' or v: print(f'  shot {x["shot"]} (câu {x["cau"]}) {x["ma"]} — {x["loi"]}' + (f' [CHẤP NHẬN {x["ngay"]}, {x["chot"]}: {x["ly_do"]}]' if x['muc'] == 'CHAP_NHAN' else ''))
    if ncn and not v: print(f'  ({ncn} dòng chấp nhận ẩn, -v để xem)')
    ghi_ket_qua(O, out_ghi, nhap=SB_nhap())
    sai = sorted({x['shot'] for x in out_ghi if x['muc'] == 'NANG'}); g = {s: ', '.join(sorted({x['ma'] for x in out_ghi if x['shot'] == s and x['muc'] == 'NANG'})) for s in sai}
    lu = KA.luoi_anh(S, sai, O / 'kiem/anh', g); print(f'lưới ảnh {len(sai)} shot bị đánh dấu → kiem/anh/ ({len(lu)} file)')   # Task 7 bước 5: cho agent phụ xem
    sys.exit(1 if n else 0)


def SB_nhap():
    import storyboard as SB
    return SB.nguon_may() is None


def SB_P():
    """phân vai của tập (T.P: danh sách câu, mỗi câu có danh sách shot) để biết thứ tự shot cả tập khi chỉ dựng một phần."""
    import storyboard as SB
    return SB.T.P


if __name__ == '__main__': main()
