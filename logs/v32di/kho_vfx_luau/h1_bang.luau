--!nocheck
-- bang.luau — CÔNG THỨC. Mỗi hiệu ứng = vài lớp {lõi, tham số}. Thêm hiệu ứng = thêm 1 mục, không viết code.
-- neo: dau (tâm đầu, đầu R6 rộng ~1,2) · mat · tay · chan (sát đất) · vat · hai (vật → đích) · man (màn hình) · may · den
local DO, CAM, VANG, XANH, LAM, TIM = { 255, 50, 50 }, { 255, 140, 40 }, { 255, 215, 50 }, { 90, 220, 110 }, { 80, 190, 255 }, { 170, 110, 255 }
local HONG, TRANG, DEN, XAM, NAU, NUOC = { 255, 90, 140 }, { 255, 255, 255 }, { 20, 16, 26 }, { 190, 190, 200 }, { 205, 175, 140 }, { 150, 220, 255 }
local KHOI = { 235, 235, 240 }
local GIAY = { DO, VANG, XANH, LAM, HONG, TIM }
local B = {}
local TT = {}
local n = 0
local function T(ma, ten, nhom, neo, uu, dai, lop)
	n = n + 1
	TT[n] = ma
	B[ma] = { ma = ma, ten = ten, nhom = nhom, neo = neo, uu = uu, dai = dai, lop = lop }
end

---------------------------------------------------------------- 1. CẢM XÚC trên đầu / mặt
local N = "cam_xuc"
T("gian_gan", "Gân giận chữ thập bật trên trán", N, "dau", 1, 1.4, { { "bat", h = "gian", m = DO, s = .75, x = .55, y = .55, nhip = .12, hz = 3 } })
T("gian_xi_khoi", "Giận xì khói hai tai", N, "dau", 1, 1.6, { { "boc", h = "khoi2", m = KHOI, n = 7, d = .6, goc = 15, xoe = 25, v = 2.6, ma = 2, x = .6, s = .18, s2 = .55 }, { "boc", h = "khoi2", m = KHOI, n = 7, d = .6, goc = 165, xoe = 25, v = 2.6, ma = 2, x = -.6, s = .18, s2 = .55 } })
T("gian_lua_dau", "Giận bốc lửa trên đầu", N, "dau", 1, 1.8, { { "boc", h = "lua_c", n = 12, d = .5, v = 1.6, bx = 1, y = .55, s = .75, s2 = .25, mo = 5 }, { "bat", h = "quang", m = CAM, s = 2.8, y = .6, nhip = .1, hz = 6, a = .45, z = -.3 } })
T("so_do_mo_hoi", "Giọt mồ hôi to trượt xuống thái dương", N, "dau", 1, 1.4, { { "bat", h = "giot", m = NUOC, s = .55, x = .62, y = .45, vy = -.3, vao = .12 } })
T("mo_hoi_vang", "Mồ hôi văng tứ phía", N, "dau", 1, .9, { { "toa", h = "giot", m = NUOC, n = 10, v = 4, goc = 90, xoe = 220, r0 = .55, g = 5, s = .34, theo = true, q0 = 0 } })
T("khoc_giot", "Nước mắt rơi từng giọt hai mắt", N, "mat", 1, 2, { { "boc", h = "giot", m = NUOC, n = 2, d = .7, ky = .7, goc = 270, xoe = 0, v = .3, g = 5, x = -.26, bx = .04, s = .2, s2 = .28, mo = 6 }, { "boc", h = "giot", m = NUOC, n = 2, d = .7, ky = .7, goc = 270, xoe = 0, v = .3, g = 5, x = .26, bx = .04, s = .2, s2 = .28, mo = 6 } })
T("khoc_phun", "Khóc phun vòi hai bên (hài)", N, "mat", 1, 1.8, { { "boc", h = "giot", m = LAM, n = 18, d = .7, goc = 42, xoe = 14, v = 3.6, g = 8, ma = .4, x = .28, bx = .05, s = .22, s2 = .4, theo = true, tl = .8 }, { "boc", h = "giot", m = LAM, n = 18, d = .7, goc = 138, xoe = 14, v = 3.6, g = 8, ma = .4, x = -.28, bx = .05, s = .22, s2 = .4, theo = true, tl = .8 } })
T("do_mat", "Đỏ mặt hai má", N, "mat", 1, 1.6, { { "bat", h = "do_mat", m = { 255, 90, 110 }, s = .42, x = -.38, y = -.16, em = true, vao = .25 }, { "bat", h = "do_mat", m = { 255, 90, 110 }, s = .42, x = .38, y = -.16, em = true, vao = .25 } })
T("me_tim", "Tim bay lên quanh đầu (mê mẩn)", N, "dau", 1, 2, { { "boc", h = "tim", m = { DO, HONG }, n = 8, d = 1.1, v = 1.5, bx = 1.4, y = .2, s = .25, s2 = .6, lac = .25, q0 = 18 } })
T("tim_dap", "Tim to đập thình thịch", N, "dau", 1, 1.5, { { "bat", h = "tim", m = DO, s = .9, y = 1.2, nhip = .14, hz = 2.4 } })
T("tim_vo", "Tim vỡ đôi, mảnh rơi", N, "dau", 1, 1.4, { { "bat", h = "tim", m = DO, s = .9, y = 1.2, het0 = .45, ra = .02 }, { "bat", h = "tim_vo", m = DO, s = .95, y = 1.2, t0 = .45, rung = .04 }, { "toa", h = "manh", m = DO, t0 = .45, n = 9, v = 4, g = 9, y = 1.2, s = .3, q = 300, d = .9 } })
T("bong_den", "Bóng đèn ý tưởng bật sáng", N, "dau", 1, 1.4, { { "bat", h = "tia_xoe", m = VANG, s = 2.4, y = 1.35, q = 30, t0 = .12, z = .1 }, { "bat", h = "den_tron", s = .95, y = 1.35 } })
T("cham_than", "Dấu chấm than bật", N, "dau", 1, 1, { { "bat", h = "than", m = DO, s = 1.15, y = 1.35, vao = .12, rung = .02 } })
T("cham_hoi", "Dấu chấm hỏi bật, lắc", N, "dau", 1, 1.4, { { "bat", h = "hoi", m = VANG, s = 1.1, y = 1.35, lac = 14, hz = 1.2 } })
T("ba_cham_hoi", "Ba dấu hỏi lệch nhịp (hoang mang)", N, "dau", 1, 1.6, { { "bat", h = "hoi", m = LAM, n = 3, cach = .14, s = .75, x = -.75, dx = .75, y = 1.2, q0 = -18, dq = 18, nhun = .1, hz = 2 } })
T("than_hoi", "Dấu !? sửng sốt", N, "dau", 1, 1.1, { { "bat", h = "than_hoi", m = DO, s = 1.2, y = 1.35, vao = .1, rung = .03 } })
T("ba_cham", "Ba chấm im lặng hiện lần lượt", N, "dau", 1, 1.8, { { "bat", h = "dia", m = TRANG, n = 3, cach = .3, s = .28, x = -.38, dx = .38, y = 1.15 } })
T("xoan_chong", "Xoắn ốc chóng mặt quay trên đầu", N, "dau", 1, 1.8, { { "bat", h = "xoan", m = TIM, s = .9, y = 1.2, q = 260 } })
T("sao_choang", "Sao bay vòng quanh đầu (choáng)", N, "dau", 1, 2, { { "quay", h = "sao5", m = VANG, n = 5, r = .95, y = .75, s = .45, v = .9 } })
T("chim_choang", "Chim con bay vòng quanh đầu", N, "dau", 1, 2, { { "quay", h = "chim", n = 3, r = .95, y = .8, s = .55, v = .8, nhun = .1 } })
T("ngu_zzz", "Zzz ngủ bay lên", N, "dau", 1, 2.4, { { "boc", h = "zet", m = LAM, n = 3, d = 1.4, goc = 60, xoe = 10, v = 1.2, x = .5, y = .5, bx = .05, s = .25, s2 = .8, lac = .12, q0 = 12 } })
T("bong_ngu", "Bong bóng mũi phập phồng khi ngủ", N, "mat", 2, 2, { { "bat", h = "bong", m = NUOC, s = .45, x = .16, y = -.1, nhip = .35, hz = .8 } })
T("u_am", "Vạch u ám đen phủ đầu (thất vọng)", N, "dau", 1, 1.6, { { "bat", h = "ui", m = { 60, 40, 110 }, s = 1.35, y = .55, em = true, vao = .3, a = .85 } })
T("may_mua_dau", "Mây đen mưa riêng trên đầu", N, "dau", 1, 2.2, { { "boc", h = "giot", m = LAM, n = 12, d = .5, goc = 270, xoe = 0, v = 1, g = 9, bx = 1.2, y = 1.1, s = .13, s2 = .17 }, { "bat", h = "khoi", m = { 110, 110, 130 }, s = 1.7, y = 1.45 } })
T("hon_lia_xac", "Hồn lìa khỏi xác bay lên", N, "dau", 1, 1.8, { { "bat", h = "ma", m = TRANG, s = .85, x = .3, y = .5, vy = 1.2, em = true, vao = .4, lac = 10, hz = 1, a = .8, ra = .5 } })
T("not_nhac", "Nốt nhạc bay", N, "dau", 1, 2, { { "boc", h = { "not1", "not2" }, m = { LAM, HONG, VANG }, n = 5, d = 1.2, goc = 70, xoe = 40, v = 1.4, x = .4, y = .2, s = .3, s2 = .65, lac = .25, q0 = 16 } })
T("halo", "Hào quang thiên thần trên đầu", N, "dau", 2, 1.8, { { "bat", h = "quang", m = VANG, s = 1.8, y = 1, a = .5, z = .1 }, { "bat", h = "halo", s = 1.2, y = 1, nhun = .07, hz = 1 } })
T("sat_khi", "Sát khí tím bốc quanh người", N, "dau", 1, 1.8, { { "boc", h = "lua", m = { { 120, 40, 190 }, { 70, 20, 130 } }, n = 14, d = .7, v = 1.8, bx = 2.2, y = -.3, s = .9, s2 = .3, z = -.4, a = .85 }, { "bat", h = "quang", m = { 120, 30, 200 }, s = 3.6, a = .5, z = -.5 } })
T("mat_loe", "Mắt loé sáng (gian, quyết tâm)", N, "mat", 1, .7, { { "vong", h = "nhang", m = TRANG, x = .26, y = .06, s = .2, s2 = 1.5, d = .45, q = 90, z = .4 }, { "vong", h = "quang", m = DO, x = .26, y = .06, s = .2, s2 = 1.3, d = .6, z = .35 } })
T("rang_loe", "Răng loé sáng (cười tự tin)", N, "mat", 1, .7, { { "vong", h = "lap", m = TRANG, x = .16, y = -.28, s = .1, s2 = 1, d = .6, q = 120, z = .4 } })
T("hai_net_giat", "Nét giật mình trên đầu", N, "dau", 1, .6, { { "bat", h = "hai_net", m = TRANG, s = 1, y = 1.05, vao = .07 } })
T("run_ret", "Nét run rẩy hai bên người", N, "dau", 2, 1.4, { { "bat", h = "mui", m = NUOC, s = .9, x = .95, tl = .6, rung = .04 }, { "bat", h = "mui", m = NUOC, s = .9, x = -.95, tl = .6, rung = .04 } })
T("chay_nuoc_dai", "Chảy nước miếng thèm", N, "mat", 2, 1.6, { { "boc", h = "giot", m = NUOC, n = 2, d = .8, goc = 270, xoe = 0, v = .25, g = 2.2, x = .16, y = -.34, bx = .03, s = .24, s2 = .4, mo = 6 } })
T("tim_trong_mat", "Mắt hoá trái tim", N, "mat", 2, 1.4, { { "bat", h = "tim", m = DO, s = .5, x = -.25, y = .05, nhip = .14, hz = 3 }, { "bat", h = "tim", m = DO, s = .5, x = .25, y = .05, nhip = .14, hz = 3 } })

