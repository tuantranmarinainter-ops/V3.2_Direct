--[[ T9 Bóng bay · bóng, dây dắt, đạo cụ theo t (tất định: chỉ phụ thuộc t và tư thế vai lúc đó).
  local B = _G.DF_NAP("tap_bong_bay_di/di/bong.luau"); B.nap(goc, shot, vai)
  mỗi khung: E.dat(t); B.dat(t)
shot.bong[i] = {vai, tu, den, ben "P"|"T", xam_tu?, bay?, nhe?, moc?, so?}
  moc: bóng mọc (to dần 0,5 s từ tu) · xam_tu: hoá xám 0,6 s (âm = xám từ đầu) · bay: dây tách, bóng vút lên · nhe: nảy cao, nhẹ tênh · so: số quả (chùm)
shot.day[i] = {bong = chỉ số, toi = vai, tu, den}: dây từ bóng sang cổ người kia (võng một chút)
shot.do_cu[i] = {ten, vai, tu, den, loai "but"|"sach", trao? = {vai_nhan, tu}}: cầm ở tay phải; có trao thì từ giây tu nằm giữa tay hai vai (T11)
]]
local B = {}
local V, CF = Vector3.new, CFrame.new
local TRANG, XAM = Color3.fromRGB(250, 250, 246), Color3.fromRGB(118, 118, 124)
local DAY_MAU = Color3.fromRGB(214, 58, 58)
local DAY_XAM = Color3.fromRGB(70, 70, 78)
local S, goc_bong, VAI

local function part(ten, size, mau, hinh, vl)
	local p = Instance.new("Part") p.Name = ten p.Size = size p.Color = mau p.Anchored = true p.CanCollide = false p.CanTouch = false p.CanQuery = false
	p.Material = vl or Enum.Material.SmoothPlastic p.CastShadow = true
	if hinh then p.Shape = hinh end
	p.Parent = goc_bong
	return p
end
local function an(p) p.CFrame = CF(0, -1000, 0) end
local function noi(p, a, b, day)
	local d = (b - a).Magnitude
	if d < 1e-3 then an(p) return end
	p.Size = V(day, day, d) p.CFrame = CF((a + b) / 2, b)
end
local function dau_tay(m, n)
	local a = m[n == "L" and "Left Arm" or "Right Arm"]
	return (a.CFrame * CF(0, -a.Size.Y / 2 + .15, 0)).Position
end
local function ss(x) x = math.clamp(x, 0, 1) return x * x * (3 - 2 * x) end
local function lerp(a, b, x) return a + (b - a) * x end

function B.nap(goc, shot, vai)
	S, VAI = shot, vai
	local cu = goc:FindFirstChild("BongBay") if cu then cu:Destroy() end
	goc_bong = Instance.new("Folder") goc_bong.Name = "BongBay" goc_bong.Parent = goc
	for i, b in S.bong do
		b._qua = {}
		for k = 1, (b.so or 1) do
			local q = part(("Bong%d_%d"):format(i, k), V(2.2, 2.6, 2.2), TRANG, Enum.PartType.Ball, Enum.Material.SmoothPlastic)
			q.Reflectance = .05
			local m = Instance.new("SpecialMesh") m.MeshType = Enum.MeshType.Sphere m.Parent = q
			local nut = part(("Nut%d_%d"):format(i, k), V(.3, .3, .3), TRANG, Enum.PartType.Ball)
			local d = part(("Day%d_%d"):format(i, k), V(.05, .05, 1), DAY_MAU)
			local d2 = part(("DayTay%d_%d"):format(i, k), V(.05, .05, 1), DAY_MAU) -- T11: đoạn dây từ tay nắm lên bóng (khi b.keo)
			local d3 = part(("DayTayB%d_%d"):format(i, k), V(.05, .05, 1), DAY_MAU)
			table.insert(b._qua, { q = q, m = m, nut = nut, d = d, d2 = d2, d3 = d3 })
		end
	end
	for i, d in S.day do
		d._p = { part("Dat" .. i .. "a", V(.06, .06, 1), DAY_MAU), part("Dat" .. i .. "b", V(.06, .06, 1), DAY_MAU) }
	end
	for i, d in S.do_cu do
		if d.loai == "but" then d._p = part("But" .. i, V(.25, .25, 1.4), Color3.fromRGB(30, 120, 255), nil, Enum.Material.Neon) -- T11 vòng 1: bút to + sáng để đọc ra ở cỡ trung đôi
		else d._p = part("Sach" .. i, V(1.6, .35, 2.0), Color3.fromRGB(200, 60, 50), nil, Enum.Material.Plastic) end
	end
	B.an_het()
	return true
end

function B.an_het()
	for _, p in goc_bong:GetChildren() do an(p) end
end

