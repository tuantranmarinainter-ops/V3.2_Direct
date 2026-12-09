"""V3.2_Di T7: chạy liền 6 khối K0..K5, ghi giờ, gộp lỗi thành nợ, ghép phim, sinh bàn giao.

Dùng: python -I -X utf8 tools/v32di/chay_di.py <thư mục tập> <khoi> [bat|xong]  (k1 còn có: khung)
  <khoi> = k0 k1 k2 k3 k4 k5 trang_thai
  không có bat|xong : in hướng dẫn + lệnh Luau/Python của khối (không đổi gì; riêng k1 tự mở đồng hồ K1 nếu chưa mở)
  bat               : mở đồng hồ khối (ghi di/gio_dang.json), in lệnh
  xong              : chạy phần Python của khối (k1 chon_dong_tac, k4 gộp lỗi, k5 ghép), rồi KHÉP đồng hồ
                      -> thêm 1 dòng {khoi, bat_dau, ket_thuc, phut} vào di/gio.jsonl.
                      Phần Python hỏng (thoát khác 0) thì đồng hồ vẫn mở; sửa rồi chạy lại `xong`.
Phần Studio (K0, K2, K3, K4) do phiên Opus chạy bằng execute_luau; chay_di.py chỉ ghi giờ, gộp kết quả, in lệnh.

Thay được đường dẫn / đồng hồ (dùng cho phép thử):
  DI_GHEP      đường dẫn ghep.py (mặc định tools/v32di/direct/ghep.py)
  DI_CHON_DT   đường dẫn chon_dong_tac.py (mặc định tools/v32di/chon_dong_tac.py)
  DI_FFPROBE   đường dẫn ffprobe (mặc định "ffprobe"; đuôi .py thì chạy bằng python)
  DI_GIO_GIA   giờ giả ISO (ví dụ 2026-12-08T10:30:00) thay cho đồng hồ máy
  DI_NGUONG    đường dẫn nguong.json thay thế (phép thử; mặc định tools/v32di/nguong.json)
  DI_BO_CONG_K1 =1: bỏ cổng K1 (k1 xong không gọi kiem_k1, k2..k5 bat không đòi k1_dat.json); chỉ cho phép thử
Hàm gọi trực tiếp: ghi_gio(tap, khoi, bat_dau, ket_thuc).

Lệnh thêm: chay_di.py <tập> phu_de  -> sinh di/cau_phu_de.json từ di/cau.json (gio_cau.py: [{cau,t0,t1}]) ghép
  với di/loi.txt (mỗi câu một dòng, đúng thứ tự câu; "cụm / *từ đỏ*" như ghep.py phu-de). Số dòng phải bằng số câu.
  k5 xong tự gọi nó khi thiếu cau_phu_de.json mà có cau.json + loi.txt.
K0 chính thức (T25.2, 09/12): chay_di.py <tập> k0 kich_ban <tập_v42> [--cat a b] [--ghi_de]
  -> nhận lời + giọng + hồ sơ vai từ khâu kịch bản V4.2 (nap_kich_ban.py): ra di/giong.mp3, cau.json, loi.txt,
  vai_dung_mau.luau, tap.json; ghi giờ khối k0. Thoát 0 xong / 2 thiếu file lẻ / 3 tập V4.2 chưa có giong_ghep/.
Devtool (test bất chợt, chưa có tập V4.2): chay_di.py <tập> dev giong [--giong "Đức Trí"] [--toc 4.9] [--nghi 0.35]
  -> lồng tiếng VieNeu từ di/loi.txt (giong_di.py, chạy bằng venv VieNeu đặt ở biến VIENEU_PY): ra di/giong.mp3 + di/cau.json + di/giong/.
  Ghi tap.json "giong" = <tập>/di/giong.mp3, "giong_nguon" = "vieneu".  Rồi chay_di.py <tập> dev gio_cau
  -> gio_cau.py <tập>/di/giong.mp3 <tập>/di/cau.json (giờ câu từ mp3 có sẵn). Lệnh cũ `giong` vẫn chạy, nhắc chuyển sang `dev giong`.

Cấu trúc <tập>/di/: gio.jsonl, gio_dang.json, do/<shot>.json (máy A), do/<shot>.sang.json (máy S), do/<shot>.quet.json (K.quet/F2),
mỗi file là LIST {ma, muc, shot, giay, vai, gia_tri, nguong, loai}; loi.txt, cau.json, soat_mat.jsonl, luoi/ma_o.json (tuỳ chọn),
vong_sua.json, loi_can_sua.jsonl, no.jsonl, cau_phu_de.json, giong.mp3, khung/ (manifest), crop.txt (tuỳ chọn),
phu_de.ass, phim.mp4, ban_giao.md. <tập>/tap.json (tuỳ chọn): giong, dai_s.
"""
import hashlib
import json
import pathlib
import os
import re
import subprocess
import sys
from datetime import datetime

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
V32DI = os.path.dirname(os.path.abspath(__file__))

KHOI = ["k0", "k1", "k2", "k3", "k4", "k5"]
# Ngân sách phút theo khối (brief T7 / thiết kế 2). Cảnh báo khi vượt quá 25% ngân sách.
NGAN_SACH = {"k0": 5, "k1": 10, "k2": 15, "k3": 20, "k4": 12, "k5": 8}
VUOT_TY_LE = 0.25

# Mã đo -> mục phiếu soát mắt 1..8 (thiết kế 6.3 bộ đo + 6.4 phiếu 8 mục; Claude lập bảng):
# 1 đọc ra hành động: A1 đứng yên, A6 lệch mốc lời | 2 động tác tự nhiên: A2 chân, A3 giật, A4 gối ngược, A5 bám tay
# 3 thấy mặt: F2 quay lưng/che mặt | 4 khung tối: F1
MA_SANG_MUC = {"A1": 1, "A6": 1, "A2": 2, "A3": 2, "A4": 2, "A5": 2, "F2": 3, "F1": 4}
# Mức theo kiểu đo: C (chặn) = NẶNG, B (báo) = NHẸ (THE_LUAT_DI.md "Mức lỗi": NHẸ chỉ báo mức B). NHẸ ghi nợ nhưng không tính trần VỪA.
MUC_SANG_MUCDO = {"C": "NẶNG", "B": "NHẸ"}
HANG_MUCDO = {"NẶNG": 0, "VỪA": 1, "NHẸ": 2}
MUC_DAU = (1, 3)  # lỗi NẶNG mục 1 và 3 đứng đầu nợ (thiết kế mục 5 dòng 4)
PHIEU_VUA_TOI_DA = 3  # đạt: 0 NẶNG, VỪA <= 3 (thiết kế 6.4); nguong.json có khoá phieu_vua_toi_da thì lấy ở đó
VONG_MO = "vong_mo"  # py_k4 trả khi vừa mở vòng sửa: chưa khép đồng hồ K4


