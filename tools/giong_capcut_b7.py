# Ghép giọng CapCut (tạo bằng S:/3JS Studio/tools/tts.py) vào video dọc, phụ đề cụm theo mốc từng chữ (faster-whisper).
# Dùng: python tools/giong_capcut_b7.py <video_doc.mp4> <thu_muc_giong> <ra.mp4>
#   thu_muc_giong có narration.mp3 + narration.json (lines[].start/end), thứ tự câu = L trong long_tieng_b7.py.
import sys, re, ast, json, subprocess, os
VID, GD, RA = sys.argv[1], sys.argv[2], sys.argv[3]
src = open(os.path.join(os.path.dirname(__file__), "long_tieng_b7.py"), encoding="utf-8").read()
L = ast.literal_eval(re.search(r"L = (\[.*?\)\])", src, re.S).group(1).replace("\n", ""))
OFF = 0.15
J = json.load(open(f"{GD}/narration.json", encoding="utf-8"))["lines"]
def dur(f): return float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", f]).decode())
CUT = "silenceremove=start_periods=1:start_threshold=-45dB,areverse,silenceremove=start_periods=1:start_threshold=-45dB,areverse"
inputs, filt, rep = [], [], []
for i, ((a, b, t), x) in enumerate(zip(L, J)):
    raw = f"{GD}/c{i+1:02d}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", str(x["start"]), "-to", str(x["end"]), "-i", f"{GD}/narration.mp3", "-af", CUT, "-ar", "24000", "-ac", "1", raw], check=True)
    d = dur(raw); sp = max(1.0, d / (b - a - 0.12))
    rep.append({"cau": i + 1, "doc": round(d, 2), "khung": round(b - a, 2), "tang_toc": round(sp, 2)})
    inputs += ["-i", raw]; ms = int((a + OFF) * 1000)
    tempo = f"atempo={min(sp, 2):.3f}" + (f",atempo={sp/2:.3f}" if sp > 2 else "")
    filt.append(f"[{i}:a]{tempo},adelay={ms}|{ms}[a{i}]")
mix = "".join(f"[a{i}]" for i in range(len(L))) + f"amix=inputs={len(L)}:normalize=0,volume=1.3,alimiter=limit=0.9[v]"
subprocess.run(["ffmpeg", "-y", "-v", "error"] + inputs + ["-filter_complex", ";".join(filt) + ";" + mix, "-map", "[v]", "-t", "30.2", f"{GD}/giong.wav"], check=True)

# ---- mốc từng chữ ----
from faster_whisper import WhisperModel
import numpy as np
# tự giải mã (bản av trên máy không khớp faster_whisper.decode_audio)
AU = np.frombuffer(subprocess.check_output(["ffmpeg", "-v", "error", "-i", f"{GD}/giong.wav", "-f", "f32le", "-ac", "1", "-ar", "16000", "-"]), np.float32).copy()
try: m = WhisperModel("large-v3", device="cuda", compute_type="float16"); seg, _ = m.transcribe(AU, language="vi", word_timestamps=True); seg = list(seg)
except Exception as e:
    print("cuda loi, dung cpu small:", str(e)[:80]); m = WhisperModel("small", device="cpu", compute_type="int8")
    seg, _ = m.transcribe(AU, language="vi", word_timestamps=True); seg = list(seg)
WW = [(w.start, w.end) for s in seg for w in s.words]
words = []  # (chữ gốc, start, end)
for (a, b, t) in L:
    ow = t.replace('"', '').split()
    lo, hi = a + OFF - 0.1, b + OFF + 0.1
    ww = [w for w in WW if lo <= (w[0] + w[1]) / 2 <= hi]
    if len(ww) == len(ow):
        words += [(o, s, e) for o, (s, e) in zip(ow, ww)]
    else:  # chia theo độ dài chữ trong khoảng whisper nghe được
        s0 = ww[0][0] if ww else a + OFF; e0 = ww[-1][1] if ww else b
        tot = sum(len(o) + 1 for o in ow); x = s0
        for o in ow:
            d = (e0 - s0) * (len(o) + 1) / tot; words.append((o, x, x + d)); x += d
# ---- cụm 1–3 chữ, cắt ở dấu câu ----
KEY = ["giờ ngủ", "tiền", "thẻ", "giấc", "số"]
def to_mau(c):
    pat = "(?i)(" + "|".join(re.escape(k) for k in KEY) + ")"
    return re.sub(pat, lambda mm: "{\\c&H2020FF&}" + mm.group(1) + "{\\c&HFFFFFF&}", c)
def ts(x): return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
cums, cur = [], []
for w in words:
    cur.append(w)
    if len(cur) == 3 or re.search(r"[,.:!?]$", w[0]):
        cums.append(cur); cur = []
if cur: cums.append(cur)
ass = ["[Script Info]", "ScriptType: v4.00+", "PlayResX: 1120", "PlayResY: 2000", "", "[V4+ Styles]",
       "Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV",
       "Style: D,Arial,96,&H00FFFFFF,&H00000000,&H80000000,1,1,8,2,2,60,60,420", "", "[Events]", "Format: Layer,Start,End,Style,Text"]
for k, c in enumerate(cums):
    s = c[0][1]; e = cums[k + 1][0][1] if k + 1 < len(cums) and cums[k + 1][0][1] - c[-1][2] < 0.4 else c[-1][2] + 0.1
    txt = " ".join(w[0] for w in c).rstrip(",.:!?")
    ass.append(f"Dialogue: 0,{ts(s)},{ts(e)},D,{to_mau(txt)}")
open(f"{GD}/phu_de.ass", "w", encoding="utf-8").write("\n".join(ass))
json.dump({"cau": rep, "so_chu_whisper": len(WW), "so_cum": len(cums)}, open(f"{GD}/bao_cao.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
assp = f"{GD}/phu_de.ass".replace("\\", "/").replace(":", "\\:")
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", VID, "-i", f"{GD}/giong.wav", "-vf", f"ass='{assp}'", "-c:v", "libx264", "-crf", "22", "-preset", "fast",
                "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-shortest", RA], check=True)
print(json.dumps(rep, ensure_ascii=False)); print("whisper", len(WW), "chu; cum", len(cums)); print("xong", RA)
