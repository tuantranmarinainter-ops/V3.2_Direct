"""Sinh khuon_m2/ban41/index.html = ban40 + bảng 2 (Task 22, giai đoạn G): thay thẻ Sơ đồ khối + Sơ đồ kỹ thuật bằng bản bảng 2,
thêm 5 thẻ mới (am-tam, chia-shot, animatic, duyet-nhip, quay) ở dạng khung "Chưa làm", thay thanh nav (5 dải, mã khâu bảng 2) và THU.
Nội dung các thẻ khác giữ y ban40. Nguồn bảng 2 = trang tập rỗng so_do 2 sinh bằng trang_m2.py rong.
python -I -X utf8 -B tools/phim/khuon_m2/sinh_ban41.py"""
import pathlib, re, subprocess, sys, tempfile, json
M = pathlib.Path(__file__).resolve().parent; P = M.parent
RD = lambda p: open(p, encoding='utf8', newline='').read()


def art(h, i):
    s = h.find(f'<article id="the-{i}"')
    return (s, h.find('</article>', s) + len('</article>')) if s >= 0 else (-1, -1)


def main():
    t = pathlib.Path(tempfile.mkdtemp(prefix='tap2_')); (t / 'tap.json').write_text('{"so_do":2}', encoding='utf8')
    subprocess.run([sys.executable, '-I', '-X', 'utf8', '-B', str(P / 'trang_m2.py'), '--tap', str(t), 'rong'], check=True, capture_output=True)
    a = RD(M / 'ban40/index.html'); b = RD(t / 'ket_qua.html')
    for i in ('so-do', 'so-do-kt'):   # thay thẻ
        s, e = art(a, i); s2, e2 = art(b, i); a = a[:s] + b[s2:e2] + a[e:]
    cho = {'am-tam': 'cam-xuc', 'chia-shot': 'am-tam', 'animatic': 'storyboard', 'duyet-nhip': 'animatic', 'quay': 'phat-thu'}
    for i, sau in cho.items():   # thêm 5 thẻ khung
        s2, e2 = art(b, i); _, e = art(a, sau); a = a[:e] + b[s2:e2] + a[e:]
    # nav: lấy nav bảng 2, giữ chấm trạng thái <i class> của thẻ đã có ở ban40
    na = re.search(r'<nav aria-label="Các thẻ">.*?</nav>', a, re.S); nb = re.search(r'<nav aria-label="Các thẻ">.*?</nav>', b, re.S)
    cu = dict(re.findall(r'<a href="#([a-z-]+)"[^>]*><i class="(\w+)"', na.group(0)))
    nav = re.sub(r'(<a href="#([a-z-]+)"[^>]*><i class=")(\w+)"', lambda m: m.group(1) + (cu.get(m.group(2)) or m.group(3)) + '"', nb.group(0))
    a = a[:na.start()] + nav + a[na.end():]
    # THU (thứ tự thẻ + tên + nhóm) theo bảng 2
    ta = re.search(r',THU=\[.*?\]\];', a, re.S); tb = re.search(r',THU=\[.*?\]\];', b, re.S)
    a = a[:ta.start()] + tb.group(0) + a[ta.end():]
    # CSS cho mã khâu ở nav
    css = '<style>.so-khau{margin-right:.4em;font-variant-numeric:tabular-nums}nav a.con{margin-left:14px;padding-left:10px;border-left:2px solid var(--mo);border-radius:0 5px 5px 0;font-size:.92em}nav a.con .so-khau{color:var(--mo)}nav a.con[aria-current] .so-khau{color:var(--toi)}</style>'
    a = a.replace('</style>\n</head>', '</style>' + css + '\n</head>', 1) if '</style>\n</head>' in a else a.replace('<article id="the-tong"', css + '<article id="the-tong"', 1)
    (M / 'ban41').mkdir(exist_ok=True); open(M / 'ban41/index.html', 'w', encoding='utf8', newline='').write(a)
    print(M / 'ban41/index.html', len(a))


main()
