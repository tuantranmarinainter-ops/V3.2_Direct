"""Nhập nhánh B: giọng đã duyệt + chữ của giọng + (nếu có) video mẫu. Quyền: chữ > giọng > video mẫu.

Chữ giữ 100% (không sửa, không thêm, không bớt một ký tự của từ nào); giờ LUÔN đo lại từ giọng; srt chỉ để đối chiếu;
video mẫu chỉ cho số đo. Đọc đường dẫn từ phiếu (b.giong, b.chu, b.video_mau).
Lệnh:  python -I -X utf8 tools/tap_phim/nhap_nhanh_b.py --phim <tập> <lệnh>
  kiem     B.1 file có thật, đọc được, có tiếng, có chữ
  khop     B.2 nghe giọng (faster-whisper; --tu-san <json có bam_giong khớp giọng> dùng bản nghe sẵn), chữ lấy từ file, giờ lấy từ
           máy nghe, liệt kê chỗ lệch và câu phải nghe lại → b0/dau_vao/b_khop.json (bản nghe để dùng lại: b_nghe.json)
  mo       B.3 mổ video mẫu ra số (tools/phan_tich_nhip_ro.py) → b0/mau/nhip.json + dấu ảnh, dấu tiếng cho máy kiểm không chép
  khung    B.4 + B.5 khung suy ngược (Claude điền) → b0/dau_vao/b_suy_nguoc.json; điền rồi thì kiểm: từ đỏ, vai, đạo cụ phải có trong chữ
  xuat     ra bộ file bàn giao CÙNG lược đồ với nhánh A: bang_duyet_thoai.json và sub.json (thư mục b1), b0/dau_vao/loi_mp3.json
  tat_ca   kiem + khop + mo + khung (B.6 = phieu_dau_vao.py kiem)
Thoát 1 khi có LỖI.
"""
import argparse, difflib, hashlib, json, pathlib, re, subprocess, sys, unicodedata
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import may_dem as MD

GOC = MD.GOC
VAI_TRO = ['mo', 'luat', 'gai', 'leo_thang', 'day', 'twist', 'giai', 'ket']
KIEU_SHOT = {'mo': 'toàn đọc được luật trong 1 giây đầu', 'luat': 'trung + chữ/số trên vật', 'gai': 'cận vật gài bí mật, giữ hình', 'leo_thang': 'trung, máy đẩy',
             'day': 'cận mặt, máy đứng', 'twist': 'cận vật gài (nhắc lại khung của câu gài) rồi mặt phản ứng', 'giai': 'toàn → cận một hành động', 'ket': 'nhắc lại khung của câu mở'}
NGUONG = {'khop_toi_thieu': 0.80, 'lech_srt_s': 0.30, 'cum_tu': 3, 'doan_tu': 8}


def duong(P, x):
    p = pathlib.Path(x or '')
    return p if p.is_absolute() else P / p


def bam(f):
    return hashlib.sha1(f.read_bytes()).hexdigest()


def bd(s):
    s = unicodedata.normalize('NFD', s.lower()).replace('đ', 'd')
    return re.sub(r'[^a-z0-9]', '', ''.join(c for c in s if unicodedata.category(c) != 'Mn'))


def co_dau(s):
    return re.sub(r'[\W_]', '', unicodedata.normalize('NFC', s.lower()))


def doc_chu(f):
    """[câu] nguyên văn + [(t0,t1)] của srt hoặc None. txt: mỗi dòng có chữ là một câu."""
    tho = f.read_bytes()
    for bang_ma in ('utf-8-sig', 'utf-16' if tho[:2] in (b'\xff\xfe', b'\xfe\xff') else 'utf-8'):
        try: s = tho.decode(bang_ma); break
        except UnicodeDecodeError: continue
    else: raise ValueError('file chữ không phải UTF-8')
    s = s.replace('\r\n', '\n').replace('\r', '\n')
    if f.suffix.lower() != '.srt':
        return [l.strip() for l in s.split('\n') if l.strip()], None
    cau, gio = [], []
    g = lambda x: sum(float(v) * k for v, k in zip(x.replace(',', '.').split(':'), (3600, 60, 1)))
    for kh in re.split(r'\n[ \t]*\n', s.strip()):
        L = kh.split('\n'); i = next((n for n, l in enumerate(L) if '-->' in l), None)
        if i is None: continue
        a, b = [x.strip().split()[0] for x in L[i].split('-->')]
        loi = ' '.join(x.strip() for x in L[i + 1:] if x.strip())
        if loi: cau.append(loi); gio.append((g(a), g(b)))
    return cau, gio


def dai_am(f):
    try:
        return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.strip())
    except ValueError:
        return 0.0


