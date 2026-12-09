"""KC-062: nối bối cảnh dựng từ ảnh (<tập>/b3/boi_canh/canh.json, skill dung-boi-canh-tu-anh) vào <tập>/tap/nguon/canh.json
mà thu_vai / phat_thu / do_khung / layout đọc. Hai file cùng khuôn {khoá nơi: {ten, goc, hop, truc, phia_z, khoi, mark}}.

Nối theo từng nơi có mặt ở CẢ HAI file:
  - khoi  := khối của b3 (dời x/z theo hiệu gốc: goc của tap/nguon trừ goc của b3, để cùng hệ toạ độ với mark và layout)
             + khối loại "vat" của tap/nguon mà b3 không có tên đó (đạo cụ có tên mà Phân vai/đạo cụ còn tham chiếu);
  - ten, goc, hop, truc, phia_z, mark := giữ nguyên của tap/nguon (mặt bằng 3.1, chỗ đứng chỉ khai một nguồn);
  - nguon_anh := {tep, md5 của b3, dx, dz} (dấu "đã nối": cổng layout đọc dấu này, b3 đổi thì md5 lệch = phải nối lại).
Nơi chỉ có ở một bên: giữ nguyên (nơi của b3 không có trong mặt bằng chỉ báo, không thêm).
Không có b3/boi_canh/canh.json: không đổi gì, ghi nợ như cũ (mã 2).

Cổng layout (cong_layout): nơi nào của tap/nguon/canh.json chưa có dấu nguon_anh khớp md5 hiện tại = còn khối thô/giữ chỗ -> chặn,
trừ khi <tập>/b3/boi_canh/no_duoc_duyet.json có {"duyet": true, "nguoi": ..., "ly_do": ..., "noi": ["*"] hoặc [mã nơi...]}.

Chạy: python -I -X utf8 -B tools/phim/noi_canh.py --tap <tập> [--kiem]
Thoát: 0 đã nối (hoặc đã khớp) · 1 b3 hỏng khuôn / không nối được · 2 không có file bối cảnh từ ảnh (nợ 3.2)
       --kiem chỉ xét cổng layout: 0 đủ · 1 còn khối thô chưa có miễn duyệt."""
import argparse, hashlib, json, pathlib, sys

GOC = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(GOC / 'tools/phim'))
ANH = 'b3/boi_canh/canh.json'
MB = 'tap/nguon/canh.json'
MIEN = 'b3/boi_canh/no_duoc_duyet.json'


def _md5(f):
    return hashlib.md5(pathlib.Path(f).read_bytes()).hexdigest()[:12]


def _doc(f):
    return json.loads(pathlib.Path(f).read_text(encoding='utf8'))


def _ghi(f, d):
    pathlib.Path(f).write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


def noi(tap):
    """-> (mã thoát, [dòng in])."""
    tap = pathlib.Path(tap)
    fa, fm = tap / ANH, tap / MB
    if not fa.exists():
        return 2, [f'không có {ANH}: giữ {MB} (mặt bằng 3.1 + khối xám), nợ 3.2 `noi_boi_canh_anh` chưa trả']
    import kiem_boi_canh_anh as KB
    rc, dong = KB.kiem(tap)
    if rc == 1:
        return 1, [d for d in dong if d.startswith('LỖI')] + [f'KHÔNG nối: {ANH} lệch khuôn, sửa ở khâu boi_canh rồi chạy lại']
    A, M = _doc(fa), _doc(fm)
    md5 = _md5(fa)
    out, doi = [], 0
    for k, a in A.items():
        m = M.get(k)
        if m is None:
            out.append(f'báo: nơi "{k}" của b3 không có trong {MB}, bỏ qua'); continue
        dx = round(m['goc'][0] - a['goc'][0], 6); dz = round(m['goc'][1] - a['goc'][1], 6)
        moi = []
        for b in a['khoi']:
            b = list(b); b[2] += dx; b[3] += dx; b[6] += dz; b[7] += dz; moi.append(b)
        ten_anh = {b[0] for b in a['khoi']}
        giu = [b for b in m['khoi'] if len(b) > 1 and b[1] == 'vat' and b[0] not in ten_anh]
        n_cu = len(m['khoi'])
        if m.get('nguon_anh') == dict(tep=ANH, md5=md5, dx=dx, dz=dz) and m['khoi'] == moi + giu:
            out.append(f'nơi "{k}": đã nối (md5 {md5}), không đổi'); continue
        m['khoi'] = moi + giu
        m['nguon_anh'] = dict(tep=ANH, md5=md5, dx=dx, dz=dz)
        doi += 1
        out.append(f'nơi "{k}": nối {len(moi)} khối từ ảnh (+{len(giu)} đạo cụ giữ) thay {n_cu} khối mặt bằng; dời dx={dx:g} dz={dz:g}')
    if doi: _ghi(fm, M)
    thieu = [k for k in M if k not in A]
    if thieu: out.append(f'còn khối thô ở {len(thieu)} nơi chưa có ảnh: {", ".join(thieu)} (cổng layout đòi ảnh hoặc {MIEN})')
    out.append(f'nối bối cảnh từ ảnh: {doi} nơi đổi, ghi {MB}' if doi else 'nối bối cảnh từ ảnh: không có gì đổi')
    return 0, out