---------------------------------------------------------------- 2. VA CHẠM / HÀNH ĐỘNG
N = "va_cham"
T("trung_dam", "Trúng đấm: sao nổ + vòng + vụn", N, "vat", 1, .6, { { "vong", h = "no", m = VANG, s = .5, s2 = 2.1, d = .35, mo = 3, q = 40 }, { "vong", h = "no_nhon", m = TRANG, s = .3, s2 = 1.3, d = .28, mo = 3 }, { "toa", h = "net", m = TRANG, n = 12, v = 11, ma = 5, s = .16, tl = 4, theo = true, d = .4, r0 = .5 }, { "may", x = .15, y = .15, q = 1.2, tat = 9, hz = 18 } })
T("tat", "Cái tát: bàn tay in + nét văng", N, "mat", 1, .8, { { "vong", h = "no", m = { 255, 120, 80 }, s = .6, s2 = 2, d = .3, mo = 3 }, { "bat", h = "tat", m = { 255, 110, 110 }, s = 1.05, vao = .07, q0 = -15, ra = .3 }, { "may", x = .12, q = 2, tat = 9, hz = 18 } })
T("goc_dau", "Cốc đầu: sao bật + cục u", N, "dau", 2, 1.2, { { "vong", h = "dam", m = VANG, y = .75, s = .3, s2 = 1.4, d = .25, mo = 3 }, { "bat", h = "dia", m = { 255, 120, 120 }, y = .78, s = .42, t0 = .12, nhip = .08, hz = 4 } })
T("vet_chem", "Vệt chém cong", N, "vat", 1, .4, { { "bat", h = "chem", m = TRANG, s = 2.6, vao = .06, q0 = -30, vx = .4, ra = .2 }, { "toa", h = "nhang", m = VANG, n = 6, v = 4, s = .3, d = .35, t0 = .04 } })
T("tia_lua", "Tia lửa kim loại toé", N, "vat", 1, .6, { { "toa", h = "net", m = { VANG, CAM, TRANG }, n = 22, v = 9, ma = 3, g = 9, s = .09, tl = 5, theo = true, xoe = 200, d = .55 }, { "vong", h = "quang", m = VANG, s = .6, s2 = 1.8, d = .2 } })
T("be_dat", "Dậm đất: vòng sóng + bụi rìa", N, "chan", 1, .8, { { "vong", h = "vong_mem", m = KHOI, nam = true, s = .5, s2 = 5, d = .5 }, { "toa", h = "khoi2", m = NAU, n = 8, goc = 10, xoe = 30, v = 5, ma = 4, s = .6, d = .7, em = true, s2 = .9, mo = 2 }, { "toa", h = "khoi2", m = NAU, n = 8, goc = 170, xoe = 30, v = 5, ma = 4, s = .6, d = .7, em = true, s2 = .9, mo = 2 }, { "may", y = .2, tat = 8, hz = 16 } })
T("nut_dat", "Nứt đất dưới chân", N, "chan", 2, 1.6, { { "bat", h = "nut", m = DEN, nam = true, s = 4, vao = .12, ra = .4, z = 0 }, { "toa", h = "da", m = { 150, 140, 130 }, n = 9, goc = 90, xoe = 120, v = 5, g = 14, ma = .5, s = .35, q = 400, d = .9, san = .1 } })
T("nga_phich", "Ngã phịch: bụi phì hai bên", N, "chan", 1, .8, { { "toa", h = "khoi2", m = KHOI, n = 12, goc = 20, xoe = 40, v = 4, ma = 3.5, s = .5, s2 = 1, em = true, d = .7, mo = 2 }, { "toa", h = "khoi2", m = KHOI, n = 12, goc = 160, xoe = 40, v = 4, ma = 3.5, s = .5, s2 = 1, em = true, d = .7, mo = 2 } })
T("dam_may_danh_nhau", "Đám bụi đánh nhau (hoạt hình)", N, "vat", 1, 2, { { "boc", h = "khoi2", m = KHOI, n = 26, d = .55, v = .8, xoe = 360, bx = 2, by = 1.6, s = 1, s2 = 1.4, mo = 6, z = 0 }, { "boc", h = { "no_nhon", "sao5", "gian", "dam" }, m = { VANG, DO, TRANG }, n = 7, d = .4, v = 3.5, ma = 2, xoe = 360, bx = 1.2, by = 1, s = .4, s2 = .6, z = .5 }, { "may", x = .05, y = .05, hz = 14 } })
T("vo_vun", "Vật vỡ thành mảnh rơi xuống đất", N, "vat", 1, 1.2, { { "toa", h = "manh", m = { { 220, 235, 245 }, { 170, 200, 220 } }, n = 16, goc = 90, xoe = 300, v = 5, g = 13, ma = 1, s = .42, s2 = .3, q = 500, d = 1.15, san = -1.2, mo = 6 }, { "vong", h = "no", m = TRANG, s = .4, s2 = 1.8, d = .18 } })
T("vo_kinh", "Nứt kính trên màn hình", N, "man", 2, 1.4, { { "bat", h = "nut", man = true, m = TRANG, s = 1.1, vao = .05, ra = .05, y = .06 }, { "phu", h = "dac", m = TRANG, het0 = .12, vao = .01, ra = .1, a = .7 } })
T("roi_bop", "Vật rơi bộp: vòng bụi nhỏ", N, "chan", 1, .5, { { "toa", h = "khoi2", m = KHOI, n = 8, goc = 90, xoe = 180, v = 2.4, ma = 4, s = .25, s2 = .5, em = true, d = .5, mo = 2 }, { "toa", h = "net", m = TRANG, n = 4, goc = 90, xoe = 130, v = 5, r0 = .4, s = .12, tl = 3, theo = true, d = .25 } })
T("hat_tung", "Đổ vãi hạt (gạo, kẹo, xu)", N, "vat", 2, 1.4, { { "toa", h = "dia", m = { { 250, 245, 230 }, { 235, 225, 200 } }, n = 26, goc = 60, xoe = 90, v = 4, g = 13, ma = .6, s = .13, s2 = .12, d = 1.4, san = -1.4, mo = 8, tre = .4 } })

