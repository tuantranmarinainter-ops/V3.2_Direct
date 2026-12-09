--!nocheck
-- VO RUNTIME STUDIO (CHUA THU trong Studio). Con: ModuleScript Loi (loi.lua), Kho (kho.lua), Tam (tam.lua). Chi ve lai danh sach phang.
-- local V = require(KhoVFX); V.TAM_A, V.TAM_B = "rbxassetid://..", "rbxassetid://.."
-- V.xem(gio, { {ma="gan", tu=12.3, moc=dau, seed=1}, {ma="ban", tu=20, moc=tay, den=nguc}, {ma="vien_do", tu=30} })
local Loi, Kho, Tam = require(script.Parent.h2_loi), require(script.Parent.h2_kho), require(script.Parent.h2_tam)
local M = { TAM_A = "", TAM_B = "" }
local BE = {} -- moi dong mot cho
local function goc() local f = workspace:FindFirstChild("KhoVFX") if not f then f = Instance.new("Folder") f.Name = "KhoVFX" f.Archivable = false f.Parent = workspace end return f end
local COT = 30 -- canh canvas (stud); 24 px/stud o san / nd
local function tao(i, noi)
	local p, g
	if noi == "man" then
		g = Instance.new("ScreenGui") g.IgnoreGuiInset = true g.DisplayOrder = 5 + i g.Parent = game:GetService("Players").LocalPlayer:WaitForChild("PlayerGui")
	else
		p = Instance.new("Part") p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow = true, false, false, false, false
		p.Transparency = 1 p.Size = noi == "bb" and Vector3.new(.05, .05, .05) or Vector3.new(COT, COT, .05) p.Parent = goc()
		g = Instance.new(noi == "bb" and "BillboardGui" or "SurfaceGui") g.LightInfluence = 0 g.ClipsDescendants = false
		if noi == "bb" then g.Size = UDim2.fromScale(COT, COT) else g.Face = Enum.NormalId.Front g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud = 24 end
		g.Parent = p
	end
	return { p = p, g = g, anh = {}, chu = {}, noi = noi }
end
local function cf(m) return typeof(m) == "Instance" and (m:IsA("Attachment") and m.WorldCFrame or m:GetPivot()) or m end
local function ve1(b, d, t)
	local H = Kho.K[d.ma]
	local cam = workspace.CurrentCamera
	local A, L = d.moc and cf(d.moc), nil
	if b.noi == "nd" then
		local B = cf(d.den).Position L = (B - A.Position).Magnitude
		local up = (B - A.Position).Unit
		local tam = (A.Position + B) / 2
		local nhin = (cam.CFrame.Position - tam) nhin = (nhin - up * nhin:Dot(up)).Unit
		b.p.CFrame = CFrame.fromMatrix(tam, up:Cross(-nhin), up, -nhin) -- mat Front (-Z) huong ve may; can kiem lai dau trai/phai trong Studio
	elseif b.noi == "san" then b.p.CFrame = CFrame.new(A.Position + Vector3.new(0, .06, 0)) * CFrame.Angles(math.rad(90), 0, 0)
	elseif b.noi == "bb" then b.p.Position = A.Position + (d.lech or Vector3.zero) b.g.StudsOffset = Vector3.new(0, 0, d.sau and -2 or 1.2) end
	local ds = Loi.ve(H, t, { dai = d.dai, mau = d.mau, chu = d.chu, co = d.co, L = L, mat_do = d.mat_do }, d.seed or 1)
	local na, nc = 0, 0
	for i, e in ipairs(ds) do
		local o
		if string.sub(e[1], 1, 1) == "#" then
			nc += 1 o = b.chu[nc]
			if not o then o = Instance.new("TextLabel") o.BackgroundTransparency = 1 o.TextScaled = true o.Font = Enum.Font.Bangers o.AnchorPoint = Vector2.new(.5, .5) local s = Instance.new("UIStroke") s.Thickness = 3 s.Color = Color3.fromRGB(15, 10, 20) s.Parent = o o.Parent = b.g b.chu[nc] = o end
			o.Text = string.sub(e[1], 2) o.TextColor3 = Color3.fromRGB(e[8], e[9], e[10]) o.TextTransparency = 1 - e[11] o.UIStroke.Transparency = 1 - e[11]
		else
			na += 1 o = b.anh[na]
			if not o then o = Instance.new("ImageLabel") o.BackgroundTransparency = 1 o.AnchorPoint = Vector2.new(.5, .5) o.Parent = b.g b.anh[na] = o end
			local s = Tam[e[1]] local k = s[2] + e[2]
			o.Image = s[1] == "A" and M.TAM_A or M.TAM_B o.ImageRectSize = Vector2.new(126, 126) o.ImageRectOffset = Vector2.new(k % 8 * 128 + 1, math.floor(k / 8) * 128 + 1)
			o.ImageColor3 = Color3.fromRGB(e[8], e[9], e[10]) o.ImageTransparency = 1 - e[11]
		end
		o.Visible = true o.ZIndex = i o.Rotation = e[7]
		local x, y, w, h = e[3], e[4], e[5], e[6]
		if b.noi == "man" then -- 10 don vi = be ngang, cao theo ti le that
			local v = cam.ViewportSize local u = v.Y / 17.8 o.Position = UDim2.new(.5, x * u, .5, -y * u) o.Size = UDim2.fromOffset(w * u, h * u)
		else
			if b.noi == "nd" then y = y - L / 2 end
			o.Position = UDim2.fromScale(.5 + x / COT, .5 - y / COT) o.Size = UDim2.fromScale(w / COT, h / COT)
		end
	end
	for i = na + 1, #b.anh do b.anh[i].Visible = false end
	for i = nc + 1, #b.chu do b.chu[i].Visible = false end
end
function M.xem(gio, DS)
	for i, d in ipairs(DS) do
		local H = Kho.K[d.ma] local t = gio - d.tu local b = BE[i]
		if not H then warn("KhoVFX: khong co ma " .. tostring(d.ma)) continue end
		if t < 0 or t > (d.dai or H.dai) then if b then b.g.Enabled = false end continue end
		if b and b.noi ~= H.noi then if b.p then b.p:Destroy() else b.g:Destroy() end b = nil end
		if not b then b = tao(i, H.noi) BE[i] = b end
		b.g.Enabled = true ve1(b, d, t)
	end
end
function M.don() for _, b in pairs(BE) do if b.p then b.p:Destroy() else b.g:Destroy() end end BE = {} end
return M
