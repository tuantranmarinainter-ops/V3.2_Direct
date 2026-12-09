-- LOI: ham thuan cua t. Lua 5.1 / Luau dung CHUNG mot file (khong goi API Roblox). Tra danh sach ve phang 14 so moi phan tu.
local M = {}
local floor, exp, sin, cos, rad, deg, pi, sqrt, abs = math.floor, math.exp, math.sin, math.cos, math.rad, math.deg, math.pi, math.sqrt, math.abs
local max, min = math.max, math.min
-- ngau nhien tu viet (Park-Miller), so nguyen < 2^53 nen giong nhau tren moi may
function M.rng(seed)
	local s = (seed * 7919 + 12345) % 2147483647
	if s <= 0 then s = s + 2147483646 end
	for _ = 1, 3 do s = (s * 16807) % 2147483647 end
	return function(a, b) s = (s * 16807) % 2147483647 local u = s / 2147483647 if a then return a + (b - a) * u end return u end
end
-- khoa {t0,v0,t1,v1,...}; so tron thi hang so. Muot giua hai khoa.
function M.k(K, t)
	if type(K) ~= "table" then return K end
	local n = #K
	if t <= K[1] then return K[2] end
	for i = 3, n, 2 do
		if t <= K[i] then local a, b = K[i-2], K[i] local u = (t - a) / max(b - a, 1e-6) u = u * u * (3 - 2 * u) return K[i-1] + (K[i+1] - K[i-1]) * u end
	end
	return K[n]