-- vị trí gốc dây (trên vai) và bóng của quả k trong chùm, tại t
local function vi_tri(b, k, t)
	local m = VAI[b.vai]
	local to = m.Torso.CFrame
	local ben = b.ben == "T" and -1 or 1
	local vai_p = (to * CF(ben * .75, .9, .1)).Position
	local xam = 0
	if b.xam_tu then xam = b.xam_tu < 0 and 1 or ss((t - b.xam_tu) / .6) end
	local co = 1
	if b.moc then co = ss((t - b.tu) / .5) end
	local n = b.so or 1
	local dx, dz, dy = 0, 0, 0
	if n > 1 then
		local hang = math.ceil(math.sqrt(n))
		local i = k - 1
		dx = ((i % hang) - (hang - 1) / 2) * 1.5
		dz = (math.floor(i / hang) - (math.ceil(n / hang) - 1) / 2) * 1.5
		dy = ((i * 37) % 7) * .12
	end
	local pha = (t + k * .7 + #b.vai) * (b.nhe and 5 or 1.6)
	local cao_trang = b.nhe and (5.6 + .55 * math.sin(pha)) or (5 + .25 * math.sin(pha))
	local cao = lerp(cao_trang, b.cao_xam or 2.4, xam) + dy -- T14: cao_xam (S07–S08 bóng xám cao hơn đầu B, tay kéo dây không che mặt)
	local lui = lerp(.3, .9, xam)
	local ngang = to.RightVector * (ben * lerp(.6, 1.2, xam) + dx) - to.LookVector * (lui + dz)
	local lac = V(math.sin(pha * .8) * .25 * (1 - xam), 0, math.cos(pha * .6) * .2 * (1 - xam))
	local bp = vai_p + V(0, cao, 0) + ngang + lac
	if b.bay and t >= b.bay then
		local u = t - b.bay
		bp = bp + V(.6 * u, 3 * u + 7 * u * u, -.3 * u)
		vai_p = bp - V(0, 3.2, 0)
	end
	return vai_p, bp, xam, co
end

function B.dat(t)
	for _, b in S.bong do
		local hien = t >= b.tu and t < b.den and VAI[b.vai] ~= nil
		for k, o in b._qua do
			if not hien then an(o.q) an(o.nut) an(o.d) an(o.d2) an(o.d3)
			else
				local g, p, xam, co = vi_tri(b, k, t)
				local mau = TRANG:Lerp(XAM, xam)
				o.q.Color = mau o.nut.Color = mau
				local c = math.max(co, .02)
				o.m.Scale = V(1, 1, 1) * (xam > .5 and 1.05 or 1)
				o.q.Size = V(2.2, 2.6, 2.2) * c
				o.q.CFrame = CF(p)
				local day_tren = p - V(0, 1.3 * c, 0)
				o.nut.CFrame = CF(day_tren - V(0, .1, 0))
				o.d.Color = DAY_MAU:Lerp(DAY_XAM, xam)
				local m = VAI[b.vai]
				if b.keo and t >= b.keo[1] and t < b.keo[2] and k == 1 then
					-- T11 kéo dây hai tay: dây đi vai -> chỗ hai tay nắm -> bóng
					local p1, p2 = dau_tay(m, "L"), dau_tay(m, "R")
					if p1.Y > p2.Y then p1, p2 = p2, p1 end -- dây: vai -> tay thấp -> tay cao -> bóng
					local w = .24 -- lần 3: dây dày hơn khi kéo cho đọc ra ở cỡ trung
					noi(o.d, g, p1, w) noi(o.d2, p1, p2, w) noi(o.d3, p2, day_tren, w)
					o.d2.Color = o.d.Color o.d3.Color = o.d.Color
				else
					noi(o.d, g, day_tren, .1 + .08 * xam) an(o.d2) an(o.d3)
				end
			end
		end
	end
	for _, d in S.day do
		local b = S.bong[d.bong]
		local hien = t >= d.tu and t < d.den and VAI[d.toi] and t >= b.tu and t < b.den
		if not hien then an(d._p[1]) an(d._p[2])
		else
			local g, p, xam = vi_tri(b, 1, t)
			d._p[1].Color = DAY_MAU:Lerp(DAY_XAM, xam) d._p[2].Color = d._p[1].Color
			local tren = g:Lerp(p - V(0, 1.3, 0), .5)
			local cs = (VAI[d.toi].Torso.CFrame * CF(0, .75, -.48)).Position
			local giua = tren:Lerp(cs, .5) - V(0, .6, 0)
			noi(d._p[1], tren, giua, .14) noi(d._p[2], giua, cs, .14)
		end
	end
	for _, d in S.do_cu do
		local m = VAI[d.vai]
		local mb = d.trao and VAI[d.trao[1]]
		if t >= d.tu and t < d.den and m and mb and t >= d.trao[2] then
			-- T11 trao: sách nằm giữa tay phải người trao và hai tay người nhận, dài theo hướng trao
			local pa = dau_tay(m, "R")
			local pb = (dau_tay(mb, "L") + dau_tay(mb, "R")) / 2
			local giua = (pa + pb) / 2
			local h = pb - pa
			h = V(h.X, 0, h.Z)
			if h.Magnitude < 1e-3 then h = m.Torso.CFrame.LookVector end
			d._p.Size = V(1.6, .35, math.clamp(h.Magnitude + .3, .8, 2.0)) -- tay hai người ở đúng hai mép sách
			d._p.CFrame = CF(giua, giua + h.Unit)
		elseif t >= d.tu and t < d.den and m then
			d._p.Size = d.loai == "sach" and V(1.6, .35, 2.0) or d._p.Size
			local tay = m["Right Arm"].CFrame
			if d.loai == "but" then d._p.CFrame = tay * CF(0, -1.0, -.25) * CFrame.Angles(.4, 0, 0)
			else d._p.CFrame = tay * CF(0, -1.05, -.35) end
		else an(d._p) end
	end
end

return B
