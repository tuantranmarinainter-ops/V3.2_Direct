--[[ V3.2_Di T4 · phép thử tương đương: phát 3 clip Mixamo V4.2 trong Studio so với góc 6 khối của trang duyệt (lệch tối đa <= tuong_duong_do, 5 độ).
ModuleScript trả về HÀM: function() -> { dat = boolean, loi = {string}, lech = { [clip] = { [khối] = { max, tb, hmax, htb } } } },
và in "THU tuong_duong DAT|HONG <số lỗi>". Controller chạy trong Studio (đã nạp tools/v32di/direct/nap.luau):
  return _G.DF_NAP("tools/v32di/thu/thu_tuong_duong.luau")()
Mẫu: tools/v32di/thu/mau_tuong_duong.json (xoay 6 khối LẤY THẲNG từ khối của trang duyệt, mỗi 0,1 s; KHÔNG sinh bằng phép đổi khoá).
  Mỗi dòng mau = {t, dau(4), chan_t(4), chan_p(4), tay_t(4), tay_p(4), than(4)}, quaternion (x,y,z,w).
  dau/chân/tay = xoay của khối so với thân (trong khung thân); than = xoay thân so với HumanoidRootPart (gồm cả quay quanh Y).
Kho: tools/v32di/thu/kho_thu.luau (3 clip). Phát qua DV.DT.tai + DV.dung như phim_khung.
Báo: max, tb = góc (độ) của phép xoay sai lệch; hmax, htb = lệch hướng trục khối (bỏ xoắn dọc trục) để phân tích.
Dựng R6 từ kho_kit/loi/than/chuan.rbxm dưới workspace.DI_thu (x = -9000), dọn sau khi thử.
]]
local TEN_KHOI = { "dau", "chan_t", "chan_p", "tay_t", "tay_p", "than" }
local PART = { dau = "Head", chan_t = "Left Leg", chan_p = "Right Leg", tay_t = "Left Arm", tay_p = "Right Arm", than = "Torso" }

return function()
	local loi = {}
	local lech = {}
	local function ghi(m) table.insert(loi, m) end
	local function chk(ok, m) if not ok then ghi(m) end end
	local function thu(ten, f)
		local ok, e = pcall(f)
		if not ok then ghi(ten .. ": ngoại lệ " .. tostring(e)) end
	end
	local H = game:GetService("HttpService")
	local V = Vector3.new
	local goc, ga

	local function xoay(ro) -- bỏ vị trí, giữ xoay
		return ro.Rotation
	end
	local function goc_giua(A, B) -- góc (độ) của xoay A^-1 * B
		local _, a = (A:Inverse() * B):ToAxisAngle()
		return math.deg(math.abs(a))
	end
	local function goc_huong(A, B) -- góc (độ) giữa trục (0,-1,0) sau xoay A và B
		local u, v = A * V(0, -1, 0), B * V(0, -1, 0)
		return math.deg(math.acos(math.clamp(u:Dot(v), -1, 1)))
	end

	local mau, nguong, DV, PM, kho
	thu("nap", function()
		mau = H:JSONDecode(_G.DF_GET("tools/v32di/thu/mau_tuong_duong.json"))
		nguong = H:JSONDecode(_G.DF_GET("tools/v32di/nguong.json")).tuong_duong_do.gia_tri
		chk(type(nguong) == "number", "nguong.tuong_duong_do không phải số")
		DV = _G.DF_NAP("tools/v32di/direct/dien.luau")
		PM = _G.DF_NAP("tools/v32di/phat_mixamo.luau")
		kho = _G.DF_NAP("tools/v32di/thu/kho_thu.luau")
		chk(type(PM.dang_ky) == "function", "PM.dang_ky không phải hàm")
		local so = PM.dang_ky(DV.DT, kho)
		local n = 0 for _ in kho do n += 1 end
		chk(so == n and n == 3, ("PM.dang_ky trả %s, kho có %d clip (cần 3)"):format(tostring(so), n))
		for id in kho do chk(DV.DT.D[id] ~= nil, "DT.D chưa có " .. id) end
	end)

	thu("dung_vai", function()
		local cu = workspace:FindFirstChild("DI_thu") if cu then cu:Destroy() end
		goc = Instance.new("Model") goc.Name = "DI_thu" goc.Parent = workspace
		local bo = H:GetAsync(_G.DF_GOC .. "kho_kit/loi/than/chuan.rbxm", true)
		local ds = game:GetService("SerializationService"):DeserializeInstancesAsync(buffer.fromstring(bo))
		ga = ds[1]
		if not ga:IsA("Model") then ga = ga:FindFirstChildWhichIsA("Model", true) end
		ga.Name = "ga"
		ga.Parent = goc
	end)

	thu("phat_so_sanh", function()
		chk(ga ~= nil and DV ~= nil and mau ~= nil, "chưa dựng được vai / nạp mô-đun")
		local hrp = ga:FindFirstChild("HumanoidRootPart", true)
		local T = ga:FindFirstChild("Torso", true)
		chk(hrp ~= nil and T ~= nil, "thiếu HumanoidRootPart/Torso")
		local P = {}
		for k, ten in PART do P[k] = ga:FindFirstChild(ten, true) chk(P[k] ~= nil, "thiếu " .. ten) end
		for id, cl in mau.clip do
			local L = {}
			for _, k in TEN_KHOI do L[k] = { max = 0, tb = 0, hmax = 0, htb = 0, n = 0 } end
			for _, r in cl.mau do
				local t = r[1]
				local S = DV.DT.tai({ { id, 0 } }, t, DV.GOC.dung)
				DV.dung(ga, S, V(-9000, 0, 0), 0)
				local rT = xoay(T.CFrame)
				for i, k in TEN_KHOI do
					local b = 2 + (i - 1) * 4
					local m = CFrame.new(0, 0, 0, r[b], r[b + 1], r[b + 2], r[b + 3])
					local do_ -- xoay đo được trong Studio
					if k == "than" then do_ = xoay(hrp.CFrame):Inverse() * rT
					else do_ = rT:Inverse() * xoay(P[k].CFrame) end
					local a = goc_giua(m, do_)
					local h = goc_huong(m, do_)
					local e = L[k]
					e.max = math.max(e.max, a) e.tb += a
					e.hmax = math.max(e.hmax, h) e.htb += h
					e.n += 1
				end
			end
			lech[id] = {}
			for _, k in TEN_KHOI do
				local e = L[k]
				local n = math.max(e.n, 1)
				lech[id][k] = { max = e.max, tb = e.tb / n, hmax = e.hmax, htb = e.htb / n }
				if e.max > nguong then
					ghi(("%s · %s: lệch tối đa %.2f° > %g° (tb %.2f°, hướng trục max %.2f°)"):format(id, k, e.max, nguong, e.tb / n, e.hmax))
				end
			end
		end
	end)

	if goc then goc:Destroy() end
	local ok = #loi == 0
	print(("THU tuong_duong %s %d"):format(ok and "DAT" or "HONG", #loi))
	for id, cl in lech do
		for _, k in TEN_KHOI do
			local e = cl[k]
			print(("  %s %-7s max %6.2f  tb %6.2f | hướng max %6.2f tb %6.2f"):format(id, k, e.max, e.tb, e.hmax, e.htb))
		end
	end
	for _, m in loi do print("  - " .. m) end
	return { dat = ok, loi = loi, lech = lech }
end
