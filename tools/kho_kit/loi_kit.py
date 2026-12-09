"""LÕI KIT BẮT BUỘC (N8): 4 thân R6_Chuan (tre_em, hoc_sinh, chuan, nguoi_gia) + TFE 105 mã × 4 tuổi. Thiếu gì = LỖI nêu đúng tên.

  python -I -X utf8 tools/kho_kit/loi_kit.py tao                       dựng lại kho_kit/loi (mặt từ nguồn gốc) + kho_kit/loi.json + gói nạp Studio
  python -I -X utf8 tools/kho_kit/loi_kit.py kiem [--goc <thư mục>]    kiểm một bản lõi trên đĩa so bản gốc (mặc định kho_kit/loi)
  python -I -X utf8 tools/kho_kit/loi_kit.py chep --phim <tập>         chép đủ lõi vào <tập>/kit_loi (không lọc) rồi kiểm
  python -I -X utf8 tools/kho_kit/loi_kit.py place <ket_qua.json>      kiểm kết quả kiem_loi.luau chạy trong place (kho, mẫu, GOC)

Thân: kho_kit/loi/than/<dáng>.rbxm (xuất từ R6_Chuan, chỉ giữ thân + 11 dải mặt) + so_do.json. Thân không sinh lại được ngoài Studio
nên được ghim bằng sha256 trong loi.json; `tao` không tự nhận thân khác mã ghim trừ khi có --nhan-than.
"""
import argparse, base64, hashlib, json, pathlib, re, shutil, sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
TFE = ROOT / 'tools/mat_dong/tfe_chung'
sys.path[:0] = [str(TFE), str(pathlib.Path(__file__).resolve().parent)]
import gen_mat
import mat_cam as MC

KHO = ROOT / 'kho_kit/loi'
BANG = ROOT / 'kho_kit/loi.json'
SAI_SO = 0.02  # stud
CO_THAN = ('Head', 'Torso', 'Left Arm', 'Right Arm', 'Left Leg', 'Right Leg', 'HumanoidRootPart')


def sha(b):
    return hashlib.sha256(b).hexdigest()


def bam(s):
    """Mã băm dùng chung với kiem_loi.luau (Luau không có sha256)."""
    h = 0
    for b in s.encode('utf-8'):
        h = (h * 31 + b) % 2147483647
    return h


def dang_can():
    return list(MC.doc()['dang_tuoi'])


def tep_mat():
    """{tên tệp: chữ} của phần mặt, sinh thẳng từ nguồn gốc."""
    ra = dict(gen_mat.sinh()[0])
    ra['TuanFaceEmoticon.luau'] = (TFE / 'TuanFaceEmoticon.luau').read_bytes().decode('utf-8').replace('\r\n', '\n')
    return ra


def lop_mat(tep):
    """(số dòng rect theo tuổi: {tuoi: tập khoá ô}, tập mã có clip) từ nội dung các tệp mặt."""
    o, clip = {}, set()
    for n, t in tep.items():
        for d in t.split('\n'):
            if n.startswith('mat_rect') and d.startswith('@'):
                p = d.split(' ')
                o.setdefault(p[0][1:], set()).update(x.split(':')[0] for x in p[2:] if ':' in x)
            elif n.startswith('mat_clip'):
                m = re.match(r'(\d{2,3}) ', d)
                if m:
                    clip.add(m.group(1))
    return o, clip


def loi_mat(tep, chuan):
    """So phần mặt với bản gốc: nêu đúng tệp, tuổi, mã."""
    loi = []
    o, clip = lop_mat(tep)
    o0, clip0 = lop_mat(chuan)
    for t in MC.doc()['nhom_tuoi']:
        if t not in o:
            loi.append(f'thiếu tuổi mặt {t}')
            continue
        ma = sorted({re.match(r'\d+', k).group(0) for k in o0[t] - o[t] if re.match(r'\d', k)}, key=int)
        for m in ma:
            loi.append(f'thiếu mã mặt {m} ở tuổi {t}')
        khac = sorted(k for k in o0[t] - o[t] if not re.match(r'\d', k))
        if khac:
            loi.append(f'thiếu ô chung {", ".join(khac[:5])} ở tuổi {t}')
    for m in sorted(clip0 - clip, key=int):
        loi.append(f'thiếu clip mã mặt {m}')
    for n in sorted(chuan):
        if n not in tep:
            loi.append(f'thiếu tệp mặt {n}')
        elif tep[n] != chuan[n]:
            loi.append(f'tệp mặt {n} khác bản gốc')
    return loi


