--[[ V3.2_Di T5 · thu_gai.luau — mẫu gài lỗi cho máy đo (Q7 rút gọn: A1-A4, F1).
  local G = _G.DF_NAP("tools/v32di/thu_gai.luau")
  local kq = G.chay()   -- { dat = boolean, loi = {string}, chi_tiet = {string} }
Mỗi mã A1-A4, F1 có >= 1 mẫu GÀI (máy phải báo đúng mã) và >= 1 mẫu SẠCH (máy không được báo mã đó).
Thêm mẫu ghep_lua_mixamo: standing_idle -> clip mixamo42 đầu tiên của thu/kho_thu.luau; A3 không được báo.
Chạy khi mã máy đo đổi. Dựng 1 vai R6 (kho_kit/loi/than/chuan.rbxm) + sàn dưới workspace.DI_thu ở x = -9000, dọn khi xong.
Lighting đổi tạm cho mẫu F1 rồi trả lại như cũ (kể cả khi lỗi). Không ghi file (ghi = false) trừ một mẫu thử POST /ghi bọc pcall.
]]
local G = {}
local H = game:GetService("HttpService")
local LT = game:GetService("Lighting")
local V = Vector3.new

local PHIEU = { y_do = "", cam_xuc = "", hanh_dong = "", vat_chung = "", phia_truc = "", co_canh = "", anh_sang = "", noi_sau = "" }
local TEN_LT = { "Brightness", "Ambient", "OutdoorAmbient", "ClockTime", "ExposureCompensation" }

