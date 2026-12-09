-- Khối xám nhân vật cho animatic (quy tắc prompt V3.2 "Animatic khối xám", chốt 23/11). Dán vào execute_luau [Client] khi Play.
-- Cài LocalScript KhoiXam vào PlayerScripts; bật/tắt bằng workspace:SetAttribute("KhoiXam", true/false).
-- Diễn viên ở đây là 1 MeshPart da liền (ThanMesh gồm cả đầu), không tách được đầu. Nên: GIỮ ThanMesh (đầu thật + mặt Mat + phụ kiện đầu),
-- trùm 1 khối xám lên phần dưới cổ. Khối = hộp bao các xương thân/vai/chân (theo hướng HumanoidRootPart) + đệm, từ sàn tới cổ.
-- Cẳng tay/bàn tay không tính vào hộp → khi đưa tay ra (trao máy, trao kèn) tay và đạo cụ mấu chốt lộ ra ngoài khối.
-- Mặt trước hộp trùm trước ngực thân; thẻ ngực bị đẩy ra trước mặt hộp mỗi frame (v2 23/11). Phụ kiện không gắn đầu (ba lô, vai, eo) bị ẩn. Tên vai ghi trước + sau (SurfaceGui).
local src = [[
local RunS = game:GetService("RunService")
local B = workspace:WaitForChild("V31_B3_B")
local XUONG = {"body", "low_body", "left_arm", "right_arm", "right_leg", "left_leg", "low_leg_right", "low_left_leg"}
local PAD, MAU = 0.32, Color3.fromRGB(150, 150, 150)
local function tenVai(n)
	if n:find("_Be_") then return "BÉ MAI" elseif n:find("_Ong_") then return "ÔNG" elseif n:find("BaChu") then return "BÀ TƯ" end
	return n:match("(DV%d+)") or n:sub(1, 6)
end
local ds = {}
local function quet()
	ds = {}
	for _, m in ipairs(B:GetDescendants()) do
		if m:IsA("Model") and m:FindFirstChild("ThanMesh") and m:FindFirstChild("HumanoidRootPart") and m:FindFirstChild("PhuKien") then
			local bones = {}
			for _, b in ipairs(m.ThanMesh:GetDescendants()) do if b:IsA("Bone") then bones[b.Name] = b end end
			table.insert(ds, {m = m, b = bones})
		end
	end
end
local function hop(e)
	local k = e.m:FindFirstChild("KhoiXam")
	if not k then
		k = Instance.new("Part") k.Name = "KhoiXam" k.Anchored = true k.CanCollide = false k.CanQuery = false k.CanTouch = false
		k.Material = Enum.Material.SmoothPlastic k.Color = MAU k.CastShadow = true
		for _, f in ipairs({Enum.NormalId.Front, Enum.NormalId.Back}) do
			local g = Instance.new("SurfaceGui") g.Face = f g.SizingMode = Enum.SurfaceGuiSizingMode.PixelsPerStud g.PixelsPerStud = 60 g.LightInfluence = 0.3 g.Parent = k
			local t = Instance.new("TextLabel") t.Size = UDim2.fromScale(1, 0.26) t.Position = UDim2.fromScale(0, 0.44) t.BackgroundTransparency = 1
			t.Text = tenVai(e.m.Name) t.TextScaled = true t.Font = Enum.Font.GothamBlack t.TextColor3 = Color3.fromRGB(15, 15, 20)
			t.TextStrokeColor3 = Color3.new(1, 1, 1) t.TextStrokeTransparency = 0.4 t.Parent = g
		end
		k.Parent = e.m
	end
	return k
end
local function anPK(e, on)
	for _, c in ipairs(e.m.PhuKien:GetChildren()) do
		if c:IsA("Accessory") then
			local h = c:FindFirstChild("Handle")
			if h and h:GetAttribute("GanXuong") ~= "head" then h.LocalTransparencyModifier = on and 1 or 0 end
		end
	end
end
local bat = false
RunS:BindToRenderStep("KhoiXam", Enum.RenderPriority.Last.Value, function()
	local on = workspace:GetAttribute("KhoiXam") == true
	if on ~= bat then
		bat = on quet()
		for _, e in ipairs(ds) do anPK(e, on) local k = e.m:FindFirstChild("KhoiXam") if k then k.Transparency = on and 0 or 1 end end
	end
	if not on then return end
	for _, e in ipairs(ds) do
		local m = e.m
		if m:IsDescendantOf(workspace) and e.b.head then
			local hrp = m.HumanoidRootPart
			local fr = CFrame.new(hrp.Position) * CFrame.Angles(0, select(2, hrp.CFrame:ToEulerAnglesYXZ()), 0)
			local mn, mx = Vector3.new(1e9, 1e9, 1e9), Vector3.new(-1e9, -1e9, -1e9)
			for _, n in ipairs(XUONG) do
				local b = e.b[n]
				if b then local p = fr:PointToObjectSpace(b.TransformedWorldCFrame.Position) mn = mn:Min(p) mx = mx:Max(p) end
			end
			local co = fr:PointToObjectSpace(e.b.head.TransformedWorldCFrame.Position).Y -- cổ = gốc xương đầu
			local san = mn.Y - 0.9 -- bàn chân ~0,9 stud dưới gối (xương low_leg)
			if m:GetAttribute("Ngoi") or (e.b.low_leg_right and fr:PointToObjectSpace(e.b.low_leg_right.TransformedWorldCFrame.Position).Y > fr:PointToObjectSpace(e.b.body.TransformedWorldCFrame.Position).Y - 0.6) then san = mn.Y - 1.2 end
			local x0, x1, z0, z1 = mn.X - PAD, mx.X + PAD, mn.Z - PAD, mx.Z + PAD
			-- 23/11 v2: khối phải trùm TRƯỚC ngực thân (mesh tĩnh dày ~1,45) thì chữ mới không bị thân lấp
			local tm = m.ThanMesh
			local mz = fr:PointToObjectSpace(tm.Position).Z
			z0 = math.min(z0, mz - tm.Size.Z / 2 - 0.05) z1 = math.max(z1, mz + tm.Size.Z / 2 + 0.05)
			-- thẻ ngực: Dien gắn lại mỗi frame theo xương low_body; ở đây (RenderPriority Last) đẩy thẻ ra trước mặt khối
			local the = m.PhuKien:FindFirstChild("TheNguc")
			if the and the:IsA("BasePart") then
				local cz = fr:PointToObjectSpace(the.Position).Z
				local d = cz - (z0 - 0.06)
				if d > 0 then the.CFrame = the.CFrame + fr.LookVector * d end
			end
			local k = hop(e)
			k.Transparency = 0
			k.Size = Vector3.new(math.max(x1 - x0, 0.6), math.max(co - san, 0.5), math.max(z1 - z0, 0.4))
			k.CFrame = fr * CFrame.new((x0 + x1) / 2, (san + co) / 2, (z0 + z1) / 2)
		end
	end
end)
]]
local ps = game.Players.LocalPlayer.PlayerScripts
local cu = ps:FindFirstChild("KhoiXam") if cu then cu:Destroy() end
local ls = Instance.new("LocalScript") ls.Name = "KhoiXam" ls.Source = src ls.Parent = ps
return "KhoiXam cai xong"
