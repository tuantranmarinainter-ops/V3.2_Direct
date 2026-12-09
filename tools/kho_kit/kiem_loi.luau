-- kiem_loi.luau · CHỈ ĐỌC. Dán vào execute_luau (Edit) ở place kho / place mẫu / place GOC.
-- Đọc ReplicatedStorage.KIT_LOI (Than/<dáng>, Mat/<module>), trả JSON; lưu vào <tập>/b5/kiem_loi_place.json rồi chạy
--   python -I -X utf8 tools/kho_kit/loi_kit.py place <tệp json>
local K = game:GetService("ReplicatedStorage"):FindFirstChild("KIT_LOI")
local ra = {place = game.Name, than = {}, module = {}, ma = {}, clip = {}}
local function tron(x) return math.round(x * 10000) / 10000 end
local function so(m)
	local h = m:FindFirstChild("HumanoidRootPart")
	local t = {}
	if not h then return t end
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") then
			local o, s = h.CFrame:PointToObjectSpace(p.Position), p.Size
			table.insert(t, {p.Name, tron(s.X), tron(s.Y), tron(s.Z), tron(o.X), tron(o.Y), tron(o.Z)})
		elseif p:IsA("Motor6D") then
			table.insert(t, {"M_" .. p.Name, tron(p.C0.X), tron(p.C0.Y), tron(p.C0.Z), tron(p.C1.X), tron(p.C1.Y), tron(p.C1.Z)})
		end
	end
	return t
end
local function bam(s)
	local h = 0
	for i = 1, #s do h = (h * 31 + string.byte(s, i)) % 2147483647 end
	return h
end
local than, mat = K and K:FindFirstChild("Than"), K and K:FindFirstChild("Mat")
for _, m in than and than:GetChildren() or {} do ra.than[m.Name] = so(m) end
for _, s in mat and mat:GetChildren() or {} do
	if s:IsA("ModuleScript") then
		local src = s.Source:gsub("\r\n", "\n")
		ra.module[s.Name] = bam(src)
		for dong in src:gmatch("[^\n]+") do
			if s.Name:find("^mat_rect") then
				local tuoi = dong:match("^@(%S+)")
				if tuoi then
					local co, ds = {}, {}
					for ma in dong:gmatch(" (%d%d%d?)%l+:") do if not co[ma] then co[ma] = true table.insert(ds, ma) end end
					ra.ma[tuoi] = ds
				end
			elseif s.Name:find("^mat_clip") then
				local ma = dong:match("^(%d%d%d?) ")
				if ma then table.insert(ra.clip, ma) end
			end
		end
		task.wait()
	end
end
return game:GetService("HttpService"):JSONEncode(ra)
