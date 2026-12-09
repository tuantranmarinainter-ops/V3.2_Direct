-- Mẫu khối xám nhân vật (thay tools/khoi_xam.lua, chốt 23/11 theo ý người dùng).
-- Chạy ở Edit (execute_luau). Làm 2 việc:
--  1) Dựng ReplicatedStorage.MauKhoiXam: 4 mẫu RIÊNG, không dính body hiện tại (tre_em, hoc_sinh, chuan = người lớn, nguoi_gia).
--     Mỗi mẫu: Than (khối xám, có tên trước + sau), Dau (đầu Roblox chuẩn, màu da), Dui + Cang (dùng khi ngồi). Cao đúng bảng Bước 5.
--  2) Cài LocalScript StarterPlayerScripts.KhoiMau: khi workspace:GetAttribute("KhoiXam") == true, mỗi diễn viên đang hiện được
--     clone 1 mẫu theo DangTuoi, đặt đúng mark + hướng (HumanoidRootPart) và đúng tư thế đứng/ngồi; ẩn body thật + phụ kiện không gắn đầu.
--     Mặt (PhuKien.Mat, đổi biểu cảm theo dope sheet) và phụ kiện đầu (tóc, mũ, kính, râu) của nhân vật đó GẮN LÊN đầu mẫu:
--     Dien vẫn đặt chúng theo xương head mỗi frame; đầu mẫu đặt đúng chỗ xương head nên chúng nằm khít trên đầu mẫu.
--     Thẻ ngực được đẩy ra trước mặt khối. Đạo cụ cầm tay giữ nguyên vị trí.
local RS = game:GetService("ReplicatedStorage")
local DA = Color3.fromRGB(226, 178, 140)
local XAM = Color3.fromRGB(150, 150, 150)
-- cao toàn thân (stud), rộng/sâu thân. Đầu: rộng 1,36 · cao 1,60 (vừa bên trong 11 dải mặt Mat).
local MAU = {
	tre_em = {cao = 3.98, rong = 1.55, sau = 0.95, ten = "TRẺ EM"},
	hoc_sinh = {cao = 5.00, rong = 1.75, sau = 1.0, ten = "HỌC SINH"},
	chuan = {cao = 5.48, rong = 2.0, sau = 1.1, ten = "NGƯỜI LỚN"},
	nguoi_gia = {cao = 4.90, rong = 1.95, sau = 1.1, ten = "NGƯỜI GIÀ"},
}
local DAU = Vector3.new(1.36, 1.60, 1.36)

local function part(par, ten, size, mau)
	local p = Instance.new("Part") p.Name = ten p.Size = size p.Color = mau p.Material = Enum.Material.SmoothPlastic
	p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.TopSurface = Enum.SurfaceType.Smooth p.BottomSurface = Enum.SurfaceType.Smooth
	p.Parent = par
	return p
end
local function nhan(p, chu)
	for _, f in ipairs({Enum.NormalId.Front, Enum.NormalId.Back}) do
		local g = Instance.new("SurfaceGui") g.Name = "Ten_" .. f.Name g.Face = f g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud
		g.PixelsPerStud = 80 g.LightInfluence = 0.2 g.Parent = p
		local t = Instance.new("TextLabel") t.Name = "Chu" t.Size = UDim2.fromScale(0.96, 0.24) t.Position = UDim2.fromScale(0.02, 0.40)
		t.BackgroundTransparency = 1 t.Text = chu t.TextScaled = true t.Font = Enum.Font.GothamBlack
		t.TextColor3 = Color3.fromRGB(10, 10, 14) t.TextStrokeColor3 = Color3.new(1, 1, 1) t.TextStrokeTransparency = 0.3 t.Parent = g
	end
end

local cu = RS:FindFirstChild("MauKhoiXam") if cu then cu:Destroy() end
local F = Instance.new("Folder") F.Name = "MauKhoiXam"
local x = 0
for dt, s in pairs(MAU) do
	local m = Instance.new("Model") m.Name = dt
	m:SetAttribute("Cao", s.cao) m:SetAttribute("Rong", s.rong) m:SetAttribute("Sau", s.sau)
	local co = s.cao - DAU.Y -- cổ
	local th = part(m, "Than", Vector3.new(s.rong, co, s.sau), XAM) th.CFrame = CFrame.new(x, co / 2, 0)
	nhan(th, s.ten)
	local d = part(m, "Dau", DAU, DA) d.CFrame = CFrame.new(x, co + DAU.Y / 2, 0)
	local me = Instance.new("SpecialMesh") me.MeshType = Enum.MeshType.Head me.Scale = Vector3.new(1, 1, 1) me.Parent = d
	local dui = part(m, "Dui", Vector3.new(s.rong * 0.9, 0.5, 1), XAM) dui.Transparency = 1
	local cang = part(m, "Cang", Vector3.new(s.rong * 0.9, 1, 0.5), XAM) cang.Transparency = 1
	nhan(cang, s.ten) for _, g in ipairs(cang:GetChildren()) do g.Chu.Size = UDim2.fromScale(0.96, 0.5) g.Chu.Position = UDim2.fromScale(0.02, 0.25) g.Enabled = false end
	dui.CFrame = th.CFrame cang.CFrame = th.CFrame
	m.PrimaryPart = th
	m.Parent = F
	x += 4
