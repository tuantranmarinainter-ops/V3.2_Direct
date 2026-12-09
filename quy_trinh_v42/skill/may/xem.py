"""Đóng gói xem.html: một trang tự chứa, mở bằng file://, không gọi mạng. Mọi số lấy từ file đã sinh, trang chỉ PHÁT."""
import base64, json, pathlib
import doc as D, ban_ve as B
doc = lambda p: json.loads(pathlib.Path(p).read_text(encoding='utf8'))


def goi(P, phim, bam=''):
    phim = pathlib.Path(phim); T = P['T']; svg = B.ve_het(P, phim); K = doc(phim / 'dien_thu/khung.json'); L = doc(phim / 'b6/layout.json')['shots']; KX = doc(phim / 'b2/khoi_xam.json')['khoi']
    c_o = {c['n']: c for c in P['cau']}; gio = lambda n, neo: c_o[n]['tt'][(D.tim(c_o[n]['tk'], neo) or 0) if neo else 0]; an = {}
    for c in P['cau']:
        for v in c['vai']: an.setdefault(v['ma'], []).extend(v['hinh'])
    ng = {m: [None if not f else [round(x, 3 if i % 7 > 2 else 2) for i, x in enumerate(sum(f, []))] for f in F[::2]] for m, F in K['nguoi'].items()}
    dung_ = {x[2][0] for v in K['vai'].values() for x in v['mat']}; anh = {p.stem: 'data:image/webp;base64,' + base64.b64encode(p.read_bytes()).decode() for p in (phim / 'dien_thu/f').glob('*.webp') if p.stem in dung_}
    huy = {m: [[0, v['huy_hieu']]] for m, v in P['vai'].items() if v.get('huy_hieu') and v['huy_hieu'] != '—'}
    for n, m, x in T.get('huy_hieu_doi', []): huy[m].append([c_o[n]['t0'], x])
    d = dict(ten=T['ten'], vat=T['vat'], giay=T['giay'], so_tu=P['so_tu'], insight=T['insight'], ba_dong=T['ba_dong'], luat=T['luat'], co_che=T['co_che'], phuong_an=T['phuong_an'], gai=T['gai'], nhip=T['nhip'], vai=list(P['vai'].values()),
             cau=[dict(n=c['n'], nhip=c['nhip'], cx=c['cx'], loi=c['loi'], so_tu=len(c['tk']), t0=c['t0'], t1=c['t1'], noi=c['noi'], gio=c.get('gio', ''), cum=c['cum']) for c in P['cau']], phan_canh=doc(phim / 'b1/phan_canh.json'), thu_vai=doc(phim / 'b5/thu_vai_chon.json'), dope=doc(phim / 'b6/dope_chi_tiet.json'), bam=bam, shot=L, noi_vat=P['noi_vat'], khoi=KX, canh={k: dict(ten=v['ten'], hop=v['hop'], khoi_mu=v.get('khoi_mu', False)) for k, v in P['CA'].items()},
             svg=svg, cong=doc(phim / 'dien_thu/cong_loc.json'), fps=15, nguoi=ng, than={m: [x['s'] for x in v['than']] for m, v in K['vai'].items()}, mat={m: [[a, b] for a, _, b in v['mat']] for m, v in K['vai'].items()}, anh=anh, an=an, chu={k: [[gio(n, neo), x] for n, neo, x in l] for k, l in T.get('chu_tren_vat', {}).items()}, huy=huy)
    d['giong'] = {p.stem[1:].lstrip('0'): base64.b64encode(p.read_bytes()).decode() for p in sorted((phim / 'giong').glob('c*.mp3'))}
    h = (pathlib.Path(__file__).resolve().parents[1] / 'mau/xem_mau.html').read_text(encoding='utf8').replace('__TEN__', T['ten']).replace('/*DATA*/null', json.dumps(d, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/'))
    (phim / 'xem.html').write_text(h, encoding='utf8', newline='\n'); return len(h)
