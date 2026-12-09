--!nocheck
-- loi.luau — LÕI TOÁN của kho VFX. Thuần: cùng (công thức, t, tham số, seed) ra cùng danh sách nét vẽ. Không đụng đối tượng Roblox.
-- M.ve(ct, t, p, seed) → { n = số nét, [1..n] = {k=loại, ...} }
--   k = sp (ảnh đối diện máy) · nam (ảnh nằm trên đất) · doan (ảnh kéo giữa 2 điểm) · chu · man / manchu (dán màn hình) · mau · may · den · vat
-- p: co, mau {r,g,b}, dai, chu, so0, so1, den {x,y,z} (điểm đích, tính từ neo), huong (độ), luong (nhân số hạt)
local M = {}
local pi, sin, cos, floor, max, min, abs, sqrt, exp, atan2 = math.pi, math.sin, math.cos, math.floor, math.max, math.min, math.abs, math.sqrt, math.exp, math.atan2
local rad = pi / 180

-- số giả ngẫu nhiên: chỉ số nguyên < 2^53 nên Luau và JS ra y hệt
local function r(seed, i, k)
	local P = 16777213 -- nguyên tố < 2^24, bình phương < 2^53; phải phi tuyến, LCG thẳng làm hạt xếp hàng chéo
	local x = (seed * 7919 + i * 104729 + k * 1299709 + 17) % P
	x = (x * x + x * 7 + 12345) % P
	x = (x * x + i * 31 + 67891) % P
	x = (x * x + k * 57 + 23459) % P
	return x / P
end
M.r = r
local function cl(x) return max(0, min(1, x)) end
local function lerp(a, b, k) return a + (b - a) * k end
local function eo(v) local x = cl(v) return 1 - (1 - x) * (1 - x) * (1 - x) end
local function em(v) local x = cl(v) return x * x * (3 - 2 * x) end
local function nay(x) -- nảy: 0 → vượt 1 → về 1
	if x <= 0 then return 0 end
	if x >= 1 then return 1 end
	local y = x - 1
	return 1 + 2.9 * y * y * y + 1.9 * y * y
end
local function bao(t, D, vao, rai) -- đường bao 0→1→0
	local a = 1
	if vao > 0 then a = cl(t / vao) end
	if rai > 0 then a = a * cl((D - t) / rai) end
	return a