def co_luong(f, loai):
    return bool(subprocess.run(['ffprobe', '-v', 'error', '-select_streams', loai, '-show_entries', 'stream=index', '-of', 'csv=p=0', str(f)], capture_output=True, text=True).stdout.strip())


def am(f, hz=16000):
    import numpy as np
    return np.frombuffer(subprocess.run(['ffmpeg', '-v', 'error', '-i', str(f), '-vn', '-ac', '1', '-ar', str(hz), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32)


# ---------- B.1 ----------
def kiem(P, ph):
    b, r = ph.get('b') or {}, []
    g, c, v = (duong(P, b.get(k)) for k in ('giong', 'chu', 'video_mau'))
    if not b.get('giong') or not g.is_file(): r.append(('LOI', 'THIẾU', 'B.1 file giọng (bắt buộc): %s' % (b.get('giong') or 'chưa điền b.giong')))
    elif dai_am(g) <= 0.5 or not co_luong(g, 'a'): r.append(('LOI', 'THIẾU', 'B.1 file giọng không có tiếng đọc được: %s' % g.name))
    else:
        a = am(g)
        if not len(a) or float((a ** 2).mean()) ** .5 < 1e-3: r.append(('LOI', 'THIẾU', 'B.1 file giọng gần như im lặng: %s' % g.name))
    if not b.get('chu') or not c.is_file(): r.append(('LOI', 'THIẾU', 'B.1 file chữ của giọng (bắt buộc, txt/srt): %s' % (b.get('chu') or 'chưa điền b.chu')))
    elif c.suffix.lower() not in ('.txt', '.srt'): r.append(('LOI', 'THIẾU', 'B.1 file chữ phải là .txt hoặc .srt: %s' % c.name))
    else:
        try: cau = doc_chu(c)[0]
        except ValueError as e: cau = None; r.append(('LOI', 'THIẾU', 'B.1 %s: %s' % (c.name, e)))
        if cau == []: r.append(('LOI', 'THIẾU', 'B.1 file chữ rỗng: %s' % c.name))
    if not b.get('video_mau'): r.append(('CB', 'THIẾU', 'B.1 không có video mẫu: dùng phong cách sẵn của V4'))
    elif not v.is_file(): r.append(('LOI', 'THIẾU', 'B.1 video mẫu đã ghi trên phiếu nhưng không thấy file: %s' % b['video_mau']))
    elif not co_luong(v, 'v'): r.append(('LOI', 'THIẾU', 'B.1 video mẫu không có hình: %s' % v.name))
    elif not co_luong(v, 'a'): r.append(('CB', 'THIẾU', 'B.1 video mẫu không có tiếng: bỏ số đo tiếng'))
    return r


# ---------- B.2 ----------
def nghe(f, lang='vi', model='large-v3'):
    from faster_whisper import WhisperModel
    m = WhisperModel(model, device='cpu', compute_type='int8', cpu_threads=8, local_files_only=True)
    seg, _ = m.transcribe(am(f), language=lang, word_timestamps=True, vad_filter=True, temperature=0)
    return [{'w': w.word.strip(), 't0': round(float(w.start), 3), 't1': round(float(w.end), 3)} for g in seg for w in g.words]


class Tieng(list):
    """Giờ các cú bật tiếng; `.to` = mỗi 10 ms có tiếng hay không."""
    to = ()

    def lang(s, a, b):
        x = s.to[max(0, int(a * 100)):int(b * 100)]
        return len(x) > 0 and float(sum(x)) / len(x) < 0.1


def cu_bat(f):
    """Giờ các cú bật tiếng sau khoảng lặng ≥ 60 ms (đo từ sóng âm, không qua máy nghe)."""
    import numpy as np
    e = duong_bao(am(f), buoc=0.01); r = Tieng()
    if len(e) < 10: return r
    ng = max(np.percentile(e, 95) * 0.12, 1e-3); to = e > ng
    r += [i * 0.01 for i in range(1, len(e)) if to[i] and not to[max(0, i - 6):i].any()]; r.to = to
    return r


def gop_so(tu):
    """Máy nghe tách số "5" + ".000": gộp lại một từ, nếu không giờ của từ sau bị chia sai."""
    ra = []
    for w in tu:
        if ra and re.match(r'^[.,:]\d', w['w']) and re.search(r'\d$', ra[-1]['w']): ra[-1] = {'w': ra[-1]['w'] + w['w'], 't0': ra[-1]['t0'], 't1': w['t1']}
        else: ra.append(dict(w))
    return ra


def can_chu(cau, tu, dai, bat=()):
    """Chữ từ file, giờ từ máy nghe. Từ không nghe thấy thì chia khoảng trống giữa hai từ khớp theo độ dài chữ (ghi vào lệch)."""
    T = [{'cau': i + 1, 'w': w, 'k': bd(w)} for i, c in enumerate(cau) for w in c.split()]
    co = [t for t in T if t['k']]
    N = [w for w in gop_so(tu) if bd(w['w'])]
    for i, w in enumerate(N):   # từ nén về một mốc (máy nghe hụt đuôi): chữ dùng được, giờ thì không
        w['nen'] = w['t1'] - w['t0'] < 0.005 and any(abs(N[j]['t0'] - w['t0']) < 0.005 for j in (i - 1, i + 1) if 0 <= j < len(N))
    lech = []; khop = 0
    for op, a0, a1, b0, b1 in difflib.SequenceMatcher(None, [t['k'] for t in co], [bd(w['w']) for w in N], autojunk=False).get_opcodes():
        if op == 'equal':
            for t, w in zip(co[a0:a1], N[b0:b1]):
                if not w['nen']: t.update(t0=w['t0'], t1=w['t1'], do=1)
            for t, w in zip(co[a0:a1], N[b0:b1]):  # cùng chữ khác dấu (giờ / giơ): vẫn khớp giờ, nhưng phải báo
                if co_dau(t['w']) != co_dau(w['w']): lech.append({'loai': 'khac_dau', 'cau': t['cau'], 'chu': t['w'], 'nghe': w['w'], 't0': w['t0'], 't1': w['t1']})
            khop += a1 - a0; continue
        # cùng số từ mà khác chữ (máy nghe sai chính tả): giờ từng từ vẫn dùng được
        if op == 'replace' and a1 - a0 == b1 - b0:
            for t, w in zip(co[a0:a1], N[b0:b1]):
                if not w['nen']: t.update(t0=w['t0'], t1=w['t1'], do=1)
        elif op == 'replace':
            for t in co[a0:a1]:
                if not any(w['nen'] for w in N[b0:b1]): t.update(kep=(N[b0]['t0'], N[b1 - 1]['t1']))
        x = N[b0:b1]
        lech.append({'loai': {'replace': 'khac', 'delete': 'giong_thieu', 'insert': 'giong_thua'}[op], 'cau': co[min(a0, len(co) - 1)]['cau'],
                     'chu': ' '.join(t['w'] for t in co[a0:a1]), 'nghe': ' '.join(w['w'] for w in x),
                     't0': x[0]['t0'] if x else None, 't1': x[-1]['t1'] if x else None, 'n_chu': a1 - a0, 'n_nghe': sum(not w['nen'] for w in x)})
    i = 0
    while i < len(T):
        if T[i].get('do'): i += 1; continue
        j = i
        while j < len(T) and not T[j].get('do'): j += 1
        kep = [t['kep'] for t in T[i:j] if t.get('kep')]
        a = max(T[i - 1]['t1'] if i else 0.0, kep[0][0] if kep else 0.0)
        b = min(T[j]['t0'] if j < len(T) else dai, kep[-1][1] if kep else 1e9)
        b = max(a, b)
        tong = sum(max(1, len(t['k'])) for t in T[i:j]); x = a
        for t in T[i:j]:
            d = (b - a) * max(1, len(t['k'])) / tong
            t.update(t0=round(x, 3), t1=round(x + d, 3)); x += d
        i = j
    for j, t in enumerate(T):   # máy nghe hay sai mép ±0,15 s: kéo đầu từ về cú bật tiếng thật (từ không nghe thấy: ±0,35 s)
        g = [x for x in bat if abs(x - t['t0']) <= (0.15 if t.get('do') else 0.35) and x < t['t1'] and (j == 0 or x > T[j - 1]['t0'] + 0.02)]
        if g: t['t0'] = round(min(g, key=lambda x: abs(x - t['t0'])), 3)
        elif hasattr(bat, 'lang') and t.get('do'):   # máy nghe đặt đầu từ vào khoảng lặng: cú bật kế mới là đầu từ thật
            x = next((x for x in bat if t['t0'] + 0.15 < x <= t['t0'] + 0.40), None)
            if x and x < t['t1'] + 0.05 and bat.lang(t['t0'] - 0.02, x - 0.01): t['t0'] = round(x, 3); t['t1'] = max(t['t1'], round(x + 0.05, 3))
    cuoi = 0.0
    for t in T:   # giờ không lùi, hai từ liền nhau cách ít nhất 40 ms (không sinh cụm rỗng giờ)
        t['t0'] = round(max(t['t0'], cuoi), 3); t['t1'] = round(max(t['t1'], t['t0'] + 0.04), 3); cuoi = t['t0'] + 0.04
        t.pop('kep', None); t.pop('k', None); t['do'] = t.get('do', 0)
    ke, dau = dai, len(T)   # đuôi rỗng giờ: dồn ngược mỗi từ ít nhất 60 ms, lấy chỗ của các từ ngay trước
    for j in range(len(T) - 1, -1, -1):
        if T[j]['t0'] <= ke - 0.03: break
        T[j].update(t0=round(max(0.0, ke - 0.06), 3), do=0); ke = T[j]['t0']; dau = j
    for j in range(max(0, dau - 1), len(T)):
        n = T[j + 1]['t0'] if j + 1 < len(T) else dai
        T[j]['t1'] = round(n if j >= dau else min(T[j]['t1'], n), 3)
    for n in sorted({t['cau'] for t in T[dau:]}): lech.append({'loai': 'gio_don', 'cau': n, 'chu': ' '.join(t['w'] for t in T[dau:] if t['cau'] == n), 'nghe': 'giờ dồn ở đuôi', 't0': None, 't1': None})
    return T, lech, khop / max(1, len(co))


def nghe_lai(T, lech, bat):
    """{câu: lý do} những câu máy không chắc: người dùng phải nghe lại, máy không tự tính là đạt."""
    r = {}
    for n in sorted({t['cau'] for t in T}):
        t = next(x for x in T if x['cau'] == n); ly = []
        for x in lech:
            if x['cau'] == n and x['loai'] in ('khac', 'khac_dau', 'giong_thieu', 'gio_don'): ly.append('máy nghe "%s"' % x['nghe'][:30] if x['loai'] != 'gio_don' else 'giờ dồn ở đuôi')
        if not t['do']: ly.append('đầu câu không có mốc nghe')
        elif hasattr(bat, 'lang') and bat.lang(t['t0'] - 0.05, t['t0'] + 0.12): ly.append('đầu câu %.2f s rơi vào khoảng lặng' % t['t0'])
        if ly: r[n] = '; '.join(dict.fromkeys(ly))
    return r


def khop(P, ph, tu_san=None, lang='vi', model='large-v3'):
    b = ph['b']; g, c = duong(P, b['giong']), duong(P, b['chu'])
    cau, gio = doc_chu(c); dai = dai_am(g)
    if tu_san:
        d = json.loads(pathlib.Path(tu_san).read_text(encoding='utf8'))
        if not isinstance(d, dict) or d.get('bam_giong') != bam(g): raise MD.TuChoi('bản nghe sẵn không mang dấu băm của đúng giọng này (bam_giong): là json của giọng khác hoặc bản cũ, nghe lại')
        tu = d['tu']
    else:
        tu = nghe(g, lang, model)
    if tu and max(w['t1'] for w in tu) > dai + 0.5: raise MD.TuChoi('mốc nghe tới %.1f s, giọng chỉ %.1f s: sai bản nghe' % (max(w['t1'] for w in tu), dai))
    bat = cu_bat(g); T, lech, tile = can_chu(cau, tu, dai, bat)
    for i, (a, _) in enumerate(gio or []):
        d = next((t for t in T if t['cau'] == i + 1), None)
        if d and abs(d['t0'] - a) > NGUONG['lech_srt_s']:
            lech.append({'loai': 'srt_lech_gio', 'cau': i + 1, 'chu': cau[i], 'nghe': 'srt %.2f s, giọng %.2f s (dùng giờ giọng)' % (a, d['t0']), 't0': a, 't1': None})
    r = {'bam_giong': bam(g), 'bam_chu': bam(c), 'dai': round(dai, 3), 'tile_khop': round(tile, 4), 'cau': cau, 'tu': T, 'lech': lech, 'nghe_lai': nghe_lai(T, lech, bat), 'nghe': tu}
    f = P / 'b0/dau_vao/b_khop.json'; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(r, ensure_ascii=False, indent=0), encoding='utf8')
    (f.parent / 'b_nghe.json').write_text(json.dumps({'bam_giong': r['bam_giong'], 'tu': tu}, ensure_ascii=False), encoding='utf8')
    return r


# ---------- B.3 ----------
def duong_bao(a, hz=16000, buoc=0.02):
    import numpy as np
    n = int(hz * buoc); m = len(a) // n
    return np.sqrt((a[:m * n].reshape(m, n) ** 2).mean(1) + 1e-12) if m else np.zeros(0)


def dau_anh(im):
    import cv2
    g = cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (9, 8), interpolation=cv2.INTER_AREA)
    return ''.join('1' if x else '0' for x in (g[:, 1:] > g[:, :-1]).flatten())


