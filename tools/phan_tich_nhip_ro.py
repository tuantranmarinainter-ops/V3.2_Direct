# Đo nhịp một video Rô: cú cắt, độ dài shot, chuyển động máy (zoom/pan/đứng/giật), nhịp lời từ .srt.
# Dùng: python tools/phan_tich_nhip_ro.py <video.mp4> <sub.srt> <thu_muc_ra>
import sys, os, re, json
import cv2, numpy as np

VID, SRT, OUT = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(OUT, exist_ok=True)

# ---- 1. đọc video nhỏ, tìm cú cắt ----
cap = cv2.VideoCapture(VID)
fps = cap.get(cv2.CAP_PROP_FPS) or 30
frames, hists = [], []
while True:
    ok, f = cap.read()
    if not ok: break
    g = cv2.cvtColor(cv2.resize(f, (180, 320)), cv2.COLOR_BGR2GRAY)
    frames.append(g)
    hsv = cv2.cvtColor(cv2.resize(f, (90, 160)), cv2.COLOR_BGR2HSV)
    h = cv2.calcHist([hsv], [0, 1], None, [16, 8], [0, 180, 0, 256]); cv2.normalize(h, h)
    hists.append(h)
N = len(frames); dur = N / fps
d = np.array([0] + [cv2.compareHist(hists[i-1], hists[i], cv2.HISTCMP_BHATTACHARYYA) for i in range(1, N)])
pix = np.array([0] + [np.mean(cv2.absdiff(frames[i-1], frames[i])) for i in range(1, N)])
cuts = [0]
for i in range(1, N):
    if (d[i] > 0.35 or (d[i] > 0.2 and pix[i] > 35)) and i - cuts[-1] >= int(0.3 * fps):
        cuts.append(i)
cuts.append(N)

# ---- 2. chuyển động máy trong từng shot ----
orb = cv2.ORB_create(500)
def affine(a, b):
    k1, d1 = orb.detectAndCompute(a, None); k2, d2 = orb.detectAndCompute(b, None)
    if d1 is None or d2 is None or len(k1) < 12 or len(k2) < 12: return None
    m = cv2.BFMatcher(cv2.NORM_HAMMING, crossCheck=True).match(d1, d2)
    if len(m) < 12: return None
    p1 = np.float32([k1[x.queryIdx].pt for x in m]); p2 = np.float32([k2[x.trainIdx].pt for x in m])
    M, inl = cv2.estimateAffinePartial2D(p1, p2, method=cv2.RANSAC, ransacReprojThreshold=3)
    if M is None or inl.sum() < 10: return None
    s = float(np.sqrt(M[0, 0]**2 + M[0, 1]**2)); return s, float(M[0, 2]), float(M[1, 2])
shots = []
for k in range(len(cuts) - 1):
    a, b = cuts[k], cuts[k+1]; L = (b - a) / fps
    step = max(1, int(fps / 10))
    S, TX, TY, maxjump = 1.0, 0.0, 0.0, 1.0
    for i in range(a + 1, b - 1, step):
        r = affine(frames[i], frames[min(i + step, b - 1)])
        if r is None: continue
        s, tx, ty = r
        if abs(s - 1) > 0.25: continue
        S *= s; TX += tx; TY += ty
        maxjump = max(maxjump, s, 1 / s if s > 0 else 1)
    zoom = (S - 1) * 100
    pan = np.hypot(TX / 180, TY / 320) * 100
    if maxjump > 1.06 and L < 2.5 and abs(zoom) > 6: kind = "zoom-giat"
    elif zoom > 5: kind = "zoom-in"
    elif zoom < -5: kind = "zoom-out"
    elif pan > 12: kind = "pan"
    else: kind = "dung"
    shots.append({"i": k + 1, "t0": round(a / fps, 2), "t1": round(b / fps, 2), "dai": round(L, 2), "zoom%": round(zoom, 1), "pan%": round(pan, 1), "loai": kind})

# ---- 3. phụ đề ----
def tsec(x):
    h, m, s = x.replace(",", ".").split(":"); return int(h) * 3600 + int(m) * 60 + float(s)
cues = []
for blk in open(SRT, encoding="utf-8").read().strip().split("\n\n"):
    ln = blk.strip().split("\n")
    if len(ln) >= 3 and "-->" in ln[1]:
        a, b = [tsec(x.strip()) for x in ln[1].split("-->")]
        cues.append((a, b, " ".join(ln[2:])))
words = []
for a, b, t in cues:
    w = t.split()
    for j, x in enumerate(w): words.append((a + (b - a) * (j + 1) / len(w), x))
nw = len(words); tspeak = cues[-1][1] - cues[0][0]
ends = [t for t, x in words if re.search(r"[.?!]$", x)]
cut_t = [c / fps for c in cuts[1:-1]]
near = sum(1 for e in ends if any(abs(e - c) <= 0.3 for c in cut_t))
sent_len = []
cnt = 0
for t, x in words:
    cnt += 1
    if re.search(r"[.?!]$", x): sent_len.append(cnt); cnt = 0
first = next((t for t, x in words if re.search(r"[.?!]$", x)), None)

dai = np.array([s["dai"] for s in shots])
kinds = {}
for s in shots: kinds[s["loai"]] = kinds.get(s["loai"], 0) + 1
tom = {
    "thoi_luong_s": round(dur, 1), "so_shot": len(shots), "shot_moi_phut": round(len(shots) / dur * 60, 1),
    "shot_tb_s": round(float(dai.mean()), 2), "shot_trung_vi_s": round(float(np.median(dai)), 2),
    "shot_ngan_nhat": round(float(dai.min()), 2), "shot_dai_nhat": round(float(dai.max()), 2),
    "ti_le_loai_shot_%": {k: round(v / len(shots) * 100) for k, v in sorted(kinds.items())},
    "tu_moi_giay": round(nw / tspeak, 2), "tu_moi_phut": round(nw / tspeak * 60), "so_cau": len(ends),
    "cau_tb_tu": round(float(np.mean(sent_len)), 1) if sent_len else None,
    "cau_dau_xong_luc_s": round(first, 1) if first else None,
    "shot_moi_cau": round(len(shots) / max(1, len(ends)), 2),
    "%_cau_co_cat_cuoi_cau_0.3s": round(near / max(1, len(ends)) * 100),
    "dong_srt_tb_s": round(float(np.mean([b - a for a, b, _ in cues])), 2),
    "dong_srt_tb_tu": round(float(np.mean([len(t.split()) for _, _, t in cues])), 1),
}
json.dump({"tom_tat": tom, "shots": shots}, open(f"{OUT}/nhip.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(json.dumps(tom, ensure_ascii=False, indent=1))