def lech_than(so, so0, ten):
    """So số đo thân: so/so0 = [[tên, 6 số]...] đã xếp."""
    if so is None:
        return [f'thiếu thân {ten}']
    a, b = sorted(so), sorted(so0)
    thieu = [x for x in (r[0] for r in b) if [r[0] for r in a].count(x) < [r[0] for r in b].count(x)]
    if thieu or len(a) != len(b):
        return [f'thân {ten}: thiếu hoặc thừa bộ phận ({", ".join(sorted(set(thieu))) or "thừa"})']
    # Bộ phận trùng tên được ghép theo tên rồi theo số gần nhất
    con, loi = list(a), []
    for r in b:
        ung = [x for x in con if x[0] == r[0]]
        g = min(ung, key=lambda x: max(abs(p - q) for p, q in zip(x[1:], r[1:])))
        con.remove(g)
        if max(abs(p - q) for p, q in zip(g[1:], r[1:])) > SAI_SO:
            loi.append(f'thân {ten}: {r[0]} lệch số đo quá {SAI_SO} stud')
    return loi


def kiem(goc=KHO, bang=BANG):
    goc, loi = pathlib.Path(goc), []
    if not pathlib.Path(bang).exists():
        return [f'thiếu bảng kiểm kê {bang} (chạy loi_kit.py tao)']
    try:
        B = json.loads(pathlib.Path(bang).read_text(encoding='utf-8'))
        mon = {m['id']: m for m in B['mon']}
    except (ValueError, KeyError, TypeError):
        return [f'bảng kiểm kê {bang} hỏng']
    for d in dang_can():
        f = goc / 'than' / f'{d}.rbxm'
        m = mon.get(f'than_{d}')
        if not m or m.get('bat_buoc') is not True:
            loi.append(f'bảng kiểm kê thiếu thân {d} hoặc thiếu bat_buoc: true')
        if not f.exists():
            loi.append(f'thiếu thân {d}')
        elif m and sha(f.read_bytes()) != m['sha256']:
            loi.append(f'thân {d} khác bản gốc (sha256)')
    m = mon.get('mat_tfe')
    if not m or m.get('bat_buoc') is not True:
        loi.append('bảng kiểm kê thiếu mat_tfe hoặc thiếu bat_buoc: true')
    thu = goc / 'mat'
    tep = {f.name: f.read_bytes().decode('utf-8', 'replace') for f in thu.glob('*.luau')} if thu.is_dir() else {}
    loi += loi_mat(tep, tep_mat())
    return loi


def kiem_place(kq, bang=BANG):
    """kq = JSON do kiem_loi.luau trả: {than:{dáng:[[tên,6 số]]}, module:{tên:mã băm}, ma:{tuổi:[mã]}, clip:[mã], place}."""
    try:
        B = json.loads(pathlib.Path(bang).read_text(encoding='utf-8'))
        than0 = {m['id'][5:]: m['so_do'] for m in B['mon'] if m['id'].startswith('than_')}
        than, module, ma, clip = kq['than'], kq['module'], kq['ma'], set(kq['clip'])
        chuan = tep_mat()
        o0, clip0 = lop_mat(chuan)
        loi = [e for d in dang_can() for e in lech_than(than.get(d) if isinstance(than, dict) else None, than0[d], d)]
        for t in MC.doc()['nhom_tuoi']:
            co = set(ma.get(t, []) if isinstance(ma, dict) else [])
            if not co:
                loi.append(f'thiếu tuổi mặt {t}')
                continue
            can = {re.match(r'\d+', k).group(0) for k in o0[t] if re.match(r'\d', k)}
            loi += [f'thiếu mã mặt {m} ở tuổi {t}' for m in sorted(can - co, key=int)]
        loi += [f'thiếu clip mã mặt {m}' for m in sorted(clip0 - clip, key=int)]
        for n, t in sorted(chuan.items()):
            k = n[:-5]
            if not isinstance(module, dict) or k not in module:
                loi.append(f'place thiếu module {k}')
            elif module[k] != bam(t):
                loi.append(f'module {k} trong place khác bản gốc')
        return loi
    except (ValueError, KeyError, TypeError, AttributeError, OSError) as e:
        return [f'kết quả kiểm place hỏng ({type(e).__name__}: {e})']


