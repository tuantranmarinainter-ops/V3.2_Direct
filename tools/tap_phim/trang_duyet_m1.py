"""Trang duyệt lời kiểu M1 (giao diện y như trang M1 kịch bản + giọng đọc) cho một tập nhánh A.
Chạy:  python -I -X utf8 -B tools/tap_phim/trang_duyet_m1.py --tap <tập> [--cu <truyen.json cũ>] [--ra <file.html>]
Đọc:   <tập>/tap/nguon/truyen.json (cau, xuong, gai, nhip), <tập>/giong_ghep/giong.json + cNN.mp3 (nếu có),
       <tập>/b1/doc_mu_gop*.json, <tập>/b1/bang_xuong.md, máy soát tools/phim/soat_loi.py (chạy lại để lấy kết quả mới).
Ra:    <tập>/b1/duyet_m1.html (nền tối cố định, gói sẵn giọng base64, mở không cần mạng).
Thẻ:   11 thẻ (10 thẻ y M1 + Duyệt 3): Nghe thử · Duyệt 2 · Duyệt 3 · Lời · So lời cũ · Bảng xương · Đọc mù · Trạng thái · Máy soát · Sơ đồ khối · Sơ đồ hệ thống.
       Chưa có truyen.json (đầu dải 1) vẫn sinh đủ 10 thẻ rỗng; thẻ Trạng thái dò 11 bước của skill phim-kich-ban-tu-sinh theo file trên đĩa.
Kiểu dịch (skill phim-kich-ban-co-san, có <tập>/b0/dau_vao/sub_goc.json; 05/12/2026): bước + sơ đồ khối theo luồng D1–D4 → 5c → Duyệt dịch → 7 → 8 → …,
       thêm thẻ Duyệt dịch · So Anh ↔ Việt (thay So lời cũ) · Việt hoá · Video mẫu (10 khung mỗi shot + phiếu tham khảo)."""
import argparse, base64, html, json, pathlib, re, subprocess, sys, datetime
GOC = pathlib.Path(__file__).resolve().parents[2]; M1 = GOC / 'quy_trinh_hop_nhat/thi_cot/logs'; E = html.escape
ap = argparse.ArgumentParser(); ap.add_argument('--tap', required=True); ap.add_argument('--cu'); ap.add_argument('--ra'); ap.add_argument('--tieu_de'); ap.add_argument('--ghi_chu', help='file md thêm vào đầu thẻ Trạng thái (mặc định <tập>/b1/cho_duyet.md nếu có)')
a = ap.parse_args(); T = GOC / a.tap; doc = lambda p: pathlib.Path(p).read_text(encoding='utf8')
TP = T / 'tap/nguon/truyen.json'   # chưa có (đầu dải 1) thì sinh trang rỗng đủ 10 thẻ, chạy tới đâu điền tới đó
tr = json.loads(doc(TP)) if TP.exists() else {}; CAU = tr.get('cau', []); X = tr.get('xuong', {})
KD = (T / 'b0/dau_vao/sub_goc.json').exists()   # kiểu dịch: bước, sơ đồ, thẻ riêng
if KD: sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import sub_dich as SDI
xc = {n: k for k, ds in X.items() if not k.startswith('bo_') for s, e in ds for n in range(s, e + 1)}
G = T / 'giong_ghep'; gj = json.loads(doc(G / 'giong.json')) if (G / 'giong.json').exists() and CAU else None
if gj and [gj.get(str(c[0]), {}).get('loi') for c in CAU] != [c[3].replace('*', '') for c in CAU]: gj = None   # giọng cũ lệch lời: bỏ
lat = next((c[0] for c in CAU if c[1] == 8), None); m = []; t = 0
for c in CAU:
    n = c[0]; q = dict(n=n, nhip=c[1], cx=c[2], loi=c[3], ai=tr.get('noi', {}).get(str(n), 'K'), lat=n == lat, t0=round(t, 3))
    t += gj[str(n)]['dai'] + .25 if gj else len(re.findall(r'\w+', c[3])) / float(tr.get('toc_do', 4.9)); q['t1'] = round(t, 3); m.append(q)
D = {'W': dict(ten=tr.get('ten', 'Bài'), giay=round(t, 3), m=m, nghen={}, lat=lat, giong={q['n']: base64.b64encode((G / f"c{q['n']:02d}.mp3").read_bytes()).decode() for q in m} if gj else {})}
# Thẻ "Lời theo nhịp" (05/12/2026, gộp trang nghe duyệt vào M1): 11 nhịp, tên nhịp theo KICH_BAN 3.4 + tên xương cá 13 dòng; bấm câu nghe từ đó, tự phát tiếp
TEN_NHIP = {1: 'Hook', 2: 'Luật, đời thường, hài', 3: 'Điểm yếu, người thân, gài', 4: 'Thử lần đầu', 5: 'Leo thang', 6: 'Đáy', 7: 'Manh mối',
            8: 'TWIST', 9: 'Giải quyết', 10: 'Cao trào cảm xúc', 11: 'Kết'}
TEN_X = {'01': 'Mở luật', '02': 'Luật + giá', '03': 'Leo thang hài', '04': 'Tật Gà', '05': 'Gài hệ phụ', '06': 'Biến cố', '07': 'Thử và trượt',
         '08': 'Nhận ra', '09': 'Gà làm', '10': 'Đếm ngược', '11': 'Hình lớn', '12': 'Lặng', '13': 'Kết'}
VAI = {v.get('ma'): v.get('ten', v.get('ma')) for v in tr.get('vai', []) if isinstance(v, dict)}
def _ln():
    if not m: return '<p>⬜ Chưa có lời.</p>'
    h = [f'<p class=nho>{len(m)} câu · {D["W"]["giay"]:.1f} giây{" · bấm câu để nghe từ đó, tự phát tiếp" if gj else " · chưa có giọng"} · câu tím = câu lật ({lat})</p><table class=ln>']
    cu = None
    for q in m:
        if q['nhip'] != cu:
            cu = q['nhip']; ds = [q2 for q2 in m if q2['nhip'] == cu]
            xs = sorted({xc.get(q2['n']) for q2 in ds if xc.get(q2['n'])})
            xt = ' · '.join(f'xương {k} {TEN_X.get(k, "")}' for k in xs)
            h.append(f'<tr class=lnh><td colspan=4>Nhịp {cu} · {E(TEN_NHIP.get(cu, ""))} <small>câu {ds[0]["n"]}–{ds[-1]["n"]} · {E(xt)}</small></td></tr>')
        who = 'Gà kể' if q['ai'] == 'K' else VAI.get(q['ai'], q['ai'])
        h.append(f'<tr class="lnc{" lnl" if q["lat"] else ""}" data-n={q["n"]}><td>{q["n"]}</td><td>{int(q["t0"] // 60)}:{q["t0"] % 60:04.1f}</td><td>{E(str(who))}</td><td>{E(q["loi"].replace("*", ""))}</td></tr>')
    return ''.join(h) + '</table>'