# ---------- tiện ích ----------
def _env(ten, mac_dinh):
    return os.environ.get(ten) or mac_dinh


def bay_gio():
    g = os.environ.get("DI_GIO_GIA")
    return datetime.fromisoformat(g) if g else datetime.now().replace(microsecond=0)


def _di(tap):
    d = os.path.join(tap, "di")
    os.makedirs(d, exist_ok=True)
    return d


def _chay_py(duong, *args, **kw):
    """Chạy một lệnh Python (hoặc exe nếu không đuôi .py). Trả CompletedProcess, không ném khi thoát khác 0."""
    if duong.lower().endswith(".py"):
        lenh = [sys.executable, "-I", "-X", "utf8", duong, *args]
    else:
        lenh = [duong, *args]
    return subprocess.run(lenh, capture_output=True, text=True, encoding="utf-8", errors="replace", **kw)


def _doc_jsonl(p):
    if not os.path.exists(p):
        return []
    out = []
    for dong in open(p, encoding="utf-8"):
        dong = dong.strip()
        if dong:
            out.append(json.loads(dong))
    return out


def _ghi_jsonl(p, ds):
    with open(p, "w", encoding="utf-8") as f:
        for d in ds:
            f.write(json.dumps(d, ensure_ascii=False) + "\n")


def _ng(ma, mac_dinh=None):
    """Giá trị ngưỡng `ma` từ nguong.json (hoặc DI_NGUONG). Thiếu khoá: dùng mac_dinh nếu có, không thì ném lỗi."""
    with open(_env("DI_NGUONG", os.path.join(V32DI, "nguong.json")), encoding="utf-8") as f:
        d = json.load(f)
    if ma in d:
        return d[ma]["gia_tri"]
    if mac_dinh is None:
        raise KeyError("nguong.json thiếu khoá " + ma)
    return mac_dinh


def vong_sua_toi_da():
    return int(_ng("vong_sua_toi_da"))


# ---------- giờ ----------
def ghi_gio(tap, khoi, bat_dau, ket_thuc):
    """Thêm {khoi, bat_dau, ket_thuc, phut} vào <tập>/di/gio.jsonl. Trả (dong, canh_bao hoặc None)."""
    if isinstance(bat_dau, str):
        bat_dau = datetime.fromisoformat(bat_dau)
    if isinstance(ket_thuc, str):
        ket_thuc = datetime.fromisoformat(ket_thuc)
    phut = round((ket_thuc - bat_dau).total_seconds() / 60, 2)
    ns = NGAN_SACH[khoi]
    dong = {"khoi": khoi, "bat_dau": bat_dau.isoformat(), "ket_thuc": ket_thuc.isoformat(),
            "phut": phut, "ngan_sach": ns}
    with open(os.path.join(_di(tap), "gio.jsonl"), "a", encoding="utf-8") as f:
        f.write(json.dumps(dong, ensure_ascii=False) + "\n")
    canh_bao = None
    if phut > ns * (1 + VUOT_TY_LE):
        canh_bao = "CẢNH BÁO: %s mất %g phút, vượt ngân sách %d phút quá %d%% (trần cảnh báo %g phút)" % (
            khoi.upper(), phut, ns, int(VUOT_TY_LE * 100), ns * (1 + VUOT_TY_LE))
    return dong, canh_bao


def _bat(tap, khoi):
    p = os.path.join(_di(tap), "gio_dang.json")
    with open(p, "w", encoding="utf-8") as f:
        json.dump({"khoi": khoi, "bat_dau": bay_gio().isoformat()}, f)


def _khep(tap, khoi):
    p = os.path.join(_di(tap), "gio_dang.json")
    now = bay_gio()
    bd, ghi_chu = now, " (không có lệnh bat: tính 0 phút)"
    if os.path.exists(p):
        d = json.load(open(p, encoding="utf-8"))
        if d.get("khoi") == khoi:
            bd, ghi_chu = datetime.fromisoformat(d["bat_dau"]), ""
        os.remove(p)
    dong, cb = ghi_gio(tap, khoi, bd, now)
    print("GIỜ %s: %g phút / ngân sách %d%s" % (khoi.upper(), dong["phut"], dong["ngan_sach"], ghi_chu))
    if cb:
        print(cb)


def _gio_theo_khoi(tap):
    tong = {}
    for d in _doc_jsonl(os.path.join(tap, "di", "gio.jsonl")):
        tong[d["khoi"]] = round(tong.get(d["khoi"], 0) + d["phut"], 2)
    return tong


# ---------- hướng dẫn / lệnh từng khối ----------
def _dai_s(tap):
    tj = os.path.join(tap, "tap.json")
    try:
        return json.load(open(tj, encoding="utf-8")).get("dai_s", 30)
    except (OSError, ValueError):
        return 30


MAY_CHU = [
    "Máy chủ (bật cả hai, mỗi cái một cửa sổ, ở gốc repo):",
    "  1) nạp module, GET:  python -m http.server 8896 --bind 127.0.0.1 --directory \"<gốc repo>\"",
    "  2) chụp + ghi đo:    python -I -X utf8 tools/v32di/direct/chup_nhanh.py <thư mục ra> --key DI_<tập> --cong 8895 [--seek --crop <x0,y0,x1,y1> --xoay 90]"
    "  (nhận cả POST /ghi/<tập>/di/do/<shot>.json; một lúc chỉ một chup_nhanh giữ cổng 8895)",
]