def mo(P, ph, chep_loi=False):
    import cv2, numpy as np
    v = duong(P, ph['b']['video_mau']); ra = P / 'b0/mau'; ra.mkdir(parents=True, exist_ok=True)
    cap = cv2.VideoCapture(str(v)); fps = cap.get(cv2.CAP_PROP_FPS) or 30; N = int(cap.get(cv2.CAP_PROP_FRAME_COUNT))
    srt = v.with_suffix('.srt')
    if not srt.is_file():
        srt = ra / '_khong_loi.srt'; srt.write_text('1\n00:00:00,000 --> 00:00:01,000\n-\n', encoding='utf8')
    p = subprocess.run([sys.executable, '-I', '-X', 'utf8', str(GOC / 'tools/phan_tich_nhip_ro.py'), str(v), str(srt), str(ra)], capture_output=True, text=True, encoding='utf8', errors='replace')
    f = next(iter(sorted(ra.glob('*nhip*.json'))), None)
    if p.returncode or not f: raise RuntimeError('phan_tich_nhip_ro.py hỏng: ' + (p.stderr or p.stdout)[-200:])
    d = json.loads(f.read_text(encoding='utf8')); shots = d['shots']
    chu_hop = 0
    for s in shots:
        cap.set(cv2.CAP_PROP_POS_FRAMES, min(N - 1, int((s['t0'] + s['t1']) / 2 * fps))); ok, im = cap.read()
        if not ok: continue
        s['dau'] = dau_anh(im); h = im.shape[0]
        vung = cv2.cvtColor(im[int(h * .55):int(h * .85)], cv2.COLOR_BGR2GRAY)
        mep = (vung > 230).mean() if vung.size else 0   # chữ sub trắng dày ở 1/3 dưới
        s['co_chu'] = bool(0.004 < mep < 0.25 and cv2.Canny(vung, 120, 240).mean() > 4); chu_hop += s['co_chu']
    dai = [s['dai'] for s in shots] or [0]
    tom = {'dai_s': round(N / fps, 2), 'so_shot': len(shots), 'shot_phut': round(len(shots) / max(1e-6, N / fps) * 60, 1),
           'shot_trung_vi_s': round(float(np.median(dai)), 2), 'kieu_may': {k: sum(s['loai'] == k for s in shots) for k in sorted({s['loai'] for s in shots})},
           'ti_le_shot_co_chu': round(chu_hop / max(1, len(shots)), 2)}
    e = duong_bao(am(v)) if co_luong(v, 'a') else np.zeros(0)
    if len(e) > 10:
        t = np.diff(np.log(e + 1e-4)); tom['tieng_bat_phut'] = round(int((t > 1.5).sum()) / (len(e) * .02) * 60, 1)
        np.save(ra / 'duong_bao_tieng.npy', e.astype(np.float32))
    (ra / 'so_do.json').write_text(json.dumps({'tom_tat': tom, 'shots': shots, 'co_canh': 'CHƯA ĐO BẰNG MÁY: agent xem lưới khung giữa shot, điền cỡ/VFX/SFX theo loại, không tả nội dung'}, ensure_ascii=False, indent=0), encoding='utf8')
    if chep_loi and co_luong(v, 'a'):
        (ra / 'loi_mau.json').write_text(json.dumps(nghe(v), ensure_ascii=False), encoding='utf8')
    if not (ra / 'ten_cam.txt').exists():
        (ra / 'ten_cam.txt').write_text('# mỗi dòng một tên riêng của video mẫu (nhân vật, kênh, biển hiệu): không được xuất hiện trong tập, trừ khi có sẵn trong chữ của người dùng\n', encoding='utf8')
    return tom


