"""Kiểu dịch sub (nhánh B không giọng): video mẫu + sub tiếng nước ngoài → kịch bản Việt dịch sát, chấm như skill A.

Phiếu dùng nhánh A (lời được sửa khi cổng trượt) + `b.video_mau` (mp4) + `b.chu` (sub gốc .srt). Không cần file giọng:
giờ câu gốc lấy từ .srt; giọng Việt lồng sau khi khoá lời. Ảnh video chỉ để tham khảo (TR-019), không đưa vào tập.

Lệnh:  python -I -X utf8 -B tools/tap_phim/sub_dich.py --phim <tập> <lệnh>
  goc    kiểm mp4 + srt, ghi b0/dau_vao/sub_goc.json (số câu, giờ, chữ gốc, độ dài video); chép srt cạnh mp4 cho `mo`
  mo     tách shot (nhap_nhanh_b.mo) + 10 khung mỗi shot (khung10_mau.py) → b0/mau/so_do.json, khung10/sNN.jpg (10 khung một shot);
         tạo khuôn phiếu tham khảo b0/mau/tham_khao.md (agent Sonnet xem tờ lưới rồi điền)
  kiem   sau khi Opus viết lời Việt: đối chiếu b1/doi_chieu_dich.txt (dòng `câu Việt|câu gốc đầu|câu gốc cuối`),
         mọi câu gốc phải được dịch (bỏ câu thì ghi `0|a|b|bỏ: lý do`), tên cấm (ten_cam.txt) không lọt, ước giờ đọc
  duyet  sau 5c đạt: soạn gói Duyệt dịch b1/duyet_dich.md (số liệu, kiểm dịch sát, 7 điều xương, Việt hoá, câu bỏ, việc cần xem)
  dat    ghi kết quả Duyệt dịch: --ai "<ai duyệt>" --ly-do "<lý do>" [--chua "<chỗ chưa ưng>"] → dòng `Duyệt dịch: đạt|chưa`
         (che_do tu_dong: phiên tự duyệt, ai = "tự duyệt"; ban / thu_cong: hỏi người dùng rồi mới ghi)
Thoát 0 sạch · 1 có LỖI · 2 thiếu đầu vào.
"""
import argparse, json, pathlib, re, shutil, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import nhap_nhanh_b as NB

GOC = NB.GOC
NGUONG = {'ti_le_cau_min': 0.6, 'ti_le_cau_max': 1.6, 'lech_gio': 0.25}
MUC_THAM_KHAO = ['Bối cảnh (nơi, giờ, thời tiết)', 'Cỡ cảnh + góc máy', 'Chuyển động máy', 'Nhân vật (dáng, trang phục, không tên riêng)',
                 'Đạo cụ', 'Ánh sáng + màu', 'VFX / chữ trên hình', 'Ghi chú dựng lại bằng Roblox']


def phieu(P):
    f = P / 'b0/phieu_dau_vao.json'
    if not f.is_file(): raise SystemExit('[sub_dich] thiếu b0/phieu_dau_vao.json')
    return json.loads(f.read_text(encoding='utf8'))