function G.chay(o)
	o = o or {}
	local loi, chi_tiet = {}, {}
	local function ghi(m) table.insert(loi, m) end
	local luu = {}
	for _, k in TEN_LT do luu[k] = LT[k] end
	local goc

	local function tra_lt() for k, v in luu do LT[k] = v end end
	local function lt(c) for k, v in c do LT[k] = v end end

	local ok_all, e_all = pcall(function()
		local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
		local A = _G.DF_NAP("tools/v32di/do_anim.luau")
		local S = _G.DF_NAP("tools/v32di/do_sang.luau")
		local D = E.DV.DT.D

		-- ===== dựng vùng thử =====
		local cu = workspace:FindFirstChild("DI_thu")
		if cu then cu:Destroy() end
		goc = Instance.new("Model")
		goc.Name = "DI_thu"
		goc.Parent = workspace
		local san = Instance.new("Part")
		san.Name = "san"
		san.Anchored = true
		san.Size = V(80, 1, 80)
		san.CFrame = CFrame.new(-9000, -.5, 0)
		san.Parent = goc
		local bo = H:GetAsync(_G.DF_GOC .. "kho_kit/loi/than/chuan.rbxm", true)
		local ds = game:GetService("SerializationService"):DeserializeInstancesAsync(buffer.fromstring(bo))
		local ga = ds[1]
		if not ga:IsA("Model") then ga = ga:FindFirstChildWhichIsA("Model", true) end
		ga.Name = "ga"
		ga.Parent = goc

		-- ===== động tác giả (đăng ký thẳng vào DT.D của E) =====
		D.__gai_a3 = { dur = 2, f = function(t, B) local r = table.clone(B) r.shL = (t >= .975) and 3.0 or 0 return r end } -- nhảy 172 độ giữa hai mẫu
		D.__gai_a4 = { dur = 2, f = function(t, B) local r = table.clone(B) r.kneeL = -.8 r.elR = -.6 return r end } -- gối, khuỷu gập ngược

		local function dich_phai(y) return function(orig) return function(t) orig(t) ga:PivotTo(ga:GetPivot() + V(6 * t, 0, 0)) end end end

		local function den_dau() -- đèn điểm gần đầu
			local p = Instance.new("Part")
			p.Name = "den"
			p.Anchored = true
			p.CanCollide = false
			p.Transparency = 1
			p.Size = V(1, 1, 1)
			p.CFrame = CFrame.new(-9000, 6, 3)
			p.Parent = goc
			local l = Instance.new("PointLight")
			l.Brightness = 3
			l.Range = 30
			l.Parent = p
			return function() p:Destroy() end
		end
		local function tran() -- khối chắn sáng trên đầu
			local p = Instance.new("Part")
			p.Name = "tran"
			p.Anchored = true
			p.Size = V(80, 1, 80)
			p.CFrame = CFrame.new(-9000, 15, 0)
			p.Parent = goc
			return function() p:Destroy() end
		end
		local NGAY = { ClockTime = 14, Brightness = 3, Ambient = Color3.fromRGB(70, 70, 70), OutdoorAmbient = Color3.fromRGB(70, 70, 70), ExposureCompensation = 0 }
		local DEM = { ClockTime = 0, Brightness = 0, Ambient = Color3.fromRGB(10, 10, 10), OutdoorAmbient = Color3.fromRGB(10, 10, 10), ExposureCompensation = 0 }

		-- ===== danh sách mẫu =====
		-- { ten, ma, gai, may = "A"|"S", dt, moc, loi, y, boc, lt, don }
		local mau = {
			{ ten = "a1_gai_moc", ma = "A1", gai = true, dt = { { "standing_idle", 0 } }, moc = { 1.0 } },
			{ ten = "a1_gai_loi", ma = "A1", gai = true, dt = { { "standing_idle", 0 } }, loi = true },
			{ ten = "a1_sach_di", ma = "A1", gai = false, dt = { { "walk", 0 } }, moc = { 1.0 }, ghi_that = true },
			{ ten = "a1_sach_khong_loi_moc", ma = "A1", gai = false, dt = { { "standing_idle", 0 } } },
			{ ten = "a2_gai_truot", ma = "A2", gai = true, dt = { { "standing_idle", 0 } }, boc = dich_phai() },
			{ ten = "a2_gai_lo_lung", ma = "A2", gai = true, dt = { { "standing_idle", 0 } }, y = .5 },
			{ ten = "a2_sach_dung", ma = "A2", gai = false, dt = { { "standing_idle", 0 } } },
			{ ten = "a3_gai_nhay_goc", ma = "A3", gai = true, dt = { { "__gai_a3", 0 } } },
			{ ten = "a3_sach_noi_clip", ma = "A3", gai = false, dt = { { "standing_idle", 0 }, { "walk", .8 }, { "chay", 1.4 } } },
			{ ten = "a4_gai_goi_nguoc", ma = "A4", gai = true, dt = { { "__gai_a4", 0 } } },
			{ ten = "a4_sach_di", ma = "A4", gai = false, dt = { { "walk", 0 } } },
			{ ten = "f1_gai_ban_dem", ma = "F1", gai = true, may = "S", dt = { { "standing_idle", 0 } }, lt = DEM },
			{ ten = "f1_gai_chan_sang", ma = "F1", gai = true, may = "S", dt = { { "standing_idle", 0 } }, lt = { ClockTime = 14, Brightness = 3, Ambient = Color3.fromRGB(30, 30, 30), OutdoorAmbient = Color3.fromRGB(30, 30, 30), ExposureCompensation = 0 }, dung = tran },
			{ ten = "f1_sach_ngay", ma = "F1", gai = false, may = "S", dt = { { "standing_idle", 0 } }, lt = NGAY },
			{ ten = "f1_sach_den_dem", ma = "F1", gai = false, may = "S", dt = { { "standing_idle", 0 } }, lt = DEM, dung = den_dau },
		}

		-- mẫu ghép Lua -> Mixamo
		local sao_mixamo
		local ok1 = pcall(_G.DF_GET, "tools/v32di/phat_mixamo.luau")
		local ok2 = pcall(_G.DF_GET, "tools/v32di/thu/kho_thu.luau")
		if not (ok1 and ok2) then
			ghi("ghep_lua_mixamo: chờ T4")
		else
			local ok, e = pcall(function()
				local PM = _G.DF_NAP("tools/v32di/phat_mixamo.luau")
				local kho = _G.DF_NAP("tools/v32di/thu/kho_thu.luau")
				local truoc = {}
				for k in D do truoc[k] = true end
				PM.dang_ky(E.DV.DT, kho)
				local moi = {}
				for k in D do
					if not truoc[k] and string.sub(k, 1, 8) == "mixamo42" then table.insert(moi, k) end
				end
				table.sort(moi)
				if #moi == 0 then error("PM.dang_ky không thêm clip mixamo42 nào vào DT.D") end
				sao_mixamo = moi[1]
				for _, k in moi do
					if k == "mixamo42:standard_walk" then sao_mixamo = k end -- clip cố định (pairs không theo thứ tự)
				end
				table.insert(mau, { ten = "ghep_lua_mixamo", ma = "A3", gai = false, dt = { { "standing_idle", 0 }, { sao_mixamo, 1.0 } }, dai = 3 })
			end)
			if not ok then ghi("ghep_lua_mixamo: " .. tostring(e)) end
		end

		-- ===== chạy từng mẫu =====
		for _, m in mau do
			local ok, e = pcall(function()
				local dai = m.dai or 2
				local tbl = {
					fps = 24, dai_s = dai,
					shot = { { id = "G_" .. m.ten, t0 = 0, t1 = dai, phieu = PHIEU, vai = { ga = { dt = m.dt, moc = m.moc } }, may = {}, loi = m.loi } },
				}
				E.nap(tbl, { vai = { ga = ga }, vi_tri = { ga = V(-9000, m.y or 0, 0) } })
				local goc_dat = E.dat
				if m.boc then E.dat = m.boc(goc_dat) end
				local don = m.dung and m.dung()
				if m.lt then lt(m.lt) end
				local ok2, kq, tt = pcall((m.may == "S" and S or A).do_shot, E, tbl.shot[1], { ghi = m.ghi_that == true, tap = "logs/v32di/thu_tap" })
				E.dat = goc_dat
				if don then don() end
				tra_lt()
				if not ok2 then error(kq, 0) end
				local n = 0
				local mau_tin
				for _, r in kq do
					if r.ma == m.ma then
						n += 1
						mau_tin = mau_tin or r
						if m.gai then
							for _, k in { "ma", "muc", "shot", "giay", "vai", "gia_tri", "nguong" } do
								if r[k] == nil then ghi(m.ten .. ": kết quả thiếu trường " .. k) end
							end
						end
					end
				end
				if m.gai and n == 0 then ghi(m.ten .. ": mẫu gài mà máy KHÔNG báo " .. m.ma) end
				if (not m.gai) and n > 0 then ghi(string.format("%s: mẫu sạch mà máy báo nhầm %s (gia_tri %.3f, ngưỡng %s, giây %.2f)", m.ten, m.ma, mau_tin.gia_tri, tostring(mau_tin.nguong), mau_tin.giay)) end
				local mo = mau_tin and string.format("%s %s gia_tri %.3f / ngưỡng %s", m.ma, mau_tin.loai or "", mau_tin.gia_tri, tostring(mau_tin.nguong)) or "không báo " .. m.ma
				table.insert(chi_tiet, string.format("%s [%s] -> %s", m.ten, m.gai and "gài" or "sạch", mo))
				if m.ghi_that then
					table.insert(chi_tiet, "  /ghi: " .. (tt and (tt.ok and "ghi được" or ("không ghi được (bình thường nếu máy chủ chỉ GET): " .. tostring(tt.loi))) or "?"))
				end
			end)
			if not ok then
				E.dat = E.dat -- (không đổi: nếu boc dở thì nap lần sau đặt lại)
				tra_lt()
				ghi(m.ten .. ": ngoại lệ " .. tostring(e))
			end
		end

		D.__gai_a3, D.__gai_a4 = nil, nil
	end)
	tra_lt()
	if goc then goc:Destroy() end
	if not ok_all then ghi("G.chay ngoại lệ: " .. tostring(e_all)) end
	return { dat = #loi == 0, loi = loi, chi_tiet = chi_tiet }
end

return G