---------------------------------------------------------------- 3. KHÓI / BỤI / DI CHUYỂN
N = "khoi_bui"
T("bui_chay", "Cụm bụi dưới chân khi chạy", N, "chan", 1, 1.5, { { "boc", h = "khoi2", m = NAU, n = 10, d = .55, goc = 165, xoe = 40, v = 2.2, ma = 2, y = .1, bx = .4, s = .2, s2 = .6 } })
T("bui_phong", "Phóng vụt đi: bụi + nét còn lại", N, "chan", 1, .9, { { "toa", h = "khoi2", m = KHOI, n = 12, goc = 170, xoe = 50, v = 4.5, ma = 3, s = .5, s2 = 1, em = true, d = .85, mo = 2 }, { "toa", h = "net", m = TRANG, n = 7, goc = 0, xoe = 8, v = 14, ma = 4, y = 1.4, bx = .4, s = .12, tl = 9, d = .4 } })
T("bui_xe", "Bụi sau bánh xe", N, "chan", 2, 1.6, { { "boc", h = "khoi", m = NAU, n = 12, d = .9, goc = 165, xoe = 30, v = 3.2, ma = 1.4, y = .2, s = .4, s2 = 1.4 } })
T("khoi_xa", "Khói ống xả phụt từng nhịp", N, "vat", 2, 1.8, { { "boc", h = "khoi2", m = { 120, 120, 125 }, n = 5, d = .9, goc = 170, xoe = 16, v = 2, ma = 1, bx = .05, s = .15, s2 = .7 } })
T("khoi_nhe", "Khói mảnh bốc lên", N, "vat", 1, 2.4, { { "boc", h = "khoi2", m = KHOI, n = 8, d = 1.5, v = 1.2, ma = .4, xoe = 10, bx = .08, s = .15, s2 = .7, lac = .2, a = .8 } })
T("khoi_day", "Khói đen dày cuộn", N, "vat", 1, 2.4, { { "boc", h = { "khoi", "khoi2" }, m = { { 70, 70, 76 }, { 95, 95, 100 } }, n = 16, d = 1.3, v = 2, ma = .5, xoe = 24, bx = .7, s = .5, s2 = 1.6, lac = .15 } })
T("khoi_bum", "Bùm khói: hiện / biến mất", N, "vat", 1, .9, { { "toa", h = { "khoi", "khoi2" }, m = KHOI, n = 16, v = 4.5, ma = 3.2, s = .9, s2 = 1.5, em = true, d = .85, mo = 2.2 }, { "toa", h = "sao5", m = VANG, n = 6, v = 6, ma = 3, s = .35, q = 200, d = .7 } })
T("suong_chan", "Sương là là mặt đất", N, "chan", 2, 3, { { "boc", h = "mem", m = { 220, 230, 245 }, n = 12, d = 2, goc = 0, xoe = 10, v = .5, bx = 5, y = .3, s = 1.6, s2 = 2.4, tl = 2, a = .55, het = .3 } })
T("bui_nang", "Hạt bụi trong nắng", N, "man", 2, 3, { { "roi", h = "dom", m = { 255, 240, 190 }, n = 34, v = .03, s = .018, lac = .05, hz = .2, a = .8 } })
T("hoi_nong", "Hơi nóng bốc (đồ ăn, trà)", N, "vat", 1, 2.4, { { "boc", h = "mui", m = TRANG, n = 3, d = 1.3, v = .7, xoe = 8, bx = .6, s = .35, s2 = .6, tl = .7, a = .75, lac = .06 } })
T("mui_hoi", "Mùi hôi xanh lượn sóng + ruồi", N, "vat", 1, 2.4, { { "boc", h = "mui", m = { 140, 200, 60 }, n = 4, d = 1.2, v = .8, xoe = 10, bx = 1, s = .4, s2 = .8, tl = .7 }, { "quay", h = "ruoi", n = 3, r = .8, y = .5, s = .3, v = 1.1, nhun = .25 } })
T("thoi_phu", "Thổi phù: luồng gió từ miệng", N, "mat", 2, .9, { { "boc", h = "net", m = TRANG, n = 9, d = .4, goc = 0, xoe = 22, v = 6, ma = 2, y = -.3, bx = .05, s = .1, s2 = .16, tl = 5, theo = true }, { "boc", h = "khoi2", m = KHOI, n = 4, d = .5, goc = 0, xoe = 20, v = 4, ma = 2, y = -.3, s = .12, s2 = .4 } })
T("bot_phun", "Bột trắng phụt", N, "vat", 2, 1.2, { { "toa", h = "khoi2", m = { 250, 250, 250 }, n = 22, goc = 0, xoe = 40, v = 8, ma = 4, g = .8, s = .3, s2 = .9, em = true, d = 1.1, mo = 1.8, tre = .25 } })
T("dau_chan", "Dấu chân in dần", N, "chan", 2, 2.4, { { "buoc", h = "dau_chan", m = { 245, 235, 215 }, n = 6, s = .9, tl = .6, d = 1.6, q0 = 90, a = .8 } })