# ---------- B.4, B.5 ----------
def khung(P, ph):
    """Chưa có: sinh khung. Có rồi: kiểm mọi thứ suy ra đều dẫn được về câu chữ. Trả [(mức, nhóm, nội dung)]."""
    f = P / 'b0/dau_vao/b_suy_nguoc.json'; cau = doc_chu(duong(P, ph['b']['chu']))[0]
    if not f.exists():
        f.parent.mkdir(parents=True, exist_ok=True)
        f.write_text(json.dumps({'_': 'B.4: mỗi mục ghi số câu làm bằng chứng. B.5: vai_tro mỗi câu là một trong %s; kiểu shot theo vai trò, không theo giây.' % VAI_TRO,
                                 'luat_the_gioi': {'loi': '', 'cau': []}, 'vai': [], 'boi_canh': [], 'dao_cu': [], 'twist': {'loi': '', 'cau': []}, 'tu_do': [],
                                 'cau': [{'cau': i + 1, 'loi': c, 'vai_tro': '', 'kieu_shot': ''} for i, c in enumerate(cau)]}, ensure_ascii=False, indent=1), encoding='utf8')
        return [('CB', 'THIẾU', 'B.4/B.5 đã sinh khung b0/dau_vao/b_suy_nguoc.json, Claude chưa điền')]
    d = json.loads(f.read_text(encoding='utf8')); r = []; chu = ' '.join(bd(w) for c in cau for w in c.split())
    so = {i + 1 for i in range(len(cau))}; chung = lambda c: isinstance(c, list) and c and all(n in so for n in c)
    if [x['loi'] for x in d['cau']] != cau: r.append(('LOI', 'LỆCH', 'B.5 chữ trong b_suy_nguoc.json khác file chữ: chữ giữ 100%'))
    for x in d['tu_do']:
        if ' '.join(bd(w) for w in str(x).split()) not in chu: r.append(('LOI', 'LỆCH', 'B.4 từ đỏ "%s" không có trong chữ' % x))
    for k in ('vai', 'boi_canh', 'dao_cu'):
        for x in d[k]:
            if not isinstance(x, dict) or x.get('ten') != 'không có' and not chung(x.get('cau')): r.append(('LOI', 'LỆCH', 'B.4 %s "%s" không ghi câu làm bằng chứng' % (k, x)))
    for k in ('luat_the_gioi', 'twist'):
        o = d.get(k) or {}
        if not str(o.get('loi') or '').strip(): r.append(('LOI', 'THIẾU', 'B.4 %s trống (không có thì ghi "không có")' % k))
        elif o['loi'] != 'không có' and not chung(o.get('cau')): r.append(('LOI', 'LỆCH', 'B.4 %s thiếu hoặc sai câu làm bằng chứng' % k))
    for k in ('vai', 'boi_canh', 'dao_cu'):
        if not d[k]: r.append(('LOI', 'THIẾU', 'B.4 %s trống (không có thì ghi {"ten": "không có"})' % k))
    if not d['tu_do']: r.append(('LOI', 'THIẾU', 'B.4 chưa chọn từ đỏ (H9)'))
    vt = [x.get('vai_tro') for x in d['cau']]
    for x in d['cau']:
        if x.get('vai_tro') and x['vai_tro'] not in VAI_TRO: r.append(('LOI', 'LỆCH', 'B.5 câu %d vai trò lạ "%s"' % (x['cau'], x['vai_tro'])))
    if all(vt):
        for v in ('mo', 'ket'):
            if v not in vt: r.append(('CB', 'RỦI RO', 'B.5 không câu nào có vai trò "%s"' % v))
        if 'twist' in vt and 'gai' not in vt[:vt.index('twist')]: r.append(('CB', 'LỜI YẾU', 'B.5 có twist mà không câu nào gài trước (chỉ báo, không sửa lời)'))
        for x in d['cau']: x['kieu_shot'] = x.get('kieu_shot') or KIEU_SHOT[x['vai_tro']]
        f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8')
    else: r.append(('LOI', 'THIẾU', 'B.5 còn %d câu chưa gán vai trò' % sum(not x for x in vt)))
    return r