LN = _ln()
JS_LN = """const lnA=new Audio();let lnN=null;const lnR=[...document.querySelectorAll('tr.lnc')];
const lnP=n=>{const g=D.W.giong[n];if(!g)return;lnR.forEach(r=>r.classList.toggle('on',+r.dataset.n==n));lnN=n;lnA.src='data:audio/mpeg;base64,'+g;lnA.play()};
lnR.forEach(r=>r.onclick=()=>lnA.paused||lnN!=+r.dataset.n?lnP(+r.dataset.n):lnA.pause());
lnA.onended=()=>{const i=lnR.findIndex(r=>+r.dataset.n==lnN);if(i>=0&&i+1<lnR.length)lnP(+lnR[i+1].dataset.n)};"""
# Thẻ "Hồ sơ vai" (05/12/2026): đọc nguon/ho_so.json (ho_so.py sinh), mỗi vai một thẻ: hình R6 tô màu da/áo/quần/tóc + đủ 18 ô, loại L/S/Đ, câu bằng chứng, chú ý
HS_KHOA = dict(dang='Dáng', tuoi='Tuổi, nhóm mặt', chuc_nang='Việc trong truyện', muon='Muốn gì', so='Sợ gì', thiet='Chỗ thiệt', bi_mat='Bí mật', quan_he='Quan hệ',
               bien_doi='Biến đổi', cam_mo='Đồ cầm, tay nào', thoi_quen='Thói quen', dang_di='Dáng đi', net_mat='Nét mặt (mã)', giong='Giọng', mau='Màu áo', do_mac='Đồ mặc',
               huy_hieu='Huy hiệu', xuat_hien='Có mặt ở câu')
HS_LOAI = {'L': ('#2e7d4f', 'lời nói rõ'), 'S': ('#2b5f8f', 'suy từ lời'), 'Đ': ('#8a6a14', 'tôi đặt')}
def _hs():
    f = T / 'nguon/ho_so.json'
    if not f.exists(): return '<p>⬜ Chưa có hồ sơ vai (bước 11: viết <code>nguon/ho_so.txt</code> rồi chạy <code>tools/phim/ho_so.py --tap &lt;tập&gt;</code>).</p>'
    VS = json.loads(doc(f)); dem = {k: sum(o['loai'] == k for v in VS for o in v['o'].values()) for k in HS_LOAI}
    h = [f'<p class=nho>{len(VS)} vai · {sum(dem.values())} ô · ' + ' · '.join(f'<span class=hsb style="background:{HS_LOAI[k][0]}">{k}</span> {HS_LOAI[k][1]}: {n}' for k, n in dem.items())
         + f' · nguồn <code>nguon/ho_so.txt</code>, máy soát <code>tools/phim/ho_so.py</code> · cập nhật {datetime.datetime.fromtimestamp(f.stat().st_mtime):%d/%m %H:%M}</p>']
    hd = T / 'b1/hoi_dong_ho_so.json'   # bước 11b: hội đồng 2 Opus + 1 Sonnet (phiếu 6)
    if hd.exists():
        K = json.loads(doc(hd)); ds_sua = (T / 'b1/hoi_dong_ho_so/da_sua.md')
        h.append(f'<div class=hsv style="border-color:#ffd166"><h3 style="margin:0 0 6px">Hội đồng kiểm hồ sơ (2 Opus + 1 Sonnet, độc lập)</h3><p class=nho>'
                 + ' · '.join(f'{E(x["ai"])}: {x["so_loi"]} lỗi, {E(x["ket"])}' for x in K['phieu'])
                 + f' · <b>{K["tong"]["sua"]}</b> nhóm ≥2/3 người nêu (tự sửa, {K["tong"]["sua_nang"]} NẶNG) · <b>{K["tong"]["bao"]}</b> nhóm 1 người nêu (bạn chọn)</p>'
                 + (f'<div style="border-left:3px solid #2e7d4f;padding-left:10px">{md(doc(ds_sua))}</div>' if ds_sua.exists() else '<p class=nho>⏳ chưa sửa theo hội đồng.</p>'))
        for xl, td in (('sua', 'Đã/ sẽ tự sửa (≥2/3 người nêu)'), ('bao', 'Chỉ báo (1 người nêu): bạn chọn có sửa không')):
            g = [x for x in K['nhom'] if x['xu_ly'] == xl]
            if not g: continue
            h.append(f'<h3>{td}</h3><div class=r><table class=hst>' + ''.join(
                f'<tr><td class=hsk>{E(x["ma"])}.{E(x["khoa"])}</td><td><span class=hsb style="background:{"#b3412f" if x["muc"] == "NẶNG" else "#555"}">{x["muc"]}</span> {x["so_nguoi"]}/3</td><td>'
                + ''.join(f'<div><b>{E(n["ai"])}</b>: {E(n["van_de"])}<div class=hsc>→ {E(n["de_xuat"])}</div></div>' for n in x['nguoi']) + '</td></tr>' for x in g) + '</table></div>')
        h.append('</div>')
    h.append('<div class=hsmuc>' + ''.join(f'<a href="#hs_{E(v["ma"])}"><i style="background:#{v["ao"]}"></i>{E(v["ten"])}</a>' for v in VS) + '</div>')
    for v in VS:
        da = v.get('da') or 'f2c9a8'; ga = v['ma'] == 'TOI'
        hinh = (f'<div class=r6><div class=r6t style="background:#{v["toc"] if not ga else da}">{"<b class=r6c></b><b class=r6b></b>" if ga else ""}</div><div class=r6d style="background:#{da}"></div>'
                f'<div class=r6g><span style="background:#{da}"></span><span class=r6a style="background:#{v["ao"]}"></span><span style="background:#{da}"></span></div>'
                f'<div class=r6q><span style="background:#{v["quan"]}"></span><span style="background:#{v["quan"]}"></span></div></div>')
        mau = ' '.join(f'<span class=hsm><i style="background:#{c}"></i>{t} #{c}</span>' for t, c in (('áo', v['ao']), ('quần', v['quan']), ('tóc', v['toc']), ('da', v.get('da'))) if c)
        rows = []
        for k, ten in HS_KHOA.items():
            o = v['o'].get(k)
            if not o: rows.append(f'<tr><td class=hsk>{ten}</td><td colspan=2 style="color:#ff8a7a">thiếu</td></tr>'); continue
            mau_l, chu_l = HS_LOAI.get(o['loai'], ('#444', '?'))
            bc = (f'<div class=hsc>câu {", ".join(map(str, o["cau"]))}' + (f' · “{E(o["chu"].replace(";", "”, “"))}”' if o['chu'] else '') + '</div>') if o['cau'] else ''
            cy = f'<div class=hsy>{E(o["chuy"])}</div>' if o['chuy'] else ''
            rows.append(f'<tr><td class=hsk>{ten}</td><td><span class=hsb style="background:{mau_l}" title="{chu_l}">{E(o["loai"])}</span></td><td>{E(o["nd"])}{bc}{cy}</td></tr>')
        h.append(f'<div class=hsv id="hs_{E(v["ma"])}"><div class=hsh>{hinh}<div><h3 style="margin:0">{E(v["ten"])} <small style="color:#9aa4ae">{E(v["ma"])} · {E(", ".join(v["dang"]))}'
                 f'{" · trang phục " + E(v["trang_phuc"]) if v.get("trang_phuc") else ""}</small></h3><div>{mau}</div><p style="margin:6px 0 0">{E(v["o"].get("chuc_nang", {}).get("nd", ""))}</p></div></div>'
                 f'<div class=r><table class=hst>{"".join(rows)}</table></div></div>')
    return ''.join(h)