end
F.Parent = RS

local src = [==[
local RunS = game:GetService("RunService")
local RS = game:GetService("ReplicatedStorage")
local MAU = RS:WaitForChild("MauKhoiXam")
local B = workspace:WaitForChild("V31_B3_B")
local DAU_OFF = CFrame.new(0, -0.02, -0.75) * CFrame.fromMatrix(Vector3.zero, Vector3.new(1, 0, 0), Vector3.new(0, 0, -1), Vector3.new(0, 1, 0)) -- xương head: lên = -Z, trước = -Y
local KHO = Instance.new("Folder") KHO.Name = "KhoiMau_Chay" KHO.Parent = workspace
local function tenVai(n)
	if n:find("_Be_") or n:find("BMai") then return "BÉ MAI" elseif n:find("_Ong_") or n:find("_ngT") then return "ÔNG" elseif n:find("BaChu") or n:find("BCh") then return "BÀ TƯ" end
	return n:match("(DV%d+)") or n:sub(1, 6)
end
local ds, rp = {}, RaycastParams.new()
rp.FilterType = Enum.RaycastFilterType.Exclude rp.RespectCanCollide = true
local function quet()
	for _, e in ipairs(ds) do if e.k then e.k:Destroy() end end
	ds = {}
	local loai = {KHO}
	for _, m in ipairs(B:GetDescendants()) do
		if m:IsA("Model") and m:FindFirstChild("ThanMesh") and m:FindFirstChild("HumanoidRootPart") and m:FindFirstChild("PhuKien") then
			local bones = {}
			for _, b in ipairs(m.ThanMesh:GetDescendants()) do if b:IsA("Bone") then bones[b.Name] = b end end
			local mau = MAU:FindFirstChild(m:GetAttribute("DangTuoi") or "chuan") or MAU.chuan
			local k = mau:Clone() k.Name = m.Name
			for _, p in ipairs({k.Than, k.Cang}) do for _, g in ipairs(p:GetChildren()) do if g:IsA("SurfaceGui") then g.Chu.Text = tenVai(m.Name) end end end
			k.Parent = KHO
			table.insert(ds, {m = m, b = bones, k = k, mau = mau})
			table.insert(loai, m)
		end
	end
	rp.FilterDescendantsInstances = loai
end
local function anThat(e, on)
	local v = on and 1 or 0
	e.m.ThanMesh.LocalTransparencyModifier = v
	for _, c in ipairs(e.m.PhuKien:GetChildren()) do
		if c:IsA("Accessory") then
			local h = c:FindFirstChild("Handle")
			if h and h:GetAttribute("GanXuong") ~= "head" then h.LocalTransparencyModifier = v end
		end
	end
end
local function an(k) for _, p in ipairs(k:GetChildren()) do p.Transparency = 1 for _, g in ipairs(p:GetChildren()) do if g:IsA("SurfaceGui") then g.Enabled = false end end end end
local bat = false
RunS:BindToRenderStep("KhoiMau", Enum.RenderPriority.Last.Value, function()
	local on = workspace:GetAttribute("KhoiXam") == true
	if on ~= bat then
		bat = on
		if on then quet() for _, e in ipairs(ds) do anThat(e, true) end
		else for _, e in ipairs(ds) do anThat(e, false) e.k:Destroy() end ds = {} end
	end
	if not on then return end
	for _, e in ipairs(ds) do
		local m, k, b = e.m, e.k, e.b
		local hien = m:IsDescendantOf(workspace) and m.ThanMesh.Transparency < 0.95 and b.head
		if not hien then an(k) continue end
		local hrp = m.HumanoidRootPart
		local yaw = CFrame.Angles(0, select(2, hrp.CFrame:ToEulerAnglesYXZ()), 0)
		local hb = b.head.TransformedWorldCFrame
		local r = workspace:Raycast(hrp.Position + Vector3.new(0, 1, 0), Vector3.new(0, -8, 0), rp)
		local san = r and r.Position.Y or (hrp.Position.Y - 3)
		local co = hb.Position.Y
		local rong, sau = e.mau:GetAttribute("Rong"), e.mau:GetAttribute("Sau")
		local goc = Vector3.new(hrp.Position.X, 0, hrp.Position.Z)
		-- ngồi: có attr Ngoi, hoặc hông thấp hơn 0,36 chiều cao mẫu (đứng ~0,45). Không dùng khoảng gối–thân: trẻ em chân ngắn bị nhận nhầm.
		local ngoi = m:GetAttribute("Ngoi") or (b.low_body and (b.low_body.TransformedWorldCFrame.Position.Y - san) < 0.36 * e.mau:GetAttribute("Cao"))
		k.Dau.Transparency = 0 k.Dau.CFrame = hb * DAU_OFF
		k.Than.Transparency = 0 for _, g in ipairs(k.Than:GetChildren()) do if g:IsA("SurfaceGui") then g.Enabled = not ngoi end end
		for _, g in ipairs(k.Cang:GetChildren()) do if g:IsA("SurfaceGui") then g.Enabled = ngoi and true or false end end
		if ngoi then
			local hong = (b.low_body and b.low_body.TransformedWorldCFrame.Position.Y or (san + 1.5)) - 0.25
			local goi = b.low_leg_right and b.low_leg_right.TransformedWorldCFrame.Position or hrp.Position
			local tien = math.max(0.8, -yaw:PointToObjectSpace(goi - hrp.Position).Z + 0.25) -- đùi dài tới gối (trước = -Z)
			k.Than.Size = Vector3.new(rong, math.max(co - hong, 0.6), sau)
			k.Than.CFrame = CFrame.new(goc.X, (hong + co) / 2, goc.Z) * yaw
			k.Dui.Transparency = 0 k.Dui.Size = Vector3.new(rong * 0.9, 0.55, tien)
			k.Dui.CFrame = CFrame.new(goc.X, hong + 0.27, goc.Z) * yaw * CFrame.new(0, 0, -tien / 2 + sau / 2)
			local hc = math.max(hong - san, 0.3)
			k.Cang.Transparency = 0 k.Cang.Size = Vector3.new(rong * 0.9, hc, 0.5)
			k.Cang.CFrame = CFrame.new(goc.X, san + hc / 2, goc.Z) * yaw * CFrame.new(0, 0, -tien + sau / 2 + 0.25)
		else
			k.Than.Size = Vector3.new(rong, math.max(co - san, 0.6), sau)
			k.Than.CFrame = CFrame.new(goc.X, (san + co) / 2, goc.Z) * yaw
			k.Dui.Transparency = 1 k.Cang.Transparency = 1
		end
		-- thẻ ngực ra trước mặt khối (Dien gắn lại mỗi frame theo low_body)
		local the = m.PhuKien:FindFirstChild("TheNguc")
		if the and the:IsA("BasePart") then
			local cz = k.Than.CFrame:PointToObjectSpace(the.Position).Z
			local d = cz - (-sau / 2 - 0.06)
			if d > 0 then the.CFrame = the.CFrame + k.Than.CFrame.LookVector * d end
		end
		-- v2 23/11: tên đặt trong dải NGAY DƯỚI thẻ ngực (không bị thẻ/đầu che), cao 0,6 stud
		if not ngoi then
			local h = k.Than.Size.Y
			local tren = h / 2 - 0.9 -- mặc định: dưới cổ 0,9 stud
			if the and the:IsA("BasePart") then tren = k.Than.CFrame:PointToObjectSpace(the.Position).Y - the.Size.Y / 2 - 0.08 end
			local cao = 0.6
			local y0 = math.clamp((h / 2 - tren) / h, 0, 1 - cao / h - 0.02)
			for _, g in ipairs(k.Than:GetChildren()) do if g:IsA("SurfaceGui") then g.Chu.Position = UDim2.fromScale(0.02, y0) g.Chu.Size = UDim2.fromScale(0.96, cao / h) end end
		end
	end
end)
]==]
local sps = game.StarterPlayer.StarterPlayerScripts
for _, n in ipairs({"KhoiXam", "KhoiMau"}) do local o = sps:FindFirstChild(n) if o then o:Destroy() end end
local ls = Instance.new("LocalScript") ls.Name = "KhoiMau" ls.Source = src ls.Parent = sps
workspace:SetAttribute("KhoiXam", true)
local n = 0 for _ in pairs(MAU) do n += 1 end
return "MauKhoiXam: " .. n .. " mau; KhoiMau cai xong (KhoiXam cu da go)"
