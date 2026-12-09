"""Gộp phiếu hội đồng kiểm hồ sơ vai (phiếu 6, bước 11b): 2 Opus + 1 Sonnet độc lập.
Chạy: python -I -X utf8 -B tools/phim/gop_hoi_dong_ho_so.py <phiếu1> <phiếu2> <phiếu3> --json <tập>/b1/hoi_dong_ho_so.json
Đọc dòng `LOI: MÃ | khoá | NẶNG/NHẸ | vấn đề | đề xuất` và `KET: …`. Nhóm theo (MÃ, khoá):
  ≥2 người nêu → "sua" (phiên chính tự sửa rồi chạy lại ho_so.py); 1 người → "bao" (hiện trên trang M1, người dùng chọn).
Mức của nhóm = NẶNG nếu ≥1 người ghi NẶNG. Thoát 0 = không còn nhóm "sua" mức NẶNG, 1 = còn, 2 = thiếu phiếu/không đọc được."""
import argparse, json, pathlib, re, sys

KHOA = 'dang tuoi chuc_nang muon so thiet bi_mat quan_he bien_doi cam_mo thoi_quen dang_di net_mat giong mau do_mac huy_hieu xuat_hien *'.split()


def doc_phieu(p):
    s = pathlib.Path(p).read_text(encoding='utf8')
    loi, ket = [], None
    for d in s.splitlines():
        d = d.strip().strip('`').strip()
        m = re.match(r'^(?:[-*]\s*)?LOI:\s*(.+)$', d)
        if m:
            x = [t.strip() for t in m.group(1).split('|')]
            if len(x) < 5: continue
            ma, khoa, muc = x[0].upper(), x[1].strip().lower(), x[2].upper()
            if khoa not in KHOA: khoa = '*'
            loi.append(dict(ma=ma, khoa=khoa, muc='NẶNG' if 'NẶNG' in muc or 'NANG' in muc else 'NHẸ', van_de=x[3], de_xuat='|'.join(x[4:]).strip()))
        m = re.match(r'^(?:[-*]\s*)?KET:\s*(.+)$', d)
        if m: ket = m.group(1).strip()
    return loi, ket


def gop(ds):
    nhom = {}
    for i, (ten, loi) in enumerate(ds):
        for l in loi:
            g = nhom.setdefault((l['ma'], l['khoa']), dict(ma=l['ma'], khoa=l['khoa'], nguoi={}, muc='NHẸ'))
            g['nguoi'].setdefault(ten, l)
            if l['muc'] == 'NẶNG': g['muc'] = 'NẶNG'
    # lỗi cả vai (*) của một người cũng tính cho mọi ô cùng vai người khác nêu: không gộp chéo, giữ đơn giản
    out = []
    for g in nhom.values():
        g['so_nguoi'] = len(g['nguoi']); g['xu_ly'] = 'sua' if g['so_nguoi'] >= 2 else 'bao'
        g['nguoi'] = [dict(ai=k, **v) for k, v in g['nguoi'].items()]
        out.append(g)
    out.sort(key=lambda g: (g['xu_ly'] != 'sua', g['muc'] != 'NẶNG', g['ma'], g['khoa']))
    return out


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('phieu', nargs='+'); ap.add_argument('--json')
    a = ap.parse_args()
    if len(a.phieu) < 3: print('cần 3 phiếu (2 Opus + 1 Sonnet)'); return 2
    ds, kets = [], []
    for p in a.phieu:
        loi, ket = doc_phieu(p)
        if ket is None: print(f'{p}: thiếu dòng KET'); return 2
        ds.append((pathlib.Path(p).stem, loi)); kets.append((pathlib.Path(p).stem, ket, len(loi)))
    g = gop(ds)
    sua = [x for x in g if x['xu_ly'] == 'sua']; nang = [x for x in sua if x['muc'] == 'NẶNG']
    kq = dict(phieu=[dict(ai=a_, ket=k, so_loi=n) for a_, k, n in kets], nhom=g,
              tong=dict(sua=len(sua), sua_nang=len(nang), bao=len(g) - len(sua)))
    for a_, k, n in kets: print(f'{a_}: {n} lỗi · KET {k}')
    for x in g:
        print(f"{'SỬA' if x['xu_ly'] == 'sua' else 'báo'} {x['so_nguoi']}/3 {x['muc']} {x['ma']}.{x['khoa']}: " + ' // '.join(n['van_de'] for n in x['nguoi'])[:220])
    print(f"hội đồng hồ sơ: {len(sua)} nhóm tự sửa ({len(nang)} NẶNG), {kq['tong']['bao']} nhóm chỉ báo")
    if a.json:
        pathlib.Path(a.json).write_text(json.dumps(kq, ensure_ascii=False, indent=1), encoding='utf8')
    return 1 if nang else 0


if __name__ == '__main__':
    sys.exit(main())
