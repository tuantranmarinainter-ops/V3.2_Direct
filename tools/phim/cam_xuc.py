"""Đọc nguon/cam_xuc.txt → soát với hồ sơ → the/cam-xuc.html. Chạy sau ho_so.py: python -I -X utf8 -B cam_xuc.py [file thử].
Có file thử thì chỉ soát, không ghi. Mã 1 khi còn LỖI. Máy không biết mặt có hợp nghĩa câu hay không."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, tep_loi, du_lieu   # code chung: dữ liệu ở thư mục tập TAP
import hashlib, html, json, pathlib, re, sys
sys.path.insert(0, str(TAP))
O = TAP
GOC = _GOC
e = html.escape
F = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else O / 'nguon/cam_xuc.txt'
loi = {int(m[1]): m[2] for m in re.finditer(r'^(\d+)\|[^|]*\|[^|]*\|[^|]*\|(.*)$', tep_loi().read_text(encoding='utf8'), re.M)}
HS = {v['ma']: v for v in json.loads((O / 'nguon/ho_so.json').read_text(encoding='utf8'))}
bang = {m[1]: m[2] for m in re.finditer(r'^\| (\d+) \| ([^|]+?) \|', (GOC / 'tools/mat_dong/tfe_chung/bang_mat_ngan.md').read_text(encoding='utf8'), re.M)}
CAM = {'20', '25', '28', '29', '64', '69', '74'}
_DM = json.loads((GOC / 'quy_trinh_v42/du_lieu_mat/tuan-emotion/data.json').read_text(encoding='utf8'))['ages']
CO_ANH = set.intersection(*(set(x['expressions']) for x in _DM.values()))   # 05/12: bảng 105 mã, bộ ảnh mới có 90 mã; mã thiếu ảnh làm mat_anh.mat KeyError
NOI = {k: tuple(v) for k, v in du_lieu('cam_xuc', {}).get('NOI', {}).items()}  # câu vai tự nói: tap_cam_xuc.json khoá NOI, tập không có thì rỗng
L, CB, A, v = [], [], {m: {} for m in HS}, ''
if not F.exists(): sys.exit(f'Thiếu file {F} (khâu 2.1: viết theo khuôn quy_trinh_v42/skill/mau/mau_cam_xuc.txt)')
for so, d in enumerate(F.read_text(encoding='utf8').splitlines(), 1):
    if not d.strip() or d[0] == '#': continue
    if d[0] == '@':
        v = d[1:].strip()
        if v not in A: L.append(f'vai lạ {v}'); A[v] = {}
        continue
    p = d.split('|')
    if len(p) != 3: L.append(f'dòng {so}: {len(p)} cột'); continue
    n = int(p[0])
    if n not in loi: L.append(f'dòng {so}: không có câu {n}'); continue
    if n in A[v]: L.append(f'{v} câu {n}: trùng')
    if not p[2].strip(): L.append(f'{v} câu {n}: thiếu vì sao')
    chang, truoc = [], -1
    for i, c in enumerate(p[1].split('→')):
        m = re.fullmatch(r'(\d{2,3})·([1-3])(?: ở "([^"]+)")?', c)
        if not m: L.append(f'{v} câu {n}: chặng sai dạng {c}'); continue
        ma, muc, chu = m.groups()
        if ma not in bang or ma in CAM: L.append(f'{v} câu {n}: mã {ma} không có hoặc bị cấm')
        elif ma not in CO_ANH: L.append(f'{v} câu {n}: mã {ma} chưa có ảnh trong bộ mặt (quy_trinh_v42/du_lieu_mat/tuan-emotion), chọn mã khác')
        elif ma not in re.findall(r'\d{2,3}', re.sub(r'Câu [\d tới,]+:?', '', HS[v]['o']['net_mat']['nd'])): L.append(f'{v} câu {n}: mã {ma} không có trong hồ sơ')
        if (i == 0) == bool(chu): L.append(f'{v} câu {n}: chặng {i + 1} thừa hoặc thiếu chữ đổi')
        if chu:
            vt = loi[n].lower().find(chu.lower())
            if vt < 0: L.append(f'{v} câu {n}: không có chữ "{chu}"')
            elif vt <= truoc: L.append(f'{v} câu {n}: điểm đổi "{chu}" đứng sai thứ tự')
            truoc = vt
            if chang and chang[-1][:2] == (ma, muc): L.append(f'{v} câu {n}: đổi mà không đổi')
        chang.append((ma, muc, chu))
    A[v][n] = dict(c=chang, vs=p[2], goc=p[1], bam=hashlib.sha256(d.encode()).hexdigest()[:10])
for v, h in HS.items():
    can = set()
    for x, y in re.findall(r'(\d+)(?: tới (\d+))?', re.sub(r'\([^)]*\)', '', re.split(r'\. ', h['o']['xuat_hien']['nd'])[0]).replace('từ câu ', '').replace(' tới hết', f' tới {max(loi)}')): can |= set(range(int(x), int(y or x) + 1))
    can &= set(loi)   # bản chép cắt câu: câu ngoài file lời không đòi mặt
    for n in sorted(can - set(A[v])): L.append(f'{v} có mặt câu {n} mà thiếu mặt')
    for n in sorted(set(A[v]) - can): L.append(f'{v} câu {n}: hồ sơ ghi không có mặt')
    for n in NOI.get(v, ()):
        if n in A[v] and any(c[0] in ('06', '78', '79') for c in A[v][n]['c'][1:]): L.append(f'{v} câu {n}: đang nói mà đổi sang mặt khóc (VD-073)')
    ma = [c[0] for a in A[v].values() for c in a['c']]
    for x in set(ma):
        k = sum(any(c[0] == x for c in a['c']) for a in A[v].values())
        if len(A[v]) >= 10 and k * 2 > len(A[v]): CB.append(f'{v}: mã {x} ở {k}/{len(A[v])} ô')
    _vc = du_lieu('cam_xuc', {}).get('vai_chinh_it_nhat')   # [vai chính, số cảm xúc tối thiểu, mã luật]
    if _vc and v == _vc[0] and len(set(ma)) < _vc[1]: L.append(f'{v}: dưới {_vc[1]} cảm xúc ({_vc[2]})')
for _n, _ds, _cam in du_lieu('cam_xuc', {}).get('cam_cuoi', []):   # câu không được cười: [câu, [vai], [mã mặt cười]]
    for v in _ds:
        if v in A and any(c[0] in _cam for c in A[v].get(_n, dict(c=[]))['c']): L.append(f'{v} câu {_n}: có mặt cười')
tat = [c[0] for a in A.values() for x in a.values() for c in x['c']]
if tat.count('00') > .3 * len(tat): L.append('mã 00 quá 30%')
so_o = sum(map(len, A.values()))
print({m: len(x) for m, x in A.items()}, so_o, 'ô', len(tat), 'chặng', len(set(tat)), 'mã · LỖI', len(L), 'CB', len(CB))
for x in L: print('LỖI', x)
for x in CB: print('CB', x)
if L: sys.exit(1)
if len(sys.argv) > 1: sys.exit(0)
ten = lambda c: f'{c[0]} {bang[c[0]]} · {c[1]}' + (f' ở “{c[2]}”' if c[2] else '')
TD = json.loads((O / 'nguon/tu_duyet.json').read_text(encoding='utf8')) if (O / 'nguon/tu_duyet.json').exists() else {}  # id -> băm lúc tự duyệt; ô đổi nội dung thì mất dấu tích
tich = lambda i, b: '<span class="td">✓ Tự duyệt</span>' if TD.get(i) == b else ''
src = (_MA / 'ho_so.py').read_text(encoding='utf8')
JS = re.search(r"JS = r'''(.*?)'''", src, re.S)[1]
assert JS.count('hs-') >= 4 and JS.count('duyet_ho_so') == 1
JS = JS.replace('duyet_ho_so', 'duyet_cam_xuc').replace('hs-', 'cx-')
import mat_anh as MA
dung = set()


def anh(m, x):
    t = MA.VAI[m]; dung.update((k, x) for k in t)
    return ''.join(f'<i class="mt m-{k}-{x}" role="img" aria-label="{x} {e(bang[x])}, {MA.TUOI[k]}" title="{x} {e(bang[x])}, {MA.TUOI[k]}"></i>' for k in t)


def mot(m, i, c): return ('<b class="mui">→</b>' if i else '') + f'<figure>{"<div>" + anh(m, c[0]) + "</div>"}<figcaption>{e(ten(c))}</figcaption></figure>'


def day(m, a):
    phu = re.findall(r'(\d{2})·([1-3])', a['vs'])
    return '<div class="mats">' + ''.join(mot(m, i, c) for i, c in enumerate(a['c'])) + ''.join(f'<figure><div>{anh(m, x)}</div><figcaption>Vài người: {x} {e(bang[x])} · {y}</figcaption></figure>' for x, y in phu) + '</div>'


def bo(m):
    xs = sorted({c[0] for a in A[m].values() for c in a['c']})
    return '<div class="mats bo">' + ''.join(f'<figure><div>{anh(m, x)}</div><figcaption>{x} {e(bang[x])}<br>Câu {", ".join(str(n) for n, a in sorted(A[m].items()) if any(c[0] == x for c in a["c"]))}</figcaption></figure>' for x in xs) + '</div>'


KHO = ''
for t in MA.TUOI:
    xs = [x for x in sorted(MA.D['ages'][t]['expressions']) if x in bang and x not in CAM]
    dung.update((t, x) for x in xs)
    KHO += f'<h4>{MA.TUOI[t].capitalize()}: {len(xs)} mặt</h4><div class="mats bo">' + ''.join(f'<figure><div><i class="mt m-{t}-{x}" role="img" aria-label="{x} {e(bang[x])}"></i></div><figcaption>{x} {e(bang[x])}</figcaption></figure>' for x in xs) + '</div>'
ra = '<style>.mt{display:inline-block;width:84px;height:84px;background-size:cover;border-radius:8px;margin:0 3px 3px 0}.mats{display:flex;flex-wrap:wrap;gap:8px;align-items:flex-start;margin:8px 0}.mats figure{margin:0;max-width:270px}.mats figcaption{font-size:.85rem;line-height:1.3;width:min-content;min-width:100%}.mats .mui{line-height:84px}.cxb .mt{width:44px;height:44px;border-radius:5px}#cx-tong{font-weight:600}.cxb td{min-width:9em}.cxb td:first-child{min-width:2em}.cxb td:nth-child(2){min-width:15em}</style>'
ra += f'<p>Mặt của từng vai ở từng câu. Mỗi ô: mã, tên mặt, mức (1 nhẹ, 2 rõ, 3 hết cỡ), đổi ở chữ nào, vì sao. Vai không có mặt ghi “—”. {so_o} ô, {len(set(tat))} mã.</p>'
ra += '<p><b>BẠN ĐÃ DUYỆT cả thẻ này ngày 30/11</b> (bản 9). Dấu ✓ là lần tự duyệt trước đó. Bạn bấm Ưng hoặc Cần sửa thì nút của bạn thay dấu đó. Máy chỉ soát mã, chữ đổi, có mặt; mặt có hợp nghĩa câu hay không là người đọc xem.</p>'
ra += '<details><summary>Bảng cả bài: câu × vai</summary><div class="cuon"><table class="cxb"><thead><tr><th>Câu</th><th>Lời</th>' + ''.join(f'<th>{e(h["ten"].split(" (")[0])}</th>' for h in HS.values()) + '</tr></thead><tbody>'
ra += ''.join(f'<tr><td>{n}</td><td>{e(s)}</td>' + ''.join(f'<td>{("".join(anh(m, c[0]) for c in A[m][n]["c"]) + "<br>" + e(A[m][n]["goc"])) if n in A[m] else "—"}</td>' for m in HS) + '</tr>' for n, s in loi.items()) + '</tbody></table></div></details>'
ra += '<p>Tên mã: ' + e(' · '.join(f'{x} {bang[x]}' for x in sorted(set(tat)))) + '</p>'
ra += '<div id="cx-bang"><p id="cx-tong"></p><p id="cx-tb" role="status"></p><div class="hstop">' + ''.join(f'<button type="button" data-mo="{m}" aria-pressed="false">{e(h["ten"].split(" (")[0])}<small></small></button>' for m, h in HS.items()) + '</div><label class="loc"><input type="checkbox" id="cx-loc">Ẩn ô đã ưng</label>'
for m, h in HS.items():
    ra += f'<section class="hs" id="cx-{m}" data-vai="{m}" hidden><div class="hsdau"><div><h3>{e(h["ten"])}</h3><p class="dem"></p></div></div><h4>Mọi mặt vai này dùng</h4>{bo(m)}<h4>Từng câu</h4><div class="luoi">'
    for n, a in sorted(A[m].items()):
        ra += f'<div class="o" data-id="{m}~{n}" data-bam="{a["bam"]}"><div class="dau"><b>Câu {n}</b></div>{tich(m + "~" + str(n), a["bam"])}<p class="cy">{e(loi[n])}</p>{day(m, a)}<p>Vì sao: {e(a["vs"])}</p><div class="nut"><button type="button" data-tt="ung" aria-pressed="false">Ưng</button><button type="button" data-tt="sua" aria-pressed="false">Cần sửa</button><span class="kq" role="status"></span></div><label class="ghi" hidden>Muốn sửa thế nào<textarea rows="2"></textarea></label></div>'
    ra += '</div></section>'
ra = ra.replace('<div id="cx-bang">', f'<p><b>Ảnh mặt</b> ghép từ nguồn Tuan Emotion Face, đúng tuổi từng vai. Đám đông nhiều tuổi thì hiện mỗi tuổi một ảnh. Ảnh đứng yên và nền da vàng chuẩn: mức 1, 2, 3 chưa nhìn ra ở ảnh.</p><details><summary>Kho mặt để chọn thay: cả 4 tuổi, mỗi tuổi 86 mặt thường, có đủ 18 mặt anime 75 tới 92 (bỏ mã cấm và mã 20 theo lời bạn, chưa gồm 15 mặt phản diện)</summary>{KHO}</details><div id="cx-bang">', 1)
ra = f'<style>{MA.css(dung)}</style>' + ra
print(len(dung), 'ảnh mặt,', ra.count('class="mt '), 'lần hiện')
(O / 'the/cam-xuc.html').write_text(ra + f'</div><script>{JS}</script>', encoding='utf8', newline='\n')
