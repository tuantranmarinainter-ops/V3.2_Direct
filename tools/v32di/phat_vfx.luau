--[[ V3.2_Di T24.5 · phat_vfx.luau — phát hạt thật theo shot.vfx (kho hiệu ứng V4.2 đã tách ra logs/v32di/kho_vfx_luau/*.luau).
  local P = _G.DF_NAP("tools/v32di/phat_vfx.luau")
  P.lich(shot_tbl) -> { {ma="p3.bui_chan", vai="Tuan", tu=12.4, den=14.0, shot="s03"}, ... }   gom từ mọi shot.vfx
  local R = P.mo(E, lich) -> { ok=bool, so_phat=n, so_hat=n, loi={...}, chay=function(t, nhip), don=function() }
  E = phim_khung đã E.nap (E.cfg.vai[ten] = Model, E.tap = "<tập>"). Vai ưu tiên lấy ở E.cfg.vai, không có thì workspace.DI_<tap>[vai].
  R.chay(t, nhip): gọi mỗi Heartbeat (t = giây phim tuyệt đối; nhip = giây phim / giây thật, mặc định 1).  R.don(): xoá hết hạt.
Cách nạp module (không dùng cây Instance, không cần ModuleScript trong Studio): mọi module kho đã tách thành file .luau, nạp bằng
  _G.DF_NAP("logs/v32di/kho_vfx_luau/<tên>.luau"). Máy phát hạt không `require` module khác nên DF_NAP chạy được:
    p3 -> dieu_phoi.luau (= p3_may, M.mo{kho, tex, lich, vat, cha});  p1 -> p1_may.luau (MH.nap/MH.dat).
  Dữ liệu kho (p<n>_kho_1..k) là chuỗi JSON cắt khúc, ghép lại rồi HttpService:JSONDecode; texture p3 ở p3_tex_1.
T27.1 nối thêm p2 (KhoVfx, ParticleEmitter), h1 (bảng công thức, BillboardGui/SurfaceGui + màn hình), h2 (KhoVFX 2D), h3 (KhoVfx flipbook): đủ 6 bộ = 774 mã.
  Neo từng mã lấy từ mucluc_1..3 (cột neo); module của p2/h2/h3 được vá nhẹ lúc nạp (DF_GET + sửa chuỗi nguồn, không sửa file kho): đổ mọi instance vào DI_<tập>/VFX_<bộ>.
  Ngoại lệ có chủ ý: h1 'mau' cần ColorCorrection+Blur nằm trong Lighting (tên _VFX_h1_*), R.don xoá. h1 'may'/'vat' mượn camera/vật rồi trả ở khung kế (S.an).
  Ảnh atlas/texture của h1, h2, h3 chưa tải lên Roblox (chưa có assetid): `_G.DF_TEX = { h1 = {6 id}, h2A=, h2B=, h3 = bảng/chuỗi }` nếu có; không có thì ảnh rỗng, cấu trúc vẫn đúng.
Mỗi mục lỗi chỉ ghi vào `loi` ({shot, ma, mo_ta}); một bộ hỏng không làm hỏng bộ khác.
Khác brief: dieu_phoi.mo xoá thư mục _KHOHAT_TAM cũ trong `cha` mỗi lần gọi, nên gom mọi mục p3 vào MỘT lần gọi (không gọi từng mục).
Neo (T24.7): tính tại d.tu (E.dat(d.tu) trước khi lấy CFrame; người gọi phải E.dat(giờ cũ) lại sau M.mo). Vai vắng mặt lúc d.tu -> ghi loi, bỏ mục.
  p3: vat tính lại mỗi lần theo pose hiện tại (R.chay gán giờ; người gọi E.dat(t) rồi R.chay(t)); vai vắng giữa chừng thì tạm dừng phát.
  p1: neo Attachment gắn BasePart của vai (bám vai); neo chan/khung không có part thì CFrame tĩnh tại d.tu. Chưa kiểm trong Studio.
]]
local M = {}
local DIR = "logs/v32di/kho_vfx_luau/"
local HTTP = game:GetService("HttpService")
local KHO_SO_KHUC = { p1 = 5, p3 = 4, p2 = 3, mucluc = 3 }
local BO_PHAT = { p1 = true, p2 = true, p3 = true, h1 = true, h2 = true, h3 = true } -- khớp BO_PHAT trong kiem_k1.py -- số khúc kho_<n> của từng bộ (đối chiếu file đã tách)

-- gom {ma, vai, tu, den, shot} từ mọi shot; nhận khuôn {shot = {...}} hoặc danh sách shot trần
function M.lich(shot_tbl)
	local ds = (shot_tbl and shot_tbl.shot) or shot_tbl or {}
	local ra = {}
	for i, s in ipairs(ds) do
		for _, v in ipairs(s.vfx or {}) do
			table.insert(ra, { ma = v.ma, vai = v.vai, tu = v.tu, den = v.den, shot = s.id or ("#" .. i), co = v.co, manh = v.manh, mau = v.mau, dich = v.dich, chu = v.chu, seed = v.seed, san = v.san, qua_cat = v.qua_cat })
		end
	end
	return ra
end

local function nap_json(ten_chung, so_khuc)
	local mien = {}
	for k = 1, so_khuc do table.insert(mien, _G.DF_NAP(DIR .. ten_chung .. "_" .. k .. ".luau")) end
	return HTTP:JSONDecode(table.concat(mien))
end

local function tim_vai(E, ten)
	if not ten then return nil end
	local m = E and E.cfg and E.cfg.vai and E.cfg.vai[ten]
	if m then return m end
	local f = E and E.tap and workspace:FindFirstChild("DI_" .. tostring(E.tap))
	return f and f:FindFirstChild(ten)
end

local function phan(m, ...)
	for _, n in { ... } do
		local p = m:FindFirstChild(n, true)
		if p and p:IsA("BasePart") then return p end
	end
	return nil
end

-- CFrame neo theo tên "gan" của kho (vat, dau, chan, tay, khung...) trên mô hình vai. Trả cf, part (part = BasePart neo bám, nil nếu không có)
local function tren(p, lech)
	if not p then return nil, nil end
	return p.CFrame * lech, p
end
local function neo_cf(m, gan)
	if gan == "khung" or gan == "man" or gan == "may" then
		local c = workspace.CurrentCamera
		return c and c.CFrame * CFrame.new(0, 0, -8) or nil, nil
	end
	if not m then return nil, nil end
	local dau = phan(m, "Head")
	local than = phan(m, "UpperTorso", "Torso", "HumanoidRootPart")
	if gan == "dau" or gan == "mat" then return tren(dau, CFrame.new(0, 0, -0.3)) end
	if gan == "tren_dau" then return tren(dau, CFrame.new(0, 1.2, 0)) end
	if gan == "dinh_dau" then return tren(dau, CFrame.new(0, 2.0, 0)) end
	if gan == "mieng" then return tren(dau, CFrame.new(0, -0.25, -0.6)) end
	if gan == "tay" then return tren(phan(m, "RightHand", "Right Arm", "RightLowerArm"), CFrame.new(0, -0.8, 0)) end
	if gan == "chan" or gan == "san" then
		local cf, sz = m:GetBoundingBox()
		return CFrame.new(cf.Position.X, cf.Position.Y - sz.Y / 2, cf.Position.Z), than
	end
	if gan == "than" then return tren(than, CFrame.new()) end
	if gan == "nguoi" then if than then return than.CFrame, than end return m:GetPivot(), nil end
	return m:GetPivot(), than -- vat, canh, banh_xe, A>B và phần còn lại: tâm mô hình
end

-- vai vắng mặt tại giờ t (phim_khung cất vai vắng ở y-500): dựa E.shot_tai(t).vai
local function vang_mat(E, ten, t)
	if not (E and E.shot_tai and ten and type(t) == "number") then return false end
	local ok, sh = pcall(E.shot_tai, t)
	return ok and sh ~= nil and not (sh.vai and sh.vai[ten])
end

-- đặt cảnh về giờ t (E.dat thuần theo t) để lấy neo ĐÚNG lúc hạt bắt đầu; người gọi phải E.dat(giờ cũ) lại sau M.mo
local function dat_gio(E, t)
	if E and type(E.dat) == "function" and type(t) == "number" then pcall(E.dat, t) end
end

local function kho_ma(ds, ma) -- p3: hieu_ung là danh sách {ma=...}; p1: bảng khoá theo ma
	if ds[ma] then return ds[ma] end
	for _, h in ipairs(ds) do if h.ma == ma then return h end end
	return nil
end

function M.mo(E, lich)
	local R = { ok = true, so_phat = 0, so_hat = 0, loi = {}, _D = {}, _att = {}, _cha_all = {} }
	local function loi(d, mo_ta)
		R.ok = false
		table.insert(R.loi, { shot = d and d.shot, ma = d and d.ma, mo_ta = mo_ta })
	end
	-- chia theo bộ
	local nhom = {}
	for _, d in ipairs(lich or {}) do
		local bo, ma = tostring(d.ma or ""):match("^([^.]+)%.(.+)$")
		if not bo then
			loi(d, "mã vfx phải dạng <bộ>.<mã>, gặp '" .. tostring(d.ma) .. "'")
		elseif not BO_PHAT[bo] then
			loi(d, "bộ '" .. bo .. "' chưa nối vào máy phát (chỉ p1, p2, p3, h1, h2, h3)")
		else
			nhom[bo] = nhom[bo] or {}
			table.insert(nhom[bo], { d = d, ma = ma })
		end
	end
	local DI_CF = E and E.tap and workspace:FindFirstChild("DI_" .. tostring(E.tap))
	if not DI_CF and next(nhom) then -- không đổ hạt ra workspace gốc khi chưa dựng bối cảnh K2
		loi(nil, "không có workspace.DI_" .. tostring(E and E.tap) .. " (chưa dựng bối cảnh K2): không phát hạt")
		nhom = {}
	end
	-- neo tính tại d.tu (không phải lúc gọi M.mo): E.dat(d.tu) rồi mới lấy CFrame; vai vắng mặt lúc d.tu thì ghi loi, bỏ mục
	local function dong_chung(it, gan_mac_dinh)
		local d = it.d
		local khung = gan_mac_dinh == "khung" or gan_mac_dinh == "man" or gan_mac_dinh == "may"
		local m = tim_vai(E, d.vai)
		if not m and not khung then loi(d, "không thấy vai '" .. tostring(d.vai) .. "' trong DI_" .. tostring(E and E.tap)) return nil end
		if not khung and vang_mat(E, d.vai, d.tu) then loi(d, "vai '" .. tostring(d.vai) .. "' vắng mặt lúc " .. tostring(d.tu) .. " s (shot không có vai này): bỏ mục") return nil end
		dat_gio(E, d.tu)
		local cf, part = neo_cf(m, gan_mac_dinh)
		if not cf then loi(d, "không dựng được điểm neo '" .. tostring(gan_mac_dinh) .. "' trên vai " .. tostring(d.vai)) return nil end
		local dai = (type(d.tu) == "number" and type(d.den) == "number" and d.den > d.tu) and (d.den - d.tu) or nil
		return m, cf, dai, part
	end

	-- ===== p3: dieu_phoi.mo, MỘT lần gọi cho cả bộ =====
	if nhom.p3 then
		local ok, e = pcall(function()
			local DP = _G.DF_NAP(DIR .. "dieu_phoi.luau")
			local kho = nap_json("p3_kho", KHO_SO_KHUC.p3)
			local tex = HTTP:JSONDecode(_G.DF_NAP(DIR .. "p3_tex_1.luau"))
			local dong, neo_p3 = {}, {}
			for _, it in ipairs(nhom.p3) do
				local h = kho_ma(kho.hieu_ung, it.ma)
				if not h then loi(it.d, "mã '" .. it.ma .. "' không có trong kho p3")
				else
					local m, cf, dai = dong_chung(it, h.gan_mac_dinh)
					if cf then
						local k = #dong + 1
						dong[k] = { luc = it.d.tu or 0, ma = it.ma, gan = "#" .. k, dai = dai, co = it.d.co or 1, manh = it.d.manh or 1, mau = it.d.mau }
						neo_p3["#" .. k] = { m = m, gan = h.gan_mac_dinh, vai = it.d.vai, cf0 = cf }
					end
				end
			end
			if #dong == 0 then return end
			local cha = Instance.new("Folder")
			cha.Name = "VFX_p3" cha.Archivable = false cha.Parent = DI_CF
			local D = DP.mo({ kho = kho, tex = tex, lich = dong, cha = cha, vat = function(ten, d)
				local n = neo_p3[d.gan]
				if not n then return nil end
				if R._gio == nil then return n.cf0 end -- lúc M.mo: neo đã tính tại d.tu
				if n.gan ~= "khung" and vang_mat(E, n.vai, R._gio) then return nil end -- vai vắng: dừng phát, hiện lại thì phát tiếp
				return (neo_cf(n.m, n.gan)) -- đang chạy: tính lại mỗi lần theo pose hiện tại của vai
			end })
			R._D.p3, R._cha_p3 = D, cha
			R.so_phat += #dong
			R.so_hat += #D.ds
			for _, c in ipairs(D.canh or {}) do table.insert(R.loi, { ma = "p3", mo_ta = "cảnh báo máy phát: " .. tostring(c) }) end
		end)
		if not ok then loi(nil, "bộ p3: " .. tostring(e)) end
	end

	-- ===== p1: MH.nap một lần cho cả bộ (CFrame tĩnh) =====
	if nhom.p1 then
		local ok, e = pcall(function()
			local MH = _G.DF_NAP(DIR .. "p1_may.luau")
			local kho = nap_json("p1_kho", KHO_SO_KHUC.p1)
			local dong = {}
			for _, it in ipairs(nhom.p1) do
				local h = kho_ma(kho.hieu_ung, it.ma)
				if not h then loi(it.d, "mã '" .. it.ma .. "' không có trong kho p1")
				else
					local m, cf, dai, part = dong_chung(it, h.gan)
					if cf then
						local gan = cf
						if part then -- Attachment gắn BasePart của vai: WorldCFrame bám theo vai khi chạy
							local a = Instance.new("Attachment")
							a.Name = "_NeoVFX" a.Archivable = false a.CFrame = part.CFrame:ToObjectSpace(cf) a.Parent = part
							table.insert(R._att, a)
							gan = a
						end
						table.insert(dong, { ma = it.ma, tai = it.d.tu or 0, gan = gan, dai = dai, co = it.d.co or 1, mau = it.d.mau, manh = it.d.manh or 1 })
					end
				end
			end
			if #dong == 0 then return end
			MH.nap(kho, dong, 1)
			local g1 = workspace:FindFirstChild("_KhoVFX") -- p1_may đổ thư mục này ra workspace gốc: dời vào DI_<tập> (R.don vẫn xoá được vì MH.don giữ tham chiếu)
			if g1 and g1.Parent == workspace then g1.Name = "VFX_p1" g1.Parent = DI_CF end
			R._D.p1 = MH
			R.so_phat += #dong
			for _, D in ipairs(MH.ds()) do R.so_hat += #D.lop end
		end)
		if not ok then loi(nil, "bộ p1: " .. tostring(e)) end
	end

	-- ===== bộ mới T27.1: p2, h1, h2, h3 =====
	local MUC = nil -- mucluc: id -> mục (neo, dai)
	local function muc_luc()
		if not MUC then
			MUC = {}
			for _, x in ipairs(nap_json("mucluc", KHO_SO_KHUC.mucluc).ds) do MUC[x.id] = x end
		end
		return MUC
	end
	local TEX = _G.DF_TEX or {}
	-- nạp module có vá nguồn (DF_GET + sửa chuỗi), trả (kết quả require, ModuleScript)
	local function nap_va(file, ten, va, cha_mod)
		local src = _G.DF_GET(DIR .. file)
		if va then src = va(src) end
		local m = Instance.new("ModuleScript")
		m.Archivable = false m.Name = ten m.Source = src m.Parent = cha_mod
		return require(m), m
	end
	local function thu_muc(ten) -- Folder VFX_<bộ> trong DI_<tập>
		local f = Instance.new("Folder")
		f.Name = ten f.Archivable = false f.Parent = DI_CF
		table.insert(R._cha_all, f) -- R.don huỷ cả khi bộ lỗi giữa chừng (không rò thư mục)
		return f
	end
	-- dựng hàng neo sống cho một mục: {d, m, gan, vai, cf0, t0, t1, ...}; neo cũng của vai đích (dich) nếu có
	local function hang(it, gan_ma, bo)
		local mu = muc_luc()[bo .. "." .. it.ma]
		local gan = (mu and mu.neo) or gan_ma or "vat"
		local m, cf = dong_chung(it, gan)
		if not cf then return nil end
		local d = it.d
		local t0 = d.tu or 0
		local t1 = d.den or (t0 + ((mu and mu.dai) or 2))
		local n = { d = d, ma = it.ma, m = m, gan = gan, vai = d.vai, cf0 = cf, t0 = t0, t1 = t1, dai = t1 - t0, cf = cf }
		if d.dich then
			local md = tim_vai(E, d.dich)
			if md then n.md = md n.cf_d0 = md:GetPivot() end
		end
		return n
	end
	local function vivo(n, t) -- CFrame neo hiện tại (vai vắng thì giữ lần cuối)
		if n.gan ~= "khung" and n.gan ~= "man" and n.gan ~= "may" and vang_mat(E, n.vai, t) then return n.cf end
		local cf = neo_cf(n.m, n.gan)
		if cf then n.cf = cf end
		return n.cf
	end
	local function vivo_dich(n)
		if n.md and n.md.Parent then return n.md:GetPivot() end
		return n.cf_d0 or (n.cf * CFrame.new(3, 0, 0))
	end

	-- ===== p2: KhoVfx(kho, tim): ParticleEmitter theo thời gian phim =====
	if nhom.p2 then
		local ok, e = pcall(function()
			local kho = nap_json("p2_kho", KHO_SO_KHUC.p2)
			local dong, hs = {}, {}
			for _, it in ipairs(nhom.p2) do
				local h = kho_ma(kho.hieu_ung, it.ma)
				if not h then loi(it.d, "mã '" .. it.ma .. "' không có trong kho p2")
				else
					local n = hang(it, h.neo, "p2")
					if n then
						local k = #dong + 1
						hs[k] = n
						dong[k] = { tu = n.t0, ma = it.ma, vao = "n" .. k, co = it.d.co or 1, manh = it.d.manh or 1, mau = it.d.mau, dai = n.dai,
							san = it.d.san, qua_cat = it.d.qua_cat, dich = n.md and ("d" .. k) or nil }
					end
				end
			end
			if #dong == 0 then return end
			local cha = thu_muc("VFX_p2")
			local KV = nap_va("p2_may.luau", "p2_may", function(src)
				-- đếm số lần Emit thật (thuộc tính emit trên từng ParticleEmitter); đổ thư mục tạm vào VFX_p2
				src = src:gsub("q%.x:Emit%(", "_EM(q.x, ")
				src = src:gsub("goc%.Parent = workspace", "goc.Parent = K.cha or workspace")
				return "local function _EM(x, n) x:SetAttribute('emit', (x:GetAttribute('emit') or 0) + n) x:Emit(n) end\n" .. src
			end)
			local K = KV(kho, function(vao)
				local k = tonumber(tostring(vao):match("^n(%d+)$"))
				if k and hs[k] then return vivo(hs[k], R._gio) end
				local kd = tonumber(tostring(vao):match("^d(%d+)$"))
				if kd and hs[kd] then return vivo_dich(hs[kd]) end
				return nil
			end)
			K.cha = cha
			K.ds = dong
			R._D.p2, R._cha_p2, R._hs_p2 = K, cha, hs
			R.so_phat += #dong
			R.so_hat += #dong
			for _, c in ipairs(K.loi or {}) do table.insert(R.loi, { ma = "p2", mo_ta = "cảnh báo máy phát: " .. tostring(c) }) end
		end)
		if not ok then loi(nil, "bộ p2: " .. tostring(e)) end
	end

	-- ===== h1: bảng công thức (loi + bang + hinh), BillboardGui/SurfaceGui + lớp màn hình =====
	if nhom.h1 then
		local ok, e = pcall(function()
			local bang = _G.DF_NAP(DIR .. "h1_bang.luau")
			local hs = {}
			for _, it in ipairs(nhom.h1) do
				local ct = bang.B[it.ma]
				if not ct then loi(it.d, "mã '" .. it.ma .. "' không có trong kho h1")
				else
					local n = hang(it, ct.neo, "h1")
					if n then n.ct = ct table.insert(hs, n) end
				end
			end
			if #hs == 0 then return end
			local loi_h1 = _G.DF_NAP(DIR .. "h1_loi.luau")
			local hinh = _G.DF_NAP(DIR .. "h1_hinh.luau")
			local cha = thu_muc("VFX_h1")
			local ATLAS = TEX.h1 or { "", "", "", "", "", "" }
			local S = _G.DF_NAP(DIR .. "h1_may.luau")(loi_h1, bang, hinh, ATLAS, cha)
			R._D.h1, R._cha_h1, R._hs_h1 = S, cha, hs
			R.so_phat += #hs
			R.so_hat += #hs
		end)
		if not ok then loi(nil, "bộ h1: " .. tostring(e)) end
	end

	-- ===== h2: KhoVFX 2D (h2_loi + h2_kho + h2_tam) =====
	if nhom.h2 then
		local ok, e = pcall(function()
			local KH = _G.DF_NAP(DIR .. "h2_kho.luau")
			local hs = {}
			for _, it in ipairs(nhom.h2) do
				if not KH.K[it.ma] then loi(it.d, "mã '" .. it.ma .. "' không có trong kho h2")
				else
					local n = hang(it, KH.K[it.ma].noi == "man" and "man" or nil, "h2")
					if n then table.insert(hs, n) end
				end
			end
			if #hs == 0 then return end
			local cha = thu_muc("VFX_h2")
			local mods = Instance.new("Folder")
			mods.Name = "_h2_mod" mods.Archivable = false
			for _, ten in ipairs({ "h2_loi", "h2_kho", "h2_tam" }) do nap_va(ten .. ".luau", ten, nil, mods) end
			local V = nap_va("h2_may.luau", "h2_may", function(src)
				src = src:gsub('workspace:FindFirstChild%("KhoVFX"%)', "M.CHA")
				src = src:gsub('game:GetService%("Players"%)%.LocalPlayer:WaitForChild%("PlayerGui"%)', "(M.CHA or game:GetService('Players').LocalPlayer:WaitForChild('PlayerGui'))")
				return src
			end, mods)
			V.CHA = cha
			V.TAM_A, V.TAM_B = TEX.h2A or "", TEX.h2B or ""
			R._D.h2, R._cha_h2, R._hs_h2, R._mods_h2 = V, cha, hs, mods
			R.so_phat += #hs
			R.so_hat += #hs
		end)
		if not ok then loi(nil, "bộ h2: " .. tostring(e)) end
	end

	-- ===== h3: KhoVfx flipbook (BillboardGui/SurfaceGui, ve(t, ds, cf, fov, tim)) =====
	if nhom.h3 then
		local ok, e = pcall(function()
			local kho = HTTP:JSONDecode(_G.DF_NAP(DIR .. "h3_kho_1.luau"))
			local hs = {}
			for _, it in ipairs(nhom.h3) do
				local e0 = kho[it.ma] or kho[it.ma .. "_0"]
				if not e0 then loi(it.d, "mã '" .. it.ma .. "' không có trong kho h3")
				else
					local n = hang(it, e0.neo, "h3")
					if n then table.insert(hs, n) end
				end
			end
			if #hs == 0 then return end
			local cha = thu_muc("VFX_h3")
			local V = nap_va("h3_may.luau", "h3_may", function(src)
				return (src:gsub("F%.Parent = workspace", "F.Parent = M.cha or workspace"))
			end)
			V.cha = cha
			V.nap(kho, TEX.h3)
			R._D.h3, R._cha_h3, R._hs_h3 = V, cha, hs
			R.so_phat += #hs
			R.so_hat += #hs
		end)
		if not ok then loi(nil, "bộ h3: " .. tostring(e)) end
	end

	function R.chay(t, nhip)
		nhip = nhip or 1
		R._gio = t -- p3 vat tính lại neo theo giờ này (người gọi E.dat(t) trước R.chay)
		if R._D.p3 then R._D.p3.chay(t, nhip) end
		if R._D.p1 then R._D.p1.dat(t, nhip > 0 and 1 / nhip or 1) end
		local cam = workspace.CurrentCamera
		if R._D.p2 then
			local ok, e = pcall(R._D.p2.nhip, t, { t0 = -1e9, t1 = 1e9 }, nhip > 0 and 1 / nhip or 1)
			if not ok then R.loi[#R.loi + 1] = { ma = "p2", mo_ta = "chạy: " .. tostring(e) } end
		end
		if R._D.h1 and cam then
			local ds = {}
			for _, n in ipairs(R._hs_h1) do
				if t >= n.t0 and t < n.t1 then
					local cf = vivo(n, t)
					local d = n.d
					local neo, den
					if n.gan == "man" or n.gan == "may" then neo = nil
					elseif n.gan == "vat" and n.m then
						local _, part = neo_cf(n.m, "vat")
						neo = part or cf.Position
					else neo = cf.Position end
					if n.gan == "hai" or n.md then den = vivo_dich(n).Position end
					table.insert(ds, { ma = n.ma, tu = n.t0, neo = neo, den = den, co = d.co, mau = d.mau, chu = d.chu, dai = n.dai, seed = d.seed or 1 })
				end
			end
			local ok, e = pcall(R._D.h1.khung, ds, t, cam)
			if not ok then R.loi[#R.loi + 1] = { ma = "h1", mo_ta = "chạy: " .. tostring(e) } end
		end
		if R._D.h2 then
			local ds = {}
			for _, n in ipairs(R._hs_h2) do
				local d = n.d
				table.insert(ds, { ma = n.ma, tu = n.t0, moc = vivo(n, t), den = (n.gan == "nd" or n.md) and vivo_dich(n) or nil,
					seed = d.seed or 1, dai = n.dai, mau = d.mau, chu = d.chu, co = d.co })
			end
			local ok, e = pcall(R._D.h2.xem, t, ds)
			if not ok then R.loi[#R.loi + 1] = { ma = "h2", mo_ta = "chạy: " .. tostring(e) } end
		end
		if R._D.h3 and cam then
			local ds, tim = {}, {}
			for k, n in ipairs(R._hs_h3) do
				local d = n.d
				tim["n" .. k] = vivo(n, t)
				if n.md or n.gan == "tia" then tim["d" .. k] = vivo_dich(n) end
				table.insert(ds, { vfx = n.ma, tu = n.t0, neo = "n" .. k, neo2 = "d" .. k, co = d.co, dai = n.dai, mau = d.mau, seed = d.seed or 0 })
			end
			local ok, e = pcall(R._D.h3.ve, t, ds, cam.CFrame, cam.FieldOfView, function(k) return tim[k] or CFrame.new() end)
			if not ok then R.loi[#R.loi + 1] = { ma = "h3", mo_ta = "chạy: " .. tostring(e) } end
		end
	end
	function R.don()
		if R._D.p3 then R._D.p3.don() end
		if R._cha_p3 then R._cha_p3:Destroy() end
		if R._D.p1 then R._D.p1.don() end
		if R._D.p2 then pcall(R._D.p2.dung) end
		if R._cha_p2 then R._cha_p2:Destroy() end
		if R._D.h1 then pcall(R._D.h1.an) end
		if R._cha_h1 then R._cha_h1:Destroy() end
		if R._D.h1 then -- CC/Blur của h1 (mượn Lighting) do h1_may tạo, Archivable=false
			for _, o in ipairs(game:GetService("Lighting"):GetChildren()) do
				if (o:IsA("ColorCorrectionEffect") or o:IsA("BlurEffect")) and not o.Archivable then o:Destroy() end
			end
		end
		if R._D.h2 then pcall(R._D.h2.don) end
		if R._cha_h2 then R._cha_h2:Destroy() end
		if R._mods_h2 then R._mods_h2:Destroy() end
		if R._D.h3 then pcall(R._D.h3.don) end
		if R._cha_h3 then R._cha_h3:Destroy() end
		for _, f in ipairs(R._cha_all) do if f.Parent then f:Destroy() end end
		R._cha_all = {}
		R._D = {}
		R._gio = nil
		for _, a in ipairs(R._att) do a:Destroy() end
		R._att = {}
	end
	return R
end

return M