def huong_dan(tap, khoi):
    ten = os.path.basename(os.path.abspath(tap))
    di = tap.replace("\\", "/") + "/di"
    fps = _ng("q6_fps")
    am = _ng("q6_am_ms")
    dai = _dai_s(tap)
    nap = 'Nạp module: dán NỘI DUNG tools/v32di/direct/nap.luau vào execute_luau một lần mỗi phiên Studio (sau đó mới có _G.DF_NAP)'
    L = {
        "k0": ["K0 mở tập (chờ người tối đa 1 lần, chỉ khi tap.json thiếu).",
               "Đường chính: chay_di.py %s k0 kich_ban <tập_v42> [--cat a b] [--ghi_de] -> nhận lời + giọng + hồ sơ vai từ khâu kịch bản V4.2, ra %s/giong.mp3, cau.json, loi.txt, vai_dung_mau.luau, tap.json (thoát 3 nếu tập V4.2 chưa có giong_ghep/)." % (tap, di),
               "Devtool (test bất chợt, chưa có tập V4.2): chay_di.py %s dev giong (viết %s/loi.txt trước; VieNeu ra giong.mp3 + cau.json) rồi dev gio_cau (giờ câu từ mp3 có sẵn)." % (tap, di),
               "Lời phụ đề: viết %s/loi.txt, mỗi câu một dòng đúng thứ tự câu của cau.json (\"cụm / *từ đỏ*\"); K5 dùng nó để sinh cau_phu_de.json" % di,
               "Luau Studio: local K0 = _G.DF_NAP(\"tools/v32di/k0.luau\"); local r = K0.mo(\"%s\", { dang = \"chuan\" }); print(r.ok, r.loi, r.canh_bao); _G.DI_E = r.E  -- r.E = khung phim đã nạp (kèm r.kho nếu có %s/kho_%s.luau); DF_NAP không cache nên K2-K5 dùng lại _G.DI_E" % (ten, di, ten),
               "Đo: python -I -X utf8 tools/v32di/direct/ghep.py fnv <file> khớp _G.DF_NGUON[file].fnv"] + MAY_CHU,
        "k1": ["K1 phiếu 8 ô mỗi shot: chạy `chay_di.py %s k1 khung` để có %s/shot.luau với khung giờ sẵn theo cau.json (hoặc chép tools/v32di/khuon/shot.luau) rồi điền." % (tap, di),
               "Python (khi xong): chay_di.py %s k1 xong -> chạy chon_dong_tac.py rồi kiem_k1.py; thoát 1 (id hỏng hoặc còn CHẶN) thì dừng, sửa rồi chạy lại. Đạt thì ghi di/k1_dat.json (sha1 shot.luau); K2..K5 bat đòi dấu này." % tap],
        "k2": ["K2 vai R6 + map khối + bộ sáng.",
               "Luau Studio: local K0 = _G.DF_NAP(\"tools/v32di/k0.luau\"); đặt map khối dưới workspace.DI_%s (x = -9000; cấm x 300..1030 và quanh (0,0,0))" % ten,
               "Đo sáng nhanh (cần E và shot từ K1/K3: nạp E trước, E.nap xong mới đo): local S = _G.DF_NAP(\"tools/v32di/do_sang.luau\"); "
               "S.do_shot(E, shot, { tap = \"%s\" }) từng nơi (khung tối = F1)" % ten] + MAY_CHU,
        "k3": ["K3 phim.luau: máy, diễn (clip kho qua lớp chuyển + IK tay đạo cụ), mặt, sáng theo t.",
               "Luau Studio: local E = _G.DI_E (từ K0; hoặc _G.DF_NAP(\"tools/v32di/phim_khung.luau\") rồi) E.nap(shot_tbl, { ..., tap = \"%s\", kho = \"%s/kho_%s.luau\" }); "
               "local A = _G.DF_NAP(\"tools/v32di/do_anim.luau\"); A.do_shot(E, shot, { tap = \"%s\" }) sau mỗi shot; "
               "local K = _G.DF_NAP(\"tools/v32di/direct/kiem_khung.luau\"); A.quet(...) hoặc K.quet(...) (kết quả F2 ghi <shot>.quet.json)" % (ten, di, ten, ten),
               "Kết quả đo POST tới chup_nhanh cổng 8895: /ghi/%s/di/do/<shot>.json (máy A), <shot>.sang.json (máy S), <shot>.quet.json (K.quet/F2). "
               "Không có chup_nhanh nghe thì POST hỏng: do_shot phải báo to, DỪNG K3." % ten] + MAY_CHU,
        "k4": ["K4 quét cả phim, lưới 3 khung mỗi shot + khung có cờ, 1 Sonnet (cham-ab) soát phiếu 8 mục.",
               "TRƯỚC TIÊN kiểm mặt (cổng, k4 xong chặn nếu thiếu): python -I -X utf8 tools/v32di/kiem_mat.py %s ds; chup_nhanh vào %s/kiem_mat/anh; "
               "Luau: _G.DF_NAP(\"tools/v32di/kiem_mat.luau\").chup(vai, \"%s\", 8895); luoi_di.py %s/kiem_mat/anh %s/kiem_mat/to.jpg; "
               "cham-ab so to.jpg với kiem_mat/mong_doi.md -> kiem_mat/phieu.jsonl; kiem_mat.py %s xong phải ĐẠT" % (tap, di, ten, di, di, tap),
               "VÒNG SỬA chỉ được đếm khi phiếu soát ĐẦU TIÊN đã qua `k4 xong` (T9: sửa tay trước k4 xong thì máy đếm nhầm là chưa sửa vòng nào). "
               "Thứ tự bắt buộc: soát phiếu 1 -> k4 xong (máy mở vòng) -> sửa -> soát lại -> k4 xong.",
               "Chụp ảnh lưới (chup_nhanh KHÔNG --seek, ra %s/luoi/anh; tên <shot>_<giây>.jpg): "
               "python -I -X utf8 tools/v32di/direct/chup_nhanh.py %s/luoi/anh --key DI_%s --cong 8895 --crop <x0,y0,x1,y1> --xoay 90" % (di, di, ten),
               "Luau Studio: local H = game:GetService(\"HttpService\"); for _, s in shot_tbl.shot do for _, g in E.ds_mau(s) do E.dat(g); task.wait(0.3); "
               "H:GetAsync((\"http://127.0.0.1:8895/chup/%s_%.2f\"):format(s.id, g)) end end; H:GetAsync(\"http://127.0.0.1:8895/xong\")",
               "Hạt VFX thật (shot.vfx; kho V4.2): nếu chưa có logs/v32di/kho_vfx_luau/ thì chạy trước python -I -X utf8 tools/v32di/tach_kho_vfx.py (tái sinh từ logs/kho_vfx/*.rbxlx); "
               "Luau Studio: local P = _G.DF_NAP(\"tools/v32di/phat_vfx.luau\"); local R = P.mo(E, P.lich(shot_tbl)); print(R.ok, R.so_phat, R.so_hat, R.loi) "
               "(cần workspace.DI_<tập> đã dựng; đủ 6 bộ p1,p2,p3,h1,h2,h3 phát được; lỗi vào R.loi); mỗi Heartbeat R.chay(t, nhip); xong R.don()",
               "Python: python -I -X utf8 tools/v32di/luoi_di.py %s/luoi/anh %s/luoi/luoi_01.jpg  (ra luoi/ma_o.json cạnh ảnh lưới; ô giữ tỉ lệ ảnh, kể cả 9:16)" % (di, di),
               "Giao agent cham-ab với tools/v32di/brief/soat_mat.md; dán các dòng `shot | mục | mức | mã ô` vào %s/soat_mat.jsonl (bỏ dòng TỔNG)" % di,
               "Python (khi xong): chay_di.py %s k4 xong -> gộp do/*.json (mọi <shot>.json, .sang.json, .quet.json; thiếu đo shot nào thì DỪNG) + soat_mat.jsonl; "
               "còn lỗi và còn vòng sửa thì mở VÒNG SỬA K4 (loi_can_sua.jsonl, KHÔNG khép đồng hồ K4), sửa xong quét + soát lại rồi chạy lại k4 xong; "
               "hết vòng thì phần còn lại vào no.jsonl rồi khép" % tap] + MAY_CHU,
        "k5": ["K5 quay seek -> ghep.py -> bàn giao.",
               "Bật máy chụp seek (thư mục ra %s/khung, dừng cái chụp lưới trước): python -I -X utf8 tools/v32di/direct/chup_nhanh.py %s/khung --key DI_%s --seek --cong 8895 --crop <x0,y0,x1,y1> --xoay 90" % (di, di, ten),
               "Luau Studio: local Q = _G.DF_NAP(\"tools/v32di/direct/quay.luau\"); Q.quay({ dat = E.dat, t0 = 0, t1 = %g, fps = %g, cong = 8895, nguon = {...} })  "
               "(t1 = dai_s của tap.json, fps = q6_fps; nguon = đúng danh sách file đã nạp, không đưa khoá giả)" % (dai, fps),
               "Phụ đề: chay_di.py %s phu_de (từ cau.json + loi.txt) hoặc để k5 xong tự sinh" % tap,
               "Python (khi xong): chay_di.py %s k5 xong -> ghep.py kiem (lệch thoát 2: DỪNG, không ghép) -> phu-de -> ghep -> ffprobe (%g fps, âm lệch <= %g ms) -> ban_giao.md" % (tap, fps, am)] + MAY_CHU,
    }
    return "\n".join([nap] + L[khoi]) if khoi in ("k0", "k2", "k3", "k4", "k5") else "\n".join(L[khoi])


