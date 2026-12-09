"""Trần cứng dải 4 V4.2 (hội đồng dải 4 tập Cây, 05/12/2026): máy ép, không phải chữ.

Mọi lần chạy khâu 4.1–4.7 đi qua MỘT cửa (tools/chay_khau.py). Cửa ghi sự kiện `d4` vào sổ chuỗi băm của tập
(<tập>/so_luot/so.jsonl qua may_dem.So.ghi; tập cũ chưa niêm phong phiếu: <tập>/so_luot/dai4.jsonl, cũng chuỗi băm),
nên đếm vòng / phút / token suy ra từ sổ, không từ trang_thai.json (file thường, sửa tay được).

Sự kiện d4 (khoá `loai`):
  mo    mở một vòng khâu (lần chạy lỗi cũng là một vòng)          khau, vong, token_k, token_d, phien [, tran: bản chụp trần ở vòng đầu]
  dong  đóng vòng: mã thoát, số NẶNG, dấu băm file nguồn, bản tốt   khau, rc, nang, bam_nguon, ban
  no    ghi nợ vì chạm trần (cửa ghi chỉ nhận khi trần thật đã chạm)  khau | shot [, ma], ly
  thang một ứng viên thang shot khó                                  shot, bac
  mien  một phiếu miễn Opus                                          shot, ma, ket (MIEN|KHONG)
  mo_khoa  mở lại khoá nhịp, về chia_shot (1 vòng CB)               khau='duyet_nhip' (+ ten, giữ cho sự kiện cũ), ly_do (loại mo_khoa không ăn trần khâu)
Trần đọc từ khối `dai4` của quy_trinh_v42/may_trang_thai_v42.json, CHỤP vào sự kiện d4 đầu tiên (luật đóng băng:
sửa file trần giữa chừng không đổi trần của tập đang chạy).

Giờ khâu: mỗi khoảng giữa hai sự kiện d4 liền nhau (và tới lúc đang đo) thuộc về chủ của sự kiện trước (khâu, hoặc `thang:<shot>`);
khoảng dài quá `khoang_trong_phut` bị cắt (chờ người dùng, máy ngủ). Token: tổng usage (vào + ghi cache + đọc cache + ra) của các
phiên có trong sổ (biến CLAUDE_CODE_SESSION_ID) + agent phụ của chúng, trong đúng các khoảng của chủ đó.
Lệnh đọc: python -I -X utf8 -B tools/tap_phim/tran_dai4.py --tap <tập>   (in bảng trần đã dùng / còn lại)
"""
import datetime, glob, hashlib, json, os, pathlib, re, shutil, sys, time

GOC = pathlib.Path(__file__).resolve().parents[2]
NGUON = GOC / 'quy_trinh_v42' / 'may_trang_thai_v42.json'
sys.path.insert(0, str(GOC / 'tools' / 'phim'))
import ma_khau as MK   # noqa: E402  (định danh khâu = TÊN; mã chỉ để hiện)
TEN_D4 = tuple(MK.KHAU_2[3])   # khâu dải 4 theo bảng 2 (gồm quay); tên là định danh, không cần mã
TEN_TIEN_2 = ('chia_shot', 'storyboard', 'animatic')   # bảng 2: tiền kỳ hình chạy qua cửa, có trần theo TÊN (duyet_nhip đứng giữa nhưng KHÔNG tính trần: vòng CB đếm bằng D4.vong_cb)
TEN_CO_TRAN_2 = TEN_TIEN_2 + TEN_D4   # chia_shot…animatic và kiem_vai…quay
TEN_HOI_2 = ('animatic', 'layout', 'dope', 'kiem_khung', 'quay')   # bảng 2: khâu có lỗi THẤY ĐƯỢC (NHOM_THAY): hết trần = dừng hỏi người dùng (thoát 5), không có đường đi tiếp
TEN_MA = {t: m for m, t in MK.MA_CU_V42.items() if m.startswith('4.')}   # tên -> mã bảng 1, sinh từ ma_khau (không còn bản sao)
LOAI = ('mo', 'dong', 'no', 'thang', 'mien', 'mo_khoa')   # mo_khoa: mở lại khoá nhịp (khâu duyet_nhip, tools/phim/khoa_nhip.py), tính 1 vòng CB, không thuộc trần khâu


class TuChoi4(Exception):
    """Cửa dải 4 từ chối ghi (hết trần, sai thứ tự)."""


def ten_khau(x, ban=None):
    """tên | bí danh | mã -> TÊN khâu (ma_khau.chuan). Rỗng/None/'thang:N' giữ nguyên; mã lạ: KeyError."""
    if not x or str(x).startswith('thang:'): return x   # chủ khoảng không phải khâu; mã lạ khác: KeyError nổi lên
    return MK.chuan(x, ban)


def trong_tran(tran, muc, k, mac=None):
    """tran[muc][khâu]: khoá bằng TÊN (bản mới) hoặc mã bảng 1 (bản chụp trần cũ trong sổ). Không có: `mac`."""
    d = (tran or {}).get(muc) or {}; t = ten_khau(k)
    for c in (t, TEN_MA.get(t), k):
        if c in d: return d[c]
    if muc in ('khau', 'ban') and tran is not None and t in tran_moi().get(muc, {}): return tran_moi()[muc][t]   # tập vào dải 4 từ bảng 1: bản chụp cũ thiếu khâu bảng 2 (chia_shot, animatic, quay) -> trần hiện hành
    return mac


def tran_moi():
    return json.loads(NGUON.read_text(encoding='utf8'))['dai4']


