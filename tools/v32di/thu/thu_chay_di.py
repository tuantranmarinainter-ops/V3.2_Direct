"""Phép thử chay_di.py (V3.2_Di T7): giờ khối, nợ, vòng sửa, ghép.
Chạy: python -I -X utf8 tools/v32di/thu/thu_chay_di.py  (thoát 0 = đạt)
Không phụ thuộc chon_dong_tac.py của T4: dùng bản giả qua DI_CHON_DT; ghep.py giả qua DI_GHEP.
Thư mục tập là thư mục tạm, không ghi vào repo."""
import json
import os
import shutil
import subprocess
import sys
import tempfile

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CHAY = os.path.join(GOC, "chay_di.py")

def thu_k4_huong_dan_phat_vfx():
    """T24.6 (E): huong_dan k4 có dòng gọi phat_vfx + nhắc tach_kho_vfx.py trước nếu thiếu kho_vfx_luau."""
    loi = []
    sys.path.insert(0, GOC)
    import chay_di
    t = chay_di.huong_dan("tap_x", "k4")
    for can in ("phat_vfx.luau", "tach_kho_vfx.py", "kho_vfx_luau", "P.lich", "P.mo"):
        if can not in t:
            loi.append("huong_dan k4 thiếu %r" % can)
    if t.find("tach_kho_vfx.py") > t.find("P.mo") >= 0:
        loi.append("tach_kho_vfx.py phải đứng trước P.mo")
    return loi


def thu_phat_vfx_khong_do_ra_workspace_goc():
    """T24.6 (D): phat_vfx.luau không được rơi về workspace khi thiếu DI_<tap>; phải ghi loi."""
    loi = []
    src = open(os.path.join(GOC, "phat_vfx.luau"), encoding="utf-8").read()
    if "DI_CF or workspace" in src:
        loi.append("còn `DI_CF or workspace`: hạt đổ ra workspace gốc")
    if "không có workspace.DI_" not in src:
        loi.append("thiếu thông báo loi 'không có workspace.DI_<tap>'")
    return loi


def thu_k1_23_sinh_may_bo_shot():
    """T24.7 (I2): _sinh_may ghi mục BAO K1-23 'sinh máy bỏ shot X: lý do' vào di/k1_kiem.json, không đổi dat."""
    loi = []
    sys.path.insert(0, GOC)
    import chay_di, io, contextlib, shutil as sh, tempfile as tf
    tmp = tf.mkdtemp()
    try:
        tap = os.path.join(tmp, "tap")
        sh.copytree(os.path.join(GOC, "thu", "tap_sinh_may"), tap)
        kj = os.path.join(tap, "di", "k1_kiem.json")
        json.dump({"dat": True, "loi": [{"ma": "K1-11", "muc": "BAO", "shot": "", "mo_ta": "cũ"}]}, open(kj, "w", encoding="utf-8"))
        with contextlib.redirect_stdout(io.StringIO()) as o:
            chay_di._sinh_may(tap)
        j = json.load(open(kj, encoding="utf-8"))
        k23 = [l for l in j["loi"] if l["ma"] == "K1-23"]
        if j["dat"] is not True:
            loi.append("K1-23 làm đổi dat: %r" % j["dat"])
        if not any(l["ma"] == "K1-11" for l in j["loi"]):
            loi.append("mất mục lỗi cũ trong k1_kiem.json")
        if not ({"S07", "S08", "S09"} <= {l["shot"] for l in k23}) or any(l["muc"] != "BAO" or "sinh máy bỏ shot %s:" % l["shot"] not in l["mo_ta"] for l in k23):
            loi.append("thiếu/sai K1-23: %r" % k23)
        if "K1-23" not in o.getvalue():
            loi.append("không in dòng BÁO K1-23")
        if os.path.exists(os.path.join(tap, "di", "may_bo.json")):
            loi.append("để lại may_bo.json")
    finally:
        sh.rmtree(tmp, ignore_errors=True)
    return loi


def thu_phat_vfx_neo_theo_gio():
    """T24.7 (I3): neo hạt tính tại d.tu (E.dat), vai vắng thì bỏ, p3 vat tính lại theo giờ, p1 neo Attachment bám vai (kiểm văn bản nguồn)."""
    loi = []
    src = open(os.path.join(GOC, "phat_vfx.luau"), encoding="utf-8").read()
    for can, ly in (("E.dat(", "gọi E.dat(d.tu) trước khi lấy CFrame"), ("E.shot_tai(", "kiểm vai vắng mặt tại d.tu"),
                    ("vắng mặt", "ghi loi vai vắng mặt"), ('Instance.new("Attachment")', "p1 neo Attachment bám vai"),
                    ("R._gio", "p3 vat dùng giờ chạy hiện tại"), ('gan == "khung"', "neo khung không cần vai")):
        if can not in src:
            loi.append("phat_vfx.luau thiếu: %s (%s)" % (can, ly))
    if "vai_cua[" in src:
        loi.append("còn vai_cua[...] (CFrame tĩnh lúc M.mo) cho p3")
    return loi


GHEP_GIA = r'''
import os, subprocess, sys
log = os.environ["FAKE_LOG"]
with open(log, "a", encoding="utf-8") as f:
    f.write(" ".join(sys.argv[1:]) + "\n")
lenh = sys.argv[1]
if lenh == "kiem":
    sys.exit(int(os.environ.get("FAKE_KIEM", "0")))
if lenh == "phu-de":
    open(sys.argv[3], "w", encoding="utf-8").write("ass")
    sys.exit(0)
if lenh == "ghep":
    ra = sys.argv[3]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error",
        "-f", "lavfi", "-i", "color=c=black:s=64x64:r=24:d=2",
        "-f", "lavfi", "-i", "sine=frequency=440:duration=2",
        "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24", "-c:a", "aac",
        "-t", "2", ra], check=True)
    sys.exit(0)
'''

