--[[ Direct Foundation · quay.luau — quay seek từng khung + mồi khung đầu + ánh sáng theo bảng + màn hiệu chỉnh crop.
Công cụ chung. Gộp từ 02B b8/quay.luau và 02C code/quay.luau.
Cần: máy chụp  python -I -X utf8 tools/v32di/direct/chup_nhanh.py <thư mục khung> --key <tên place> --seek --cong 8895 --crop <x0,y0,x1,y1> [--xoay 90]

  local Q = _G.DF_NAP("tools/v32di/direct/quay.luau")
  Q.quay({ dat = P.dat, t0 = 0, t1 = 30, fps = 24, cong = 8895 })   -- chạy nền; theo dõi workspace:GetAttribute("DF_QUAY")
  Q.anh_sang({ ClockTime = 8, Brightness = 2, CC = { TintColor = ..., Saturation = .1 }, ATM = { Density = .3 } })
  Q.man(true) / Q.man(false)    -- tấm màu che kín viewport để  python tools/v32di/direct/ghep.py do-khung  đo crop né View Selector

Manifest (manifest.json trong thư mục khung, ghi qua /ghi của máy chụp): bản mã Studio ĐÃ NẠP (_G.DF_NGUON, băm FNV của
chuỗi mã thật) + thông số quay + số khung lỗi. ghep.py so manifest với đĩa trước khi ghép.
]]
local Q = {}
local H, RS = game:GetService("HttpService"), game:GetService("RunService")
local Lg = game:GetService("Lighting")

-- ánh sáng: áp toàn bộ bảng mỗi lần gọi (không nhớ "đã áp" → tua/nạp lại không lệch). CC/ATM/BLOOM/DOF là bảng thuộc tính effect.
local function effect(lop, ten)
	local e = Lg:FindFirstChild(ten) or Lg:FindFirstChildOfClass(lop)
	if not e then e = Instance.new(lop) e.Name = ten e.Parent = Lg end
	return e
end
local LOP = { CC = { "ColorCorrectionEffect", "DF_CC" }, ATM = { "Atmosphere", "DF_ATM" }, BLOOM = { "BloomEffect", "DF_BLOOM" },
	DOF = { "DepthOfFieldEffect", "DF_DOF" }, SUN = { "SunRaysEffect", "DF_SUN" } }
function Q.anh_sang(p)
	for k, v in p do
		local lop = LOP[k]
		if lop then local e = effect(lop[1], lop[2]) for a, b in v do e[a] = b end
		else Lg[k] = v end
	end
end

-- màn hiệu chỉnh: tấm magenta sát máy che kín viewport; View Selector / UI Studio hiện lên trên là phần không magenta
function Q.man(bat)
	local cu = workspace:FindFirstChild("DF_MAN")
	if cu then cu:Destroy() end
	if not bat then return "tắt màn" end
	local cam = workspace.CurrentCamera
	local p = Instance.new("Part")
	p.Name, p.Anchored, p.CanCollide, p.CanQuery, p.CastShadow = "DF_MAN", true, false, false, false
	p.Material, p.Color, p.Size = Enum.Material.Neon, Color3.fromRGB(255, 0, 255), Vector3.new(400, 400, .2)
	p.CFrame = cam.CFrame * CFrame.new(0, 0, -1)
	p.Parent = workspace
	return "bật màn"
end

-- dấu vân tay ánh sáng: đổi → phải chờ hội tụ trước khi chụp (khung đầu và mỗi lần cắt sang preset khác)
local function van_sang()
	local t = {}
	for _, k in { "ClockTime", "Brightness", "ExposureCompensation", "Ambient", "OutdoorAmbient", "GeographicLatitude", "EnvironmentDiffuseScale", "EnvironmentSpecularScale" } do
		table.insert(t, tostring(Lg[k]))
	end
	for _, e in Lg:GetChildren() do
		if e:IsA("Atmosphere") then table.insert(t, tostring(e.Density) .. tostring(e.Haze)) end
		if e:IsA("Sky") then table.insert(t, e.SkyboxUp) end
	end
	return table.concat(t, "|")
