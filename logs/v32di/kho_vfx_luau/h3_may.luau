--!nocheck
-- KhoVfx.luau — MÁY PHÁT kho VFX (CHƯA THỬ trong Studio). ve(t, ds, cf, fov, tim): hàm thuần của t, tua lui được.
-- ds = { {vfx="gian", tu=3.2, neo="Tuan/Head", co=1.6}, ... }   co = stud; neo = đường dẫn vật hoặc Vector3; tia: neo + neo2
-- tim(neo) -> CFrame của vật trong cảnh. cf, fov = máy quay của khung t. Kho = kho.json đã nạp; nguon = "rbxasset://textures/kho_vfx/" hoặc bảng id.
local M, KHO, NGUON, BE, F = {}, {}, "rbxasset://textures/kho_vfx/", {}, nil
local V3, UD = Vector3.new, UDim2.fromScale
local function kep(x, a, b) return math.max(a or 0, math.min(b or 1, x)) end
local function em(x) return x * x * (3 - 2 * x) end
function M.nap(kho, nguon) KHO = kho if nguon then NGUON = nguon end end
local function anhCua(ma) return type(NGUON) == "table" and NGUON[ma] or NGUON .. ma .. ".png" end

function M.trangThai(g, t)   -- chép phat.py
	local ma, s = g.vfx, g.seed or 0
	local bo = KHO[ma] and ma or ma .. "_0"
	local e = KHO[bo] if not e then return {} end
	local lap, n = e.lap == true, e.n
	local dai = g.dai or (lap and 2 or (n and n / e.fps or 1.5))
	local x = math.round((t - g.tu) * 1e4) / 1e4
	if x < 0 or x >= dai - 1e-6 then return {} end
	local mo = lap or not n
	local ro = (g.ro or 1) * kep(mo and x / .1 or 1) * kep(mo and (dai - x) / .12 or 1)
	if e.cuon then
		local q = {}
		for L, c in {{1, 1}, {.6, .7}} do
			local l = L - 1
			local x0 = (e.cuon[1] * x * c[1] + l * .37 + s * .13) % 1
			local y0 = ((e.cuon[2] * x * c[1] + l * .5 + s * .29) % 1.77778) / 1.77778
			for a = 0, 1 do for b = 0, 1 do table.insert(q, {anh = bo, co = 1, dx = x0 - a, dy = y0 - b, xoay = 0, ro = ro * c[2]}) end end
		end
		return q
	end
	if e.quet then local u = em(x / dai) return {{anh = bo, co = 1, dx = 1.05 - 2.6 * u, dy = 0, xoay = 0, ro = 1}, {anh = bo, co = 1, dx = 2 - 2.6 * u, dy = 0, xoay = 180, ro = 1}} end
	if not n then
		if bo ~= ma then bo = ma .. "_" .. math.floor(x * 12 + s + 1e-6) % 3 end
		return {{anh = bo, co = 1 + .03 * math.sin(x * 9), dx = 0, dy = 0, xoay = 0, ro = ro}}
	end
	local k = lap and math.floor(x * e.fps + s * 3 + 1e-6) % n or math.min(n - 1, math.floor(x / dai * n + 1e-6))
	return {{anh = bo, o = {k % 4 * 256 + 2, math.floor(k / 4) * 256 + 2}, co = lap and .6 + .4 * em(kep(x / .1)) or 1, dx = 0, dy = 0, xoay = g.xoay or 0, ro = ro}}
end

local function goc()
	if F and F.Parent then return F end
	local cu = workspace:FindFirstChild("KhoVfxHien") if cu then cu:Destroy() end
	F = Instance.new("Folder") F.Name = "KhoVfxHien" F.Archivable = false F.Parent = workspace BE = {}
	return F
