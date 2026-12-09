"""Soạn gói Duyệt 2 (KICH_BAN.md KB-130, KB-249, KB-251) cho một tập nhánh A.

Chạy: python -I -X utf8 tools/tap_phim/trinh_duyet_2.py --tap <tập> [--so <file lời bản người dùng đã thấy>]
Ra:   <tập>/b1/duyet_2.md  (dán vào thẻ Trạng thái của trang M1 bằng --ghi_chu)
Đọc:  <tập>/tap/nguon/truyen.json, <tập>/giong_ghep/giong.json (giây thật), <tập>/b1/doc_mu_gop*.json, <tập>/b1/khoa_loi.md
"""
import argparse, json, pathlib, re, glob

ap = argparse.ArgumentParser()
ap.add_argument('--tap', required=True)
ap.add_argument('--so', help='file lời bản trước (dạng loi.txt) để in đậm câu đổi')
ap.add_argument('--ra')
a = ap.parse_args()
T = pathlib.Path(a.tap)
tr = json.loads((T / 'tap/nguon/truyen.json').read_text(encoding='utf-8'))
cau = tr['cau']
gj = T / 'giong_ghep/giong.json'
giong = json.loads(gj.read_text(encoding='utf-8')) if gj.exists() else {}

def tieng(s):
    return len(re.findall(r'[0-9A-Za-zÀ-ỹđĐ]+', s))

cu = {}
if a.so and pathlib.Path(a.so).exists():
    for l in pathlib.Path(a.so).read_text(encoding='utf-8').splitlines():
        p = l.split('|', 4)
        if len(p) == 5 and p[0].isdigit():
            cu[int(p[0])] = p[4]

doi = {c[0] for c in cau if cu and cu.get(c[0]) != c[3]}
ke = {n + d for n in doi for d in (-1, 1)} - doi
tong = sum(tieng(c[3]) for c in cau)
o = []
o.append('## Duyệt 2 · trình lời trước khi chia cảnh')
k = T / 'b1/khoa_loi.md'
if k.exists():
    sha = re.search(r'sha256: `([0-9a-f]+)`', k.read_text(encoding='utf-8'))
    o.append(f'- Lời đang khoá: sha256 `{sha.group(1)[:12] if sha else "?"}…` (`b1/khoa_loi.md`). Duyệt 2 xác nhận bản khoá này.')
tg = sum(g.get('dai', 0) for g in giong.values()) if giong else 0
o.append(f'- {len(cau)} câu · {tong} tiếng · giọng {tg:.1f} s (chưa tính nghỉ)' + (f' · **in đậm = câu đổi so với bản bạn đã thấy** ({", ".join(map(str, sorted(doi)))}); câu trước/sau in nghiêng' if doi else ''))
bd = tr.get('ba_dong', {})
o.append('### Ba dòng')
o.append(f'- Bị đe doạ gì: {bd.get("de_doa", "—")}')
o.append(f'- Vì sao dừng lướt ở câu 1: {bd.get("dung_luot", "—")}')
o.append(f'- Vì sao xem hết: {bd.get("xem_het", "—")}')
lu = tr.get('luat', {})
o.append('### Luật 1A')
for kk, ten in [('don_vi', 'Đơn vị'), ('tang_giam', 'Tăng giảm'), ('ai_thay', 'Ai thấy'), ('gia', 'Cái giá')]:
    if lu.get(kk):
        o.append(f'- {ten}: {lu[kk]}')
o.append('### Bảng lời')
o.append('- Cột: câu · nhịp · mốc % (theo tiếng) · số tiếng · giây giọng · lời')
dem = 0
for c in cau:
    n, nh, cx, loi = c[0], c[1], c[2], c[3]
    t = tieng(loi)
    moc = round(100 * dem / tong)
    dem += t
    g = giong.get(str(n), {}).get('dai')
    s = f'{n} · n{nh} · {moc}% · {t} tiếng · {g:.1f}s · ' if g else f'{n} · n{nh} · {moc}% · {t} tiếng · — · '
    s += f'**{loi}**' if n in doi else (f'*{loi}*' if n in ke else loi)
    if n in doi and cu.get(n):
        s += f'  (cũ: {cu[n]})'
    o.append('- ' + s)
o.append('### Gài – trả')
for g in tr.get('gai', []):
    o.append(f'- {g["id"]} {g["chi_tiet"]}: gài câu {g["gai"]} "{g["tu_gai"]}" → trả câu {g["tra"]} "{g["tu_tra"]}"' + (f' · nghĩa mới: {g["nghia_moi"]}' if g.get('nghia_moi') else ''))
o.append('### Đọc mù (vòng mới nhất)')
gs = sorted(glob.glob(str(T / 'b1/doc_mu_gop*.json')), key=lambda p: pathlib.Path(p).stat().st_mtime)
if gs:
    d = json.loads(pathlib.Path(gs[-1]).read_text(encoding='utf-8'))
    for ma, r in (d.items() if isinstance(d, dict) else []):
        if not isinstance(r, dict) or 'cong' not in r:
            continue
        cg = r['cong']
        txt = ' · '.join(f'C{c}:{"ĐẠT" if v else ("—" if v is None else "TRƯỢT")}' for c, v in sorted(cg.items(), key=lambda x: int(x[0])))
        o.append(f'- `{pathlib.Path(gs[-1]).name}` {ma}: {txt}')
        bc = r.get('bang_chung', {})
        for c in ('8', 8):
            if c in bc:
                o.append(f'  - cổng 8: {bc[c]}')
else:
    o.append('- CHƯA ĐỌC MÙ')
o.append('### Rà động tác (KB-251)')
KHO = ['ôm', 'nắm tay', 'vuốt', 'trao', 'xỏ', 'mang', 'bế', 'cầm', 'lách', 'nhảy', 'phanh', 'trượt', 'chen', 'giậm', 'dang tay', 'hạ tay', 'ngửi', 'rải', 'khóc', 'chỉ vào']
dk = pathlib.Path(__file__).resolve().parents[1] / 'phim/dong_tu_kho.json'
DT = json.loads(dk.read_text(encoding='utf-8')).get('dong_tu', {}) if dk.exists() else {}
for c in cau:
    co = [w for w in KHO if re.search(r'(?<!\w)' + w + r'(?!\w)', c[3].lower())]
    if co:
        ph = []
        for w in co:
            m = DT.get(w)
            ph.append(f'{w} → kho `{m[0]}`' if m else f'{w} → **không có trong kho**: cận cảnh/dáng gần/vật/tiếng')
        o.append(f'- câu {c[0]}: ' + '; '.join(ph))
o.append('### Đạo cụ')
o.append('- ' + '; '.join(f'{d["ten"]} ({d.get("khoi", "?")} khối)' for d in tr.get('dao_cu', [])))
ra = pathlib.Path(a.ra) if a.ra else T / 'b1/duyet_2.md'
ra.write_text('\n'.join(o) + '\n', encoding='utf-8')
print(ra, '·', len(cau), 'câu ·', len(doi), 'câu đổi')
