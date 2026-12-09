"""Bảng MÃ KHÂU và MÃ BƯỚC dùng chung cho mọi tập (Sơ đồ khối so_do.py, Sơ đồ kỹ thuật so_do_kt.py).
Mã khâu = số dải . thứ tự trong dải (vd 2.2 Hội đồng động tác). Mã bước = mã khâu . số thứ tự thật của bước (vd 2.2.3).
Mã cố định theo HỆ THỐNG, không theo tập: tập nào thiếu khâu thì mã đó bỏ trống, mã khâu khác không đổi.
Luật chốt 01/12/2026 (người dùng): đánh số để tìm, so sánh, đối chiếu giữa hai sơ đồ."""
import json
from pathlib import Path


DAI = ['Nguồn chung', 'Động tác, đồ vật, tiếng', 'Phân vai, bối cảnh', 'Kiểm, thử, shot, dope', 'Dựng trang', 'Bạn duyệt, chấm']
KHAU = [   # theo dải, theo thứ tự làm
    ['kich_ban', 'ho_so', 'cam_xuc'],
    ['dong_tac', 'hoi_dong_dt', 'dao_cu', 'am_vfx'],
    ['phan_vai', 'boi_canh', 'bat_loi'],   # bat_loi = Sonnet bắt lỗi chéo cả dải (phân cảnh, bối cảnh, phân vai)
    ['kiem_vai', 'thu_vai', 'layout', 'storyboard', 'dope', 'phat_thu', 'kiem_khung'],   # kiem_khung = Kiểm 10 khung/shot sau phát thử (KC-048, CỔNG CHẶN: do_khung.py phải in ĐƯỢC QUAY)
    ['trang'],
    ['duyet', 'cham_sonnet'],
]
MA = {k: f'{d + 1}.{i + 1}' for d, L in enumerate(KHAU) for i, k in enumerate(L)}
VI = {k: (d, i) for d, L in enumerate(KHAU) for i, k in enumerate(L)}   # (dải, thứ tự) bắt đầu từ 0

# ---------- LỚP TÊN (kế hoạch sắp lại khâu 29 bước, Task 1): định danh = TÊN khâu, mã số chỉ để hiện ----------
SO_DO = 1   # bảng mã đang hiện mặc định; tập chỉ lên bảng 2 qua tap.json > "so_do": 2 (Task 15)
# 20 mã bảng 1 đóng băng: sổ chuỗi băm cũ, tap_m2.json cũ, cửa dải 4 cũ đều ghi mã này. KHÔNG sửa khi KHAU đổi thứ tự.
MA_CU_V42 = {'1.1': 'kich_ban', '1.2': 'ho_so', '1.3': 'cam_xuc',
             '2.1': 'dong_tac', '2.2': 'hoi_dong_dt', '2.3': 'dao_cu', '2.4': 'am_vfx',
             '3.1': 'phan_vai', '3.2': 'boi_canh', '3.3': 'bat_loi',
             '4.1': 'kiem_vai', '4.2': 'thu_vai', '4.3': 'layout', '4.4': 'storyboard', '4.5': 'dope', '4.6': 'phat_thu', '4.7': 'kiem_khung',
             '5.1': 'trang', '6.1': 'duyet', '6.2': 'cham_sonnet'}
MA_CU_V42_NGUOC = {t: m for m, t in MA_CU_V42.items()}   # tên -> mã bảng 1
BI_DANH = {'cong': 'kiem_khung'}   # cổng quay: cửa dải 4 cũ gọi 4.7 là 'cong'
SO_DO_MOI = 2   # bảng mặc định cho tập MỚI (tạo mới ghi tap.json > so_do: 2). SO_DO ở trên là bảng ĐỌC mặc định khi tập không ghi so_do: KHÔNG đổi, tập cũ giữ bảng 1.