def mien(tap):
    """-> (tập nơi được miễn, ghi chú lỗi). "*" = mọi nơi. Miễn chỉ có hiệu lực khi duyet=true và có nguoi + ly_do."""
    f = pathlib.Path(tap) / MIEN
    if not f.exists(): return set(), None
    try: d = _doc(f)
    except ValueError: return set(), f'{MIEN} hỏng JSON'
    if not (isinstance(d, dict) and d.get('duyet') is True and str(d.get('nguoi', '')).strip() and str(d.get('ly_do', '')).strip()):
        return set(), f'{MIEN} chưa hợp lệ: cần "duyet": true, "nguoi", "ly_do"'
    n = d.get('noi', ['*'])
    return ({'*'} if '*' in n else set(n)), None


def con_tho(tap):
    """-> (danh sách nơi còn khối thô chưa được miễn, [lý do từng nơi], ghi chú miễn lỗi). Không có tap/nguon/canh.json -> ([], [], None)."""
    tap = pathlib.Path(tap)
    fm = tap / MB
    if not fm.exists(): return [], [], None
    M = _doc(fm)
    md5 = _md5(tap / ANH) if (tap / ANH).exists() else None
    mi, loi = mien(tap)
    ds, ly = [], []
    for k, c in M.items():
        if '*' in mi or k in mi: continue
        s = c.get('nguon_anh') if isinstance(c, dict) else None
        if not (isinstance(s, dict) and s.get('tep') == ANH):
            ds.append(k); ly.append(f'{k}: khối còn từ mặt bằng (chưa nối ảnh)')
        elif s.get('md5') != md5:
            ds.append(k); ly.append(f'{k}: {ANH} đã đổi/mất từ lúc nối (md5 {s.get("md5")} khác {md5}), nối lại')
    return ds, ly, loi


def cong_layout(tap):
    """cổng trước layout 4.2 (bảng 2). -> (đạt, [dòng in])."""
    ds, ly, loi = con_tho(tap)
    if not ds: return True, []
    r = [f'còn khối thô/giữ chỗ ở {len(ds)} nơi của {MB}: ' + '; '.join(ly)]
    if loi: r.append(loi)
    r.append(f'Có ảnh: dựng bằng skill dung-boi-canh-tu-anh ra {ANH} rồi `python -I -X utf8 -B tools/phim/noi_canh.py --tap <tập>`. '
             f'Không có ảnh: ghi {MIEN} {{"duyet": true, "nguoi": "...", "ly_do": "...", "noi": ["*"]}} sau khi người dùng duyệt nợ.')
    return False, r


if __name__ == '__main__':
    ap = argparse.ArgumentParser(); ap.add_argument('--tap', required=True); ap.add_argument('--kiem', action='store_true')
    a = ap.parse_args(); T = pathlib.Path(a.tap); T = T if T.is_absolute() else GOC / T
    if a.kiem:
        ok, r = cong_layout(T); print('\n'.join(r) or 'đủ: không còn khối thô'); sys.exit(0 if ok else 1)
    rc, r = noi(T); print('\n'.join(r)); sys.exit(rc)