end
local function lay(kieu, i)   -- bể vật: mỗi lượt đặt lại đủ thuộc tính
	goc() local k = kieu .. i
	local x = BE[k] if x then return x end
	local p = Instance.new("Part") p.Name = k p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false p.Transparency = 1 p.Size = V3(.05, .05, .05)
	local ds, g = {}, nil
	for j = 1, (kieu == "BB" and 1 or 2) do
		if kieu == "BB" then g = Instance.new("BillboardGui") else g = Instance.new("SurfaceGui") g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize g.CanvasSize = kieu == "MAN" and Vector2.new(576, 1024) or Vector2.new(1024, 1024) g.Face = kieu == "SAN" and Enum.NormalId.Top or (j == 1 and Enum.NormalId.Back or Enum.NormalId.Front) end
		g.LightInfluence = 0 g.Parent = p
		if kieu == "MAN" then g.AlwaysOnTop = true end
		local a = Instance.new("ImageLabel") a.BackgroundTransparency = 1 a.AnchorPoint = Vector2.new(.5, .5) a.Position = UD(.5, .5) a.Size = UD(1, 1) a.Parent = g
		ds[j] = {g = g, a = a}
		if kieu == "SAN" or kieu == "MAN" then break end
	end
	p.Parent = F BE[k] = {p = p, ds = ds} return BE[k]
end

function M.ve(t, ds, cf, fov, tim)
	for _, x in BE do for _, d in x.ds do d.g.Enabled = false end end
	local dem = 0
	for _, g in ds do
		for _, q in M.trangThai(g, t) do
			dem += 1
			local e = KHO[q.anh] local nm = g.kieuNeo or e.neo
			local kieu = nm == "man" and "MAN" or nm == "nam" and "SAN" or nm == "tia" and "TIA" or "BB"
			local x, co = lay(kieu, dem), (g.co or 2) * q.co
			if kieu == "MAN" then
				local h = 2 * .8 * math.tan(math.rad(fov) / 2) local w = h * 9 / 16
				x.p.Size = V3(w, h, .01) x.p.CFrame = cf * CFrame.new(0, 0, -.8)
			elseif kieu == "SAN" then x.p.Size = V3(co, .02, co) x.p.CFrame = CFrame.new(tim(g.neo).Position + V3(0, .03, 0))
			elseif kieu == "TIA" then
				local a, b = tim(g.neo).Position, tim(g.neo2).Position local X = (b - a).Unit
				local Z = cf.Position - (a + b) / 2 Z = Z - X * Z:Dot(X) Z = Z.Unit
				x.p.Size = V3((b - a).Magnitude, g.co or .6, .02) x.p.CFrame = CFrame.fromMatrix((a + b) / 2, X, Z:Cross(X), Z)
			else
				local c = tim(g.neo) local lech = nm == "dau" and V3(0, 1.1 + co / 2, 0) or nm == "san" and V3(0, co * .3, 0) or V3()
				x.p.CFrame = CFrame.new((nm == "mat" and (c * CFrame.new(0, 0, -.75)).Position or c.Position) + lech)
				x.ds[1].g.Size = UD(co, co) x.ds[1].g.StudsOffset = V3(g.lechX or 0, g.lechY or 0, e.sau and -1.5 or .6)
			end
			for _, d in x.ds do
				d.g.Enabled = true d.a.Image = anhCua(q.anh)
				d.a.ImageColor3 = Color3.fromHex(g.mau or e.mau or "#ffffff") d.a.ImageTransparency = 1 - q.ro d.a.Rotation = q.xoay
				d.a.Position = UD(.5 + q.dx, .5 + q.dy) d.a.Size = UD(kieu == "MAN" and q.co * 1.002 or 1, kieu == "MAN" and q.co * 1.002 or 1)
				d.a.ImageRectOffset = q.o and Vector2.new(q.o[1], q.o[2]) or Vector2.zero
				d.a.ImageRectSize = q.o and Vector2.new(252, 252) or Vector2.zero
				d.g.ClipsDescendants = kieu == "MAN" if kieu == "MAN" then d.g.ZOffset = dem end   -- nhiều lớp phủ cùng độ sâu
			end
		end
	end
	return dem
end
function M.don() if F then F:Destroy() end F, BE = nil, {} end
return M