# ---------- BẢNG 2 = thứ tự C, 25 khâu = 20 cũ + 5 mới (kế hoạch sắp lại khâu 29 bước, Task 15) ----------
# KHAU/DAI/MA/VI ở trên vẫn là bảng 1 (bảng đang hiện của sơ đồ, trang, tao_trang: KC-055 chưa đổi sơ đồ tới giai đoạn G). Bảng 2 nằm riêng, đọc qua bang(2).
DAI_2 = ['Câu chuyện', 'Tiền kỳ hình, khoá nhịp', 'Tài sản', 'Layout, diễn, cổng, quay', 'Duyệt, trang']
KHAU_2 = [
    ['kich_ban', 'ho_so', 'cam_xuc', 'am_tam'],
    ['chia_shot', 'storyboard', 'animatic', 'duyet_nhip'],   # duyet_nhip = khoá nhịp (CB): dải 3–4 thoát 2 khi thiếu/lệch khoa/nhip.json
    ['dong_tac', 'hoi_dong_dt', 'dao_cu', 'am_vfx', 'phan_vai', 'boi_canh', 'bat_loi'],
    ['kiem_vai', 'layout', 'thu_vai', 'dope', 'phat_thu', 'kiem_khung', 'quay'],   # kiem_khung = cổng CC, quay = CD (BẢN NỢ)
    ['duyet', 'cham_sonnet', 'trang'],
]
MA_BANG_2 = {k: f'{d + 1}.{i + 1}' for d, L in enumerate(KHAU_2) for i, k in enumerate(L)}   # tên -> mã bảng 2
VI_2 = {k: (d, i) for d, L in enumerate(KHAU_2) for i, k in enumerate(L)}
BANG = {1: dict(DAI=DAI, KHAU=KHAU, MA=MA, VI=VI), 2: dict(DAI=DAI_2, KHAU=KHAU_2, MA=MA_BANG_2, VI=VI_2)}


_HIEN = [None]   # bảng đang hiện của tiến trình dựng trang (tao_trang.py đặt theo tap.json > so_do); None = SO_DO


def dat_ban(ban):
    """tao_trang.py/so_do.py gọi một lần: các hàm ma_the/nhan_the/bang không tham số theo bảng của tập đang dựng."""
    _HIEN[0] = None if ban is None else int(ban)


def ban_hien():
    return SO_DO if _HIEN[0] is None else _HIEN[0]


def bang(ban=None):
    """{'DAI','KHAU','MA','VI'} của bảng `ban` (mặc định: bảng đang hiện, ban_hien()). Task 19: sơ đồ M2/khuôn M2 đọc bảng của tập (bảng 2 = sơ đồ V4.2)."""
    return BANG[ban_hien() if ban is None else int(ban)]


def chuan(x, ban=None):
    """tên | bí danh | mã bảng `ban` -> TÊN khâu. Mã lạ: KeyError."""
    ban = SO_DO if ban is None else ban
    if x in MA_BANG_2:   # tên khâu (bảng 2 là tập đủ 25 tên, gồm 20 tên cũ)
        return x
    if x in BI_DANH:
        return BI_DANH[x]
    tra = MA_CU_V42 if int(ban) == 1 else {m: t for t, m in MA_BANG_2.items()}
    if x in tra:
        return tra[x]
    raise KeyError(f'khâu/mã lạ: {x!r} (bảng {ban})')


def ma(ten, ban=None):
    """tên khâu -> mã hiện theo bảng `ban`."""
    ban = SO_DO if ban is None else ban
    ten = chuan(ten, ban)
    if int(ban) == 1:
        return MA_CU_V42_NGUOC[ten]   # bảng 1 đóng băng, không suy từ KHAU; khâu chỉ có ở bảng 2 (am_tam...): KeyError
    return MA_BANG_2[ten]


def ban_tap(tap):
    """bảng mã của một tập: tap.json > so_do, vắng hoặc hỏng = 1."""
    try:
        return int(json.loads((Path(tap) / 'tap.json').read_text(encoding='utf8')).get('so_do', 1))
    except (OSError, ValueError, TypeError, AttributeError):
        return 1

# 5 thẻ của 5 khâu chỉ có ở bảng 2 (Task 19). Tách riêng để THE_KHAU (bảng 1) vẫn ánh xạ vào MA bảng 1 không KeyError.
THE_KHAU_MOI = {'am-tam': 'am_tam', 'chia-shot': 'chia_shot', 'animatic': 'animatic', 'duyet-nhip': 'duyet_nhip', 'quay': 'quay'}