# ---------- phần Python từng khối ----------
def py_k1(tap):
    duong = _env("DI_CHON_DT", os.path.join(V32DI, "chon_dong_tac.py"))
    r = _chay_py(duong, tap)
    sys.stdout.write(r.stdout)
    sys.stderr.write(r.stderr)
    kdat = os.path.join(_di(tap), "k1_dat.json")
    if r.returncode != 0:
        print("DỪNG K1: chon_dong_tac thoát %d (còn id động tác hỏng). Sửa ô hành động rồi chạy lại." % r.returncode)
        return 1
    if _bo_cong_k1():
        return 0
    if os.path.exists(kdat):
        os.remove(kdat)
    rk = _chay_py(os.path.join(V32DI, "kiem_k1.py"), tap)
    sys.stdout.write(rk.stdout)
    sys.stderr.write(rk.stderr)
    if rk.returncode == 3:
        print("DỪNG K1: thiếu lune 0.11.1 (không phải lỗi shot.luau). Cài/đặt LUNE rồi chạy lại.")
        return 1
    if rk.returncode != 0:
        print("DỪNG K1: kiem_k1 còn lỗi CHẶN (di/k1_kiem.json). Sửa shot.luau rồi chạy lại.")
        return 1
    with open(kdat, "w", encoding="utf-8") as f:
        json.dump({"sha1": _sha1_shot(tap), "luc": bay_gio().isoformat()}, f, ensure_ascii=False)
    _sinh_may(tap)
    return 0


def _sinh_may(tap):
    """T24.4: sau khi kiem_k1 đạt, sinh di/may_sinh.luau từ shot.may_mau. Lỗi chỉ in cảnh báo, không làm hỏng k1 xong."""
    bo_f = os.path.join(_di(tap), "may_bo.json")
    try:
        r = _chay_py(os.path.join(V32DI, "sinh_may.py"), tap, "--bo-qua", bo_f)
        sys.stdout.write(r.stdout)
        if r.returncode != 0:
            print("BÁO sinh_may thoát %d (bỏ qua, k1 vẫn đạt): %s" % (r.returncode, (r.stderr or "").strip()[-200:]))
        else:
            _ghi_k1_23(tap, bo_f)
    except Exception as e:  # noqa
        print("BÁO sinh_may lỗi (bỏ qua, k1 vẫn đạt): %s: %s" % (type(e).__name__, e))


def _ghi_k1_23(tap, bo_f):
    """T24.7: shot sinh_may bỏ -> mục BAO K1-23 vào di/k1_kiem.json (không đổi dat, không đổi mã thoát); xoá file tạm."""
    try:
        with open(bo_f, encoding="utf-8") as f:
            bo = json.load(f)
        os.remove(bo_f)
        if not isinstance(bo, list) or not bo:
            return
        kj = os.path.join(_di(tap), "k1_kiem.json")
        with open(kj, encoding="utf-8") as f:
            j = json.load(f)
        for b in bo:
            m = {"ma": "K1-23", "muc": "BAO", "shot": b.get("shot", ""), "mo_ta": "sinh máy bỏ shot %s: %s" % (b.get("shot", ""), b.get("ly_do", ""))}
            j.setdefault("loi", []).append(m)
            print("BÁO K1-23 %s: %s" % (m["shot"], m["mo_ta"]))
        with open(kj, "w", encoding="utf-8") as f:
            json.dump(j, f, ensure_ascii=False, indent=1)
    except (OSError, ValueError, AttributeError) as e:
        print("BÁO không ghi được K1-23 (bỏ qua): %s: %s" % (type(e).__name__, e))
        try:
            os.remove(bo_f)
        except OSError:
            pass


def _bo_cong_k1():
    return os.environ.get("DI_BO_CONG_K1") == "1"


def _sha1_shot(tap):
    try:
        with open(os.path.join(tap, "di", "shot.luau"), "rb") as f:
            return hashlib.sha1(f.read()).hexdigest()
    except OSError:
        return None


def cong_k1(tap):
    """Cổng K2..K5 bat: k1_dat.json phải có và sha1 khớp shot.luau hiện tại. Trả True nếu qua."""
    if _bo_cong_k1():
        return True
    try:
        with open(os.path.join(tap, "di", "k1_dat.json"), encoding="utf-8") as f:
            d = json.load(f)
        sha = d.get("sha1") if isinstance(d, dict) else None
    except (OSError, ValueError):
        sha = None
    return sha is not None and sha == _sha1_shot(tap)


