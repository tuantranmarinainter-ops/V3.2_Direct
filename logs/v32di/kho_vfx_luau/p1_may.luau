-- MÁY PHÁT HẠT (p1). Mọi lớp để Enabled=false; mỗi khung phim gọi MH.dat(t, K), máy tự tính hạt còn thiếu rồi Emit.
-- Viết bằng phần chung của Lua 5.1 và Luau để test được ngoài Studio (LuaJIT, test/kiem_lua.py).
-- K = số giây thật cho 1 giây phim. Xem thường K=1. Quay MP4: K = buoc/2 (buoc=12 khung video/khung phim -> K=6).
local MH = {che = "timescale"}  -- "timescale": TimeScale=1/K · "gian": giãn thông số K lần (dự phòng nếu T2 rớt)
local DS, KHO, GOC, T, SEQ = {}, nil, nil, nil, nil
local function noi(q, u)
	for i = 2, #q do local a, b = q[i - 1], q[i] if u <= b[1] then return a[2] + (b[2] - a[2]) * math.max(0, u - a[1]) / math.max(b[1] - a[1], 1e-6) end end
	return q[#q][2]
end
MH.noi = noi
-- số hạt phải có tính từ đầu hiệu ứng tới tuổi a (hàm thuần của giờ phim, không phụ thuộc tốc độ máy)
function MH.soHat(l, a, dai)
	a = a - (l.tre or 0)
	if a < 0 then return 0 end
	if l.emit and l.emit > 0 then return l.emit end
	local den = l.den or dai
	if den and a > den then a = den end
	return math.floor(a * l.rate + 1e-6) + 1
end
local function mauSeq(q, d)
	local k = {} for _, x in ipairs(q) do table.insert(k, ColorSequenceKeypoint.new(x[1], Color3.fromHex(d or x[2]))) end
	return ColorSequence.new(k)
end
local function soSeq(q, h) local k = {} for _, x in ipairs(q) do table.insert(k, NumberSequenceKeypoint.new(x[1], x[2] * (h or 1))) end return NumberSequence.new(k) end
local function rg(x, h) return NumberRange.new(x[1] * (h or 1), x[2] * (h or 1)) end
local LIET = {Shape = "ParticleEmitterShape", ShapeStyle = "ParticleEmitterShapeStyle", ShapeInOut = "ParticleEmitterShapeInOut", Orientation = "ParticleOrientation", EmissionDirection = "NormalId", FlipbookLayout = "ParticleFlipbookLayout", FlipbookMode = "ParticleFlipbookMode", TextureMode = "TextureMode"}
local function anh(n) local u = KHO.texture[n] or n if string.sub(u, 1, 7) == "CAN_TAI" then u = KHO.texture[KHO.lap_tam[n] or "lap_lanh"] end return u end
-- đặt thông số một lớp; co = hệ cỡ của dòng gọi; G = hệ giãn giờ (1 nếu dùng TimeScale)
function MH.datLop(x, l, co, mau, G)
	for k, v in pairs(l.p) do
		if k == "Texture" then if v ~= "" then x.Texture = anh(v) end
		elseif k == "Color" then if l.loai == "D" then x.Color = Color3.fromHex(mau or v) else x.Color = mauSeq(v, mau) end
		elseif k == "Size" then x.Size = soSeq(v, co)
		elseif k == "Transparency" or k == "Squash" or k == "WidthScale" then x[k] = soSeq(v)
		elseif k == "Lifetime" then if l.loai == "T" then x.Lifetime = math.min(v * G, 20) else x.Lifetime = rg({math.min(v[1] * G, 20), math.min(v[2] * G, 20)}) end
		elseif k == "Speed" then x.Speed = rg(v, co / G)
		elseif k == "RotSpeed" or k == "FlipbookFramerate" then x[k] = rg(v, 1 / G)
		elseif k == "Rotation" then x.Rotation = rg({v[1] + (MH.xoay or 0), v[2] + (MH.xoay or 0)})
		elseif k == "SpreadAngle" then x.SpreadAngle = Vector2.new(v[1], v[2])
		elseif k == "Acceleration" then x.Acceleration = Vector3.new(v[1], v[2], v[3]) * (co / G / G)
		elseif k == "Drag" then x.Drag = v / G
		elseif k == "Range" then x.Range = math.min(v * co, 60)
		elseif LIET[k] then x[k] = Enum[LIET[k]][v]
		else x[k] = v end
	end
end
local function G() return MH.che == "gian" and MH.K or 1 end
local function TS(k) return MH.che == "gian" and 1 or 1 / k end
local function part(ten, s)
	local p = Instance.new("Part") p.Name = ten p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.CastShadow = false p.Transparency = 1
	p.Size = Vector3.new(math.max(s[1], .05), math.max(s[2], .05), math.max(s[3], .05)) p.Archivable = false p.Parent = GOC return p
end
function MH.don() if GOC then GOC:Destroy() end GOC, DS, T = nil, {}, nil end
-- dong = {{ma=, tai=, gan=Part|Attachment|CFrame, toi=Part|CFrame, lech=CFrame, dai=, co=, mau=, manh=}, ...}
function MH.nap(kho, dong, K)
	MH.don() KHO, MH.K = kho, K or 1
	GOC = Instance.new("Folder") GOC.Name = "_KhoVFX" GOC.Archivable = false GOC.Parent = workspace
	for _, d in ipairs(dong) do
		local h = kho.hieu_ung[d.ma]
		if not h then error("không có mã " .. tostring(d.ma)) end
		local lien = h.kieu ~= "bắn 1 lần"
		local D = {d = d, h = h, dai = lien and (d.dai or h.dai) or nil, lien = lien, lop = {}, het = d.dai or h.dai}
		for _, l in ipairs(h.lop) do
			local co, L = d.co or 1, {l = l, da = 0}
			if l.loai == "E" then
				L.p = part("E", {l.hop[1] * co, l.hop[2] * co, l.hop[3] * co}) L.x = Instance.new("ParticleEmitter") L.x.Enabled = false
			elseif l.loai == "D" then L.p = part("D", {.1, .1, .1}) L.x = Instance.new("PointLight") L.x.Enabled = false
			else
				L.p = part("B", {.1, .1, .1}) L.q = part("B2", {.1, .1, .1})
				local a, b = Instance.new("Attachment"), Instance.new("Attachment") a.Parent = L.p b.Parent = L.q
				L.x = Instance.new(l.loai == "B" and "Beam" or "Trail") L.x.Attachment0 = a L.x.Attachment1 = b L.x.Enabled = false
			end
			MH.datLop(L.x, l, co, d.mau, G())
			if l.loai == "E" then L.x.TimeScale = TS(MH.K) end
			L.x.Parent = L.p table.insert(D.lop, L)
		end
		table.insert(DS, D)
	end
end
local function cfCua(g) if typeof(g) == "CFrame" then return g end if g:IsA("Attachment") then return g.WorldCFrame end return g.CFrame end
local function datCho(D)
	local d, co = D.d, D.d.co or 1
	local c = cfCua(d.gan) * (d.lech or CFrame.new())
	if d.huongThe then c = CFrame.new(c.Position) end   -- mưa, tuyết, bụi: giữ hướng thế giới
	local b = d.toi and cfCua(d.toi)
	if b then c = CFrame.lookAt(c.Position, b.Position) end
	for _, L in ipairs(D.lop) do
		local l = L.l
		if l.loai == "B" then
			local u, v = l.tu, l.toi
			if b then L.p.CFrame = c L.q.CFrame = b else L.p.CFrame = c * CFrame.new(u[1] * co, u[2] * co, u[3] * co) L.q.CFrame = c * CFrame.new(v[1] * co, v[2] * co, v[3] * co) end
		elseif l.loai == "T" then L.p.CFrame = c * CFrame.new(0, l.cao * co / 2, 0) L.q.CFrame = c * CFrame.new(0, -l.cao * co / 2, 0)
		elseif l.loai == "E" then
			local e = l.lech L.p.CFrame = c * CFrame.new(e[1] * co, e[2] * co, e[3] * co)
			if l.bay_toi and b then   -- tới đích đúng lúc hết đời: v = s/L, vồng lên rồi gia tốc kéo xuống
				local s = (b.Position - c.Position).Magnitude local t = l.p.Lifetime[1] local g = G()
				L.x.EmissionDirection = Enum.NormalId.Front L.x.Speed = NumberRange.new(s / t / g) L.x.SpreadAngle = Vector2.new(4, 4) L.x.Drag = 0 L.x.Acceleration = Vector3.new(0, 0, 0)
			end
		else L.p.CFrame = c end
	end
end
local function xoa() for _, D in ipairs(DS) do for _, L in ipairs(D.lop) do L.da = 0 if L.l.loai == "E" or L.l.loai == "T" then L.x:Clear() end if L.l.loai ~= "E" then L.x.Enabled = false end end end end
-- chạy tới giờ phim t. tuD = chỉ phát hạt sinh sau giờ này (mồi)
local function buoc(t, tuD)
	for _, D in ipairs(DS) do
		local a = t - D.d.tai
		local hien = a >= 0 and a < D.het + 6
		if hien then datCho(D) end
		for _, L in ipairs(D.lop) do
			local l = L.l
			if l.loai == "E" then
				local n = a >= 0 and MH.soHat(l, a, D.dai) or 0
				if tuD and tuD - D.d.tai > 0 then local bo = MH.soHat(l, tuD - D.d.tai, D.dai) if L.da < bo then L.da = bo end end
				if n > L.da then L.x:Emit(math.max(1, math.floor((n - L.da) * ((l.emit or 0) == 1 and 1 or D.d.manh or 1) + .5))) L.da = n end
			elseif l.loai == "T" then L.x.Enabled = a > 0 and a < D.het
			else
				local u = (a - l.tre) / l.dai
				if D.lien then if a < 0 or a > D.het then u = -1 elseif l.lap or l.loai == "D" then u = u % 1 else u = math.min(u, .85) if u < .5 then u = math.max(u, .12) end end end
				local bat = u >= 0 and u < 1
				L.x.Enabled = bat
				if bat then
					if l.loai == "D" then L.x.Brightness = noi(l.sang, u) * (D.d.manh or 1)
					else local w = noi(l.w, u) * (D.d.co or 1) L.x.Width0 = w L.x.Width1 = w L.x:SetTextureOffset(((l.cuon or 0) * (a - l.tre) / 10) % 1) end
				end
			end
		end
	end
end
-- Gọi mỗi khung phim khi phát/quay. moiShot=true hoặc t nhảy lùi / nhảy xa -> xoá sạch, dựng lại (người gọi dùng MH.moi).
function MH.dat(t, K)
	if K and K ~= MH.K then MH.K = K for _, D in ipairs(DS) do for _, L in ipairs(D.lop) do if L.l.loai == "E" then if MH.che == "gian" then MH.datLop(L.x, L.l, D.d.co or 1, D.d.mau, G()) else L.x.TimeScale = TS(K) end elseif L.l.loai == "T" then L.x.Lifetime = math.min(L.l.p.Lifetime * K, 20) end end end end
	if T and (t < T - 1e-4 or t > T + .25) then xoa() T = nil return false, "nhảy: cần MH.moi" end
	buoc(t) T = t
	return true
end
-- MỒI (đầu shot trong 2,5 s đứng yên, ảnh tĩnh, tua): phát nhanh giờ phim [t-luiS, t] theo giờ thật 1:1.
-- cho(dt) là hàm đợi 1 khung và trả giờ thật trôi qua (task.wait trong Studio, giả trong test).
function MH.moi(t, luiS, K, cho, dung)
	xoa() local K0 = MH.K
	local cu = MH.che MH.che = "timescale"
	for _, D in ipairs(DS) do for _, L in ipairs(D.lop) do if L.l.loai == "E" then if cu == "gian" then MH.datLop(L.x, L.l, D.d.co or 1, D.d.mau, 1) end L.x.TimeScale = 1 end end end
	local tu, qua = math.max(0, t - luiS), 0
	local moc = tu
	for _, D in ipairs(DS) do   -- hiệu ứng 1 lần bắt đầu trước đoạn mồi thì bỏ phần đã qua
		for _, L in ipairs(D.lop) do if L.l.loai == "E" and tu > D.d.tai then L.da = MH.soHat(L.l, tu - D.d.tai, D.dai) end end
	end
	buoc(moc)
	while moc < t - 1e-4 do qua = cho() moc = math.min(t, moc + qua) buoc(moc) end
	MH.che = cu MH.K = K or K0
	for _, D in ipairs(DS) do for _, L in ipairs(D.lop) do if L.l.loai == "E" then
		if cu == "gian" then MH.datLop(L.x, L.l, D.d.co or 1, D.d.mau, G()) end
		L.x.TimeScale = dung and 0 or TS(MH.K) elseif L.l.loai == "T" then L.x.Lifetime = math.min(L.l.p.Lifetime * MH.K, 20) end end end
	T = t
end
function MH.dungHinh(b) for _, D in ipairs(DS) do for _, L in ipairs(D.lop) do if L.l.loai == "E" then L.x.TimeScale = b and 0 or TS(MH.K) end end end end
function MH.ds() return DS end
return MH