end
local function chon(v, seed, i, k) -- 1 giá trị hoặc danh sách
	if type(v) ~= "table" then return v end
	return v[1 + floor(r(seed, i, k) * #v)]
end
local function mauCua(L, p, i)
	local m = L.m or { 255, 255, 255 }
	if p.mau and not L.cung then return p.mau end
	if type(m[1]) == "table" then return m[1 + (i % #m)] end
	return m
end

local LOI = {}

-- 1 TOA: nổ tung từ tâm, có cản và rơi
function LOI.toa(L, t, p, seed, ra, D)
	local n = floor((L.n or 10) * (p.luong or 1) + .5)
	local goc, xoe, ma, g = L.goc or 90, L.xoe or 360, L.ma or 2.5, L.g or 0
	for i = 1, n do
		local tt = t - (L.tre or 0) * r(seed, i, 9)
		local d = (L.d or .7) * (.7 + .3 * r(seed, i, 1))
		if tt >= 0 and tt < d then
			local u = tt / d
			local a = (goc + (p.huong or 0) + xoe * ((i - .5) / n - .5 + (r(seed, i, 2) - .5) * .8 / n)) * rad
			local s = (L.v or 4) * lerp(L.deu or .5, 1, r(seed, i, 3)) * (1 - exp(-ma * tt)) / ma + (L.r0 or 0)
			local x = (L.x or 0) + (r(seed, i, 10) - .5) * (L.bx or 0) + cos(a) * s
			local y = (L.y or 0) + sin(a) * s - .5 * g * tt * tt
			local q = (L.q or 0) * (r(seed, i, 5) - .5) * 2 * tt + (L.q0 or 0) * (r(seed, i, 6) - .5) * 2
			if L.san and y < L.san then y = L.san q = 0 end
			local c = lerp(L.s or .4, L.s2 or 0, L.em and eo(u) or u * u) * lerp(.65, 1, r(seed, i, 7))
			if L.theo then q = -a / rad end
			ra.them(ra, { k = "sp", h = chon(L.h, seed, i, 8), x = x, y = y, z = (r(seed, i, 4) - .5) * 2 * (L.sau or .5) * s, w = c * (L.tl or 1), c = c, q = q, m = mauCua(L, p, i), a = (L.a or 1) * cl((1 - u) * (L.mo or 4)) })
		end
	end
end

-- 2 BOC: bốc/nhỏ liên tục (khói, hơi, bong bóng, giọt)
function LOI.boc(L, t, p, seed, ra, D)
	local n = floor((L.n or 8) * (p.luong or 1) + .5)
	local d = L.d or 1.2
	local ky = L.ky or d
	for i = 1, n do
		local off = ky * (i - 1) / n + .3 * ky / n * r(seed, i, 11)
		local j = floor((t - off) / ky)
		local sinh = off + j * ky
		local tt = t - sinh
		if sinh >= 0 and sinh <= max(0, D - d * (L.het or .6)) and tt >= 0 and tt < d then
			local e = i + (j % 97) * 31
			local u = tt / d
			local a = ((L.goc or 90) + (p.huong or 0) + (r(seed, e, 2) - .5) * (L.xoe or 30)) * rad
			local v = (L.v or 1.5) * lerp(.7, 1, r(seed, e, 3))
			local ma = L.ma or .6
			local s = v * (1 - exp(-ma * tt)) / ma
			local x = (L.x or 0) + (r(seed, e, 4) - .5) * (L.bx or .3) + cos(a) * s + sin((tt * (L.hz or 1) + r(seed, e, 5)) * 2 * pi) * (L.lac or 0) * u
			local y = (L.y or 0) + (r(seed, e, 6) - .5) * (L.by or 0) + sin(a) * s - .5 * (L.g or 0) * tt * tt
			local c = lerp(L.s or .3, L.s2 or .6, eo(u)) * lerp(.75, 1, r(seed, e, 8)) * cl(u * 8 + .2)
			local q = (r(seed, e, 9) - .5) * 2 * (L.q0 or 0) + (r(seed, e, 10) - .5) * 2 * (L.q or 0) * tt
			if L.theo then q = -atan2(sin(a) * v * exp(-ma * tt) - (L.g or 0) * tt, cos(a) * v * exp(-ma * tt)) / rad end
			ra.them(ra, { k = "sp", h = chon(L.h, seed, e, 12), x = x, y = y, z = (L.z or .1) + (r(seed, e, 7) - .5) * (L.bz or .2), w = c * (L.tl or 1), c = c, q = q, m = mauCua(L, p, e), a = (L.a or 1) * cl((1 - u) * (L.mo or 2.5)) * cl(u * 10) })
		end
	end
end

-- 3 ROI: trường rơi phủ khung hình (mưa, tuyết, lá, giấy). L.mot = chỉ rơi 1 lượt (pháo giấy)
function LOI.roi(L, t, p, seed, ra, D)
	local n = floor((L.n or 40) * (p.luong or 1) + .5)
	local bx, by = L.bx or .64, L.by or 1.16
	for i = 1, n do
		local gan = lerp(.5, 1, r(seed, i, 1))
		local pha = r(seed, i, 2) * by
		local di = pha + (L.v or .5) * gan * t
		local vong = floor(di / by)
		local yy = di % by
		local a = cl(1.2 * bao(t, D, L.vao or .3, L.ra or .4))
		if L.mot then
			vong = 0
			yy = (L.v or .5) * gan * t - pha * .6
			if yy < 0 or yy > by then a = 0 end
		end
		local x = ((r(seed, i + vong * 57, 3) + (L.ngang or 0) * t * gan + (L.lac or 0) * sin((t * (L.hz or .5) + r(seed, i, 4)) * 2 * pi)) % 1 - .5) * bx
		local c = (L.s or .03) * gan
		local lat = 1
		if L.lat then lat = .25 + .75 * abs(cos((t * L.lat * gan + r(seed, i, 6)) * pi)) end
		ra.them(ra, { k = "man", h = chon(L.h, seed, i, 5), x = x, y = by / 2 - yy, w = c * (L.tl or 1) * lat, c = c, q = (L.q0 or 0) + (L.q or 0) * (r(seed, i, 7) - .5) * 2 * (t + 3 * r(seed, i, 8)), m = mauCua(L, p, i), a = a * (L.a or 1) * lerp(.55, 1, gan) })
	end
end

-- 4 VONG: 1..n vòng/ảnh nở ra rồi tan
function LOI.vong(L, t, p, seed, ra, D)
	for i = 1, (L.n or 1) do
		local tt = t - (i - 1) * (L.cach or .15)
		local d = L.d or .5
		if tt >= 0 and tt < d then
			local u = tt / d
			local c = lerp(L.s or .2, L.s2 or 3, eo(u))
			ra.them(ra, { k = L.nam and "nam" or "sp", h = L.h or "vong", x = L.x or 0, y = L.y or 0, z = L.z or 0, w = c * (L.tl or 1), c = c, q = (L.q0 or 0) + (L.q or 0) * tt, m = mauCua(L, p, i), a = (L.a or 1) * cl((1 - u) * (L.mo or 1.6)) })
		end
	end
end

-- 5 BAT: biểu tượng bật ra, giữ (nhịp / rung / lắc / bay), rồi tắt
function LOI.bat(L, t, p, seed, ra, D)
	for i = 1, (L.n or 1) do
		local tre = (i - 1) * (L.cach or .1)
		local tt = t - tre
		local d = (L.d or D) - tre
		if tt >= 0 and tt < d then
			local s = L.em and em(tt / (L.vao or .18)) or nay(tt / (L.vao or .18))
			local a = cl((d - tt) / (L.ra or .15))
			local nhip = 1 + (L.nhip or 0) * sin(tt * (L.hz or 2) * 2 * pi)
			local rg = L.rung or 0
			local f = floor(tt * 15)
			local x = (L.x or 0) + (i - 1) * (L.dx or 0) + rg * (r(seed, f, i + 20) - .5) * 2 + (L.vx or 0) * eo(tt / d)
			local y = (L.y or 0) + (i - 1) * (L.dy or 0) + rg * (r(seed, f, i + 40) - .5) * 2 + (L.vy or 0) * eo(tt / d) + (L.nhun or 0) * abs(sin(tt * (L.hz or 2) * pi))
			local q = (L.q0 or 0) + (i - 1) * (L.dq or 0) + (L.lac or 0) * sin(tt * (L.hz or 2) * 2 * pi) + (L.q or 0) * tt
			if L.nhay and floor(tt * L.nhay * 2) % 2 == 1 then a = a * .15 end
			local c = ((L.s or 1) + (i - 1) * (L.ds or 0)) * s * nhip
			local w = c * (L.tl or 1)
			if L.lat then w = w * (.12 + .88 * abs(cos(tt * L.lat * pi))) end
			if L.chu then
				ra.them(ra, { k = L.man and "manchu" or "chu", chu = p.chu or L.chu, x = x, y = y, z = L.z or .3, c = c, q = q, m = mauCua(L, p, i), a = a * (L.a or 1) })
			else
				ra.them(ra, { k = L.man and "man" or (L.nam and "nam" or "sp"), h = chon(L.h, seed, i, 1), x = x, y = y, z = L.z or .3, w = w, c = c, q = q, m = mauCua(L, p, i), a = a * (L.a or 1) })
			end
		end
	end
end

-- 6 QUAY: n hình quay quanh trục đứng (gần to, xa nhỏ); L.dung = quay trên mặt phẳng đứng
function LOI.quay(L, t, p, seed, ra, D)
	local n = L.n or 4
	for i = 1, n do
		local a = (t * (L.v or .7) + (i - 1) / n) * 2 * pi
		local e = bao(t, D, .2, .25)
		local R = (L.r or .9) * (.4 + .6 * eo(t / .25)) * (1 - (L.thu or 0) * t / D)
		local c = (L.s or .3) * (1 + .25 * sin(a)) * e
		local y = (L.y or 0) + (L.nhun or .06) * sin(a * 2) - sin(a) * R * (L.dep or .22)
		local z = sin(a) * R
		if L.dung then y = (L.y or 0) + sin(a) * R z = L.z or .2 c = (L.s or .3) * e end
		ra.them(ra, { k = "sp", h = chon(L.h, seed, i, 1), x = (L.x or 0) + cos(a) * R, y = y + (L.len or 0) * t / D, z = z, w = c * (L.tl or 1), c = c, q = (L.q or 0) * t * 360 + (L.theo and -a / rad - 90 or 0), m = mauCua(L, p, i), a = e * (L.a or 1) })
	end
end

-- 7 TIA: vệt từ neo tới đích, vươn ra, giữ, tắt từ gốc
function LOI.tia(L, t, p, seed, ra, D)
	local de = p.den or { 2.5, 0, 0 }
	local tr = cl(t / (L.vao or .1))
	local du = cl((t - ((L.d or D) - (L.ra or .15))) / (L.ra or .15))
	if du < 1 then
		local run = 1 + .18 * (r(seed, floor(t * 15), 3) - .5) * (L.rung or 1)
		ra.them(ra, { k = "doan", h = L.h or "dai", x = de[1] * du, y = de[2] * du, z = de[3] * du, x2 = de[1] * tr, y2 = de[2] * tr, z2 = de[3] * tr, w = (L.s or .3) * run, m = mauCua(L, p, 1), a = L.a or 1 })
	end
end

-- 8 BAY: n vật bay vòng cung từ neo tới đích, lần lượt
function LOI.bay(L, t, p, seed, ra, D)
	local n = floor((L.n or 8) * (p.luong or 1) + .5)
	local de = p.den or { 2.5, 0, 0 }
	local d = min(L.d or .7, D)
	for i = 1, n do
		local tt = t - (i - 1) / max(1, n - 1) * max(0, D - d - .05)
		if tt >= 0 and tt < d then
			local u = em(tt / d)
			if L.nguoc then u = 1 - u end
			local k = 4 * u * (1 - u)
			local x = de[1] * u + (r(seed, i, 1) - .5) * (L.xoe or .5) * k
			local y = de[2] * u + k * (L.cao or .8) * lerp(.6, 1, r(seed, i, 2)) + (r(seed, i, 3) - .5) * (L.xoe or .5) * k
			local c = (L.s or .28) * (.4 + .6 * cl(min(u, 1 - u) * 6))
			local lat = 1
			if L.lat then lat = .2 + .8 * abs(cos((tt * L.lat + r(seed, i, 4)) * pi)) end
			local q = (L.q or 0) * tt * 360
			if L.theo then q = -atan2(de[2] + 4 * (1 - 2 * u) * (L.cao or .8) * .8, de[1]) / rad end
			ra.them(ra, { k = "sp", h = chon(L.h, seed, i, 6), x = x, y = y, z = de[3] * u + .2, w = c * lat * (L.tl or 1), c = c, q = q, m = mauCua(L, p, i), a = L.a or 1 })
		end
	end
end

-- 9 SO: số chạy so0 → so1
function LOI.so(L, t, p, seed, ra, D)
	local v = floor(lerp(p.so0 or L.so0 or 0, p.so1 or L.so1 or 100, em(t / (D * .7))) + .5)
	local chu = (L.dau or "") .. v .. (L.duoi or "")
	if L.gio then
		local g, ph = floor(v / 60), v % 60
		chu = (g < 10 and "0" or "") .. g .. ":" .. (ph < 10 and "0" or "") .. ph
	end
	if L.buoc then chu = "" .. (max(0, floor(lerp(p.so0 or L.so0, p.so1 or L.so1, t / D) + .999))) end
	local nhip = 1
	if L.buoc then
		local dem = (p.so0 or L.so0) - (p.so1 or L.so1)
		nhip = 1 + .6 * exp(-((t * dem / D) % 1) * 5)
	elseif t < D * .7 then nhip = 1 + .05 * sin(t * 12 * pi)
	else nhip = 1 + .35 * exp(-(t - D * .7) * 9) end
	ra.them(ra, { k = L.man and "manchu" or "chu", chu = chu, x = L.x or 0, y = L.y or 0, z = .3, c = (L.s or .5) * nhip * nay(t / .15), q = 0, m = mauCua(L, p, 1), a = cl((D - t) / .15) })
end

-- 10 GO: chữ hiện dần từng ký tự (máy chữ)
function LOI.go(L, t, p, seed, ra, D)
	local s = p.chu or L.chu
	local n = utf8.len(s)
	local k = max(0, min(n, floor(cl(t / (D * .55)) * n + .5)))
	local cat = ""
	if k >= n then cat = s elseif k > 0 then cat = string.sub(s, 1, utf8.offset(s, k + 1) - 1) end
	ra.them(ra, { k = L.man and "manchu" or "chu", chu = cat, day = s, x = L.x or 0, y = L.y or 0, z = .3, c = L.s or .4, q = 0, m = mauCua(L, p, 1), a = cl((D - t) / .2) })
end

-- 11 NET: nét xuyên tâm (dồn tiêu điểm) hoặc nét song song (tốc độ) trên màn hình
function LOI.net(L, t, p, seed, ra, D)
	local n = floor((L.n or 44) * (p.luong or 1) + .5)
	local f = floor(t * (L.fps or 12))
	local e = bao(t, D, L.vao or .08, L.ra or .12)
	for i = 1, n do
		if L.ngang then
			local dd = (L.dai or .5) * lerp(.4, 1, r(seed, i, 3))
			local x = ((r(seed, i, 4) + t * (L.v or 2) * lerp(.6, 1, r(seed, i, 2))) % 1.6 - .8) * 1.1
			local y = (r(seed, i, 5) - .5) * 1.05
			if abs(y) > (L.chua or 0) then
				local ca, sa = cos(L.ngang * rad), sin(L.ngang * rad)
				ra.them(ra, { k = "man", h = "net", x = x * ca - y * sa, y = x * sa + y * ca, w = dd, c = (L.s or .012) * lerp(.4, 1, r(seed, i, 6)), q = -L.ngang, m = mauCua(L, p, i), a = e * (L.a or .9) })
			end
		else
			local a = (i + r(seed, i, f + 3) * .9) / n * 2 * pi
			local trong = (L.trong or .26) * lerp(.85, 1.35, r(seed, i, f + 5)) * lerp(1.5, 1, e)
			local x1, y1 = cos(a) * trong * .8, sin(a) * trong * 1.25
			local x2, y2 = cos(a) * .72, sin(a) * .72
			local xx, yy = x2 - x1, y2 - y1
			ra.them(ra, { k = "man", h = "nem", x = (x1 + x2) / 2, y = (y1 + y2) / 2 + (L.y or 0), w = sqrt(xx * xx + yy * yy), c = (L.s or .03) * lerp(.3, 1, r(seed, i, f + 7)), q = -atan2(yy, xx) / rad, m = mauCua(L, p, i), a = e * (L.a or 1) })
		end
	end
end

-- 12 PHU: 1 ảnh phủ màn hình, có đường bao / nháy / lướt (chớp, tối góc, quẹt chuyển cảnh)
function LOI.phu(L, t, p, seed, ra, D)
	local a = bao(t, D, L.vao or .1, L.ra or .2) * (L.a or 1)
	if L.nhay then a = a * (.55 + .45 * sin(t * L.nhay * 2 * pi)) end
	local u = L.deu and t / D or em(t / D)
	local c = lerp(L.s or 1.05, L.s2 or L.s or 1.05, L.dong and (1 - abs(2 * u - 1)) or u)
	ra.them(ra, { k = "man", h = L.h or "dac", x = lerp(L.x or 0, L.x2 or L.x or 0, u), y = lerp(L.y or 0, L.y2 or L.y or 0, u), w = c * (L.tl or .6), c = c, q = (L.q0 or 0) + (L.q or 0) * t, m = mauCua(L, p, 1), a = a })
end

-- 13 BUOC: dấu in lần lượt dọc đường tới đích (dấu chân, bụi chạy)
function LOI.buoc(L, t, p, seed, ra, D)
	local n, de = L.n or 6, p.den or { 3, 0, 0 }
	for i = 1, n do
		local tt = t - (i - 1) * (L.cach or .18)
		local d = L.d or 1.2
		if tt >= 0 and tt < d then
			local u = (i - 1) / max(1, n - 1)
			local c = (L.s or .4) * (L.no and lerp(.4, 1.4, eo(tt / d)) or nay(tt / .1))
			local ben = (i % 2 == 0) and 1 or -1
			ra.them(ra, { k = L.dung and "sp" or "nam", h = L.h, x = de[1] * u, y = (L.y or 0) + (L.no and tt * .4 or 0), z = de[3] * u + ben * (L.lech or .18), w = c * (L.tl or 1), c = c, q = L.q0 or 0, m = mauCua(L, p, i), a = cl((d - tt) / d * 2) * (L.a or 1) })
		end
	end
end

-- 14 SET: tia gãy khúc, đổi hình 15 lần/giây
function LOI.set(L, t, p, seed, ra, D)
	local n = L.n or 7
	for j = 1, (L.so or 1) do
		local f = floor(t * 15) + j * 13
		local de = p.den or L.den or { 0, 4, 0 }
		local x1, y1, X, Y = L.x or 0, L.y or 0, de[1], de[2]
		if L.quanh then
			local g = r(seed, f, 1) * 2 * pi
			x1 = cos(g) * L.quanh
			y1 = sin(g) * L.quanh + (L.y or 0)
			X = cos(g + 1.2) * L.quanh
			Y = sin(g + 1.2) * L.quanh + (L.y or 0)
		end
		local px, py = x1, y1
		for i = 1, n do
			local u = i / n
			local lech = (i < n) and (L.zig or .35) or 0
			local x = lerp(x1, X, u) + (r(seed, f * 17 + i, 2) - .5) * 2 * lech
			local y = lerp(y1, Y, u) + (r(seed, f * 17 + i, 3) - .5) * lech
			ra.them(ra, { k = "doan", h = "dai", x = px, y = py, z = .2, x2 = x, y2 = y, z2 = .2, w = L.s or .16, m = mauCua(L, p, 1), a = bao(t, D, .02, .12) * ((f % 5 == 3) and .35 or 1) })
			px = x
			py = y
		end
	end
end

-- 15 MAU: chỉnh màu toàn khung
function LOI.mau(L, t, p, seed, ra, D)
	local e = bao(t, D, L.vao or .15, L.ra or .25)
	if L.nhay then e = e * (floor(t * L.nhay * 2) % 2 == 0 and 1 or .2) end
	local m = L.m or { 255, 255, 255 }
	ra.them(ra, { k = "mau", sang = (L.sang or 0) * e, tp = (L.tp or 0) * e, bh = (L.bh or 0) * e, mo = (L.mo or 0) * e, m = { lerp(255, m[1], e), lerp(255, m[2], e), lerp(255, m[3], e) } })
end

-- 16 MAY: lệch máy quay (rung, giật, dí, nghiêng)
function LOI.may(L, t, p, seed, ra, D)
	local e = L.tat and exp(-t * L.tat) or bao(t, D, L.vao or .1, L.ra or .2)
	local f = t * (L.hz or 11)
	local i = floor(f)
	local k = em(f - i)
	local nx = lerp(r(seed, i, 1), r(seed, i + 1, 1), k) - .5
	local ny = lerp(r(seed, i, 2), r(seed, i + 1, 2), k) - .5
	local nq = lerp(r(seed, i, 3), r(seed, i + 1, 3), k) - .5
	ra.them(ra, { k = "may", x = nx * 2 * (L.x or 0) * e, y = ny * 2 * (L.y or 0) * e + (L.dy or 0) * e, q = nq * 2 * (L.q or 0) * e + (L.nghieng or 0) * em(e) * (L.hzq and sin(t * L.hzq * 2 * pi) or 1), zoom = 1 + (L.zoom or 0) * (L.tat and e or em(e)) })
end

-- 17 DEN: đèn điểm
function LOI.den(L, t, p, seed, ra, D)
	local e = bao(t, D, L.vao or .05, L.ra or .2)
	if L.chap then e = e * (.7 + .3 * r(seed, floor(t * 15), 1)) end
	if L.nhay then e = e * (floor(t * L.nhay * 2) % 2 == 0 and 1 or 0) end
	local m = mauCua(L, p, 1)
	if L.doi and floor(t * L.doi * 2) % 2 == 1 then m = L.m2 end
	ra.them(ra, { k = "den", x = L.x or 0, y = L.y or 0, z = L.z or .6, m = m, sang = (L.sang or 3) * e, tam = L.tam or 8 })
end

-- 18 VAT: rung / lắc / bóp / nhún / nháy / tan vật gắn
function LOI.vat(L, t, p, seed, ra, D)
	local f = floor(t * 15)
	local e = bao(t, D, .05, .15)
	local q, x, y, sx, sy, an = 0, 0, 0, 1, 1, 0
	if L.rung then
		x = (r(seed, f, 1) - .5) * 2 * L.rung * e
		y = (r(seed, f, 2) - .5) * L.rung * e
	end
	if L.lac then q = L.lac * sin(t * (L.hz or 6) * 2 * pi) * exp(-t * (L.tat or 0)) end
	if L.bop then
		local b = L.bop * cos(t * (L.hz or 5) * 2 * pi) * exp(-t * (L.tat or 5))
		sx = 1 + b
		sy = 1 - b
	end
	if L.nhun then y = L.nhun * abs(sin(t * (L.hz or 2) * pi)) * e end
	if L.no then
		sx = nay(t / L.no)
		sy = sx
	end
	if L.tan then an = cl(t / D) end
	if L.hien then an = 1 - cl(t / D) end
	if L.nhay then an = floor(t * L.nhay * 2) % 2 end
	ra.them(ra, { k = "vat", x = x, y = y, q = q, sx = sx, sy = sy, an = an, loe = (L.loe or 0) * cl(1 - t / D), m = mauCua(L, p, 1) })
end

local function them(ra, o)
	if o.a and o.a <= .01 then return end
	ra.n = ra.n + 1
	ra[ra.n] = o
end

function M.ve(ct, t, p0, seed0)
	local p, seed = p0 or {}, seed0 or 1
	local ra = { n = 0, them = them }
	local D = p.dai or ct.dai
	if t < 0 or t > D then return ra end
	for j = 1, #ct.lop do
		local L = ct.lop[j]
		local dd = D - (L.t0 or 0)
		if L.het0 then dd = min(dd, L.het0) end
		local tt = t - (L.t0 or 0)
		if tt >= 0 and tt <= dd then LOI[L[1]](L, tt, p, seed + j * 101, ra, dd) end
	end
	local co = p.co or 1
	for i = 1, ra.n do
		local o = ra[i]
		if o.k == "sp" or o.k == "nam" or o.k == "doan" or o.k == "chu" then
			if o.w then o.w = o.w * co end
			if o.c then o.c = o.c * co end
			if not p.den then -- có đích thật thì giữ nguyên toạ độ, chỉ phóng cỡ
				o.x = o.x * co
				o.y = o.y * co
				o.z = o.z * co
				if o.x2 then
					o.x2 = o.x2 * co
					o.y2 = o.y2 * co
					o.z2 = o.z2 * co
				end
			end
		end
	end
	return ra
end
M.LOI = LOI
return M
