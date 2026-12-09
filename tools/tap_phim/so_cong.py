"""Sổ cổng băm đầu vào (E8): cổng xanh chỉ đúng với đúng bộ file lúc nó chạy; file đổi thì xanh cũ hết hiệu lực.

Điều phối tự ghi `logs/so_cong.json` mỗi khi cổng của khâu xanh, và đánh dấu khâu từng xanh khi cổng chạy lại đỏ.
Lệnh:  python -I -X utf8 tools/tap_phim/so_cong.py --phim <tập>      thoát 1 nếu có khâu xanh mà đầu vào đã đổi
Mỗi khâu chỉ khai file nó dựa vào, không băm cả tập (băm rộng gây đỏ lan).
"""
import argparse, hashlib, json, pathlib, sys
GOC = pathlib.Path(__file__).resolve().parents[2]
VAO = {
    'K4': ['b1/sub.json', 'b1/bang_duyet_thoai.json'],
    'K6': ['b2/khoi_xam*.json', 'b3/map_tho.luau', 'b3/phong_cach.md'],
    'K7': ['b2/khoi_xam*.json', 'b4/anh_sang.luau'],
    'K8': ['b1/phan_canh.json', 'b1/sub.json', 'b5/thu_vai.md'],
    'K9': ['b1/phan_canh.json', 'b1/sub.json', 'b6/dope_sheet.json', 'b6/am_thanh*.json'],
    'K10': ['b6/layout.json', 'b6/cat_shot.json', 'b6/dope_sheet.json'],
    'K12': ['b6/layout.json', 'b6/ShotList.luau', 'b7/*.luau'],
    'K13': ['b6/layout.json', 'b6/cat_shot.json', 'b7/chot_shot.json'],
    'K15': ['b7/chot_shot.json', 'b7/anh_sang_shot.json'],
}


def bam(P, khau):
    r = {}
    for m in VAO.get(khau, []):
        for f in sorted(P.glob(m)):
            if f.is_file() and '.truoc_' not in f.name: r[f.relative_to(P).as_posix()] = hashlib.sha256(f.read_bytes()).hexdigest()[:16]
    return r


def doc(P):
    f = P / 'logs/so_cong.json'
    try: d = json.loads(f.read_text(encoding='utf8')) if f.exists() else {}
    except ValueError: d = {k: {'(sổ cổng hỏng)': ''} for k in VAO}   # sổ hỏng thì mọi cổng phải chạy lại, không coi là chưa từng xanh
    return d


def ghi(P, khau, xanh, truoc):
    """`truoc` = bam() lấy TRƯỚC khi cổng chạy: file đổi giữa chừng thì không được tính là xanh."""
    if khau not in VAO or not P.is_dir(): return
    d = doc(P)
    if xanh and bam(P, khau) == truoc: d[khau] = truoc
    elif khau in d: d[khau] = {'(cổng chạy lại đỏ)': ''}   # từng xanh rồi đỏ: giữ dấu tới khi xanh lại, không im lặng quên
    (P / 'logs').mkdir(exist_ok=True)
    (P / 'logs/so_cong.json').write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding='utf8', newline='\n')


def het_han(P):
    """{khâu: [file đổi]} cho các khâu từng xanh mà đầu vào nay khác."""
    r = {}
    for k, cu in doc(P).items():
        nay = bam(P, k); doi = sorted(x for x in {*cu, *nay} if x not in nay or x not in cu or cu[x] != nay[x])
        if doi: r[k] = doi
    return r


def main():
    a = argparse.ArgumentParser(); a.add_argument('--phim', required=True); a = a.parse_args()
    P = pathlib.Path(a.phim); P = P if P.is_absolute() else GOC / P
    h = het_han(P)
    for k, v in h.items(): print('LỖI cổng %s từng xanh nhưng đầu vào đã đổi: %s' % (k, ', '.join(v[:6])))
    if not h: print('ĐẠT: mọi cổng xanh đúng với file hiện tại')
    return 1 if h else 0


if __name__ == '__main__': sys.exit(main())