def _bam(x):
    return hashlib.sha256(json.dumps(x, ensure_ascii=False, sort_keys=True).encode('utf8')).hexdigest()


# ---------------- trạng thái suy từ sổ ----------------
class D4:
    def __init__(s, tran=None):
        s.tran = tran; s.ev = []; s.ban = MK.SO_DO

    def k(s, x): return ten_khau(x, s.ban)   # sổ cũ ghi mã bảng 1 ('4.3'), sổ mới ghi tên ('layout'): cùng một khâu

    def ap(s, e):
        if s.tran is None and e.get('tran'): s.tran = e['tran']
        if not s.ev and e.get('so_do'): s.ban = int(e['so_do'])   # sự kiện d4 đầu tiên ghi bảng mã của tập
        s.ev.append(e)

    # ---- đếm ----
    def _cua(s, k): k = s.k(k); return [e for e in s.ev if s.k(e.get('khau')) == k]
    def vong(s, k): return sum(e['loai'] == 'mo' for e in s._cua(k))
    def vong_dai(s): return sum(e['loai'] == 'mo' for e in s.ev)
    def da_no(s, k): k = s.k(k); return any(e['loai'] == 'no' and s.k(e.get('khau')) == k and not e.get('shot') for e in s.ev)
    def dang_mo(s, k):
        c = [e for e in s._cua(k) if e['loai'] in ('mo', 'dong')]
        return bool(c) and c[-1]['loai'] == 'mo'

    def vong_cb(s): return sum(e['loai'] == 'mo_khoa' for e in s.ev)

    def chu(s, e):
        if e['loai'] == 'mo_khoa': return e.get('khau') or e.get('ten')   # sự kiện cũ (Task 14) chỉ có `ten`
        return 'thang:%s' % e['shot'] if e['loai'] in ('thang', 'mien') else (s.k(e.get('khau')) or 'thang:%s' % e.get('shot'))

    def khoang(s, now=None):
        """[(chủ, t0, t1)] mỗi khoảng giữa hai sự kiện liền nhau (khoảng cuối tới `now`), chưa cắt."""
        ev = sorted(s.ev, key=lambda e: e['t']); ra = []
        for a, b in zip(ev, ev[1:] + ([{'t': now}] if now else [])):
            ra.append((s.chu(a), a['t'], max(a['t'], b['t'])))
        return ra

    def cap(s): return float((s.tran or {}).get('khoang_trong_phut', 45)) * 60

    def phut(s, chu, now=None):
        chu = s.k(chu)
        return sum(min(t1 - t0, s.cap()) for c, t0, t1 in s.khoang(now) if c == chu) / 60

    def phut_dai(s, now=None):
        return sum(min(t1 - t0, s.cap()) for _, t0, t1 in s.khoang(now)) / 60

    def token(s, chu):
        chu = s.k(chu)
        v = [e.get('token_k', 0) for e in s.ev if s.chu(e) == chu]
        return max(v) if v else 0

    def token_dai(s):
        return max([e.get('token_d', 0) for e in s.ev] or [0])

    # ---- xét trần ----
    def xet_mo(s, k, now, tk=0, td=0):
        """-> [lý do hết trần] (rỗng = còn trần). Cả dải chạm trần: khâu chưa chạy vòng nào vẫn được 1 vòng (ngừng mài)."""
        if not s.tran: raise TuChoi4('chưa có bản chụp trần dải 4')
        if ten_khau(k) == 'duyet_nhip': return []   # khâu duyệt nhịp không tính trần
        T = trong_tran(s.tran, 'khau', k)
        if T is None: raise TuChoi4('khâu %s không có trong trần dải 4 (%s)' % (k, ', '.join(s.tran['khau'])))
        C = s.tran['ca_dai']; v = s.vong(k); p = s.phut(k, now)
        tk = max(tk, s.token(k)); td = max(td, s.token_dai()); het = []
        if s.da_no(k): het.append('khâu đã ghi nợ (chạm trần trước đó)')
        if v >= T['vong']: het.append('vòng %d/%d' % (v, T['vong']))
        if p >= T['phut']: het.append('phút %.1f/%d' % (p, T['phut']))
        if tk >= T['token']: het.append('token %.2fM/%.0fM' % (tk / 1e6, T['token'] / 1e6))
        if v:
            vd, pd = s.vong_dai(), s.phut_dai(now)
            if vd >= C['vong']: het.append('cả dải vòng %d/%d' % (vd, C['vong']))
            if pd >= C['phut']: het.append('cả dải phút %.1f/%d' % (pd, C['phut']))
            if td >= C['token']: het.append('cả dải token %.2fM/%.0fM' % (td / 1e6, C['token'] / 1e6))
        return het

    def ngung_mai(s, now, td=0):
        C = s.tran['ca_dai']
        return s.vong_dai() >= C['vong'] or s.phut_dai(now) >= C['phut'] or max(td, s.token_dai()) >= C['token']

    def xet_thang(s, shot, bac, now, tk=0):
        H = s.tran['thang']; ch = 'thang:%s' % shot; het = []
        if any(e['loai'] == 'no' and str(e.get('shot')) == str(shot) for e in s.ev): het.append('shot %s đã ghi nợ' % shot)
        if any(e['loai'] == 'mien' and str(e['shot']) == str(shot) for e in s.ev): het.append('shot %s đã xin miễn: không quay lại thang' % shot)
        if not 1 <= int(bac) <= H['bac']: het.append('bậc %s ngoài 1..%d' % (bac, H['bac']))
        n = sum(e['loai'] == 'thang' and str(e['shot']) == str(shot) and int(e['bac']) == int(bac) for e in s.ev)
        if n >= H['ung_vien']: het.append('bậc %s đã %d/%d ứng viên' % (bac, n, H['ung_vien']))
        p = s.phut(ch, now); tk = max(tk, s.token(ch))
        if p >= H['phut_shot']: het.append('shot %s phút %.1f/%d' % (shot, p, H['phut_shot']))
        if tk >= H['token_shot']: het.append('shot %s token %.2fM/%.0fM' % (shot, tk / 1e6, H['token_shot'] / 1e6))
        return het

    def xet_mien(s, shot, ma):
        n = sum(e['loai'] == 'mien' and str(e['shot']) == str(shot) and e.get('ma') == ma for e in s.ev)
        m = s.tran['mien']['phieu_moi_loi']
        return ['lỗi %s shot %s đã có %d/%d phiếu miễn' % (ma, shot, n, m)] if n >= m else []

    # ---- CỬA: kiểm trước khi ghi ----
    def kiem(s, e):
        L, now = e.get('loai'), e['t']
        if L not in LOAI: raise TuChoi4('loại sự kiện d4 lạ: %s' % L)
        if s.tran is None and not e.get('tran'): raise TuChoi4('sự kiện d4 đầu tiên phải mang bản chụp trần')
        if s.tran is not None and e.get('tran') and e['tran'] != s.tran: raise TuChoi4('trần dải 4 đã chụp, không đổi giữa chừng')
        if s.tran is None: s.tran = e['tran']; tam = True
        else: tam = False
        try:
            if L == 'mo':
                het = s.xet_mo(e['khau'], now, e.get('token_k', 0), e.get('token_d', 0))
                if het: raise TuChoi4('HẾT TRẦN %s: %s' % (e['khau'], '; '.join(het)))
                if e.get('vong') != s.vong(e['khau']) + 1: raise TuChoi4('số vòng phải là %d' % (s.vong(e['khau']) + 1))
            elif L == 'mo_khoa':
                if not e.get('ly_do'): raise TuChoi4('mở lại khoá nhịp phải có lý do')
            elif L == 'dong':
                if not s.dang_mo(e.get('khau')): raise TuChoi4('khâu %s không có vòng đang mở' % e.get('khau'))
            elif L == 'no':
                if e.get('ma'):
                    ok = bool(s.xet_mien(e['shot'], e['ma'])) or any(x['loai'] == 'mien' and str(x['shot']) == str(e['shot']) and x.get('ma') == e['ma'] and x.get('ket') == 'KHONG' for x in s.ev)
                elif e.get('shot'):
                    H = s.tran['thang']; ok = bool(s.xet_thang(e['shot'], e.get('bac') or H['bac'], now)) or int(e.get('bac') or 0) > H['bac']
                else:
                    ok = bool(s.xet_mo(e['khau'], now, e.get('token_k', 0), e.get('token_d', 0))) and not s.da_no(e['khau'])
                if not ok: raise TuChoi4('chưa chạm trần: chưa được ghi nợ (%s)' % (e.get('khau') or e.get('shot')))
            elif L == 'thang':
                het = s.xet_thang(e['shot'], e['bac'], now, e.get('token_k', 0))
                if het: raise TuChoi4('HẾT TRẦN thang shot %s: %s' % (e['shot'], '; '.join(het)))
            elif L == 'mien':
                het = s.xet_mien(e['shot'], e['ma'])
                if het: raise TuChoi4('HẾT TRẦN miễn: %s' % '; '.join(het))
                if e.get('ket') not in ('MIEN', 'KHONG'): raise TuChoi4('phiếu miễn phải ghi ket MIEN hoặc KHONG')
        except Exception:
            if tam: s.tran = None
            raise
        if tam: s.tran = None


