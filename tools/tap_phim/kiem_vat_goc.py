"""Cổng vật gốc (điều phối tự chạy): giọng K4, layout K9, place K11 và K16, video K17 phải có THẬT.
Cổng này đỏ thì KHÔNG được ghi nợ ở mọi chế độ: hết lượt là dừng hỏi người dùng (may_trang_thai.json > khong_ghi_no).

Lệnh:  python -I -X utf8 tools/tap_phim/kiem_vat_goc.py --phim <tập> --khau K4     (không có --khau thì lấy biến V4_KHAU)
"""
import argparse, json, os, pathlib, subprocess, sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import duong_dan as DD


def dai(f, loai=None):
    """Giây của file (hoặc của luồng a/v); 0 = không mở được hay không có luồng đó."""
    c = ['ffprobe', '-v', 'error'] + (['-select_streams', loai] if loai else []) + ['-show_entries', 'stream=codec_type:format=duration', '-of', 'json', str(f)]
    try: d = json.loads(subprocess.run(c, capture_output=True, text=True).stdout or '{}')
    except (OSError, ValueError): return 0
    return float(d.get('format', {}).get('duration') or 0) if d.get('streams') else 0


def kiem(P, khau):
    if khau == 'K4':
        import kiem_giong as KG
        g = KG.giong_chuan(P)
        return [] if g and g.is_file() and dai(g, 'a') > 1 else ['THIẾU GIỌNG: %s không có hoặc không mở được' % g]
    if khau == 'K9':
        try: d = json.loads((P / 'b6/layout.json').read_text(encoding='utf8')); S = d if isinstance(d, list) else d.get('shots')
        except (OSError, ValueError, AttributeError): S = None
        return [] if isinstance(S, list) and S and all(isinstance(x, dict) and x.get('may') for x in S) else ['THIẾU LAYOUT: b6/layout.json không có, hỏng hoặc 0 shot']
    if khau in ('K11', 'K16'):
        f = DD.place(P)
        return [] if f and f.stat().st_size > 1000 and f.read_bytes()[:7] == b'<roblox' else ['THIẾU PLACE: chưa có file .rbxl đã lưu trong places/']
    if khau in ('K17', 'K18'):
        f = (DD.tim(P, 'phim_final')[1] or [None])[0]
        if not f: return ['THIẾU VIDEO: b9/phim_final_b9_1080.mp4']
        return [x for x, sai in (('VIDEO không mở được: ' + f.name, dai(f, 'v') < 1), ('VIDEO không có tiếng', dai(f, 'a') < 1)) if sai]
    return []


def main():
    a = argparse.ArgumentParser(); a.add_argument('--phim', required=True); a.add_argument('--khau', default=os.environ.get('V4_KHAU')); a = a.parse_args()
    P = pathlib.Path(a.phim); P = P if P.is_absolute() else DD.GOC / P
    r = kiem(P, a.khau); print('\n'.join('LỖI ' + x for x in r) or 'ĐẠT: vật gốc khâu %s có thật' % a.khau); return 1 if r else 0


if __name__ == '__main__': sys.exit(main())