def kiem_tap(P):
    """Cổng K8. Chỉ bắt tập tạo từ khi có lõi (có b0/loi_kit.json); tập cũ -> None (không hồi tố)."""
    P = pathlib.Path(P)
    if not (P / 'b0/loi_kit.json').exists() and not (P / 'kit_loi').exists():
        return None
    loi = kiem(P / 'kit_loi')
    f = P / 'b5/kiem_loi_place.json'
    if not f.exists():
        return loi + ['thiếu b5/kiem_loi_place.json (chạy tools/kho_kit/kiem_loi.luau trong place GOC, lưu JSON)']
    try:
        return loi + kiem_place(json.loads(f.read_text(encoding='utf-8')))
    except ValueError:
        return loi + ['b5/kiem_loi_place.json hỏng']


def chep(P):
    """Chép ĐỦ lõi (không lọc) vào <tập>/kit_loi và đánh dấu b0/loi_kit.json. Trả danh sách lỗi."""
    loi = kiem()
    if loi:
        return loi
    P = pathlib.Path(P)
    for d in ('than', 'mat'):
        shutil.copytree(KHO / d, P / 'kit_loi' / d, dirs_exist_ok=True)
    (P / 'b0').mkdir(parents=True, exist_ok=True)
    (P / 'b0/loi_kit.json').write_text(json.dumps({'bat_buoc': True, 'bang_sha256': sha(BANG.read_bytes())}), encoding='utf-8')
    return kiem(P / 'kit_loi')