js = doc(M1 / 'nghe_thu.js')
def thay(x, y):
    global js
    assert x in js, x; js = js.replace(x, y)
thay("return speechSynthesis.getVoices().filter(v => /^vi/i.test(v.lang) && (v.localService || $('#nt_mang').checked));", "return [];")
thay("$('#nt_mang').onchange = () => { dung(); capNhatGiong(); };\n", '')
thay("for (const [n, c, s] of [[b.ngo, '#7aa2ff', 'ngờ'], [b.lat", "for (const [n, c, s] of [[b.lat")
thay("let k = 'B'", "let k = 'W'")
thay("capNhatGiong(); chon('B');", "capNhatGiong(); chon('W');\n$('#nt_ct').onclick = () => nhay(B().m.find(q => q.nhip == 9).t0);\n$('#nt_keo').oninput = e => nhay(e.target.value / 1000 * B().giay);")
thay("$('#nt_gio').textContent = `${t.toFixed(1)} / ${b.giay.toFixed(1)} s`;", "$('#nt_gio').textContent = mm(t); $('#nt_tong').textContent = mm(b.giay); $('#nt_keo').value = t / b.giay * 1000; $('#nt_keo').style.setProperty('--p', t / b.giay * 100 + '%');")
thay("const am = new Audio()", "const mm = x => { x = Math.round(x); return Math.floor(x / 60) + ':' + String(x % 60).padStart(2, '0'); };\nconst am = new Audio()")
thay("'Thiết bị này chưa có giọng Việt trong máy. Vẫn xem phát được, chỉ không có tiếng.'", "'Bài này CHƯA CÓ GIỌNG. Thời gian là ước theo 4,9 tiếng mỗi giây.'")
thay("`Đã có sẵn ${mp3} câu giọng Việt trong file, không cần mạng.`", "`Giọng " + E(next(iter(gj.values()))['giong'] if gj else '') + ", ${mp3} câu, gói sẵn trong trang.`")
thay("if ($('#nt_doc').disabled && co) $('#nt_doc').checked = !!mp3;", "if (co) $('#nt_doc').checked = true;")
TEN_X = {'01':'Móc','02':'Luật đủ','03':'Thế giới hài','04':'Chỗ khác người','05':'Gài lộ','06':'Tai hoạ','07':'Đáy','08':'Nhận ra','09':'Thực hiện','10':'Hồi hộp','11':'Trả bằng hình','12':'Công lý','13':'Câu đảo'}
ai = lambda q: '' if q['ai'] == 'K' else f'<small style="color:#9aa6b5">{E(q["ai"])}: </small>'
LOI = '<p>⬜ Chưa có lời (bước 6 Viết cả bài).</p>' if not m else '<p class=nho>Số vàng bên phải là xương (13 xương cá). Câu tím: câu lật (đầu nhịp 8).</p><ol class=loi>' + ''.join(
    f'<li value={q["n"]}{" style=color:#c79bff" if q["lat"] else ""}>{ai(q)}{E(q["loi"])} <small style="color:#ffd166">· {xc.get(q["n"], "")}</small></li>' for q in m) + '</ol>'
cu = pathlib.Path(a.cu) if a.cu else T / 'b1/truoc_xuong13/truyen.json'
if cu.exists() and not m:
    C = json.loads(doc(cu)); DOI = '<p>⬜ Chưa có lời mới để so.</p><h3>Lời cũ</h3><ol class=loi>' + ''.join(f'<li value={c[0]}><small>{E(c[3])}</small></li>' for c in C['cau']) + '</ol>'
elif cu.exists():
    C = json.loads(doc(cu)); mc = set(c[3] for c in C['cau'])
    DOI = f'<p class=nho>So với bản cũ “{E(C.get("ten", ""))}” ({len(C["cau"])} câu). Câu màu vàng là câu mới hoặc đã sửa; câu trắng còn y nguyên chữ ở bản cũ.</p><ol class=loi>' + ''.join(
        f'<li value={q["n"]}>' + (E(q['loi']) if q['loi'] in mc else f'<b style="color:#ffd166">{E(q["loi"])}</b>') + '</li>' for q in m) + '</ol><h3>Lời cũ</h3><ol class=loi>' + ''.join(f'<li value={c[0]}><small>{E(c[3])}</small></li>' for c in C['cau']) + '</ol>'