def py_k1_khung(tap):
    """k1 khung: sinh di/shot.luau khung từ cau.json (kiem_k1.sinh_khung). Có rồi thì không ghi đè."""
    di = _di(tap)
    sl = os.path.join(di, "shot.luau")
    if os.path.exists(sl):
        print("DỪNG: đã có shot.luau, không ghi đè (%s)" % sl)
        return 1
    try:
        with open(os.path.join(di, "cau.json"), encoding="utf-8") as f:
            cau = json.load(f)
    except (OSError, ValueError):
        cau = None
    sys.path.insert(0, V32DI)
    import kiem_k1
    ng = {k: _ng(k, v) for k, v in kiem_k1.NG_MAC_DINH.items()}
    try:
        txt = kiem_k1.sinh_khung(cau, kiem_k1._dai_s(tap, None, cau), ng)
    except (ValueError, TypeError) as e:
        print("DỪNG: %s" % e)
        return 1
    with open(sl, "w", encoding="utf-8", newline="") as f:
        f.write(txt)
    print("K1 khung: ghi %s (%d shot). Điền phiếu rồi chạy k1 xong." % (sl, txt.count('{ id = "S')))
    return 0


def _so_muc(v):
    """'3', 3, '3 thấy mặt' -> 3"""
    if isinstance(v, int):
        return v
    s = str(v).strip().split()[0] if str(v).strip() else ""
    return int(s) if s.isdigit() else 0


def _ma_o_moi(tap):
    """ma_o.json của lưới mới nhất: luoi/v<N>/ma_o.json có N lớn nhất; không có bản vN thì luoi/ma_o.json; không có gì thì None.
    (Bài học thử 3: sang lưới v2 mà cổng vẫn đọc ma_o gốc của v1 -> 29 dòng phiếu bị tính CHƯA SOÁT.)"""
    luoi = os.path.join(tap, "di", "luoi")
    ds = []
    if os.path.isdir(luoi):
        for ten in os.listdir(luoi):
            m = re.fullmatch(r"v(\d+)", ten)
            if m and os.path.exists(os.path.join(luoi, ten, "ma_o.json")):
                ds.append((int(m.group(1)), os.path.join(luoi, ten, "ma_o.json")))
    if ds:
        return max(ds)[1]
    goc = os.path.join(luoi, "ma_o.json")
    return goc if os.path.exists(goc) else None


def _doc_soat(tap):
    """Đọc soat_mat.jsonl: mỗi dòng là JSON {shot, muc, mucdo, ma_o, mo_ta?} hoặc dòng `shot | mục | mức | mã ô`.
    Nếu có luoi/ma_o.json thì kiểm bằng luoi_di.doc_soat; dòng sai = CHƯA SOÁT (bỏ, in ra)."""
    p = os.path.join(tap, "di", "soat_mat.jsonl")
    if not os.path.exists(p):
        return [], []
    ma_o = None
    pm = _ma_o_moi(tap)
    if pm:
        ma_o = json.load(open(pm, encoding="utf-8"))
        sys.path.insert(0, V32DI)
        import luoi_di
    ds, chua = [], []
    for dong in open(p, encoding="utf-8"):
        dong = dong.strip()
        if not dong or dong.upper().startswith("TỔNG"):  # dòng tổng kết của brief soat_mat.md không phải phiếu
            continue
        if dong.startswith("{"):
            d = json.loads(dong)
            thang = "%s | %s | %s | %s" % (d.get("shot"), d.get("muc"), d.get("mucdo"), d.get("ma_o"))
        else:
            c = [x.strip() for x in dong.split("|")]
            if len(c) != 4:
                chua.append(dong)
                continue
            d = {"shot": c[0], "muc": c[1], "mucdo": c[2], "ma_o": c[3]}
            thang = dong
        if ma_o is not None and not luoi_di.doc_soat(thang, ma_o):
            chua.append(dong)
            continue
        ds.append({"shot": d["shot"], "giay": d.get("giay"), "muc": _so_muc(d["muc"]), "mucdo": d["mucdo"],
                   "nguon": "soat", "ma_o": d.get("ma_o"), "mo_ta": d.get("mo_ta", "")})
    return ds, chua


def _doc_do(tap):
    """Đọc mọi do/*.json (<shot>.json máy A, .sang.json máy S, .quet.json K.quet/F2). Mỗi file là LIST bản ghi.
    Dạng cũ {tap, shot, ket:[...]} vẫn đọc, kèm CẢNH BÁO. Trả (danh sách lỗi, danh sách cảnh báo)."""
    ds, canh_bao = [], []
    thu_muc = os.path.join(tap, "di", "do")
    if not os.path.isdir(thu_muc):
        return ds, canh_bao
    for ten in sorted(os.listdir(thu_muc)):
        if not ten.endswith(".json"):
            continue
        d = json.load(open(os.path.join(thu_muc, ten), encoding="utf-8"))
        if isinstance(d, dict):
            canh_bao.append("CẢNH BÁO: do/%s dạng cũ {ket:[...]}, nên ghi LIST bản ghi {ma, muc, shot, giay, vai, gia_tri, nguong, loai}" % ten)
            d = d.get("ket") or []
        for r in d:
            if not isinstance(r, dict) or r.get("dat") is True:
                continue
            ds.append({"shot": r.get("shot"), "giay": r.get("giay"), "muc": MA_SANG_MUC.get(r.get("ma"), 0),
                       "mucdo": MUC_SANG_MUCDO.get(r.get("muc"), "VỪA"), "nguon": "do", "ma": r.get("ma"),
                       "vai": r.get("vai"),
                       "mo_ta": "%s %s đo %s, ngưỡng %s" % (r.get("ma"), r.get("vai", ""), r.get("gia_tri"), r.get("nguong"))})
    return ds, canh_bao


def _shot_trong_luau(tap):
    """Danh sách id shot trong <tập>/di/shot.luau (theo thứ tự); không có file thì None."""
    p = os.path.join(tap, "di", "shot.luau")
    if not os.path.exists(p):
        return None
    txt = open(p, encoding="utf-8").read()
    return list(dict.fromkeys(re.findall(r'\bid\s*=\s*"([^"]+)"\s*,\s*t0\b', txt)))


def _shot_chua_do(tap):
    """Shot có trong shot.luau mà chưa có do/<shot>.json (máy A)."""
    ds = _shot_trong_luau(tap)
    if not ds:
        return []
    thu_muc = os.path.join(tap, "di", "do")
    return [x for x in ds if not os.path.exists(os.path.join(thu_muc, x + ".json"))]


def _khoa_xep(d):
    nang = d["mucdo"] == "NẶNG"
    nhom = 0 if nang and d["muc"] in MUC_DAU else 1 if nang else 2 if d["mucdo"] == "VỪA" else 3
    return (nhom, d["muc"], str(d["shot"]), d.get("giay") or 0)