# ---------------- sổ ----------------
class SoCu:
    """Tập chưa niêm phong phiếu (tập cũ): sổ dải 4 riêng, chuỗi băm, chỉ ghi nối."""

    def __init__(s, P):
        s.P = P; s.f = P / 'so_luot' / 'dai4.jsonl'; s.doc()

    def doc(s):
        s.d4 = D4(); s.ev = []; truoc = ''
        if s.f.exists():
            for i, d in enumerate(x for x in s.f.read_text(encoding='utf8').splitlines() if x.strip()):
                e = json.loads(d); b = e.pop('bam')
                if e.get('truoc') != truoc or e.get('n') != i or _bam(e) != b: raise TuChoi4('sổ dải 4 bị sửa tay ở dòng %d: %s' % (i, s.f))
                e['bam'] = truoc = b; s.ev.append(e); s.d4.ap(e)
        return s.d4

    def ghi(s, **kw):
        s.doc(); e = dict(kw, ev='d4', t=round(max(time.time(), s.ev[-1]['t'] if s.ev else 0), 3), n=len(s.ev), truoc=s.ev[-1]['bam'] if s.ev else '')
        e = json.loads(json.dumps(e, ensure_ascii=False)); s.d4.kiem(e); e['bam'] = _bam(e)
        s.f.parent.mkdir(parents=True, exist_ok=True)
        with open(s.f, 'ab') as h: h.write((json.dumps(e, ensure_ascii=False) + '\n').encode('utf8'))
        s.ev.append(e); s.d4.ap(e); return e


class SoMoi:
    """Tập đã niêm phong: ghi vào chính sổ may_dem (chuỗi băm + gương + mốc)."""

    def __init__(s, so):
        s.so = so; s.P = so.P

    @property
    def d4(s): return s.so.tt.d4

    def ghi(s, **kw):
        import may_dem as MD
        try: return s.so.ghi('d4', **kw)
        except MD.TuChoi as x: raise TuChoi4(str(x))


