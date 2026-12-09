"""Chụp khung 3D bằng three.js (trình duyệt không giao diện) với người Gà R6 (tools/phim/nguoi_3d.js), dùng cho storyboard (4.4) và lưới
kiểm ảnh (5.1): người, mặt, áo/quần, đạo cụ giống hệt thẻ Thử vai / Phát thử (cùng dữ liệu thu_vai.nuong, cùng NGUOI_3D, DAO_CU_3D).
  import chup_3d as C3; anh = C3.chup([dict(c=<câu>, noi=<nơi, cho câu không vai>, t=<giây giờ thử vai>, x, y, z, tx, ty, tz, fov), ...], w=225, h=400)  -> [PIL RGB]
Máy: vị trí (x, y, z), điểm nhìn (tx, ty, tz) toạ độ thế giới (layout.json), fov dọc (độ), trục lên +y: đúng quy ước ve3d.Cam của kiem_anh.do_shot; chup tự trừ gốc bối cảnh (goc_x).
Cần Edge hoặc Chrome (playwright) và three.js r128 (lấy cache logs/chup_phat_thu/_cache, thiếu thì tải một lần)."""
import pathlib as _pl, sys as _sy; _sy.path.insert(0, str(_pl.Path(__file__).resolve().parent))
import os
for _v in ('OPENBLAS_NUM_THREADS', 'OMP_NUM_THREADS', 'MKL_NUM_THREADS'): os.environ.setdefault(_v, '1')   # HD-006: tiến trình con nướng song song mỗi cái 1 luồng BLAS
import base64, io, json
from tap import TAP, MA, GOC

NEN = 0x26343e   # = kiem_anh.NEN_ANH (38, 52, 62): nền ảnh storyboard như trước
CDN = 'https://cdnjs.cloudflare.com/ajax/libs/three.js/r128/three.min.js'
JS = r'''(function(){
var D=__DL__,VL=__VL__,MAT=__MAT__,R,K,C={},q0,q1;
function mau(h){return new THREE.MeshLambertMaterial({color:parseInt(h,16)})}
function dung(c){var S=new THREE.Scene();S.background=new THREE.Color(__NEN__);S.add(new THREE.HemisphereLight(0xffffff,0x55606a,.75));var den=new THREE.DirectionalLight(0xfff3dd,.85);den.position.set(8,18,14);S.add(den);
c.hop.forEach(function(b){var m=new THREE.Mesh(new THREE.BoxGeometry(Math.max(b[1]-b[0],.02),Math.max(b[3]-b[2],.02),Math.max(b[5]-b[4],.02)),mau(b[6]));m.position.set((b[0]+b[1])/2,(b[2]+b[3])/2,(b[4]+b[5])/2);S.add(m)});
c.tinh.forEach(function(m){var G;if(m.ma==='_gia'){G=new THREE.Group();var a=new THREE.Mesh(new THREE.CylinderGeometry(.05,.05,m.cao,10),mau('e0a030'));a.position.y=m.cao/2;G.add(a)}else G=K.dung(m.ma,m.tt||undefined,m.o||undefined);G.position.set(m.p[0],m.p[1],m.p[2]);if(m.rz)G.rotation.z=m.rz;if(m.ry)G.rotation.y=m.ry;S.add(G)});
var n0=S.children.length;c.P=c.vai.map(function(v){return NGUOI_3D(THREE,S,v,MAT)});c.N=S.children.slice(n0);c.Q=c.dong.map(function(d){var G=K.dung(d.ma,d.tt||undefined,d.o||undefined);S.add(G);return G});c.S=S}
function khung(c,t){var n=Math.max(1,c.vai.length?c.vai[0].f.length:0,c.dong.length?c.dong[0].f.length:0),u=Math.max(0,Math.min(n-1.0001,(t-c.t0)*c.fps)),i=Math.floor(u),a=u-i;
c.vai.forEach(function(v,k){var f=v.f[Math.min(i,v.f.length-1)],g=v.f[i+1]||f;doi_mat(c.P[k],v.mat[Math.min(i,v.mat.length-1)]);c.P[k].forEach(function(G,j){var o=j*7;G.position.set(f[o]+(g[o]-f[o])*a,f[o+1]+(g[o+1]-f[o+1])*a,f[o+2]+(g[o+2]-f[o+2])*a);q0.set(f[o+3],f[o+4],f[o+5],f[o+6]);q1.set(g[o+3],g[o+4],g[o+5],g[o+6]);G.quaternion.copy(q0).slerp(q1,a)})});
c.dong.forEach(function(d,k){var f=d.f[i],g=d.f[i+1],G=c.Q[k];if(!f){G.visible=false;return}if(!g)g=f;G.visible=true;G.position.set(f[0]+(g[0]-f[0])*a,f[1]+(g[1]-f[1])*a,f[2]+(g[2]-f[2])*a);q0.set(f[3],f[4],f[5],f[6]);q1.set(g[3],g[4],g[5],g[6]);G.quaternion.copy(q0).slerp(q1,a);G.scale.setScalar(f[7])})}
R=new THREE.WebGLRenderer({antialias:true,preserveDrawingBuffer:true});R.outputEncoding=THREE.LinearEncoding;K=DAO_CU_3D(THREE,VL);q0=new THREE.Quaternion();q1=new THREE.Quaternion();
D.forEach(function(c){C[c.n]=c});nap_truoc(THREE,MAT);
window.chup=async function(L,W,H){R.setSize(W,H,false);var ra=[];await cho_mat();
 for(var j=0;j<L.length;j++){var x=L[j],c=C[x.c];if(!c.S)dung(c);khung(c,Math.max(c.t0,Math.min(c.t1-1e-3,x.t)));c.S.children.forEach(function(o){if(!o.isLight&&c.N.indexOf(o)<0)o.visible=!x.an});c.P.forEach(function(P,k){P.forEach(function(G){G.visible=!x.chi||c.vai[k].ma===x.chi})});await cho_mat();
  var cam=new THREE.PerspectiveCamera(x.fov,W/H,.05,600);cam.position.set(x.x,x.y,x.z);cam.lookAt(x.tx,x.ty,x.tz);R.render(c.S,cam);ra.push(R.domElement.toDataURL('image/png'))}
 return ra};
document.title='san';})();'''


