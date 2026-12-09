"""Nghiệm thu độc lập (E6): người sửa không được tự ghi hết lỗi; người khác soát ảnh ĐÚNG GIÂY bị chê, trước lượt quay đủ.

Lệnh (thêm --phim <tập>):
  them --ma S12-a --shot 12 --giay 23.56 --loi "tay che miệng"        ghi lỗi bị chê
  sua  --ma S12-a --nguoi <tên phiên/agent sửa>                        báo đã sửa (chưa phải hết)
  soat --ma S12-a --nguoi <người khác> --anh <file> --giay-anh 23.56 --kq HET|CON [--ghi "thấy gì"]
  kiem                                                                  thoát 1 nếu còn lỗi chưa được soát HẾT
Cửa ghi: người soát khác mọi người từng sửa lỗi đó; ảnh mở được, chụp sau lần sửa cuối, lệch ≤ 0,1 s. Soát CON đủ 3 lần (H5)
thì thành NỢ: không chặn quay nữa nhưng vẫn in ra để ghi bảng nợ. Sổ: logs/nghiem_thu.json.
"""
import argparse, hashlib, json, pathlib, sys, time
GOC = pathlib.Path(__file__).resolve().parents[2]
VONG = 3


class TuChoi(Exception): pass


def doc(P):
    f = P / 'logs/nghiem_thu.json'
    return json.loads(f.read_text(encoding='utf8')) if f.exists() else []


def luu(P, L):
    (P / 'logs').mkdir(exist_ok=True)
    (P / 'logs/nghiem_thu.json').write_text(json.dumps(L, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


def ten(x): return ' '.join(str(x or '').lower().split())


def tim(L, ma):
    x = next((x for x in L if x['ma'] == ma), None)
    if not x: raise TuChoi('không có lỗi mã ' + str(ma))
    return x


def them(P, ma, shot, giay, loi):
    L = doc(P)
    if not (ma and shot and giay is not None and loi): raise TuChoi('thiếu mã, shot, giây hoặc lỗi')
    if any(x['ma'] == ma for x in L): raise TuChoi('mã %s đã có' % ma)
    L.append({'ma': ma, 'shot': str(shot), 'giay': float(giay), 'loi': loi, 'sua': [], 'soat': []}); luu(P, L)


def sua(P, ma, nguoi):
    L = doc(P); x = tim(L, ma)
    if not ten(nguoi): raise TuChoi('thiếu tên người sửa')
    x['sua'].append({'nguoi': ten(nguoi), 't': time.time()}); luu(P, L)


def soat(P, ma, nguoi, anh, giay_anh, kq, ghi=''):
    L = doc(P); x = tim(L, ma); f = pathlib.Path(anh or ''); f = f if f.is_absolute() else P / f
    if kq not in ('HET', 'CON'): raise TuChoi('kq phải là HET hoặc CON')
    if not x['sua']: raise TuChoi('%s chưa ai sửa' % ma)
    if not ten(nguoi) or ten(nguoi) in {s['nguoi'] for s in x['sua']}: raise TuChoi('người soát trùng người sửa hoặc trống: %s' % nguoi)
    if giay_anh is None or abs(giay_anh - x['giay']) > .1: raise TuChoi('ảnh ở giây %s, lỗi bị chê ở giây %.2f' % (giay_anh, x['giay']))
    if not f.is_file(): raise TuChoi('không có ảnh ' + str(anh))
    try:
        from PIL import Image
        with Image.open(f) as im: im.load(); nho = min(im.size) < 320
    except Exception: raise TuChoi('ảnh không mở được: ' + f.name)
    if nho: raise TuChoi('ảnh quá nhỏ (cần ảnh gốc, cạnh ngắn ≥ 320): ' + f.name)
    if f.stat().st_mtime < x['sua'][-1]['t']: raise TuChoi('ảnh chụp trước lần sửa cuối: ' + f.name)
    x['soat'].append({'nguoi': ten(nguoi), 'anh': f.as_posix(), 'bam': hashlib.sha256(f.read_bytes()).hexdigest()[:16],
                      'lan_sua': len(x['sua']), 'kq': kq, 'ghi': ghi, 't': time.time()}); luu(P, L)


def tinh(x):
    c = x['soat'][-1] if x['soat'] else None
    if c and c['kq'] == 'HET' and c['lan_sua'] == len(x['sua']): return 'HET'
    if len({s['lan_sua'] for s in x['soat'] if s['kq'] == 'CON'}) >= VONG: return 'NO'
    return 'CHO_SOAT' if x['sua'] and (not c or c['lan_sua'] < len(x['sua'])) else 'CHO_SUA'


def kiem(P):
    """(lỗi chặn, nợ chỉ nhắc)"""
    r = {'CHO_SOAT': 'đã sửa, chưa ai soát', 'CHO_SUA': 'chưa sửa xong', 'NO': 'soát CÒN đủ %d vòng, ghi nợ' % VONG}
    d = [(tinh(x), 'nghiệm thu %s · shot %s · %.2f s · %s: %s' % (x['ma'], x['shot'], x['giay'], x['loi'], r.get(tinh(x), ''))) for x in doc(P)]
    return [m for t, m in d if t in ('CHO_SOAT', 'CHO_SUA')], [m for t, m in d if t == 'NO']


def main():
    a = argparse.ArgumentParser(); a.add_argument('lenh', nargs='?', default='kiem', choices=['them', 'sua', 'soat', 'kiem'])
    a.add_argument('--phim', required=True)
    for k in ('ma', 'shot', 'loi', 'nguoi', 'anh', 'kq'): a.add_argument('--' + k)
    a.add_argument('--giay', type=float); a.add_argument('--giay-anh', type=float); a.add_argument('--ghi', default=''); a = a.parse_args()
    P = pathlib.Path(a.phim); P = P if P.is_absolute() else GOC / P
    try:
        if a.lenh == 'them': them(P, a.ma, a.shot, a.giay, a.loi)
        elif a.lenh == 'sua': sua(P, a.ma, a.nguoi)
        elif a.lenh == 'soat': soat(P, a.ma, a.nguoi, a.anh, a.giay_anh, a.kq, a.ghi)
        else:
            loi, no = kiem(P)
            for x in no: print('NỢ ' + x)
            print('\n'.join('LỖI ' + x for x in loi) or 'ĐẠT: mọi lỗi bị chê đã được soát độc lập'); return 1 if loi else 0
        print('đã ghi', a.lenh, a.ma); return 0
    except TuChoi as e: print('TỪ CHỐI:', e); return 5


if __name__ == '__main__': sys.exit(main())
