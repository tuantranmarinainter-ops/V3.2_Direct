"""1H kịch bản VFX (H20): một file dữ liệu của tập → bảng người đọc + dope sheet VFX, kèm máy kiểm.

Lệnh:  python -I -X utf8 tools/tap_phim/sinh_vfx.py --phim <tập> [--mau]      --mau: in khuôn b1/vfx/vfx.json
Vào: b1/vfx/vfx.json {nhom:{N:"…"}, mau:{M1:[tên, cách dựng]}, vfx:[{id,nhom,cau,tu,den,loai,mau[],nguon,huong,co,mau_sac,so,sinh,phan_ung,
     khoa:[[t,"lệnh"]],ghi}], khong_vfx:{câu:lý do}}; tu/den/t = giây từ đầu câu, 'het' = hết câu. Giờ câu: b1/bang_duyet_thoai.json.
Ra:  b1/vfx/dope_sheet_vfx.json, b1/vfx/kich_ban_vfx.md. Thoát 0 khi 0 LOI, 1 có LOI, 2 thiếu đầu vào.
"""
import argparse, json, pathlib, sys
GOC = pathlib.Path(__file__).resolve().parents[2]; FPS = 30
j = lambda p: json.loads(p.read_text(encoding='utf8'))
O = ('id', 'nhom', 'cau', 'tu', 'den', 'loai', 'mau', 'nguon', 'huong', 'co', 'mau_sac', 'so', 'sinh', 'phan_ung', 'khoa')
KHUON = {'nhom': {'N': 'Nước'}, 'mau': {'M1': ['Tia nước', 'ParticleEmitter Rate 120 …']}, 'vfx': [dict(zip(O, ('N1', 'N', 1, 0, 'het', 'vòi xịt', ['M1'], 'đầu vòi', 'chéo xuống', '4 stud', '(225,242,255)', 'Rate 120', 'Tôi xịt', 'không ai', [[0, 'bật M1']])), ghi='')], 'khong_vfx': {}}


def dung(D, cau):
    loi, tr, thay = [], [], set()
    for e in D['vfx']:
        thieu = [k for k in O if e.get(k) in (None, '', [])]
        if thieu: loi.append('%s: thiếu ô %s' % (e.get('id', '?'), ', '.join(thieu))); continue
        if e['id'] in thay: loi.append('%s: trùng id' % e['id']); continue
        thay.add(e['id']); c = cau.get(e['cau'])
        if not c: loi.append('%s: không có câu %s' % (e['id'], e['cau'])); continue
        g = lambda t: round(c['t1'] if t == 'het' else c['t0'] + t, 2)
        a, b = g(e['tu']), g(e['den'])
        if not c['t0'] <= a < b <= c['t1'] + 1e-6: loi.append('%s: giờ %s–%s ngoài câu %s' % (e['id'], a, b, e['cau']))
        if e['nhom'] not in D['nhom']: loi.append('%s: nhóm %s không có' % (e['id'], e['nhom']))
        loi += ['%s: mẫu %s không có' % (e['id'], m) for m in e['mau'] if m not in D['mau']]; kh = []
        for t, l in e['khoa']:
            x = g(t); kh.append({'t': x, 'f': round(x * FPS), 'lenh': l})
            if not a - 1e-6 <= x <= b + 1e-6: loi.append('%s: khoá %s ngoài track' % (e['id'], t))
        tr.append({'track': 'VFX_' + e['id'], 'id': e['id'], 'nhom': e['nhom'], 'cau': e['cau'], 'shot': 'c%s' % e['cau'], 'tu': a, 'den': b,
                   'tu_f': round(a * FPS), 'den_f': round(b * FPS), 'loai': e['loai'], 'mau': e['mau'], 'nguon': e['nguon'], 'huong': e['huong'], 'co': e['co'],
                   'mau_sac': e['mau_sac'], 'so_luong': e['so'], 'sinh': e['sinh'], 'phan_ung': e['phan_ung'], 'khoa': kh, 'ghi': e.get('ghi', '')})
    return loi, tr


def main():
    a = argparse.ArgumentParser(); a.add_argument('--phim'); a.add_argument('--mau', action='store_true'); a = a.parse_args()
    if a.mau: print(json.dumps(KHUON, ensure_ascii=False, indent=1)); return 0
    P = GOC / (a.phim or '?')
    for f in ('b1/bang_duyet_thoai.json', 'b1/vfx/vfx.json'):
        if not (P / f).exists(): print('LỖI thiếu', f, '(khuôn: --mau)' if 'vfx' in f else ''); return 2
    D = j(P / 'b1/vfx/vfx.json'); loi, tr = dung(D, {c['cau']: c for c in j(P / 'b1/bang_duyet_thoai.json')['cau']}); K = D.get('khong_vfx', {})
    ra = {'phim': P.name, 'fps': FPS, 'gio_tam_theo_cau': True, 'tracks': tr, 'khong_vfx': K}
    (P / 'b1/vfx/dope_sheet_vfx.json').write_text(json.dumps(ra, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
    L = ['# 1H. Kịch bản VFX · ' + P.name, '', 'Giờ theo câu; sinh từ `vfx.json`, không sửa tay.', '', '## Nhóm'] + ['- **%s** %s' % x for x in D['nhom'].items()]
    L += ['', '## Mẫu dựng'] + ['- **%s** %s: %s' % (k, *v) for k, v in D['mau'].items()]
    L += ['', '## Track', '| Track | Câu | Giây (frame) | Loại · mẫu | Nguồn · hướng · cỡ · màu · số | Sinh | Phản ứng | Khoá |', '|--|--|--|--|--|--|--|--|']
    L += ['| %s | %s | %s–%s (%s–%s) | %s · %s | %s | %s | %s | %s |' % (t['track'], t['cau'], t['tu'], t['den'], t['tu_f'], t['den_f'], t['loai'], '+'.join(t['mau']),
          ' · '.join(map(str, (t['nguon'], t['huong'], t['co'], t['mau_sac'], t['so_luong']))), t['sinh'], t['phan_ung'], '; '.join('%s: %s' % (k['t'], k['lenh']) for k in t['khoa'])) for t in tr]
    L += ['', '## Cố ý không VFX'] + ['- câu %s: %s' % x for x in K.items()] + ['', '**Máy kiểm:** %d LOI' % len(loi)] + ['- LOI ' + x for x in loi]
    (P / 'b1/vfx/kich_ban_vfx.md').write_text('\n'.join(L) + '\n', encoding='utf8', newline='\n')
    print(len(tr), 'track · LOI', len(loi)); [print('LOI', x) for x in loi]; return 1 if loi else 0


if __name__ == '__main__': sys.exit(main())
