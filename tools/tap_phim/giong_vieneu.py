# Sinh giọng VieNeu cho một tập (sau khoá lời): đọc cau của tap/nguon/truyen.json, mỗi câu ra cNN.mp3, ghép ca_bai.mp3, ghi giong.json.
# Chạy bằng python của VieNeu:  HF_HOME=<hf> HF_HUB_OFFLINE=1 $VIENEU_PY -X utf8 tools/tap_phim/giong_vieneu.py --tap <tập> [--giong "Đức Trí"] [--toc 4.9] [--nghi 0.25]
# Một hệ số tua chung cho cả bài (giữ chất giọng đều), chọn sao cho trung bình = --toc tiếng/giây. Cắt lặng hai đầu như loa_ductri_sua6.py, thử lại tối đa 3 lần khi rỗng/cụt mép/nhịp lạ.
import re, json, pathlib, subprocess, argparse, sys
import numpy as np, soundfile as sf

ap = argparse.ArgumentParser(); ap.add_argument('--tap', required=True); ap.add_argument('--giong', default='Đức Trí')
ap.add_argument('--toc', type=float, default=None); ap.add_argument('--nghi', type=float, default=0.25); ap.add_argument('--ra', default='giong_ghep')
a = ap.parse_args()
GOC = pathlib.Path(__file__).resolve().parents[2]; T = GOC / a.tap; O = T / a.ra; R = O / 'raw'; R.mkdir(parents=True, exist_ok=True)
tr = json.loads((T / 'tap/nguon/truyen.json').read_text(encoding='utf8'))
TOC = a.toc or float(tr.get('toc_do', 4.9))
CAU = [(int(c[0]), c[3].replace('*', '')) for c in tr['cau']]

from vieneu import Vieneu
v = Vieneu(); V = dict(v.list_preset_voices()); ds = [V[k] for k in V if k.split(' —')[0] == a.giong]
if not ds: sys.exit(f'không có giọng {a.giong}: {list(V)[:10]}')
DT = ds[0]

def nl(x, sr, w=.01):
    k = int(w * sr); m = len(x) // k; return 20 * np.log10(np.sqrt((x[:m * k].reshape(m, k) ** 2).mean(1)) + 1e-9)

def sinh(n, loi):
    am = len(re.findall(r'\w+', loi)); why = 'rỗng'; z = None; sr = 24000
    for lan in range(3):
        au = v.infer(re.sub('[“”"]', '', loi), voice=DT); tmp = R / f'_t{n:02d}.wav'; v.save(au, str(tmp))
        x, sr = sf.read(str(tmp), dtype='float32'); tmp.unlink()
        if x.ndim > 1: x = x.mean(1)
        e = nl(x, sr); on = np.where(e > e.max() - 40)[0]
        if len(on) == 0: why = 'rỗng'; continue
        s0 = max(0, int((on[0] / 100 - .07) * sr)); s1 = min(len(x), int(((on[-1] + 1) / 100 + .07) * sr)); z = x[s0:s1].copy()
        m = int(.005 * sr); z[:m] *= np.linspace(0, 1, m); z[-m:] *= np.linspace(1, 0, m)
        Lg = len(z) / sr; r = Lg / am; why = ''
        if Lg < .5: why = 'rỗng'
        elif r < .13 or r > .42: why = f'nhịp lạ {r:.2f}'
        elif e[0] > e.max() - 20 or e[-1] > e.max() - 20: why = 'cụt mép'
        if not why: break
    sf.write(str(R / f'c{n:02d}.wav'), z, sr)
    return dict(loi=loi, am=am, o=round(len(z) / sr, 3), loi_kiem=why or None, lan=lan + 1)

so = {}
for n, loi in CAU:
    so[n] = sinh(n, loi); print(n, so[n]['o'], so[n]['loi_kiem'] or 'ok', flush=True)
tong_am = sum(s['am'] for s in so.values()); tong_o = sum(s['o'] for s in so.values())
tempo = min(2.0, max(0.8, tong_o / (tong_am / TOC)))
def dur(p): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(p)], capture_output=True, text=True).stdout)
ds_file = []; out = {}
for n, s in so.items():
    p = O / f'c{n:02d}.mp3'
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(R / f'c{n:02d}.wav'), '-filter:a', f'atempo={tempo:.4f}', '-ar', '48000', '-ac', '1', '-b:a', '64k', str(p)], check=True)
    out[str(n)] = dict(loi=s['loi'], giong=f'VieNeu {a.giong}', toc=round(tempo, 3), dai=round(dur(p), 3), o=s['o'], loi_kiem=s['loi_kiem'], lan=s['lan'])
    ds_file.append(p)
# ca_bai: các câu nối nhau, nghỉ --nghi giây
lang = O / '_lang.mp3'   # lặng cùng khuôn mp3 với câu (wav lẫn mp3 trong concat bị bỏ qua)
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'lavfi', '-i', 'anullsrc=r=48000:cl=mono', '-t', f'{a.nghi}', '-b:a', '64k', str(lang)], check=True)
ls = O / '_ds.txt'; ls.write_text(''.join(f"file '{p.as_posix()}'\nfile '{lang.as_posix()}'\n" for p in ds_file), encoding='utf8')
subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', str(ls), '-ar', '48000', '-ac', '1', '-b:a', '64k', str(O / 'ca_bai.mp3')], check=True)
ls.unlink(); lang.unlink()
(O / 'giong.json').write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding='utf8')
loi = [k for k, s in out.items() if s['loi_kiem']]
print(f'XONG {len(out)} câu · tua {tempo:.3f} · ca_bai {dur(O / "ca_bai.mp3"):.1f} s · {tong_am / sum(s["dai"] for s in out.values()):.2f} tiếng/giây · câu cần nghe lại: {loi or "không"}')