def _dao_cu():
    """bộ dựng đạo cụ 3D: của tập, hoặc code chung; thiếu hết thì proxy.nguon (khối xám, D4 trước khoá nhịp)."""
    import proxy as PX
    f = next((d / 'dao_cu_3d.js' for d in (TAP, TAP / 'nguon', MA) if (d / 'dao_cu_3d.js').exists()), None) or PX.nguon(TAP, 'dao_cu_3d')
    return f.read_text(encoding='utf8')


def _vat_lieu():
    """vật liệu đạo cụ: VL_MAC_DINH + dao_cu/vat_lieu.json của tập; chưa có đạo cụ (trước khoá nhịp) thì proxy rỗng = chỉ VL_MAC_DINH."""
    import proxy as PX
    from vat_lieu_mac_dinh import VL_MAC_DINH
    return {**VL_MAC_DINH, **{k: {a: b for a, b in v.items() if a != 'ta'} for k, v in json.loads(PX.nguon(TAP, 'vat_lieu').read_text(encoding='utf8')).items()}}


def _canh(c, noi=None):
    import thu_vai as TV
    return TV.canh_cua(c) if TV.vais(c) else (TV.CANH[noi] if noi in TV.CANH else next(iter(TV.CANH.values())))


def goc_x(c, noi=None):
    """gốc x của bối cảnh câu c: thu_vai.nuong / boi_canh dời cảnh về gốc này (trừ goc[0]), máy layout ở toạ độ thế giới nên chup trừ theo."""
    return float(_canh(c, noi)['goc'][0])


def nuong(c, noi=None):
    """dữ liệu câu c như thẻ Thử vai (thu_vai.nuong); câu không vai thì chỉ bối cảnh + đạo cụ ở nơi noi (như phat_thu.nuong_cau)."""
    import thu_vai as TV
    if TV.vais(c): return TV.nuong(c)
    ra = dict(n=c, loi=TV.LOI[c], t0=0.0, t1=0.1, fps=TV.FPS, chu=[], hop=[], tinh=[], vai=[], dong=[])
    TV.boi_canh(c, ra, _canh(c, noi))
    return ra


def _nuong_viec(x):
    c, noi, tv = x
    if tv:
        import thu_vai as TV
        return c, TV.nuong(c, True)
    return c, nuong(c, noi)


def _khoi_tao(tap):
    os.environ['PHIM_TAP'] = tap; _sy.path.insert(0, tap)
    import thu_vai   # nạp trước (mỗi tiến trình con một lần); trạng thái thu_vai chỉ là nạp từ nguồn tập (chưa ap_dope)