def mo_so(tap):
    sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import may_dem as MD
    P = MD.goc_tap(tap)
    try: return SoMoi(MD.So(P))
    except MD.TapCu: return SoCu(P)


# ---------------- đo token ----------------
def _ts(x):
    return datetime.datetime.fromisoformat(x.replace('Z', '+00:00')).timestamp()


def _usage(phien):
    """[(t, tổng token)] của phiên + agent phụ, mỗi message.id một lần (lấy dòng có output lớn nhất)."""
    R = {}
    for f in [p for i in phien for p in glob.glob(str(pathlib.Path.home() / ('.claude/projects/*/%s.jsonl' % i)))]:
        ds = [f] + glob.glob(str(pathlib.Path(f).with_suffix('') / 'subagents' / '*.jsonl'))
        for g in ds:
            try: h = open(g, encoding='utf8', errors='replace')
            except OSError: continue
            for l in h:
                if '"usage"' not in l: continue
                try: j = json.loads(l)
                except ValueError: continue
                m = j.get('message') or {}; u = m.get('usage') if isinstance(m, dict) else None; i = m.get('id') if isinstance(m, dict) else None
                if not (u and i and j.get('timestamp')): continue
                v = [u.get(k) or 0 for k in ('input_tokens', 'cache_creation_input_tokens', 'cache_read_input_tokens', 'output_tokens')]
                c = R.get((g, i))
                if c is None or v[3] > c[1][3]: R[(g, i)] = (_ts(j['timestamp']), v)
            h.close()
    return [(t, sum(v)) for t, v in R.values()]


def do_token(d4, chu, now, phien_moi=None):
    """-> (token của chủ, token cả dải) trong các khoảng của sổ, tới `now`. Không có mã phiên thì (0, 0)."""
    ph = sorted({e.get('phien') for e in d4.ev if e.get('phien')} | ({phien_moi} if phien_moi else set()))
    if not ph: return 0, 0
    U = _usage(ph); K = d4.khoang(now)
    if not d4.ev: return 0, 0
    t0 = min(e['t'] for e in d4.ev)
    tk = sum(n for t, n in U for c, a, b in K if c == chu and a <= t < b)
    td = sum(n for t, n in U if t0 <= t <= now)
    return tk, td


# ---------------- tiện ích cho cửa ----------------
def bam_nguon(P, tran):
    """Dấu băm file nguồn (layout bỏ các ô giờ: giờ shot suy từ dope, không phải sửa tay)."""
    ra, bo = {}, set(tran.get('bo_khoa_gio', []))
    for r in tran.get('nguon', []):
        f = P / r
        if not f.exists(): continue
        try:
            d = json.loads(f.read_text(encoding='utf8'))
            if bo and r == 'layout.json':
                d = json.loads(json.dumps(d))
                for x in (d.get('shots') if isinstance(d, dict) else None) or []:
                    for k in bo: x.pop(k, None)
            ra[r] = _bam(d)[:16]
        except ValueError:
            ra[r] = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
    return ra


def doi_ngoai_luot(so):
    """File nguồn đổi sau vòng cuối mà sổ chưa có lượt mới -> [file]. Không có sự kiện d4 -> None."""
    d4 = so.d4
    if not d4.ev or not d4.tran: return None
    dong = [e for e in d4.ev if e['loai'] == 'dong' and 'bam_nguon' in e]
    if not dong: return []
    cu, moi = dong[-1]['bam_nguon'], bam_nguon(so.P, d4.tran)
    return sorted(k for k in set(cu) | set(moi) if cu.get(k) != moi.get(k))


def _thu_muc_ban(k):
    t = ten_khau(k); return [t] + ([TEN_MA[t]] if t in TEN_MA else [])


def luu_ban(P, d4, k, vong, tran):
    """Chép file nguồn của khâu vào ban_tot/d4/<tên khâu>/v<vòng>/ -> danh sách file đã chép."""
    ra = []
    for r in trong_tran(tran, 'ban', k, []):
        if (P / r).exists():
            d = P / 'ban_tot' / 'd4' / ten_khau(k) / ('v%d' % vong) / r; d.parent.mkdir(parents=True, exist_ok=True); shutil.copy2(P / r, d); ra.append(r)
    return ra


def tra_ban_tot(P, d4, k):
    """Bản mới nhất kém hơn bản tốt nhất (ít NẶNG nhất, mới nhất khi bằng) thì chép bản tốt về. -> vòng đã trả hoặc None."""
    dong = [e for e in d4.ev if e['loai'] == 'dong' and d4.k(e.get('khau')) == d4.k(k) and e.get('nang') is not None and e.get('ban')]
    if not dong: return None
    tot = min(dong, key=lambda e: (e['nang'], -e['t']))
    if tot is dong[-1] or tot['nang'] >= dong[-1]['nang']: return None
    v = tot.get('vong') or sum(e['loai'] == 'mo' and d4.k(e.get('khau')) == d4.k(k) and e['t'] <= tot['t'] for e in d4.ev)
    for r in tot['ban']:
        for th in _thu_muc_ban(k):   # bản mới lưu theo tên khâu, bản cũ theo mã
            a = P / 'ban_tot' / 'd4' / th / ('v%s' % v) / r
            if a.exists(): shutil.copy2(a, P / r); break
    return v


def _hien(P, k):
    try: return MK.ma(ten_khau(k), MK.ban_tap(P))   # chỉ để HIỆN: nhãn lạ ('thang', 'shot7') giữ nguyên
    except KeyError: return k


