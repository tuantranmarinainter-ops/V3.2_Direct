# -*- coding: utf-8 -*-
"""Bước 1S (K4) · Sub nhịp: đọc lời đã duyệt bằng ElevenLabs, lấy mốc giờ từng chữ, ra sub.json.

Khoá API chỉ đọc từ biến môi trường ELEVENLABS_API_KEY (không ghi khoá vào file, không in ra).
Cấu hình không bí mật (giọng, model, khoảng lặng): tools/elevenlabs_cau_hinh.json.

Dùng:
  python -I -X utf8 tools/elevenlabs_sub.py giong                         # liệt kê giọng trong tài khoản
  python -I -X utf8 tools/elevenlabs_sub.py thu  <bang_duyet_thoai.json>  # KHÔNG gọi API: kiểm cụm khớp lời, đếm ký tự
  python -I -X utf8 tools/elevenlabs_sub.py doc  <bang_duyet_thoai.json> [--ra <thư mục b1>] [--cau 1-10]
  python -I -X utf8 tools/elevenlabs_sub.py dung <bang_duyet_thoai.json> [--ra <thư mục b1>]  # dựng lại từ cache, không gọi API

Ra (trong <thư mục b1>, mặc định cạnh file bảng duyệt):
  giong_11/cNNN.mp3 + cNNN.json   từng câu (cache theo băm lời+giọng+model+cài đặt; chạy lại không tốn tiền)
  giong_11/narration.mp3 + narration.json   cả phim ghép, lines[].start/end (cùng dạng tools/giong_capcut_b7.py)
  sub.json   mỗi cụm: cau, cum, tu_do, t0_ms, t1_ms, t_do_ms, loai, nhip
  Tập có phiếu niêm phong (tools/tap_phim/phieu_dau_vao.py): 1 lượt doc + 1 lượt sửa câu lỗi, trong trần ký tự trên phiếu,
  máy đếm chặn TRƯỚC khi gọi API; sub.json là danh sách cụm (cùng lược đồ nhánh B). Tập cũ chạy như trước.
In bảng tự chấm 1S (ĐẠT/TRƯỢT) và độ lệch so với giây ước tính ở 1C+.
"""
import argparse
import base64
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request

API = 'https://api.elevenlabs.io/v1'
CAU_HINH = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'elevenlabs_cau_hinh.json')
MAC_DINH = {
    'voice_id': '',
    'model_id': 'eleven_v3',
    'output_format': 'mp3_44100_128',
    'voice_settings': {'stability': 0.5, 'similarity_boost': 0.75, 'style': 0.0, 'use_speaker_boost': True},
    'language_code': 'vi',
    'khoang_lang_s': 0.2,
    'mat_do_do_phut': [6, 12],  # H9
}


def cau_hinh():
    c = dict(MAC_DINH)
    if os.path.exists(CAU_HINH):
        c.update(json.load(open(CAU_HINH, encoding='utf-8')))
    return c


def khoa():
    k = os.environ.get('ELEVENLABS_API_KEY', '').strip()
    if not k:
        sys.exit('THIẾU khoá: đặt biến môi trường ELEVENLABS_API_KEY (bạn tự đặt; Claude không nhập khoá).')
    return k


def goi(duong, body=None):
    req = urllib.request.Request(API + duong, method='POST' if body is not None else 'GET',
                                 headers={'xi-api-key': khoa(), 'Content-Type': 'application/json', 'Accept': 'application/json'},
                                 data=json.dumps(body).encode('utf-8') if body is not None else None)
    try:
        with urllib.request.urlopen(req, timeout=120) as r:
            return json.loads(r.read().decode('utf-8'))
    except urllib.error.HTTPError as e:
        sys.exit('LỖI API %d %s: %s' % (e.code, duong.split('?')[0], e.read().decode('utf-8', 'replace')[:300]))


# ---------- khớp cụm với lời ----------
def bo_dau_sao(s):
    return s.replace('*', '')