end
local k = M.k
local function pick(v, r) if type(v) == "table" then return r(v[1], v[2]) end r() return v end
local function mau(m, r, p)
	if m == nil then return p.mau or {255, 255, 255} end
	if type(m[1]) == "table" then return m[floor(r() * #m) + 1] end
	return m
end
-- dang dong cua hat: luc can mu (Drag cua Roblox = so lan mat nua toc moi giay) + gia toc
function M.buoc(v, g, c, a)
	if c and c > 1e-4 then local l = c * 0.693147 local e = (1 - exp(-l * a)) / l return (v - g / l) * e + g / l * a, (v - g / l) * exp(-l * a) + g / l end
	return v * a + 0.5 * g * a * a, v + g * a
end
local function phat(L, t, p, add, sd)
	local tu, dai = (L.tu or 0), p.dai
	local n, lifeMax = L.n, type(L.song) == "table" and L.song[2] or L.song
	local den = L.den and (L.den <= 0 and dai + L.den or L.den) or max(tu + .05, dai - lifeMax)
	local i0, i1, dt
	if n then i0, i1, dt = 0, n - 1, (L.trai or 0) / n
	else dt = 1 / (L.rate * (p.mat_do or 1)) i1 = floor((min(t, den) - tu) / dt) i0 = max(0, floor((t - tu - lifeMax) / dt)) if L.truoc then i0 = floor((t - tu - lifeMax) / dt) i1 = floor((t - tu) / dt) end end
	for i = i0, i1 do
		local r = M.rng(sd * 1000 + i % 100000) local song = pick(L.song, r) local a = t - tu - i * dt
		if a >= 0 and a < song then
			local u = a / song
			local x, y = k(L.x or 0, t), k(L.y or 0, t) local bx, by = (L.bk and L.bk[1] or 0), (L.bk and L.bk[2] or 0)
			local ga = n and (L.deu and (i / n * 2 * pi + r() * .25) or r() * 2 * pi) or r() * 2 * pi
			local q = sqrt(r()) if L.hinh == "vanh" then q = 1 end
			local ox, oy = cos(ga) * q * bx, sin(ga) * q * by
			if L.hinh == "hop" then ox, oy = r(-bx, bx), r(-by, by) end
			local h = rad((L.huong or 90) + r(-1, 1) * (L.xoe or 0)) if L.ra then h = ga end
			local v = pick(L.toc or 0, r)
			local dx, vx = M.buoc(cos(h) * v, L.g and L.g[1] or 0, L.can, a)
			local dy, vy = M.buoc(sin(h) * v * (L.ep or 1), L.g and L.g[2] or 0, L.can, a)
			if L.lac then local w = r() * 6.28 dx = dx + L.lac[1] * (sin(w + a * L.lac[2]) - sin(w)) end
			local co = pick(L.co or 1, r) * k(L.coK or 1, u) local rot = pick(L.xoay or 0, r) + pick(L.quay or 0, r) * a
			if L.theo then rot = deg(math.atan2(vx, vy)) end
			local c = mau(L.mau, r, p) local w = co * (L.be and abs(cos(a * L.be + i)) * .85 + .15 or 1)
			local sp = L.sp if type(sp) == "table" then sp = sp[floor(r() * #sp) + 1] end
			local f = 0 local nk = L.nk or 1
			if L.f == "song" then f = min(nk - 1, floor(u * nk)) elseif L.f == "ngau" then f = floor(r() * nk) elseif L.f then f = floor(a * L.f + i) % nk end
			local yy = y + oy + dy if L.day and yy < L.day then yy = L.day end
			add(sp, f, x + ox + dx, yy, w, co * (L.ti or 1), rot, c, k(L.mo or {.75, 1, 1, 0}, u), L.z or 0)
		end
	end
end
local function mot(L, t, p, add, sd)
	local den = L.den and (L.den <= 0 and p.dai + L.den or L.den) or p.dai
	local a = t - (L.tu or 0) if a < 0 or t > den then return end
	local full = den - (L.tu or 0) local u = a / max(full, 1e-6) if L.ky then u = (a / L.ky) % 1 end
	local s = k(L.s or 1, L.sT and a or u) local f = 0 local nk = L.nk or 1
	if L.f == "song" then f = min(nk - 1, floor(u * nk)) elseif L.f then f = floor(a * L.f) % nk end
	local fa = min(1, a / (L.vao or .0001), (den - t) / (L.ra or .0001)) if fa < 0 then fa = 0 end
	local rot = k(L.xoay or 0, u) + (L.lac and L.lac[1] * sin(a * L.lac[2]) or 0)
	local x, y = k(L.x or 0, u), k(L.y or 0, u) + (L.nhun and L.nhun[1] * sin(a * L.nhun[2]) or 0)
	if L.rung then local r = M.rng(sd + floor(a * 30)) x = x + r(-1, 1) * L.rung y = y + r(-1, 1) * L.rung end
	local w, h = k(L.w or 1, u), k(L.h or L.w or 1, u)
	add(L.chu and ("#" .. (L.chu == "?" and (p.chu or L.md) or L.chu)) or L.sp, f, x, y, w * s, h * s, rot, L.mau or p.mau or {255, 255, 255}, k(L.mo or 1, u) * fa, L.z or 0)
end
-- ve(hieu_ung, t, p, seed) -> mang {sp, khung, x, y, w, h, xoay, r, g, b, hien, z, stt} da sap theo z
function M.ve(H, t, tham, seed)
	local p = { dai = tham.dai or H.dai, mau = tham.mau or H.mau, chu = tham.chu, mat_do = tham.mat_do, L = tham.L or 5 }
	local out, d = {}, 0
	if t < 0 or t > p.dai then return out end
	local function add(sp, f, x, y, w, h, rot, c, a, z)
		if a <= .01 or w <= .005 or h <= .005 then return end
		d = d + 1 out[d] = { sp, f, x, y, w, h, rot, c[1], c[2], c[3], min(a, 1), z, d }
	end
	for i, L in ipairs(H) do
		local sd = seed * 131 + i * 17
		if type(L) == "function" then L(t, p, add, M.rng, sd, k) elseif L.song then phat(L, t, p, add, sd) else mot(L, t, p, add, sd) end
	end
	table.sort(out, function(a, b) if a[12] ~= b[12] then return a[12] < b[12] end return a[13] < b[13] end)
	local s = (tham.co or 1) * (H.co or 1)
	for _, o in ipairs(out) do if H.noi == "nd" then o[5] = o[5] * (tham.co or 1) elseif H.noi ~= "man" then o[3] = o[3] * s o[4] = o[4] * s o[5] = o[5] * s o[6] = o[6] * s end end
	return out
end
-- doi so cua mot ParticleEmitter (doc tu Studio / goi VFX) thanh mot lop: mat phang doi dien may
function M.tuEmitter(e, sp)
	local function seq(q, dao) local K, n = {}, #q for i = 1, n do K[#K+1] = q[i][1] K[#K+1] = dao and (1 - q[i][2]) or q[i][2] end return K end
	return { sp = sp, rate = e.Rate, song = e.Lifetime, toc = e.Speed, huong = 90, xoe = e.SpreadAngle, g = { e.Acceleration[1], e.Acceleration[2] }, can = e.Drag, coK = seq(e.Size), mo = seq(e.Transparency, true), xoay = e.Rotation, quay = e.RotSpeed, mau = e.Color }
end
return M