def ghi_so_no(P, k, ly, vat='—'):
    """Thêm một hàng vào bảng SỔ NỢ của <tập>/trang_thai.md (tạo mục nếu chưa có)."""
    k = _hien(P, k)   # SỔ NỢ là chỗ HIỆN: ghi mã của bảng tập (D4-4.3), định danh nội bộ vẫn là tên
    f = P / 'trang_thai.md'; ma = 'D4-%s' % k + ('-%s' % str(vat).replace(' ', '') if vat and vat != '—' else '')
    hang = '| %s | %s | %s | %s | hết trần máy (may_trang_thai_v42 dai4): giữ bản tốt nhất | 6.1 người dùng | no |' % (ma, k, vat, ly.replace('|', '/'))
    t = f.read_text(encoding='utf8') if f.exists() else ''
    if ma + ' |' in t and ly.replace('|', '/') in t: return ma
    d = t.split('\n')
    i = next((n for n, x in enumerate(d) if x.startswith('## SỔ NỢ')), None)
    if i is None:
        d += ['', '## SỔ NỢ', '| Mã | Khâu | Shot/câu | Nợ gì | Vì sao để lại | Trả ở khâu | Trạng thái |', '|---|---|---|---|---|---|---|', hang]
    else:
        j = next((n for n in range(i + 1, len(d)) if d[n].startswith('|---')), None)
        if j is None: d[i + 1:i + 1] = ['| Mã | Khâu | Shot/câu | Nợ gì | Vì sao để lại | Trả ở khâu | Trạng thái |', '|---|---|---|---|---|---|---|', hang]
        else:
            n = j + 1
            while n < len(d) and d[n].startswith('|'): n += 1
            d.insert(n, hang)
    f.write_text('\n'.join(d), encoding='utf8', newline='\n')
    return ma


def phut_may(d4, k):
    """HD-022: phút máy của khâu = tổng giây các lệnh cửa đã chạy (ô `lenh` của sự kiện dong)."""
    return sum(float(x[1]) for e in d4.ev if e['loai'] == 'dong' and d4.k(e.get('khau')) == d4.k(k) for x in e.get('lenh') or []) / 60


def bang(so, now=None):
    now = now or time.time(); d4 = so.d4; T = d4.tran or tran_moi(); ra = []
    for k, x in T['khau'].items():
        p = d4.phut(k, now); pm = phut_may(d4, k)
        ra.append('%s %-10s vòng %d/%d · phút %.1f/%d (máy %.1f, mô hình %.1f) · token %.2fM/%.0fM%s' % (k, x['ten'], d4.vong(k), x['vong'], p, x['phut'], pm, max(0.0, p - pm), d4.token(k) / 1e6, x['token'] / 1e6, ' · NỢ' if d4.da_no(k) else ''))
    C = T['ca_dai']
    ra.append('cả dải       vòng %d/%d · phút %.1f/%d · token %.2fM/%.0fM' % (d4.vong_dai(), C['vong'], d4.phut_dai(now), C['phut'], d4.token_dai() / 1e6, C['token'] / 1e6))
    return ra


def bang_lenh(so, k=None, n=6):
    """HD-021: giây từng lệnh của các vòng gần nhất, trúng/trượt bộ nhớ ảnh, NẶNG theo mã. -> [dòng]."""
    ra = []
    for e in [e for e in so.d4.ev if e['loai'] == 'dong' and (k is None or so.d4.k(e.get('khau')) == so.d4.k(k)) and e.get('lenh')][-n:]:
        l = ' · '.join('%s %ss%s' % (x[0], int(round(float(x[1]))), '' if not x[2] else '(mã %s)' % x[2]) for x in e['lenh'])
        nho = e.get('nho') or {}
        ra.append('%s v%s: %s%s%s' % (e.get('khau'), e.get('vong', '?'), l,
                                     (' · bộ nhớ %s trúng/%s trượt' % (nho.get('trung', '?'), nho.get('truot', '?'))) if nho else '',
                                     (' · NẶNG ' + ', '.join('%s %s' % kv for kv in sorted(e['ma'].items()))) if e.get('ma') else ''))
    return ra


# ---------------- ĐÓNG BĂNG LUẬT theo tập (HD-019/020) ----------------
# Lần mở dải 4 đầu tiên: chụp băm file luật + danh sách mã NẶNG có trong nguồn lúc đó vào sự kiện `mo` (ô `luat`).
# Vòng sau: NẶNG mang mã MỚI (có trong nguồn hiện tại, không có trong bản chụp) -> hạ VỪA "luật mới, áp tập sau".
# Mã sinh động (không quét được ở cả hai bản) giữ nguyên NẶNG: không hạ nhầm luật cũ.
FILE_LUAT = ('tools/phim/luat_may.py', 'tools/phim/luat_sb.py', 'tools/phim/kiem_anh.py', 'quy_trinh_v42/md/05_DOPE_SHOT_MAY.md')
QUET_MA = ('tools/phim/luat_may.py', 'tools/phim/luat_sb.py', 'tools/phim/kiem_anh.py', 'tools/phim/bo_cuc/*.py')
MA_NANG = re.compile(r"""['"]NANG['"]\s*,\s*['"]([A-Za-z][A-Za-z0-9_]*)['"]""")
LUAT_MOI = 'luật mới, áp tập sau'


def bam_tep(f):
    f = pathlib.Path(f)
    return hashlib.sha256(f.read_bytes()).hexdigest()[:16] if f.is_file() else None


