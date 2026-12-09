"""Ảnh minh hoạ kho bố cục 9:16 (I.1.2.t): mỗi mẫu một khung dọc, người Gà R6 dựng khối, máy đúng như dat_cho.
  python -I -X utf8 -B tools/phim/bo_cuc/ve_mau.py [--sinh]   -> tools/phim/bo_cuc/anh/luoi_mau.png (+ anh/<mã>.png)
  --sinh: tính lại so_do từng mẫu (bo_cuc.so_do) và ghi vào kho_bo_cuc.json.
Vai đầu (A, chủ thể chính) vẽ là Gà: đầu vàng, chỏm đỏ; vai khác đầu trơn màu da, áo khác màu. Viền đỏ = mẫu còn lỗi NẶNG."""
import json, math, pathlib, sys
_DAY = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(_DAY))
import bo_cuc as B
from PIL import Image, ImageDraw, ImageFont

W, H = 270, 480
AO = [(230, 120, 40), (60, 120, 200), (90, 170, 90), (170, 90, 170), (200, 180, 70)]
DA = (238, 200, 160); VANG = (250, 210, 40); DO = (220, 40, 40); QUAN = (60, 60, 80)


def _font(n):
    for f in ('C:/Windows/Fonts/arial.ttf', 'C:/Windows/Fonts/segoeui.ttf'):
        try: return ImageFont.truetype(f, n)
        except OSError: pass
    return ImageFont.load_default()


def _khoi(dau, mat):
    """các khối R6 (tâm, nửa cỡ (rộng, cao, sâu), màu theo vai) trong hệ thế giới: (tâm, trục phải, trục trước, nửa cỡ, phần)."""
    f = B._unit([mat[0], 0, mat[2]]); r = [-f[2], 0, f[0]]; y0 = dau[1] - B.H_DAU
    P = dict(dau=((0, dau[1], 0), (.6, .6, .6)), than=((0, y0 + 3, 0), (1, 1, .5)), tay_t=((-1.5, y0 + 3, 0), (.5, 1, .5)), tay_p=((1.5, y0 + 3, 0), (.5, 1, .5)),
             chan_t=((-.5, y0 + 1, 0), (.5, 1, .5)), chan_p=((.5, y0 + 1, 0), (.5, 1, .5)))
    ra = []
    for ten, ((lx, ly, lz), s) in P.items():
        c = [dau[0] + r[0] * lx + f[0] * lz, ly, dau[2] + r[2] * lx + f[2] * lz]; ra.append((ten, c, r, f, s))
    return ra