def tu_do_cua(cum):
    m = re.findall(r'\*([^*]+)\*', cum)
    return m[0].strip() if m else ''


def _mau(chuoi):
    """Regex tìm cụm trong lời: các từ cách nhau bởi dấu câu/khoảng trắng bất kỳ, không phân biệt hoa thường."""
    tu = [re.escape(t) for t in re.findall(r'\w+', unicodedata.normalize('NFC', chuoi))]
    return re.compile(r'(?<!\w)' + r'\W+'.join(tu) + r'(?!\w)', re.I) if tu else None


def khop_cum(loi, cums):
    """Trả [(i0, i1)] vị trí ký tự của từng cụm trong lời, theo thứ tự; None nếu cụm không khớp."""
    loi = unicodedata.normalize('NFC', loi)
    vt, con_tro = [], 0
    for c in cums:
        m = _mau(bo_dau_sao(c))
        hit = m.search(loi, con_tro) if m else None
        if not hit or loi[con_tro:hit.start()].strip(' ,.;:!?…"“”\'-–—()'):
            vt.append(None)
            continue
        vt.append((hit.start(), hit.end()))
        con_tro = hit.end()
    du = loi[con_tro:].strip(' ,.;:!?…"“”\'-–—()')
    return vt, du


# ---------- thời gian ----------
def moc_ky_tu(al, i0, i1):
    """Giờ bắt đầu ký tự i0 và kết thúc ký tự i1-1 (bỏ khoảng trắng ở hai đầu)."""
    ch, a, b = al['characters'], al['character_start_times_seconds'], al['character_end_times_seconds']
    while i0 < i1 and ch[i0].isspace():
        i0 += 1
    while i1 > i0 and ch[i1 - 1].isspace():
        i1 -= 1
    return a[i0], b[i1 - 1]


def bam(loi, c):
    k = json.dumps([loi, c['voice_id'], c['model_id'], c['voice_settings'], c['output_format'], c.get('language_code')],
                   ensure_ascii=False, sort_keys=True)
    return hashlib.sha1(k.encode('utf-8')).hexdigest()[:12]


def doc_cau(cau, c, thu_muc, goi_api=True):
    """Một câu → (đường mp3, alignment, thời lượng). Có cache."""
    n = cau['cau']
    loi = unicodedata.normalize('NFC', cau['loi'])
    fj, fm = os.path.join(thu_muc, 'c%03d.json' % n), os.path.join(thu_muc, 'c%03d.mp3' % n)
    h = bam(loi, c)
    if os.path.exists(fj) and os.path.exists(fm):
        d = json.load(open(fj, encoding='utf-8'))
        if d.get('bam') == h:
            return fm, d['alignment'], False
    if not goi_api:
        sys.exit('Câu %d chưa có trong cache (hoặc lời/giọng đã đổi): chạy lệnh doc.' % n)
    if not c['voice_id']:
        sys.exit('THIẾU voice_id trong %s (chạy lệnh giong để xem danh sách).' % CAU_HINH)
    body = {'text': loi, 'model_id': c['model_id'], 'voice_settings': c['voice_settings']}
    if c.get('language_code'):
        body['language_code'] = c['language_code']
    r = goi('/text-to-speech/%s/with-timestamps?output_format=%s' % (c['voice_id'], c['output_format']), body)
    al = r.get('alignment') or {}
    if not al.get('characters'):
        sys.exit('Câu %d: API không trả mốc giờ (alignment rỗng). Thử model khác trong cấu hình.' % n)
    if ''.join(al['characters']) != loi:
        print('  ⚠ câu %d: chuỗi ký tự trả về khác lời gửi đi; khớp theo chuỗi trả về.' % n)
    open(fm, 'wb').write(base64.b64decode(r['audio_base64']))
    json.dump({'bam': h, 'loi': loi, 'alignment': al}, open(fj, 'w', encoding='utf-8'), ensure_ascii=False)
    return fm, al, True