def py_k4(tap):
    di = _di(tap)
    # T10: cổng kiểm mã mặt -> ảnh trên vai thật (tools/v32di/kiem_mat.py); T9 mặt không đổi theo mã mà không ai thấy
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    import kiem_mat
    if kiem_mat.xong(pathlib.Path(tap)) != 0:
        print("DỪNG K4: chưa qua kiểm mặt (kiem_mat.py <tập> ds -> chụp kiem_mat.luau -> luoi_di -> cham-ab ghi phieu.jsonl -> kiem_mat.py <tập> xong).")
        return 1
    thieu = _shot_chua_do(tap)
    if thieu:
        for x in thieu:
            print("chưa đo shot %s (thiếu do/%s.json của máy A)" % (x, x))
        print("DỪNG K4: chưa đo %d shot, không coi là sạch. Chạy A.do_shot cho các shot trên rồi k4 xong lại." % len(thieu))
        return 1
    loi, canh_bao = _doc_do(tap)
    for c in canh_bao:
        print(c)
    if _shot_trong_luau(tap) is None:
        print("CẢNH BÁO: không có di/shot.luau, không kiểm được shot nào chưa đo")
    if not os.path.exists(os.path.join(di, "luoi", "ma_o.json")) and os.path.exists(os.path.join(di, "soat_mat.jsonl")):
        print("CẢNH BÁO: không có luoi/ma_o.json: không kiểm được mã ô của soat_mat.jsonl")
    soat, chua = _doc_soat(tap)
    loi += [d for d in soat if d["mucdo"] in ("NẶNG", "VỪA")]
    loi.sort(key=_khoa_xep)
    n_nang = sum(1 for d in loi if d["mucdo"] == "NẶNG")
    n_vua = sum(1 for d in loi if d["mucdo"] == "VỪA")
    for c in chua:
        print("CHƯA SOÁT (dòng sai hoặc mã ô không khớp lưới): " + c)
    dat = n_nang == 0 and n_vua <= _ng("phieu_vua_toi_da", PHIEU_VUA_TOI_DA) and not chua
    print("K4: %d NẶNG, %d VỪA, %d dòng chưa soát -> %s" % (n_nang, n_vua, len(chua), "ĐẠT" if dat else "CHƯA ĐẠT"))
    pv = os.path.join(di, "vong_sua.json")
    vs = json.load(open(pv, encoding="utf-8")) if os.path.exists(pv) else {}
    da_sua = vs.get("da_sua", 0)
    toi_da = vong_sua_toi_da()
    if not dat and da_sua < toi_da:
        _ghi_jsonl(os.path.join(di, "loi_can_sua.jsonl"), [d for d in loi if d["mucdo"] != "NHẸ"])
        json.dump({"da_sua": da_sua + 1, "dang_mo": True}, open(pv, "w", encoding="utf-8"))
        shots = sorted({str(d["shot"]) for d in loi if d["mucdo"] != "NHẸ"})
        print("MỞ VÒNG SỬA %d/%d: sửa shot bẩn %s và shot kề (xem loi_can_sua.jsonl); đo lại (A.do_shot, K.quet) và soát lại các shot đã sửa "
              "rồi chạy lại k4 xong. Đồng hồ K4 vẫn chạy." % (da_sua + 1, toi_da, ", ".join(shots)))
        return VONG_MO
    if vs.get("dang_mo"):
        json.dump({"da_sua": da_sua}, open(pv, "w", encoding="utf-8"))
    _ghi_jsonl(os.path.join(di, "no.jsonl"), loi)
    if dat:
        print("Phiếu đạt. Nợ còn %d mục (VỪA, NHẸ) ghi vào no.jsonl." % len(loi))
    else:
        print("Hết %d vòng sửa: không mở vòng 2. %d lỗi còn lại ghi vào no.jsonl (NẶNG mục 1, 3 đứng đầu), không chặn quay." % (
            toi_da, len(loi)))
    return 0


def _ffprobe_kiem(mp4):
    """Trả (danh sách lỗi, ghi chú)."""
    ffp = _env("DI_FFPROBE", "ffprobe")
    r = _chay_py(ffp, "-v", "error", "-show_entries", "stream=codec_type,r_frame_rate,duration", "-of", "json", mp4)
    if r.returncode != 0:
        return ["ffprobe thoát %d: %s" % (r.returncode, r.stderr[-200:])], ""
    st = json.loads(r.stdout).get("streams", [])
    loi, ghi = [], []
    v = next((s for s in st if s.get("codec_type") == "video"), None)
    a = next((s for s in st if s.get("codec_type") == "audio"), None)
    if not v:
        return ["MP4 không có luồng hình"], ""
    n, _, m = v["r_frame_rate"].partition("/")
    fps = float(n) / float(m or 1)
    fps_ng, am_ng = _ng("q6_fps"), _ng("q6_am_ms")
    ghi.append("fps %g" % fps)
    if abs(fps - fps_ng) > 1e-6:
        loi.append("fps %g khác %g" % (fps, fps_ng))
    if not a:
        loi.append("MP4 không có luồng tiếng")
    elif v.get("duration") and a.get("duration"):
        lech = abs(float(a["duration"]) - float(v["duration"])) * 1000
        ghi.append("âm lệch %.0f ms" % lech)
        if lech > am_ng:
            loi.append("âm lệch %.0f ms > %g ms" % (lech, am_ng))
    return loi, ", ".join(ghi)


def _ban_giao(tap, mp4, kiem_loi, ghi_chu):
    di = os.path.join(tap, "di")
    no = _doc_jsonl(os.path.join(di, "no.jsonl"))
    gio = _gio_theo_khoi(tap)
    ten = os.path.basename(os.path.abspath(tap))
    L = ["# Bàn giao %s (V3.2_Di)" % ten, ""]
    L.append("## Nợ (%d mục, NẶNG mục 1 và 3 đứng đầu)" % len(no))
    L.append("")
    if no:
        L += ["| # | Shot | Giây | Mục | Mức | Nguồn | Mô tả |", "|---|---|---|---|---|---|---|"]
        for i, d in enumerate(no, 1):
            L.append("| %d | %s | %s | %s | %s | %s | %s |" % (
                i, d["shot"], d.get("giay") if d.get("giay") is not None else "", d["muc"], d["mucdo"],
                d.get("nguon", ""), (d.get("mo_ta") or d.get("ma") or "").replace("|", "/")))
    elif os.path.exists(os.path.join(di, "no.jsonl")):
        L.append("Không còn nợ.")
    else:
        L.append("Chưa có no.jsonl: k4 chưa chạy xong.")
    L += ["", "## Giờ theo khối", "", "| Khối | Phút | Ngân sách | Ghi chú |", "|---|---|---|---|"]
    tong = 0
    for k in KHOI:
        p = gio.get(k)
        if p is None:
            L.append("| %s | - | %d | chưa chạy |" % (k.upper(), NGAN_SACH[k]))
            continue
        tong += p
        L.append("| %s | %g | %d | %s |" % (k.upper(), p, NGAN_SACH[k],
                                              "VƯỢT" if p > NGAN_SACH[k] * (1 + VUOT_TY_LE) else ""))
    L.append("| Tổng | %g | %d | |" % (tong, sum(NGAN_SACH.values())))
    L += ["", "## MP4", "", "- Đường dẫn: `%s`" % mp4.replace("\\", "/"),
          "- ffprobe: %s" % (ghi_chu or "không đo được")]
    if kiem_loi:
        L += ["- LỖI ffprobe: " + "; ".join(kiem_loi)]
    else:
        L += ["- ffprobe đạt: %g fps, âm lệch <= %g ms" % (_ng("q6_fps"), _ng("q6_am_ms"))]
    p = os.path.join(di, "ban_giao.md")
    open(p, "w", encoding="utf-8").write("\n".join(L) + "\n")
    return p