def goc(P, ph):
    b = ph.get('b') or {}; r = []
    v, c = NB.duong(P, b.get('video_mau')), NB.duong(P, b.get('chu'))
    if not b.get('video_mau') or not v.is_file(): r.append(('LOI', 'thiếu video mẫu b.video_mau: %s' % (b.get('video_mau') or 'trống')))
    elif not NB.co_luong(v, 'v'): r.append(('LOI', 'video mẫu không có hình: %s' % v.name))
    if not b.get('chu') or not c.is_file(): r.append(('LOI', 'thiếu sub gốc b.chu: %s' % (b.get('chu') or 'trống')))
    elif c.suffix.lower() != '.srt': r.append(('LOI', 'sub gốc phải là .srt (cần giờ từng câu): %s' % c.name))
    if r: return r, None
    cau, gio = NB.doc_chu(c)
    if not cau or not gio: return [('LOI', 'srt không đọc được giờ hoặc rỗng: %s' % c.name)], None
    dai = NB.dai_am(v)
    d = {'video': str(b['video_mau']), 'sub': str(b['chu']), 'bam_sub': NB.bam(c), 'dai_video': round(dai, 2),
         'cau': [{'so': i + 1, 't0': round(a, 3), 't1': round(e, 3), 'goc': t} for i, (t, (a, e)) in enumerate(zip(cau, gio))]}
    d['tong_tu_goc'] = sum(len(x['goc'].split()) for x in d['cau'])
    if gio[-1][0] > dai: r.append(('LOI', 'câu srt cuối bắt đầu %.1f s, video chỉ %.1f s: sai cặp file' % (gio[-1][0], dai)))
    elif gio[-1][1] > dai + 1: r.append(('CB', 'đuôi câu srt cuối tràn tới %.1f s, video %.1f s (thường gặp, bỏ qua)' % (gio[-1][1], dai)))
    f = P / 'b0/dau_vao/sub_goc.json'; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8')
    canh = v.with_suffix('.srt')
    if canh.resolve() != c.resolve() and not canh.exists(): shutil.copyfile(c, canh)   # nhap_nhanh_b.mo đọc srt cùng tên với mp4
    return r, d


def mo(P, ph):
    tom = NB.mo(P, ph)
    p = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(GOC / 'tools/tap_phim/khung10_mau.py'), '--phim', str(P)], capture_output=True, text=True, encoding='utf8', errors='replace')
    if p.returncode: raise SystemExit('[sub_dich] khung10_mau.py hỏng: ' + (p.stderr or p.stdout)[-300:])
    sd = json.loads((P / 'b0/mau/so_do.json').read_text(encoding='utf8'))
    f = P / 'b0/mau/tham_khao.md'
    if not f.exists():
        dong = ['# Phiếu tham khảo từ video mẫu (chỉ tham khảo, không chép; tên riêng ghi vào ten_cam.txt)', '',
                'Agent Sonnet xem các tờ `b0/mau/khung10/sNN.jpg` (mỗi ảnh = 10 khung của shot NN), điền mỗi shot một khối. Ô không thấy ghi "không rõ".', '']
        for s in sd['shots']:
            dong += ['## Shot %d · %.1f–%.1f s · máy đo: %s' % (s.get('so', sd['shots'].index(s) + 1), s['t0'], s['t1'], s.get('loai', '?'))] + ['- %s: ' % m for m in MUC_THAM_KHAO] + ['']
        dong += ['## Tổng hợp', '- Danh sách bối cảnh (gộp shot cùng nơi): ', '- Danh sách đạo cụ chính: ', '- Kiểu máy hay dùng: ', '- Tên riêng phải cấm (chép sang ten_cam.txt): ']
        f.write_text('\n'.join(dong) + '\n', encoding='utf8')
    return tom, len(sd['shots'])


def doc_loi(P):
    t = json.loads((P / 'tap.json').read_text(encoding='utf8')) if (P / 'tap.json').is_file() else {}
    f = NB.duong(P, t.get('loi') or 'nguon/loi.txt')
    if not f.is_file(): return f, None
    cau = {}
    for d in f.read_text(encoding='utf8').splitlines():
        p = d.split('|')
        if len(p) >= 5 and p[0].strip().isdigit(): cau[int(p[0])] = p[4].strip()
    return f, cau


