-- dieu_phoi.luau: phát kho hạt Roblox theo GIỜ PHIM. Cú pháp Lua 5.1 nên chạy được cả ở LuaJIT (test) lẫn Luau.
-- D = M.mo{kho=bảng kho.json, tex={tên=id}, lich={dòng...}, vat=hàm(tên)->CFrame|nil, cha=Instance}
--   dòng: {luc=12.4, ma="bui_chan", gan="Tuan/chan", den="Ong/tay", co=1, manh=1, mau="#ff8800", dai=2, san=true, dich={0,1,0}}
-- D.chay(t, nhip)     mỗi Heartbeat. t = giây phim; nhip = giây phim / giây thật (1 xem thường, 2/buoc khi quay, 0 dừng)
-- D.giu(t, con)       trong đoạn đứng yên đầu shot: con = giây thật còn lại. Chạy giờ phim ảo t-con ở tốc độ 1.
-- D.tinh(t, xong)     ảnh tĩnh / tua: gọi lại mỗi Heartbeat tới khi trả true (phát lại rồi đứng hình)
-- D.dung()  D.don()   D.xoay(90) khi camera quay nghiêng; D.canh = danh sách cảnh báo
-- LUẬT: không bật Enabled, không dùng Rate. Mọi hạt ra bằng Emit theo giờ phim, nên số hạt không phụ thuộc mức đồ hoạ và nhịp quay chậm.
local M = {}
local MOI, TRE_TOI_DA = 2.5, 0.25
local function kep(x, a, b) return x < a and a or x > b and b or x end
function M.tuoi_lon(c) -- giây phim lâu nhất một hạt còn sống
	local L = c.tt.Lifetime
	if c.lop == "ParticleEmitter" then return L[2] end
	if c.lop == "Trail" then return L end
	return 0
end
function M.cua_so(d, h, c) -- khoảng phim [a,b) thành phần được PHÁT
	local a, dai = d.luc + (c.tre or 0), d.dai or h.dai
	if c.phat then return a, a end
	local b = d.luc + dai
	local rieng = c.den or c.dai
	if rieng then b = math.min(b, a + rieng) end
	if d.san and h.kieu == "liên tục" then a = a - math.max(h.moi or 0, M.tuoi_lon(c)) end -- đã mưa từ trước khi vào shot
	return a, b
end
function M.can_moi(D, t) -- số giây cần phát trước để khung t đầy đủ hạt (tối đa MOI)
	local m = 0
	for _, x in ipairs(D.ds) do
		local s = M.tuoi_lon(x.c)
		if x.a < t and t < x.b + math.max(s, 0.001) then m = math.max(m, math.min(t - x.a, s)) end
	end
	return math.min(m, MOI)
end
-- số hạt của luồng rate phải ra trong (t1, t2]; hạt thứ k ra đúng lúc a + k/rate
function M.so_nhip(a, b, rate, t1, t2)
	local function n(t) if t < a then return 0 end return math.floor((math.min(t, b) - a) * rate + 1e-6) + 1 end
	return math.max(0, n(math.min(t2, b - 1e-6)) - n(math.min(t1, b - 1e-6)))