def py_phu_de(tap):
    """di/cau.json (gio_cau.py: [{cau,t0,t1}]) + di/loi.txt (mỗi câu một dòng, theo thứ tự câu)
    -> di/cau_phu_de.json = [[t0, t1, "lời"]] (dạng ghep.py phu-de cần). Số dòng lời phải bằng số câu."""
    di = _di(tap)
    pc, pl = os.path.join(di, "cau.json"), os.path.join(di, "loi.txt")
    for f, cach in ((pc, "python -I -X utf8 tools/v32di/gio_cau.py <tập>/di/giong.mp3 <tập>/di/cau.json"),
                    (pl, "viết mỗi câu một dòng, đúng thứ tự câu của cau.json (\"cụm / *từ đỏ*\")")):
        if not os.path.exists(f):
            print("DỪNG phu_de: thiếu %s (%s)" % (f, cach))
            return 1
    cau = json.load(open(pc, encoding="utf-8"))
    loi = [x.strip() for x in open(pl, encoding="utf-8").read().splitlines() if x.strip()]
    if len(loi) != len(cau):
        print("DỪNG phu_de: loi.txt có %d dòng nhưng cau.json có %d câu (mỗi câu đúng một dòng)" % (len(loi), len(cau)))
        return 1
    ra = [[c["t0"], c["t1"], t] for c, t in zip(sorted(cau, key=lambda c: c["cau"]), loi)]
    with open(os.path.join(di, "cau_phu_de.json"), "w", encoding="utf-8") as f:
        json.dump(ra, f, ensure_ascii=False, indent=1)
    print("phu_de: %d câu -> %s" % (len(ra), os.path.join(di, "cau_phu_de.json")))
    return 0


def py_k5(tap):
    di = _di(tap)
    ghep = _env("DI_GHEP", os.path.join(V32DI, "direct", "ghep.py"))
    khung = os.path.join(di, "khung")
    r = _chay_py(ghep, "kiem", khung, "--goc", GOC)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        print("DỪNG K5: ghep.py kiem thoát %d (manifest lệch / quay chưa xong). KHÔNG ghép. Quay lại bằng bản mã đã nạp rồi chạy lại." % r.returncode)
        return r.returncode
    tj = os.path.join(tap, "tap.json")
    cfg = json.load(open(tj, encoding="utf-8")) if os.path.exists(tj) else {}
    dai = str(cfg.get("dai_s", 30))
    giong = cfg.get("giong")
    giong = os.path.join(GOC, giong) if giong and not os.path.isabs(giong) else (giong or os.path.join(di, "giong.mp3"))
    cau = os.path.join(di, "cau_phu_de.json")
    if not os.path.exists(cau) and os.path.exists(os.path.join(di, "cau.json")):
        if py_phu_de(tap) != 0:
            return 1
    for f in (cau, giong):
        if not os.path.exists(f):
            print("DỪNG K5: thiếu " + f)
            return 1
    ass = os.path.join(di, "phu_de.ass")
    mp4 = os.path.join(di, "phim.mp4")
    r = _chay_py(ghep, "phu-de", cau, ass, "--dai", dai)
    sys.stdout.write(r.stdout)
    if r.returncode != 0:
        print("DỪNG K5: phu-de thoát %d: %s" % (r.returncode, r.stderr[-300:]))
        return r.returncode
    args = ["ghep", khung, mp4, "--am", giong, "--ass", ass, "--dai", dai, "--goc", GOC]
    pc = os.path.join(di, "crop.txt")
    if os.path.exists(pc):
        args += ["--crop", open(pc, encoding="utf-8").read().strip()]
    r = _chay_py(ghep, *args)
    sys.stdout.write(r.stdout)
    if r.returncode != 0 or not os.path.exists(mp4):
        print("DỪNG K5: ghep thoát %d: %s" % (r.returncode, r.stderr[-300:]))
        return r.returncode or 1
    kiem_loi, ghi_chu = _ffprobe_kiem(mp4)
    return kiem_loi, ghi_chu, mp4


PY = {"k1": py_k1, "k4": py_k4}


# ---------- trạng thái ----------
def trang_thai(tap):
    xong = set(_gio_theo_khoi(tap))
    dang = None
    pd = os.path.join(tap, "di", "gio_dang.json")
    if os.path.exists(pd):
        dang = json.load(open(pd, encoding="utf-8")).get("khoi")
    pv = os.path.join(tap, "di", "vong_sua.json")
    vong_mo = os.path.exists(pv) and json.load(open(pv, encoding="utf-8")).get("dang_mo")
    for k in KHOI:
        if k not in xong:
            if dang:
                print("ĐANG CHẠY: %s (chưa xong)" % dang)
            if k == "k4" and vong_mo:
                print("ĐANG Ở vòng sửa K4: sửa shot bẩn trong di/loi_can_sua.jsonl, đo lại + soát lại, rồi chạy lại k4 xong (chưa sang K5).")
            print("KẾ TIẾP: %s" % k)
            print(huong_dan(tap, k))
            return 0
    print("XONG cả 6 khối. Đọc %s" % os.path.join(tap, "di", "ban_giao.md"))
    return 0


VIENEU_PY = os.environ.get("VIENEU_PY", "")  # devtool tuỳ chọn: đặt VIENEU_PY = python của venv có vieneu (gói GitHub không kèm)
VIENEU_HF = os.environ.get("VIENEU_HF", "")  # HF_HOME của VieNeu (tuỳ chọn)