def the_khau(ban=None):
    """thẻ -> khâu của bảng `ban` (bảng 2 thêm 5 thẻ mới)."""
    ban = ban_hien() if ban is None else int(ban)
    return {**THE_KHAU, **THE_KHAU_MOI} if ban == 2 else dict(THE_KHAU)


# thẻ trên trang → khâu (một khâu có thể ra nhiều thẻ)
THE_KHAU = {'kich-ban': 'kich_ban', 'ho-so': 'ho_so', 'cam-xuc': 'cam_xuc', 'dong-tac': 'dong_tac', 'hoi-dong-dt': 'hoi_dong_dt',
            'dao-cu': 'dao_cu', 'am-vfx': 'am_vfx', 'phan-vai': 'phan_vai', 'phan-vai-day': 'phan_vai', 'phan-canh': 'boi_canh',
            'boi-canh': 'boi_canh', 'kiem-vai': 'kiem_vai', 'thu-vai': 'thu_vai', 'layout': 'layout', 'storyboard': 'storyboard',
            'dope': 'dope', 'phat-thu': 'phat_thu', 'kiem-khung': 'kiem_khung', 'duyet': 'duyet', 'bat-loi': 'bat_loi',
            'trang': 'trang', 'cham-sonnet': 'cham_sonnet'}


# NHÃN HIỂN THỊ của thẻ (hội đồng 05/12/2026, người dùng giao quyết): mọi hàng cột trái có nhãn. CHỈ ĐỂ NHÌN, không ghi vào buoc_timer / nhật ký lỗi
# (ở đó chỉ nhận mã khâu số.số). Thẻ phụ của một khâu = mã khâu·chữ; thẻ chung = T (tổng), L (lỗi), Đ (đo). Thẻ chính của khâu giữ đúng mã khâu.
NHAN_THE = {'tong': 'T1', 'so-do': 'T2', 'so-do-kt': 'T3', 'khau-loi': 'L1', 'loi-sua': 'L2', 'thoi-gian': 'Đ1', 'nhat-ky': 'Đ2',
            'gai-tra': '1.1·a', 'phan-canh': '3.2·a', 'phan-vai-day': '3.1·a', 'kho-dien': '3.1·b'}

# bảng 2: thẻ phụ nhận nhãn theo khâu cha ở bảng 2 (boi_canh 3.6, phan_vai 3.5, kich_ban 1.1)
NHAN_THE_2 = {**NHAN_THE, 'gai-tra': '1.1·a', 'phan-canh': '3.6·a', 'phan-vai-day': '3.5·a', 'kho-dien': '3.5·b'}

CHA_THE = {'gai-tra': 'kich-ban', 'phan-canh': 'boi-canh', 'phan-vai-day': 'phan-vai', 'kho-dien': 'phan-vai'}   # hàng con -> hàng cha (05/12: thụt vào dưới cha)


def nhan_the(the, ban=None):
    """nhãn hiển thị của thẻ: NHAN_THE (bảng 2 có bản riêng NHAN_THE_2) nếu có, không thì mã khâu theo bảng `ban` ('' nếu thẻ lạ)."""
    ban = ban_hien() if ban is None else int(ban)
    return (NHAN_THE_2 if ban == 2 else NHAN_THE).get(the) or ma_the(the, ban)


TEN = dict(kich_ban='Kịch bản', ho_so='Hồ sơ nhân vật', cam_xuc='Đường cảm xúc', dong_tac='Động tác và mặt', hoi_dong_dt='Hội đồng động tác',
           dao_cu='Đạo cụ', am_vfx='Tiếng và VFX', phan_vai='Phân vai', boi_canh='Bối cảnh, mặt bằng', bat_loi='Bắt lỗi chéo',
           kiem_vai='Máy kiểm vai', thu_vai='Thử vai', layout='Layout, máy quay', storyboard='Storyboard', dope='Dope sheet',
           phat_thu='Phát thử', kiem_khung='Kiểm 10 khung/shot', trang='Dựng trang', duyet='Bạn duyệt', cham_sonnet='Chấm: máy + Sonnet',
           am_tam='Âm tầm (cue)', chia_shot='Chia shot', animatic='Animatic', duyet_nhip='Duyệt, khoá nhịp', quay='Quay (bản nợ)')   # tên hệ thống của khâu