def kiem(P, ph):
    r = []
    fg = P / 'b0/dau_vao/sub_goc.json'
    if not fg.is_file(): return [('LOI', 'thiếu b0/dau_vao/sub_goc.json: chạy goc trước')]
    g = json.loads(fg.read_text(encoding='utf8')); n_goc = len(g['cau'])
    c = NB.duong(P, g['sub'])
    if c.is_file() and NB.bam(c) != g['bam_sub']: r.append(('LOI', 'sub gốc đã đổi sau khi chạy goc: chạy goc lại'))
    fl, viet = doc_loi(P)
    if viet is None: return r + [('LOI', 'chưa có file lời Việt: %s' % fl)]
    if not viet: return r + [('LOI', 'file lời không có dòng câu `số|nhịp|cảm xúc|ai|lời`: %s' % fl.name)]
    fd = P / 'b1/doi_chieu_dich.txt'
    if not fd.is_file(): return r + [('LOI', 'thiếu b1/doi_chieu_dich.txt (dòng `câu Việt|câu gốc đầu|câu gốc cuối`)')]
    phu = set(); ke = 0
    for i, d in enumerate(fd.read_text(encoding='utf8').splitlines(), 1):
        d = d.strip()
        if not d or d.startswith('#'): continue
        p = [x.strip() for x in d.split('|')]
        if len(p) < 3 or not all(x.lstrip('-').isdigit() for x in p[:3]): r.append(('LOI', 'doi_chieu_dich dòng %d sai khuôn: %s' % (i, d[:60]))); continue
        v, a, e = map(int, p[:3])
        if not (1 <= a <= e <= n_goc): r.append(('LOI', 'doi_chieu_dich dòng %d: câu gốc %d–%d ngoài 1–%d' % (i, a, e, n_goc))); continue
        if v == 0:
            if len(p) < 4 or not p[3].lower().startswith('bỏ'): r.append(('LOI', 'doi_chieu_dich dòng %d: bỏ câu gốc phải ghi `bỏ: lý do`' % i))
        elif v not in viet: r.append(('LOI', 'doi_chieu_dich dòng %d: câu Việt %d không có trong file lời' % (i, v)))
        elif a < ke: r.append(('LOI', 'doi_chieu_dich dòng %d: dịch sát phải giữ thứ tự câu gốc (%d sau %d)' % (i, a, ke)))
        ke = max(ke, a); phu |= set(range(a, e + 1))
    thieu = sorted(set(range(1, n_goc + 1)) - phu)
    if thieu: r.append(('LOI', 'câu gốc chưa dịch, chưa ghi bỏ: %s' % ', '.join(map(str, thieu[:20]))))
    tl = len(viet) / max(1, n_goc)
    if not NGUONG['ti_le_cau_min'] <= tl <= NGUONG['ti_le_cau_max']: r.append(('LOI', 'số câu Việt %d / câu gốc %d = %.2f, ngoài %.1f–%.1f: không còn là dịch sát' % (len(viet), n_goc, tl, NGUONG['ti_le_cau_min'], NGUONG['ti_le_cau_max'])))
    fc = P / 'b0/mau/ten_cam.txt'
    if fc.is_file():
        cam = [x.strip() for x in fc.read_text(encoding='utf8').splitlines() if x.strip() and not x.startswith('#')]
        for so, t in viet.items():
            for ten in cam:
                if re.search(r'(?<!\w)%s(?!\w)' % re.escape(ten), t, re.I): r.append(('LOI', 'câu %d có tên cấm của video mẫu: %s' % (so, ten)))
    else: r.append(('CB', 'chưa có b0/mau/ten_cam.txt: chạy mo và điền tên riêng của video mẫu'))
    try: td = float(str(ph.get('toc_do_giong') or '').replace(',', '.'))
    except ValueError: td = 0
    if td > 0 and g['dai_video'] > 0:
        uoc = sum(len(t.split()) for t in viet.values()) / td
        if abs(uoc - g['dai_video']) / g['dai_video'] > NGUONG['lech_gio']: r.append(('CB', 'ước giờ đọc %.0f s (tốc độ %.1f tiếng/s) lệch video %.0f s quá %d%%' % (uoc, td, g['dai_video'], NGUONG['lech_gio'] * 100)))
    return r


def muc(s, tieu):   # mục '## …tieu…' tới mục '## ' kế tiếp
    m = re.search(r'^## [^\n]*%s[^\n]*\n.*?(?=^## |\Z)' % re.escape(tieu), s, re.M | re.S)
    return m.group(0).strip() if m else ''


