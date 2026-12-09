"""Cổng soát câu chữ K2 (LB-112): trước khi thu giọng phải có phiếu soát câu chữ tiếng Việt từng câu do agent Opus ghi.
Chạy: python -I -X utf8 -B tools/phim/soat_cau.py --tap <thư mục tập>
Phiếu: <tập>/tap/b1/soat_cau.md (hoặc <tập>/b1/soat_cau.md), cạnh bang_duyet_thoai.json:
  BĂM LỜI: <sha256 hex của '\n'.join(lời các câu theo số câu)>
  NGƯỜI SOÁT: opus
  câu N — NẶNG|NHẸ — <lỗi> — ĐỀ XUẤT: <câu sửa>
  KẾT LUẬN: <a> NẶNG, <b> NHẸ
Trượt khi: thiếu phiếu, băm lệch lời hiện tại, thiếu KẾT LUẬN / NGƯỜI SOÁT, số NẶNG đếm ≠ số ghi, còn NẶNG.
"""
import argparse, hashlib, json, pathlib, re, sys


def tim_bang(tap):
    tap = pathlib.Path(tap)
    for r in ('tap/b1', 'b1'):
        f = tap / r / 'bang_duyet_thoai.json'
        if f.exists(): return f
    return None


def bam_loi(bang):
    cau = sorted(bang['cau'], key=lambda c: c['cau'])
    return hashlib.sha256('\n'.join(c['loi'] for c in cau).encode('utf-8')).hexdigest()


def kiem(tap):
    """-> dict(ok, loi:[...], nang, nhe)"""
    loi, nang, nhe = [], 0, 0
    fb = tim_bang(tap)
    if not fb: return dict(ok=False, loi=['thiếu bang_duyet_thoai.json'], nang=0, nhe=0)
    ph = fb.parent / 'soat_cau.md'
    if not ph.exists(): return dict(ok=False, loi=[f'thiếu phiếu soát câu chữ {ph.name} (agent Opus soát từng câu trước khi thu giọng)'], nang=0, nhe=0)
    t = ph.read_text(encoding='utf8')
    m = re.search(r'^BĂM LỜI:\s*([0-9a-fA-F]{64})\s*$', t, re.M)
    hien = bam_loi(json.loads(fb.read_text(encoding='utf8')))
    if not m: loi.append('thiếu dòng BĂM LỜI')
    elif m[1].lower() != hien: loi.append(f'băm lệch: lời đã đổi sau khi soát (phiếu {m[1][:10]}…, hiện tại {hien[:10]}…) — soát lại')
    n = re.search(r'^NGƯỜI SOÁT:\s*(\S.*)$', t, re.M)
    if not n: loi.append('thiếu dòng NGƯỜI SOÁT')
    elif n[1].strip().lower() != 'opus': loi.append(f'NGƯỜI SOÁT phải là opus, phiếu ghi "{n[1].strip()}"')
    for d in re.findall(r'^câu\s+\d+\s*[—-]\s*(NẶNG|NHẸ)\b', t, re.M):
        if d == 'NẶNG': nang += 1
        else: nhe += 1
    k = re.search(r'^KẾT LUẬN:\s*(\d+)\s*NẶNG\s*,\s*(\d+)\s*NHẸ\s*$', t, re.M)
    if not k: loi.append('thiếu dòng KẾT LUẬN: <a> NẶNG, <b> NHẸ')
    else:
        if int(k[1]) != nang: loi.append(f'số NẶNG ghi {k[1]} ≠ đếm được {nang}')
        if int(k[2]) != nhe: loi.append(f'số NHẸ ghi {k[2]} ≠ đếm được {nhe}')
    if nang: loi.append(f'còn {nang} câu NẶNG — sửa lời rồi soát lại, chưa sang khâu giọng')
    return dict(ok=not loi, loi=loi, nang=nang, nhe=nhe)


def main():
    p = argparse.ArgumentParser(); p.add_argument('--tap', required=True); a = p.parse_args()
    r = kiem(a.tap)
    print(f"soát câu chữ: {r['nang']} NẶNG, {r['nhe']} NHẸ — " + ('ĐẠT' if r['ok'] else 'TRƯỢT'))
    for x in r['loi']: print('  · ' + x)
    sys.exit(0 if r['ok'] else 1)


if __name__ == '__main__':
    main()
