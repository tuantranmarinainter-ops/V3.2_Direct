--[[ T9 Bóng bay · K3 vai: dựng vai R6 từ thân chuẩn kho_kit/loi/than/<dang>.rbxm (không mượn place khác).
  local VB = _G.DF_NAP("tap_bong_bay_di/di/vai_bb.luau")
  local vai = VB.dung(goc, shot.vai_dung)   -- {ten = Model}
Mỗi vai: tô áo/quần/da (bỏ texture R12), tóc/mũ hàn vào đầu, 11 dải mặt có U/SPT cho TFE, thuộc tính Tuoi.
Chỉ HumanoidRootPart neo; khối khác theo Motor6D (dien.luau đổi C0), phụ kiện theo WeldConstraint.
]]
local VB = {}
local H = game:GetService("HttpService")
local V, CF = Vector3.new, CFrame.new
local CACHE = {}

local function tai(dang)
	if not CACHE[dang] then
		local bo = H:GetAsync(_G.DF_GOC .. "kho_kit/loi/than/" .. dang .. ".rbxm", true)
		local ds = game:GetService("SerializationService"):DeserializeInstancesAsync(buffer.fromstring(bo))
		local m = ds[1]
		if not m:IsA("Model") then m = m:FindFirstChildWhichIsA("Model", true) end
		CACHE[dang] = m
	end
	return CACHE[dang]:Clone()
end

local function han(p, dau)
	local w = Instance.new("WeldConstraint") w.Part0 = dau w.Part1 = p w.Parent = p
end

local function phu(m, ten, size, cf, mau, hinh)
	local hd = m.Head
	local p = Instance.new("Part") p.Name = ten p.Size = size p.Color = mau p.Material = Enum.Material.SmoothPlastic
	p.CanCollide = false p.CanTouch = false p.CanQuery = false p.Massless = true p.Anchored = false
	if hinh then p.Shape = hinh end
	p.CFrame = hd.CFrame * cf p.Parent = m.PhuKien
	han(p, hd)
	return p
end

local function dau_tren(m, kieu, toc)
	local s = m.Head.Size
	local c = Color3.fromHex(toc)
	if kieu == "mu_bao_ve" then
		phu(m, "Mu", V(s.Y * .42, s.X * 1.08, s.X * 1.08), CF(0, s.Y * .56, .02) * CFrame.Angles(0, 0, math.pi / 2), Color3.fromHex("2f4f7f"), Enum.PartType.Cylinder)
		phu(m, "VanhMu", V(s.X * .9, .1, s.Z * .5), CF(0, s.Y * .52, -s.Z * .62), Color3.fromHex("1f2f4f"))
		phu(m, "HuyHieu", V(.3, .3, .05), CF(0, s.Y * .62, -s.Z * .55), Color3.fromHex("f2c14e"))
		phu(m, "TocGay", V(s.X * 1.02, s.Y * .35, s.Z * .3), CF(0, 0, s.Z * .4), c)
		return
	end
	phu(m, "TocDinh", V(s.X * 1.06, s.Y * .26, s.Z * 1.06), CF(0, s.Y * .5, .03), c)
	phu(m, "TocSau", V(s.X * 1.06, s.Y * .75, s.Z * .25), CF(0, s.Y * .12, s.Z * .44), c)
	phu(m, "TocMai", V(s.X * 1.0, s.Y * .08, s.Z * .16), CF(0, s.Y * .4, -s.Z * .5), c)
	if kieu == "duoi_ngua" then
		phu(m, "DuoiNgua", V(.55, .55, .55), CF(0, s.Y * .2, s.Z * .72), c, Enum.PartType.Ball)
		phu(m, "DuoiNgua2", V(.42, .9, .42), CF(0, -s.Y * .15, s.Z * .78), c, Enum.PartType.Ball)
		phu(m, "Chun", V(.3, .3, .3), CF(0, s.Y * .2, s.Z * .58), Color3.fromHex("f2c14e"), Enum.PartType.Ball)
	end
end

function VB.dung(goc, spec)
	local ra = {}
	for ten, d in spec do
		local cu = goc:FindFirstChild(ten) if cu then cu:Destroy() end
		local m = tai(d.dang)
		m.Name = ten
		m:SetAttribute("Tuoi", d.tuoi)
		for _, x in m:GetDescendants() do
			if x:IsA("Texture") and (x.Name == "R12Tex" or x.Name == "MatTex") then x:Destroy() end -- T10: MatTex = mặt cười gốc của thân rbxm, lộ dưới TFE
			if x:IsA("BasePart") then x.Anchored = (x.Name == "HumanoidRootPart") end
		end
		local ao, quan, da = Color3.fromHex(d.ao), Color3.fromHex(d.quan), Color3.fromHex(d.da)
		m.Torso.Color = ao m.Head.Color = da
		local tay = d.dang == "hoc_sinh" and da or ao
		m["Left Arm"].Color = tay m["Right Arm"].Color = tay
		m["Left Leg"].Color = quan m["Right Leg"].Color = quan
		for _, p in m.PhuKien.Mat:GetChildren() do
			local k = tonumber(p.Name:sub(4)) - 1
			p:SetAttribute("U", math.max(k * .16625 - (k == 0 and .0008 or 0), -.0008))
			p:SetAttribute("SPT", 1.83 * p.Size.X / .168)
		end
		if d.dang == "hoc_sinh" then -- tay áo ngắn
			for _, n in { "Left Arm", "Right Arm" } do
				local a = m[n]
				local p = Instance.new("Part") p.Name = "TayAo" .. n:gsub(" ", "") p.Size = V(a.Size.X + .04, a.Size.Y * .3, a.Size.Z + .04)
				p.Color = ao p.Material = Enum.Material.SmoothPlastic p.CanCollide = false p.Massless = true p.Anchored = false
				p.CFrame = a.CFrame * CF(0, a.Size.Y * .35, 0) p.Parent = m.PhuKien
				local w = Instance.new("WeldConstraint") w.Part0 = a w.Part1 = p w.Parent = p
			end
		end
		dau_tren(m, d.dau, d.toc)
		m.Parent = goc
		ra[ten] = m
	end
	return ra
end

return VB
