"""Duyệt 3: lần duyệt cuối của dải 1 (skill phim-kich-ban-tu-sinh), cổng chặn trước dải 2 (chốt 04/12/2026).
Soạn:  python -I -X utf8 -B tools/tap_phim/duyet_3.py --tap <tập>          → <tập>/b1/duyet_3.md (thẻ Duyệt 3 của trang M1)
Kiểm:  python -I -X utf8 -B tools/tap_phim/duyet_3.py --tap <tập> --kiem   → thoát 0 = được sang dải 2; 1 = CHẶN (in lý do)
Cổng đạt khi: khoa_loi.md có sha256 khớp file lời hiện tại + dòng `Duyệt 2: đạt` + dòng `Duyệt 3: đạt`,
và nguon/ho_so.json mới hơn file lời (bước 11 làm sau khi khoá)."""
import argparse, hashlib, json, pathlib, re, sys
GOC = pathlib.Path(__file__).resolve().parents[2]
ap = argparse.ArgumentParser(); ap.add_argument('--tap', required=True); ap.add_argument('--kiem', action='store_true')
a = ap.parse_args(); T = GOC / a.tap
doc = lambda p: p.read_text(encoding='utf8')
tj = json.loads(doc(T / 'tap.json')) if (T / 'tap.json').exists() else {}
LOI = T / (tj.get('loi') or 'nguon/loi.txt'); KH = T / 'b1/khoa_loi.md'; HS = T / 'nguon/ho_so.json'; TP = T / 'tap/nguon/truyen.json'
kh = doc(KH) if KH.exists() else ''


def chan():
    ly = []
    sha = re.search(r'sha256: `([0-9a-f]{64})`', kh)
    if not LOI.exists(): ly.append(f'thiếu file lời {LOI.relative_to(GOC)}')
    elif not sha: ly.append('chưa khoá lời (b1/khoa_loi.md thiếu sha256)')
    elif sha[1] != hashlib.sha256(LOI.read_bytes()).hexdigest(): ly.append('lời đã đổi sau khi khoá (sha256 lệch), khoá lại và duyệt lại')
    if not re.search(r'Duyệt 2: đạt', kh): ly.append('chưa qua Duyệt 2 (khoa_loi.md thiếu dòng "Duyệt 2: đạt")')
    if not HS.exists(): ly.append('chưa làm bước 11 (thiếu nguon/ho_so.json)')
    elif LOI.exists() and HS.stat().st_mtime < LOI.stat().st_mtime: ly.append('hồ sơ vai cũ hơn lời (làm lại bước 11)')
    if not re.search(r'Duyệt 3: đạt', kh): ly.append('chưa qua Duyệt 3 (khoa_loi.md thiếu dòng "Duyệt 3: đạt")')
    return ly


if a.kiem:
    ly = chan()
    print('Duyệt 3: ' + ('ĐẠT, được sang dải 2' if not ly else 'CHẶN, chưa sang dải 2\n- ' + '\n- '.join(ly)))
    sys.exit(1 if ly else 0)

tr = json.loads(doc(TP)) if TP.exists() else {}
cau = tr.get('cau', [])
o = ['## Duyệt 3 · duyệt cuối trước dải 2 (động tác, đạo cụ, tiếng)',
     '- Bạn trả lời một lần: **đạt** thì ghi `Duyệt 3: đạt` vào `b1/khoa_loi.md` và sang dải 2; chưa đạt thì nêu mục cần sửa.']
ly = [l for l in chan() if 'Duyệt 3' not in l]
o.append('- Điều kiện trước Duyệt 3: ' + ('✅ đủ (lời khoá khớp, Duyệt 2 đạt, hồ sơ vai mới)' if not ly else '❌ ' + '; '.join(ly)))
o.append('### Hồ sơ vai (bước 11, khâu 1.2)')
if HS.exists():
    for v in json.loads(doc(HS)):
        ov = v.get('o', {})
        nd = lambda k: (ov.get(k) or {}).get('nd', '')
        o.append(f'- **{v.get("ma")}** {v.get("ten", "")}: {nd("tuoi") or nd("chuc_nang")} · áo #{v.get("ao", "?")} · da #{v.get("da", "—")} · trang phục `{v.get("trang_phuc", "—")}` · {nd("do_mac")}')
else:
    o.append('- ⬜ chưa có `nguon/ho_so.json`')
o.append('### Chữ đỏ (chữ hiện trên màn hình)')
do = [(c[0], m) for c in cau for m in re.findall(r'\*([^*]+)\*', c[3])]
o.append('- ' + ('; '.join(f'câu {n}: “{m}”' for n, m in do) if do else '⬜ chưa đánh chữ đỏ (`*...*` trong `cau` của truyen.json)'))
o.append('### Đường cảm xúc (khâu 1.3)')
if cau:
    nh = {}
    for c in cau: nh.setdefault(c[1], []).append(str(c[2]))
    o.append('- ' + ' · '.join(f'n{k}: {"/".join(dict.fromkeys(v))}' for k, v in sorted(nh.items())))
o.append('### Còn nợ mang sang dải 2')
cd = T / 'b1/cho_duyet.md'
o.append('- Xem khung vàng đầu thẻ Trạng thái (`b1/cho_duyet.md`).' if cd.exists() else '- Không.')
(T / 'b1/duyet_3.md').write_text('\n'.join(o) + '\n', encoding='utf8', newline='\n')
print(T / 'b1/duyet_3.md', '·', 'đủ điều kiện' if not ly else 'CHƯA đủ điều kiện: ' + '; '.join(ly))