CHON_GIA = r'''
import os, sys
sys.exit(int(os.environ.get("FAKE_CHON", "0")))
'''


class Moi:
    def __init__(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.tap = os.path.join(self.tmp.name, "tap_thu")
        os.makedirs(os.path.join(self.tap, "di", "do"))
        os.makedirs(os.path.join(self.tap, "di", "khung"))
        self.ghep = os.path.join(self.tmp.name, "ghep_gia.py")
        self.chon = os.path.join(self.tmp.name, "chon_gia.py")
        self.log = os.path.join(self.tmp.name, "ghep_log.txt")
        open(self.ghep, "w", encoding="utf-8").write(GHEP_GIA)
        open(self.chon, "w", encoding="utf-8").write(CHON_GIA)
        self.di = os.path.join(self.tap, "di")
        open(os.path.join(self.di, "cau_phu_de.json"), "w", encoding="utf-8").write("[]")
        open(os.path.join(self.di, "giong.mp3"), "wb").write(b"x")
        self.dung_kiem_mat()

    def dung_kiem_mat(self):
        """Cổng kiem_mat (T10): ds.json rỗng = không cặp vai-mã nào cần soát -> kiem_mat.xong ĐẠT."""
        km = os.path.join(self.di, "kiem_mat")
        os.makedirs(km, exist_ok=True)
        open(os.path.join(km, "ds.json"), "w", encoding="utf-8").write("[]")

    def chay(self, *args, **env):
        e = dict(os.environ)
        e.update(DI_GHEP=self.ghep, DI_CHON_DT=self.chon, FAKE_LOG=self.log, DI_BO_CONG_K1="1")
        e.update({k: str(v) for k, v in env.items()})
        return subprocess.run([sys.executable, "-I", "-X", "utf8", CHAY, self.tap, *args],
                              capture_output=True, text=True, encoding="utf-8", env=e)

    def dong(self, ten):
        p = os.path.join(self.di, ten)
        if not os.path.exists(p):
            return []
        return [json.loads(x) for x in open(p, encoding="utf-8") if x.strip()]

    def ghi_soat(self, dong):
        with open(os.path.join(self.di, "soat_mat.jsonl"), "w", encoding="utf-8") as f:
            for d in dong:
                f.write(json.dumps(d, ensure_ascii=False) + "\n")

    def dong_vong(self, n):
        json.dump({"da_sua": n}, open(os.path.join(self.di, "vong_sua.json"), "w"))

    def xong(self):
        self.tmp.cleanup()


def nang(shot, muc, mo_ta="x"):
    return {"shot": shot, "muc": muc, "mucdo": "NẶNG", "ma_o": "a1b2", "mo_ta": mo_ta}


def thu_vuot_ngan_sach():
    loi = []
    m = Moi()
    try:
        r = m.chay("k3", "bat", DI_GIO_GIA="2026-12-08T10:00:00")
        if r.returncode != 0:
            loi.append("k3 bat thoát %d: %s" % (r.returncode, r.stderr[-200:]))
        r = m.chay("k3", "xong", DI_GIO_GIA="2026-12-08T10:30:00")
        g = m.dong("gio.jsonl")
        if "CẢNH BÁO" not in r.stdout:
            loi.append("K3 30 phút không có CẢNH BÁO; stdout=%r" % r.stdout[-200:])
        if not g or g[-1].get("khoi") != "k3" or abs(g[-1].get("phut", -1) - 30) > 0.01:
            loi.append("gio.jsonl sai: %r" % g)
        for k in ("khoi", "bat_dau", "ket_thuc", "phut"):
            if g and k not in g[-1]:
                loi.append("gio.jsonl thiếu khóa " + k)
        # 22 phút (<= 20 * 1,25 = 25) thì không cảnh báo
        m2 = Moi()
        try:
            m2.chay("k3", "bat", DI_GIO_GIA="2026-12-08T10:00:00")
            r = m2.chay("k3", "xong", DI_GIO_GIA="2026-12-08T10:22:00")
            if "CẢNH BÁO" in r.stdout:
                loi.append("K3 22 phút bị cảnh báo nhầm")
        finally:
            m2.xong()
    finally:
        m.xong()
    return loi


def thu_manifest_lech():
    loi = []
    m = Moi()
    try:
        r = m.chay("k5", "xong", FAKE_KIEM=2)
        if r.returncode == 0:
            loi.append("manifest lệch mà k5 thoát 0")
        if os.path.exists(os.path.join(m.di, "phim.mp4")):
            loi.append("manifest lệch mà vẫn có MP4")
        lg = open(m.log, encoding="utf-8").read() if os.path.exists(m.log) else ""
        if "ghep " in lg.replace("kiem", "") and any(x.startswith("ghep") for x in lg.splitlines()):
            loi.append("manifest lệch mà vẫn gọi ghep: %r" % lg)
        if any(x.startswith("phu-de") for x in lg.splitlines()):
            loi.append("manifest lệch mà vẫn gọi phu-de")
    finally:
        m.xong()
    return loi


def thu_k5_dat():
    loi = []
    m = Moi()
    try:
        m.ghi_soat([nang("S01", 3, "mặt tối")])
        m.dong_vong(1)
        m.chay("k4", "xong")
        m.chay("k5", "bat", DI_GIO_GIA="2026-12-08T11:00:00")
        r = m.chay("k5", "xong", DI_GIO_GIA="2026-12-08T11:05:00")
        if r.returncode != 0:
            loi.append("k5 thoát %d: %s %s" % (r.returncode, r.stdout[-300:], r.stderr[-300:]))
        if not os.path.exists(os.path.join(m.di, "phim.mp4")):
            loi.append("không có phim.mp4")
        bg = os.path.join(m.di, "ban_giao.md")
        if not os.path.exists(bg):
            loi.append("không có ban_giao.md")
        else:
            t = open(bg, encoding="utf-8").read()
            i_no, i_gio, i_mp4 = t.find("Nợ"), t.find("Giờ"), t.find("phim.mp4")
            if not (0 <= i_no < i_gio and i_mp4 >= 0):
                loi.append("ban_giao.md thứ tự sai (nợ, giờ, mp4): %d %d %d" % (i_no, i_gio, i_mp4))
            if "mặt tối" not in t:
                loi.append("ban_giao.md thiếu mục nợ")
        lg = [x.split()[0] for x in open(m.log, encoding="utf-8").read().splitlines() if x.strip()]
        if lg != ["kiem", "phu-de", "ghep"]:
            loi.append("thứ tự lệnh ghep.py: %r" % lg)
    finally:
        m.xong()
    return loi


def thu_no_thu_tu():
    loi = []
    m = Moi()
    try:
        m.dong_vong(1)
        m.ghi_soat([nang("S01", 5), nang("S02", 1), nang("S03", 3)])
        # bản đo: F1 chặn (C) -> NẶNG mục 4; A5 báo (B) -> NHẸ mục 2
        json.dump([{"ma": "F1", "muc": "C", "shot": "S04", "giay": 1.0, "vai": "ga", "gia_tri": 10, "nguong": 80}],
                  open(os.path.join(m.di, "do", "S04.json"), "w"))
        json.dump([{"ma": "A5", "muc": "B", "shot": "S05", "giay": 2.0, "vai": "ga", "gia_tri": 0.9, "nguong": 0.45}],
                  open(os.path.join(m.di, "do", "S05.json"), "w"))
        r = m.chay("k4", "xong")
        if r.returncode != 0:
            loi.append("k4 thoát %d: %s" % (r.returncode, r.stderr[-300:]))
        no = m.dong("no.jsonl")
        thu_tu = [d["muc"] for d in no if d["mucdo"] == "NẶNG"]
        if thu_tu != [1, 3, 4, 5]:
            loi.append("thứ tự NẶNG %r, cần [1, 3, 4, 5] (1,3 đứng đầu)" % thu_tu)
        if no and [d["muc"] for d in no][:2] != [1, 3]:
            loi.append("nợ không bắt đầu bằng mục 1, 3: %r" % [d["muc"] for d in no])
        if no and no[-1]["mucdo"] != "NHẸ":
            loi.append("A5 (mức B) phải là NHẸ và đứng cuối nợ: %r" % no[-1])
    finally:
        m.xong()
    return loi


def thu_vong_sua():
    loi = []
    m = Moi()
    try:
        m.ghi_soat([nang("S01", 1)])
        r = m.chay("k4", "xong")
        if r.returncode != 0:
            loi.append("k4 lần 1 thoát %d" % r.returncode)
        if m.dong("no.jsonl"):
            loi.append("lần 1 (còn vòng sửa) mà đã ghi nợ")
        if not m.dong("loi_can_sua.jsonl"):
            loi.append("lần 1 không ghi loi_can_sua.jsonl")
        # sửa không hết: lỗi còn nguyên, chạy lại
        r = m.chay("k4", "xong")
        no = m.dong("no.jsonl")
        if len(no) != 1 or no[0]["muc"] != 1:
            loi.append("lần 2 lỗi còn lại không vào nợ: %r" % no)
        v = json.load(open(os.path.join(m.di, "vong_sua.json")))
        if v.get("da_sua") != 1:
            loi.append("mở vòng 2: da_sua=%r" % v)
        if "không mở vòng 2" not in r.stdout:
            loi.append("thiếu thông báo 'không mở vòng 2': %r" % r.stdout[-200:])
        # lần 3 vẫn không mở vòng mới
        m.chay("k4", "xong")
        v = json.load(open(os.path.join(m.di, "vong_sua.json")))
        if v.get("da_sua") != 1:
            loi.append("lần 3 mở vòng: %r" % v)
    finally:
        m.xong()
    return loi


def thu_k1_va_trang_thai():
    loi = []
    m = Moi()
    try:
        r = m.chay("k1", "xong", FAKE_CHON=1)
        if r.returncode == 0:
            loi.append("chon_dong_tac thoát 1 mà k1 vẫn thoát 0")
        if m.dong("gio.jsonl"):
            loi.append("k1 hỏng mà vẫn khép giờ")
        r = m.chay("k1", "xong", FAKE_CHON=0)
        if r.returncode != 0:
            loi.append("k1 sạch thoát %d" % r.returncode)
        r = m.chay("trang_thai")
        if "k0" not in r.stdout.lower():
            loi.append("trang_thai không nêu khối kế tiếp k0: %r" % r.stdout)
        m.chay("k0", "xong")
        r = m.chay("trang_thai")
        if "KẾ TIẾP: k2" not in r.stdout:
            loi.append("sau k0,k1 phải kế tiếp k2: %r" % r.stdout)
    finally:
        m.xong()
    return loi


def ban_do(ma, muc, shot, giay=1.0, vai="ga", gia_tri=1, nguong=0.5):
    return {"ma": ma, "muc": muc, "shot": shot, "giay": giay, "vai": vai, "gia_tri": gia_tri, "nguong": nguong, "loai": "do"}


def ghi_do(m, ten, noi_dung):
    json.dump(noi_dung, open(os.path.join(m.di, "do", ten), "w", encoding="utf-8"), ensure_ascii=False)


def thu_doc_dict_cu():
    """C2: dạng cũ {tap, shot, ket:[...]} vẫn đọc được, kèm CẢNH BÁO; .sang.json cũng vậy."""
    loi = []
    m = Moi()
    try:
        m.dong_vong(1)
        ghi_do(m, "S01.json", {"tap": "t", "shot": "S01", "ket": [ban_do("A1", "C", "S01")]})
        ghi_do(m, "S01.sang.json", {"tap": "t", "shot": "S01", "ket": [ban_do("F1", "C", "S01", nguong=80)]})
        r = m.chay("k4", "xong")
        if r.returncode != 0:
            loi.append("k4 thoát %d với dạng cũ: %s" % (r.returncode, (r.stderr or r.stdout)[-300:]))
        if "CẢNH BÁO" not in r.stdout:
            loi.append("dạng cũ không có CẢNH BÁO: %r" % r.stdout[-300:])
        ma = sorted(d.get("ma") for d in m.dong("no.jsonl"))
        if ma != ["A1", "F1"]:
            loi.append("nợ từ dạng cũ: %r, cần [A1, F1]" % ma)
    finally:
        m.xong()
    return loi


SHOT_LUAU = 'return { shot = {\n  { id = "S01", t0 = 0, t1 = 2, vai = {} },\n  { id = "S02", t0 = 2, t1 = 4, vai = {} },\n} }\n'


def thu_thieu_do_shot():
    """C2: thiếu file đo của một shot có trong shot.luau thì k4 dừng (thoát != 0), 'chưa đo shot X', không khép giờ."""
    loi = []
    m = Moi()
    try:
        open(os.path.join(m.di, "shot.luau"), "w", encoding="utf-8").write(SHOT_LUAU)
        ghi_do(m, "S01.json", [])
        ghi_do(m, "S02.sang.json", [])  # chỉ có máy S: vẫn thiếu máy A của S02
        m.chay("k4", "bat", DI_GIO_GIA="2026-12-08T10:00:00")
        r = m.chay("k4", "xong", DI_GIO_GIA="2026-12-08T10:05:00")
        if r.returncode == 0:
            loi.append("thiếu đo S02 mà k4 thoát 0")
        if "chưa đo shot S02" not in r.stdout:
            loi.append("thiếu thông báo 'chưa đo shot S02': %r" % r.stdout[-300:])
        if "S01" in r.stdout.replace("chưa đo shot S02", ""):
            if "chưa đo shot S01" in r.stdout:
                loi.append("S01 đã có file đo mà vẫn báo chưa đo")
        if m.dong("gio.jsonl"):
            loi.append("k4 dừng mà vẫn khép giờ")
        if m.dong("no.jsonl"):
            loi.append("k4 dừng mà vẫn ghi nợ")
        ghi_do(m, "S02.json", [])
        r = m.chay("k4", "xong", DI_GIO_GIA="2026-12-08T10:06:00")
        if r.returncode != 0:
            loi.append("đủ đo mà k4 thoát %d: %s" % (r.returncode, r.stdout[-200:]))
    finally:
        m.xong()
    return loi


def thu_muc_B_la_NHE():
    """I3: mức B = NHẸ (THE_LUAT). 5 phép báo B không làm phiếu hỏng; vẫn vào nợ."""
    loi = []
    m = Moi()
    try:
        ghi_do(m, "S01.json", [ban_do("A5", "B", "S01", giay=i) for i in range(4)] + [ban_do("A6", "B", "S01", giay=9)])
        r = m.chay("k4", "xong")
        if "ĐẠT" not in r.stdout or "CHƯA ĐẠT" in r.stdout:
            loi.append("5 mã B làm phiếu không đạt: %r" % r.stdout[-300:])
        if os.path.exists(os.path.join(m.di, "vong_sua.json")):
            loi.append("mã B mở vòng sửa")
        no = m.dong("no.jsonl")
        if len(no) != 5 or any(d["mucdo"] != "NHẸ" for d in no):
            loi.append("nợ của mã B phải là 5 dòng NHẸ: %r" % [d["mucdo"] for d in no])
    finally:
        m.xong()
    return loi


def thu_fps_tu_nguong():
    """I4: ffprobe đọc q6_fps và q6_am_ms từ nguong.json (DI_NGUONG trỏ bản thử)."""
    loi = []
    m = Moi()
    try:
        ng = json.load(open(os.path.join(GOC, "nguong.json"), encoding="utf-8"))
        ng["q6_fps"]["gia_tri"] = 30
        ng["q6_am_ms"]["gia_tri"] = 100000
        p = os.path.join(m.tmp.name, "nguong_thu.json")
        json.dump(ng, open(p, "w", encoding="utf-8"))
        m.dong_vong(1)
        m.chay("k4", "xong")
        r = m.chay("k5", "xong", DI_NGUONG=p)
        bg = open(os.path.join(m.di, "ban_giao.md"), encoding="utf-8").read() if os.path.exists(os.path.join(m.di, "ban_giao.md")) else ""
        if r.returncode == 0 or "khác 30" not in (r.stdout + bg):
            loi.append("q6_fps=30 mà MP4 24 fps không bị báo 'khác 30': rc=%d %r" % (r.returncode, bg[-200:]))
        ng["q6_fps"]["gia_tri"] = 24
        json.dump(ng, open(p, "w", encoding="utf-8"))
        r = m.chay("k5", "xong", DI_NGUONG=p)
        bg = open(os.path.join(m.di, "ban_giao.md"), encoding="utf-8").read()
        if r.returncode != 0 or "<= 100000 ms" not in bg:
            loi.append("q6_am_ms=100000 không đi vào ban_giao: rc=%d %r" % (r.returncode, bg[-200:]))
    finally:
        m.xong()
    return loi


def thu_k4_vong_sua_khong_khep():
    """I8: k4 xong mở vòng sửa thì không khép giờ K4; trang_thai chỉ 'vòng sửa K4', không sang K5."""
    loi = []
    m = Moi()
    try:
        for k in ("k0", "k1", "k2", "k3"):
            m.chay(k, "xong")
        m.chay("k4", "bat", DI_GIO_GIA="2026-12-08T10:00:00")
        m.ghi_soat([nang("S01", 1)])
        r = m.chay("k4", "xong", DI_GIO_GIA="2026-12-08T10:04:00")
        if "MỞ VÒNG SỬA" not in r.stdout:
            loi.append("không mở vòng sửa: %r" % r.stdout[-200:])
        if any(d["khoi"] == "k4" for d in m.dong("gio.jsonl")):
            loi.append("mở vòng sửa mà đã khép giờ K4")
        t = m.chay("trang_thai").stdout
        if "vòng sửa K4" not in t or "KẾ TIẾP: k5" in t:
            loi.append("trang_thai phải chỉ 'vòng sửa K4' và không KẾ TIẾP k5: %r" % t[-300:])
        r = m.chay("k4", "xong", DI_GIO_GIA="2026-12-08T10:09:00")
        k4 = [d for d in m.dong("gio.jsonl") if d["khoi"] == "k4"]
        if len(k4) != 1 or abs(k4[0]["phut"] - 9) > 0.01:
            loi.append("hết vòng sửa phải khép K4 một lần, 9 phút tính từ lúc bat: %r" % k4)
        if len(m.dong("no.jsonl")) != 1:
            loi.append("hết vòng sửa: lỗi còn lại phải vào nợ")
        t = m.chay("trang_thai").stdout
        if "KẾ TIẾP: k5" not in t:
            loi.append("sau khi khép K4 phải KẾ TIẾP k5: %r" % t[-200:])
    finally:
        m.xong()
    return loi


def thu_phu_de_tu_gio_cau():
    """I2: gio_cau.py [{cau,t0,t1}] + di/loi.txt (mỗi câu một dòng) -> di/cau_phu_de.json [[t0,t1,'lời']]."""
    loi = []
    m = Moi()
    try:
        cau = [{"cau": 1, "t0": 0.0, "t1": 1.5}, {"cau": 2, "t0": 2.0, "t1": 3.25}]
        json.dump(cau, open(os.path.join(m.di, "cau.json"), "w"))
        os.remove(os.path.join(m.di, "cau_phu_de.json"))
        r = m.chay("phu_de")
        if r.returncode == 0:
            loi.append("thiếu loi.txt mà phu_de thoát 0")
        open(os.path.join(m.di, "loi.txt"), "w", encoding="utf-8").write("Xin chào / *bạn*\nTạm biệt\n")
        r = m.chay("phu_de")
        p = os.path.join(m.di, "cau_phu_de.json")
        if r.returncode != 0 or not os.path.exists(p):
            return loi + ["phu_de thoát %d: %s" % (r.returncode, (r.stdout + r.stderr)[-300:])]
        kq = json.load(open(p, encoding="utf-8"))
        if kq != [[0.0, 1.5, "Xin chào / *bạn*"], [2.0, 3.25, "Tạm biệt"]]:
            loi.append("cau_phu_de.json sai: %r" % kq)
        open(os.path.join(m.di, "loi.txt"), "w", encoding="utf-8").write("chỉ một dòng\n")
        os.remove(p)
        r = m.chay("phu_de")
        if r.returncode == 0 or os.path.exists(p):
            loi.append("số dòng lời != số câu mà vẫn sinh file")
        # k5 tự sinh khi thiếu cau_phu_de.json
        open(os.path.join(m.di, "loi.txt"), "w", encoding="utf-8").write("a\nb\n")
        m.dong_vong(1)
        m.chay("k4", "xong")
        r = m.chay("k5", "xong")
        if r.returncode != 0 or not os.path.exists(p):
            loi.append("k5 không tự sinh cau_phu_de.json: rc=%d %s" % (r.returncode, r.stdout[-200:]))
    finally:
        m.xong()
    return loi


def thu_quet_vao_no():
    """I10: <shot>.quet.json (K.quet/F2) vào gộp và nợ như mọi mã; F2 -> mục 3."""
    loi = []
    m = Moi()
    try:
        m.dong_vong(1)
        ghi_do(m, "S01.quet.json", [ban_do("F2", "B", "S01", giay=1.2, gia_tri=150, nguong=110)])
        r = m.chay("k4", "xong")
        no = m.dong("no.jsonl")
        if r.returncode != 0 or len(no) != 1:
            return ["k4 rc=%d, nợ %r" % (r.returncode, no)]
        if no[0].get("ma") != "F2" or no[0]["muc"] != 3:
            loi.append("F2 phải vào nợ ở mục 3: %r" % no[0])
        ghi_do(m, "S01.quet.json", [ban_do("F2", "C", "S01", giay=1.2)])
        m.chay("k4", "xong")
        no = m.dong("no.jsonl")
        if not no or no[0]["mucdo"] != "NẶNG":
            loi.append("F2 mức C phải NẶNG: %r" % no)
    finally:
        m.xong()
    return loi


def thu_khong_cung():
    # nợ lấy số từ nguong.json, không viết cứng: đọc mã nguồn tìm dấu hiệu
    src = open(CHAY, encoding="utf-8").read()
    return [] if "vong_sua_toi_da" in src and "nguong.json" in src else ["chay_di.py không đọc vong_sua_toi_da từ nguong.json"]

REPO = os.path.dirname(os.path.dirname(GOC))
TAP_THAT = os.path.join(REPO, "tap_bong_bay_di", "di")


def _chep_tap_that(m, hong=False):
    """Chép cau.json + shot.luau thật vào tập tạm (hong=True: tạo hở giờ giữa S01 và S02)."""
    import shutil
    shutil.copy(os.path.join(TAP_THAT, "cau.json"), os.path.join(m.di, "cau.json"))
    t = open(os.path.join(TAP_THAT, "shot.luau"), "rb").read()
    if hong:
        t = t.replace(b'id = "S02", t0 = 4.12', b'id = "S02", t0 = 4.5', 1)
        assert b"t0 = 4.5" in t
    open(os.path.join(m.di, "shot.luau"), "wb").write(t)


def thu_cong_kiem_mat():
    loi = []
    m = Moi()
    try:
        os.remove(os.path.join(m.di, "kiem_mat", "ds.json"))
        r = m.chay("k4", "xong")
        if r.returncode != 1 or "chưa qua kiểm mặt" not in r.stdout:
            loi.append("thiếu kiem_mat phải làm k4 xong thoát 1 'chưa qua kiểm mặt': %d %r" % (r.returncode, r.stdout))
    finally:
        m.xong()
    return loi


def thu_k1_khung_va_gio():
    loi = []
    m = Moi()
    try:
        r = m.chay("k1", "khung", DI_BO_CONG_K1="")
        if r.returncode != 1 or "cau.json" not in (r.stdout + r.stderr):
            loi.append("k1 khung thiếu cau.json phải thoát 1 nói cau.json: %d %r" % (r.returncode, r.stdout))
        json.dump([{"cau": i + 1, "t0": round(i * 1.5, 3), "t1": round(i * 1.5 + 1.4, 3)} for i in range(21)],
                  open(os.path.join(m.di, "cau.json"), "w"))
        json.dump({"dai_s": 31.5}, open(os.path.join(m.tap, "tap.json"), "w"))
        r = m.chay("k1", "khung", DI_BO_CONG_K1="")
        sl = os.path.join(m.di, "shot.luau")
        if r.returncode != 0 or not os.path.exists(sl):
            loi.append("k1 khung lần 1 phải ghi shot.luau: %d %r" % (r.returncode, r.stdout + r.stderr))
        elif open(sl, encoding="utf-8").read().count('{ id = "S') != 21:
            loi.append("k1 khung phải sinh 21 shot")
        cu = open(sl, "rb").read() if os.path.exists(sl) else b""
        r = m.chay("k1", "khung", DI_BO_CONG_K1="")
        if r.returncode != 1 or "đã có shot.luau" not in (r.stdout + r.stderr):
            loi.append("k1 khung lần 2 phải thoát 1 'đã có shot.luau': %d %r" % (r.returncode, r.stdout))
        if os.path.exists(sl) and open(sl, "rb").read() != cu:
            loi.append("k1 khung lần 2 ghi đè shot.luau")
        # đồng hồ K1: k1 (hướng dẫn) tự mở, k1 xong khép 7 phút
        os.remove(os.path.join(m.di, "gio_dang.json")) if os.path.exists(os.path.join(m.di, "gio_dang.json")) else None
        m.chay("k1", DI_GIO_GIA="2026-12-09T10:00:00")
        r = m.chay("k1", "xong", DI_GIO_GIA="2026-12-09T10:07:00")
        g = [d for d in m.dong("gio.jsonl") if d["khoi"] == "k1"]
        if not g or g[-1]["phut"] != 7:
            loi.append("gio K1 phải 7 phút: %r (k1 xong rc=%d %r)" % (g, r.returncode, r.stdout[-200:]))
    finally:
        m.xong()
    return loi


def thu_k1_cong_va_k2_dau():
    loi = []
    m = Moi()
    try:
        _chep_tap_that(m, hong=True)
        r = m.chay("k1", "xong", DI_BO_CONG_K1="")
        if r.returncode != 1:
            loi.append("k1 xong shot hở giờ phải thoát 1: %d" % r.returncode)
        if os.path.exists(os.path.join(m.di, "k1_dat.json")):
            loi.append("k1 hỏng mà có k1_dat.json")
        _chep_tap_that(m)
        r = m.chay("k2", "bat", DI_BO_CONG_K1="")
        if r.returncode != 1 or "DỪNG: K1 chưa đạt" not in r.stdout:
            loi.append("k2 bat khi chưa có k1_dat phải DỪNG: %d %r" % (r.returncode, r.stdout))
        r = m.chay("k1", "xong", DI_BO_CONG_K1="")
        kd = os.path.join(m.di, "k1_dat.json")
        if r.returncode != 0 or not os.path.exists(kd):
            loi.append("k1 xong đạt phải thoát 0 và có k1_dat.json: %d %r" % (r.returncode, r.stdout[-300:]))
        for k in ("k2", "k3", "k4", "k5"):
            r = m.chay(k, "bat", DI_BO_CONG_K1="")
            if r.returncode != 0:
                loi.append("%s bat sau K1 đạt phải thoát 0: %d %r" % (k, r.returncode, r.stdout))
        r = m.chay("k2", "bat", DI_BO_CONG_K1="1")
        if r.returncode != 0:
            loi.append("env DI_BO_CONG_K1=1 phải bỏ qua cổng")
        sl = os.path.join(m.di, "shot.luau")
        t = open(sl, "rb").read()
        open(sl, "wb").write(t.replace(b"A", b"B", 1))
        r = m.chay("k2", "bat", DI_BO_CONG_K1="")
        if r.returncode != 1 or "DỪNG: K1 chưa đạt" not in r.stdout:
            loi.append("sửa shot.luau xong k2 bat phải DỪNG: %d" % r.returncode)
    finally:
        m.xong()
    return loi


def thu_cong_k1_khi_xong():
    loi = []
    m = Moi()
    try:
        for k in ("k2", "k3", "k4", "k5"):
            r = m.chay(k, "xong", DI_BO_CONG_K1="")
            if r.returncode != 1 or "DỪNG: K1 chưa đạt" not in r.stdout:
                loi.append("%s xong khi chưa có k1_dat phải DỪNG thoát 1: %d %r" % (k, r.returncode, r.stdout[-200:]))
            if m.dong("gio.jsonl"):
                loi.append("%s xong bị cổng K1 chặn mà vẫn ghi giờ" % k)
        r = m.chay("k2", "xong", DI_BO_CONG_K1="1")
        if "DỪNG: K1 chưa đạt" in r.stdout:
            loi.append("DI_BO_CONG_K1=1 phải bỏ cổng ở xong")
    finally:
        m.xong()
    return loi


def thu_k1_khung_dau_vao_sai():
    loi = []
    m = Moi()
    try:
        cau = os.path.join(m.di, "cau.json")
        for nd in ("5", '"x"', "[5]"):
            open(cau, "w").write(nd)
            r = m.chay("k1", "khung", DI_BO_CONG_K1="")
            if r.returncode != 1 or "Traceback" in r.stderr or "DỪNG" not in r.stdout or os.path.exists(os.path.join(m.di, "shot.luau")):
                loi.append("k1 khung cau.json=%s phải DỪNG thoát 1 không traceback: %d %r" % (nd, r.returncode, r.stdout + r.stderr[-300:]))
        json.dump([{"cau": 1, "t0": 0, "t1": 2}, {"cau": 2, "t0": 30, "t1": 32}], open(cau, "w"))
        json.dump({"dai_s": 3}, open(os.path.join(m.tap, "tap.json"), "w"))
        r = m.chay("k1", "khung", DI_BO_CONG_K1="")
        if r.returncode != 1 or "Traceback" in r.stderr or "dai_s" not in r.stdout or os.path.exists(os.path.join(m.di, "shot.luau")):
            loi.append("k1 khung dai_s<=t0 câu cuối phải DỪNG nói dai_s: %d %r" % (r.returncode, r.stdout + r.stderr[-300:]))
    finally:
        m.xong()
    return loi


def thu_k1_xong_shot_5_khong_traceback():
    loi = []
    m = Moi()
    try:
        _chep_tap_that(m)
        open(os.path.join(m.di, "shot.luau"), "w", encoding="utf-8").write("return { shot = 5 }")
        json.dump({"dat": True, "loi": []}, open(os.path.join(m.di, "k1_kiem.json"), "w"))
        r = m.chay("k1", "xong", DI_BO_CONG_K1="")
        if r.returncode != 1 or "Traceback" in r.stderr:
            loi.append("k1 xong shot=5 phải thoát 1 không traceback: %d %r" % (r.returncode, r.stderr[-300:]))
        if json.load(open(os.path.join(m.di, "k1_kiem.json"), encoding="utf-8")).get("dat") is not False:
            loi.append("k1_kiem.json cũ dat:true còn nguyên")
        if os.path.exists(os.path.join(m.di, "k1_dat.json")):
            loi.append("shot=5 mà có k1_dat.json")
    finally:
        m.xong()
    return loi


def thu_k0_kich_ban_va_dev():
    loi = []
    mau = os.path.join(GOC, "thu", "mau_v42")
    m = Moi()
    try:
        os.remove(os.path.join(m.di, "giong.mp3"))
        r = m.chay("k0", "kich_ban", mau)
        if r.returncode != 0 or "Traceback" in r.stderr:
            loi.append("k0 kich_ban phải thoát 0: %d %r %r" % (r.returncode, r.stdout[-200:], r.stderr[-200:]))
        cj = os.path.join(m.di, "cau.json")
        if not os.path.exists(cj) or len(json.load(open(cj, encoding="utf-8"))) != 3:
            loi.append("cau.json phải 3 câu")
        if [d["khoi"] for d in m.dong("gio.jsonl")] != ["k0"]:
            loi.append("gio.jsonl phải có đúng 1 dòng k0: %r" % m.dong("gio.jsonl"))
        if os.path.exists(os.path.join(m.di, "gio_dang.json")):
            loi.append("đồng hồ k0 chưa khép")
        r2 = m.chay("k0", "kich_ban", mau, "--cat", "0", "2")
        if r2.returncode != 0 or "BỎ QUA" not in r2.stdout:
            loi.append("chạy lần 2 phải thoát 0 và in BỎ QUA: %d %r" % (r2.returncode, r2.stdout[-200:]))
        # thiếu giong_ghep -> thoát 3, đồng hồ không ghi giờ
        trong = os.path.join(m.tmp.name, "v42_trong")
        os.makedirs(trong)
        m2 = Moi()
        try:
            r3 = m2.chay("k0", "kich_ban", trong)
            if r3.returncode != 3 or "dev giong" not in r3.stdout:
                loi.append("thiếu giong_ghep phải thoát 3 + gợi ý dev giong: %d %r" % (r3.returncode, r3.stdout[-200:]))
            if m2.dong("gio.jsonl"):
                loi.append("k0 thất bại mà vẫn ghi giờ")
        finally:
            m2.xong()
        r4 = m.chay("k0", "kich_ban")
        if r4.returncode != 2:
            loi.append("k0 kich_ban thiếu tập V4.2 phải thoát 2: %d" % r4.returncode)
        # hướng dẫn k0
        hd = m.chay("k0").stdout
        if "k0 kich_ban" not in hd or "dev giong" not in hd or "chính thức từ 09/12" in hd:
            loi.append("huong_dan k0 sai: %r" % hd[:600])
        # dev giong / lệnh cũ giong (python VieNeu giả không tồn tại -> thoát 1)
        for args, cho_dev in ((("dev", "giong"), False), (("giong",), True)):
            rg = m.chay(*args, VIENEU_PY=os.path.join(m.tmp.name, "khong_co.exe"))
            if rg.returncode != 1 or "DỪNG giong" not in rg.stdout:
                loi.append("%s phải thoát 1 DỪNG giong: %d %r" % (args, rg.returncode, rg.stdout[-200:]))
            if cho_dev != ("đã chuyển sang `dev giong`" in rg.stdout):
                loi.append("%s: dòng nhắc chuyển sang dev giong: %r" % (args, rg.stdout[-200:]))
        # dev gio_cau trên mp3 thật
        shutil.copy(os.path.join(mau, "giong_ghep", "ca_bai.mp3"), os.path.join(m.di, "giong.mp3"))
        os.remove(cj)
        rc = m.chay("dev", "gio_cau")
        if rc.returncode != 0 or not os.path.exists(cj):
            loi.append("dev gio_cau phải ra cau.json: %d %r" % (rc.returncode, rc.stdout[-200:] + rc.stderr[-200:]))
        rx = m.chay("dev", "khong_co")
        if rx.returncode != 2:
            loi.append("dev lệnh lạ phải thoát 2: %d" % rx.returncode)
    finally:
        m.xong()
    return loi


def thu_k0_giu_dong_ho_khoi_khac():
    loi = []
    mau = os.path.join(GOC, "thu", "mau_v42")
    for ten, args, rc_dung in (("tham số sai", ("--cat", "x", "y"), 2), ("thiếu giong_ghep", None, 3), ("thành công", (), 0)):
        m = Moi()
        try:
            v42 = mau
            if args is None:
                v42 = os.path.join(m.tmp.name, "v42_trong")
                os.makedirs(v42)
                args = ()
            gd = os.path.join(m.di, "gio_dang.json")
            json.dump({"khoi": "k2", "bat_dau": "2026-12-09T10:00:00"}, open(gd, "w"))
            r = m.chay("k0", "kich_ban", v42, *args)
            if r.returncode != rc_dung or "Traceback" in r.stderr:
                loi.append("%s: thoát %d, cần %d: %r" % (ten, r.returncode, rc_dung, r.stderr[-200:]))
            if not os.path.exists(gd) or json.load(open(gd))["khoi"] != "k2":
                loi.append("%s: đồng hồ k2 đang mở bị mất" % ten)
            if ten != "thành công" and m.dong("gio.jsonl"):
                loi.append("%s: thất bại mà ghi giờ" % ten)
        finally:
            m.xong()
    m = Moi()
    try:
        m.chay("k0", "kich_ban", os.path.join(m.tmp.name, "v42_trong2"), "--cat", "x", "y")
        if os.path.exists(os.path.join(m.di, "gio_dang.json")):
            loi.append("không có đồng hồ cũ mà thất bại: gio_dang.json phải bị xoá")
    finally:
        m.xong()
    return loi


def main():
    ca = [("k0_giu_dong_ho_khoi_khac", thu_k0_giu_dong_ho_khoi_khac), ("k0_kich_ban_va_dev", thu_k0_kich_ban_va_dev), ("vuot_ngan_sach", thu_vuot_ngan_sach), ("manifest_lech", thu_manifest_lech),
          ("no_thu_tu", thu_no_thu_tu), ("vong_sua", thu_vong_sua),
          ("k5_dat", thu_k5_dat), ("k1_va_trang_thai", thu_k1_va_trang_thai),
          ("khong_cung", thu_khong_cung),
          ("cong_kiem_mat", thu_cong_kiem_mat), ("k1_khung_va_gio", thu_k1_khung_va_gio), ("k1_cong_va_k2_dau", thu_k1_cong_va_k2_dau),
          ("cong_k1_khi_xong", thu_cong_k1_khi_xong), ("k1_khung_dau_vao_sai", thu_k1_khung_dau_vao_sai),
          ("k1_xong_shot_5", thu_k1_xong_shot_5_khong_traceback),
          ("doc_dict_cu", thu_doc_dict_cu), ("thieu_do_shot", thu_thieu_do_shot),
          ("muc_B_la_NHE", thu_muc_B_la_NHE), ("fps_tu_nguong", thu_fps_tu_nguong),
          ("k4_vong_sua_khong_khep", thu_k4_vong_sua_khong_khep),
          ("phu_de_tu_gio_cau", thu_phu_de_tu_gio_cau), ("quet_vao_no", thu_quet_vao_no),
          ("k4_huong_dan_phat_vfx", thu_k4_huong_dan_phat_vfx), ("k1_23_sinh_may_bo_shot", thu_k1_23_sinh_may_bo_shot), ("phat_vfx_neo_theo_gio", thu_phat_vfx_neo_theo_gio), ("phat_vfx_khong_do_workspace_goc", thu_phat_vfx_khong_do_ra_workspace_goc)]
    tong = 0
    for ten, f in ca:
        try:
            loi = f()
        except Exception as e:  # noqa: BLE001
            loi = ["ngoại lệ: %r" % e]
        print("THU %s %s %d" % (ten, "DAT" if not loi else "HONG", len(loi)))
        for x in loi:
            print("   - " + x)
        tong += len(loi)
    print("THU chay_di %s %d" % ("DAT" if tong == 0 else "HONG", tong))
    sys.exit(0 if tong == 0 else 1)


if __name__ == "__main__":
    main()