def soat_5c(P):   # (True/False/None, đoạn) từ mục "Tự soát 7 điều" cuối b1/bang_xuong.md
    f = P / 'b1/bang_xuong.md'
    d = muc(f.read_text(encoding='utf8'), '7 điều') if f.is_file() else ''
    if not d: return None, ''
    return ('7/7 ĐẠT' in d or d.count('**ĐẠT**') >= 7) and 'TRƯỢT' not in d, d


def trang_thai_duyet(P):   # True đạt · False chưa ưng · None chưa duyệt (dòng cuối `Duyệt dịch: …` trong b1/duyet_dich.md)
    f = P / 'b1/duyet_dich.md'
    ds = re.findall(r'^Duyệt dịch: (đạt|chưa)', f.read_text(encoding='utf8'), re.M) if f.is_file() else []
    return None if not ds else ds[-1] == 'đạt'


def duyet(P, ph):
    g = json.loads((P / 'b0/dau_vao/sub_goc.json').read_text(encoding='utf8'))
    fl, viet = doc_loi(P); viet = viet or {}
    r = kiem(P, ph); ok5, d5 = soat_5c(P)
    bx = (P / 'b1/bang_xuong.md').read_text(encoding='utf8') if (P / 'b1/bang_xuong.md').is_file() else ''
    bo = []
    fd = P / 'b1/doi_chieu_dich.txt'
    for d in (fd.read_text(encoding='utf8').splitlines() if fd.is_file() else []):
        q = [x.strip() for x in d.split('|')]
        if len(q) >= 4 and q[0] == '0': bo.append('sub %s–%s: %s' % (q[1], q[2], q[3]))
    tu = sum(len(t.split()) for t in viet.values())
    try: td = float(str(ph.get('toc_do_giong') or '4.9').replace(',', '.'))
    except ValueError: td = 4.9
    cd = ph.get('che_do') or 'ban'
    o = ['# Duyệt dịch · %s' % P.name, '',
         'Cổng duyệt của kiểu dịch, đặt sau 5c và trước đọc mù. Chế độ `%s`: %s.' % (cd, 'phiên tự duyệt, ghi lý do' if cd == 'tu_dong' else 'chờ bạn chọn nút trong chat'), '',
         '## Số liệu', '| Mục | Giá trị |', '|---|---|',
         '| Sub gốc | %d dòng, %d từ, video %.1f s |' % (len(g['cau']), g['tong_tu_goc'], g['dai_video']),
         '| Lời Việt | %d câu, %d tiếng, ước %.0f s ở %.1f tiếng/giây |' % (len(viet), tu, tu / td, td),
         '| Tỉ lệ câu Việt / dòng sub | %.2f (cho phép %.1f–%.1f) |' % (len(viet) / max(1, len(g['cau'])), NGUONG['ti_le_cau_min'], NGUONG['ti_le_cau_max']),
         '| Kiểm dịch sát (D4) | %s |' % ('ĐẠT' if not any(m == 'LOI' for m, _ in r) else '%d LỖI' % sum(m == 'LOI' for m, _ in r)),
         '| Soát 7 điều xương (5c) | %s |' % {True: 'ĐẠT', False: 'TRƯỢT', None: 'chưa soát'}[ok5], '']
    if r: o += ['## Máy báo (D4)'] + ['- %s %s' % ('LỖI' if m == 'LOI' else 'báo', x) for m, x in r] + ['']
    o += ['## Câu sub đã bỏ'] + (['- ' + x for x in bo] or ['- không bỏ câu nào']) + ['']
    vh = muc(bx, 'Việt hoá')
    if vh: o += [vh, '']
    if d5: o += [d5, '']
    o += ['## Bạn cần xem', '- Thẻ **So Anh ↔ Việt**: câu Việt có sát nghĩa câu gốc không, có câu nào lạc giọng trẻ con Việt không.',
          '- Thẻ **Việt hoá**: tên, tuổi, nơi chốn đổi có hợp không.', '- Thẻ **Bảng xương**: 13 xương có đúng cốt gốc không.',
          '- Thẻ **Video mẫu**: phiếu tham khảo 52 shot (chỉ tham khảo dựng, không chép).', '',
          'Trạng thái: CHỜ DUYỆT', '']
    f = P / 'b1/duyet_dich.md'; cu = f.read_text(encoding='utf8') if f.is_file() else ''
    giu = '\n'.join(l for l in cu.splitlines() if l.startswith('Duyệt dịch: '))   # giữ lịch sử duyệt khi soạn lại
    f.write_text('\n'.join(o) + ('\n' + giu + '\n' if giu else ''), encoding='utf8')
    return f, ok5, r


