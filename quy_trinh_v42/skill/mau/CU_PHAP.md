# Cú pháp ba file nguồn

## truyen.json
- `vat, ten, giay` (90; máy nhận 60–180), `toc_do` (4,9), `insight, ba_dong{de_doa,dung_luot,xem_het}, phuong_an[≥3 {y,diem,vi_sao}], luat{}, co_che`.
- `gai`: ≥4 mục cho 90 giây (mỗi 30 giây thêm thì thêm 1) `{id, chi_tiet, gai, kich_hoat, tra, nghia_moi, tu_gai, tu_tra}`; số là số câu, gai < kich_hoat ≤ tra; `tu_gai`/`tu_tra` phải có nguyên văn trong câu đó.
- `nhip`: 11 nhịp "1".."11"; nhịp 8 là TWIST, rơi ở 52–72% phim.
- `vai`: `ma, ten, dang (tre_em|chuan|nguoi_gia), nhom_tuoi (tre-em|nguoi-tre|trung-nien|cao-tuoi), tuoi, mau (hex áo), huy_hieu, muon, so, thiet, bi_mat, dang_di, mat_net, giong, thoi_quen, quan_he{}, bien_doi`.
- `noi`: `{"9": "MA"}` câu nào vai nào nói thành tiếng. `cau`: `[số, nhịp, cảm xúc -5..5, "lời với *từ đỏ*"]`.
- Số từ = giây × tốc độ, lệch ≤5% (90 giây: 420–460; 170 giây: 792–874); câu ≤22 từ; từ đỏ 6–12 mỗi phút, cảm xúc chênh ≥8.
- Luật dễ dựng DD (TR-109, LB-114, máy `tools/phim/soat_de_dung.py`): `vat_luat` (vật thấy được luật, 1 hoặc vài từ có nguyên văn trong lời, cách nhau dấu phẩy; có mặt ở ≥ 2 trong 4 nhịp 1, 5, 8, 10), `dao_cu [{ten, khoi}]` (≤ 12 đạo cụ có vai, mỗi cái ≤ 5 khối), `canh [tên bối cảnh]` (≤ 6); `vai` có tên ≤ 8, vai nền thêm `nen: true`.
- Tuỳ chọn: `chu_tren_vat {KHỐI: [[câu, neo, chữ]]}`, `huy_hieu_doi [[câu, MÃ, chữ]]`.

## canh.json (1 đơn vị = 1 stud, R6 cao 5; y lên; máy ở phía +z)
`MÃ: {ten, goc[x,z], hop[x0,x1,z0,z1], truc, phia_z, khoi_mu?, khoi:[[TÊN, nen|cung|xa|vat|nuoc, x0,x1,y0,y1,z0,z1, hex?]], mark:{tên:[x,z,hướng x,hướng z]}}`. Mỗi cảnh để x cách nhau ≥180. Ghế mặt cao 0,9–3,2.

## dien.txt
```
C9 PHONG đêm | H: cụm = hình chứng minh; … | P: đạo cụ | A: âm | C: nối cảnh
*MAN giuong_m nhin=Khoai : sitting_idle/34/1 ; "chị đặt" sitting_talking/72/2 | ý đồ diễn
BA giua>phai nhin=may : walk/02/2 | đi từ mốc giua tới mốc phai
S rong KHOAI+MAN 0 1 dung | lý do
S "Hít hai" can KHOAI -15 0 day | lý do
```
- Dòng C: giờ phải có chữ khớp V4 (sáng, trưa, chiều, đêm…). Từ đỏ của câu phải xuất hiện trong H.
- Dòng vai: `*` = nhịp thử vai; nhịp = `"neo" động_tác/mã_mặt/mức(1–3)`; `!an` bắt đầu tàng hình, `!hien` hiện lại; `^h` nâng người h stud khỏi chỗ đứng, `^h>h2` nâng/hạ dần trong nhịp (ví dụ `lying_down/54/1^10>14`). Nhịp đầu không neo. `nhin=may` = nhìn phía trước; `nhin=—` = không nhìn ai. Có `>` thì phải có động tác đi: walk, chay, chay_hoang, bo_len, step_backward; tốc độ 1,2–16 stud/giây.
- Dòng S: `S ["neo"] cỡ chủ_thể góc cao chuyển | lý do`. Cỡ `dac_ta 20 | can 30 | trung 45 | rong 65` (FOV). Chủ thể `MÃ`, `A+B` (A phải thấy mặt), `nguc:MÃ` (huy hiệu), `vat:KHỐI`. Góc: lệch ngang quanh mặt (độ). Cao: bậc cao máy (−1..2). Chuyển `dung|day|keo|lia|theo`; tỷ lệ V4 khoảng 43/37/11/9.
- Shot 0,6–3,5 s (khoảng 4 chữ trở lên). Shot để trống người tàng hình thì lý do phải nói ra ("mất hình", "chỗ trống"…).
- Mặt: 105 mã ở `tools/mat_dong/tfe_chung/ten_mat.json`; cấm 25 28 29 64 69 74; 88 chỉ dùng cận. Động tác: tên trong `tools/kho_kit/DongTac.luau`.

## Phần ghép ở bản gộp V4.2
- Viết `truyen.json` trước, chạy `chay.py` để kiểm nhanh lời, sạch rồi mới viết `canh.json` và `dien.txt`.
- `truyen.json` có ô `bo_do_vat`: bỏ đồ vật ra thì truyện gãy ở câu nào. Truyện vẫn chạy thì viết lại.
- `noi_vat.json` (không bắt buộc): `day` = dây từ đầu `tu` tới đầu `den` ở các câu `cau`; đầu dây là `vai:MÃ:chan|tay|lon`, `khoi:TÊN` hoặc `diem:x,y,z`; `to` độ dày, `mau`, `vong` độ chùng; `thay` = câu bắt buộc thấy rõ dây. `cam` = `vai` cầm lon ở các câu `cau`, chỗ `o` là `om` hoặc `mieng`.
- Shot `rong` có người đang được nâng thì máy phải lấy trọn người.
- Giọng nghe thử: `python -X utf8 skill/may/giong.py <tập>` rồi chạy lại `chay.py`. Cần mạng, gửi lời đọc ra ngoài.
- Duyệt G3: thẻ Duyệt trong `xem.html`, xuất phiếu rồi chạy `chay.py ... --phieu <file>`.