def py_giong(tap, them):
    """Lồng tiếng VieNeu: gọi tools/v32di/giong_di.py bằng venv VieNeu, rồi ghi tap.json (giong, giong_nguon)."""
    if not VIENEU_PY or not os.path.exists(VIENEU_PY):
        print("DỪNG giong: không thấy python VieNeu (%s); VieNeu chỉ là devtool, K0 chính thức dùng `k0 kich_ban <tập_v42>`. Đặt biến VIENEU_PY nếu cần." % (VIENEU_PY or "VIENEU_PY chưa đặt"))
        return 1
    di = os.path.join(tap, "di")
    if not os.path.exists(os.path.join(di, "loi.txt")):
        print("DỪNG giong: thiếu %s/loi.txt (mỗi câu một dòng)" % di)
        return 1
    env = dict(os.environ, HF_HUB_OFFLINE="1", PYTHONIOENCODING="utf-8")
    if VIENEU_HF:
        env["HF_HOME"] = VIENEU_HF
    goc = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
    r = subprocess.run([VIENEU_PY, "-X", "utf8", os.path.join(goc, "tools", "v32di", "giong_di.py"), tap] + list(them), env=env)
    if r.returncode != 0:
        return r.returncode
    tj = os.path.join(tap, "tap.json")
    cfg = {}
    if os.path.exists(tj):
        with open(tj, encoding="utf-8") as f:
            cfg = json.load(f)
    cfg["giong"] = tap.replace("\\", "/").rstrip("/") + "/di/giong.mp3"
    cfg["giong_nguon"] = "vieneu"
    with open(tj, "w", encoding="utf-8") as f:
        json.dump(cfg, f, ensure_ascii=False, indent=1)
    print("giong: tap.json giong = %s (vieneu). Bước kế: chia shot theo di/cau.json rồi K1." % cfg["giong"])
    return 0


def py_dev_gio_cau(tap):
    """dev gio_cau: gio_cau.py <tập>/di/giong.mp3 -> <tập>/di/cau.json (mp3 có sẵn, không VieNeu)."""
    di = os.path.join(tap, "di")
    mp3 = os.path.join(di, "giong.mp3")
    if not os.path.exists(mp3):
        print("DỪNG dev gio_cau: thiếu %s" % mp3)
        return 1
    r = _chay_py(os.path.join(V32DI, "gio_cau.py"), mp3, os.path.join(di, "cau.json"))
    print((r.stdout + r.stderr).strip())
    return r.returncode


def py_k0_kich_ban(tap, them):
    """k0 kich_ban <tập_v42> [--cat a b] [--ghi_de]: gọi nap_kich_ban.main, thành công thì khép đồng hồ k0."""
    if not them or them[0].startswith("--"):
        print("DỪNG k0 kich_ban: thiếu <tập_v42> (chay_di.py <tập> k0 kich_ban <tập_v42> [--cat a b] [--ghi_de])")
        return 2
    import importlib.util
    spec = importlib.util.spec_from_file_location("nap_kich_ban", os.path.join(V32DI, "nap_kich_ban.py"))
    nkb = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(nkb)
    gd = os.path.join(tap, "di", "gio_dang.json")
    cu = None
    if os.path.exists(gd):
        with open(gd, "rb") as f:
            cu = f.read()
    _bat(tap, "k0")

    def tra_lai():
        if cu is not None:
            with open(gd, "wb") as f:
                f.write(cu)
        elif os.path.exists(gd):
            os.remove(gd)

    try:
        rc = nkb.main([tap] + list(them))
    except SystemExit as e:  # argparse: tham số sai
        tra_lai()
        return e.code if isinstance(e.code, int) and e.code != 0 else 2
    except BaseException:
        tra_lai()
        raise
    if rc != 0:
        tra_lai()
        return rc
    _khep(tap, "k0")
    if cu is not None:  # đồng hồ khối khác đang mở thì giữ nguyên
        try:
            khac = json.loads(cu.decode("utf-8")).get("khoi") != "k0"
        except (ValueError, AttributeError):
            khac = False
        if khac:
            tra_lai()
    return 0


def main(argv):
    if len(argv) < 3 or argv[2] not in KHOI + ["trang_thai", "phu_de", "giong", "dev"]:
        print(__doc__)
        return 2
    tap, khoi = argv[1], argv[2]
    hanh = argv[3] if len(argv) > 3 else None
    if khoi == "trang_thai":
        return trang_thai(tap)
    if khoi == "phu_de":
        return py_phu_de(tap)
    if khoi == "giong":
        print("giong đã chuyển sang `dev giong` (devtool); đường chính là `k0 kich_ban <tập_v42>`.")
        return py_giong(tap, argv[3:])
    if khoi == "dev":
        if hanh == "giong":
            return py_giong(tap, argv[4:])
        if hanh == "gio_cau":
            return py_dev_gio_cau(tap)
        print("dev: lệnh con là giong | gio_cau")
        return 2
    if khoi == "k0" and hanh == "kich_ban":
        return py_k0_kich_ban(tap, argv[4:])
    if hanh is None:
        if khoi == "k1" and not os.path.exists(os.path.join(tap, "di", "gio_dang.json")):
            _bat(tap, "k1")
        print(huong_dan(tap, khoi))
        return 0
    if khoi == "k1" and hanh == "khung":
        return py_k1_khung(tap)
    if hanh == "bat":
        if khoi in ("k2", "k3", "k4", "k5") and not cong_k1(tap):
            print("DỪNG: K1 chưa đạt hoặc shot.luau đã đổi, chạy lại k1 xong")
            return 1
        _bat(tap, khoi)
        print("BẮT ĐẦU %s lúc %s (ngân sách %d phút)" % (khoi.upper(), bay_gio().isoformat(), NGAN_SACH[khoi]))
        print(huong_dan(tap, khoi))
        return 0
    if hanh != "xong":
        print(__doc__)
        return 2
    if khoi in ("k2", "k3", "k4", "k5") and not cong_k1(tap):
        print("DỪNG: K1 chưa đạt hoặc shot.luau đã đổi, chạy lại k1 xong")
        return 1
    if khoi == "k5":
        kq = py_k5(tap)
        if isinstance(kq, int):
            return kq
        kiem_loi, ghi_chu, mp4 = kq
        _khep(tap, "k5")
        bg = _ban_giao(tap, mp4, kiem_loi, ghi_chu)
        print("BÀN GIAO: " + bg)
        if kiem_loi:
            print("ffprobe LỖI: " + "; ".join(kiem_loi))
            return 1
        return 0
    rc = PY[khoi](tap) if khoi in PY else 0
    if rc == VONG_MO:  # vừa mở vòng sửa K4: giữ đồng hồ, chưa sang K5
        return 0
    if rc != 0:
        return rc
    _khep(tap, khoi)
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv))
