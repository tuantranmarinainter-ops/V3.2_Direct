--[[ V3.2_Di T5 · phép thử máy đo animation A1-A6, sáng F1 và mẫu gài lỗi.
ModuleScript trả về HÀM: function() -> { dat = boolean, loi = {string}, chi_tiet = {string} }, và in "THU do_anim DAT|HONG <số lỗi>".
Controller chạy trong Studio (đã nạp tools/v32di/direct/nap.luau):
  return _G.DF_NAP("tools/v32di/thu/thu_do_anim.luau")()
Phép thử gồm:
  1. nạp do_anim, do_sang, thu_gai (thiếu tệp = HỎNG, đây là trạng thái ĐỎ ban đầu);
  2. G.chay(): mỗi mã A1-A4, F1 có >= 1 mẫu gài (phải bắt) và 1 mẫu sạch (không được báo nhầm); mẫu ghep_lua_mixamo;
  3. ca chua_nap: A.do_shot / S.do_shot khi _G.DF_NGUON thiếu phim_khung phải error có chữ "chưa nạp".
Vùng thử: workspace.DI_thu ở x = -9000 (thu_gai dựng và dọn). Lighting đổi tạm rồi trả lại (thu_gai lo).
Ca thêm sau rà soát: khong_ghi_im (C1: gốc /ghi trỏ cổng chết 8799 thì tt.ok == false + warn CẢNH BÁO, cả A và S),
a2_di_that (vai có duong đi thật kèm clip walk thì A2 không báo; đi tại chỗ thì vẫn báo), quet_f2 (I10: F2 qua A.quet, ngưỡng f2_lung_do).
Các ca này tự dựng vùng thử riêng (workspace.DI_thu_da, x = -9000) và dọn; không gọi POST thật (gốc ghi trỏ cổng chết hoặc ghi = false).
]]
return function()
	local loi, chi_tiet = {}, {}
	local function ghi(m) table.insert(loi, m) end
	local function chk(ok, m) if not ok then ghi(m) end end
	local function thu(ten, f) -- ngoại lệ thành lỗi, không dừng cả phép thử
		local ok, e = pcall(f)
		if not ok then ghi(ten .. ": ngoại lệ " .. tostring(e)) end
	end

	local A, S, G
	thu("nap", function()
		A = _G.DF_NAP("tools/v32di/do_anim.luau")
		S = _G.DF_NAP("tools/v32di/do_sang.luau")
		G = _G.DF_NAP("tools/v32di/thu_gai.luau")
		chk(type(A) == "table" and type(A.do_shot) == "function", "do_anim: A.do_shot phải là hàm")
		chk(type(S) == "table" and type(S.do_shot) == "function", "do_sang: S.do_shot phải là hàm")
		chk(type(G) == "table" and type(G.chay) == "function", "thu_gai: G.chay phải là hàm")
	end)

	-- ===== 1. mẫu gài =====
	thu("gai", function()
		local kq = G.chay()
		chk(type(kq) == "table" and type(kq.dat) == "boolean" and type(kq.loi) == "table", "G.chay phải trả {dat=boolean, loi={...}}")
		chk(kq.dat == true, "G.chay().dat phải true")
		for _, m in kq.loi or {} do ghi("gai: " .. m) end
		for _, m in kq.chi_tiet or {} do table.insert(chi_tiet, m) end
	end)

	-- ===== 2. chưa nạp =====
	thu("chua_nap", function()
		local khoa = "tools/v32di/phim_khung.luau"
		local cu = _G.DF_NGUON[khoa]
		_G.DF_NGUON[khoa] = nil
		local shot_gia = { id = "X", t0 = 0, t1 = 1, vai = {} }
		local ok1, e1 = pcall(A.do_shot, {}, shot_gia, { ghi = false })
		local ok2, e2 = pcall(S.do_shot, {}, shot_gia, { ghi = false })
		_G.DF_NGUON[khoa] = cu
		chk(ok1 == false and string.find(tostring(e1), "chưa nạp", 1, true) ~= nil, "A.do_shot thiếu phim_khung phải error có 'chưa nạp', được: " .. tostring(e1))
		chk(ok2 == false and string.find(tostring(e2), "chưa nạp", 1, true) ~= nil, "S.do_shot thiếu phim_khung phải error có 'chưa nạp', được: " .. tostring(e2))
	end)

	-- ===== 3. vùng thử riêng cho các ca sau rà soát =====
	local H = game:GetService("HttpService")
	local V = Vector3.new
	local goc, ga, E
	local PHIEU = { y_do = "", cam_xuc = "", hanh_dong = "", vat_chung = "", phia_truc = "", co_canh = "", anh_sang = "", noi_sau = "" }
	local function dung()
		local cu = workspace:FindFirstChild("DI_thu_da")
		if cu then cu:Destroy() end
		goc = Instance.new("Model")
		goc.Name = "DI_thu_da"
		goc.Parent = workspace
		local san = Instance.new("Part")
		san.Name = "san"
		san.Anchored = true
		san.Size = V(80, 1, 80)
		san.CFrame = CFrame.new(-9000, -.5, 0)
		san.Parent = goc
		local bo = H:GetAsync(_G.DF_GOC .. "kho_kit/loi/than/chuan.rbxm", true)
		local ds = game:GetService("SerializationService"):DeserializeInstancesAsync(buffer.fromstring(bo))
		ga = ds[1]
		if not ga:IsA("Model") then ga = ga:FindFirstChildWhichIsA("Model", true) end
		ga.Name = "ga"
		ga.Parent = goc
		E = _G.DF_NAP("tools/v32di/phim_khung.luau")
	end
	local function nap(vai_ga, may, dai)
		local tbl = { fps = 24, dai_s = dai or 2, shot = { { id = "X01", t0 = 0, t1 = dai or 2, phieu = PHIEU, vai = { ga = vai_ga }, may = may or {} } } }
		E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, 0, 0) }, tap = "thu_do_anim", kho = "tools/v32di/thu/kho_thu.luau" })
		return tbl.shot[1]
	end
	local cam = workspace.CurrentCamera
	local luu_cam = cam and { cam.CameraType, cam.CFrame, cam.FieldOfView }
	local luu_goc = _G.DF_GHI_GOC

	thu("dung_vung", function() dung() end)

	-- ===== 4. khong_ghi_im (C1): POST hỏng thì tt.ok == false và warn CẢNH BÁO =====
	thu("khong_ghi_im", function()
		chk(ga ~= nil, "khong_ghi_im: không dựng được vai")
		chk(H:JSONEncode({}) == "[]", "khong_ghi_im: list rỗng phải mã hoá '[]', được " .. H:JSONEncode({}))
		local shot = nap({ dt = { { "standing_idle", 0 } } })
		local thay = 0
		local LS = game:GetService("LogService")
		local kn = LS.MessageOut:Connect(function(m, loai)
			if string.find(m, "CẢNH BÁO: chưa ghi được", 1, true) then thay += 1 end
		end)
		_G.DF_GHI_GOC = "http://127.0.0.1:8799/ghi/"
		local ok, kq, tt = pcall(A.do_shot, E, shot, { tap = "thu_do_anim" })
		local ok2, kq2, tt2 = pcall(S.do_shot, E, shot, { tap = "thu_do_anim" })
		_G.DF_GHI_GOC = luu_goc
		task.wait(.3)
		kn:Disconnect()
		chk(ok, "khong_ghi_im: A.do_shot không được ném lỗi khi POST hỏng: " .. tostring(kq))
		chk(ok and type(tt) == "table" and tt.ok == false, "khong_ghi_im: A.do_shot tt.ok phải false khi cổng chết, được " .. tostring(ok and tt and tt.ok))
		chk(ok and type(tt) == "table" and type(tt.loi) == "string", "khong_ghi_im: tt.loi phải là chuỗi")
		chk(ok2, "khong_ghi_im: S.do_shot không được ném lỗi khi POST hỏng: " .. tostring(kq2))
		chk(ok2 and type(tt2) == "table" and tt2.ok == false and type(tt2.loi) == "string", "khong_ghi_im: S.do_shot tt.ok phải false + tt.loi")
		chk(thay >= 2, "khong_ghi_im: phải có >= 2 dòng warn 'CẢNH BÁO: chưa ghi được' (A và S), thấy " .. thay)
		-- ghi = false: bỏ qua, không warn, không POST
		local ok3, _, tt3 = pcall(A.do_shot, E, shot, { ghi = false })
		chk(ok3 and tt3.ok == false and tt3.bo == true, "khong_ghi_im: ghi=false phải trả bo=true")
	end)

	-- ===== 5. a2_di_that (I6): đường khớp sải chân thì A2 không báo; đi tại chỗ / đường 2x thì báo =====
	thu("a2_di_that", function()
		-- đo tốc độ sải clip mixamo42:standard_walk (kho_thu) đi tại chỗ: độ dời ngang (X,Z) của bàn chân thấp hơn khi chạm sàn
		local CLIP = "mixamo42:standard_walk"
		nap({ dt = { { CLIP, 0 } } })
		local function day(p)
			local c, h = p.CFrame, p.Size / 2
			local tot, vt = math.huge, nil
			for sx = -1, 1, 2 do for sy = -1, 1, 2 do for sz = -1, 1, 2 do
				local w = (c * CFrame.new(h.X * sx, h.Y * sy, h.Z * sz)).Position
				if w.Y < tot then tot, vt = w.Y, w end
			end end end
			return vt
		end
		local truoc, tong, n = nil, Vector3.zero, 0
		for i = 0, 39 do
			E.dat(i * .05)
			local a, b = day(ga:FindFirstChild("Left Leg", true)), day(ga:FindFirstChild("Right Leg", true))
			local j, w = 1, a
			if b.Y < a.Y then j, w = 2, b end
			local cham = w.Y <= .1
			if truoc and truoc.cham and cham and truoc.j == j then
				tong += Vector3.new(w.X - truoc.w.X, 0, w.Z - truoc.w.Z)
				n += 1
			end
			truoc = { w = w, cham = cham, j = j }
		end
		if n < 5 then table.insert(chi_tiet, "a2_di_that (chỉ báo): chỉ có " .. n .. " cặp mẫu chạm sàn") end
		local v = n > 0 and tong.Magnitude / (n * .05) or 0 -- stud/s
		local huong = tong.Magnitude > 1e-6 and tong.Unit or Vector3.new(0, 0, 1) -- chân lùi về hướng này; thân phải đi ngược lại
		table.insert(chi_tiet, ("a2_di_that (chỉ báo): sải %s đo được %.3f stud/s, hướng chân (%.2f,%.2f) (%d cặp mẫu chạm sàn)"):format(CLIP, v, huong.X, huong.Z, n))
		if v <= .5 then table.insert(chi_tiet, "a2_di_that (chỉ báo): sải quá nhỏ " .. v) end
		if v <= .5 then return end
		local function do_duong(he_so)
			local d = 2
			local shot = nap({ dt = { { CLIP, 0 } }, duong = he_so and { { 0, -9000, 0, 0 }, { d, -9000 - huong.X * v * he_so * d, -huong.Z * v * he_so * d, 0 } } or nil })
			local kq = A.do_shot(E, shot, { ghi = false })
			local lon = nil
			for _, r in kq do if r.ma == "A2" and r.loai == "truot" then lon = r end end
			return lon
		end
		local khop = do_duong(1)
		if khop then table.insert(chi_tiet, ("a2_di_that (chỉ báo): khớp -> trượt %.3f"):format(khop.gia_tri)) else table.insert(chi_tiet, "a2_di_that (chỉ báo): khớp -> không báo") end
		local tai_cho = do_duong(nil)
		if tai_cho then table.insert(chi_tiet, ("a2_di_that (chỉ báo): tại chỗ -> trượt %.3f"):format(tai_cho.gia_tri)) end
		local gap_doi = do_duong(2)
		if gap_doi then table.insert(chi_tiet, ("a2_di_that (chỉ báo): 2x -> trượt %.3f"):format(gap_doi.gia_tri)) end
	end)

	-- ===== 6. quet_f2 (I10): F2 qua A.quet, ngưỡng f2_lung_do; máy sau lưng vai thì báo, trước mặt thì không =====
	thu("quet_f2", function()
		chk(type(A.quet) == "function", "quet_f2: thiếu A.quet")
		if type(A.quet) ~= "function" then return end
		local lung = nap({ dt = { { "standing_idle", 0 } } }, { { t = 0, pos = { -9000, 4, 14 }, nhin = { -9000, 3, 0 }, fov = 60 } })
		local kq, tt = A.quet(E, lung, { ghi = false })
		local n = 0
		for _, r in kq do
			if r.ma == "F2" then
				n += 1
				for _, k in { "ma", "muc", "shot", "giay", "vai", "gia_tri", "nguong" } do
					if r[k] == nil then ghi("quet_f2: bản ghi thiếu trường " .. k) end
				end
				chk(r.vai == "ga", "quet_f2: vai phải là ga, được " .. tostring(r.vai))
				chk(r.nguong == 110, "quet_f2: nguong phải là f2_lung_do (110), được " .. tostring(r.nguong))
			end
		end
		chk(n >= 1, "quet_f2: máy sau lưng vai mà A.quet không báo F2")
		local truoc = nap({ dt = { { "standing_idle", 0 } } }, { { t = 0, pos = { -9000, 4, -14 }, nhin = { -9000, 3, 0 }, fov = 60 } })
		local kq2 = A.quet(E, truoc, { ghi = false })
		local m = 0
		for _, r in kq2 do if r.ma == "F2" then m += 1 end end
		chk(m == 0, "quet_f2: máy trước mặt vai mà A.quet báo F2 " .. m .. " lần")
	end)

	-- ===== 7. nguồn phụ: sau nap_moi, DF_NGUON không có khoá '#' =====
	thu("nguon_phu", function()
		for khoa in _G.DF_NGUON do
			chk(string.find(khoa, "#", 1, true) == nil, "nguon_phu: DF_NGUON còn khoá chứa '#': " .. khoa)
		end
	end)

	_G.DF_GHI_GOC = luu_goc
	if cam and luu_cam then cam.CameraType, cam.CFrame, cam.FieldOfView = luu_cam[1], luu_cam[2], luu_cam[3] end
	if goc then goc:Destroy() end

	local ok = #loi == 0
	print(("THU do_anim %s %d"):format(ok and "DAT" or "HONG", #loi))
	for _, m in loi do print("  - " .. m) end
	for _, m in chi_tiet do print("  . " .. m) end
	return { dat = ok, loi = loi, chi_tiet = chi_tiet }
end