def thoi_luong(f):
    return float(subprocess.check_output(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', f]).decode())


def ghep_mp3(ds, lang, ra):
    """ds = [(mp3, bắt_đầu_s)]: đặt từng câu đúng giờ, khoảng giữa là lặng."""
    if not shutil.which('ffmpeg'):
        print('  ⚠ không có ffmpeg: bỏ qua ghép narration.mp3')
        return
    inp, f = [], []
    for i, (m, t) in enumerate(ds):
        inp += ['-i', m]
        ms = int(round(t * 1000))
        f.append('[%d:a]adelay=%d|%d[a%d]' % (i, ms, ms, i))
    mix = ''.join('[a%d]' % i for i in range(len(ds))) + 'amix=inputs=%d:normalize=0[v]' % len(ds)
    subprocess.run(['ffmpeg', '-y', '-v', 'error'] + inp + ['-filter_complex', ';'.join(f) + ';' + mix, '-map', '[v]', ra], check=True)


# ---------- tập có phiếu: máy đếm lượt giữ cửa ----------
def tap_cua(bang):
    """Thư mục tập nếu tập đã niêm phong phiếu, không thì None (tập cũ)."""
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'tap_phim'))
    import may_dem
    p = os.path.dirname(os.path.dirname(os.path.abspath(bang)))
    return p if may_dem.co_phieu(p) else None


def xin_luot_giong(tap, cac_cau, c, thu_muc):
    """Trừ lượt và ký tự vào sổ TRƯỚC khi gọi API; hết lượt, vượt trần, nhánh B thì dừng, không gọi."""
    import may_dem
    moi = 0
    for x in cac_cau:
        fj = os.path.join(thu_muc, 'c%03d.json' % x['cau'])
        loi = unicodedata.normalize('NFC', x['loi'])
        if not (os.path.exists(fj) and json.load(open(fj, encoding='utf-8')).get('bam') == bam(loi, c)):
            moi += len(loi)
    if not moi:
        return
    try:
        so = may_dem.So(tap)
        e = so.ghi('giong', loai='sua' if so.tt.giong['doc'] else 'doc', ky_tu=moi)
    except (may_dem.TuChoi, may_dem.SoHong) as x:
        sys.exit('MÁY ĐẾM TỪ CHỐI gọi ElevenLabs: %s' % x)
    print('Lượt giọng "%s": %d ký tự (đã ghi sổ)' % (e['loai'], moi))