def tao(nhan_than=False):
    so = json.loads((KHO / 'than/so_do.json').read_text(encoding='utf-8'))
    cu = {m['id']: m for m in json.loads(BANG.read_text(encoding='utf-8'))['mon']} if BANG.exists() else {}
    mon = []
    for d in dang_can():
        f = KHO / 'than' / f'{d}.rbxm'
        if not f.exists():
            sys.exit(f'LỖI: thiếu thân {d} ({f}); xuất lại từ R6_Chuan trong Studio')
        s = sha(f.read_bytes())
        if f'than_{d}' in cu and cu[f'than_{d}']['sha256'] != s and not nhan_than:
            sys.exit(f'LỖI: thân {d} khác mã ghim (thêm --nhan-than nếu cố ý thay)')
        dai = [r for r in so[d] if r[0].startswith('Dai')]
        if len(dai) != 11 or any(c not in [r[0] for r in so[d]] for c in CO_THAN):
            sys.exit(f'LỖI: thân {d} thiếu khối hoặc không đủ 11 dải mặt')
        mon.append({'id': f'than_{d}', 'loai': 'THAN', 'bat_buoc': True, 'trang_thai': 'dat', 'tep': f'kho_kit/loi/than/{d}.rbxm',
                    'sha256': s, 'tuoi_mat': MC.doc()['dang_tuoi'][d], 'so_do': so[d]})
    tep = tep_mat()
    M = KHO / 'mat'
    M.mkdir(parents=True, exist_ok=True)
    for f in M.glob('*.luau'):
        if f.name not in tep:
            f.unlink()
    for n, t in tep.items():
        (M / n).write_bytes(t.encode('utf-8'))
    mon.append({'id': 'mat_tfe', 'loai': 'MAT', 'bat_buoc': True, 'trang_thai': 'dat', 'thu_muc': 'kho_kit/loi/mat',
                'so_ma': len(MC.bo_chinh_thuc()), 'tuoi': MC.doc()['nhom_tuoi'], 'tep': {n: sha(t.encode('utf-8')) for n, t in sorted(tep.items())}})
    BANG.write_text(json.dumps({'ghi_chu': 'Lõi kit BẮT BUỘC (N8): luôn đủ, không lọc theo chủ đề, không dọn, không cắt theo vai. Sinh bằng tools/kho_kit/loi_kit.py tao.',
                                'mon': mon}, ensure_ascii=False, indent=1), encoding='utf-8', newline='\n')
    # gói nạp Studio (đợt 2): mỗi tệp tự chứa dữ liệu, dán vào execute_luau ở place kho mới; không cần HTTP
    N = KHO / 'nap'
    N.mkdir(exist_ok=True)
    for f in N.glob('*.luau'):
        f.unlink()
    dau = ('local RS = game:GetService("ReplicatedStorage")\nlocal function thu(cha, ten) local f = cha:FindFirstChild(ten) '
           'if not f then f = Instance.new("Folder") f.Name = ten f.Parent = cha end return f end\nlocal K = thu(RS, "KIT_LOI")\n')
    for d in dang_can():
        b = base64.b64encode((KHO / 'than' / f'{d}.rbxm').read_bytes()).decode()
        (N / f'than_{d}.luau').write_text(dau + f'''local B = buffer.fromstring("{b}")
local m = game:GetService("SerializationService"):DeserializeInstancesAsync(game:GetService("EncodingService"):Base64Decode(B))[1]
local T = thu(K, "Than") local cu = T:FindFirstChild("{d}") if cu then cu:Destroy() end
m.Name = "{d}" m.Parent = T return "than {d} ok"
''', encoding='utf-8', newline='\n')
    for n, t in sorted(tep.items()):
        k = n[:-5]
        assert ']====]' not in t
        # Luau bỏ 1 dòng mới ngay sau [====[ nên thêm 1 dòng mới đệm
        (N / f'mat_{k}.luau').write_bytes((dau + f'''local T = thu(K, "Mat") local s = T:FindFirstChild("{k}") if not s then s = Instance.new("ModuleScript") s.Name = "{k}" s.Parent = T end
s.Source = [====[
{t}]====]
return "{k} ok " .. #s.Source
''').encode('utf-8'))
    return kiem()


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('lenh', choices=('tao', 'kiem', 'chep', 'place'))
    ap.add_argument('tep', nargs='?')
    ap.add_argument('--goc', default=str(KHO))
    ap.add_argument('--phim')
    ap.add_argument('--nhan-than', action='store_true')
    a = ap.parse_args()
    if a.lenh == 'tao':
        loi = tao(a.nhan_than)
    elif a.lenh == 'kiem':
        loi = kiem(a.goc)
    elif a.lenh == 'chep':
        if not a.phim:
            ap.error('cần --phim <thư mục tập>')
        P = ROOT / a.phim
        if not P.is_dir():
            sys.exit(f'LỖI: không có thư mục tập {a.phim}')
        loi = chep(P)
    else:
        if not a.tep or not pathlib.Path(a.tep).exists():
            ap.error('cần tệp JSON kết quả kiem_loi.luau')
        try:
            kq = json.loads(pathlib.Path(a.tep).read_text(encoding='utf-8'))
        except ValueError:
            sys.exit('LỖI: tệp kết quả không phải JSON')
        loi = kiem_place(kq)
    for x in loi:
        print('LỖI:', x)
    print(f'[loi_kit] {a.lenh}: {len(loi)} LỖI' if loi else f'[loi_kit] {a.lenh}: ĐẠT (4 thân, 105 mã × 4 tuổi)')
    sys.exit(1 if loi else 0)


if __name__ == '__main__':
    main()