def dat(P, ai, ly_do, chua=''):
    import datetime
    f = P / 'b1/duyet_dich.md'
    if not f.is_file(): return 'chưa có b1/duyet_dich.md: chạy duyet trước'
    if soat_5c(P)[0] is not True: return '5c chưa ĐẠT: không duyệt dịch được (cổng chặn)'
    kq = 'chưa' if chua else 'đạt'
    with f.open('a', encoding='utf8') as w:
        w.write('Duyệt dịch: %s · %s · %s · %s%s\n' % (kq, ai, datetime.datetime.now().strftime('%d/%m/%Y %H:%M'), ly_do, (' · chưa ưng: ' + chua) if chua else ''))
    return ''


def in_ra(r, ten):
    for m, x in r: print('  %s %s' % ('LỖI' if m == 'LOI' else 'báo', x))
    n = sum(m == 'LOI' for m, _ in r)
    print('[sub_dich %s] %s' % (ten, 'ĐẠT' if not n else '%d LỖI' % n))
    return 1 if n else 0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--phim', required=True); ap.add_argument('lenh', choices=['goc', 'mo', 'kiem', 'duyet', 'dat'])
    ap.add_argument('--ai', default=''); ap.add_argument('--ly-do', default=''); ap.add_argument('--chua', default='')
    a = ap.parse_args(); P = pathlib.Path(a.phim).resolve(); ph = phieu(P)
    if a.lenh == 'goc':
        r, d = goc(P, ph)
        if d: print('  %d câu gốc, %d từ, video %.1f s → b0/dau_vao/sub_goc.json' % (len(d['cau']), d['tong_tu_goc'], d['dai_video']))
        return in_ra(r, 'goc') if d else max(2, in_ra(r, 'goc'))
    if a.lenh == 'mo':
        if not (P / 'b0/dau_vao/sub_goc.json').is_file(): print('[sub_dich mo] chạy goc trước'); return 2
        tom, n = mo(P, ph)
        print('  %d shot, %s → b0/mau/khung10/, phiếu b0/mau/tham_khao.md' % (n, json.dumps(tom, ensure_ascii=False)))
        return 0
    if a.lenh == 'duyet':
        if not (P / 'b0/dau_vao/sub_goc.json').is_file(): print('[sub_dich duyet] chạy goc trước'); return 2
        f, ok5, r = duyet(P, ph)
        print('  gói Duyệt dịch → %s (5c %s)' % (f.relative_to(P), {True: 'ĐẠT', False: 'TRƯỢT', None: 'chưa soát'}[ok5]))
        return 0 if ok5 and not any(m == 'LOI' for m, _ in r) else 1
    if a.lenh == 'dat':
        if not a.ai or not a.ly_do: print('[sub_dich dat] cần --ai và --ly-do'); return 2
        e = dat(P, a.ai, a.ly_do, a.chua)
        print('[sub_dich dat] ' + (e or 'đã ghi Duyệt dịch: %s' % ('chưa' if a.chua else 'đạt'))); return 1 if e else 0
    return in_ra(kiem(P, ph), 'kiem')


if __name__ == '__main__':
    sys.exit(main())
