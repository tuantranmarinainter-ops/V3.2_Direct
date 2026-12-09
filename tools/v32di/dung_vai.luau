--[[ V3.2_Di T9 · dung_vai.luau — hàn phụ kiện vai theo vị trí TƯƠNG ĐỐI của mô hình gốc.
Lỗi T8 (Rửa xe): DI_VAI hàn phụ kiện (WeldConstraint) theo vị trí lúc đầu đang nghiêng -> 11 dải mặt (PhuKien.Mat.Dai01..11)
lún vào đầu 0,15 stud, tóc lùi 0,2 stud -> đầu che mắt, chấm mù "mặt trống" (t3 = 5,0/10).
  local V = _G.DF_NAP("tools/v32di/dung_vai.luau")
  local r = V.han_lai(model_moi, model_goc)   -- mọi WeldConstraint trong model_moi: đặt Part1 = Part0 * (quan hệ Part0->Part1 ở model_goc)
  r = { so = số mối hàn đặt lại, lech_max = lệch lớn nhất trước khi đặt (stud), thieu = {"Part1 không tìm thấy ở gốc", ...} }
  V.kiem(model_moi, model_goc) -> lệch lớn nhất (stud) giữa hai mô hình theo từng cặp hàn (0 = khớp; ngưỡng đạt 0,01)
Cặp ở gốc tìm theo đường tên tương đối trong mô hình (vd "PhuKien.Mat.Dai01"); model_goc phải có cùng cây tên.
]]
local V = {}

local function duong(m, part)
	return part:GetFullName():sub(#m:GetFullName() + 2)
end

local function tim(goc, path)
	local x = goc
	for s in path:gmatch("[^%.]+") do
		x = x and x:FindFirstChild(s)
	end
	return x
end

local function cap(m, goc)
	local ra = {}
	for _, w in m:GetDescendants() do
		if w:IsA("WeldConstraint") and w.Part0 and w.Part1 then
			local g0, g1 = tim(goc, duong(m, w.Part0)), tim(goc, duong(m, w.Part1))
			table.insert(ra, { w = w, g0 = g0, g1 = g1 })
		end
	end
	return ra
end

function V.han_lai(m, goc)
	local so, lech, thieu = 0, 0, {}
	for _, c in cap(m, goc) do
		local w = c.w
		if c.g0 and c.g1 then
			local rel = c.g0.CFrame:ToObjectSpace(c.g1.CFrame)
			local cu = w.Part0.CFrame:ToObjectSpace(w.Part1.CFrame)
			lech = math.max(lech, (cu.Position - rel.Position).Magnitude)
			w.Enabled = false
			w.Part1.CFrame = w.Part0.CFrame * rel
			w.Enabled = true
			so += 1
		else
			table.insert(thieu, duong(m, w.Part1))
		end
	end
	return { so = so, lech_max = lech, thieu = thieu }
end

function V.kiem(m, goc)
	local lech = 0
	for _, c in cap(m, goc) do
		if c.g0 and c.g1 then
			local rel = c.g0.CFrame:ToObjectSpace(c.g1.CFrame)
			local cu = c.w.Part0.CFrame:ToObjectSpace(c.w.Part1.CFrame)
			lech = math.max(lech, (cu.Position - rel.Position).Magnitude)
		end
	end
	return lech
end

return V
