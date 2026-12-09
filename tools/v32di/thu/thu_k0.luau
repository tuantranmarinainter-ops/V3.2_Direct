--[[ V3.2_Di T6 (phần Luau) · phép thử K0 mở tập.
ModuleScript trả về HÀM: function() -> { dat = boolean, loi = {string} }, và in "THU k0 DAT|HONG <số lỗi>".
Controller chạy trong Studio (đã nạp tools/v32di/direct/nap.luau):
  return _G.DF_NAP("tools/v32di/thu/thu_k0.luau")()
Dùng tên tập thử "thu_k0" -> workspace.DI_thu_k0 (x = -9000), dọn sau khi thử.
Ca: kho (E.nap với opt.kho khi có kho_<tập>.luau trên máy chủ; thử bằng kho_duong = thu/kho_thu.luau), mo_dat, mo_lai (mở lại xoá-tạo-lại), mat_chua_tai (giả lập IsLoaded false), http_tat, vi_tri_cam.
]]
return function()
	local loi = {}
	local function ghi(m) table.insert(loi, m) end
	local function chk(ok, m) if not ok then ghi(m) end end
	local function thu(ten, f)
		local ok, e = pcall(f)
		if not ok then ghi(ten .. ": ngoại lệ " .. tostring(e)) end
	end
	local TAP = "thu_k0"
	local TEN = "DI_" .. TAP
	local V = Vector3.new

	local function don() local c = workspace:FindFirstChild(TEN) while c do c:Destroy() c = workspace:FindFirstChild(TEN) end end
	don()

	local K0
	thu("nap_k0", function()
		K0 = _G.DF_NAP("tools/v32di/k0.luau")
		chk(type(K0) == "table" and type(K0.mo) == "function", "K0.mo không phải hàm")
	end)

	local function trong_vung_cam(p)
		-- vùng cấm: quanh (0,0,0) và x 300..1030
		if p.X >= 300 and p.X <= 1030 then return true end
		if math.abs(p.X) < 100 and math.abs(p.Z) < 100 then return true end
		return false
	end

	-- ===== 1. mo_dat =====
	local goc1
	thu("mo_dat", function()
		local r = K0.mo(TAP, { cho_mat_s = 0.5 })
		chk(type(r) == "table", "K0.mo phải trả bảng")
		chk(r.ok == true, "mo_dat: ok phải true, loi = " .. table.concat(r.loi or { "?" }, " | "))
		chk(type(r.loi) == "table" and #r.loi == 0, "mo_dat: loi phải rỗng, được " .. tostring(r.loi and #r.loi))
		chk(typeof(r.goc) == "Instance" and r.goc:IsA("Model"), "mo_dat: goc phải là Model")
		goc1 = r.goc
		if not goc1 then return end
		chk(goc1.Name == TEN, "mo_dat: tên goc phải " .. TEN .. ", được " .. goc1.Name)
		chk(goc1.Parent == workspace, "mo_dat: goc phải nằm dưới workspace")
		chk(workspace:FindFirstChild(TEN) == goc1, "mo_dat: workspace." .. TEN .. " không phải goc")
		local ga = goc1:FindFirstChild("ga")
		chk(ga ~= nil and ga:IsA("Model"), "mo_dat: thiếu Model 'ga' (R6) dưới goc")
		if ga then
			chk(ga:FindFirstChild("Torso", true) ~= nil, "mo_dat: ga thiếu Torso")
			chk(ga:FindFirstChild("Head", true) ~= nil, "mo_dat: ga thiếu Head")
			local T = ga:FindFirstChild("Torso", true)
			if T then chk(math.abs(T.Position.X + 9000) < 20, "mo_dat: Torso x phải gần -9000, được " .. T.Position.X) end
		end
		local n, cam = 0, 0
		for _, p in goc1:GetDescendants() do
			if p:IsA("BasePart") then
				n += 1
				if trong_vung_cam(p.Position) then cam += 1 end
			end
		end
		chk(n > 0, "mo_dat: goc không có BasePart")
		chk(cam == 0, "mo_dat: " .. cam .. " part nằm trong vùng cấm")
		-- module Direct đã nạp
		chk(_G.DF_NGUON["tools/v32di/direct/dien.luau"] ~= nil, "mo_dat: chưa nạp direct/dien.luau")
		chk(_G.DF_NGUON["tools/v32di/phim_khung.luau"] ~= nil, "mo_dat: chưa nạp phim_khung.luau")
	end)

	-- ===== 2. mo_lai: đã có thì xoá rồi tạo lại =====
	thu("mo_lai", function()
		local r = K0.mo(TAP, { cho_mat_s = 0.5 })
		chk(r.ok == true, "mo_lai: ok phải true, loi = " .. table.concat(r.loi or { "?" }, " | "))
		chk(r.goc ~= nil and r.goc ~= goc1, "mo_lai: phải là goc mới")
		chk(goc1 == nil or goc1.Parent == nil, "mo_lai: goc cũ phải bị xoá")
		local n = 0
		for _, c in workspace:GetChildren() do if c.Name == TEN then n += 1 end end
		chk(n == 1, "mo_lai: phải đúng 1 " .. TEN .. ", được " .. n)
	end)

	-- ===== 3. mat_chua_tai: giả lập IsLoaded = false =====
	thu("mat_chua_tai", function()
		local t0 = os.clock()
		local r = K0.mo(TAP, { cho_mat_s = 0.5, kiem_mat = function() return false end })
		local dt = os.clock() - t0
		chk(r.ok == false, "mat_chua_tai: ok phải false")
		local kq = false
		for _, m in r.loi or {} do if string.find(m, "mặt chưa tải", 1, true) then kq = true end end
		chk(kq, "mat_chua_tai: loi phải có chữ 'mặt chưa tải', được " .. table.concat(r.loi or {}, " | "))
		chk(dt >= 0.4, "mat_chua_tai: phải chờ ~cho_mat_s (0,5 s), chỉ chờ " .. dt)
		chk(dt < 5, "mat_chua_tai: chờ quá lâu " .. dt .. " s (cho_mat_s = 0,5)")
		chk(r.goc == nil, "mat_chua_tai: goc phải nil khi hỏng")
		chk(workspace:FindFirstChild(TEN) == nil, "mat_chua_tai: phải dọn " .. TEN .. " khi hỏng")
	end)

	-- ===== 4. mặt tải sau một lúc thì vẫn đạt (không hỏng oan) =====
	thu("mat_tai_tre", function()
		local dem = 0
		local r = K0.mo(TAP, { cho_mat_s = 3, kiem_mat = function() dem += 1 return dem >= 3 end })
		chk(r.ok == true, "mat_tai_tre: ok phải true khi mặt tải sau vài lần hỏi, loi = " .. table.concat(r.loi or { "?" }, " | "))
		chk(dem >= 3, "mat_tai_tre: phải hỏi kiem_mat nhiều lần (poll), chỉ " .. dem)
		don()
	end)

	-- ===== 5. HttpEnabled tắt: không bật hộ, báo lỗi rõ =====
	thu("http_tat", function()
		local r = K0.mo(TAP, { gia_http_tat = true })
		chk(r.ok == false, "http_tat: ok phải false")
		local kq = false
		for _, m in r.loi or {} do if string.find(m, "HttpEnabled", 1, true) then kq = true end end
		chk(kq, "http_tat: loi phải nhắc HttpEnabled")
		chk(r.goc == nil, "http_tat: goc phải nil")
		chk(workspace:FindFirstChild(TEN) == nil, "http_tat: không được tạo " .. TEN)
	end)

	-- ===== 6. vị trí trong vùng cấm bị từ chối =====
	thu("vi_tri_cam", function()
		local r = K0.mo(TAP, { vi_tri = V(500, 0, 0), cho_mat_s = 0.5 })
		chk(r.ok == false, "vi_tri_cam: x = 500 (vùng cấm) phải ok = false")
		chk(r.goc == nil, "vi_tri_cam: goc phải nil")
		chk(workspace:FindFirstChild(TEN) == nil, "vi_tri_cam: không được tạo " .. TEN)
		local r2 = K0.mo(TAP, { vi_tri = V(0, 0, 0), cho_mat_s = 0.5 })
		chk(r2.ok == false, "vi_tri_cam: (0,0,0) phải ok = false")
	end)

	-- ===== 7. kho: có kho trên máy chủ thì K0 nạp clip Mixamo vào E trả về =====
	thu("kho", function()
		local r0 = K0.mo(TAP, { cho_mat_s = 0.5 })
		chk(r0.ok == true, "kho: không kho: ok phải true, loi = " .. table.concat(r0.loi or { "?" }, " | "))
		chk(r0.kho == nil, "kho: không có file kho_<tập>.luau thì r.kho phải nil")
		chk(type(r0.E) == "table" and type(r0.E.nap) == "function", "kho: r.E phải là phim_khung")
		local r = K0.mo(TAP, { cho_mat_s = 0.5, kho_duong = "tools/v32di/thu/kho_thu.luau" })
		chk(r.ok == true, "kho: có kho: ok phải true, loi = " .. table.concat(r.loi or { "?" }, " | "))
		chk(r.kho == "tools/v32di/thu/kho_thu.luau", "kho: r.kho phải là đường kho, được " .. tostring(r.kho))
		chk(r.E ~= nil and r.E.DV.DT.D["mixamo42:standard_walk"] ~= nil, "kho: r.E.DV.DT.D phải có mixamo42:standard_walk")
		-- kho hỏng (đường tồn tại nhưng không nạp được) -> ok = false
		local r2 = K0.mo(TAP, { cho_mat_s = 0.5, kho_duong = "tools/v32di/nguong.json" })
		chk(r2.ok == false, "kho: kho không nạp được (nguong.json không phải mã Luau) thì ok phải false")
		chk(workspace:FindFirstChild(TEN) == nil, "kho: hỏng thì phải dọn " .. TEN)
		don()
	end)

	-- ===== dọn =====
	don()
	local ok = #loi == 0
	print(("THU k0 %s %d"):format(ok and "DAT" or "HONG", #loi))
	for _, m in loi do print("  - " .. m) end
	return { dat = ok, loi = loi }
end