---------------------------------------------------------------- 4. NƯỚC
N = "nuoc"
T("giot_roi", "Giọt rơi, chạm đất bắn gợn", N, "vat", 1, 1.2, { { "toa", h = "giot", m = NUOC, n = 1, v = .01, g = 12, s = .3, s2 = .3, d = .75, q0 = 0, mo = 30, san = -1.2 }, { "vong", h = "vong_mem", m = NUOC, nam = true, y = -1.2, t0 = .42, s = .1, s2 = 1.2, d = .6 }, { "toa", h = "giot", m = NUOC, t0 = .42, y = -1.2, n = 5, goc = 90, xoe = 110, v = 2.2, g = 9, s = .15, theo = true, d = .45 } })
T("nuoc_ban", "Nước bắn toé", N, "vat", 1, .9, { { "toa", h = "giot", m = { NUOC, LAM }, n = 22, goc = 90, xoe = 150, v = 6.5, g = 11, ma = .8, s = .36, theo = true, d = .9 }, { "vong", h = "vong_mem", m = NUOC, nam = true, s = .3, s2 = 2.4, d = .6 } })
T("nuoc_xit", "Vòi xịt nước liên tục", N, "hai", 1, 1.6, { { "boc", h = "giot", m = { NUOC, LAM }, n = 34, d = .7, goc = 25, xoe = 8, v = 6, g = 6, ma = .3, bx = .05, s = .16, s2 = .34, theo = true } })
T("vung_nuoc", "Vũng nước loang", N, "chan", 2, 2, { { "bat", h = "vung", m = { 120, 190, 240 }, nam = true, s = 2.6, em = true, vao = 1, a = .75, ra = .3, z = 0 } })
T("gon_nuoc", "Gợn nước vòng liên tiếp", N, "chan", 1, 1.6, { { "vong", h = "vong_mem", m = NUOC, nam = true, n = 4, cach = .3, s = .1, s2 = 2.2, d = .7 } })
T("bong_bong", "Bong bóng xà phòng bay", N, "vat", 1, 2.6, { { "boc", h = "bong", m = { NUOC, { 255, 210, 240 }, { 220, 255, 230 } }, n = 12, d = 1.6, v = 1.3, ma = .4, xoe = 70, bx = 1, s = .12, s2 = .5, lac = .2, mo = 12 } })
T("bot_xa_phong", "Bọt xà phòng sủi thành đám", N, "vat", 1, 2, { { "boc", h = "dia", m = { TRANG, { 235, 245, 255 } }, n = 26, d = 1, v = .25, bx = 1.8, by = .5, s = .12, s2 = .5, mo = 8 } })
T("phun_nuoc_mieng", "Phun nước khỏi miệng (bất ngờ)", N, "mat", 1, .9, { { "boc", h = "giot", m = { NUOC, TRANG }, n = 26, d = .55, goc = 8, xoe = 36, v = 5.5, g = 5, ma = 1, y = -.3, bx = .05, s = .12, s2 = .28, theo = true } })

---------------------------------------------------------------- 5. LỬA / ĐIỆN / NỔ
N = "lua_dien"
T("lua_nho", "Lửa nhỏ (nến, diêm, bùa)", N, "vat", 1, 2.4, { { "bat", h = "quang", m = CAM, s = 1.4, nhip = .1, hz = 5, a = .6, z = 0 }, { "boc", h = "lua_c", n = 5, d = .45, v = .5, xoe = 8, bx = .05, s = .45, s2 = .15, mo = 5 }, { "den", m = CAM, sang = 2, tam = 8, chap = true } })
T("lua_to", "Lửa lớn bùng", N, "vat", 1, 2.4, { { "bat", h = "quang", m = CAM, s = 4, y = .6, nhip = .06, hz = 5, a = .5, z = -.2 }, { "boc", h = "lua_c", n = 18, d = .7, v = 2.2, xoe = 24, bx = 1.3, s = 1.1, s2 = .3, mo = 5 }, { "boc", h = "dom", m = VANG, n = 12, d = 1, v = 2.6, bx = 1.2, s = .12, s2 = .04, lac = .3 }, { "den", m = CAM, sang = 4, tam = 14, chap = true } })
T("no_bum", "Nổ bùm hoạt hình", N, "vat", 1, 1.1, { { "vong", h = "quang", m = TRANG, s = 2, s2 = 6, d = .2 }, { "vong", h = "no", m = CAM, s = .6, s2 = 4, d = .4, mo = 3, q = 30 }, { "vong", h = "no_tron", m = VANG, s = .4, s2 = 2.6, d = .38, mo = 3, z = .1 }, { "toa", h = "khoi2", m = { { 90, 85, 85 }, { 130, 120, 115 } }, t0 = .2, n = 16, v = 6.5, ma = 2.4, r0 = .5, s = .6, s2 = 1.3, em = true, d = .95, mo = 2 }, { "toa", h = "da", m = { 90, 80, 75 }, n = 9, v = 8, g = 12, s = .3, q = 400, d = .9 }, { "may", x = .3, y = .3, q = 2, tat = 5, hz = 16 } })
T("chay_xem", "Cháy xém: mặt ám khói, khói đỉnh đầu", N, "dau", 2, 1.8, { { "bat", h = "mem", m = DEN, s = 1.8, em = true, vao = .1, a = 1, z = .6 }, { "boc", h = "khoi2", m = { 90, 90, 95 }, n = 6, d = 1.1, v = 1.4, y = .6, xoe = 14, s = .2, s2 = .7, lac = .1 } })
T("dien_giat", "Điện giật quanh người", N, "dau", 1, 1.2, { { "set", so = 5, quanh = 1.1, n = 5, zig = .25, m = { 255, 240, 120 }, s = .15 }, { "bat", h = "quang", m = { 120, 200, 255 }, s = 3.4, a = .55, nhay = 10, z = -.2 } })
T("set_danh", "Sét đánh từ trời", N, "chan", 1, .7, { { "set", den = { .3, 7, 0 }, n = 9, zig = .6, m = { 255, 245, 160 }, s = .42 }, { "vong", h = "no", m = VANG, s = .5, s2 = 2.4, d = .35, mo = 3 }, { "phu", m = TRANG, het0 = .14, vao = .01, ra = .12, a = .7 } })
T("chap_dien", "Chập điện: tia xẹt ngắt quãng", N, "vat", 2, 1.2, { { "set", so = 2, quanh = .45, n = 4, zig = .2, m = { 160, 220, 255 }, s = .13 }, { "toa", h = "net", m = VANG, t0 = .3, n = 8, v = 5, g = 8, s = .06, tl = 4, theo = true, d = .5 }, { "toa", h = "net", m = VANG, t0 = .75, n = 8, v = 5, g = 8, s = .06, tl = 4, theo = true, d = .4 } })
T("phao_hoa", "Pháo hoa nổ trên trời", N, "vat", 1, 1.6, { { "toa", h = "dom", m = VANG, n = 1, v = 5, ma = 1, y = -2.2, goc = 90, xoe = 0, s = .25, s2 = .1, d = .5, mo = 8 }, { "toa", h = "dom", m = { HONG, VANG, LAM }, t0 = .45, n = 36, v = 7, ma = 2.6, g = 1.5, s = .24, d = 1.15, deu = .85 }, { "vong", h = "quang", m = TRANG, t0 = .45, s = .6, s2 = 3.2, d = .25 } })

