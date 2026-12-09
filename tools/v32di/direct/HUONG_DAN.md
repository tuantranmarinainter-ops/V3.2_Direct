# tools/direct: công cụ chung cho Direct Production

Bộ này gồm 5 module rời và 1 lệnh tra asset. Mỗi cái dùng riêng được, không có trình tự bắt buộc. Không cái nào chứa dữ liệu tập phim.
Dùng cái nào thấy có ích. Cái nào không cần thì bỏ qua.

| Công cụ | Giải quyết | Dùng khi | Không cần khi |
|---|---|---|---|
| `nap.luau` | Biết **chắc** Studio đang chạy bản mã nào (băm FNV của đúng chuỗi đã nạp) | Luôn nạp module qua `_G.DF_NAP` khi sẽ quay | Thử nhanh một dòng trong Command Bar |
| `dien.luau` | Áp tư thế DongTac lên R6 cho mọi body, IK tay theo điểm, quay đầu nhìn, đạo cụ bám tay, mặt TFE, nội suy khoá | Diễn bằng DongTac/hàm theo t | Đã có animation khác (Mixamo, keyframe) |
| `kiem_khung.luau` | Số đo khung: mặt trong/ngoài khung, cỡ đầu (gồm tóc), góc mặt, vật che mặt (kể cả tóc CanQuery=false), người/vật cắt mép, đoạn đứng yên của người và máy | Trước khi quay final, tại đầu/giữa/cuối shot **và các mốc hành động** | Shot không có người |
| `quay.luau` | Quay seek từng khung, tái lập được. Tự chờ ánh sáng hội tụ ở khung đầu và mỗi lần đổi preset (hết nháy). Ghi manifest | Xuất phim | Ảnh tĩnh lẻ (dùng to_tinh) |
| `ghep.py` | Đo crop né View Selector; phụ đề ASS; kiểm manifest; ghép MP4 1080x1920 | Sau khi quay | — |
| `kit2/tra_asset.py` | Tìm asset Prop/Env theo từ khoá, cỡ, phong cách, kèm lệnh nạp riêng 1 món | Cần đồ thật cho cảnh | Tự dựng đẹp hơn |

## 1. Chuẩn bị (mỗi phiên Studio một lần)
```powershell
python -m http.server 8896 --bind 127.0.0.1 --directory "<gốc repo hoặc worktree>"
```
Trong Studio, chạy nội dung `tools/v32di/direct/nap.luau` qua execute_luau. Sau đó:
```lua
local DV = _G.DF_NAP("tools/v32di/direct/dien.luau")   -- tự nạp DongTac (73 động tác) qua DF_NAP
local Q  = _G.DF_NAP("tools/v32di/direct/quay.luau")
local K  = _G.DF_NAP("tools/v32di/direct/kiem_khung.luau")
local P  = _G.DF_NAP("<thư mục tập>/phim.luau")    -- code riêng của tập: tự viết, cấu trúc tuỳ ý
```

## 2. Diễn
```lua
local S = DV.DT.tai({ { "walk", 0 }, { "xua_tay", 2.2 } }, t, DV.GOC.dung)  -- GOC: dung, gia, ngoi, ngoi_gia, nam, sap
DV.dung(m, S, viTriChan, yaw, { hLw = diemTheGioi, ghe = yMatGhe })      -- chân chạm sàn, ngồi thì mông chạm ghế
-- đặt XONG mọi người rồi mới cho nhìn nhau (nhìn người chưa đặt khung này sẽ phụ thuộc khung trước):
DV.nhin(m, S, nguoiKia, .8)
DV.gan(cup, m, "L", CFrame.new(0, -.2, 0))      -- đạo cụ bám tay; Anchored, đặt lại mỗi khung
DV.mat(m, "vui")                                -- TFE; chỉ đổi khi mã khác thuộc tính MatHien
local k = DV.noi({ { 0, p0, look0, 46 }, { 3, p1, look1, 40 } }, t)  -- khoá số/Vector3/CFrame, êm hoặc .thang = true
```
- Góc nghỉ khớp lấy hướng từ `C1.Rotation` (R6 chuẩn). Nạp lại code, tua tới/lùi, nhảy t hay mất thuộc tính đều cho cùng kết quả: đo lệch 0,000000 stud.
- R6 không có khuỷu: IK chỉ chỉnh hướng tay, nên đích xa/gần hơn chiều dài tay sẽ lệch (đo 0,26–0,42 stud).
- Không tự thêm thở hay chuyển động phụ. DongTac đã có "thở" trong động tác lặp; động tác không lặp sẽ giữ khung cuối.