def quet_ma_nang(goc=GOC):
    ma = set()
    for m in QUET_MA:
        for f in sorted(pathlib.Path(goc).glob(m)):
            try: ma |= set(MA_NANG.findall(f.read_text(encoding='utf8', errors='replace')))
            except OSError: pass
    return ma


def chup_luat(goc=GOC):
    return {'bam': {r: bam_tep(pathlib.Path(goc) / r) for r in FILE_LUAT}, 'ma': sorted(quet_ma_nang(goc))}


def luat_dong_bang(d4):
    """-> bản chụp luật của tập (sự kiện d4 đầu tiên có ô `luat`) hoặc None."""
    return next((e['luat'] for e in d4.ev if e.get('luat')), None)


def luat_doi(d4, goc=GOC):
    """-> [file luật đã đổi so với bản chụp] (rỗng = không đổi); None khi tập chưa có bản chụp."""
    c = luat_dong_bang(d4)
    if not c: return None
    return sorted(r for r, b in (c.get('bam') or {}).items() if bam_tep(pathlib.Path(goc) / r) != b)


def dang_mo_dai4(d4):
    """tập đã vào dải 4 mà chưa qua cổng 4.7 (vòng 4.7 đóng mã 0, 0 NẶNG)."""
    return bool(d4.ev) and not any(e['loai'] == 'dong' and d4.k(e.get('khau')) == 'kiem_khung' and e.get('rc') == 0 and not e.get('nang') for e in d4.ev)


# ---------------- VÒNG HÌNH HỢP NHẤT (HD-023/024/033/034/040–044, 082) ----------------
def doc_loi(f):
    """kết quả luật (list dict hoặc list [muc, ma, shot, loi]) -> [dict] ; thiếu / hỏng -> None."""
    f = pathlib.Path(f)
    if not f.is_file(): return None
    try: d = json.loads(f.read_text(encoding='utf8'))
    except ValueError: return None
    if not isinstance(d, list): return None
    ra = []
    for x in d:
        if isinstance(x, (list, tuple)) and len(x) >= 4: x = dict(muc=x[0], ma=x[1], shot=x[2], loi=x[3])
        if isinstance(x, dict) and x.get('muc'): ra.append(x)
    return ra


def _so_shot(x):
    try: return int(x)
    except (TypeError, ValueError): return 0


def hop_nhat(nguon, ma_moi=(), mien=()):
    """nguon {tên: [lỗi] | None} -> bảng: một dòng mỗi (shot, mã), gộp nguồn.
    ma_moi: mã luật mới so với bản chụp -> hạ VỪA. mien: {(shot, mã)} đã miễn hợp lệ -> bỏ khỏi NẶNG.
    -> dict(nang=[...], vua=[...], thieu=[tên nguồn thiếu], ma={mã: số NẶNG})"""
    gop, thieu = {}, [t for t, L in nguon.items() if L is None]
    for ten, L in nguon.items():
        for x in L or []:
            muc = x.get('muc')
            if muc not in ('NANG', 'VUA', 'NHAP'): continue
            k = (_so_shot(x.get('shot')), x.get('ma') or '?')
            d = gop.setdefault(k, dict(shot=k[0], ma=k[1], muc=muc, loi=x.get('loi', ''), nguon=[], cau=x.get('cau')))
            if ten not in d['nguon']: d['nguon'].append(ten)
            if muc in ('NANG', 'NHAP') and d['muc'] == 'VUA': d.update(muc=muc, loi=x.get('loi', ''))
    ma_moi, mien = set(ma_moi), set(mien)
    for d in gop.values():
        if d['muc'] == 'NANG' and d['ma'] in ma_moi: d.update(muc='VUA', ghi=LUAT_MOI)
        if d['muc'] == 'NANG' and (d['shot'], d['ma']) in mien: d.update(muc='MIEN')
    nang = sorted((d for d in gop.values() if d['muc'] in ('NANG', 'NHAP')), key=lambda d: (d['shot'], d['ma']))
    vua = sorted((d for d in gop.values() if d['muc'] == 'VUA'), key=lambda d: (d['shot'], d['ma']))
    dem = {}
    for d in nang: dem[d['ma']] = dem.get(d['ma'], 0) + 1
    return dict(nang=nang, vua=vua, thieu=thieu, ma=dem)


def bam_shot(layout, bo=()):
    """layout.json -> {shot (str): băm 12 ký tự của ô shot, bỏ ô giờ}."""
    ra = {}
    for x in (layout.get('shots') if isinstance(layout, dict) else None) or []:
        y = {k: v for k, v in x.items() if k not in bo}
        ra[str(x.get('shot'))] = _bam(y)[:12]
    return ra


def ban_ghi_vong(bang_, bam, khau, vong, bam_layout=''):
    """một dòng luat_lich_su.jsonl: mọi shot của layout (shot sạch có ma rỗng)."""
    sh = {s: dict(bam=b, ma=[]) for s, b in bam.items()}
    for d in bang_['nang']: sh.setdefault(str(d['shot']), dict(bam='', ma=[]))['ma'].append(d['ma'])
    for v in sh.values(): v['ma'] = sorted(set(v['ma']))
    return dict(gio=datetime.datetime.now().isoformat(timespec='seconds'), khau=khau, vong=vong, bam_layout=bam_layout,
                tong=len(bang_['nang']), shot=sh)


def doc_lich_su(P, khau=None):
    f = pathlib.Path(P) / 'kiem' / 'd4' / 'luat_lich_su.jsonl'
    if not f.exists(): return []
    ra = []
    for l in f.read_text(encoding='utf8').splitlines():
        try: e = json.loads(l)
        except ValueError: continue
        if khau is None or ten_khau(e.get('khau')) == ten_khau(khau): ra.append(e)
    return ra