---------------------------------------------------------------- 6. ÁNH SÁNG / PHÉP
N = "anh_sang"
T("tia_ban", "Tia bắn A→B + loé đầu + trúng", N, "hai", 1, .8, { { "tia", h = "dai", m = DO, s = .5, d = .6 }, { "tia", h = "dai", m = TRANG, cung = true, s = .2, d = .6, rung = 2 }, { "vong", h = "quang", m = DO, s = .4, s2 = 1.6, d = .4 } })
T("tia_trung", "Điểm tia trúng: sao + vòng + lửa", N, "vat", 1, .6, { { "vong", h = "no_nhon", m = TRANG, s = .3, s2 = 1.5, d = .3, mo = 3 }, { "vong", h = "vong", m = DO, s = .3, s2 = 2, d = .45 }, { "toa", h = "net", m = { VANG, DO }, n = 14, v = 7, g = 6, s = .08, tl = 4, theo = true, d = .5 } })
T("loe_sang", "Chấm loé bốn cánh", N, "vat", 1, .5, { { "vong", h = "nhang", m = TRANG, s = .2, s2 = 2, d = .45, q = 60 }, { "vong", h = "quang", m = VANG, s = .3, s2 = 1.5, d = .4 } })
T("tia_xoe_sau", "Tia sáng xoè quay sau vật (khoe)", N, "vat", 1, 2, { { "bat", h = "tia_xoe", m = VANG, s = 5, q = 25, z = -.6, vao = .3 }, { "bat", h = "quang", m = VANG, s = 3, z = -.5, a = .7 } })
T("vat_lap_lanh", "Vật lấp lánh mới tinh", N, "vat", 1, 1.6, { { "boc", h = "lap", m = { TRANG, VANG }, n = 6, d = .6, v = .05, bx = 1.6, by = 1.4, s = .05, s2 = .55, mo = 2 } })
T("vet_bong_luot", "Vệt bóng lướt qua mặt vật", N, "vat", 2, .7, { { "bat", h = "dai", m = TRANG, s = .5, tl = 4, q0 = -60, x = -1.4, vx = 2.8, a = .75, vao = .05 } })
T("hao_quang", "Hào quang nở quanh vật", N, "vat", 1, 1.8, { { "bat", h = "quang", m = VANG, s = 4, em = true, vao = .4, nhip = .06, hz = 1, z = -.4, a = .8, ra = .4 }, { "vong", h = "vong_mem", m = VANG, n = 3, cach = .5, s = .6, s2 = 4, d = .8, z = -.3 } })
T("vong_phep", "Vòng phép dưới chân", N, "chan", 2, 2, { { "bat", h = "vong", nam = true, m = LAM, s = 4, q = 40, em = true, vao = .3 }, { "bat", h = "sao5", nam = true, m = LAM, s = 3, q = -60, em = true, vao = .3, a = .6 }, { "boc", h = "dom", m = LAM, n = 14, d = 1, v = 2, bx = 3, xoe = 0, s = .18, s2 = .05 } })
T("bui_tien", "Bụi tiên rắc xuống", N, "vat", 2, 2, { { "boc", h = { "nhang", "dom" }, m = { VANG, { 255, 240, 190 } }, n = 26, d = 1.2, goc = 270, xoe = 50, v = .8, g = .6, bx = 1, s = .42, s2 = .12, lac = .15 } })
T("dich_chuyen", "Dịch chuyển: cột sáng + vòng", N, "chan", 2, .9, { { "bat", h = "dai", m = LAM, s = 1.6, tl = 4, q0 = 90, y = 2.6, vao = .08, ra = .3, a = .85 }, { "vong", h = "vong_mem", nam = true, m = LAM, n = 3, cach = .12, s = 3, s2 = .4, d = .5 }, { "boc", h = "dom", m = TRANG, n = 16, d = .6, v = 6, xoe = 0, bx = 1.4, s = .16, s2 = .05 } })
T("hut_vao", "Hút hạt sáng vào một điểm (nạp lực)", N, "vat", 2, 1.2, { { "quay", h = "dom", m = LAM, n = 10, r = 1.8, dung = true, v = 1.2, thu = .95, s = .25 }, { "bat", h = "quang", m = LAM, s = 1.8, em = true, vao = 1, a = .9 } })
T("bao_ve", "Khiên bong bóng bảo vệ", N, "vat", 2, 1.6, { { "bat", h = "bong", m = LAM, s = 3.4, vao = .2, nhip = .02, hz = 2 } })
T("hoi_mau", "Dấu cộng xanh bay lên (hồi phục)", N, "vat", 2, 1.6, { { "boc", h = "sai", m = XANH, n = 8, d = .9, v = 1.4, xoe = 10, bx = 1.4, s = .25, s2 = .4, q0 = 0 }, { "bat", h = "quang", m = XANH, s = 2.4, a = .4, z = -.2 } })
T("len_cap", "Lên cấp: cột sáng + mũi tên bay lên", N, "chan", 2, 1.4, { { "vong", h = "vong_mem", nam = true, m = VANG, s = .5, s2 = 4, d = .6 }, { "boc", h = "dai", m = VANG, n = 8, d = .6, v = 5, xoe = 0, bx = 2, s = .12, s2 = .06, tl = 1, a = .9 }, { "boc", h = "lap", m = VANG, n = 10, d = .8, v = 3, xoe = 0, bx = 2, s = .2, s2 = .45 } })
T("nang_xien", "Nắng xiên qua cửa sổ", N, "man", 2, 3, { { "phu", h = "non", m = { 255, 235, 180 }, s = 1.5, x = .1, y = .1, tl = .5, q0 = 24, a = .5, vao = .4, ra = .4 }, { "phu", h = "non", m = { 255, 235, 180 }, s = 1.5, x = -.05, y = .12, tl = .3, q0 = 24, a = .4, vao = .4, ra = .4, nhay = .3 } })
T("den_roi", "Đèn rọi sân khấu lên nhân vật", N, "chan", 1, 2, { { "bat", h = "non", m = { 255, 250, 210 }, s = 6, tl = .6, y = 2.8, em = true, vao = .15, a = .8, z = -.2 }, { "bat", h = "vung", nam = true, m = { 255, 250, 210 }, s = 3.2, em = true, vao = .15, a = .6 } })

