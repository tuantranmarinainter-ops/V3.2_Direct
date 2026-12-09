"""Một nguồn cho lớp chân (H7 hội đồng I.1.2.l, sửa gốc DS03/DS01): chọn dáng chân theo TỐC ĐỘ thân thật, sải co giãn trong biên.
Dùng chung: dope_sheet.py (ghi `di.chan` → duong_di[].chan, Roblox phát chồng), thu_vai.lop_chan (phát thử), do_khung.DS03 (kiểm).
Trước 04/12: ô chân chép nguyên từ Phân vai (phan_vai.di_bang_chan) → 'chay' mà thân 1,9 st/s (chân vung tại chỗ), 'walk' mà 18 st/s (trượt)."""
import re

# tốc độ tự nhiên (stud/s) của chu kỳ chân, đo 03/12 bằng thu_vai.nhip_buoc(m) (dao động hipL × sải 2 stud)
V_TU_NHIEN = dict(walk=3.598, chay=10.752, cui_di_theo=3.575, day_xe_rac=2.775)
# sải bước co giãn theo sqrt(v / v_tự_nhiên) kẹp trong biên; nhịp bước tự theo quãng đã đi → thân v khớp chân khi v/v_tn ∈ [lo²; hi²].
# 04/12: hạ biên dưới 0,75 → 0,5 (người đi chậm bước ngắn lại, không vung chân sải dài tại chỗ): đi khớp từ 0,9 st/s (trước 2,0).
SAI_KEP = (.5, 1.35)
V_CHAY = 6.0                       # stud/s: nhanh hơn thì chạy
CHAN_RIENG = ('cui_di_theo', 'day_xe_rac')   # dáng chân có ý đồ (cúi đi theo, đẩy xe): giữ nếu tốc độ còn trong biên của nó
KHONG_DI = re.compile(r'(lying|sitting|ngoi_|^nam$|nam_(?!tay)|xiu)')   # nằm/ngồi/xỉu: thân không đi bằng chân ('nam_tay' = nắm tay, không phải nằm)


def khop(chan, v):
    """tốc độ v (stud/s) khớp chu kỳ chân `chan` trong biên sải?"""
    lo, hi = SAI_KEP; nb = V_TU_NHIEN.get(chan, V_TU_NHIEN['walk'])
    return lo * lo <= v / nb <= hi * hi


def chon(chan, v):
    """dáng chân cho đoạn dời với tốc độ v: giữ dáng riêng (cúi đi theo, đẩy xe) nếu khớp; còn lại đi/chạy theo tốc độ."""
    if chan in CHAN_RIENG and khop(chan, v): return chan
    return 'chay' if v > V_CHAY else 'walk'