def ghi_lich_su(P, rec):
    f = pathlib.Path(P) / 'kiem' / 'd4' / 'luat_lich_su.jsonl'; f.parent.mkdir(parents=True, exist_ok=True)
    with open(f, 'ab') as h: h.write((json.dumps(rec, ensure_ascii=False) + '\n').encode('utf8'))


def xet_vong(lich, moi):
    """So vòng mới với các vòng trước (cùng khâu, cũ -> mới).
    -> dict(ket={shot: lần kẹt}, tai_phat=[shot], lo_sau_0=[shot], ping_pong=[shot], tang=bool, truoc=tổng vòng trước)
    kẹt (HD-041): cùng (shot, mã) NẶNG ở vòng trước và vòng này, số NẶNG của shot không giảm; lần kẹt cộng dồn khi kẹt liền.
    tái phát (HD-043): shot sạch ở vòng trước, nay NẶNG và băm shot ĐÃ đổi (lô sửa khác chạm vào).
    lộ sau 0 (HD-024): shot sạch ở vòng trước, nay NẶNG mà băm shot KHÔNG đổi (luật mới / dope / ảnh / shot kề).
    ping-pong (HD-024): bộ mã của shot nay giống vòng n-2, khác vòng n-1; hoặc băm shot quay về bản n-2."""
    ra = dict(ket={}, tai_phat=[], lo_sau_0=[], ping_pong=[], tang=False, truoc=None)
    if not lich: return ra
    p1 = lich[-1]; p2 = lich[-2] if len(lich) >= 2 else None
    ra['truoc'] = p1.get('tong'); ra['tang'] = p1.get('tong') is not None and moi['tong'] > p1['tong']
    ket_cu = p1.get('ket') or {}
    for s, v in moi['shot'].items():
        a = p1['shot'].get(s)
        if not v['ma']: continue
        if a is not None:
            if set(v['ma']) & set(a['ma']) and len(v['ma']) >= len(a['ma']): ra['ket'][s] = int(ket_cu.get(s, 0)) + 1
            if not a['ma'] and any(s in r['shot'] for r in lich):
                (ra['tai_phat'] if a.get('bam') and v.get('bam') and a['bam'] != v['bam'] else ra['lo_sau_0']).append(s)
        if p2 and a is not None and s in p2['shot']:
            b = p2['shot'][s]
            if (b['ma'] and set(b['ma']) == set(v['ma']) and set(a['ma']) != set(v['ma'])) or \
               (b.get('bam') and b['bam'] == v.get('bam') and a.get('bam') != v.get('bam')):
                ra['ping_pong'].append(s)
    return ra


def tim_sach(lich, s):
    """vòng gần nhất shot s sạch (0 NẶNG) -> vòng hoặc None."""
    for r in reversed(lich):
        x = r['shot'].get(str(s))
        if x is not None and not x['ma']: return r.get('vong')
    return None


def luu_sach(P, layout, sach):
    """HD-043: chép ô layout của các shot sạch vào kiem/d4/sach/<shot>.json (bản sạch mới nhất). -> {shot: đường dẫn}."""
    d = pathlib.Path(P) / 'kiem' / 'd4' / 'sach'; ra = {}
    for x in (layout.get('shots') if isinstance(layout, dict) else None) or []:
        s = str(x.get('shot'))
        if s in sach:
            d.mkdir(parents=True, exist_ok=True); f = d / ('%s.json' % s)
            f.write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding='utf8', newline='\n'); ra[s] = f
    return ra


DIEU_CAM = ('Không sửa luật máy, luat_sb, kiem_anh, md 05 (bộ luật đã đóng băng theo tập).',
            'Không chạy chuỗi tay (chuoi.sh, python -c chạm tập): mọi vòng qua `tools/chay_khau.py 4.3 --tap <tập>`.',
            'Không sửa shot ngoài phiếu; shot đã sạch bị khoá (xem danh sách khoá).',
            'Không thêm vòng ngoài trần; shot kẹt đi làn thang / miễn, không mài.')


def viet_phieu(P, s, loi, lich, so_do=None, thang=(), khoa=()):
    """HD-040: phiếu một shot -> kiem/d4/phieu/<shot>.md (lỗi + số đo + bậc đã thử + lịch sử 3 vòng + điều cấm)."""
    s = str(s); L = ['# Phiếu shot %s' % s, '', '## Lỗi NẶNG (bảng hợp nhất)']
    L += ['- %s — %s (nguồn: %s)' % (d['ma'], d['loi'], ', '.join(d['nguon'])) for d in loi] or ['- không']
    L += ['', '## Số đo máy']
    if so_do: L += ['- %s: %s' % (k, json.dumps(v, ensure_ascii=False)[:200]) for k, v in list(so_do.items())[:12]]
    else: L.append('- (chưa có số đo trong bộ nhớ ảnh do_anh_cache.json / luat.json)')
    L += ['', '## Bậc thang đã thử'] + (['- bậc %s · ứng viên %s' % (b, n) for b, n in thang] or ['- chưa thử bậc nào'])
    L += ['', '## Lịch sử 3 vòng']
    for r in lich[-3:]:
        x = r['shot'].get(s) or {}
        L.append('- vòng %s (%s): %s · băm %s' % (r.get('vong'), r.get('gio', '')[11:16], ', '.join(x.get('ma') or []) or 'sạch', x.get('bam', '?')))
    if not lich: L.append('- (vòng đầu)')
    L += ['', '## Điều cấm'] + ['- ' + c for c in DIEU_CAM]
    if khoa: L.append('- Shot khoá (đã sạch, không đụng): ' + ', '.join(sorted(khoa, key=_so_shot)))
    f = pathlib.Path(P) / 'kiem' / 'd4' / 'phieu' / ('%s.md' % s); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('\n'.join(L) + '\n', encoding='utf8', newline='\n')
    return f


