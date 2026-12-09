--[[ V3.2_Di T10 · chụp mỗi cặp (vai, mã) trong <tập>/di/kiem_mat/ds.json: đặt mặt bằng DV.mat (ép), vẽ t = 0,6 s,
máy cận trước đầu, GET /chup/<vai>-<mã>_0.60 (chup_nhanh lưu vào <tập>/di/kiem_mat/anh), cuối cùng /xong.
  local K = _G.DF_NAP("tools/v32di/kiem_mat.luau"); return K.chup(vai, "tap_bong_bay_di", 8895)
vai = {ten = Model}. Trả "n ảnh, m lỗi đặt mặt: ...". Vai giữ nguyên chỗ; chỉ máy và mặt đổi (trả mặt cũ = nil về sau). ]]
local K = {}
function K.chup(vai, tap, cong)
	local H = game:GetService("HttpService")
	local DV = _G.DF_NAP("tools/v32di/direct/dien.luau")
	local T = DV.tfe()
	local ds = H:JSONDecode(_G.DF_GET(tap .. "/di/kiem_mat/ds.json"))
	local cam = workspace.CurrentCamera
	cam.CameraType = Enum.CameraType.Scriptable
	local n, loi = 0, {}
	for _, c in ds do
		local m = vai[c.vai]
		if not m then table.insert(loi, c.vai .. "-" .. c.ma .. " không có vai") continue end
		-- T10 lần 4: vai vừa dựng lại đứng chồng một chỗ -> máy cận chụp lẫn mặt vai khác. Chỉ để vai đang kiểm trong workspace.
		local cat = {}
		for ten, x in vai do if x ~= m and x.Parent then cat[x] = x.Parent x.Parent = nil end end
		local ok, ly = DV.mat(m, c.ma, nil, true)
		if not ok then table.insert(loi, c.vai .. "-" .. c.ma .. " " .. tostring(ly)) end
		if T and T.ve then pcall(T.ve, m, 0.6) end
		-- T10 lần 3: vai vừa dựng lại thì texture mặt chưa tải -> ô hiện mặt cũ/trơn. Chờ tải hết rồi mới chụp.
		local can = {}
		for _, x in m:GetDescendants() do
			if x:IsA("Decal") or x:IsA("Texture") or x:IsA("ImageLabel") or x:IsA("SurfaceAppearance") then table.insert(can, x) end
		end
		pcall(function() game:GetService("ContentProvider"):PreloadAsync(can) end)
		task.wait(0.4)
		if T and T.ve then pcall(T.ve, m, 0.6) end
		local h = m.Head.CFrame
		cam.FieldOfView = 30
		cam.CFrame = CFrame.lookAt((h * CFrame.new(0, 0.1, -4.2)).Position, h.Position + Vector3.new(0, 0.1, 0))
		task.wait(0.8)
		H:GetAsync(("http://127.0.0.1:%d/chup/%s-%s_0.60"):format(cong or 8895, c.vai, c.ma))
		for x, p in cat do x.Parent = p end
		n += 1
	end
	H:GetAsync(("http://127.0.0.1:%d/xong"):format(cong or 8895))
	return n .. " ảnh, " .. #loi .. " lỗi đặt mặt: " .. table.concat(loi, "; ")
end
return K
