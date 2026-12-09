-- Đóng gói Inventory A/B trong BỘ NHỚ (không gắn vào place). Cần goi_inventory.py đang chạy.
local H, SS = game:GetService("HttpService"), game:GetService("SerializationService")
local U = "http://127.0.0.1:8878/"
local function thu(ten, cha) local f = Instance.new("Folder") f.Name = ten f.Parent = cha return f end
local DANG = {"tre_em", "hoc_sinh", "chuan", "nguoi_gia"}
local MAU = {tre_em = "DV01_Be_Cau1_Hook", hoc_sinh = "DV14_DamDong_Ngap7", chuan = "DV06_NguoiBan", nguoi_gia = "DV02_Ong_Cau4_BanAn"}
local MAT = {"TuanFaceEmoticon", "mat_cam", "mat_clip_1", "mat_clip_2", "mat_clip_3", "mat_rect_1", "mat_rect_2", "mat_rect_3"}
local KIEM = H:GetAsync(U .. "kiem_loi.luau", true)
local ra = {}
for _, loai in {"A", "B"} do
	local ten = loai == "A" and "KIT_LOI_A_THAN_TRON" or "KIT_LOI_B_NHAN_VAT_MAU"
	local goc = Instance.new("Model") goc.Name = ten
	local K = thu("KIT_LOI", goc)
	local T, M = thu("Than", K), thu("Mat", K)
	for i, d in DANG do
		local m
		if loai == "A" then
			m = SS:DeserializeInstancesAsync(buffer.fromstring(H:GetAsync(U .. "than/" .. d .. ".rbxm", true)))[1]
			local da, bo = m.Head.Color, 0
			for _, x in m:GetDescendants() do
				if (x:IsA("Decal") or x:IsA("Clothing")) and not x.Parent.Name:match("^Dai") then bo += 1 x:Destroy() end
			end
			for _, p in m:GetChildren() do if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" and not p.Name:match("^Dai") then p.Color = da end end
			table.insert(ra, "A " .. d .. " bo_ao=" .. bo)
		else
			m = game.ReplicatedStorage.R6_Chuan[MAU[d]]:Clone()
			for _, n in {"TheNguc", "NhumGao_Ong"} do local x = m:FindFirstChild(n, true) if x then x:Destroy() end end -- đạo cụ riêng của tập cũ
			local pk = {} for _, x in m.PhuKien:GetChildren() do table.insert(pk, x.Name) end
			table.insert(ra, "B " .. d .. " " .. MAU[d] .. " [" .. table.concat(pk, ","):sub(1, 260) .. "]")
			m:SetAttribute("mau_goc", MAU[d])
		end
		m.Name = d m.Parent = T
		m:PivotTo(CFrame.new((i - 2.5) * 7, 10, 0))
	end
	for _, n in MAT do
		local s = Instance.new("ModuleScript") s.Name = n s.Source = H:GetAsync(U .. "mat/" .. n .. ".luau", true) s.Parent = M
	end
	local f, e = loadstring((KIEM:gsub("local K = [^\n]+", "local K = ...", 1)))
	if f then H:PostAsync(U .. "kiem_" .. loai .. ".json", f(K)) else table.insert(ra, tostring(e)) end
	local b = SS:SerializeInstancesAsync({goc})
	H:PostAsync(U .. ten .. ".rbxm", buffer.tostring(b), Enum.HttpContentType.ApplicationJson)
	local lai = SS:DeserializeInstancesAsync(b)[1]
	table.insert(ra, ten .. " byte=" .. buffer.len(b) .. " con=" .. #goc:GetDescendants() .. " doc_lai=" .. #lai:GetDescendants())
	goc:Destroy() lai:Destroy()
end
return table.concat(ra, "\n")