---------------------------------------------------------------- 7. TIỀN / ĐỒ VẬT / MẠNG XÃ HỘI
N = "do_vat"
T("xu_bay", "Xu bay vòng cung về ví / người", N, "hai", 1, 1.4, { { "bay", h = "xu", n = 9, s = .42, lat = 3, cao = .9 } })
T("xu_bat", "Một đồng xu nảy lên xoay", N, "vat", 1, .9, { { "bat", h = "xu", s = .7, vy = 1.4, lat = 4, vao = .06 }, { "toa", h = "nhang", m = VANG, t0 = .3, y = 1.2, n = 7, v = 3, s = .3, d = .5 } })
T("mua_tien", "Mưa tiền giấy", N, "man", 1, 3, { { "roi", h = "tien", n = 26, v = .35, s = .1, lat = 1.3, q = 90, q0 = 10, lac = .05 } })
T("tien_bay_mat", "Tiền mọc cánh bay mất", N, "vat", 2, 1.6, { { "boc", h = "tien", n = 6, d = 1.2, goc = 60, xoe = 60, v = 2.6, ma = .3, s = .4, s2 = .7, lac = .25, hz = 2, q0 = 30 } })
T("no_xu", "Nổ hũ: xu văng tung", N, "vat", 2, 1.4, { { "toa", h = "xu", n = 22, goc = 90, xoe = 150, v = 8, g = 11, ma = .6, s = .42, s2 = .4, q = 300, d = 1.4, mo = 6 }, { "vong", h = "quang", m = VANG, s = 1, s2 = 4, d = .3 } })
T("hat_bay_vat", "Hạt sáng bay từ A về B (giờ, điểm, hồn)", N, "hai", 1, 1.4, { { "bay", h = "dom", m = VANG, n = 16, s = .3, cao = .7, xoe = .9 } })
T("nem_vat", "Vật bay vòng cung xoay (ném)", N, "hai", 2, .7, { { "bay", h = "hop", m = { 230, 120, 70 }, n = 1, d = .65, s = .5, cao = 1, q = 2 } })
T("qua_bat", "Hộp quà bật ra", N, "vat", 2, 1.4, { { "bat", h = "qua", s = 1.1, lac = 8, hz = 3 }, { "toa", h = { "giay", "sao5" }, m = GIAY, t0 = .15, n = 14, goc = 90, xoe = 160, v = 6, g = 7, s = .25, q = 300, d = 1.1 } })
T("thich_bay", "Nút thích bay lên", N, "man", 1, 2, { { "roi", h = { "thich", "tim" }, m = { TRANG, DO }, n = 16, v = -.5, s = .075, lac = .05, q = 20 } })
T("thong_bao", "Chấm thông báo đỏ bật (điện thoại)", N, "vat", 1, 1.2, { { "bat", h = "thong_bao", s = .6, x = .4, y = .4, vao = .12, nhip = .06, hz = 4 } })
T("chuong_reo", "Chuông reo lắc + nét rung", N, "vat", 1, 1.4, { { "bat", h = "chuong", m = VANG, s = .9, y = .6, lac = 18, hz = 5 }, { "bat", h = "hai_net", m = TRANG, s = .7, y = 1.25, nhay = 4 } })
T("dt_rung", "Điện thoại rung: nét hai bên", N, "vat", 1, 1.4, { { "bat", h = "mui", m = TRANG, s = .55, tl = .5, x = .55, rung = .05, nhay = 4 }, { "bat", h = "mui", m = TRANG, s = .55, tl = .5, x = -.55, rung = .05, nhay = 4 }, { "vat", rung = .04 } })
T("chup_anh", "Chụp ảnh: chớp + khung", N, "man", 1, .6, { { "phu", m = TRANG, vao = .02, ra = .4, het0 = .45 }, { "bat", h = "ngam", man = true, m = TRANG, s = .3, vao = .06 } })
T("tich_dung", "Dấu tích đúng xanh", N, "vat", 1, 1.1, { { "bat", h = "dung", m = XANH, s = 1.2, vao = .14 }, { "toa", h = "nhang", m = XANH, n = 8, v = 3, r0 = .5, s = .25, d = .5 } })
T("dau_sai", "Dấu X đỏ", N, "vat", 1, 1.1, { { "bat", h = "sai", m = DO, s = 1.2, vao = .12, rung = .02 } })
T("canh_bao", "Biển cảnh báo nháy", N, "vat", 1, 1.4, { { "bat", h = "canh_bao", s = 1.2, nhip = .08, hz = 3 } })
T("mui_ten_chi", "Mũi tên nhún chỉ xuống vật", N, "vat", 1, 1.8, { { "bat", h = "mui_ten", m = DO, s = .8, y = 1.1, nhun = .25, hz = 3 } })
T("khoanh_tron", "Khoanh tròn đỏ vật", N, "vat", 1, 1.4, { { "bat", h = "vong", m = DO, s = 2, vao = .15, nhip = .04, hz = 3 } })
T("dong_ho", "Đồng hồ trôi nhanh", N, "dau", 2, 1.8, { { "bat", h = "dong_ho", m = TRANG, s = 1, y = 1.35, q = 360, nhip = .04, hz = 4 } })
T("vuong_mien", "Vương miện rơi xuống đầu", N, "dau", 2, 1.4, { { "bat", h = "vuong_mien", s = 1.05, y = 1.7, vy = -.85, vao = .1 }, { "toa", h = "nhang", m = VANG, t0 = .5, y = .9, n = 7, v = 2.5, s = .28, d = .5 } })
T("bong_bay", "Bóng bay thả lên", N, "man", 2, 3, { { "roi", h = "bay_bong", m = GIAY, n = 12, v = -.32, s = .13, lac = .03 } })
T("hon_ma", "Bóng ma lướt ngang", N, "vat", 2, 2, { { "bat", h = "ma", m = { 225, 235, 255 }, s = 1.6, x = -1.5, vx = 3, em = true, vao = .3, lac = 6, hz = 1, nhun = .2, a = .75, ra = .4 } })
T("hon_gio", "Dấu hôn bật lên má", N, "mat", 2, 1.2, { { "bat", h = "moi", s = .5, x = .3, y = -.1, vao = .1 }, { "boc", h = "tim", m = DO, n = 4, d = .8, x = .4, v = 1.2, s = .12, s2 = .3 } })
T("bong_thoai", "Bong bóng thoại bật", N, "dau", 1, 1.8, { { "bat", h = "thoai", m = TRANG, s = 1.5, x = .5, y = 1.3 }, { "bat", chu = "Hả?", m = DEN, s = .42, x = .5, y = 1.42, t0 = .05, z = .4 } })
T("bong_nghi", "Bong bóng suy nghĩ", N, "dau", 1, 1.8, { { "bat", h = "nghi", m = TRANG, s = 1.6, x = .5, y = 1.3 }, { "bat", h = "ba_cham", m = XAM, s = .6, x = .55, y = 1.42, t0 = .05, z = .4 } })
T("bong_het", "Bong bóng hét gai", N, "dau", 1, 1.2, { { "bat", h = "het", m = TRANG, s = 1.9, x = .4, y = 1.4, rung = .03, vao = .1 }, { "bat", chu = "DỪNG!", m = DO, s = .4, x = .4, y = 1.4, rung = .03, z = .4 } })