# Skill và luật mới gắn vào khâu (dùng chung cho Sơ đồ khối + Sơ đồ kỹ thuật, mọi tập). '*' = cả hệ thống.
# (tên, ghi chú + commit, trạng thái: 'xong' | 'dang')
MOI = {
    '*': [('Skill phim-tu-dong', 'gọi skill từng dải nối tiếp 1→2→3→4 (song song chỉ trong dải: 2.3 ∥ 2.4), tự kiểm đầu ra mỗi dải (5996bc0)', 'xong')],
    'kich_ban': [('Skill phim-kich-ban-tu-sinh', 'nhánh A: đồ vật/ý tưởng → thi cốt 2 vòng → lời khoá (dải 1)', 'xong'),
                 ('Skill phim-kich-ban-co-san', 'nhánh B: video mẫu + sub + lồng tiếng, giữ y lời (dải 1)', 'xong'),
                 ('Luật dễ dựng DD-1…10', 'máy chặn cứng tools/phim/soat_de_dung.py, soat_loi gọi; trần tinh vi = Giờ ngủ (a69924c)', 'xong'),
                 ('Duyệt 1, 2, 3 + trang M1', 'Duyệt 3 là cổng chặn cuối dải 1 cho cả nhánh A và B: tools/tap_phim/duyet_3.py --kiem (46accb2)', 'xong'),
                 ('Khung Rô 10 khối + xương cá 13', 'phiếu viết/chấm thi cốt: khung_ro_10_khoi.md, khung_xuong_ca_13.md (04/12)', 'xong'),
                 ('Giọng VieNeu', 'tools/tap_phim/giong_vieneu.py: lồng tiếng sau khoá lời, cho Nghe thử và giờ ở 2.4, 4.5 (3d78b0b, 368fce5)', 'xong')],
    'ho_so': [('Khuôn hồ sơ chung', 'quy_trinh_v42/skill/mau/mau_ho_so.txt + tools/phim/ho_so.py, cả hai skill dải 1', 'xong')],
    'cam_xuc': [('1.3 chạy ở dải 1', 'khuôn mau_cam_xuc.txt + tools/phim/cam_xuc.py sau hồ sơ; dải 2 chỉ kiểm có file (46accb2)', 'xong')],
    'dong_tac': [('Skill phim-dai-2-dong-tac-vat-tieng', 'dải 2 Tự động: 2.1–2.4, khuôn chung quy_trinh_v42/skill/mau/ (cụm G)', 'xong')],
    'phan_vai': [('Skill phim-dai-3-vai-canh', 'dải 3 Tự động: 3.1–3.3, 3.2 có ảnh gọi dung-boi-canh-tu-anh, không ảnh thì khối xám + nợ (cụm G)', 'xong')],
    'boi_canh': [('Skill dung-boi-canh-tu-anh', 'dựng bối cảnh three.js từ ảnh, ra b3/boi_canh/canh.json; cửa boi_canh nối vào tap/nguon/canh.json bằng tools/phim/noi_canh.py (KC-062), thu_vai/phat_thu/do_khung đọc file nối; cổng layout chặn khối thô còn lại (tập không ảnh: b3/boi_canh/no_duoc_duyet.json)', 'xong')],
    'thu_vai': [('Texture 4 dáng', 'tools/kit/ve_texture_vai.py --tap: áo/quần theo 4 dáng LO-147, Gà R6 (00b4e69)', 'xong')],
    'layout': [('50 mẫu máy SM-210', 'tools/phim/mau_may.py + dung_may.py sinh keys máy từ ô mau_may (6c17d60)', 'xong')],
    'am_tam': [('Cue tiếng mức câu (1.4, bảng 2)', 'lời -> am_vfx/sfx.json mức cue, chưa cần asset; THIẾU: chưa có cửa tools/chay_khau.py riêng và chưa có máy soát riêng (chỉ soát "mọi cue có giờ trong câu" nằm trong skill kịch bản)', 'dang')],
    'chia_shot': [('phan_vai.py --tho', 'dàn cảnh + dòng shot + ô giu + mặt bằng thô trước 3D; cửa chay_khau chia_shot, A3 gộp truyen.json giữ noi (56a5294)', 'xong')],
    'animatic': [('Animatic + cổng CB máy', 'sb_anh + gio_shot.json + ca_bai.mp3 -> doan_NN.mp4 + lưới; A4 tự ghi animatic/gio_shot.json; thoát 3 = CHƯA ĐỦ, CHƯA ĐO = CHƯA ĐỦ', 'xong')],
    'duyet_nhip': [('Khoá nhịp khoa/nhip.json', 'duyệt lưới ảnh storyboard 1 lần đoạn đầu (thoát 6 = chờ người); layout/kiem_khung xét theo đoạn khoá (b5475bf, 94b0115)', 'xong')],
    'quay': [('Quay bản xem tách khỏi phát thử', 'quay_phat_thu --tu --den; còn lỗi thấy được thì nhãn BẢN NỢ n shot; hết trần thoát 5 dừng hỏi', 'xong')],
    'kiem_vai': [('Skill phim-dai-4-shot-dope', 'dải 4 Tự động: 4.1–4.7, 5.1, 6.2 (3651a14)', 'xong')],
}


