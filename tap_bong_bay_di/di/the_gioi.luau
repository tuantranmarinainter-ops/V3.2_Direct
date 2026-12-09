--[[ T9 Bóng bay · K2 thế giới (dựng từ đầu, khối thô vật liệu Roblox, lưới thấp).
Sân trường tâm C = (-9000, 0, 0), mặt sân y = 0. Dãy lớp phía bắc z = -38, cổng phía đông x = -8950, phố ngoài cổng.
  local W = _G.DF_NAP("tap_bong_bay_di/di/the_gioi.luau"); local so = W.dung(workspace.DI_tap_bong_bay_di)
]]
local W = {}
local V, CF = Vector3.new, CFrame.new
local X0 = -9000
local function hex(h) return Color3.fromHex(h) end

local cha, dem
local function khoi(ten, size, pos, mau, vl, hinh)
	local p = Instance.new("Part")
	p.Name = ten p.Anchored = true p.CanCollide = false p.CanTouch = false p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	p.Size = size p.CFrame = typeof(pos) == "CFrame" and pos or CF(pos) p.Color = mau p.Material = vl or Enum.Material.SmoothPlastic
	if hinh then p.Shape = hinh end
	p.Parent = cha dem += 1
	return p
end
local function o(x, y, z) return V(X0 + x, y, z) end

local function cay(x, z, cao, mau)
	cao = cao or 9
	khoi("ThanCay", V(cao * .55, 1, 1), CF(o(x, cao * .275, z)) * CFrame.Angles(0, 0, math.pi / 2), hex("6b4a2b"), Enum.Material.Wood, Enum.PartType.Cylinder)
	khoi("Tan", V(1, 1, 1) * cao * .62, o(x, cao * .72, z), mau or hex("4f8f3a"), Enum.Material.Grass, Enum.PartType.Ball)
	khoi("Tan2", V(1, 1, 1) * cao * .45, o(x + cao * .18, cao * .9, z - cao * .1), hex("5fa346"), Enum.Material.Grass, Enum.PartType.Ball)
end

local function nha(x, z, rong, sau, cao, mau, mai)
	khoi("Nha", V(rong, cao, sau), o(x, cao / 2, z), mau, Enum.Material.Concrete)
	khoi("Mai", V(rong + 1, 1, sau + 1), o(x, cao + .5, z), mai, Enum.Material.Slate)
	for i = -1, 1 do
		khoi("CuaSo", V(.2, 2.2, 2.2), o(x - rong / 2 - .05, cao * .62, z + i * sau / 3.2), hex("9ec9e6"), Enum.Material.Glass).Transparency = .15
	end
	khoi("CuaDi", V(.2, 4, 2.4), o(x - rong / 2 - .05, 2, z + sau / 2.6), hex("7a4b2a"), Enum.Material.Wood)
end

