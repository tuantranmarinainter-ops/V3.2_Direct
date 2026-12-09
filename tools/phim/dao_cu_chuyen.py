"""VX-102: khoá chuyển động của trạng thái đạo cụ (một nguồn cho dao_cu.py soát, thu_vai.theo_nguoi dời khối, dope_sheet ghi chữ).

Nguồn: món trong nguon/dao_cu.json có ô `chuyen` = {trạng thái: "kiểu tham=số ..."}, trạng thái là khoá trong `tt` (cột 4 của sổ).
    "chuyen": {"bay": "bay_len cao=16 giay=1.4", "xam": "trieu_xuong"}
Kiểu:
- bay_len      : rời chỗ đang ở (vai, tay, chỗ mặt bằng) vút lên trời, nhanh dần; xong thì ẩn (bay ra khỏi khung).
                 cao (stud lên), giay (thời gian bay), troi (stud trôi ngang theo hướng người), xoay (độ lắc nghiêng tối đa), an_sau (giây giữ ở đỉnh rồi ẩn).
- trieu_xuong  : đang ở chỗ nào thì trĩu xuống chỗ đó (thường là vai), rơi nặng có nảy rồi đè, lắc chậm như bao cát.
                 ha (stud hạ), giay (thời gian rơi), nay (tỉ lệ nảy quá đà), lac (độ lắc), chu_ky (giây một nhịp lắc),
                 ha=-1 (mặc định) = tự tính khi đang bám người: đáy vật hạ tới đỉnh vai rồi ép thêm ep stud, và lệch ngang vừa đủ để không chạm đầu
                 (phép thử Bóng bay 07/12: ha cố định làm bóng xám lúc che nửa mặt, lúc lơ lửng ngang đầu); ha ≥ 0 = hạ đúng chừng đó stud.
                 ngoai (stud lệch thêm ra xa thân người), ep (stud ép xuống dưới đỉnh vai, chỉ khi ha=-1).
- theo_vai:<VAI>: bám người VAI (thay ô chỗ của sổ) — ben=vai_trai|vai_phai|tay_trai|tay_phai.
Giờ u tính từ mốc chữ của dòng sổ mở trạng thái (cột 1 `câu@chữ`); trạng thái mở từ câu trước thì u lớn (đã xong chuyển động).
Món có `chuyen` (dù chỉ một trạng thái) thì sổ của nó lái hiện/ẩn: dòng có nơi NGOAI hay chỗ "ngoài khung / chưa có" thì khối ẩn."""
import math
import re

KIEU = {
    'bay_len': dict(cao=16.0, giay=1.4, troi=1.5, xoay=12.0, an_sau=0.6),
    'trieu_xuong': dict(ha=-1.0, giay=0.5, nay=0.35, lac=5.0, chu_ky=1.8, ngoai=0.0, ep=0.3),
    'theo_vai': dict(),
}
BEN = ('vai_trai', 'vai_phai', 'tay_trai', 'tay_phai')
DA_XONG = 1e3   # u của trạng thái mở từ câu trước


def doc(s):
    """chữ khoá -> dict(kieu, vai?, ben?, tham...). Sai thì ValueError (chữ Việt)."""
    p = str(s or '').split()
    if not p: raise ValueError('khoá chuyển động rỗng')
    kieu, _, vai = p[0].partition(':')
    if kieu not in KIEU: raise ValueError(f'kiểu "{kieu}" không có (có: {", ".join(KIEU)})')
    ra = dict(kieu=kieu, **KIEU[kieu])
    if kieu == 'theo_vai':
        if not re.fullmatch(r'[A-Z][A-Z0-9_]*', vai): raise ValueError('theo_vai cần mã vai, vd theo_vai:KEN')
        ra.update(vai=vai, ben='vai_trai')
    elif vai: raise ValueError(f'{kieu} không nhận ":{vai}"')
    for x in p[1:]:
        k, d, v = x.partition('=')
        if not d: raise ValueError(f'tham "{x}" thiếu dấu =')
        if kieu == 'theo_vai' and k == 'ben':
            if v not in BEN: raise ValueError(f'ben "{v}" (có: {", ".join(BEN)})')
            ra['ben'] = v; continue
        if k not in KIEU[kieu]: raise ValueError(f'{kieu} không có tham "{k}" (có: {", ".join(KIEU[kieu]) or "ben"})')
        try: ra[k] = float(v.replace(',', '.'))
        except ValueError: raise ValueError(f'tham {k}={v} không phải số') from None
        if k in ('giay', 'chu_ky') and ra[k] <= 0: raise ValueError(f'{k} phải > 0')
    return ra


