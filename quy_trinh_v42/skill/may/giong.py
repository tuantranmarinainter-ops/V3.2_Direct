"""Lồng giọng đọc tiếng Việt cho trang xem. Chạy sau chay.py, rồi chạy lại xem.py (chay.py) để gói vào trang.
   python -X utf8 skill/may/giong.py <thư mục tập> [giọng]
Cần mạng: chỉ gửi lời đọc của từng câu tới dịch vụ giọng của Microsoft (edge-tts). Câu không đổi thì không gọi lại."""
import asyncio, json, pathlib, re, subprocess, sys
import edge_tts
TAP = pathlib.Path(sys.argv[1]); GIONG = sys.argv[2] if len(sys.argv) > 2 else 'vi-VN-NamMinhNeural'
RA = TAP / 'giong'; RA.mkdir(exist_ok=True)
D = json.loads(re.search(r'const D=(\{.*?\});</script>', (TAP / 'xem.html').read_text(encoding='utf8'), re.S).group(1))
F = RA / 'giong.json'; cu = json.loads(F.read_text(encoding='utf8')) if F.exists() else {}


def dai(f): return float(subprocess.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', str(f)], capture_output=True, text=True, check=True).stdout)


async def mot(c):
    loi = c['loi'].replace('*', ''); o = round(c['t1'] - c['t0'], 3); f = RA / f"c{c['n']:02d}.mp3"
    if f.exists() and (k := cu.get(str(c['n']))) and k['loi'] == loi and k['giong'] == GIONG and k['dai'] <= o: return k
    toc = 20
    for _ in range(6):
        t = RA / '_tho.mp3'; await edge_tts.Communicate(loi, GIONG, rate=f'+{toc}%').save(str(t))
        subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', str(t), '-af', 'silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse', '-b:a', '48k', '-ac', '1', str(f)], check=True)
        d = dai(f)
        if d <= o: break
        toc = min(95, max(toc + 4, round((100 + toc) * d / o - 100) + 3))
    return dict(loi=loi, giong=GIONG, toc=toc, dai=round(d, 3), o=o)


async def main():
    r = {}
    for c in D['cau']: r[str(c['n'])] = await mot(c)
    F.write_text(json.dumps(r, ensure_ascii=False, indent=1), encoding='utf8')
    v = [k for k, q in r.items() if q['dai'] > q['o']]; print(len(r), 'câu, tốc độ', min(q['toc'] for q in r.values()), '..', max(q['toc'] for q in r.values()), '%; câu quá dài:', v or 'không'); sys.exit(bool(v))
asyncio.run(main())