function W.dung(goc)
	local cu = goc:FindFirstChild("TheGioi") if cu then cu:Destroy() end
	local m = Instance.new("Model") m.Name = "TheGioi" m.Parent = goc
	cha, dem = m, 0
	-- nền: cỏ rộng, sân bê tông, vạch sân
	khoi("NenCo", V(260, 1, 200), o(10, -.5, 0), hex("6fa152"), Enum.Material.Grass)
	khoi("San", V(104, .2, 76), o(0, .0, 0), hex("c9c4b8"), Enum.Material.Concrete)
	for _, d in { { V(60, .05, .3), o(0, .12, 18) }, { V(60, .05, .3), o(0, .12, -18) }, { V(.3, .05, 36), o(-30, .12, 0) }, { V(.3, .05, 36), o(30, .12, 0) }, { V(.3, .05, 36), o(0, .12, 0) } } do
		khoi("Vach", d[1], d[2], hex("f2f2f2"))
	end
	khoi("VongTron", V(.05, 10, 10), CF(o(0, .12, 0)) * CFrame.Angles(0, 0, math.pi / 2), hex("e8e3d8"), nil, Enum.PartType.Cylinder)
	khoi("VongTron2", V(.06, 9.4, 9.4), CF(o(0, .13, 0)) * CFrame.Angles(0, 0, math.pi / 2), hex("c9c4b8"), nil, Enum.PartType.Cylinder)
	-- dãy lớp 2 tầng phía bắc
	local z = -40
	khoi("DayLop", V(90, 16, 10), o(-6, 8, z), hex("f0d9a8"), Enum.Material.Concrete)
	khoi("MaiDayLop", V(94, 1.2, 13), o(-6, 16.6, z + .5), hex("b5523b"), Enum.Material.Slate)
	khoi("HienLang", V(90, .6, 3.5), o(-6, 7.9, z + 6.6), hex("d9c08f"), Enum.Material.Concrete)
	khoi("LanCan", V(90, 1.2, .3), o(-6, 8.8, z + 8.2), hex("e8e3d8"), Enum.Material.Concrete)
	for i = 0, 10 do
		khoi("Cot", V(.8, 16, .8), o(-50 + i * 8.8, 8, z + 8), hex("e8e3d8"), Enum.Material.Concrete)
	end
	for tang = 0, 1 do
		for i = 0, 9 do
			local x = -46 + i * 8.8
			khoi("CuaLop", V(3, 3.2, .2), o(x, 3.6 + tang * 8, z + 5.05), hex("8fb8d6"), Enum.Material.Glass).Transparency = .1
			khoi("Khung", V(3.4, .3, .25), o(x, 5.3 + tang * 8, z + 5.07), hex("ffffff"))
			if i % 3 == 1 then khoi("CuaRaVao", V(2.4, 5, .2), o(x + 3.6, 2.5 + tang * 8, z + 5.05), hex("7d5634"), Enum.Material.Wood) end
		end
	end
	-- đồng hồ + bảng tên trường
	local bang = khoi("BangTen", V(18, 3, .4), o(-6, 13.5, z + 5.3), hex("1f5fa8"))
	local g = Instance.new("SurfaceGui") g.Face = Enum.NormalId.Back g.CanvasSize = Vector2.new(600, 100) g.Parent = bang
	local tx = Instance.new("TextLabel") tx.Size = UDim2.fromScale(1, 1) tx.BackgroundTransparency = 1 tx.Text = "TRƯỜNG TIỂU HỌC BÓNG BAY" tx.TextColor3 = hex("ffffff") tx.TextScaled = true tx.Font = Enum.Font.GothamBold tx.Parent = g
	khoi("DongHo", V(.4, 3.2, 3.2), CF(o(14, 13.5, z + 5.3)) * CFrame.Angles(0, math.pi / 2, 0) * CFrame.Angles(0, 0, 0), hex("ffffff"), nil, Enum.PartType.Cylinder)
	khoi("KimDai", V(.15, 1.3, .1), o(14, 14.05, z + 5.55), hex("222222"))
	khoi("KimNgan", V(.9, .15, .1), o(14.35, 13.5, z + 5.55), hex("222222"))
	-- hàng rào + cổng phía đông (x = +50)
	for zz = -36, 36, 4 do
		if math.abs(zz) > 5 then khoi("CocRao", V(.4, 3.2, .4), o(50, 1.6, zz), hex("2e5d3a"), Enum.Material.Metal) end
	end
	khoi("ThanhRao1", V(.25, .25, 31), o(50, 2.8, -20.5), hex("2e5d3a"), Enum.Material.Metal)
	khoi("ThanhRao2", V(.25, .25, 31), o(50, 2.8, 20.5), hex("2e5d3a"), Enum.Material.Metal)
	khoi("ThanhRao3", V(.25, .25, 31), o(50, 1.2, -20.5), hex("2e5d3a"), Enum.Material.Metal)
	khoi("ThanhRao4", V(.25, .25, 31), o(50, 1.2, 20.5), hex("2e5d3a"), Enum.Material.Metal)
	khoi("TruCong1", V(1.6, 7, 1.6), o(50, 3.5, -5.5), hex("e8e3d8"), Enum.Material.Brick)
	khoi("TruCong2", V(1.6, 7, 1.6), o(50, 3.5, 5.5), hex("e8e3d8"), Enum.Material.Brick)
	local vom = khoi("VomCong", V(1.2, 1.6, 12.6), o(50, 7.6, 0), hex("1f5fa8"))
	for _, f in { Enum.NormalId.Left, Enum.NormalId.Right } do
		local g2 = Instance.new("SurfaceGui") g2.Face = f g2.CanvasSize = Vector2.new(500, 64) g2.Parent = vom
		local t2 = Instance.new("TextLabel") t2.Size = UDim2.fromScale(1, 1) t2.BackgroundTransparency = 1 t2.Text = "CỔNG TRƯỜNG" t2.TextColor3 = hex("ffffff") t2.TextScaled = true t2.Font = Enum.Font.GothamBold t2.Parent = g2
	end
	khoi("CanhCong", V(.2, 2.6, 4.6), CF(o(51.5, 1.3, -7.6)) * CFrame.Angles(0, -.9, 0), hex("2e5d3a"), Enum.Material.Metal)
	khoi("ChotBaoVe", V(5, 4.6, 5), o(55, 2.3, -12), hex("dfe6ea"), Enum.Material.Concrete)
	khoi("MaiChot", V(6, .5, 6), o(55, 4.85, -12), hex("2f4f7f"), Enum.Material.Metal)
	khoi("CuaChot", V(.2, 1.8, 3), o(52.45, 3, -12), hex("9ec9e6"), Enum.Material.Glass)
	-- phố ngoài cổng: vỉa hè, đường nhựa, nhà phố
	khoi("ViaHe", V(6, .3, 200), o(56, .15, 0), hex("b8b2a6"), Enum.Material.Pavement)
	khoi("Duong", V(14, .2, 200), o(66, .1, 0), hex("3d3f44"), Enum.Material.Asphalt)
	for zz = -90, 90, 10 do khoi("VachDuong", V(.3, .05, 5), o(66, .22, zz), hex("f2f2f2")) end
	khoi("ViaHe2", V(6, .3, 200), o(76, .15, 0), hex("b8b2a6"), Enum.Material.Pavement)
	local mau_nha = { "e9a07a", "8cc0a8", "f2d16b", "b39ddb", "f28c8c", "9fc5e8" }
	for i = 0, 5 do
		nha(84, -45 + i * 15, 8, 12, 9 + (i % 3) * 3, hex(mau_nha[i + 1]), hex(i % 2 == 0 and "8a4b3a" or "4a5a6a"))
	end
	-- cây, cột cờ, ghế đá, bồn hoa, bóng rổ
	for _, c in { { -46, -28 }, { -46, 28 }, { 44, 28 }, { 44, -30 }, { -20, 32 }, { 20, 33 }, { -54, 0 }, { 92, -60 }, { 92, 55 }, { 72, 70 } } do cay(c[1], c[2]) end
	khoi("ChanCot", V(3, .6, 3), o(-10, .3, -24), hex("b8b2a6"), Enum.Material.Concrete)
	khoi("CotCo", V(16, .35, .35), CF(o(-10, 8, -24)) * CFrame.Angles(0, 0, math.pi / 2), hex("dcdcdc"), Enum.Material.Metal, Enum.PartType.Cylinder)
	khoi("Co", V(.1, 2.2, 3.4), o(-10, 14.6, -22.2), hex("d8262e"), Enum.Material.Fabric)
	for _, gx in { -24, 24 } do
		khoi("GheDa", V(5, .5, 1.6), o(gx, 1.2, 30), hex("9e9a92"), Enum.Material.Slate)
		khoi("ChanGhe1", V(.6, 1, 1.4), o(gx - 2, .5, 30), hex("8a867e"), Enum.Material.Slate)
		khoi("ChanGhe2", V(.6, 1, 1.4), o(gx + 2, .5, 30), hex("8a867e"), Enum.Material.Slate)
	end
	for _, bx in { -36, 26 } do
		khoi("BonHoa", V(6, 1.2, 2), o(bx, .6, -32), hex("b5523b"), Enum.Material.Brick)
		for i = -2, 2 do khoi("Hoa", V(.9, .9, .9), o(bx + i * 1.1, 1.5, -32), hex(i % 2 == 0 and "f2c14e" or "e86a8a"), nil, Enum.PartType.Ball) end
	end
	khoi("CotRo", V(.4, 8, .4), o(-40, 4, 10), hex("444444"), Enum.Material.Metal)
	khoi("BangRo", V(.2, 2.4, 3.4), o(-39.6, 8.2, 10), hex("ffffff"))
	khoi("VongRo", V(.1, 1.6, 1.6), CF(o(-38.9, 7.3, 10)) * CFrame.Angles(0, 0, math.pi / 2), hex("e8662e"), Enum.Material.Metal, Enum.PartType.Cylinder)
	return dem
end

function W.sang()
	local L = game:GetService("Lighting")
	L.ClockTime = 9.6 L.GeographicLatitude = 20 L.Brightness = 2.4 L.ExposureCompensation = .15
	L.Ambient = Color3.fromRGB(110, 110, 120) L.OutdoorAmbient = Color3.fromRGB(150, 150, 160)
	L.EnvironmentDiffuseScale = .5 L.EnvironmentSpecularScale = .3 L.GlobalShadows = true
	local at = L:FindFirstChildOfClass("Atmosphere") or Instance.new("Atmosphere", L)
	at.Density = .22 at.Offset = .1 at.Color = Color3.fromRGB(200, 215, 230) at.Decay = Color3.fromRGB(120, 140, 170) at.Haze = .6 at.Glare = .1
	if not L:FindFirstChildOfClass("Sky") then Instance.new("Sky", L) end
	local cc = L:FindFirstChild("CC_BB") or Instance.new("ColorCorrectionEffect", L)
	cc.Name = "CC_BB" cc.Saturation = .12 cc.Contrast = .06 cc.Brightness = .02
	return true
end

return W
