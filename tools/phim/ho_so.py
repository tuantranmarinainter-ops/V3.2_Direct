"""Đọc nguon/ho_so.txt → soát → the/ho-so.html + nguon/ho_so.json. Chạy: python -I -X utf8 -B ho_so.py (mã 1 khi còn LỖI)."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, MA as _MA, GOC as _GOC, tep_loi, du_lieu   # code chung: dữ liệu ở thư mục tập TAP
import hashlib, html, json, pathlib, re, sys
O = TAP
GOC = _GOC
e = html.escape
KHOA = dict(dang='Dáng', tuoi='Tuổi và nhóm mặt', chuc_nang='Việc trong truyện', muon='Muốn gì', so='Sợ gì', thiet='Chỗ thiệt', bi_mat='Bí mật', quan_he='Quan hệ', bien_doi='Biến đổi từ … thành …',
            cam_mo='Đồ cầm lúc mở, tay nào', thoi_quen='Thói quen nhìn thấy được', dang_di='Dáng đi', net_mat='Nét mặt', giong='Giọng', mau='Màu áo', do_mac='Đồ mặc', huy_hieu='Huy hiệu', xuat_hien='Có mặt ở câu nào')
COT_THEM = ('da', 'trang_phuc', 'mu', 'mo_hinh')   # cột tuỳ chọn ở dòng @
LOAI = dict(L='Lời nói rõ', S='Suy từ lời', Đ='Tôi đặt')
loi = {int(m[1]): m[2] for m in re.finditer(r'^(\d+)\|[^|]*\|[^|]*\|[^|]*\|(.*)$', tep_loi().read_text(encoding='utf8'), re.M)}
VAI, L = [], []
for so, d in enumerate((O / 'nguon/ho_so.txt').read_text(encoding='utf8').splitlines(), 1):
    if not d.strip() or d[0] == '#': continue
    if d[0] == '@':
        p = [x.strip() for x in d[1:].split('|')]
        VAI.append(dict(ma=p[0], ten=p[1], ao=p[2], quan=p[3], toc=p[4], dang=p[5].split(','), o={}))
        for x in p[6:]:   # cột tuỳ chọn khoá=giá trị (C1): da, trang_phuc, mu, mo_hinh
            k, _, g = x.partition('=')
            k, g = k.strip(), g.strip()
            if k not in COT_THEM or not g: L.append(f'dòng {so}: cột lạ "{x}" (chỉ nhận {", ".join(COT_THEM)} dạng khoá=giá trị)'); continue
            if k == 'da' and not re.fullmatch(r'[0-9a-fA-F]{6}', g): L.append(f'dòng {so}: da={g} không phải 6 chữ hex'); continue
            if k == 'mu':
                try: g = json.loads(g) if g[0] == '{' else dict(zip(('kieu', 'mau'), g.split(':', 1)))
                except ValueError: g = {}
                if not (g.get('kieu') and g.get('mau')): L.append(f'dòng {so}: mu cần dạng kieu:mau hoặc JSON'); continue
            VAI[-1].setdefault('_them', {})[k] = g
        continue
    p = d.split('|')
    if len(p) != 6: L.append(f'dòng {so}: {len(p)} cột, cần 6'); continue
    k, nd, loai, cau, chu, chuy = [x.strip() for x in p]
    v = VAI[-1]
    if k not in KHOA: L.append(f'dòng {so}: khoá lạ {k}')
    if k in v['o']: L.append(f'dòng {so}: trùng {k}')
    cs = [int(x) for x in cau.split(',') if x]
    if any(c not in loi for c in cs): L.append(f'dòng {so}: câu ngoài {min(loi)}–{max(loi)}')
    for t in filter(None, chu.split(';')):
        if not any(t.lower() in loi.get(c, '').lower() for c in cs): L.append(f'{v["ma"]}.{k}: chữ "{t}" không có trong câu {cs}')
    if loai not in LOAI: L.append(f'dòng {so}: loại {loai}')
    if loai in 'LS' and not (cs and chu): L.append(f'{v["ma"]}.{k}: loại {loai} mà thiếu câu hoặc chữ làm bằng chứng')
    if not nd: L.append(f'{v["ma"]}.{k}: trống')
    v['o'][k] = dict(nd=nd, loai=loai, cau=cs, chu=chu, chuy=chuy)
GHEP = dict(tre_em={'tre-em'}, hoc_sinh={'nguoi-tre'}, chuan={'nguoi-tre', 'trung-nien'}, nguoi_gia={'cao-tuoi'})
bang = {m[1]: m[2] for m in re.finditer(r'^\| (\d+) \| ([^|]+?) \|', (GOC / 'tools/mat_dong/tfe_chung/bang_mat_ngan.md').read_text(encoding='utf8'), re.M)}
cam = {'25', '28', '29', '64', '69', '74'}
mau_ao = {}
so_ma = 0
for v in VAI:
    for k in KHOA:
        if k not in v['o']: L.append(f'{v["ma"]} thiếu ô {k}')
    for k in v['o']:
        pass
    tu = v['o'].get('tuoi', {}).get('nd', '')
    nhom = set(re.findall(r'tre-em|nguoi-tre|trung-nien|cao-tuoi', tu))
    for d in v['dang']:
        if not nhom & GHEP[d]: L.append(f'{v["ma"]}: dáng {d} không ghép được với {nhom}')
        if d not in v['o']['dang']['nd']: L.append(f'{v["ma"]}: ô Dáng không có {d}')
    if nhom - set().union(*(GHEP[d] for d in v['dang'])): L.append(f'{v["ma"]}: nhóm mặt thừa {nhom}')
    ma = re.findall(r'(?<![\d#,])\b(\d{2,3})\b(?!\s*(?:tuổi|tới|người))', re.sub(r'Câu [\d tới,]+:?', '', v['o']['net_mat']['nd']))
    so_ma += len(ma)
    for x in ma:
        if x not in bang or x in cam: L.append(f'{v["ma"]}: mã mặt {x} không có hoặc bị cấm')
    if not ma: L.append(f'{v["ma"]}: ô Nét mặt không có mã')
    if v['ao'] in mau_ao: L.append(f'{v["ma"]} trùng màu áo {mau_ao[v["ao"]]}')
    mau_ao[v['ao']] = v['ma']
    if '_' not in v['ma'] or not v['ma'].startswith(('HANG', 'PHU')):
        if '#' + v['ao'] not in v['o']['mau']['nd']: L.append(f'{v["ma"]}: màu trong ô khác màu vẽ')
    for k, o in v['o'].items():
        o['bam'] = hashlib.sha256('|'.join([o['nd'], o['loai'], str(o['cau']), o['chu'], o['chuy']]).encode()).hexdigest()[:10]
DT = (GOC / 'tools/kho_kit/DongTac.luau').read_text(encoding='utf8')
for t in re.findall(r'\b(?:gai_dau|khoanh_tay|head_nod_yes|ghi_chung|tay_vao_tui)\b', (O / 'nguon/ho_so.txt').read_text(encoding='utf8')):
    if f'D.{t}' not in DT: L.append(f'động tác {t} không có trong kho')
from soat_loi import kiem_vai_toi   # M1: vai TOI phải tên Gà
L += kiem_vai_toi(VAI, 'ho_so.txt')
n = sum(len(v['o']) for v in VAI)
dem = {k: sum(o['loai'] == k for v in VAI for o in v['o'].values()) for k in LOAI}
print(len(VAI), 'vai', n, 'ô', dem, 'mã mặt', so_ma, 'LỖI', len(L))
for x in L: print('LỖI', x)
if L: sys.exit(1)
_cu = {v.get('ma'): v for v in json.loads((O / 'nguon/ho_so.json').read_text(encoding='utf8'))} if (O / 'nguon/ho_so.json').exists() else {}
for v in VAI:   # gộp: khoá khai trong ho_so.txt thắng, khoá không khai thì GIỮ giá trị cũ trong ho_so.json (C1)
    th = v.pop('_them', {})
    for k in COT_THEM:
        if k in th: v[k] = th[k]
        elif k in _cu.get(v['ma'], {}): v[k] = _cu[v['ma']][k]
(O / 'nguon/ho_so.json').write_text(json.dumps(VAI, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')

TD = json.loads((O / 'nguon/tu_duyet.json').read_text(encoding='utf8')) if (O / 'nguon/tu_duyet.json').exists() else {}  # id -> băm lúc tự duyệt; ô đổi nội dung thì mất dấu tích
tich = lambda i, b: '<span class="td">✓ Tự duyệt</span>' if TD.get(i) == b else ''
CAO = dict(tre_em=3.98, hoc_sinh=5.0, chuan=5.48, nguoi_gia=4.9)


def nguoi(v, d=None):
    h = CAO[d or v['dang'][0]] * 26; u = h / 5.2; y = 150 - h; c = 45
    r = lambda x, yy, w, hh, f: f'<rect x="{c + x * u:.1f}" y="{y + yy * u:.1f}" width="{w * u:.1f}" height="{hh * u:.1f}" fill="#{f}" stroke="#121a20"/>'
    s = r(-.6, 0, 1.2, 1.2, 'e3b48c') + r(-.65, -.1, 1.3, .38, v['toc']) + r(-1, 1.2, 2, 2, v['ao']) + r(-2, 1.2, 1, 2, v['ao']) + r(1, 1.2, 1, 2, v['ao']) + r(-2, 2.6, 1, .6, 'e3b48c') + r(1, 2.6, 1, .6, 'e3b48c') + r(-1, 3.2, 1, 2, v['quan']) + r(0, 3.2, 1, 2, v['quan'])
    for q in du_lieu('ho_so_ve_them', {}).get(v['ma'], []): s += r(*q)   # mảng màu riêng của vai (áo khoác, dép...)
    return f'<svg viewBox="0 0 90 156" width="90" height="156" role="img" aria-label="Phác màu {e(v["ten"])}">{s}</svg>'


def the(v):
    ra = []
    ten = lambda s: re.sub(r'(?<=[:,] )(\d\d)(?=[ ,.]|$)|(?<=rồi )(\d\d)', lambda m: m[0] + ' (' + bang[m[0]] + ')', re.sub(r'(\d\d) [A-ZĐ][a-zà-ỹ ]+(?=[.,])|(\d\d) (cười hiền|giả vờ vô tội)', lambda m: m[1] or m[2], s)) if k == 'net_mat' else s
    for i, k in enumerate(KHOA, 1):
        o = v['o'][k]
        bc = ''
        if o['cau']:
            bc = '<details><summary>Câu ' + ', '.join(map(str, o['cau'])) + '</summary>' + ''.join(f'<p>{c}. {e(loi[c])}</p>' for c in o['cau']) + '</details>'
        ra.append(f'<div class="o" data-id="{v["ma"]}~{k}" data-bam="{o["bam"]}"><div class="dau"><b>{i}. {e(KHOA[k])}</b><span class="lo lo{"LSĐ".index(o["loai"])}">{LOAI[o["loai"]]}</span></div>{tich(v["ma"] + "~" + k, o["bam"])}<p class="nd">{e(ten(o["nd"]))}</p>' + (f'<p class="cy">{e(o["chuy"])}</p>' if o['chuy'] else '') + bc
                  + '<div class="nut"><button type="button" data-tt="ung" aria-pressed="false">Ưng</button><button type="button" data-tt="sua" aria-pressed="false">Cần sửa</button><span class="kq" role="status"></span></div><label class="ghi" hidden>Muốn sửa thế nào<textarea rows="2"></textarea></label></div>')
    return f'<section class="hs" id="hs-{v["ma"]}" data-vai="{v["ma"]}" hidden><div class="hsdau">{nguoi(v)}<div><h3>{e(v["ten"])}</h3><p class="dem"></p></div></div><div class="luoi">{"".join(ra)}</div></section>'


JS = r'''(function(){
var B=document.getElementById('hs-bang'),V=[].slice.call(B.querySelectorAll('.hs')),O=[].slice.call(B.querySelectorAll('.o')),col=null,du={},bt=B.querySelector('#hs-loc'),tb=document.getElementById('hs-tb'),cv=V[0].dataset.vai,hen={};
function noi(s){tb.textContent=s}
function tdk(o){return !hop(o)&&o.querySelector('.td')}
function hop(o){var d=du[o.dataset.id];return d&&d.bam===o.dataset.bam?d:null}
function ve(){var u=0,s=0,w=0;V.forEach(function(v){var a=0,b=0,c=0,os=[].slice.call(v.querySelectorAll('.o'));os.forEach(function(o){var d=hop(o),t=d?d.tt:'';o.dataset.tt=t;if(t==='ung')a++;if(t==='sua')b++;if(tdk(o))c++;
o.querySelectorAll('button').forEach(function(n){n.setAttribute('aria-pressed',n.dataset.tt===t)});var l=o.querySelector('.ghi');l.hidden=t!=='sua';var x=l.querySelector('textarea');if(document.activeElement!==x&&!hen[o.dataset.id])x.value=d&&d.ghi||'';
if(!d&&du[o.dataset.id])o.querySelector('.kq').textContent='Nội dung đã đổi, cần duyệt lại';
o.hidden=bt.checked&&t==='ung'});u+=a;s+=b;w+=c;v.querySelector('.dem').textContent='Ưng '+a+', cần sửa '+b+', tự duyệt '+c+', chưa duyệt '+(os.length-a-b-c);
var m=B.querySelector('[data-mo="'+v.dataset.vai+'"]');m.querySelector('small').textContent=(a+c)+'/'+os.length;m.setAttribute('aria-pressed',v.dataset.vai===cv);v.hidden=v.dataset.vai!==cv});
document.getElementById('hs-tong').textContent='Ưng '+u+' · Cần sửa '+s+' · Tự duyệt '+w+' · Chưa duyệt '+(O.length-u-s-w)+' · Tổng '+O.length+' ô'}
var hang={};function luu(o,tt,ghi){var id=o.dataset.id,k=o.querySelector('.kq'),r={tt:tt,ghi:ghi||'',bam:o.dataset.bam,luc:new Date().toISOString()};
if(!col){k.textContent='Chưa lưu được: trang chưa nối kho';return}
du[id]=r;ve();k.textContent='Đang lưu…';hang[id]=(hang[id]||Promise.resolve()).then(function(){return col.doc(id).set(r)}).then(function(){k.textContent='Đã lưu'},function(){k.textContent='Chưa lưu được, bấm lại'})}
O.forEach(function(o){var x=o.querySelector('textarea'),id=o.dataset.id;o.addEventListener('click',function(ev){var b=ev.target.closest('button');if(b){luu(o,b.dataset.tt,b.dataset.tt==='sua'?x.value:'');if(b.dataset.tt==='sua')x.focus()}});
function ghi(){clearTimeout(hen[id]);delete hen[id];var d=hop(o);if(d&&d.tt==='sua'&&d.ghi!==x.value)luu(o,'sua',x.value)}
x.addEventListener('input',function(){o.querySelector('.kq').textContent='Đang gõ…';clearTimeout(hen[id]);hen[id]=setTimeout(ghi,800)});x.addEventListener('blur',ghi)});
B.querySelectorAll('[data-mo]').forEach(function(b){b.addEventListener('click',function(){cv=b.dataset.mo;ve()})});bt.addEventListener('change',ve);ve();
noi('Đang nối kho lưu…');if(!window.claude||!claude.use){noi('Mở trang trên claude.ai mới lưu duyệt được.');return}
claude.use('db').then(function(db){if(!db){noi('Không nối được kho lưu. Hãy đăng nhập rồi mở lại trang.');return}
var q=db.collection('duyet_ho_so'),h=setTimeout(function(){noi('Kho lưu chưa trả lời. Phần duyệt cũ có thể chưa hiện đủ.')},10000);
q.limit(500).onSnapshot(function(s){if(!s.metadata.fromCache){clearTimeout(h);col=q;noi('Bấm xong mỗi ô là tự lưu. Duyệt hết thì nhắn “đọc duyệt”.')}s.docs.forEach(function(d){if(!hen[d.id])du[d.id]=d.data()});ve()},function(){clearTimeout(h);col=null;noi('Mất nối kho lưu. Mở lại trang rồi bấm tiếp.')})},function(){noi('Không nối được kho lưu.')});
})();'''
CSS = '''<style>
.hstop{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.hstop button,.o button{font:inherit;color:var(--chu);background:transparent;border:1px solid var(--ke);border-radius:5px;padding:8px 14px;cursor:pointer}
.hstop button[aria-pressed=true]{background:var(--cam);border-color:var(--cam);color:var(--toi)}.hstop small{font-variant-numeric:tabular-nums;margin-left:6px;opacity:.85}.hstop button:focus-visible,.o button:focus-visible,.o textarea:focus-visible,.o summary:focus-visible{outline:2px solid var(--chu);outline-offset:1px}
.hsdau{display:flex;gap:18px;align-items:end;margin:14px 0}.hsdau h3{font-size:1.25rem;margin:0}.hsdau svg{flex:none}
.luoi{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,380px),1fr));gap:14px}.o{border:1px solid var(--ke);border-radius:6px;padding:12px 14px}.o[data-tt=ung]{border-color:var(--xanh)}.o[data-tt=sua]{border-color:var(--cam)}.luoi .o[hidden],.hs[hidden]{display:none}
.dau{display:flex;justify-content:space-between;gap:10px;align-items:start}.lo{font-size:.8rem;white-space:nowrap;color:var(--mo)}.lo0{color:var(--xanh)}.lo2{color:var(--cam)}
.o p.nd{margin:6px 0}.o p.cy{margin:6px 0;color:var(--mo);font-size:.92rem}.o details{font-size:.92rem;color:var(--mo)}.o summary{cursor:pointer;padding:3px 0}.o details p{margin:3px 0}
.nut{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-top:8px}.nut .kq{font-size:.85rem;color:var(--mo)}.o button[data-tt=ung][aria-pressed=true]{background:var(--xanh);border-color:var(--xanh);color:#0c2016}.o button[data-tt=sua][aria-pressed=true]{background:var(--cam);border-color:var(--cam);color:var(--toi)}
.ghi{display:block;margin-top:8px;font-size:.88rem;color:var(--mo)}.ghi[hidden]{display:none}.ghi textarea{display:block;box-sizing:border-box;width:100%;font:inherit;font-size:1rem;color:var(--chu);background:#0d1318;border:1px solid var(--ke);border-radius:4px;padding:6px 8px}
.td{display:inline-block;margin-top:6px;padding:1px 9px;border:1px solid var(--xanh);border-radius:4px;color:var(--xanh);font-size:.88rem;font-weight:600}.o:not([data-tt=ung]):not([data-tt=sua]):has(.td){border-color:var(--xanh);border-style:dashed}.o[data-tt=ung] .td,.o[data-tt=sua] .td{display:none}#hs-tong{font-weight:600}.day{display:flex;gap:6px;overflow-x:auto}.day figure{margin:0;text-align:center;font-size:.82rem;color:var(--mo);flex:none}.loc{display:flex;gap:8px;align-items:center;padding:6px 0}
</style>'''
day = '<div class="day">' + ''.join(f'<figure>{nguoi(v)}<figcaption>{e(v["ten"].split(" (")[0])}</figcaption></figure>' for v in VAI) + '</div>'
ra = CSS + f'''<div id="hs-bang"><p>{len(VAI)} vai, mỗi vai {len(KHOA)} ô. <b>Lời nói rõ</b> ({dem["L"]} ô): chép ý từ lời. <b>Suy từ lời</b> ({dem["S"]} ô): có chữ trong lời làm bằng chứng. <b>Tôi đặt</b> ({dem["Đ"]} ô): lời không nói, bạn xem kỹ nhất. Ô pha nhiều loại thì mang nhãn yếu nhất, chữ mờ nói rõ phần nào tôi đặt. Chữ mờ là điều cần chú ý.</p>
{day}<p>Hình trên chỉ để xem màu và chiều cao, chưa phải thiết kế đồ.</p><p><b>TỰ DUYỆT 30/11 theo lời bạn</b>, mỗi ô có dấu ✓. Bạn bấm Ưng hoặc Cần sửa thì nút của bạn thay dấu đó.</p><p id="hs-tong"></p><p id="hs-tb" role="status"></p>
<div class="hstop">{"".join(f'<button type="button" data-mo="{v["ma"]}" aria-pressed="false">{e(v["ten"].split(" (")[0])}<small></small></button>' for v in VAI)}</div><label class="loc"><input type="checkbox" id="hs-loc">Ẩn ô đã ưng</label>
{"".join(the(v) for v in VAI)}</div><script>{JS}</script>'''
(O / 'the').mkdir(exist_ok=True)
(O / 'the/ho-so.html').write_text(ra, encoding='utf8', newline='\n')
