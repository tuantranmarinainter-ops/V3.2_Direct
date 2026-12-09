"""Tiếng và VFX: am_vfx/nguon_sfx.txt + nguon_vfx.txt → soát + đối chứng → am_vfx/*.json, *.md, the/am-vfx.html.
Chạy: python -I -X utf8 -B am_vfx.py (mã 1 khi còn LỖI hoặc đối chứng không bắt). Chỉ ghi trong am_vfx/ và the/am-vfx.html."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent)); from tap import TAP, du_lieu, luat_tap, tep_loi, MA as _MA, GOC as _GOC   # code chung: dữ liệu ở thư mục tập TAP
import copy, hashlib, html, importlib.util, json, pathlib, re, sys
O = TAP; A = O / 'am_vfx'; e = html.escape
s_ = importlib.util.spec_from_file_location('sv', _GOC / 'tools/tap_phim/sinh_vfx.py'); sv = importlib.util.module_from_spec(s_); s_.loader.exec_module(sv)
CFG = du_lieu('am_vfx', {}); LT = luat_tap('am_vfx')   # bảng và luật riêng tập (tập mới không có thì bỏ qua)
FPS, TOC = CFG.get('fps', 30), CFG.get('toc', 4.9)
goc = (O / CFG.get('file_loi', str(tep_loi()))).read_text(encoding='utf8')   # nguồn truyện chung của mọi mô-đun
loi = {int(m[1]): m[2] for m in re.finditer(r'^(\d+)\|[^|]*\|[^|]*\|[^|]*\|(.*)$', goc, re.M)}
SUB, k = {}, 0
for c, s in loi.items():
    w = re.findall(r'\w+', s.replace('[LẬT] ', ''))
    t = [(x, k + i) for i, x in enumerate(w)]; k += len(w)
    SUB[c] = dict(cau=c, loi=s, t0=round(t[0][1] / TOC, 2), t1=round(k / TOC, 2), chu=[dict(chu=x, t0=round(i / TOC, 2), t1=round((i + 1) / TOC, 2), f0=round(i / TOC * FPS), f1=round((i + 1) / TOC * FPS)) for x, i in t])
assert (not CFG.get('so_cau') or len(SUB) == CFG['so_cau']) and (not CFG.get('tong_chu') or k == CFG['tong_chu'])
DAI = SUB[max(SUB)]['t1']
DB = {int(a): b for a, b in CFG.get('db', {}).items()}
TEN_BAC = {int(a): b for a, b in CFG.get('ten_bac', {}).items()}
DT = {}
v = ''
if (O / 'nguon/dong_tac.txt').exists():
  for d in (O / 'nguon/dong_tac.txt').read_text(encoding='utf8').splitlines():
    if d.startswith('@'): v = d[1:].strip()
    elif re.match(r'\d', d):
        c, ch, _ = d.split('|', 2); DT[v, int(c)] = [re.sub(r' ở ".*"', '', x) for x in ch.split('→')]


def tim(c, chu):
    a = [x['chu'].lower() for x in SUB[c]['chu']]; b = re.findall(r'\w+', chu.lower())
    for i in range(len(a) - len(b) + 1):
        if b and a[i:i + len(b)] == b: return i, i + len(b) - 1
    return None


def moc(c, x, cuoi, bd=0):
    S = SUB[c]
    if x == 'dau': return S['t0']
    if x == 'het': return S['t1']
    if re.match(r'\+[\d.]+$', x): return round(bd + float(x), 2)
    m = re.match(r'c(\d+):(dau|het)$', x)
    if m: return SUB[int(m[1])]['t0' if m[2] == 'dau' else 't1']
    i = tim(c, x)
    return None if i is None else S['chu'][i[1]]['t1'] if cuoi else S['chu'][i[0]]['t0']


def doc():
    for _f in ('nguon_sfx.txt', 'nguon_vfx.txt'):
        if not (A / _f).exists(): sys.exit(f'Thiếu file {A / _f} (khâu 2.4: viết theo khuôn quy_trinh_v42/skill/mau/mau_{_f})')
    Q, pu, V, X, NH, MA = [], {}, [], {}, {}, {}   # NH, MA: nhóm và mẫu dựng khai ngay trong nguon_vfx.txt (N|mã|mô tả, M|mã|tên|cách dựng), gộp với bảng riêng tập nếu có
    for d in (A / 'nguon_sfx.txt').read_text(encoding='utf8').splitlines():
        if not d.strip() or d[0] == '#': continue
        p = d.split('|'); assert len(p) == 11, d
        c = int(p[0]); t0 = moc(c, p[1], 0); t1 = moc(c, p[2], 1, t0 or 0); b = int(p[6][1]) if p[6][0] == 'B' else 0
        if b and b not in DB: sys.exit(f'am_vfx: dòng "{d[:30]}" dùng bậc B{b} mà tap_am_vfx.json chưa có bảng db')
        q = dict(id=f'S{len(Q) + 1:03}', cau=c, shot=f'c{c}', neo=p[1], den_chu=p[2], bat_dau=t0, ket_thuc=t1, loai=p[3], mo_ta=p[4], tu_khoa=p[5], am_luong=round(10 ** (DB[b] / 20), 3) if b else float(p[6]), gan_xa=p[7], vat=p[8], ai=p[9], vi_sao=p[10])
        if LT: LT.tieng_rieng(q, c, t0, t1, b)
        Q.append(q)
    for d in (A / 'nguon_vfx.txt').read_text(encoding='utf8').splitlines():
        p = d.split('|')
        if p[0] == 'PU': pu[int(p[1])] = p[2]
        elif p[0] == 'X': X[p[1]] = p[2]
        elif p[0] == 'N': NH[p[1]] = p[2]
        elif p[0] == 'M': MA[p[1]] = [p[2], p[3]]
        elif p[0] == 'V':
            assert len(p) == 17, d
            c = int(p[3]); S = SUB[c]['t0']; a = moc(c, p[4], 0); b = moc(c, p[5], 1, a)
            kh = [(moc(c, z.split('=')[0], 0), z.split('=')[1], z.split('=')[0]) for z in p[15].split(';')]
            V.append(dict(id=p[1], nhom=p[2], cau=c, tu=round(a - S, 2), den='het' if p[5] == 'het' else round(b - S, 2), loai=p[6], mau=p[7].split(','), nguon=p[8], huong=p[9], co=p[10], mau_sac=p[11], so=p[12], sinh=p[13], phan_ung=p[14], khoa=[[round(x - S, 2), l] for x, l, _ in kh], ghi=p[16], neo=[p[4]] + [z for _, _, z in kh]))
    L, KS = LT.vfx_rieng(Q, pu) if LT else ([], {})
    D = dict(nhom={**CFG.get('nhom_vfx', {}), **NH}, mau={**CFG.get('mau_vfx', {}), **MA}, vfx=L + V, khong_vfx=X)
    return Q, D, KS


def giao(q, c): return q['bat_dau'] < SUB[c]['t1'] - 1e-6 and q['ket_thuc'] > SUB[c]['t0'] + 1e-6


def soat(Q, D, KS):
    R = []; r = R.append
    for q in Q:
        n = f'{q["id"]} câu {q["cau"]}'
        for a in ('mo_ta', 'tu_khoa', 'gan_xa', 'vat', 'ai', 'vi_sao', 'loai'):
            if not q.get(a): r(f'{n}: thiếu ô {a}')
        if q['loai'] not in ('nhac', 'nen', 'sfx', 'foley', 'tho', 'lang', *CFG.get('loai_rieng', [])): r(f'{n}: loại lạ')
        if q['gan_xa'] not in ('gần', 'vừa', 'xa'): r(f'{n}: gần xa lạ')
        if not re.fullmatch(r'[a-z ]+', q['tu_khoa']): r(f'{n}: từ khoá không phải tiếng Anh thường')
        for x in (q['neo'], q['den_chu']):
            if not re.match(r'(dau|het|\+[\d.]+|c\d+:(dau|het))$', x) and not tim(q['cau'], x): r(f'{n}: chữ neo “{x}” không có trong câu')
        if q['bat_dau'] is None or q['ket_thuc'] is None: continue
        S = SUB[q['cau']]
        if not S['t0'] - 1e-6 <= q['bat_dau'] < q['ket_thuc'] or (q['loai'] not in ('nhac', 'nen') and q['ket_thuc'] > S['t1'] + 1e-6): r(f'{n}: giờ ngoài câu')
        if q['loai'] == 'lang' and q['am_luong']: r(f'{n}: lặng mà có độ to')
        if q['loai'] != 'lang' and not 0 < q['am_luong'] <= 1: r(f'{n}: độ to sai')
        if LT: R += LT.soat_q(q, n)
    if LT: R += LT.soat_chung(Q)
    N = sorted((q['bat_dau'], q['ket_thuc']) for q in Q if q['loai'] == 'nen'); x = 0
    for a, b in N:
        if abs(a - x) > .02: r(f'nền hở ở giây {x}')
        x = b
    if abs(x - DAI) > .02: r('nền không tới hết phim')
    for c in SUB:
        if not any(q['cau'] == c and q['loai'] not in ('nen', 'nhac') for q in Q): r(f'câu {c}: không có tiếng nào')
    try: lv, tr = sv.dung(D, SUB)
    except (TypeError, KeyError) as x: lv, tr = [f'sinh_vfx hỏng: {x}'], []
    R += lv
    co = {x.get('cau') for x in D['vfx']}; kv = {int(x) for x, t in D['khong_vfx'].items() if len(t) > 15}
    for c in SUB:
        if c not in co | kv: r(f'câu {c}: không có VFX và không có lý do')
        if c in co and str(c) in D['khong_vfx']: r(f'câu {c}: vừa có VFX vừa ghi không')
    for x in D['vfx']:
        n = x['id']
        for z in x['neo']:
            if z != 'dau' and not tim(x['cau'], z): r(f'{n}: chữ neo “{z}” không có trong câu')
        p = x.get('phan_ung') or ''
        if p[:2] != '0 ':
            for z in p.split(';'):
                m = re.fullmatch(r'([A-Z_]+):(\w+):([+-])(\d)', z)
                if not m or int(m[4]) not in ((4, 5, 6) if m[3] == '+' else (3, 4)): r(f'{n}: phản ứng “{z}” sai khuôn hoặc sai số khung')
                elif m[2] not in DT.get((m[1], x['cau']), []): r(f'{n}: {m[1]} câu {x["cau"]} không có động tác {m[2]}')
        elif len(p) < 12: r(f'{n}: không phản ứng mà thiếu lý do')
        if LT: R += LT.soat_vfx(x, Q, n)
        if n not in KS and isinstance(x['tu'], (int, float)):
            t = SUB[x['cau']]['t0'] + x['tu']
            if not any(q['cau'] == x['cau'] and q['loai'] not in ('nhac', 'nen', 'lang') and -.36 <= q['bat_dau'] - t <= .06 for q in Q): r(f'{n}: không có tiếng khớp giờ')
    return R, tr


if LT: LT.nap(globals())
Q, D, KS = doc(); R, TR = soat(Q, D, KS)
print('SFX', len(Q), 'VFX', len(D['vfx']), 'câu có VFX', len({x['cau'] for x in D['vfx']}), 'câu có lý do', len(D['khong_vfx']), 'LỖI', len(R))
for x in R: print('LỖI', x)


THU = LT.thu() if LT else []
sot = []
for t, mau, f in THU:
    a, b = copy.deepcopy(Q), copy.deepcopy(D); f(a, b); RR, _ = soat(a, b, KS)
    if not any(mau in x for x in RR): sot.append(t)
print('đối chứng', len(THU) - len(sot), '/', len(THU))
for x in sot: print('KHÔNG BẮT', x)
if R or sot: sys.exit(1)

TEN = {**{x['ma']: x.get('ten', x['ma']) for x in json.loads((O / 'nguon/ho_so.json').read_text(encoding='utf8'))}, **CFG.get('ten_vai', {})} if (O / 'nguon/ho_so.json').exists() else CFG.get('ten_vai', {})   # tên vai: ho_so.json, bảng riêng tập đè lên
def pu(p): return 'Không ai: ' + p[2:] if p[:2] == '0 ' else '; '.join('{} làm {} {} {} khung'.format(TEN[a], b, 'sau' if n[0] == '+' else 'trước', n[1:]) for a, b, n in (z.split(':') for z in p.split(';')))
def ghi(f, x): (A / f).write_text(x if isinstance(x, str) else json.dumps(x, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


UOC = f'ƯỚC {TOC:g}'.replace('.', ',') + ' tiếng/giây, chưa phải giọng thật, chưa tính chỗ nghỉ'
NGHI = [tuple(x) for x in CFG.get('nghi', [])]
XU = [{k2: z for k2, z in x.items() if k2 not in ('neo', 'bac', 'tieng')} for x in D['vfx']]
ghi('sub_uoc.json', dict(ghi=UOC, toc_do=TOC, fps=FPS, dai=DAI, cau=list(SUB.values())))
ghi('sfx.json', dict(trang_thai='de_xuat', gio=UOC, thang_loa=[dict(bac=b, dB=DB[b], am_luong=round(10 ** (DB[b] / 20), 3), ten=TEN_BAC[b]) for b in DB], cue=Q, khong_sfx=KS, de_nghi_nghi=[dict(sau_cau=a, giay=b, vi=c) for a, b, c in NGHI]))
ghi('vfx.json', dict(D, vfx=[dict(x, phan_ung=pu(x['phan_ung'])) for x in XU]))
tr = [dict(t, phan_ung=pu(t['phan_ung'])) for t in TR]
for t in tr:
    for kk in t['khoa']: kk['f_trong_cau'] = kk['f'] - round(SUB[t['cau']]['t0'] * FPS)
ghi('dope_sheet_vfx.json', dict(phim=O.name, fps=FPS, gio=UOC, gio_tam_theo_cau=True, tracks=tr, khong_vfx=D['khong_vfx'], theo_cau=[dict(shot=f'c{c}', cau=c, t0=S['t0'], t1=S['t1'], f0=round(S['t0'] * FPS), f1=round(S['t1'] * FPS), tracks=[t['track'] for t in tr if t['cau'] == c], khong_vfx=D['khong_vfx'].get(str(c))) for c, S in SUB.items()]))
M = ['# Bảng tiếng theo câu (giờ ' + UOC + ')', '', '| Câu | Giây | Loại | Tiếng | Độ to | Gần xa | Vật phát | Của ai | Vì sao |', '|--|--|--|--|--|--|--|--|--|']
M += [f'| {q["cau"]} | {q["bat_dau"]}–{q["ket_thuc"]} | {q["loai"]}{" bậc " + str(q["bac"]) if "bac" in q else ""} | {q["mo_ta"]} | {q["am_luong"]} | {q["gan_xa"]} | {q["vat"]} | {TEN.get(q["ai"], q["ai"])} | {q["vi_sao"]} |' for q in sorted(Q, key=lambda q: (q['cau'], q['bat_dau']))]
ghi('kich_ban_sfx.md', '\n'.join(M) + '\n')
M = ['# Kịch bản VFX (giờ ' + UOC + ')', '', '## Mẫu dựng'] + [f'- **{a}** {b[0]}: {b[1]}' for a, b in D['mau'].items()] + ['', '| Track | Câu | Giây (khung) | Loại · mẫu | Nguồn · hướng · cỡ · màu · số | Ai sinh | Ai phản ứng | Khoá |', '|--|--|--|--|--|--|--|--|']
M += [f'| {t["track"]} | {t["cau"]} | {t["tu"]}–{t["den"]} ({t["tu_f"]}–{t["den_f"]}) | {t["loai"]} · {"+".join(t["mau"])} | {t["nguon"]} · {t["huong"]} · {t["co"]} · {t["mau_sac"]} · {t["so_luong"]} | {t["sinh"]} | {t["phan_ung"]} | {"; ".join(str(x["f"]) + ": " + x["lenh"] for x in t["khoa"])} |' for t in sorted(tr, key=lambda t: (t['cau'], t['tu']))]
ghi('kich_ban_vfx.md', '\n'.join(M + ['', '## Cố ý không VFX'] + [f'- câu {a}: {b}' for a, b in D['khong_vfx'].items()]) + '\n')

# ---- thẻ
LOAI = dict(nhac='Nhạc', nen='Nền', sfx='Tiếng', foley='Tiếng chạm', tho='Tiếng người', loa='Loa', lang='IM')


def khoi(c):
    S = SUB[c]; qs = sorted((q for q in Q if q['cau'] == c), key=lambda q: q['bat_dau']); ph = [q for q in Q if q['cau'] != c and q['loai'] in ('nen', 'nhac') and giao(q, c)]; ts = [t for t in tr if t['cau'] == c]
    bam = hashlib.sha256(json.dumps([qs, ph, ts, D['khong_vfx'].get(str(c))], ensure_ascii=False).encode()).hexdigest()[:10]
    r = lambda q: f'<tr><td>{q["bat_dau"]:.2f}–{q["ket_thuc"]:.2f}</td><td><b class="l-{q["loai"]}">{LOAI[q["loai"]]}{" bậc " + str(q["bac"]) if "bac" in q else ""}</b></td><td>{e(q["mo_ta"])}</td><td>{q["am_luong"]:g}</td><td>{q["gan_xa"]}</td><td>{e(q["vat"])}</td><td>{e(TEN.get(q["ai"], q["ai"]))}</td><td>{e(q["vi_sao"])}</td></tr>'
    vh = ''.join(f'<li><b>{e(t["loai"])}</b>, khung {t["tu_f"]}–{t["den_f"]}. Phát từ {e(t["nguon"])}, {e(t["huong"])}, {e(t["co"])}, {e(t["so_luong"])}. Ai gây ra: {e(t["sinh"])}. Phản ứng: {e(t["phan_ung"])}.</li>' for t in ts)
    nut = ''.join(f'<button type="button" data-nghe="{q["bac"]},{q["nhip_phut"]},{len(q["nhip"])},{1 if q["ai"] == "ME" else 0}">▶ Nghe tim bậc {q["bac"]}</button>' for q in qs if q['loai'] == 'loa')
    return f'<section class="o av" id="av-{c}" data-id="c{c}" data-bam="{bam}"><div class="dau"><b>Câu {c}</b><span class="lo">{S["t0"]:.1f}–{S["t1"]:.1f} giây (ƯỚC)</span></div><p class="nd">{e(S["loi"])}</p>{nut}<div class="cuon"><table><thead><tr><th>Giây</th><th>Loại</th><th>Tiếng</th><th>To</th><th>Gần xa</th><th>Vật phát</th><th>Của ai</th><th>Vì sao</th></tr></thead><tbody>{"".join(map(r, qs))}</tbody></table></div>' + (f'<p class="cy">Đang chạy nền: {e("; ".join(q["mo_ta"] for q in ph))}.</p>' if ph else '') + (f'<ul>{vh}</ul>' if vh else f'<p class="cy">Không VFX: {e(D["khong_vfx"][str(c)])}</p>') + '<div class="nut"><button type="button" data-tt="ung" aria-pressed="false">Ưng</button><button type="button" data-tt="sua" aria-pressed="false">Cần sửa</button><span class="kq" role="status"></span></div><label class="ghi" hidden>Muốn sửa thế nào<textarea rows="2"></textarea></label></section>'


JS = r'''(function(){
var B=document.getElementById('av-bang'),O=[].slice.call(B.querySelectorAll('.av')),col=null,du={},hen={},hang={},tb=document.getElementById('av-tb'),loc=document.getElementById('av-loc'),ac=null,dang=null;
var DB={1:-20,2:-15,3:-10,4:-5,5:0};
function im(){if(dang){try{dang.gain.setTargetAtTime(0,ac.currentTime,.02)}catch(x){}dang=null}}
function ra(){if(!ac)ac=new (window.AudioContext||window.webkitAudioContext)();ac.resume();im();var g=ac.createGain();g.connect(ac.destination);dang=g;return g}
function dap(g,t,b,me,manh){var m=ac.createGain(),o=ac.createOscillator(),h=ac.createOscillator(),hg=ac.createGain(),f=me?62:88,v=Math.pow(10,DB[b]/20)*manh*.8;
o.type='sine';o.frequency.setValueAtTime(f*1.9,t);o.frequency.exponentialRampToValueAtTime(f,t+.07);h.type='triangle';h.frequency.setValueAtTime(f*4,t);h.frequency.exponentialRampToValueAtTime(f*2.2,t+.08);hg.gain.value=b>=4?.55:.35;
m.gain.setValueAtTime(.0001,t);m.gain.exponentialRampToValueAtTime(v,t+.012);m.gain.exponentialRampToValueAtTime(.0001,t+(me?.36:.22));
var ws=ac.createWaveShaper(),c=new Float32Array(257),k=b===5?3:1.2,i;for(i=0;i<257;i++)c[i]=Math.tanh(k*(i/128-1))/Math.tanh(k);ws.curve=c;
o.connect(m);h.connect(hg);hg.connect(m);m.connect(ws);ws.connect(g);var dl=ac.createDelay(.5),dg=ac.createGain();dl.delayTime.value=.17;dg.gain.value=b>=2?.22:.06;ws.connect(dl);dl.connect(dg);dg.connect(g);
o.start(t);h.start(t);o.stop(t+.5);h.stop(t+.5)}
function tim(g,t,b,bpm,n,me){for(var i=0;i<n;i++){var x=t+i*60/bpm;dap(g,x,b,me,1);dap(g,x+Math.min(.22,18/bpm),b,me,.6)}return t+n*60/bpm}
B.addEventListener('click',function(ev){var b=ev.target.closest('button');if(!b)return;
if(b.dataset.nghe){var p=b.dataset.nghe.split(',').map(Number);tim(ra(),ac.currentTime+.06,p[0],p[1],Math.max(3,p[2]),p[3])}
if(b.id==='av-thang'){var g=ra(),t=ac.currentTime+.06;[[1,96,0],[2,108,0],[3,132,0],[4,78,1],[5,88,1]].forEach(function(x){t=tim(g,t,x[0],x[1],3,x[2])+.5})}
if(b.id==='av-dung'&&ac)im()});
B.querySelectorAll('svg a').forEach(function(a){a.addEventListener('click',function(ev){ev.preventDefault();var x=document.getElementById('av-'+a.dataset.c);x.hidden=false;x.scrollIntoView({block:'start'})})});
function hop(o){var d=du[o.dataset.id];return d&&d.bam===o.dataset.bam?d:null}
function ve(){var u=0,s=0;O.forEach(function(o){var d=hop(o),t=d?d.tt:'';o.dataset.tt=t;if(t==='ung')u++;if(t==='sua')s++;o.querySelectorAll('[data-tt]').forEach(function(n){n.setAttribute('aria-pressed',n.dataset.tt===t)});
var l=o.querySelector('.ghi'),x=l.querySelector('textarea');l.hidden=t!=='sua';if(document.activeElement!==x&&!hen[o.dataset.id])x.value=d&&d.ghi||'';if(!d&&du[o.dataset.id])o.querySelector('.kq').textContent='Nội dung đã đổi, cần duyệt lại';o.hidden=loc.checked&&t==='ung'});
document.getElementById('av-tong').textContent='Ưng '+u+' · Cần sửa '+s+' · Chưa duyệt '+(O.length-u-s)+' · Tổng '+O.length+' câu'}
function luu(o,tt,ghi){var id=o.dataset.id,k=o.querySelector('.kq'),r={tt:tt,ghi:ghi||'',bam:o.dataset.bam,luc:new Date().toISOString()};if(!col){k.textContent='Chưa lưu được: trang chưa nối kho';return}
du[id]=r;ve();k.textContent='Đang lưu…';hang[id]=(hang[id]||Promise.resolve()).then(function(){return col.doc(id).set(r)}).then(function(){k.textContent='Đã lưu'},function(){k.textContent='Chưa lưu được, bấm lại'})}
O.forEach(function(o){var x=o.querySelector('textarea'),id=o.dataset.id;o.addEventListener('click',function(ev){var b=ev.target.closest('button[data-tt]');if(b){luu(o,b.dataset.tt,b.dataset.tt==='sua'?x.value:'');if(b.dataset.tt==='sua')x.focus()}});
function ghi(){clearTimeout(hen[id]);delete hen[id];var d=hop(o);if(d&&d.tt==='sua'&&d.ghi!==x.value)luu(o,'sua',x.value)}
x.addEventListener('input',function(){o.querySelector('.kq').textContent='Đang gõ…';clearTimeout(hen[id]);hen[id]=setTimeout(ghi,800)});x.addEventListener('blur',ghi)});
loc.addEventListener('change',ve);ve();function noi(s){tb.textContent=s}
noi('Đang nối kho lưu…');if(!window.claude||!claude.use){noi('Mở trang trên claude.ai mới lưu duyệt được.');return}
claude.use('db').then(function(db){if(!db){noi('Không nối được kho lưu. Hãy đăng nhập rồi mở lại trang.');return}
var q=db.collection('duyet_am_vfx'),h=setTimeout(function(){noi('Kho lưu chưa trả lời. Phần duyệt cũ có thể chưa hiện đủ.')},10000);
q.limit(500).onSnapshot(function(s){if(!s.metadata.fromCache){clearTimeout(h);col=q;noi('Bấm xong mỗi câu là tự lưu. Duyệt hết thì nhắn “đọc duyệt”.')}s.docs.forEach(function(d){if(!hen[d.id])du[d.id]=d.data()});ve()},function(){clearTimeout(h);col=null;noi('Mất nối kho lưu. Mở lại trang rồi bấm tiếp.')})},function(){noi('Không nối được kho lưu.')});
})();'''
JS = JS.replace('var DB={1:-20,2:-15,3:-10,4:-5,5:0};', 'var DB={' + ','.join(f'{a}:{b}' for a, b in DB.items()) + '};')   # thang dB do tập đặt
CSS = '''<style>.av{margin-bottom:16px;scroll-margin-top:8px}.av[hidden]{display:none}.av table{font-size:.92rem;min-width:780px}.av ul{max-width:none}.l-loa{color:var(--cam)}.l-lang{color:var(--xanh)}.l-nhac{color:#7fb2e0}.avnut{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0}.avnut button,.av button{font:inherit;color:var(--chu);background:transparent;border:1px solid var(--ke);border-radius:5px;padding:8px 14px;cursor:pointer}.avnut button:focus-visible,.av button:focus-visible{outline:2px solid var(--chu)}#av-tong{font-weight:600}.av svg{max-width:none}#av-bang .cuon svg{display:block;max-width:none}</style>'''
if LT: LT.nap(globals())
GIUA = LT.trang_giua() if LT else ''
ra = CSS + f'''<div id="av-bang"><p><b>CHỜ DUYỆT.</b> {len(Q)} tiếng và nhạc, {len(tr)} hiệu ứng cho {len(loi)} câu. Máy soát 0 LỖI, thử đối chứng {len(THU)}/{len(THU)}. Mọi giờ là giờ ước, chưa tính chỗ nghỉ giữa câu.</p>{GIUA}
<p id="av-tong"></p><p id="av-tb" role="status"></p><label class="loc"><input type="checkbox" id="av-loc">Ẩn câu đã ưng</label>{"".join(khoi(c) for c in SUB)}</div><script>{JS}</script>'''
(O / 'the/am-vfx.html').write_text(ra, encoding='utf8', newline='\n')
print('the/am-vfx.html', len(ra.encode()) // 1024, 'KB', 'dài', DAI)