def loi_yeu(cau):
    """Báo một lần, không sửa."""
    r = []
    dai = [i + 1 for i, c in enumerate(cau) if len(c.split()) > 30]
    if dai: r.append('câu dài hơn 30 từ: %s' % dai[:8])
    if cau and len(cau[0].split()) > 22: r.append('câu mở %d từ (Hook ~18)' % len(cau[0].split()))
    lap = [i + 1 for i in range(1, len(cau)) if [bd(w) for w in cau[i].split()] == [bd(w) for w in cau[i - 1].split()]]
    if lap: r.append('câu lặp y hệt câu trước: %s' % lap[:8])
    return r


# ---------- B.6 (phieu_dau_vao.py kiem gọi) ----------
def kiem_cho_phieu(P, ph):
    r = kiem(P, ph); b = ph['b']
    if any(m == 'LOI' for m, _, _ in r): return r
    g, c = duong(P, b['giong']), duong(P, b['chu']); f = P / 'b0/dau_vao/b_khop.json'
    if not f.exists(): return r + [('LOI', 'THIẾU', 'B.2 chưa khớp giọng–chữ: chạy nhap_nhanh_b.py khop')]
    k = json.loads(f.read_text(encoding='utf8'))
    if k['bam_giong'] != bam(g) or k['bam_chu'] != bam(c): return r + [('LOI', 'LỆCH', 'B.2 giọng hoặc chữ đã đổi sau khi khớp: chạy lại khop')]
    if k['tile_khop'] < NGUONG['khop_toi_thieu']:
        r.append(('LOI', 'LỆCH', 'B.2 chỉ khớp %.0f%% từ (cần ≥ %.0f%%): giọng và chữ không cùng một bản' % (k['tile_khop'] * 100, NGUONG['khop_toi_thieu'] * 100)))
    if k['lech']:
        r.append(('CB' if b.get('da_xem_lech') else 'LOI', 'LỆCH', 'B.2 %d chỗ lệch giọng–chữ%s: ' % (len(k['lech']), '' if b.get('da_xem_lech') else ' (người dùng xem rồi đặt b.da_xem_lech=true; chữ vẫn giữ 100%)')
                  + ' ; '.join('câu %s [%s] chữ "%s" ↔ nghe "%s"' % (x['cau'], x['loai'], x['chu'][:40], x['nghe'][:40]) for x in k['lech'][:12])))
    if b.get('video_mau') and not (P / 'b0/mau/so_do.json').exists(): r.append(('LOI', 'THIẾU', 'B.3 chưa mổ video mẫu: chạy nhap_nhanh_b.py mo'))
    for x in k['lech']:   # cả đoạn thừa/thiếu: không phải nghe sai chính tả, người dùng xem rồi cũng không cho qua
        a, b = x.get('n_chu', 0), x.get('n_nghe', 0)
        if a >= NGUONG['doan_tu'] and b < a / 2: r.append(('LOI', 'LỆCH', 'B.2 ĐOẠN THIẾU câu %s: chữ có mà giọng không đọc "%s"' % (x['cau'], x['chu'][:60])))
        if b >= NGUONG['doan_tu'] and a < b / 2: r.append(('LOI', 'LỆCH', 'B.2 ĐOẠN THỪA %.1f s: giọng đọc mà file chữ không có "%s"' % (x['t0'], x['nghe'][:60])))
    if k.get('nghe_lai'): r.append(('CB', 'RỦI RO', 'B.2 PHẢI NGHE LẠI %d câu: %s' % (len(k['nghe_lai']), ' ; '.join('câu %s (%s)' % z for z in list(k['nghe_lai'].items())[:15]))))
    if (P / 'b0/dau_vao/b_suy_nguoc.json').exists(): r += khung(P, ph)
    else: r.append(('LOI', 'THIẾU', 'B.4/B.5 chưa có khung suy ngược: chạy nhap_nhanh_b.py khung rồi điền'))
    r += [('CB', 'LỜI YẾU', x + ' (chỉ báo, không sửa)') for x in loi_yeu(k['cau'])]
    return r


