--[[ V3.2_Di T5 · do_sang.luau — đo sáng F1 (ước lượng, không chụp ảnh).
  local S = _G.DF_NAP("tools/v32di/do_sang.luau")
  local ds, tt = S.do_shot(E, shot, { ghi = true|false, tap = "<tập>" })   -- cùng dạng kết quả với do_anim; ma = "F1"
Độ sáng 0..255 tại đầu và thân mỗi vai, ở các mốc E.ds_mau(shot), lấy trung bình; dưới f1_sang_min (nguong.json) thì báo F1.
Mô hình ước lượng (thang xám 0..255, dựng cho khớp ngưỡng q6_sang_min = 80 đo trên ảnh):
  nền   = (độ chói Ambient + độ chói OutdoorAmbient) / 2
  mặt trời = 255 * 0,12 * Brightness * sunDir.Y, chỉ khi sunDir.Y > 0,05 và tia từ điểm tới mặt trời không bị khối (Transparency < 0,5) chắn
  đèn (Point/Spot/Surface bật) = 255 * 0,2 * Brightness * (1 - d / Range) * độ chói màu đèn; Spot: trong nửa góc Angle; Surface: điểm ở phía trước mặt Face;
         Shadows = true thì có tia kiểm chắn
  tổng  = (nền + mặt trời + đèn) * 2^ExposureCompensation, kẹp 0..255.
Ghi kết quả (JSON LIST bản ghi, shot sạch thì []) tới _G.DF_GHI_GOC (mặc định http://127.0.0.1:8895/ghi/) .. <tập>/di/do/<shot>.sang.json (khác tên với do_anim). POST hỏng: tt.ok=false + warn("CẢNH BÁO: chưa ghi được ...").
]]
local S = {}
local H = game:GetService("HttpService")
local LT = game:GetService("Lighting")

local _ng
local function ng(ma)
	if not _ng then _ng = H:JSONDecode(_G.DF_GET("tools/v32di/nguong.json")) end
	local e = _ng[ma]
	if not e then error("nguong.json thiếu " .. ma, 0) end
	return e
end
local function can(duong)
	if not (_G.DF_NGUON and _G.DF_NGUON[duong]) then error("chưa nạp " .. duong, 0) end
end
local function choi(c) return (.299 * c.R + .587 * c.G + .114 * c.B) * 255 end

local function den_trong_vung()
	local ra = {}
	for _, l in workspace:GetDescendants() do
		if l:IsA("Light") and l.Enabled then
			local p, nor = l.Parent, nil
			local vt
			if p and p:IsA("Attachment") then vt = p.WorldPosition
			elseif p and p:IsA("BasePart") then
				vt = p.Position
				if l:IsA("SpotLight") or l:IsA("SurfaceLight") then nor = p.CFrame:VectorToWorldSpace(Vector3.FromNormalId(l.Face)) end
			end
			if vt then table.insert(ra, { l = l, vt = vt, nor = nor }) end
		end
	end
	return ra
end

local function sang_diem(p, rp, ds_den)
	local nen = (choi(LT.Ambient) + choi(LT.OutdoorAmbient)) / 2
	local mt = 0
	local sd = LT:GetSunDirection()
	if sd.Y > .05 then
		local r = workspace:Raycast(p, sd * 1000, rp)
		if not (r and r.Instance.Transparency < .5) then mt = 255 * .12 * LT.Brightness * sd.Y end
	end
	local den = 0
	for _, d in ds_den do
		local l = d.l
		local v = d.vt - p
		local kc = v.Magnitude
		if l.Range > 0 and kc < l.Range and kc > 1e-4 then
			local huong = (p - d.vt).Unit
			local thay = true
			if d.nor then
				if l:IsA("SpotLight") then thay = math.deg(math.acos(math.clamp(d.nor:Dot(huong), -1, 1))) <= l.Angle / 2
				else thay = d.nor:Dot(huong) > 0 end
			end
			if thay and l.Shadows then
				local r = workspace:Raycast(d.vt, p - d.vt, rp)
				if r and r.Instance.Transparency < .5 then thay = false end
			end
			if thay then den += 255 * .2 * l.Brightness * (1 - kc / l.Range) * choi(l.Color) / 255 end
		end
	end
	return math.clamp((nen + mt + den) * 2 ^ LT.ExposureCompensation, 0, 255)
end

function S.do_shot(E, shot, o)
	o = o or {}
	can("tools/v32di/phim_khung.luau")
	can("tools/v32di/direct/dien.luau")
	local cfg = E.cfg
	local kq = {}
	local tens = {}
	for ten in shot.vai or {} do
		if cfg.vai[ten] then table.insert(tens, ten) end
	end
	table.sort(tens)
	local excl = {}
	for _, m in cfg.vai do table.insert(excl, m) end
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	rp.FilterDescendantsInstances = excl
	local ds_den = den_trong_vung()
	local tong, thap = {}, {}
	for _, ten in tens do tong[ten] = { 0, 0 } thap[ten] = { math.huge, shot.t0 } end
	local mau = E.ds_mau(shot)
	for _, t in mau do
		E.dat(t)
		for _, ten in tens do
			local m = cfg.vai[ten]
			local vs = {}
			for _, kn in { "Head", "Torso" } do
				local p = m:FindFirstChild(kn, true)
				if p then table.insert(vs, sang_diem(p.Position, rp, ds_den)) end
			end
			if #vs > 0 then
				local tb = 0
				for _, x in vs do tb += x end
				tb /= #vs
				tong[ten][1] += tb
				tong[ten][2] += 1
				if tb < thap[ten][1] then thap[ten] = { tb, t } end
			end
		end
	end
	local nf = ng("f1_sang_min")
	for _, ten in tens do
		if tong[ten][2] > 0 then
			local tb = tong[ten][1] / tong[ten][2]
			if tb < nf.gia_tri then
				table.insert(kq, { ma = "F1", muc = nf.muc, shot = shot.id, giay = thap[ten][2], vai = ten, gia_tri = tb, nguong = nf.gia_tri })
			end
		end
	end
	local tt = { ok = false, bo = true }
	if o.ghi ~= false then
		local tap = o.tap or E.tap or "tap"
		local goc_ghi = _G.DF_GHI_GOC or "http://127.0.0.1:8895/ghi/"
		local url = goc_ghi .. tap .. "/di/do/" .. shot.id .. ".sang.json"
		local ok, e = pcall(function()
			return H:PostAsync(url, H:JSONEncode(kq), Enum.HttpContentType.ApplicationJson)
		end)
		tt = { ok = ok, loi = (not ok) and tostring(e) or nil }
		if not ok then
			warn("CẢNH BÁO: chưa ghi được " .. shot.id .. ".sang.json tới " .. url .. " (" .. tostring(e) .. "): kết quả đo sáng chưa vào phiếu/nợ")
		end
	end
	return kq, tt
end

return S