---------------------------------------------------------------- 8. THỜI TIẾT / TRƯỜNG HẠT
N = "thoi_tiet"
T("mua_rao", "Mưa rào phủ khung", N, "man", 1, 3, { { "roi", h = "net", m = NUOC, n = 70, v = 2.6, ngang = .1, s = .009, tl = 12, q0 = 96, a = .95 } })
T("tuyet_roi", "Tuyết rơi", N, "man", 1, 3, { { "roi", h = { "dom", "dom", "tuyet" }, m = TRANG, n = 60, v = .16, s = .022, lac = .04, q = 60 } })
T("la_roi", "Lá rơi", N, "man", 1, 3, { { "roi", h = "la", m = { { 235, 140, 50 }, { 220, 90, 50 }, { 240, 190, 70 } }, n = 18, v = .25, s = .05, lac = .08, q = 120, lat = .7 } })
T("canh_hoa_roi", "Cánh hoa rơi", N, "man", 1, 3, { { "roi", h = "canh", m = { { 255, 190, 210 }, { 255, 220, 230 } }, n = 24, v = .18, s = .034, lac = .07, q = 140, lat = .9, ngang = .05 } })
T("gio_thoi", "Nét gió lùa ngang", N, "man", 2, 2, { { "net", ngang = 4, n = 12, v = 1.2, dai = .4, s = .012, a = .7 } })
T("phao_giay", "Pháo giấy rơi ăn mừng", N, "man", 1, 3, { { "roi", h = "giay", m = GIAY, n = 60, v = .42, s = .04, lac = .04, lat = 1.6, q = 200 } })
T("phao_giay_ban", "Bắn pháo giấy từ một điểm", N, "vat", 1, 1.6, { { "toa", h = { "giay", "giay", "sao5" }, m = GIAY, n = 34, goc = 70, xoe = 70, v = 11, g = 6, ma = 2, s = .28, s2 = .22, q = 400, d = 1.6, mo = 5 } })
T("dom_dom", "Đom đóm đêm", N, "man", 2, 3, { { "roi", h = "quang", m = { 210, 255, 120 }, n = 18, v = .03, s = .075, lac = .08, hz = .3 } })
T("suong_mu", "Sương mù phủ khung", N, "man", 2, 3, { { "phu", h = "mem", m = { 225, 232, 240 }, s = 1.6, tl = 1.2, x = -.2, x2 = .2, y = -.15, a = .9, vao = .5, ra = .5 }, { "phu", h = "mem", m = { 225, 232, 240 }, s = 1.4, tl = 1.4, x = .25, x2 = -.1, y = -.3, a = .9, vao = .5, ra = .5 } })

---------------------------------------------------------------- 9. CHỮ / SỐ
N = "chu"
T("chu_bat", "Chữ bật nảy", N, "dau", 1, 1.2, { { "bat", chu = "HẢ?!", m = VANG, s = .75, y = 1.35, q0 = -6, vao = .14 } })
T("chu_tuong_thanh", "Chữ tượng thanh trên sao nổ", N, "vat", 1, 1, { { "bat", h = "no", m = DO, s = 2.6, vao = .12, q0 = 8 }, { "bat", chu = "BỐP!", m = VANG, s = .75, vao = .12, q0 = -8, rung = .03, z = .5 } })
T("chu_bay_len", "Chữ nhỏ bay lên rồi mờ", N, "dau", 1, 1.1, { { "bat", chu = "+1", m = XANH, s = .6, y = .9, vy = 1, vao = .1, ra = .4 } })
T("chu_rung", "Chữ rung sợ hãi", N, "dau", 2, 1.4, { { "bat", chu = "AAAA!", m = DO, s = .7, y = 1.35, rung = .06, vao = .06 } })
T("chu_to_man", "Chữ to giữa màn hình", N, "man", 1, 1.4, { { "bat", chu = "BA NGÀY SAU", man = true, m = TRANG, s = .06, vao = .16 } })
T("chu_dap", "Chữ đập từ to về nhỏ", N, "man", 1, 1.2, { { "bat", chu = "THẤT BẠI", man = true, m = DO, s = .085, vao = .1, q0 = -8, rung = .003 }, { "may", x = .1, y = .1, tat = 10, hz = 18 } })
T("chu_go", "Chữ gõ máy từng ký tự", N, "man", 1, 2, { { "go", chu = "Đêm hôm đó...", man = true, m = TRANG, s = .05 } })
T("so_chay", "Số chạy tăng / giảm", N, "dau", 1, 1.8, { { "so", m = VANG, so0 = 0, so1 = 999, s = .7, y = 1.3 } })
T("dem_nguoc", "Đếm ngược 3-2-1", N, "man", 1, 3, { { "so", man = true, buoc = true, so0 = 3, so1 = 0, m = VANG, s = .2 } })
T("dong_ho_so", "Giờ số chạy (08:00→00:00)", N, "vat", 2, 2, { { "bat", h = "khung", m = { 40, 36, 50 }, s = 2, z = .2 }, { "so", gio = true, so0 = 480, so1 = 0, m = { 255, 80, 70 }, s = .5 } })
T("nhan_ten", "Nhãn giới thiệu tên nhân vật", N, "dau", 1, 2, { { "bat", h = "khung", m = VANG, s = 1.9, y = 1.3, vao = .18 }, { "bat", chu = "ANH BA", m = TRANG, s = .34, y = 1.3, vao = .18, z = .5 } })
T("dong_dau", "Con dấu đóng cộp", N, "man", 2, 1.4, { { "bat", h = "khung", man = true, m = DO, s = .34, q0 = -12, vao = .08, a = .95 }, { "bat", chu = "TỪ CHỐI", man = true, m = TRANG, s = .05, q0 = -12, vao = .08 }, { "may", y = .12, tat = 10, hz = 18 } })