def _mat_khoi(c, r, f, s):
    u = [0, 1, 0]; M = []
    for ax, n in ((r, s[0]), (u, s[1]), (f, s[2])):
        for sg in (-1, 1):
            o = [c[i] + sg * ax[i] * n for i in range(3)]
            a, b = [(r, s[0]), (u, s[1]), (f, s[2])], None
            k = [(x, m) for x, m in a if x is not ax]
            (p, pn), (q, qn) = k
            M.append([[o[i] + e1 * p[i] * pn + e2 * q[i] * qn for i in range(3)] for e1, e2 in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    return M


def ve(mau):
    D = B.dat_cho(mau); may = D['may']; T = B.truc(may); c = T[0]
    im = Image.new('RGB', (W, H), (38, 52, 62)); d = ImageDraw.Draw(im)
    px = lambda q: (W / 2 * (1 + q[0]), H / 2 * (1 - q[1]))
    for gz in range(-40, 41, 2):   # lưới đất quanh người
        for a, b in (((gz, -40), (gz, 40)), ((-40, gz), (40, gz))):
            p = [D['nguoi'][0]['dau'][0] + a[0], 0, D['nguoi'][0]['dau'][2] + a[1]]; q = [D['nguoi'][0]['dau'][0] + b[0], 0, D['nguoi'][0]['dau'][2] + b[1]]
            pp, qq = B.chieu(may, p, T), B.chieu(may, q, T)
            if pp and qq: d.line([px(pp), px(qq)], fill=(52, 68, 78))
    mats = []
    for i, n in enumerate(D['nguoi']):
        for ten, cc, r, f, s in _khoi(n['dau'], n['mat']):
            mau_ = VANG if ten == 'dau' and i == 0 else DA if ten == 'dau' or ten.startswith('tay') else QUAN if ten.startswith('chan') else AO[i % len(AO)]
            for poly in _mat_khoi(cc, r, f, s):
                tam = [sum(p[k] for p in poly) / 4 for k in range(3)]; nrm = B._unit(B._sub(tam, cc))
                if B._dot(nrm, B._sub(c, tam)) <= 0: continue   # mặt khuất
                Q = [B.chieu(may, p, T) for p in poly]
                if any(q is None for q in Q): continue
                sang = .6 + .4 * max(0, B._dot(nrm, B._unit([.4, .8, .3])))
                mats.append((math.dist(c, tam), [px(q) for q in Q], tuple(int(v * sang) for v in mau_)))
        if i == 0:   # chỏm Gà
            dau = n['dau']; Q = [B.chieu(may, [dau[0] + dx, dau[1] + .6 + dy, dau[2]], T) for dx, dy in ((-.3, 0), (0, .45), (.3, 0))]
            if all(Q): mats.append((math.dist(c, dau) - .7, [px(q) for q in Q], DO))
        mf = B.chieu(may, [n['dau'][0] + n['mat'][0] * .65, n['dau'][1] + .1, n['dau'][2] + n['mat'][2] * .65], T)   # chấm mặt
        if mf and B._dot(n['mat'], B._sub(c, n['dau'])) > 0: mats.append((math.dist(c, n['dau']) - .7, [(px(mf)[0] - 3, px(mf)[1] - 3), (px(mf)[0] + 3, px(mf)[1] - 3), (px(mf)[0] + 3, px(mf)[1] + 3), (px(mf)[0] - 3, px(mf)[1] + 3)], (30, 30, 30)))
    for _, P, m in sorted(mats, key=lambda x: -x[0]): d.polygon(P, fill=m, outline=(20, 20, 20))
    for k in (1 / 3, 2 / 3): d.line([(0, H * k), (W, H * k)], fill=(90, 110, 120)); d.line([(W * k, 0), (W * k, H)], fill=(90, 110, 120))
    sd = B.so_do(mau); nang = [x for x in B.kiem_khung(may, D['nguoi'], mau['co'][0], mau.get('cu_ly'), cham='an_ui' in mau['tuong_tac']) if x['muc'] == 'NANG']
    d.rectangle([0, 0, W, 40], fill=(0, 0, 0)); f1, f2 = _font(15), _font(12)
    d.text((6, 3), f"{mau['ma']} {mau['ten']}", fill=(255, 230, 80), font=f1)
    cl = ', '.join(f'{v:g}' for v in sd['cu_ly_stud'].values()) or '-'
    d.text((6, 22), f"{'/'.join(mau['co'])} · FOV {mau['may']['fov']} · cự ly {cl} st", fill=(220, 220, 220), font=f2)
    if nang: d.rectangle([0, 0, W - 1, H - 1], outline=DO, width=4)
    return im


def main():
    kho = B.nap_kho()
    if '--sinh' in sys.argv:
        for m in kho['mau']: m['so_do'] = B.so_do(m)
        (_DAY / 'kho_bo_cuc.json').write_text(json.dumps(kho, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')
        print('đã ghi so_do cho', len(kho['mau']), 'mẫu')
    out = _DAY / 'anh'; out.mkdir(exist_ok=True); A = []
    for m in kho['mau']:
        im = ve(m); im.save(out / f"{m['ma']}.png"); A.append(im)
    cot = 8; hang = math.ceil(len(A) / cot); G = Image.new('RGB', (cot * W, hang * H), (20, 20, 20))
    for i, im in enumerate(A): G.paste(im, ((i % cot) * W, (i // cot) * H))
    G.save(out / 'luoi_mau.png'); G.resize((G.width // 2, G.height // 2)).save(out / 'luoi_mau_nho.png'); print(out / 'luoi_mau.png', G.size)


if __name__ == '__main__':
    main()
