"""Giữ lượt: tool mở vòng sửa shot (chụp ứng viên, ghi khung, dời đồ, quay thử) chỉ chạy khi sổ đang có lượt cho shot đó (H5).

Chỉ kiểm khi lệnh có `--phim <tập>` trỏ tới tập có phiếu niêm phong. Không `--phim`, hoặc tập cũ: hành vi y hệt trước.
Thêm vào lệnh: `--phim <tập> [--luot-shot S12,S13] [--duyet]`. Chỉ ĐỌC sổ: chụp bao nhiêu lần trong một lượt cũng không mất lượt.
`--duyet` hoặc sổ đang chờ người dùng ở một trạm: chụp để duyệt luôn được; riêng tool SỬA thì không dùng cửa này.
Không chặn được: lệnh gọi thẳng MCP vào Studio; phần đó dựa vào `dieu_phoi.py bao` so dấu băm file shot.
Thoát 5 khi không có lượt, 4 khi sổ hỏng.
"""
import pathlib, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))


def can_luot(phim, shot=(), duyet=False, sua=False):
    """None = được chạy; chuỗi = lý do từ chối. Hàm chung cho mọi tool, chỉ đọc."""
    import may_dem as MD
    if not phim or not MD.co_phieu(phim): return None
    s = MD.So(phim).tt
    if (duyet or s.cho) and not sua: return None
    if not s.mo: return 'khâu %s không có lượt nào đang mở: gọi dieu_phoi.py --phim %s tiep%s' % (s.khau, phim, '' if sua else ' (chụp để duyệt thì thêm --duyet)')
    lu = s.luot[s.mo]
    if lu['loai'] == 'lam': return None
    co = {m['vat'] for m in lu['muc']}
    if '-' in co: return None
    xin = {MD.chuan(x) for x in shot}
    if not xin: return 'lượt %s chỉ sửa %s: ghi --luot-shot' % (s.mo, ', '.join(sorted(co)))
    thua = xin - co
    return 'lượt %s chỉ sửa %s, không có %s' % (s.mo, ', '.join(sorted(co)), ', '.join(sorted(thua))) if thua else None


def tu_argv(tool, sua=False, giu_phim=False, duyet=False, argv=None, quay=False):
    """Gọi ở đầu CLI: kiểm rồi bỏ ba cờ của mình khỏi argv để argparse cũ của tool không phải đổi."""
    a = sys.argv if argv is None else argv
    def lay(co, bo=True):
        for i, x in enumerate(a):
            if x == co and i + 1 < len(a):
                v = a[i + 1]
                if bo: del a[i:i + 2]
                return v
            if x.startswith(co + '='):
                if bo: del a[i]
                return x.split('=', 1)[1]
    phim = lay('--phim', not giu_phim)
    if not phim and not any(x == '--duyet' or x.startswith('--luot-shot') for x in a): return
    shot = [x for x in (lay('--luot-shot') or '').split(',') if x.strip()]
    if '--duyet' in a: a.remove('--duyet'); duyet = True
    try:
        import may_dem as MD
        try: ly = can_luot(phim, shot, duyet, sua)
        except MD.SoHong as e: print('[giu_luot] %s: SỔ HỎNG: %s' % (tool, e)); sys.exit(4)
        if not ly and quay and phim and MD.co_phieu(phim) and MD.So(phim).tt.khau in ('K16', 'K17', 'K18'):   # E4: quay đủ thì số đo phải xanh trước; quay nháp K10 không chặn
            import kiem_truoc_quay as TQ; ly = TQ.can_quay(phim)
    finally: sys.stdout.flush()
    if ly: print('[giu_luot] %s TỪ CHỐI: %s' % (tool, ly)); sys.exit(5)