def bang_moi(ban=None):
    """bảng HTML 'Skill và luật mới theo khâu' (đọc MOI) theo bảng `ban` (mặc định bảng đang hiện)."""
    B = bang(ban)
    h = ['<h3>Skill và luật mới theo khâu</h3><div class="cuon"><table><thead><tr><th>Mã</th><th>Khâu</th><th>Skill / luật</th><th>Ghi chú</th><th>Trạng thái</th></tr></thead><tbody>']
    for k in ['*'] + [k for L in B['KHAU'] for k in L]:
        for ten, ghi, tt in MOI.get(k, []):
            ma, khau = ('—', 'Cả hệ thống') if k == '*' else (B['MA'][k], TEN[k])
            h.append(f'<tr><td><code>{ma}</code></td><td>{khau}</td><td><b>{ten}</b></td><td>{ghi}</td>'
                     f'<td>{"✅ đã có" if tt == "xong" else "⏳ đang làm"}</td></tr>')
    return ''.join(h) + '</tbody></table></div>'


def ma_the(the, ban=None):
    """mã khâu của một thẻ theo bảng `ban` (mặc định bảng đang hiện; '' nếu thẻ không thuộc khâu nào)."""
    ban = ban_hien() if ban is None else int(ban)
    return BANG[ban]['MA'].get(the_khau(ban).get(the, ''), '')


def ma_buoc(khau, stt):
    return f'{MA[khau]}.{stt}'


if __name__ == '__main__':
    assert len(set(MA.values())) == len(MA)
    assert all(v in MA for v in THE_KHAU.values()) and set(MA) <= set(TEN) and set(TEN) == set(MA_BANG_2) == set(VI_2)
    assert len(MA_BANG_2) == 25 == len(set(MA_BANG_2.values())) and set(MA_BANG_2) >= set(MA_CU_V42.values())   # bảng 2 đủ 20 khâu cũ + 5 mới
    assert all(chuan(MA_BANG_2[t], 2) == t for t in MA_BANG_2) and VI_2['duyet_nhip'] < VI_2['dong_tac'] and VI_2['layout'] > VI_2['bat_loi'] and VI_2['kiem_khung'] < VI_2['quay']
    assert set(MA_CU_V42.values()) == set(MA)   # đủ 20 khâu, không phụ thuộc thứ tự KHAU hay SO_DO
    assert all(chuan(m, 1) == t and ma(t, 1) == m for m, t in MA_CU_V42.items()) and chuan('cong', 1) == 'kiem_khung'
    assert not set(NHAN_THE.values()) & set(MA.values())   # nhãn không trùng mã khâu thật
    assert all(k == '*' or k in MA_BANG_2 for k in MOI) and 'Skill phim-dai-4-shot-dope' in bang_moi()
    for d, L in enumerate(KHAU): print(f'{d + 1}. {DAI[d]}: ' + ', '.join(f'{MA[k]} {k}' for k in L))
    print('--- bảng 2 ---')
    for d, L in enumerate(KHAU_2): print(f'{d + 1}. {DAI_2[d]}: ' + ', '.join(f'{MA_BANG_2[k]} {k}' for k in L))
