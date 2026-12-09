--[[ V3.2_Di T3 · khuôn shot: chép rồi điền. Giây đều là TUYỆT ĐỐI của phim (t0, t1, t_vao, moc).
shot[i].phieu: 8 ô chữ (hanh_dong là chữ; id động tác nằm ở vai[*].dt).
shot[i].vai[ten] = { dt = { {id_dong_tac, t_vao}, ... }, moc = { giây hành động quan trọng } }
shot[i].may = { {t = giây, pos = {x,y,z}, nhin = {x,y,z}, fov = độ}, ... }  nội suy tuyến tính theo t rồi đặt workspace.CurrentCamera (Scriptable); {} = không đụng máy
shot[i].vai[ten].duong = { {t, x, z, yaw}, ... }  vai đi: nội suy tuyến tính vị trí (x, z; y giữ của vi_tri) + hướng (rad); thiếu = đứng ở vi_tri của E.nap
shot[i].vai[ten].mat = { {t, "ma"}, ... }  mặt đổi theo t (DV.mat với ma của khoá gần nhất có t_khoá <= t)
shot[i].may_mau = { id = "dolly_in", vai = "Ken", p = { tg = 1.5 } }  TUỲ CHỌN: mẫu máy theo mã (50 mẫu SM-210); vai bắt buộc với mẫu cần vai; p = tham số mẫu; shot có `may` (≥1 khoá) thì may tay thắng, may_mau bị bỏ (K1-20)
shot[i].vfx = { { ma = "p1.may_mua", vai = "A", tu = 9.4, den = 11.9 }, ... }  TUỲ CHỌN: hiệu ứng theo mã kho đã duyệt (774 mục), giờ TUYỆT ĐỐI như t0/t1
vai_dung[ten].dang = "tre_em" | "hoc_sinh" | "chuan" | "nguoi_gia"  (khối mẫu, khớp chính xác)
Vai không có trong shot[i].vai: E.dat cất ở y = vi_tri.Y - 500 (cố định, không phụ thuộc lần gọi trước).
Clip Mixamo: E.nap(khuon, { ..., kho = "<tập>/di/kho_<tập>.luau" }) rồi dùng id "mixamo42:..." trong dt.
]]
local function phieu(hanh_dong)
	return { y_do = "", cam_xuc = "", hanh_dong = hanh_dong or "", vat_chung = "", phia_truc = "", co_canh = "", anh_sang = "", noi_sau = "" }
end
return {
	fps = 24, dai_s = 4,
	shot = {
		{ id = "S01", t0 = 0, t1 = 2, phieu = phieu("đứng yên"),
			vai = { ga = { dt = { { "standing_idle", 0 } }, moc = { 1 } } }, may = {} },
		{ id = "S02", t0 = 2, t1 = 4, phieu = phieu("quét"),
			vai = { ga = { dt = { { "standing_idle", 2 }, { "quet", 2.4 } }, moc = { 2.4 } } }, may = {} },
		-- ví dụ các trường mới (đi + máy chạy + đổi mặt); xoá nếu không dùng:
		-- { id = "S03", t0 = 4, t1 = 6, phieu = phieu("đi tới xe"),
		-- 	vai = { ga = { dt = { { "walk", 4 } }, moc = {},
		-- 		duong = { { 4, -9000, 0, 0 }, { 6, -9000, -8, 0 } },
		-- 		mat = { { 4, "vui" }, { 5, "ngac_nhien" } } } },
		-- 	may = { { t = 4, pos = { -9006, 5, 6 }, nhin = { -9000, 3, 0 }, fov = 60 }, { t = 6, pos = { -9006, 5, -2 }, nhin = { -9000, 3, -8 }, fov = 50 } } },
	},
}