else: DOI = '<p class=nho>Không có bản cũ để so.</p>'
def md(s):   # md tối giản: bảng | … |, gạch đầu dòng, đậm
    o = []; bang = False
    for l in s.splitlines():
        l2 = re.sub(r'\*\*(.+?)\*\*', r'<b>\1</b>', E(l))
        l2 = re.sub(r'(?<![*\w])\*([^*]+?)\*(?![*\w])', r'<i>\1</i>', l2)
        if l.startswith('|'):
            if re.match(r'^\|[-| ]+\|$', l): continue
            o.append(('<div class=r><table>' if not bang else '') + '<tr>' + ''.join(f'<td>{x.strip()}</td>' for x in l2.strip('|').split('|')) + '</tr>'); bang = True; continue
        if bang: o.append('</table></div>'); bang = False
        if l.startswith('# '): o.append(f'<h3>{l2[2:]}</h3>')
        elif l.startswith('### '): o.append(f'<h4>{l2[4:]}</h4>')
        elif l.startswith('## '): o.append(f'<h3>{l2[3:]}</h3>')
        elif l.startswith('- '): o.append(f'<p>• {l2[2:]}</p>')
        elif l.strip(): o.append(f'<p>{l2}</p>')
    return ''.join(o) + ('</table></div>' if bang else '')
BX = md(doc(T / 'b1/bang_xuong.md')) if (T / 'b1/bang_xuong.md').exists() else '<p>Chưa có bảng xương.</p>'
if KD:
    sg = json.loads(doc(T / 'b0/dau_vao/sub_goc.json')); gcau = {c['so']: c for c in sg['cau']}; lv = {q['n']: q['loi'].replace('*', '') for q in m}
    fd = T / 'b1/doi_chieu_dich.txt'
    dc = [q for q in ([x.strip() for x in l.split('|')] for l in (doc(fd).splitlines() if fd.exists() else [])) if len(q) >= 3 and all(x.isdigit() for x in q[:3])]
    gs = lambda a_, b_: ' '.join(gcau[i]['goc'] for i in range(int(a_), int(b_) + 1) if i in gcau)
    gio = lambda a_: f"{gcau[int(a_)]['t0']:.1f}s" if int(a_) in gcau else ''
    hang = ''.join((f'<tr style="opacity:.55"><td>bỏ</td><td>{gio(q[1])}</td><td>{E(gs(q[1], q[2]))}</td><td><i>{E(q[3] if len(q) > 3 else "")}</i></td></tr>' if q[0] == '0' else
                    f'<tr><td>{q[0]}</td><td>{gio(q[1])}</td><td>{E(gs(q[1], q[2]))}<br><small>sub {q[1]}–{q[2]}</small></td><td>{E(lv.get(int(q[0]), "?"))}</td></tr>') for q in dc)
    DOI = (f'<p class=nho>Dịch sát + Việt hoá: {len(sg["cau"])} dòng sub gốc ({sg["dai_video"]:.0f} s video) → {len(m)} câu Việt. Mỗi hàng là một câu Việt và các dòng sub nó dịch; hàng mờ là sub bị bỏ.</p>'
           f'<div class=r><table class=sav><tr><td><b>Câu</b></td><td><b>Giờ gốc</b></td><td><b>Sub gốc</b></td><td><b>Lời Việt</b></td></tr>{hang}</table></div>') if dc else '<p>⬜ Chưa dịch (D3).</p>'
    bxs = doc(T / 'b1/bang_xuong.md') if (T / 'b1/bang_xuong.md').exists() else ''
    mv = re.search(r'^## [^\n]*Việt hoá[^\n]*\n.*?(?=^## |\Z)', bxs, re.M | re.S)
    ftc = T / 'b0/mau/ten_cam.txt'; tc = [x.strip() for x in doc(ftc).splitlines() if x.strip() and not x.startswith('#')] if ftc.exists() else []
    VH = (md(mv.group(0)) if mv else '<p>⬜ Chưa có mục Việt hoá trong b1/bang_xuong.md (D3).</p>') + '<h3>Tên riêng của video mẫu (cấm dùng)</h3><p>' + (E(', '.join(tc)) or 'chưa ghi') + \
         '</p><p class=nho>Tên nào ở đây lọt vào lời Việt thì máy báo LỖI (sub_dich.py kiem).</p>'
    def anh(f):   # thu nhỏ tờ 10 khung để gói vào trang
        try:
            from PIL import Image; import io
            im = Image.open(f); im.thumbnail((800, 800)); b = io.BytesIO(); im.convert('RGB').save(b, 'JPEG', quality=68)
            return 'data:image/jpeg;base64,' + base64.b64encode(b.getvalue()).decode()
        except Exception: return ''
    tk = doc(T / 'b0/mau/tham_khao.md') if (T / 'b0/mau/tham_khao.md').exists() else ''
    ks = re.findall(r'^## Shot (\d+) ([^\n]*)\n(.*?)(?=^## Shot |\Z)', tk, re.M | re.S)
    VM = (f'<p class=nho>{len(ks)} shot. Mỗi ảnh là 10 khung của một shot; phiếu bên dưới do agent xem hình ghi. Chỉ để tham khảo dựng (bối cảnh, máy, đạo cụ), không chép vào phim.</p>' +
          ''.join(f'<div class=vm><h4>Shot {n} <small>{E(td_)}</small></h4>' + (f'<img src="{anh(T / f"b0/mau/khung10/s{int(n):02d}.jpg")}" alt="10 khung shot {n}">' if (T / f'b0/mau/khung10/s{int(n):02d}.jpg').exists() else '') +
                  '<ul>' + ''.join(f'<li>{E(l[2:])}</li>' for l in th.splitlines() if l.startswith('- ')) + '</ul></div>' for n, td_, th in ks)) if ks else '<p>⬜ Chưa mổ video (D2: sub_dich.py mo).</p>'
    dd = SDI.trang_thai_duyet(T); fdd = T / 'b1/duyet_dich.md'
    DD = (f'<p><b>{ {True: "✅ Đã duyệt dịch.", False: "⚠️ Chưa ưng: xem dòng cuối, sửa ở D3 rồi soạn lại gói.", None: "⏳ Đang chờ duyệt."}[dd] }</b></p>' + md(doc(fdd))) if fdd.exists() else \
         '<p>⬜ Chưa soạn gói Duyệt dịch (sau 5c: <code>sub_dich.py --phim &lt;tập&gt; duyet</code>).</p>'