# ---------- dựng sub.json + tự chấm ----------
def dung(bang, c, thu_muc, cac_cau, goi_api):
    os.makedirs(thu_muc, exist_ok=True)
    t, lines, sub, ds_mp3, loi_khop, tien = 0.0, [], [], [], [], 0
    for cau in cac_cau:
        mp3, al, moi = doc_cau(cau, c, thu_muc, goi_api)
        tien += len(cau['loi']) if moi else 0
        d = al['character_end_times_seconds'][-1]
        loi = ''.join(al['characters'])
        cums = [x['cum'] for x in cau['cum']]
        vt, du = khop_cum(loi, cums)
        if du:
            loi_khop.append('câu %d: lời còn dư "%s" không nằm trong cụm nào' % (cau['cau'], du[:30]))
        for x, p in zip(cau['cum'], vt):
            if p is None:
                loi_khop.append('câu %d: cụm "%s" không khớp lời' % (cau['cau'], x['cum']))
                continue
            a, b = moc_ky_tu(al, *p)
            do = tu_do_cua(x['cum'])
            t_do = None
            if do:
                m = _mau(do).search(loi, p[0], p[1])
                t_do = round((t + moc_ky_tu(al, m.start(), m.end())[0]) * 1000) if m else None
                if t_do is None:
                    loi_khop.append('câu %d: từ đỏ "%s" không thấy trong cụm' % (cau['cau'], do))
            sub.append({'cau': cau['cau'], 'cum': bo_dau_sao(x['cum']), 'tu_do': do,
                        't0_ms': round((t + a) * 1000), 't1_ms': round((t + b) * 1000), 't_do_ms': t_do,
                        'loai': 'nhan' if do else 'thoai', 'nhip': cau.get('nhip'),
                        'lech_uoc_tinh_ms': round((t + a - x['t0']) * 1000) if 't0' in x else None})
        lines.append({'cau': cau['cau'], 'text': loi, 'start': round(t, 3), 'end': round(t + d, 3)})
        ds_mp3.append((mp3, t))
        t += d + c['khoang_lang_s']
    json.dump({'nguon': 'ElevenLabs', 'voice_id': c['voice_id'], 'model_id': c['model_id'], 'lines': lines},
              open(os.path.join(thu_muc, 'narration.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    if ds_mp3:
        ghep_mp3(ds_mp3, lines, os.path.join(thu_muc, 'narration.mp3'))
    ra = os.path.join(os.path.dirname(thu_muc), 'sub.json')
    ra_sub = {'nguon': os.path.basename(thu_muc) + '/narration.json', 'cum': sub}
    if c.get('_tap_co_phieu'):   # cùng lược đồ với nhánh B và tập mẫu 28/11
        vai = {x['cau']: x.get('vai') for x in cac_cau}
        ra_sub = [dict(x, vai=vai[x['cau']]) for x in sub]
    json.dump(ra_sub, open(ra, 'w', encoding='utf-8'),
              ensure_ascii=False, indent=1)
    return sub, lines, loi_khop, tien, ra


def tu_cham(sub, lines, loi_khop, c):
    hang = []
    chong = [i for i in range(1, len(sub)) if sub[i]['t0_ms'] < sub[i - 1]['t1_ms'] - 1]
    sai = [x for x in sub if x['t0_ms'] >= x['t1_ms']]
    hang.append(('Đủ cụm', not sai and not chong, '%d cụm, %d cụm t0≥t1, %d cụm chồng giờ' % (len(sub), len(sai), len(chong))))
    hang.append(('Khớp lời', not loi_khop, '%d chỗ lệch' % len(loi_khop)))
    do = [x for x in sub if x['tu_do']]
    trong = [x for x in do if x['t_do_ms'] is not None and x['t0_ms'] <= x['t_do_ms'] <= x['t1_ms']]
    phut = (lines[-1]['end'] / 60) if lines else 1
    md = len(do) / phut if phut else 0
    lo, hi = c['mat_do_do_phut']
    gan = [(a['tu_do'], b['tu_do'], b['t_do_ms'] - a['t_do_ms']) for a, b in zip(do, do[1:])
           if a['t_do_ms'] is not None and b['t_do_ms'] is not None and b['t_do_ms'] - a['t_do_ms'] < 1000]
    hang.append(('Từ đỏ', len(trong) == len(do) and lo <= md <= hi and not gan,
                 '%d/%d trong cụm; %.1f từ/phút (H9 %g–%g); %d cặp < 1 s%s' % (
                     len(trong), len(do), md, lo, hi, len(gan), (' (cặp đối lập thì ghi ok): ' + '; '.join('%s→%s %d ms' % g for g in gan[:4])) if gan else '')))
    if sub and lines:
        cuoi = lines[-1]['end'] * 1000 - max(x['t1_ms'] for x in sub)
        hang.append(('Tổng giờ', abs(cuoi) <= 100, 'cụm cuối kết thúc trước hết giọng %d ms' % cuoi))
    return hang


def in_bao_cao(sub, lines, loi_khop, c, tien, ra):
    print('\nBảng tự chấm Bước 1S')
    for ten, ok, chi in tu_cham(sub, lines, loi_khop, c):
        print('  %-9s %s  %s' % (ten, 'ĐẠT ' if ok else 'TRƯỢT', chi))
    for x in loi_khop[:15]:
        print('    · ' + x)
    lech = sorted((abs(x['lech_uoc_tinh_ms']), x['cau'], x['cum']) for x in sub if x.get('lech_uoc_tinh_ms') is not None)
    if lech:
        print('  Lệch so với giây ước tính 1C+: trung vị %d ms, lớn nhất %d ms (câu %d "%s")' % (
            lech[len(lech) // 2][0], lech[-1][0], lech[-1][1], lech[-1][2]))
    if lines:
        print('  Tổng giọng: %.2f s, %d câu' % (lines[-1]['end'], len(lines)))
    print('  Ký tự gửi API lần này: %d' % tien)
    print('Ghi: ' + ra)


def chon_cau(bang, chuoi):
    cau = bang['cau']
    if not chuoi:
        return cau
    a, _, b = chuoi.partition('-')
    a, b = int(a), int(b or a)
    return [x for x in cau if a <= x['cau'] <= b]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('lenh', choices=['giong', 'thu', 'doc', 'dung'])
    ap.add_argument('bang', nargs='?')
    ap.add_argument('--ra')
    ap.add_argument('--cau', help='khoảng câu, vd 1-10')
    a = ap.parse_args()
    c = cau_hinh()
    if a.lenh == 'giong':
        for v in goi('/voices').get('voices', []):
            print('%-24s %-28s %s' % (v['voice_id'], v['name'][:28], ', '.join('%s=%s' % kv for kv in (v.get('labels') or {}).items())[:60]))
        return
    if not a.bang:
        ap.error('thiếu đường dẫn bang_duyet_thoai.json')
    bang = json.load(open(a.bang, encoding='utf-8'))
    cac_cau = chon_cau(bang, a.cau)
    if a.lenh == 'thu':
        loi_khop, ky_tu = [], 0
        for cau in cac_cau:
            ky_tu += len(cau['loi'])
            vt, du = khop_cum(cau['loi'], [x['cum'] for x in cau['cum']])
            loi_khop += ['câu %d: cụm "%s" không khớp lời' % (cau['cau'], x['cum']) for x, p in zip(cau['cum'], vt) if p is None]
            if du:
                loi_khop.append('câu %d: lời còn dư "%s"' % (cau['cau'], du[:30]))
            for x in cau['cum']:
                d = tu_do_cua(x['cum'])
                if d and d not in cau.get('do', []):
                    loi_khop.append('câu %d: từ đỏ "%s" không có trong cột "do"' % (cau['cau'], d))
        print('%d câu, %d ký tự sẽ gửi API (giọng %s, model %s)' % (len(cac_cau), ky_tu, c['voice_id'] or 'CHƯA CHỌN', c['model_id']))
        print('Khớp cụm với lời: %s' % ('ĐẠT' if not loi_khop else 'TRƯỢT, %d chỗ' % len(loi_khop)))
        for x in loi_khop[:20]:
            print('  · ' + x)
        print('Khoá API: %s' % ('có' if os.environ.get('ELEVENLABS_API_KEY') else 'CHƯA ĐẶT ELEVENLABS_API_KEY'))
        sys.exit(1 if loi_khop else 0)
    if a.lenh == 'doc':   # LB-112: không thu giọng khi chưa có phiếu soát câu chữ (Opus) hoặc còn câu NẶNG
        sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), 'phim'))
        import soat_cau
        r = soat_cau.kiem(os.path.dirname(os.path.dirname(os.path.abspath(a.bang))))
        if not r['ok']:
            sys.exit('CỔNG SOÁT CÂU CHỮ (LB-112) CHẶN thu giọng: ' + '; '.join(r['loi']))
    thu_muc = os.path.join(a.ra or os.path.dirname(os.path.abspath(a.bang)), 'giong_11')
    tap = tap_cua(a.bang)
    if tap:
        c['_tap_co_phieu'] = True
        if a.lenh == 'doc':
            khoa()
            xin_luot_giong(tap, cac_cau, c, thu_muc)
    sub, lines, loi_khop, tien, ra = dung(bang, c, thu_muc, cac_cau, goi_api=(a.lenh == 'doc'))
    in_bao_cao(sub, lines, loi_khop, c, tien, ra)


if __name__ == '__main__':
    main()