# ---------- xuất bộ bàn giao cùng lược đồ ----------
def cat_cum(T, tu_do):
    """Cụm 1–3 chữ liền nhau, ngắt ở dấu câu; từ đỏ 1–2 chữ nằm trọn trong một cụm, mỗi cụm ≤ 1 từ đỏ."""
    do = [[bd(x) for x in str(d).split()] for d in tu_do]; k = [bd(t['w']) for t in T]; nhan = [None] * len(T); i = 0
    while i < len(T):
        m = max((d for d in do if d and k[i:i + len(d)] == d), key=len, default=None)
        for j in range(i, i + len(m or [])): nhan[j] = i
        i += len(m) if m else 1
    cum, cur = [], []
    for j, t in enumerate(T):
        moi = cur and (len(cur) >= NGUONG['cum_tu'] and not (nhan[j] is not None and nhan[cur[-1]] == nhan[j])
                       or re.search(r'[.,;:!?…]["”’)]*$', T[cur[-1]]['w'])
                       or nhan[j] is not None and nhan[j] != nhan[cur[-1]] and (any(nhan[c] is not None for c in cur) or len(cur) + sum(1 for x in nhan if x == nhan[j]) > NGUONG['cum_tu']))
        if moi: cum.append(cur); cur = []
        cur = cur + [j]
    if cur: cum.append(cur)
    ra = []
    for c in cum:
        d = [j for j in c if nhan[j] is not None]
        ra.append({'chu': ' '.join(T[j]['w'] for j in c), 'do': ' '.join(T[j]['w'] for j in d).strip('.,;:!?…"“”'), 't_do': T[d[0]]['t0'] if d else None,
                   't0': T[c[0]]['t0'], 't1': T[c[-1]]['t1']})
    return ra