BX = '<p class=nho>13 xương: ' + ' · '.join(f'<b>{k}</b> {v} ({"–".join(map(str, X[k][0])) if k in X else "bỏ"})' for k, v in TEN_X.items()) + '</p>' + BX
CHAN = {1: 'Bất ngờ lớp 2', 2: 'Nghẹn', 3: 'Gà tự chọn, tự giải', 4: 'Tự nhiên', 5: 'Hiểu luật', 6: 'Nhân quả', 7: 'Không vô lý', 8: 'Viral (câu 1–3)', 9: 'Khung Rô'}
DM = ''
for f in sorted(T.glob('b1/doc_mu_gop*.json'), key=lambda p: (p.name != 'doc_mu_gop.json', p.name), reverse=True):
    for ma, r in json.loads(doc(f)).items():
        ten = 'Vòng mới nhất' if f.name == 'doc_mu_gop.json' else f.stem.replace('doc_mu_gop_', '').replace('vong', 'Vòng ')
        DM += f'<h3>{E(ten)} · {r.get("nguoi", 3)} người đọc · {"ĐẠT" if r.get("dat") else "TRƯỢT"}</h3><ul>' + ''.join(
            f'<li>{"✅" if v else ("⬜" if v is None else "❌")} Cổng {k} {CHAN.get(int(k), "")}{"" if int(k) in r.get("chan", []) else " (chỉ báo)"}: {E(str(r["bang_chung"].get(k, "")))}</li>' for k, v in r['cong'].items())
        if 'xuong' in r: DM += f'<li>{"✅" if r["xuong"] else ("⬜" if r["xuong"] is None else "⚠️")} Cổng X 13 xương (chỉ báo): {E(str(r.get("bang_chung_xuong") or "-"))}</li>'
        DM += '</ul>'
DM = DM or '<p>Chưa đọc mù.</p>'
so = subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(GOC / 'tools/phim/soat_loi.py'), '--tap', a.tap], capture_output=True, text=True, encoding='utf8').stdout.splitlines() if CAU else []
ky = {'ĐẠT': '✅', 'LỖI': '❌', 'CHỈ BÁO': 'ℹ️', 'CHƯA ĐO': '⬜'}
MAY = ('<ul>' + ''.join(f'<li>{ky.get(l[:9].strip(), "")} {E(l[9:].strip())}</li>' for l in so if l[:9].strip() in ky) + f'</ul><p><b>{E(so[-1] if so else "")}</b></p>') if so else '<p>⬜ Chưa chạy máy soát (bước 7, cần lời + truyen.json).</p>'
khoa = (T / 'b1/khoa_loi.md'); kh = doc(khoa) if khoa.exists() else ''
gc = pathlib.Path(a.ghi_chu) if a.ghi_chu else T / 'b1/cho_duyet.md'
def buoc():   # 11 bước của skill phim-kich-ban-tu-sinh, dò bằng file có trên đĩa
    tc = T / 'b1/thi_cot'; co = lambda *g: any(x for p in g for x in tc.glob(p))
    try: pn = json.loads(doc(T / 'b0/phieu_dau_vao.json'))
    except Exception: pn = {}
    bx = doc(T / 'b1/bang_xuong.md') if (T / 'b1/bang_xuong.md').exists() else ''
    dm = list(T.glob('b1/doc_mu_gop*.json'))
    tj = json.loads(doc(T / 'tap.json')) if (T / 'tap.json').exists() else {}
    lf = T / (tj.get('loi') or 'nguon/loi.txt'); hs = T / 'nguon/ho_so.json'
    hs_ok = hs.exists() and (not lf.exists() or hs.stat().st_mtime >= lf.stat().st_mtime)   # hồ sơ cũ hơn lời = chưa làm lại
    d = lambda so, f: True if f'duyệt {so}: đạt' in kh.lower() else (None if (T / f).exists() else False)
    if KD:
        tk = doc(T / 'b0/mau/tham_khao.md') if (T / 'b0/mau/tham_khao.md').exists() else ''
        try: k4 = bool(CAU) and not any(x == 'LOI' for x, _ in SDI.kiem(T, pn))
        except (Exception, SystemExit): k4 = False
        dd = SDI.trang_thai_duyet(T)
        return [('0 Nhận tập (phiếu niêm phong)', bool(pn.get('niem_phong'))), ('D1 Gốc: sub → sub_goc.json', True),
                ('D2 Mổ video: shot, 10 khung, phiếu tham khảo', (not re.search(r'^- [^:\n]+:\s*$', tk, re.M)) if tk else False),
                ('D3 Dịch: lời Việt, xương, đối chiếu', bool(CAU) and (T / 'b1/doi_chieu_dich.txt').exists()), ('D4 Kiểm dịch sát', k4),
                ('5c Soát xương 7 điều', bool(SDI.soat_5c(T)[0])), ('Duyệt dịch', True if dd else (None if (T / 'b1/duyet_dich.md').exists() else False)),
                ('7 Máy soát lời', bool(so) and so[-1].rstrip().endswith('ĐẠT')), ('8 Đọc mù', bool(dm)),
                ('9 Nghe thử (giọng)', bool(gj)), ('Duyệt 2', d(2, 'b1/duyet_2.md')),
                ('10 Khoá lời', 'sha' in kh.lower()), ('11 Hồ sơ vai, mặt, chữ đỏ', hs_ok or (None if hs.exists() else False)),
                ('Duyệt 3 (cổng chặn dải 2)', d(3, 'b1/duyet_3.md'))]
    return [('0 Nhận tập (phiếu niêm phong)', bool(pn.get('niem_phong'))), ('1 Nhận đề (de.md)', co('de.md')),
            ('2 Vòng 1: 6 cốt', co('vong1*')), ('3 Chọn 2 cốt', co('chon_2*', 'cham_vong1*')),
            ('Duyệt 1', (T / 'b1/duyet_1.md').exists() or co('duyet_1*')), ('4 Vòng 2: 2 cốt 13 dòng', co('vong2*')),
            ('5 Chấm X, Y', co('cham_xy*', 'cham_vong2*')), ('5b Dựng xương', bool(bx)),
            ('5c Soát xương 7 điều', bool(re.search(r'5c.*ĐẠT', bx))), ('6 Viết cả bài', bool(CAU)),
            ('7 Máy soát lời', bool(so) and so[-1].rstrip().endswith('ĐẠT')), ('8 Đọc mù', bool(dm)),
            ('9 Nghe thử (giọng)', bool(gj)), ('Duyệt 2', d(2, 'b1/duyet_2.md')),
            ('10 Khoá lời', 'sha' in kh.lower()), ('11 Hồ sơ vai, mặt, chữ đỏ', hs_ok or (None if hs.exists() else False)),
            ('Duyệt 3 (cổng chặn dải 2)', d(3, 'b1/duyet_3.md'))]