---------------------------------------------------------------- 10. MÀN HÌNH / CHUYỂN CẢNH
N = "man_hinh"
T("chop_trang", "Chớp trắng", N, "man", 1, .3, { { "phu", m = TRANG, vao = .03, ra = .25 } })
T("chop_do", "Chớp màu cảnh báo nháy", N, "man", 1, 1.2, { { "phu", h = "toi_goc", m = DO, s = 1.1, nhay = 2.5, a = .9 } })
T("mo_den", "Mờ dần về đen rồi sáng lại", N, "man", 1, 1.2, { { "phu", m = DEN, vao = .4, ra = .4 } })
T("toi_goc", "Tối bốn góc (căng thẳng)", N, "man", 1, 2, { { "phu", h = "toi_goc", m = DEN, s = 1.05, vao = .3, ra = .3 } })
T("toi_goc_dap", "Tối góc đập theo nhịp tim", N, "man", 2, 2, { { "phu", h = "toi_goc", m = { 90, 0, 0 }, s = 1.1, nhay = 1.6, vao = .2 } })
T("net_tap_trung", "Nét dồn vào nhân vật", N, "man", 1, 1.2, { { "net", m = TRANG, n = 46, trong = .24 } })
T("net_den_soc", "Nét đen dồn (sốc)", N, "man", 1, 1, { { "net", m = DEN, n = 60, trong = .25, s = .04 }, { "mau", bh = -.6, tp = .25, vao = .04 } })
T("net_toc_do", "Nét tốc độ ngang", N, "man", 1, 1.2, { { "net", ngang = 0, n = 30, v = 4, dai = .6, s = .014, chua = .08 } })
T("khoe_tron", "Khép mống mắt tròn vào nhân vật", N, "man", 1, 1.2, { { "phu", h = "vet_lo", m = DEN, tl = 1, s = 9, s2 = 1.6, dong = true, vao = .05, ra = .05 } })
T("quet_mau", "Quẹt mảng màu chuyển cảnh", N, "man", 1, .7, { { "phu", m = VANG, s = 1.3, tl = .8, x = -1.2, x2 = 1.2, q0 = 8, vao = 0, ra = 0, deu = true }, { "phu", m = DO, t0 = .05, s = 1.3, tl = .6, x = -1.2, x2 = 1.2, q0 = 8, vao = 0, ra = 0, deu = true } })
T("quet_khoi", "Mây khói trùm chuyển cảnh", N, "man", 2, .9, { { "phu", h = "khoi", m = TRANG, s = 2.2, tl = 1, x = -1.5, x2 = 1.5, y = -.2, vao = 0, ra = 0, deu = true }, { "phu", h = "khoi", m = { 230, 235, 245 }, s = 2.2, tl = 1, x = -1.6, x2 = 1.4, y = .3, vao = 0, ra = 0, deu = true } })
T("quet_sao", "Ngôi sao phóng to trùm khung", N, "man", 2, .9, { { "phu", h = "sao5", m = VANG, s = .05, s2 = 4.6, tl = 1, dong = true, q = 120, vao = 0, ra = 0 } })
T("hoi_tuong", "Hồi tưởng: viền trắng mờ + màu nâu", N, "man", 1, 2, { { "mau", bh = -.65, m = { 255, 235, 200 }, vao = .3, ra = .3 }, { "phu", h = "toi_goc", m = { 255, 250, 235 }, s = 1.05, vao = .3, ra = .3 } })
T("den_trang", "Đen trắng bi kịch", N, "man", 1, 1.6, { { "mau", bh = -1, tp = .15, vao = .08 } })
T("ma_mi", "Màu lạnh rùng rợn", N, "man", 1, 2, { { "mau", bh = -.35, sang = -.08, m = { 170, 200, 255 } }, { "phu", h = "toi_goc", m = { 10, 10, 40 }, s = 1.05 } })
T("am_ap", "Màu ấm hạnh phúc", N, "man", 2, 2, { { "mau", bh = .15, sang = .04, m = { 255, 230, 190 } }, { "phu", h = "quang", m = { 255, 220, 150 }, s = 1.2, tl = 1, x = .2, y = .4, a = .5 } })
T("tim_vien", "Viền tim hồng quanh khung", N, "man", 2, 2, { { "phu", h = "toi_goc", m = HONG, s = 1.05, a = .8 }, { "roi", h = "tim", m = { DO, HONG }, n = 18, v = -.3, s = .06, lac = .04, q = 20 } })
T("vien_dien_anh", "Hai dải đen điện ảnh", N, "man", 1, 2, { { "phu", m = DEN, s = .2, tl = 4, y = .62, y2 = .5, vao = 0, ra = .2 }, { "phu", m = DEN, s = .2, tl = 4, y = -.62, y2 = -.5, vao = 0, ra = .2 } })
T("mat_nham", "Mí mắt khép mở (POV ngất, tỉnh)", N, "man", 2, 1.6, { { "phu", m = DEN, s = .02, s2 = 1.3, tl = .9, y = .55, dong = true, vao = 0, ra = 0 }, { "phu", m = DEN, s = .02, s2 = 1.3, tl = .9, y = -.55, dong = true, vao = 0, ra = 0 } })

---------------------------------------------------------------- 11. MÁY QUAY
N = "may_quay"
T("rung_manh", "Rung máy mạnh tắt dần", N, "may", 1, .7, { { "may", x = .35, y = .35, q = 2.5, tat = 6, hz = 18 } })
T("rung_nhe", "Rung nhẹ liên tục", N, "may", 1, 2, { { "may", x = .06, y = .06, q = .5, hz = 9 } })
T("cam_tay", "Máy cầm tay trôi nhẹ", N, "may", 2, 4, { { "may", x = .12, y = .1, q = .8, hz = 1.1 } })
T("di_nhanh", "Dí máy nhanh vào mặt", N, "may", 1, .6, { { "may", zoom = .35, vao = .12, ra = .15 } })
T("di_cham", "Dí máy chậm căng thẳng", N, "may", 1, 2.4, { { "may", zoom = .18, vao = 2.2, ra = .1 } })
T("dap_zoom", "Giật zoom rồi về (nhấn mạnh)", N, "may", 1, .5, { { "may", zoom = .2, tat = 9 } })
T("nghieng", "Nghiêng khung (bất ổn)", N, "may", 1, 1.6, { { "may", nghieng = 10, vao = .25, ra = .25 } })
T("chong_chanh", "Chòng chành say", N, "may", 2, 3, { { "may", nghieng = 7, hzq = .5, vao = .4, ra = .4, zoom = .08 }, { "mau", mo = 5, vao = .4 } })
T("lun_xuong", "Giật xuống khi vật nặng rơi", N, "may", 2, .5, { { "may", dy = -.4, tat = 8 } })

---------------------------------------------------------------- 12. ĐÈN + VẬT
N = "den_vat"
T("den_bat", "Bật đèn phòng (nháy rồi sáng)", N, "den", 1, 2, { { "den", m = { 255, 225, 170 }, sang = 3, tam = 18, nhay = 9, het0 = .25 }, { "den", m = { 255, 225, 170 }, sang = 3, tam = 18, t0 = .25 } })
T("den_chap", "Đèn chập chờn", N, "den", 1, 2, { { "den", m = { 255, 235, 200 }, sang = 3, tam = 14, chap = true, nhay = 5 } })
T("den_canh_sat", "Đèn xanh đỏ cảnh sát hắt", N, "den", 1, 2, { { "den", m = DO, m2 = { 60, 100, 255 }, doi = 3, sang = 6, tam = 22 } })
T("hat_mau_mat", "Hắt màu lên mặt (đỏ, xanh TV)", N, "den", 1, 1.8, { { "den", m = DO, sang = 3, tam = 6, chap = true } })
T("vat_rung", "Vật rung bần bật", N, "vat", 1, 1, { { "vat", rung = .08 } })
T("vat_lac", "Vật lắc lư tắt dần (bị đụng)", N, "vat", 1, 1, { { "vat", lac = 14, hz = 4, tat = 4 } })
T("vat_bop", "Bóp giãn đàn hồi khi tiếp đất", N, "vat", 1, .8, { { "vat", bop = .3, hz = 4, tat = 6 } })
T("vat_nhun", "Vật nhún nhảy", N, "vat", 2, 2, { { "vat", nhun = .4, hz = 2 } })
T("vat_bat_ra", "Vật nảy ra từ không", N, "vat", 1, .5, { { "vat", no = .3 } })
T("vat_loe", "Vật loé sáng trắng khi trúng", N, "vat", 1, .3, { { "vat", loe = 1, rung = .05 } })
T("vat_tan", "Vật tan biến + hạt sáng", N, "vat", 1, 1.2, { { "vat", tan = true }, { "boc", h = "dom", m = VANG, n = 20, d = .8, v = 1.8, bx = 1.4, by = 1.4, s = .22, s2 = .05, lac = .15 } })
T("vat_hien", "Vật hiện dần + hạt sáng", N, "vat", 2, 1.2, { { "vat", hien = true }, { "boc", h = "nhang", m = LAM, n = 14, d = .7, v = .4, bx = 1.6, by = 1.6, s = .1, s2 = .4 } })

return { B = B, TT = TT, n = n }