end
Q.van_sang = van_sang
local function cho_hoi_tu(o)
	local t0, n = os.clock(), 0
	while n < (o.moi or 24) or os.clock() - t0 < (o.moi_giay or 5) do RS.RenderStepped:Wait() n += 1 end
end

local function goi(url)
	for lan = 1, 4 do
		local ok, r = pcall(H.GetAsync, H, url, true)
		if ok then return true, lan end
		RS.RenderStepped:Wait() -- 409 = máy chụp thấy khung cũ: chờ một khung rồi gọi lại cùng mã
	end
	return false, 4
end
local function ghi(cong, ten, bang)
	return pcall(H.PostAsync, H, string.format("http://127.0.0.1:%d/ghi/%s", cong, ten), H:JSONEncode(bang), Enum.HttpContentType.ApplicationJson)
end

--[[ o = { dat = function(t) -> id shot (tuỳ ý), t0 = 0, t1 = giây cuối (không gồm), fps = 24, cong = 8895,
          ten = "k%04d", moi = 24 (khung render tối thiểu), moi_giay = 5 (giây thật chờ mỗi khi thông số Lighting đổi:
          đo 08/12 Roblox cần 1–4,4 s thời gian thật để hội tụ ánh sáng sau khi đổi ClockTime/Ambient/Exposure; chờ theo số
          khung không đủ), cho = 2, cho_doi_shot = 12,
          nguon = { "đường/file.luau", ... } (bắt buộc có trong _G.DF_NGUON; mặc định: tất cả đã nạp), ghi_chu = "" }
]]
function Q.quay(o)
	local fps, cong = o.fps or 24, o.cong or 8895
	local f0, f1 = math.floor((o.t0 or 0) * fps + .5), math.floor((o.t1 or 30) * fps + .5) - 1
	local nguon, thieu = {}, {}
	local NG = _G.DF_NGUON or {}
	if o.nguon then for _, f in o.nguon do if NG[f] then nguon[f] = NG[f] else table.insert(thieu, f) end end
	else for f, v in NG do nguon[f] = v end end
	if #thieu > 0 then error("chưa nạp qua _G.DF_NAP (không chứng minh được bản đang chạy): " .. table.concat(thieu, ", ")) end
	local mf = { fps = fps, khung_dau = f0, khung_cuoi = f1, ten = o.ten or "k%04d", nguon = nguon, bat_dau = os.date("!%Y-%m-%dT%H:%M:%SZ"),
		place = game.Name, ghi_chu = o.ghi_chu, loi = {}, xong = false }
	assert(ghi(cong, "manifest.json", mf), "không ghi được manifest qua cổng " .. cong .. " (máy chụp chưa chạy?)")
	game:GetService("Selection"):Set({})
	workspace:SetAttribute("DF_QUAY", "chay")
	_G.DF_DUNG = false
	task.spawn(function()
		-- mồi: đặt khung đầu và chờ ánh sáng hội tụ → hết nháy khung đầu
		o.dat(f0 / fps)
		cho_hoi_tu(o)
		local sang = van_sang()
		mf.cho_anh_sang = {}
		local truoc = nil
		for f = f0, f1 do
			if _G.DF_DUNG then mf.dung_giua = f break end
			local s = o.dat(f / fps)
			local n = (s ~= truoc and f > f0) and (o.cho_doi_shot or 12) or (o.cho or 2)
			truoc = s
			for _ = 1, n do RS.RenderStepped:Wait() end
			local vs = van_sang()
			if vs ~= sang and o.moi_giay ~= 0 then cho_hoi_tu(o) table.insert(mf.cho_anh_sang, f) end
			sang = vs
			local ok = goi(string.format("http://127.0.0.1:%d/chup/%s?ma=%d", cong, string.format(mf.ten, f), f))
			if not ok then table.insert(mf.loi, f) end
			workspace:SetAttribute("DF_QUAY", "khung " .. f)
		end
		mf.xong = not mf.dung_giua
		mf.ket_thuc = os.date("!%Y-%m-%dT%H:%M:%SZ")
		ghi(cong, "manifest.json", mf)
		workspace:SetAttribute("DF_QUAY", mf.xong and ("xong, lỗi " .. #mf.loi) or "dừng")
	end)
	return string.format("bắt đầu khung %d..%d", f0, f1)
end

return Q