BUOC = buoc()
TT = (f'<div style="border-left:4px solid #ffd166;padding:2px 12px;background:#1c222b">{md(doc(gc))}</div>' if gc.exists() else '') + f'''<p class=nho>Cập nhật {datetime.datetime.now():%d/%m/%Y, %H:%M}.</p><h3>Các bước dải 1</h3><ul>
{"".join(f"<li>{'✅' if v else ('⏳' if v is None else '⬜')} {E(k)}</li>" for k, v in BUOC)}</ul><h3>Đang ở đâu</h3><ul>
<li>{"✅" if m else "⬜"} Lời: {f'{len(m)} câu, {sum(len(re.findall(r"\w+", q["loi"])) for q in m)} tiếng' if m else "chưa viết"}.</li>
<li>{"✅" if so and so[-1].endswith("ĐẠT") else ("❌" if so else "⬜")} Máy soát: {E(so[-1] if so else "chưa chạy")}</li>
<li>{"✅" if gj else "⬜"} Giọng: {E(next(iter(gj.values()))["giong"]) + f", {len(gj)} câu, {D['W']['giay']:.0f} giây" if gj else "chưa lồng tiếng"}.</li>
<li>{"✅" if "sha" in kh.lower() else "⬜"} Khoá lời: {"đã khoá" if "sha" in kh.lower() else "chưa khoá"}.</li></ul>
<h3>Cơ chế</h3><p>{E(tr.get("co_che_kieu", ""))}: {E(tr.get("co_che", ""))}</p><h3>Chuỗi lời giải</h3><p>{E(tr.get("chuoi_loi_giai", ""))}</p>
<h3>Ba dòng</h3><ul>{"".join(f"<li><b>{k}</b>: {E(v)}</li>" for k, v in tr.get("ba_dong", {}).items())}</ul>
<h3>Phương án đã xét</h3><ul>{"".join(f"<li><b>{E(p['y'])}</b> ({p['diem']}): {E(p['vi_sao'])}</li>" for p in tr.get("phuong_an", []))}</ul>
<h3>Vai</h3><ul>{"".join(f"<li><b>{E(v['ma'])}</b> {E(v.get('ten', ''))}{' (nền)' if v.get('nen') else ''}</li>" for v in tr.get("vai", []))}</ul>
<h3>Gài → trả</h3><ul>{"".join(f"<li>{E(g['chi_tiet'])}: câu {g['gai']} → {g['tra']} · {E(g.get('nghia_moi', ''))}</li>" for g in tr.get("gai", []))}</ul>'''
NT = '<p>⬜ Chưa có lời để nghe thử (bước 6 viết, bước 9 lồng tiếng).</p>' if not m else '''<div id=nt_bai class=dk></div><p id=nt_bao class=nho></p><canvas id=nt_tl></canvas>
<div class=tl><span id=nt_gio>0:00</span><input type=range id=nt_keo min=0 max=1000 value=0 aria-label="Kéo thời gian"><span id=nt_tong>0:00</span></div>
<div class="dk nut"><button id=nt_play>Phát</button><button id=nt_ct>Tới cao trào</button><button id=nt_lui>Câu trước</button><button id=nt_toi>Câu sau</button><select id=nt_toc aria-label="Tốc độ"><option value=1>x1</option><option value=.75>x0.75</option><option value=1.5>x1.5</option></select><label><input type=checkbox id=nt_doc checked> Đọc lời</label><select id=nt_giong hidden></select></div>
<div id=nt_chu></div><p id=nt_nay></p><ul id=nt_ds></ul><p class=nho>Đường đỏ: cảm xúc do người viết tự khai. Nền tím: câu lật. Nền đỏ: cao trào.</p>'''
D2 = (T / 'b1/duyet_2.md'); D2 = md(doc(D2)) if D2.exists() else '<p>⬜ Chưa soạn gói Duyệt 2 (sinh bằng <code>tools/tap_phim/trinh_duyet_2.py</code> sau bước 9).</p>'
D3 = (T / 'b1/duyet_3.md'); D3 = md(doc(D3)) if D3.exists() else '<p>⬜ Chưa soạn gói Duyệt 3 (sinh bằng <code>tools/tap_phim/duyet_3.py --tap &lt;tập&gt;</code> sau bước 11). Duyệt 3 là cổng chặn: chưa đạt thì không sang dải 2.</p>'
TRANG = {True: ('#1f5f3a', '✅'), None: ('#6b5310', '⏳'), False: ('#2c3541', '⬜')}
# Sơ đồ khối dải 1 (thay bảng cũ↔mới của M1): luồng hiện hành của skill A, xếp chữ Z (4 ô/hàng, 2 ô/hàng trên điện thoại), tô theo trạng thái tập
KHOI = {   # nhãn trong BUOC → (ai làm, ra file, nhánh quay lại)
    '0 Nhận tập (phiếu niêm phong)': ('phiên này', 'b0/phieu_dau_vao.json · trang M1 rỗng', ''),
    '1 Nhận đề (de.md)': ('phiên này', '3 câu "Ở thị trấn này…" → b1/thi_cot/de.md', ''),
    '2 Vòng 1: 6 cốt': ('1 Opus', 'vong1_6_cot.md', ''),
    '3 Chọn 2 cốt': ('1 Sonnet · thang /130', 'chon_2.md', ''),
    'Duyệt 1': ('bạn (hoặc tự duyệt)', 'duyệt đề + cốt', 'chưa ưng → về 2'),
    '4 Vòng 2: 2 cốt 13 dòng': ('2 Opus song song', 'vong2_*.md', ''),
    '5 Chấm X, Y': ('1 Sonnet · thang /80', 'cham_xy.md · 1 bài thắng', ''),
    '5b Dựng xương': ('Opus thắng', 'b1/bang_xuong.md (13 xương)', ''),
    '5c Soát xương 7 điều': ('phiên này · cổng chặn', 'cuối bang_xuong.md', 'trượt → về 5b, ≤ 2 lần'),
    '6 Viết cả bài': ('Opus thắng · cao trào trước', 'nguon/loi.txt + truyen.json', ''),
    '7 Máy soát lời': ('soat_loi.py', '0 LỖI', 'LỖI → về 6, ≤ 3 lần'),
    '8 Đọc mù': ('3 Sonnet · lượt 0, 1, 1b, cả bài', 'b1/doc_mu_gop.json · 9 cổng', 'trượt → về 6 hoặc 5b, ≤ 2 vòng'),
    '9 Nghe thử (giọng)': ('giọng Đức Trí', 'giong_ghep/ · thẻ Nghe thử', ''),
    'Duyệt 2': ('bạn (hoặc tự duyệt)', 'b1/duyet_2.md', 'chưa ưng → về 6'),
    '10 Khoá lời': ('phiên này', 'b1/khoa_loi.md (sha256)', ''),
    '11 Hồ sơ vai, mặt, chữ đỏ': ('ho_so.py · khâu 1.2, 1.3', 'nguon/ho_so.json · chữ đỏ *…*', ''),
    'Duyệt 3 (cổng chặn dải 2)': ('bạn · duyet_3.py --kiem', 'b1/duyet_3.md · khoa_loi.md', 'chưa đạt → CHẶN'),
}
if KD: KHOI.update({
    '0 Nhận tập (phiếu niêm phong)': ('phiên này', 'phiếu nhánh A + mp4 + sub .srt · trang M1', ''),
    'D1 Gốc: sub → sub_goc.json': ('sub_dich.py goc', 'b0/dau_vao/sub_goc.json', ''),
    'D2 Mổ video: shot, 10 khung, phiếu tham khảo': ('sub_dich.py mo · Sonnet xem hình', 'b0/mau/tham_khao.md · ten_cam.txt', ''),
    'D3 Dịch: lời Việt, xương, đối chiếu': ('1 Opus · dịch sát + Việt hoá', 'loi.txt · truyen.json · bang_xuong.md · doi_chieu_dich.txt', ''),
    'D4 Kiểm dịch sát': ('sub_dich.py kiem', '0 LỖI', 'LỖI → về D3'),
    '5c Soát xương 7 điều': ('phiên này · cổng chặn', 'cuối bang_xuong.md', 'trượt → Opus sửa D3, ≤ 2 lần'),
    'Duyệt dịch': ('bạn (Bán, Thủ công) hoặc tự duyệt', 'b1/duyet_dich.md · sub_dich.py duyet/dat', 'chưa ưng → về D3'),
    '8 Đọc mù': ('3 Sonnet · lượt 0, 1, 1b, cả bài', 'b1/doc_mu_gop.json · 9 cổng', 'trượt → về D3, ≤ 2 vòng'),
    '9 Nghe thử (giọng)': ('giọng Việt lồng sau', 'giong_ghep/ · thẻ Nghe thử', ''),
    'Duyệt 2': ('bạn (Bán, Thủ công) hoặc tự duyệt', 'b1/duyet_2.md', 'chưa ưng → về D3')})
