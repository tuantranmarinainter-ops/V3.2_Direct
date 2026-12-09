--[[ V3.2_Di T3 · phép thử khung phim: động tác Lua mới (58), khuôn shot, phim_khung.
ModuleScript trả về HÀM: function() -> { dat = boolean, loi = {string} }, và in "THU khung DAT|HONG <số lỗi>".
Controller chạy trong Studio (đã nạp tools/v32di/direct/nap.luau):
  return _G.DF_NAP("tools/v32di/thu/thu_khung.luau")()
Ca (V3.2_Di sửa sau rà soát): nguon_phu (C3), duong, may, mat (I6), vang_mat (I7), kho (I1; kho thử ở tools/v32di/thu/kho_thu.luau).
Phép thử tự nạp module, dựng 1 vai R6 (kho_kit/loi/than/chuan.rbxm) dưới workspace.DI_thu ở x = -9000, dọn sau khi thử.
Quy ước t: giây TUYỆT ĐỐI của phim; shot.vai[ten].dt = {{id, t_vao}} với t_vao cũng là giây tuyệt đối.
]]
return function()
	local loi = {}
	local function ghi(m) table.insert(loi, m) end
	local function chk(ok, m) if not ok then ghi(m) end end
	local function thu(ten, f) -- chạy một nhóm kiểm; ngoại lệ thành lỗi, không dừng cả phép thử
		local ok, e = pcall(f)
		if not ok then ghi(ten .. ": ngoại lệ " .. tostring(e)) end
	end
	local H = game:GetService("HttpService")
	local V, CF = Vector3.new, CFrame.new
	local goc

	local function dem(b) local n = 0 for _ in b do n += 1 end return n end

	-- ===== 1. nạp dien + nap_dt; đăng ký 58 động tác =====
	local DV, NDT, DT
	local n0, n_sau
	thu("nap_dien", function()
		DV = _G.DF_NAP("tools/v32di/direct/dien.luau")
		DT = DV.DT
		chk(DT ~= nil and DT.D ~= nil, "DV.DT.D không có")
		n0 = dem(DT.D)
	end)
	thu("nap_dt", function()
		NDT = _G.DF_NAP("tools/v32di/dt/nap_dt.luau")
		chk(type(NDT.dang_ky) == "function", "NDT.dang_ky không phải hàm")
		chk(type(NDT.nap_moi) == "function", "NDT.nap_moi không phải hàm")
	end)
	thu("dang_ky_gia", function() -- giao diện dang_ky(DT, bang) -> (so_them, trung); trùng giữ bản cũ
		local cu = DT.D.standing_idle
		local moi = { dur = 1, f = function(t, B) return B end }
		local a, b = NDT.dang_ky(DT, { __thu_khung_a = moi, standing_idle = moi })
		chk(a == 1, "dang_ky giả: so_them phải 1, được " .. tostring(a))
		chk(type(b) == "table" and #b == 1 and b[1] == "standing_idle", "dang_ky giả: trung phải {standing_idle}")
		chk(DT.D.standing_idle == cu, "dang_ky giả: tên trùng phải giữ bản cũ")
		chk(DT.D.__thu_khung_a == moi, "dang_ky giả: mục mới chưa vào DT.D")
		DT.D.__thu_khung_a = nil
	end)
	thu("nap_moi", function()
		local so_them, trung = NDT.nap_moi(DT)
		n_sau = dem(DT.D)
		chk(type(so_them) == "number" and type(trung) == "table", "nap_moi phải trả (so_them, trung)")
		-- 58 mục trong dong_tac_moi.luau: mỗi mục hoặc thêm mới hoặc trùng tên có sẵn (giữ bản cũ)
		chk(so_them + #trung == 58, ("so_them %d + trung %d phải bằng 58"):format(so_them, #trung))
		chk(n_sau == n0 + so_them, ("số mục sau %d phải bằng trước %d + so_them %d"):format(n_sau, n0, so_them))
		chk(n_sau >= 131 - #trung, ("DT.D chỉ có %d mục, cần >= %d (131 trừ %d trùng)"):format(n_sau, 131 - #trung, #trung))
		chk(DT.D.cui_nhat ~= nil and DT.D.quet ~= nil, "thiếu động tác mới (cui_nhat/quet)")
		local so2 = NDT.nap_moi(DT)
		chk(so2 == 0, "nap_moi lần hai phải thêm 0, được " .. tostring(so2))
		-- động tác mới phát được qua DV.DT.tai
		local S = DT.tai({ { "quet", 0 } }, .5, DV.GOC.dung)
		chk(type(S) == "table", "DT.tai quet không trả bảng")
		local nguon = _G.DF_NGUON["tools/v32di/dt/dong_tac_moi.luau"]
		chk(nguon ~= nil and type(nguon.fnv) == "string", "thiếu _G.DF_NGUON[dong_tac_moi.luau].fnv")
	end)

	-- ===== 2. khuôn shot =====
	thu("khuon", function()
		local KH = _G.DF_NAP("tools/v32di/khuon/shot.luau")
		chk(KH.fps == 24, "khuôn: fps phải 24")
		chk(type(KH.dai_s) == "number", "khuôn: dai_s phải là số")
		chk(type(KH.shot) == "table" and #KH.shot >= 1, "khuôn: thiếu shot")
		local s = KH.shot and KH.shot[1]
		if s then
			chk(type(s.id) == "string" and type(s.t0) == "number" and type(s.t1) == "number", "khuôn: shot thiếu id/t0/t1")
			for _, k in { "y_do", "cam_xuc", "hanh_dong", "vat_chung", "phia_truc", "co_canh", "anh_sang", "noi_sau" } do
				chk(s.phieu and s.phieu[k] ~= nil, "khuôn: phiếu thiếu ô " .. k)
			end
			chk(type(s.vai) == "table", "khuôn: shot thiếu bảng vai")
			chk(type(s.may) == "table", "khuôn: shot thiếu may")
		end
	end)

	-- ===== 3. vai R6 + phim_khung =====
	local ga
	thu("dung_vai", function()
		local cu = workspace:FindFirstChild("DI_thu") if cu then cu:Destroy() end
		goc = Instance.new("Model") goc.Name = "DI_thu" goc.Parent = workspace
		local url = _G.DF_GOC .. "kho_kit/loi/than/chuan.rbxm"
		local bo = H:GetAsync(url, true)
		local ds = game:GetService("SerializationService"):DeserializeInstancesAsync(buffer.fromstring(bo))
		ga = ds[1]
		if not ga:IsA("Model") then ga = ga:FindFirstChildWhichIsA("Model", true) end
		ga.Name = "ga"
		ga.Parent = goc
	end)

	local function mau_vai()
		return {
			fps = 24, dai_s = 4,
			shot = {
				{ id = "S01", t0 = 0, t1 = 2,
					phieu = { y_do = "", cam_xuc = "", hanh_dong = "ga đứng yên", vat_chung = "", phia_truc = "", co_canh = "", anh_sang = "", noi_sau = "" },
					vai = { ga = { dt = { { "standing_idle", 0 } }, moc = { 0.5 } } },
					may = {} },
				{ id = "S02", t0 = 2, t1 = 4,
					phieu = { y_do = "", cam_xuc = "", hanh_dong = "ga quét", vat_chung = "", phia_truc = "", co_canh = "", anh_sang = "", noi_sau = "" },
					vai = { ga = { dt = { { "standing_idle", 2 }, { "quet", 2.4 } }, moc = { 2.4, 3 } } },
					may = {} },
			},
		}
	end

	local function chup(m)
		local r = {}
		for _, p in m:GetDescendants() do if p:IsA("BasePart") then r[p] = p.CFrame end end
		return r
	end
	local function lech(a, b)
		local mx = 0
		for p, ca in a do
			local cb = b[p]
			if not cb then return math.huge end
			mx = math.max(mx, (ca.Position - cb.Position).Magnitude)
			local ra, rb = { ca:GetComponents() }, { cb:GetComponents() }
			for i = 4, 12 do mx = math.max(mx, math.abs(ra[i] - rb[i])) end
		end
		return mx
	end

	thu("phim_khung", function()
		chk(ga ~= nil, "không dựng được vai ga")
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local tbl = mau_vai()
		E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } })
		chk(E.shot_tai(1.0).id == "S01", "shot_tai(1.0) phải là S01")
		chk(E.shot_tai(2.0).id == "S02", "shot_tai(2.0) phải là S02")
		chk(E.shot_tai(3.99).id == "S02", "shot_tai(3.99) phải là S02")
		local ms = E.ds_mau(tbl.shot[1])
		chk(#ms >= 3, "ds_mau(S01) phải >= 3 mẫu, được " .. #ms)
		local ms2 = E.ds_mau(tbl.shot[2])
		local c0 = false for _, x in ms2 do if math.abs(x - 2.4) < 1e-6 then c0 = true end end
		chk(c0, "ds_mau(S02) phải chứa mốc 2.4")
		for i = 2, #ms do chk(ms[i] > ms[i - 1], "ds_mau phải tăng chặt") end
		chk(ms[1] == 0 and ms[#ms] < 2 and ms[#ms] > 1.9, "ds_mau(S01) phải từ đầu shot tới cuối shot (trước t1)")

		E.dat(1.0)
		local a = chup(ga)
		chk(next(a) ~= nil, "vai không có BasePart")
		E.dat(3.0) -- động tác mới 'quet' + đi qua shot khác
		local giua = chup(ga)
		E.dat(1.0)
		local b = chup(ga)
		local d = lech(a, b)
		chk(d == 0 or d < 1e-6, "E.dat(1.0) hai lần (xen t=3.0) lệch " .. d .. " stud, phải 0")
		chk(lech(a, giua) > .01, "E.dat(3.0) (quet) phải khác E.dat(1.0) (idle)")
		E.dat(1.0)
		local c = chup(ga)
		local d2 = lech(b, c)
		chk(d2 == 0 or d2 < 1e-6, "E.dat(1.0) liên tiếp lệch " .. d2 .. " stud")
		local T = ga:FindFirstChild("Torso", true)
		chk(T ~= nil and (a[T].Position - b[T].Position).Magnitude < 1e-6, "CFrame thân lệch")
	end)

	-- ===== 4. nguon_phu (C3): khoá giả '#ghep' không được nằm trong DF_NGUON =====
	thu("nguon_phu", function()
		local DV2 = _G.DF_NAP("tools/v32di/direct/dien.luau")
		local N2 = _G.DF_NAP("tools/v32di/dt/nap_dt.luau")
		N2.nap_moi(DV2.DT)
		for khoa in _G.DF_NGUON do
			chk(string.find(khoa, "#", 1, true) == nil, "nguon_phu: DF_NGUON còn khoá chứa '#': " .. khoa)
		end
		chk(type(_G.DF_NGUON_PHU) == "table" and _G.DF_NGUON_PHU["tools/v32di/dt/dong_tac_moi.luau#ghep"] ~= nil, "nguon_phu: thiếu _G.DF_NGUON_PHU[...#ghep]")
	end)

	local function ca_don_gian(dt, vai_them)
		return { fps = 24, dai_s = 4, shot = { { id = "S01", t0 = 0, t1 = 4, phieu = {}, vai = vai_them, may = {} } } }
	end

	-- ===== 5. duong (I6): vai dời đúng vị trí + hướng ở t giữa =====
	thu("duong", function()
		chk(ga ~= nil, "không dựng được vai ga")
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local tbl = ca_don_gian(nil, { ga = { dt = { { "standing_idle", 0 } }, duong = { { 0, -9000, 0, 0 }, { 2, -8990, -6, 0 }, { 4, -8990, -6, math.pi / 2 } } } })
		E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } })
		E.dat(0)
		local T = ga:FindFirstChild("Torso", true)
		local p0 = T.Position
		E.dat(1)
		local p1 = T.Position
		chk(math.abs((p1.X - p0.X) - 5) < .05, ("duong: dX ở t=1 phải 5, được %.3f"):format(p1.X - p0.X))
		chk(math.abs((p1.Z - p0.Z) + 3) < .05, ("duong: dZ ở t=1 phải -3, được %.3f"):format(p1.Z - p0.Z))
		chk(math.abs(p1.Y - p0.Y) < .05, ("duong: Y không đổi, lệch %.3f"):format(p1.Y - p0.Y))
		local gv = E.goc_vai("ga", 1)
		chk(math.abs(gv.X + 8995) < 1e-6 and math.abs(gv.Z + 3) < 1e-6, "duong: E.goc_vai(ga, 1) phải (-8995, ., -3), được " .. tostring(gv))
		E.dat(3) -- yaw nội suy 0 -> pi/2 giữa t=2..4: pi/4
		local l = T.CFrame.LookVector
		local yaw = math.atan2(-l.X, -l.Z) -- yaw của vai (R6 nhìn -Z)
		chk(math.abs(yaw - math.pi / 4) < .1, ("duong: yaw ở t=3 phải pi/4 = 0.785, được %.3f"):format(yaw))
		-- thiếu duong: giữ vi_tri
		local tbl2 = ca_don_gian(nil, { ga = { dt = { { "standing_idle", 0 } } } })
		E.nap(tbl2, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } })
		E.dat(1)
		chk(math.abs(T.Position.X - p0.X) < .05 and math.abs(T.Position.Z - p0.Z) < .05, "duong: thiếu duong thì phải ở vi_tri")
	end)

	-- ===== 6. may (I6): camera đúng vị trí, nội suy =====
	thu("may", function()
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local cam = workspace.CurrentCamera
		chk(cam ~= nil, "may: không có workspace.CurrentCamera")
		if not cam then return end
		local luu = { cam.CameraType, cam.CFrame, cam.FieldOfView }
		local tbl = ca_don_gian(nil, { ga = { dt = { { "standing_idle", 0 } } } })
		tbl.shot[1].may = {
			{ t = 0, pos = { -9000, 10, 10 }, nhin = { -9000, 3, 0 }, fov = 70 },
			{ t = 2, pos = { -9000, 10, -10 }, nhin = { -9000, 3, 0 }, fov = 50 },
		}
		E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } })
		E.dat(1)
		local ok, e = pcall(function()
			chk(cam.CameraType == Enum.CameraType.Scriptable, "may: CameraType phải Scriptable")
			chk((cam.CFrame.Position - V(-9000, 10, 0)).Magnitude < .01, "may: vị trí ở t=1 phải (-9000,10,0), được " .. tostring(cam.CFrame.Position))
			chk(math.abs(cam.FieldOfView - 60) < .01, "may: fov ở t=1 phải 60, được " .. cam.FieldOfView)
			local dich = (V(-9000, 3, 0) - cam.CFrame.Position).Unit
			chk(cam.CFrame.LookVector:Dot(dich) > .999, "may: máy phải nhìn tới điểm nhin")
			E.dat(0)
			chk((cam.CFrame.Position - V(-9000, 10, 10)).Magnitude < .01, "may: t=0 phải ở khoá đầu")
			E.dat(3) -- sau khoá cuối: kẹp
			chk((cam.CFrame.Position - V(-9000, 10, -10)).Magnitude < .01 and math.abs(cam.FieldOfView - 50) < .01, "may: sau khoá cuối phải kẹp khoá cuối")
		end)
		cam.CameraType, cam.CFrame, cam.FieldOfView = luu[1], luu[2], luu[3]
		if not ok then error(e, 0) end
	end)

	-- ===== 7. mat (I6): DV.mat gọi với mã gần nhất có t_khoá <= t =====
	thu("mat", function()
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local goi = {}
		E.DV.mat = function(m, ma) table.insert(goi, ma) return true end
		local tbl = ca_don_gian(nil, { ga = { dt = { { "standing_idle", 0 } }, mat = { { 1, "b" }, { 0, "a" } } } })
		E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } })
		E.dat(.5)
		chk(goi[#goi] == "a", "mat: ở t=0.5 phải 'a', được " .. tostring(goi[#goi]))
		E.dat(1.5)
		chk(goi[#goi] == "b", "mat: ở t=1.5 phải 'b', được " .. tostring(goi[#goi]))
		E.DV.mat = nil
		E.dat(1.5) -- không có DV.mat: không lỗi
		E.DV.mat = function() error("mat hỏng") end
		E.dat(1.5) -- DV.mat ném lỗi: bọc pcall
	end)

	-- ===== 8. vang_mat (I7): vai vắng mặt ở shot -> chỗ cất cố định, không phụ thuộc thứ tự gọi =====
	thu("vang_mat", function()
		local kh = ga:Clone()
		kh.Name = "kh"
		kh.Parent = goc
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local tbl = {
			fps = 24, dai_s = 4,
			shot = {
				{ id = "S01", t0 = 0, t1 = 2, phieu = {}, vai = { ga = { dt = { { "standing_idle", 0 } } } }, may = {} },
				{ id = "S02", t0 = 2, t1 = 4, phieu = {}, vai = { kh = { dt = { { "quet", 2.2 } } } }, may = {} },
			},
		}
		E.nap(tbl, { vai = { ga = ga, kh = kh }, vi_tri = { ga = V(-9000, 0, 0), kh = V(-9005, 0, 0) } })
		E.dat(1) E.dat(3)
		local a = chup(goc)
		E.dat(3.5) E.dat(3)
		local b = chup(goc)
		E.dat(1) E.dat(1.5) E.dat(3) -- đường khác nữa
		local c = chup(goc)
		chk(lech(a, b) < 1e-6, "vang_mat: dat(1),dat(3) khác dat(3.5),dat(3): lệch " .. lech(a, b))
		chk(lech(a, c) < 1e-6, "vang_mat: dat(1),dat(1.5),dat(3) lệch " .. lech(a, c))
		local Tg = ga:FindFirstChild("Torso", true)
		chk(Tg.Position.Y < -400, "vang_mat: ga vắng mặt ở S02 phải được cất (Y < -400), Y = " .. Tg.Position.Y)
		E.dat(1)
		chk(Tg.Position.Y > -5, "vang_mat: ga có mặt ở S01 phải về sàn, Y = " .. Tg.Position.Y)
		local Tk = kh:FindFirstChild("Torso", true)
		chk(Tk.Position.Y < -400, "vang_mat: kh vắng mặt ở S01 phải được cất, Y = " .. Tk.Position.Y)
		kh:Destroy()
	end)

	-- ===== 9. kho (I1): E.nap có opt.kho thì clip mixamo42 phát được trên chính DT của E =====
	thu("kho", function()
		local E0 = _G.DF_NAP("tools/v32di/phim_khung.luau")
		chk(E0.DV.DT.D["mixamo42:standard_walk"] == nil, "kho: E mới chưa nạp kho thì không được có clip mixamo42")
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local tbl = ca_don_gian(nil, { ga = { dt = { { "mixamo42:standard_walk", 0 } } } })
		E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) }, kho = "tools/v32di/thu/kho_thu.luau" })
		chk(E.DV.DT.D["mixamo42:standard_walk"] ~= nil, "kho: E.DV.DT.D thiếu mixamo42:standard_walk sau E.nap(kho)")
		E.dat(.3)
		local x = chup(ga)
		local tbl2 = ca_don_gian(nil, { ga = { dt = { { "standing_idle", 0 } } } })
		E.nap(tbl2, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } }) -- không kho: giữ nguyên clip đã đăng ký
		E.dat(.3)
		local y = chup(ga)
		chk(lech(x, y) > .01, "kho: clip mixamo42:standard_walk phải khác standing_idle")
		chk(E.DV.DT.D["mixamo42:standard_walk"] ~= nil, "kho: nap không kho không được xoá clip đã đăng ký")
		-- không nạp kho: phát id mixamo42 phải lỗi (chứng tỏ DT khác nhau)
		local E2 = _G.DF_NAP("tools/v32di/phim_khung.luau")
		E2.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) } })
		local ok = pcall(E2.dat, .3)
		chk(not ok, "kho: E không có kho mà phát mixamo42:standard_walk thì phải lỗi")
	end)

	-- ===== dọn =====
	if goc then goc:Destroy() end
	local ok = #loi == 0
	print(("THU khung %s %d"):format(ok and "DAT" or "HONG", #loi))
	for _, m in loi do print("  - " .. m) end
	return { dat = ok, loi = loi }
end