## 3. Kiểm khung (thông tin hỗ trợ, không phải chấm điểm)
```lua
K.KHUNG = { x0 = 0.022, y0 = 0, x1 = 0.9083, y1 = 1 }  K.XOAY = 90   -- lấy từ ghep.py do-khung
local bc = K.quet(P.dat, { 0, 1.4, 2.2, 3.0 }, { m1, m2 }, { dao_cu = { workspace.DaoCu }, vat = { cup } })
print(K.chu(bc))
for _, x in K.dung_yen(P.dat, t0, t1, 1/24, { m1, m2 }) do print(x.vai, x.tu, x.den) end  -- "MÁY" = máy đứng yên
```
- Mỗi cảnh báo ghi thời điểm, vai, loại, số đo và nguyên nhân (ví dụ `mat_bi_che: 3/3 điểm mặt bị chắn bởi của chính vai: PhuKien/DO_TN18`).
- Quay lưng, che một phần, cận cắt người, đứng yên có thể là chủ ý. Đạo diễn tự quyết.
- Raycast tạm bật CanQuery rồi trả lại. Vẫn phải **xem ảnh thật**: thử trên 02C, máy đúng 5/8 ảnh, còn lệch ở ước lượng cắt mép.

## 4. Quay và xuất
```powershell
# 1) đo crop một lần mỗi bố cục cửa sổ: Studio chạy Q.man(true), đo, rồi Q.man(false)
python -I -X utf8 tools/v32di/direct/ghep.py do-khung --key <tên place> --xoay 90 --anh do_khung.png
# 2) máy chụp seek
python -I -X utf8 tools/v32di/direct/chup_nhanh.py <thư mục khung> --key <tên place> --seek --cong 8895 --crop <số in ở bước 1> --xoay 90
```
```lua
Q.quay({ dat = P.dat, t0 = 0, t1 = 30, fps = 24, cong = 8895, nguon = { "<thư mục tập>/phim.luau", "tools/v32di/direct/dien.luau" } })
-- theo dõi workspace:GetAttribute("DF_QUAY"); dừng: _G.DF_DUNG = true
Q.anh_sang({ ClockTime = 14, ExposureCompensation = 0, CC = { Saturation = .15 }, ATM = { Density = .3 } })  -- áp lại toàn bộ mỗi lần
```
```powershell
python -I -X utf8 tools/v32di/direct/ghep.py phu-de cau.json phu_de.ass --dai 30   # cau.json = [[t0, t1, "cụm / *từ đỏ*"], ...]
python -I -X utf8 tools/v32di/direct/ghep.py ghep <thư mục khung> phim.mp4 --am giong.mp3 --ass phu_de.ass --dai 30
```
- `ghep`/`kiem` dừng với mã 2 nếu khung được quay từ bản mã khác bản trên đĩa (lỗi 02C 15:29), thiếu khung, quay dở hoặc có khung chụp lỗi.
- Sửa code xong: nạp lại bằng `_G.DF_NAP`, so `_G.DF_NGUON[file].fnv` với `ghep.py fnv <file>`, rồi chụp lại một khung để xem bằng mắt.
- Mỗi lần thông số Lighting đổi, quay chờ 5 s (đo được: Roblox cần 1–4,4 s thời gian thật để hội tụ). Lighting đổi theo từng khung (nhấp nháy ánh sáng toàn cảnh) sẽ làm chậm. Khi đó đặt `moi_giay = 0` và tự xử lý.

## 5. Asset
```powershell
python -I -X utf8 kit2/tra_asset.py sofa                    # tên catalog là tiếng Anh
python -I -X utf8 kit2/tra_asset.py tree --kho EK --co 12,25,12
```
In ra lệnh nạp, ví dụ `_G.KIT_KHO("PK").layMon("11482053566")`. Cần chạy `kit2/nap.luau` trước, với `_G.KIT_GOC = _G.DF_GOC`. Lệnh trả về Model có pivot ở tâm đáy. Muốn tự co theo người thì dùng `G.gan_asset` trong `kit2/luau/ngu_phap.luau`. Món mã `NB_` dựng sẵn trong place Environment Kit nên không nạp qua layMon.