def soat(mon):
    """-> list lỗi (chữ Việt) của ô chuyen trong một món dao_cu.json; món không có ô thì []."""
    ch = mon.get('chuyen')
    if ch in (None, {}): return []
    t = mon.get('ma', '?')
    if not isinstance(ch, dict): return [f'{t}: ô chuyen phải là {{trạng thái: "kiểu tham=số"}}']
    L = []
    for tt, s in ch.items():
        if tt not in (mon.get('tt') or {}): L.append(f'{t}: chuyen "{tt}" không phải trạng thái trong tt')
        try: doc(s)
        except ValueError as e: L.append(f'{t}: chuyen "{tt}": {e}')
    return L


def _de(x): return max(0.0, min(1.0, x))


def dich(ch, u):
    """chuyển động của khoá ch (dict của doc) sau u giây kể từ mốc mở trạng thái.
    -> dict(d=(ngang, lên, trước) theo hệ người/chỗ đang bám, lac=độ nghiêng quanh trục trước, hien=có vẽ không,
       ngoai=stud lệch ngang ra xa thân người đang bám — người gọi tự áp theo hướng thân→vật;
       trieu_xuong còn có ti = phần hạ đã đi (0→1, quá đà >1) để người gọi nhân với ha tự tính khi ha=-1)."""
    k = ch['kieu']
    if k == 'bay_len':
        x = _de(u / ch['giay']); e = x ** 1.6   # vút: nhanh dần
        return dict(d=(ch['troi'] * e, ch['cao'] * e, 0.0), lac=ch['xoay'] * math.sin(math.pi * x), hien=u <= ch['giay'] + ch['an_sau'])
    if k == 'trieu_xuong':
        x = _de(u / ch['giay']); e = 1 - (1 - x) ** 2   # rơi nặng
        nay = ch['nay'] * math.sin(math.pi * x) if x < 1 else 0.0   # quá đà rồi nảy về
        bop = 0.06 * math.sin(2 * math.pi * u / ch['chu_ky']) if u < DA_XONG / 2 else 0.0
        return dict(d=(0.0, -max(ch['ha'], 0.0) * (e + nay) + bop, 0.0), lac=ch['lac'] * math.sin(2 * math.pi * u / ch['chu_ky']) if u < DA_XONG / 2 else 0.0, hien=True, ngoai=ch['ngoai'] * e, ti=e + nay, e=e)
    return dict(d=(0.0, 0.0, 0.0), lac=0.0, hien=True)


def cho_theo_vai(ch):
    """khoá theo_vai -> chữ ô chỗ kiểu chuẩn (do_khung.kieu_cho đọc được)."""
    b = ch.get('ben', 'vai_trai')
    return f'tay:{ch["vai"]}.{b[4:]}' if b.startswith('tay_') else f'nguoi:{ch["vai"]}.{b}'


def mo_trang_thai(S, k):
    """S: các dòng sổ của một vật đã xếp theo (câu, tu_chu); k: chỉ số dòng đang hiệu lực.
    -> dòng mở trạng thái (lùi qua các dòng cùng hình + chỗ liền trước)."""
    while k > 0 and S[k - 1].get('hinh') == S[k].get('hinh') and S[k - 1].get('cho') == S[k].get('cho'): k -= 1
    return S[k]


def co_chuyen(S):
    """sổ của vật (list dòng so_trang_thai) có khoá chuyển động: dao_cu.py ghi ô `chuyen` vào mọi dòng của món opt-in."""
    return any('chuyen' in x for x in S or ())