def so_do_shot(P, s):
    """số đo của shot từ bộ nhớ ảnh (kiem/storyboard/do_anh_cache.json, phần X) hoặc dòng luat.json; thiếu -> {}."""
    s = str(s); ra = {}
    f = pathlib.Path(P) / 'kiem' / 'storyboard' / 'do_anh_cache.json'
    if f.is_file():
        try:
            c = json.loads(f.read_text(encoding='utf8'))
            if isinstance(c, dict) and isinstance(c.get('shot'), dict) and isinstance(c.get('muc'), dict):   # khuôn phần X: shot -> băm -> số đo
                v = c['muc'].get(c['shot'].get(s))
                if isinstance(v, dict): ra.update(v)
                c = {}
            for k, v in (c.items() if isinstance(c, dict) else []):
                if isinstance(v, dict) and str(v.get('shot')) == s: ra.update({kk: vv for kk, vv in v.items() if kk not in ('shot', 'bam')}); break
                if k == s and isinstance(v, dict): ra.update(v); break
        except ValueError: pass
    for r in ('kiem/storyboard/luat.json', 'kiem/may/luat.json'):
        for x in doc_loi(pathlib.Path(P) / r) or []:
            if str(x.get('shot')) == s and x.get('muc') in ('VUA', 'CHAP_NHAN'): ra.setdefault('khac_' + x['ma'], x.get('loi', ''))
    return ra


def viet_de_mien(P, s, loi, lich, lan):
    """HD-042: shot kẹt lần 3 -> đề cho Opus độc lập xét miễn / ghi nợ (không thêm vòng)."""
    s = str(s); L = ['# Đề xét miễn shot %s (kẹt %s vòng liền)' % (s, lan), '',
                     'Trả lời **bằng tiếng Việt**. Không sửa file. Đọc phiếu `kiem/d4/phieu/%s.md`.' % s, '',
                     'Mỗi lỗi dưới đây MỘT dòng: `mã — MIEN|KHONG — lý do người xem có hiểu sai không`.', '']
    L += ['- %s — %s' % (d['ma'], d['loi']) for d in loi]
    L += ['', 'Ghi kết quả bằng: `python -I -X utf8 tools/chay_khau.py mien --shot %s --ma <mã> --ket MIEN|KHONG --tap <tập>`' % s,
          '(1 phiếu/lỗi; KHONG -> ghi nợ, đi tiếp. Vòng chính KHÔNG chờ shot này: đi tiếp trên bản tốt nhất.)']
    f = pathlib.Path(P) / 'kiem' / 'd4' / ('de_mien_%s.md' % s); f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text('\n'.join(L) + '\n', encoding='utf8', newline='\n')
    return f


# ---------------- HD-025: lệnh python -c chạm tập trong transcript ----------------
def dem_python_c(d4, P, now=None, phien_moi=None):
    """-> {chủ khoảng (khâu, dạng hiện: mã theo bảng của tập): số lệnh Bash/PowerShell `python ... -c` có nhắc tới thư mục tập} trong các phiên của sổ + agent phụ."""
    ph = sorted({e.get('phien') for e in d4.ev if e.get('phien')} | ({phien_moi} if phien_moi else set()))
    if not ph or not d4.ev: return {}
    ten = pathlib.Path(P).name; K = d4.khoang(now or time.time()); ra = {}
    mau = re.compile(r'python\S*\s(?:[^|;&\n]*?\s)?-c\s')
    for f in [p for i in ph for p in glob.glob(str(pathlib.Path.home() / ('.claude/projects/*/%s.jsonl' % i)))]:
        for g in [f] + glob.glob(str(pathlib.Path(f).with_suffix('') / 'subagents' / '*.jsonl')):
            try: h = open(g, encoding='utf8', errors='replace')
            except OSError: continue
            for l in h:
                if '"tool_use"' not in l or '-c' not in l: continue
                try: j = json.loads(l)
                except ValueError: continue
                m = j.get('message') or {}
                for b in (m.get('content') if isinstance(m, dict) and isinstance(m.get('content'), list) else []):
                    if not isinstance(b, dict) or b.get('type') != 'tool_use' or b.get('name') not in ('Bash', 'PowerShell'): continue
                    c = (b.get('input') or {}).get('command', '')
                    if ten not in c or not mau.search(c) or not j.get('timestamp'): continue
                    t = _ts(j['timestamp'])
                    chu = next((c_ for c_, a, z in K if a <= t < z), None)
                    if chu: h_ = _hien(P, chu); ra[h_] = ra.get(h_, 0) + 1   # khoá HIỆN (mã theo bảng của tập): chỉ kiem_moc đọc để in
            h.close()
    return ra


def main():
    import argparse
    a = argparse.ArgumentParser(description='Trần dải 4 (chỉ đọc)'); a.add_argument('--tap', required=True); a = a.parse_args()
    so = mo_so(a.tap)
    for l in bang(so): print(l)
    for l in bang_lenh(so): print('  ' + l)
    n = [e for e in so.d4.ev if e['loai'] == 'no']
    print('nợ trần: %d' % len(n)); [print('  -', e.get('khau') or 'shot %s' % e.get('shot'), e.get('ly', '')) for e in n]
    return 0


if __name__ == '__main__':
    sys.exit(main())