end
function M.noi(ds, u) -- nội suy [[u,v],...]
	if u <= ds[1][1] then return ds[1][2] end
	for i = 2, #ds do
		if u <= ds[i][1] then
			local p, q = ds[i - 1], ds[i]
			if q[1] == p[1] then return q[2] end
			return p[2] + (q[2] - p[2]) * (u - p[1]) / (q[1] - p[1])
		end
	end
	return ds[#ds][2]
end
function M.quy_dao(q, u, A, B, co) -- toạ độ tương đối A; B tương đối A
	if q.kieu == "tron" then
		local g = math.rad((q.pha or 0) + 360 * q.vong_s * u)
		local n = (q.nhap or 0) * math.sin(g * 2.3 + (q.pha or 0))
		return math.cos(g) * q.r * co, (n + (q.len or 0) * u) * co, math.sin(g) * q.r * co
	elseif q.kieu == "cung" then
		local g = math.rad(q.tu + (q.den - q.tu) * kep(u / q.s, 0, 1))
		return math.cos(g) * q.r * co, math.sin(g) * q.r * co, 0
	elseif q.kieu == "bay" then
		local k = kep(u / q.s, 0, 1)
		k = k * k * (3 - 2 * k)
		local v = type(q.den) == "table" and {q.den[1] * co, q.den[2] * co, q.den[3] * co} or B or {0, 0, 0}
		local c = q.cong or {0, 0, 0}
		local w = 4 * k * (1 - k) * co
		return v[1] * k + c[1] * w, v[2] * k + c[2] * w, v[3] * k + c[3] * w
	end
	local l = q.lech or {0, 0, 0}
	return l[1] * co, l[2] * co, l[3] * co
end
-- ==== dựng Instance ====
local function hex(s) return Color3.fromRGB(tonumber(s:sub(2, 3), 16), tonumber(s:sub(4, 5), 16), tonumber(s:sub(6, 7), 16)) end
local function ns(ds, k)
	local r = {}
	for i, p in ipairs(ds) do r[i] = NumberSequenceKeypoint.new(p[1], p[2] * k, (p[3] or 0) * k) end
	return NumberSequence.new(r)
end
local function cs(ds) local r = {} for i, p in ipairs(ds) do r[i] = ColorSequenceKeypoint.new(p[1], hex(p[2])) end return ColorSequence.new(r) end
local ENUM = {Orientation = "ParticleOrientation", EmissionDirection = "NormalId", Shape = "ParticleEmitterShape", ShapeStyle = "ParticleEmitterShapeStyle", ShapeInOut = "ParticleEmitterShapeInOut", FlipbookLayout = "ParticleFlipbookLayout", FlipbookMode = "ParticleFlipbookMode", TextureMode = "TextureMode", Face = "NormalId"}
local THEO_CO = {Size = 1, Speed = 1, Acceleration = 1, Width0 = 1, Width1 = 1, Range = 1}
function M.gan_tt(x, c, d, tex)
	local co = d.co or 1
	for k, v in pairs(c.tt) do
		local s = THEO_CO[k] and co or 1
		if k == "Texture" then x[k] = tex[v]
		elseif ENUM[k] then x[k] = Enum[ENUM[k]][v]
		elseif k == "Color" then
			if d.mau and not c.giu_mau then x[k] = type(v) == "table" and ColorSequence.new(hex(d.mau)) or hex(d.mau)
			else x[k] = type(v) == "table" and cs(v) or hex(v) end
		elseif k == "Size" or k == "Transparency" or k == "Squash" or k == "WidthScale" then x[k] = ns(v, s)
		elseif k == "SpreadAngle" then x[k] = Vector2.new(v[1], v[2])
		elseif k == "Acceleration" then x[k] = Vector3.new(v[1] * s, v[2] * s, v[3] * s)
		elseif type(v) == "table" then x[k] = NumberRange.new(v[1] * s, v[2] * s)
		elseif type(v) == "number" then x[k] = v * s
		else x[k] = v end
	end
end
local function part(cha, ten, v)
	local p = Instance.new("Part")
	p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false p.Transparency = 1 p.Archivable = false
	p.Size = Vector3.new(math.max(.05, v[1]), math.max(.05, v[2]), math.max(.05, v[3]))
	p.Parent = cha
	return p
end
M.TEN = "_KHOHAT_TAM"
function M.mo(o)
	local cha = o.cha or workspace
	local cu = cha:FindFirstChild(M.TEN)
	if cu then cu:Destroy() end
	local F = Instance.new("Folder")
	F.Name = M.TEN F.Archivable = false F.Parent = cha
	local D = {ds = {}, canh = {}, F = F, ao = nil, nhip = nil, goc = 0, dem = {}}
	local kho = {}
	for _, h in ipairs(o.kho.hieu_ung) do kho[h.ma] = h end
	for i, d in ipairs(o.lich) do
		local h = kho[d.ma]
		if not h then table.insert(D.canh, "không có mã " .. tostring(d.ma))
		else
			for j, c in ipairs(h.thanh_phan) do
				local x = {d = d, h = h, c = c, i = i, co = d.co or 1}
				x.a, x.b = M.cua_so(d, h, c)
				local hp = c.hop or {.05, .05, .05}
				x.p = part(F, d.ma .. "_" .. i .. "_" .. j, {hp[1] * x.co, hp[2] * x.co, hp[3] * x.co})
				x.e = Instance.new(c.lop)
				x.e.Archivable = false
				M.gan_tt(x.e, c, d, o.tex)
				if c.lop == "ParticleEmitter" then
					x.e.Enabled = false x.e.Rate = 0 x.e.VelocityInheritance = 0
				elseif c.lop == "Beam" or c.lop == "Trail" then
					x.e.Enabled = false
					x.q = part(F, "dau_" .. i .. "_" .. j, {.05, .05, .05})
					local A0, A1 = Instance.new("Attachment"), Instance.new("Attachment")
					A0.Archivable = false A1.Archivable = false
					A0.Parent = x.p A1.Parent = c.lop == "Beam" and x.q or x.p
					if c.lop == "Trail" then A0.Position = Vector3.new(0, c.rong * x.co / 2, 0) A1.Position = Vector3.new(0, -c.rong * x.co / 2, 0) end
					x.e.Attachment0 = A0 x.e.Attachment1 = A1
				else x.e.Enabled = false end
				x.e.Parent = x.p
				table.insert(D.ds, x)
			end
		end
	end
	local function datNhip(n)
		if D.nhip == n then return end
		D.nhip = n
		for _, x in ipairs(D.ds) do
			if x.c.lop == "ParticleEmitter" then x.e.TimeScale = kep(n, 0, 1)
			elseif x.c.lop == "Trail" then x.e.Lifetime = kep(x.c.tt.Lifetime / math.max(n, 1e-3), .01, 20) -- Trail không có TimeScale: kéo dài đời theo giờ thật
			elseif x.c.lop == "Beam" then x.e.TextureSpeed = x.c.tt.TextureSpeed * n end
		end
		if n > 1 then table.insert(D.canh, "nhịp " .. n .. " > 1: TimeScale chỉ tới 1, hạt sẽ chậm hơn phim") end
	end
	local function datCho(x, t)
		local d, c = x.d, x.c
		local cf = o.vat(d.gan or x.h.gan_mac_dinh, d) if not cf then x.mat = true return end
		x.mat = nil
		local n, v = c.nghieng, c.dich or {0, 0, 0}
		local dd = d.dich or {0, 0, 0}
		local goc = cf * CFrame.new(v[1] * x.co + dd[1], v[2] * x.co + dd[2], v[3] * x.co + dd[3])
		local B
		local dich = d.den and o.vat(d.den, d)
		if dich then local w = goc:PointToObjectSpace(dich.Position) B = {w.X, w.Y, w.Z} end
		if c.quy_dao then
			local a, b2, c2 = M.quy_dao(c.quy_dao, t - d.luc - (c.tre or 0), nil, B, x.co)
			goc = goc * CFrame.new(a, b2, c2)
		end
		if x.q then
			local e = type(c.den_vt) == "table" and goc * CFrame.new(c.den_vt[1] * x.co, c.den_vt[2] * x.co, c.den_vt[3] * x.co) or dich or goc
			x.q.CFrame = e
		end
		if n then goc = goc * CFrame.Angles(math.rad(n[1]), math.rad(n[2]), math.rad(n[3])) end
		x.p.CFrame = goc
	end
	local function phat(x, n)
		if n <= 0 or x.mat then return end
		x.e:Emit(n)
		D.dem[x.i .. ":" .. x.d.ma] = (D.dem[x.i .. ":" .. x.d.ma] or 0) + n
	end
	local function xoaHat()
		for _, x in ipairs(D.ds) do
			if x.c.lop == "ParticleEmitter" or x.c.lop == "Trail" then x.e:Clear() end
			if x.c.lop ~= "ParticleEmitter" then x.e.Enabled = false x.bat = false end
		end
	end
	-- một bước của giờ phim ảo, từ t1 (đã phát xong) tới t2
	local function buoc(t1, t2, nhip)
		datNhip(nhip)
		for _, x in ipairs(D.ds) do
			local c, m = x.c, x.d.manh or 1
			local song = M.tuoi_lon(c)
			if t2 >= x.a - 0.3 and t2 <= x.b + song + 0.3 then
				datCho(x, t2)
				if c.lop == "ParticleEmitter" then
					if c.phat then
						if x.a > t1 and x.a <= t2 and t2 - x.a < math.max(c.tt.Lifetime[2], .04) then phat(x, math.max(1, math.floor(c.phat * m + .5))) end
					else
						local r = c.rate * m
						phat(x, math.min(M.so_nhip(x.a, x.b, r, math.max(t1, t2 - song), t2), 400))
					end
				else
					local bat = t2 >= x.a and t2 < x.b and not x.mat
					if c.lop == "Trail" and bat and not x.bat then x.e:Clear() end
					if x.bat ~= bat then x.bat = bat x.e.Enabled = bat end
					if bat and c.cuong_do then
						local u = kep((t2 - x.a) / math.max(x.b - x.a, 1e-3), 0, 1)
						local k = M.noi(c.cuong_do, u) * m
						if c.lop == "Beam" then
							local r = {}
							for i, p in ipairs(c.tt.Transparency) do r[i] = {p[1], 1 - (1 - p[2]) * kep(k, 0, 1)} end
							x.e.Transparency = ns(r, 1)
						else x.e.Brightness = c.tt.Brightness * k end
					end
				end
			elseif x.bat then x.bat = false x.e.Enabled = false end
		end
	end
	-- nhảy tới giờ ảo t, coi như trước đó chưa phát gì
	local function nhay(t) xoaHat() D.ao = t - 1e-4 end
	local function toi(t, nhip)
		if D.ao == nil or t < D.ao - 1e-3 or t - D.ao > TRE_TOI_DA then nhay(t) D.lo = true end
		buoc(D.ao, t, nhip)
		D.ao = math.max(D.ao, t)
	end
	function D.chay(t, nhip)
		D.che = "chay"
		if nhip == 0 then datNhip(0) return end
		toi(t, nhip)
	end
	function D.giu(t, con)
		if D.che ~= "giu" or D.giuT ~= t then D.che, D.giuT = "giu", t nhay(t - con)
			for _, x in ipairs(D.ds) do if x.c.phat and x.a < t - con and t - x.a < M.tuoi_lon(x.c) then table.insert(D.canh, ("%s lúc %.2f nổ trước shot hơn %.1f s: shot này không thấy"):format(x.d.ma, x.d.luc, con)) end end
		end
		toi(t - math.max(con, 0), 1)
	end
	function D.tinh(t, dong) -- dong = os.clock() do người gọi đưa vào
		if D.che ~= "tinh" or D.tinhT ~= t then
			D.che, D.tinhT, D.tinhDau, D.tinhW = "tinh", t, dong, M.can_moi(D, t)
			nhay(t - D.tinhW)
		end
		local con = D.tinhW - (dong - D.tinhDau)
		if con > 0 then toi(t - con, 1) return false end
		if D.ao < t then toi(t, 1) end
		datNhip(0)
		return true
	end
	function D.xoay(g) -- quay dọc: camera nghiêng g độ, hạt FacingCamera phải nghiêng bù (dấu chốt bằng phép thử T6)
		for _, x in ipairs(D.ds) do
			if x.c.lop == "ParticleEmitter" and x.c.tt.Orientation == "FacingCamera" then
				local r = x.c.tt.Rotation
				x.e.Rotation = NumberRange.new(r[1] + g, r[2] + g)
			end
		end
	end
	function D.dung() datNhip(0) end
	function D.don() xoaHat() F:Destroy() D.ds = {} end
	for _, x in ipairs(D.ds) do datCho(x, x.d.luc) end
	return D
end
return M