def xuat(P, ph):
    k = json.loads((P / 'b0/dau_vao/b_khop.json').read_text(encoding='utf8'))
    if k['bam_chu'] != bam(duong(P, ph['b']['chu'])) or k['bam_giong'] != bam(duong(P, ph['b']['giong'])): raise MD.TuChoi('giọng/chữ đổi sau khi khớp: chạy lại khop')
    f = P / 'b0/dau_vao/b_suy_nguoc.json'; sn = json.loads(f.read_text(encoding='utf8')) if f.exists() else {'tu_do': [], 'cau': []}
    vt = {x['cau']: x.get('vai_tro') or '' for x in sn['cau']}; nl = {int(a): b for a, b in (k.get('nghe_lai') or {}).items()}
    bang, sub, n_do, ten_nhip = [], [], 0, {}   # nhịp là SỐ như tập mẫu: đổi vai trò câu thì sang nhịp kế; tên nhịp ở bảng "nhip"
    for i, loi in enumerate(k['cau']):
        n = i + 1; T = [t for t in k['tu'] if t['cau'] == n]; cs = cat_cum(T, sn['tu_do']); v = vt.get(n) or 'chua_gan'
        if list(ten_nhip.values())[-1:] != [v]: ten_nhip[str(len(ten_nhip) + 1)] = v
        nhip = len(ten_nhip)
        bang.append({'cau': n, 'nhip': nhip, 'vai': 'K', 'loi': loi, 'so_tu': len(loi.split()), 't0': T[0]['t0'], 't1': T[-1]['t1'],
                     'do': [c['do'] for c in cs if c['do']],
                     'cum': [{'cum': c['chu'].replace(c['do'], '*%s*' % c['do'], 1) if c['do'] else c['chu'], 't0': c['t0']} for c in cs], 'nghe_lai': nl.get(n, '')})
        for c in cs:
            n_do += bool(c['do'])
            sub.append({'cau': n, 'cum': c['chu'], 'tu_do': c['do'], 't0_ms': round(c['t0'] * 1000), 't1_ms': max(round(c['t1'] * 1000), round(c['t0'] * 1000) + 1),
                        't_do_ms': round(c['t_do'] * 1000) if c['do'] else None, 'loai': 'nhan' if c['do'] else 'thoai', 'nhip': nhip, 'vai': 'K'})
    for a, c in zip(sub, sub[1:]): a['t1_ms'] = max(a['t0_ms'], min(a['t1_ms'], c['t0_ms']))
    (P / 'b1').mkdir(exist_ok=True)
    kq = {'tong_giay': k['dai'], 'so_cau': len(bang), 'so_tu': sum(x['so_tu'] for x in bang), 'tu_do': n_do, 'tu_do_moi_phut': round(n_do / max(1e-6, k['dai']) * 60, 1), 'bo_doan_whisper': []}
    w = lambda f, x: f.write_text(json.dumps(x, ensure_ascii=False, indent=1), encoding='utf8')
    w(P / 'b1' / 'bang_duyet_thoai.json', {'kq': kq, 'nhip': ten_nhip, 'cau': bang}); w(P / 'b1' / 'sub.json', sub)
    w(P / 'b0/dau_vao/loi_mp3.json', {'bam_giong': k['bam_giong'], 'cau': [{'t0': x['t0'], 't1': x['t1'], 'loi': x['loi']} for x in bang], 'tu': [{'w': t['w'], 't0': t['t0'], 't1': t['t1']} for t in k['tu']]})
    if ' '.join(' '.join(s['cum'] for s in sub).split()) != ' '.join(' '.join(k['cau']).split()):
        raise RuntimeError('MẤT CHỮ: sub khác file chữ')
    return kq


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--phim', required=True); ap.add_argument('lenh', choices=['kiem', 'khop', 'mo', 'khung', 'xuat', 'tat_ca'])
    ap.add_argument('--tu-san'); ap.add_argument('--lang', default='vi'); ap.add_argument('--model', default='large-v3'); ap.add_argument('--chep-loi-mau', action='store_true')
    a = ap.parse_args(); P = MD.goc_tap(a.phim); ph = MD.phieu_cua(P)
    if not ph or ph.get('nhanh') != 'B': print('[nhánh B] tập không có phiếu nhánh B: không làm gì'); return 2
    r = kiem(P, ph)
    for m, n, x in r: print(m, n, '·', x)
    if any(m == 'LOI' for m, _, _ in r): return 1
    if a.lenh in ('khop', 'tat_ca'):
        try: k = khop(P, ph, a.tu_san, a.lang, a.model)
        except MD.TuChoi as e: print('LOI LỆCH · B.2', e); return 1
        print('[B.2] %d câu, %d từ · khớp %.1f%% · %d chỗ lệch' % (len(k['cau']), len(k['tu']), k['tile_khop'] * 100, len(k['lech'])))
        for n, x in k['nghe_lai'].items(): print('   PHẢI NGHE LẠI câu %s: %s' % (n, x))
        for x in k['lech'][:30]: print('   lệch câu %s [%s] chữ "%s" ↔ nghe "%s"' % (x['cau'], x['loai'], x['chu'], x['nghe']))
    if a.lenh in ('mo', 'tat_ca') and ph['b'].get('video_mau'): print('[B.3]', json.dumps(mo(P, ph, a.chep_loi_mau), ensure_ascii=False))
    if a.lenh in ('khung', 'tat_ca'):
        r = khung(P, ph)
        for m, n, x in r: print(m, n, '·', x)
        if any(m == 'LOI' for m, _, _ in r): return 1
    if a.lenh == 'xuat': print('[B] xuất', json.dumps(xuat(P, ph), ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