TRANG = {True: ('#1f5f3a', '✅ xong'), None: ('#6b5310', '⏳ đang chờ'), False: ('#1c222b', '⬜ chưa')}
def o_khoi(k, v):
    ai, ra, ve = KHOI.get(k, ('', '', ''))
    return (f'<div class=zk style="background:{TRANG[v][0]};border-color:{"#ffd166" if k.startswith("Duyệt") else "#3a4655"}"><small>{TRANG[v][1]}</small>'
            f'<b>{E(k)}</b><span>{E(ai)}</span><span class=zr>{E(ra)}</span>' + (f'<span class=zv>↺ {E(ve)}</span>' if ve else '') + '</div>')
SD1 = (f'<h3>Sơ đồ khối dải 1 · {"skill phim-kich-ban-co-san, kiểu dịch" if KD else "skill phim-kich-ban-tu-sinh"}</h3><p class=nho>Đọc theo hình chữ Z: mỗi hàng từ trái sang phải, hết hàng xuống đầu hàng dưới. '
       'Viền vàng là lần duyệt; ↺ là nhánh quay lại sửa.</p><div class=zz>' + ''.join(o_khoi(k, v) for k, v in BUOC) +
       '<div class=zk style="border-color:#9aa6b5;border-style:dashed"><small>→ tiếp</small><b>Dải 2 (M2)</b><span>động tác, đạo cụ, tiếng</span><span class=zr>chỉ chạy khi Duyệt 3 đạt</span></div></div>')
CSS_Z = """.zz{display:grid;grid-template-columns:repeat(4,1fr);gap:14px 22px;margin:10px 0}.zk{position:relative;border:1px solid;border-radius:8px;padding:8px 10px;display:flex;flex-direction:column;gap:2px;font-size:14px;line-height:1.35}
.zk b{font-size:15px}.zk small,.zk span{color:#c9d2dc}.zk .zr{color:#9aa6b5;font-size:13px}.zk .zv{color:#ff8a7a;font-size:13px}
.zk::after{content:'→';position:absolute;right:-18px;top:50%;transform:translateY(-50%);color:#ffd166;font-weight:700}
.zk:nth-child(4n)::after,.zk:last-child::after{content:none}
@media (max-width:640px){.zz{grid-template-columns:repeat(2,1fr)}.zk:nth-child(4n)::after{content:'→'}.zk:nth-child(2n)::after,.zk:last-child::after{content:none}}"""
HS = _hs()   # gọi sau khi có md()
TT = re.sub(r'<h3>[^<]+</h3>(<p>(: )?</p>|<ul></ul>)', '', TT)   # bỏ mục trống (kiểu dịch không có cơ chế, phương án…)
THE = [('Lời theo nhịp', LN), ('Hồ sơ vai', HS), ('Nghe thử', NT), ('Duyệt 2', D2), ('Duyệt 3', D3), ('Lời', LOI), ('So lời cũ', DOI), ('Bảng xương', BX), ('Đọc mù', DM), ('Trạng thái', TT), ('Máy soát', MAY)]
if KD: THE = [('Lời theo nhịp', LN), ('Hồ sơ vai', HS), ('Nghe thử', NT), ('Duyệt dịch', DD), ('Duyệt 2', D2), ('Duyệt 3', D3), ('Lời', LOI), ('So Anh ↔ Việt', DOI),
              ('Việt hoá', VH), ('Video mẫu', VM), ('Bảng xương', BX), ('Đọc mù', DM), ('Trạng thái', TT), ('Máy soát', MAY)]
CSS = re.search(r"CSS = '''(.*?)'''", doc(M1 / 'css_goc.txt'), re.S)[1]
SD = pathlib.Path(__file__).resolve().parent / 'm1_so_do'   # 2 thẻ sơ đồ chép y từ trang M1 (W3yVt7su…): Sơ đồ khối + Sơ đồ hệ thống (nguồn M2)
if SD.exists():
    THE.append(('Sơ đồ khối', SD1))
    THE.append(('Sơ đồ hệ thống', doc(SD / 'so_do_he_thong.html').replace('#s7{', f'#s{len(THE)}{{')))
    CSS += '\n' + doc(SD / 'css.txt')