def nuong_nhieu(cau, tien_trinh=None, thu_vai=False):
    """{câu: dữ liệu nuong} cho cau = {câu: nơi}. HD-009: các câu độc lập nên nướng song song (Pool <= 8; 54 câu 19 s -> ~5 s).
    Tuần tự khi ≤ 3 câu, khi tien_trinh = 1, hoặc khi thu_vai đã ap_dope trong tiến trình này (tiến trình con không có trạng thái dope -> sẽ khác).
    Lưu ý: bộ nhớ dáng thu_vai khoá theo round(t, 3) nên nướng song song và tuần tự có thể lệch <= 0,001 ở vài ô (đã đo F1: 3/54 câu, ≤ 1 ô); chỉ ảnh, không ảnh hưởng số đo luat_sb."""
    import thu_vai as TV
    ds = sorted(cau); nh = (lambda c: TV.nuong(c, True)) if thu_vai else (lambda c: nuong(c, cau[c]))   # thu_vai=True: như thu_vai.main (máy thử vai, có thẻ máy nhãn)
    try: n = int(os.environ.get('PHIM_TIEN_TRINH', 8)) if tien_trinh is None else tien_trinh
    except ValueError: n = 8
    n = max(1, min(8, n, os.cpu_count() or 1)); dope = bool(TV._GHIM or TV._CAT or TV._DI or TV._GIAN)
    if n <= 1 or len(ds) <= 3 or dope: return {c: nh(c) for c in ds}
    import multiprocessing as mp
    with mp.Pool(min(n, len(ds)), initializer=_khoi_tao, initargs=(str(TAP),)) as p: return dict(p.imap_unordered(_nuong_viec, [(c, cau[c], thu_vai) for c in ds], chunksize=1))


def trang(cau, du_lieu=None):
    """HTML tự chứa cho các câu cần chụp: cau = {câu: nơi} (dữ liệu nuong, ảnh mặt/atlas/nền Gà thu_vai.bang_mat). du_lieu = {câu: nuong} đã nướng sẵn (nuong_nhieu) thì không nướng lại."""
    import thu_vai as TV
    DL = [du_lieu[c] if du_lieu and c in du_lieu else nuong(c, cau[c]) for c in sorted(cau)]
    VL = _vat_lieu()
    j = lambda x: json.dumps(x, ensure_ascii=False, separators=(',', ':'))
    js = JS.replace('__DL__', j(DL)).replace('__VL__', j(VL)).replace('__MAT__', j(TV.bang_mat(DL))).replace('__NEN__', hex(NEN))
    sc = lambda s: '<script>' + s.replace('</script', r'<\/script') + '</script>'
    return f'<!doctype html><meta charset="utf-8"><body style="margin:0"><script src="{CDN}"></script>' + sc(_dao_cu()) + sc(TV.js_nguoi()) + sc(js) + '</body>'


def chup(muc, w=225, h=400, lo=24, du_lieu=None):
    """muc = [dict(c, t, x, y, z, tx, ty, tz, fov)] -> [PIL.Image RGB w×h] cùng thứ tự. du_lieu = {câu: nuong} đã nướng sẵn (nuong_nhieu) thì dùng luôn, không nướng lại; không có thì nướng song song."""
    if not muc: return []
    from PIL import Image
    from playwright.sync_api import sync_playwright
    th = GOC / 'logs/chup_phat_thu/_cache/three_r128.min.js'
    cau = {m['c']: m.get('noi') for m in muc}; html = trang(cau, du_lieu or nuong_nhieu(cau)); ra = []; loi = []
    with sync_playwright() as pw:
        try: br = pw.chromium.launch(channel='msedge', args=['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'])
        except Exception: br = pw.chromium.launch(channel='chrome', args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader'])
        pg = br.new_page(); pg.on('pageerror', lambda e: loi.append(str(e)[:300]))
        def r3(r):
            if not th.exists(): th.parent.mkdir(parents=True, exist_ok=True); th.write_bytes(r.fetch().body())
            r.fulfill(status=200, content_type='application/javascript', body=th.read_bytes())
        pg.route('**/three.min.js', r3)
        pg.set_content(html, wait_until='load', timeout=180000)
        try: pg.wait_for_function("document.title==='san'", timeout=60000)
        except Exception: br.close(); raise RuntimeError('trang chụp 3D không chạy: ' + '; '.join(loi[:3]))
        L = [dict(c=m['c'], t=float(m['t']), an=bool(m.get('an_canh')), chi=m.get('chi_vai') or '', **{k: float(m[k]) for k in ('x', 'y', 'z', 'tx', 'ty', 'tz', 'fov')}) for m in muc]   # an_canh: chỉ vẽ người; chi_vai: chỉ vẽ vai đó (kiểm vai, không bị che)
        for x, m in zip(L, muc): g = goc_x(m['c'], m.get('noi')); x['x'] -= g; x['tx'] -= g   # máy thế giới -> toạ độ cảnh của nuong
        for i in range(0, len(L), lo):
            for u in pg.evaluate('([L,W,H])=>chup(L,W,H)', [L[i:i + lo], w, h]):
                ra.append(Image.open(io.BytesIO(base64.b64decode(u.split(',', 1)[1]))).convert('RGB'))
        br.close()
    if loi: raise RuntimeError('lỗi trang chụp 3D: ' + '; '.join(loi[:3]))
    return ra
