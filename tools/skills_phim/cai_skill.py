"""Cài / kiểm skill phim: nguồn tools/skills_phim/<skill>/ ↔ bản cài .claude/skills/<skill>/ (agents/ ↔ .claude/agents/).

Dùng:  python -I -X utf8 -B tools/skills_phim/cai_skill.py --kiem [skill ...]     so nguồn với bản cài (mặc định: mọi skill), in phiên bản
       python -I -X utf8 -B tools/skills_phim/cai_skill.py --cai <skill> [...]    chép nguồn → bản cài (phải nêu tên; mỗi skill một phiên giữ, KC-043)
       python -I -X utf8 -B tools/skills_phim/cai_skill.py --khoi <skill> [...]   test khói: đường dẫn trong SKILL.md có thật + lệnh mẫu
                                                                                  chạy trên BẢN CHÉP tạm của tập mẫu (không ghi vào tập thật)
Phiên bản: dòng `Phiên bản: X.Y (ngày)` trong SKILL.md. Thoát 0 sạch · 1 lệch hoặc khói trượt.
"""
import argparse, filecmp, pathlib, re, shutil, subprocess, sys, tempfile

GOC = pathlib.Path(__file__).resolve().parents[2]
NGUON = GOC / 'tools/skills_phim'
CAI = GOC / '.claude'
PY = [sys.executable, '-I', '-X', 'utf8', '-B']
# Test khói theo skill: tập mẫu (chỉ đọc, chép sang thư mục tạm) + lệnh chạy với {tap}; test pytest liên quan
KHOI = {
    'phim-kich-ban-tu-sinh': {'tap': 'tap_bong_bay_loi_hua', 'lenh': [['tools/phim/soat_loi.py', '--tap', '{tap}'], ['tools/phim/ho_so.py', '--tap', '{tap}'],
                                                                     ['tools/tap_phim/duyet_3.py', '--tap', '{tap}', '--kiem']],
                              'test': ['tools/tap_phim/test_sub_dich.py']},
    'phim-kich-ban-co-san': {'tap': 'tap_bong_bay_loi_hua', 'lenh': [['tools/phim/soat_loi.py', '--tap', '{tap}', '--chi-bao'], ['tools/tap_phim/duyet_3.py', '--tap', '{tap}', '--kiem']],
                             'test': ['tools/tap_phim/test_sub_dich.py']},
}
CHEP_TAP = ['b0', 'b1', 'nguon', 'tap/nguon']


def ds_skill():
    return sorted(p.name for p in NGUON.iterdir() if p.is_dir() and ((p / 'SKILL.md').is_file() or p.name == 'agents'))


def dich(ten):
    return CAI / 'agents' if ten == 'agents' else CAI / 'skills' / ten


def tep(goc):
    return sorted(p.relative_to(goc) for p in goc.rglob('*') if p.is_file() and '__pycache__' not in p.parts)


def phien_ban(f):
    m = re.search(r'^Phiên bản:\s*([^·\n]+)', f.read_text(encoding='utf8'), re.M) if f.is_file() else None
    return m.group(1).strip() if m else 'chưa ghi'


def kiem(ten):
    n, d = NGUON / ten, dich(ten); lech = []
    for r in tep(n):
        if not (d / r).is_file(): lech.append('thiếu ' + str(r))
        elif not filecmp.cmp(n / r, d / r, shallow=False): lech.append('khác ' + str(r))
    return lech


def cai(ten):
    n, d = NGUON / ten, dich(ten)
    for r in tep(n):
        (d / r).parent.mkdir(parents=True, exist_ok=True); shutil.copyfile(n / r, d / r)


def duong_trong(skill_md):
    s = skill_md.read_text(encoding='utf8')
    ds = set(re.findall(r'`((?:tools|quy_trinh_[a-z0-9_]+|logs)/[^`\s<>*]+?\.(?:py|md|json|txt))`', s))
    return sorted(x for x in ds if '{' not in x)


def khoi(ten):
    r = []
    md = NGUON / ten / 'SKILL.md'
    for x in duong_trong(md):
        if not (GOC / x).exists(): r.append('đường dẫn trong SKILL.md không có: ' + x)
    k = KHOI.get(ten)
    if not k: return r, 'chỉ soát đường dẫn (chưa khai lệnh khói)'
    with tempfile.TemporaryDirectory() as t:
        T = pathlib.Path(t) / pathlib.Path(k['tap']).name; T.mkdir()
        for d in CHEP_TAP:
            if (GOC / k['tap'] / d).is_dir(): shutil.copytree(GOC / k['tap'] / d, T / d)
        for f in (GOC / k['tap']).glob('*.json'): shutil.copyfile(f, T / f.name)
        for l in k['lenh']:
            p = subprocess.run(PY + [str(GOC / l[0])] + [a.replace('{tap}', str(T)) for a in l[1:]], cwd=GOC, capture_output=True, text=True, encoding='utf8', errors='replace')
            cuoi = (p.stdout.strip().splitlines() or [''])[-1][:120]
            if p.returncode: r.append('%s thoát %d: %s' % (l[0], p.returncode, cuoi or p.stderr.strip()[-120:]))
    if k.get('test'):
        p = subprocess.run(PY + ['-m', 'pytest', '-q', '-p', 'no:cacheprovider'] + k['test'], cwd=GOC, capture_output=True, text=True, encoding='utf8', errors='replace')
        if p.returncode: r.append('pytest trượt: ' + (p.stdout.strip().splitlines() or [''])[-1])
    return r, '%d lệnh trên bản chép %s + %d file test' % (len(k['lenh']), k['tap'], len(k.get('test', [])))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument('--kiem', nargs='*'); g.add_argument('--cai', nargs='+'); g.add_argument('--khoi', nargs='+')
    a = ap.parse_args(); co = ds_skill(); sai = 0
    ten = (a.kiem or co) if a.kiem is not None else (a.cai or a.khoi)
    for x in ten:
        if x not in co: print('[cai_skill] không có skill nguồn: %s (có: %s)' % (x, ', '.join(co))); return 1
    if a.cai:
        for x in ten:
            cai(x); print('[cai] %s → %s (phiên bản %s)' % (x, dich(x).relative_to(GOC), phien_ban(NGUON / x / 'SKILL.md')))
        ten = a.cai
    if a.khoi:
        for x in ten:
            r, ghi = khoi(x); sai += bool(r)
            print('[khói] %s: %s · %s' % (x, 'ĐẠT' if not r else 'TRƯỢT', ghi))
            for y in r: print('   LỖI ' + y)
        return 1 if sai else 0
    for x in ten:
        l = kiem(x); sai += len(l)
        print('[kiểm] %-30s %-6s phiên bản %s' % (x, 'KHỚP' if not l else 'LỆCH', phien_ban(NGUON / x / 'SKILL.md')))
        for y in l: print('   ' + y)
    print('[kiểm] %d lệch' % sai)
    return 1 if sai else 0


if __name__ == '__main__':
    sys.exit(main())