CSS += chr(10) + CSS_Z + chr(10) + '.sav td:nth-child(3){color:#9aa6b5;font-size:14px}.sav td small{color:#6b7682}.sav td:nth-child(4){font-size:16px}.vm{border-top:1px solid #2c3541;padding:10px 0}.vm h4{margin:4px 0}.vm h4 small{color:#9aa6b5;font-weight:400}.vm img{width:100%;border-radius:6px;display:block;margin:6px 0}.vm ul{margin:4px 0;padding-left:1.2em;font-size:14.5px}'
td = a.tieu_de or (f'Duyệt lời: {tr.get("vat", "")} · {tr.get("ten", "")}' if tr else f'Duyệt lời: {T.name} (dải 1 đang chạy)')
SC = ('<script>const D=' + json.dumps(D, ensure_ascii=False).replace('</', '<' + chr(92) + '/') + ';' + chr(10) + js + chr(10) + JS_LN + '</script>') if m else ''
ra = pathlib.Path(a.ra) if a.ra else T / 'b1/duyet_m1.html'
ra.write_text(f'''<!doctype html><html lang=vi><head><meta charset=utf-8><meta name=viewport content="width=device-width,initial-scale=1"><meta name=color-scheme content=dark><title>{E(td)}</title><style>
:root{{color-scheme:dark}}*{{box-sizing:border-box}}body{{margin:0;background:#11151b;color:#e8ecf1;font:17px/1.6 "Segoe UI",system-ui,sans-serif}}
main{{max-width:900px;margin:auto;padding:16px}}h1{{font-size:24px;margin:8px 0 12px}}h3{{font-size:17px;margin:22px 0 6px}}
nav{{display:flex;flex-wrap:wrap;gap:6px;position:sticky;top:0;background:#11151b;padding:8px 0;z-index:2}}
button{{font:inherit;font-size:15px;background:#1c222b;color:#e8ecf1;border:1px solid #2c3541;border-radius:6px;padding:6px 11px;cursor:pointer}}button[aria-selected=true]{{background:#ffd166;color:#16130a;border-color:#ffd166}}
section[hidden]{{display:none}}.loi{{padding-left:2.4em}}.loi li{{margin:6px 0;font-size:18px}}.r{{overflow-x:auto}}table{{border-collapse:collapse;font-size:15px}}td{{border-bottom:1px solid #2c3541;padding:6px 10px;vertical-align:top}}
{CSS}
#nt_giong{{display:none}}.hsb{{display:inline-block;min-width:22px;text-align:center;border-radius:4px;color:#fff;font-size:12px;font-weight:700;padding:0 5px}}.hsmuc{{display:flex;flex-wrap:wrap;gap:6px;margin:8px 0 14px}}.hsmuc a{{color:#e8ecf1;text-decoration:none;border:1px solid #2c3541;border-radius:14px;padding:2px 10px;font-size:14px}}.hsmuc i,.hsm i{{display:inline-block;width:11px;height:11px;border-radius:3px;margin-right:5px;vertical-align:-1px;border:1px solid #0006}}.hsv{{border:1px solid #2c3541;border-radius:10px;padding:12px;margin:0 0 16px;background:#151a21}}.hsh{{display:flex;gap:16px;align-items:center;margin-bottom:8px}}.hsm{{font-size:13px;color:#c9d2dc;margin-right:10px;white-space:nowrap}}.hst{{width:100%}}.hst td{{font-size:14.5px}}.hsk{{color:#ffd166;white-space:nowrap;width:120px}}.hsc{{color:#8fb8de;font-size:13px;margin-top:2px}}.hsy{{color:#9aa4ae;font-size:13px;font-style:italic;margin-top:2px}}.r6{{flex:none;width:64px;display:flex;flex-direction:column;align-items:center}}.r6t{{position:relative;width:30px;height:10px;border-radius:6px 6px 0 0}}.r6c{{position:absolute;left:11px;top:-7px;width:8px;height:8px;background:#e8453c;border-radius:50% 50% 0 0}}.r6b{{position:absolute;left:0;right:0;bottom:-4px;height:4px;background:#e8453c}}.r6d{{width:30px;height:22px;border-radius:0 0 5px 5px}}.r6g{{display:flex;gap:2px;margin-top:2px}}.r6g span{{width:14px;height:34px;border-radius:3px}}.r6g .r6a{{width:30px}}.r6q{{display:flex;gap:2px;margin-top:2px}}.r6q span{{width:14px;height:34px;border-radius:3px}}table.ln{{width:100%}}.ln td:nth-child(-n+2){{color:#7d8790;white-space:nowrap;font-size:13px}}.ln td:nth-child(3){{color:#c9a55a;white-space:nowrap;font-size:13px}}tr.lnh td{{color:#6fb3e0;font-weight:700;padding-top:16px;font-size:16px}}tr.lnh small{{color:#9aa4ae;font-weight:400}}tr.lnc{{cursor:pointer}}tr.lnc:hover{{background:#1a1f25}}tr.lnl td:nth-child(4){{color:#d6b4ff}}tr.lnc.on{{background:#24435a}}.tl{{display:flex;gap:12px;align-items:center;margin-top:10px;font:600 22px/1 Consolas,monospace;color:#ffd166}}
.tl input{{appearance:none;flex:1;min-width:0;height:12px;margin:8px 0;border-radius:6px;cursor:pointer;background:linear-gradient(90deg,#ffd166 var(--p,0%),#2c3541 var(--p,0%))}}
.tl input::-webkit-slider-thumb{{appearance:none;width:22px;height:22px;border-radius:50%;background:#fff}}
.nut button{{font-size:17px;padding:9px 14px}}#nt_play{{background:#ffd166;color:#16130a;font-weight:700;min-width:92px}}#nt_keo:focus-visible,button:focus-visible{{outline:2px solid #fff;outline-offset:2px}}</style></head><body><main><h1>{E(td)}</h1>
<nav>{''.join(f'<button data-i={i}>{t}</button>' for i, (t, _) in enumerate(THE))}</nav>
{''.join(f'<section id=s{i} hidden>{b}</section>' for i, (_, b) in enumerate(THE))}</main><script>
const mo=i=>{{document.querySelectorAll('section').forEach((s,n)=>s.hidden=n!=i);document.querySelectorAll('nav button').forEach((b,n)=>b.setAttribute('aria-selected',n==i));dispatchEvent(new Event('resize'))}};
document.querySelector('nav').addEventListener('click',e=>e.target.dataset.i&&mo(+e.target.dataset.i));mo(0);
</script>{SC}</body></html>''', encoding='utf8', newline='\n')
print(f'{ra} · {len(m)} câu · {D["W"]["giay"]:.1f} s · giọng {"có" if gj else "CHƯA"} · {ra.stat().st_size // 1024} KB')
