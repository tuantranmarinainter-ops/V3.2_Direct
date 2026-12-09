--!nocheck
-- studio.luau — đầu ra Roblox (CHƯA CHẠY TRONG STUDIO; mới chạy với đối tượng giả). Nhận danh sách nét của loi.luau, đặt vào BỂ đối tượng.
--   local S = require(studio)(loi, bang, hinh, ATLAS, cha)      ATLAS = { "rbxassetid://…" × 6 }
--   S.khung(ds, giay, cam)   ds = dòng gọi của shot: { ma=, tu=, neo=Vector3|Part|Attachment, den=, seed=, co=, mau=, chu=, dai=, trai= }
--   S.an()                   tắt hết, trả vật / máy / màu về như cũ. Thứ tự mỗi khung: S.an() → M.xem → M.may → S.khung
return function(loi, bang, hinh, ATLAS, cha)
	local S = {}
	local rad = math.pi / 180
	local V3, UD, C3 = Vector3.new, UDim2.fromScale, Color3.fromRGB
	local F = Instance.new("Folder")
	F.Name = "VFX_Kho"
	F.Archivable = false
	F.Parent = cha
	local BE, DUNG = { sp = {}, nam = {}, man = {}, den = {} }, { sp = 0, nam = 0, man = 0, den = 0 }
	local MUON = {}
	local tong = 0
	local CC, BL = nil, nil

	local function phan(ten)
		local p = Instance.new("Part")
		p.Name = ten
		p.Anchored = true
		p.CanCollide = false
		p.CanQuery = false
		p.CanTouch = false
		p.CastShadow = false
		p.Transparency = 1
		p.Size = V3(.05, .05, .05)
		p.Parent = F
		tong = tong + 1
		return p
	end
	local function ruot(p, g, x) -- mỗi mặt có 1 ảnh + 1 chữ, bật cái nào dùng cái đó
		g.LightInfluence = 0
		g.Brightness = 1
		g.ClipsDescendants = false
		g.Parent = p
		local i = Instance.new("ImageLabel")
		i.BackgroundTransparency = 1
		i.AnchorPoint = Vector2.new(.5, .5)
		i.Position = UD(.5, .5)
		i.Parent = g
		local c = Instance.new("TextLabel")
		c.BackgroundTransparency = 1
		c.AnchorPoint = Vector2.new(.5, .5)
		c.Position = UD(.5, .5)
		c.Size = UD(1, 1)
		c.TextScaled = true
		c.FontFace = Font.new("rbxasset://fonts/families/Montserrat.json", Enum.FontWeight.Heavy)
		c.Parent = g
		local s = Instance.new("UIStroke")
		s.Color = C3(27, 20, 36)
		s.Thickness = 5
		s.Parent = c
		return { p = p, g = g, i = i, c = c, s = s }
	end
	local TAO = {}
	TAO.sp = function() local x = ruot(phan("sp"), Instance.new("BillboardGui")) x.g.StudsOffset = Vector3.new(0, 0, 1.2) return x end
	TAO.nam = function()
		local g = Instance.new("SurfaceGui")
		g.Face = Enum.NormalId.Top
		g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		g.CanvasSize = Vector2.new(256, 256)
		return ruot(phan("nam"), g)
	end
	-- ảnh màn hình = billboard sát trước máy quay (không phụ thuộc CoreGui, nên ảnh chụp lẫn video đều có)
	TAO.man = function()
		local x = TAO.sp()
		x.g.AlwaysOnTop = true x.g.StudsOffset = Vector3.zero
		return x
	end
	TAO.den = function()
		local l = Instance.new("PointLight")
		l.Shadows = false
		local p = phan("den")
		l.Parent = p
		return { p = p, g = l }
	end
	local function lay(k)
		DUNG[k] = DUNG[k] + 1
		local x = BE[k][DUNG[k]]
		if not x then
			x = TAO[k]()
			BE[k][DUNG[k]] = x
		end
		x.g.Enabled = true
		return x
	end
	local function dat(x, o, w, c, q) -- đặt LẠI ĐỦ thuộc tính mỗi khung (không dính khung trước)
		local la = o.chu ~= nil
		x.i.Visible = not la
		x.c.Visible = la
		if la then
			x.c.Text = o.chu
			x.c.TextColor3 = C3(o.m[1], o.m[2], o.m[3])
			x.c.TextTransparency = 1 - o.a
			x.s.Transparency = (o.m[1] + o.m[2] + o.m[3] > 180) and 1 - o.a or 1
			x.c.Rotation = q
			return 0
		end
		local h = hinh[o.h]
		if not h then error("VFX: không có hình " .. tostring(o.h)) end
		x.i.Image = ATLAS[h[1]]
		x.i.ImageRectOffset = Vector2.new(h[2], h[3])
		x.i.ImageRectSize = Vector2.new(250, 250)
		x.i.ImageColor3 = C3(o.m[1], o.m[2], o.m[3])
		x.i.ImageTransparency = 1 - o.a
		x.i.Rotation = q
		local to = math.max(w, c, .001)
		x.i.Size = UD(w / to, c / to)
		return to
	end
	local function coChu(o, k) return UD(o.c * k * .62 * math.max(1, utf8.len(o.day or o.chu)), o.c * k * 1.3) end
	local function muon(o, ten, v)
		MUON[#MUON + 1] = { o, ten, o[ten] }
		o[ten] = v
	end
	local function tra() -- trả theo thứ tự ngược
		for j = 0, #MUON - 1 do
			local x = MUON[#MUON - j]
			x[1][x[2]] = x[3]
		end
		MUON = {}
	end
	local function diem(v) -- Vector3 | Attachment | Part → toạ độ
		if typeof(v) == "Vector3" then return v end
		if v:IsA("Attachment") then return v.WorldPosition end
		return v.Position
	end

	function S.khung(ds, giay, cam)
		tra()
		for k, _ in pairs(DUNG) do DUNG[k] = 0 end
		local R0, U0, B0 = cam.CFrame.RightVector, cam.CFrame.UpVector, cam.CFrame.LookVector
		local MAN, nMan = {}, 0
		local may = { x = 0, y = 0, q = 0, zoom = 1 }
		local mau = { sang = 0, tp = 0, bh = 0, mo = 0, m = { 255, 255, 255 }, co = false }
		local bl = math.max(.001, math.sqrt(B0.X * B0.X + B0.Z * B0.Z))
		local bx, bz = -B0.X / bl, -B0.Z / bl
		for j = 1, #ds do
			local d = ds[j]
			local ct = bang.B[d.ma]
			if not ct then error("VFX: không có mã " .. tostring(d.ma)) end
			local goc = cam.CFrame.Position
			if d.neo then goc = diem(d.neo) end
			local dau = d.trai and -1 or 1
			local p = { co = d.co, mau = d.mau, dai = d.dai, chu = d.chu, so0 = d.so0, so1 = d.so1, huong = d.huong, luong = d.luong }
			if d.den then
				local e = diem(d.den)
				local ex, ey, ez = e.X - goc.X, e.Y - goc.Y, e.Z - goc.Z
				p.den = { ex * R0.X + ez * R0.Z, ey, ex * bx + ez * bz }
				dau = 1
			end
			-- trục: x = phải của máy, y = lên của thế giới, z = về phía máy
			local W = function(x, y, z)
				return V3(goc.X + R0.X * x * dau + bx * z, goc.Y + y, goc.Z + R0.Z * x * dau + bz * z)
			end
			local L = loi.ve(ct, giay - d.tu, p, d.seed or 1)
			for i = 1, L.n do
				local o = L[i]
				if o.k == "sp" or o.k == "chu" then
					local x = lay("sp")
					x.p.Position = W(o.x, o.y, o.z)
					local to = dat(x, o, o.w or o.c, o.c, (o.q or 0) * dau)
					x.g.Size = o.chu and coChu(o, 1) or UD(to, to)
				elseif o.k == "doan" then
					local a, b = W(o.x, o.y, o.z), W(o.x2, o.y2, o.z2)
					local ex, ey, ez = b.X - a.X, b.Y - a.Y, b.Z - a.Z
					local px = ex * R0.X + ey * R0.Y + ez * R0.Z
					local py = ex * U0.X + ey * U0.Y + ez * U0.Z
					local x = lay("sp")
					x.p.Position = V3((a.X + b.X) / 2, (a.Y + b.Y) / 2, (a.Z + b.Z) / 2)
					local to = dat(x, o, math.sqrt(px * px + py * py) + o.w * .3, o.w, -math.atan2(py, px) / rad)
					x.g.Size = UD(to, to)
				elseif o.k == "nam" then
					local x = lay("nam")
					local to = dat(x, o, o.w, o.c, o.q or 0)
					x.p.Size = V3(math.max(.05, to), .05, math.max(.05, to))
					x.p.Position = W(o.x, o.y + .04, o.z)
				elseif o.k == "man" or o.k == "manchu" then
					nMan = nMan + 1
					MAN[nMan] = o
				elseif o.k == "den" then
					local x = lay("den")
					x.g.Enabled = o.sang > .01
					x.g.Brightness = o.sang
					x.g.Range = o.tam
					x.g.Color = C3(o.m[1], o.m[2], o.m[3])
					x.p.Position = W(o.x, o.y, o.z)
				elseif o.k == "may" then
					may.x = may.x + o.x
					may.y = may.y + o.y
					may.q = may.q + o.q
					may.zoom = may.zoom * o.zoom
				elseif o.k == "mau" then
					mau.co = true
					mau.sang = mau.sang + o.sang
					mau.tp = mau.tp + o.tp
					mau.bh = mau.bh + o.bh
					mau.mo = math.max(mau.mo, o.mo)
					mau.m = { mau.m[1] * o.m[1] / 255, mau.m[2] * o.m[2] / 255, mau.m[3] * o.m[3] / 255 }
				elseif o.k == "vat" and d.neo and typeof(d.neo) ~= "Vector3" and d.neo:IsA("BasePart") then
					local v = d.neo
					muon(v, "CFrame", v.CFrame:ToWorldSpace(CFrame.new(o.x, o.y, 0)):ToWorldSpace(CFrame.Angles(0, 0, o.q * rad)))
					if o.sx ~= 1 or o.sy ~= 1 then muon(v, "Size", V3(math.max(.05, v.Size.X * o.sx), math.max(.05, v.Size.Y * o.sy), math.max(.05, v.Size.Z * o.sx))) end
					if o.an > 0 then muon(v, "Transparency", 1 - (1 - v.Transparency) * (1 - o.an)) end
					if o.loe > 0 then muon(v, "Color", v.Color:Lerp(C3(255, 255, 255), o.loe)) end
				end
			end
		end
		if mau.co and not CC then
			CC = Instance.new("ColorCorrectionEffect")
			BL = Instance.new("BlurEffect")
			CC.Archivable = false
			BL.Archivable = false
			CC.Parent = game:GetService("Lighting")
			BL.Parent = game:GetService("Lighting")
		end
		if CC then
			CC.Enabled = mau.co
			BL.Enabled = mau.mo > 0
			CC.Brightness = mau.sang
			CC.Contrast = mau.tp
			CC.Saturation = mau.bh
			CC.TintColor = C3(mau.m[1], mau.m[2], mau.m[3])
			BL.Size = mau.mo * 3
		end
		if may.x ~= 0 or may.y ~= 0 or may.q ~= 0 or may.zoom ~= 1 then
			muon(cam, "CFrame", cam.CFrame:ToWorldSpace(CFrame.new(may.x, may.y, 0)):ToWorldSpace(CFrame.Angles(0, 0, may.q * rad)))
			muon(cam, "FieldOfView", math.max(5, 2 * math.atan2(math.tan(cam.FieldOfView * rad / 2) / may.zoom, 1) / rad))
		end
		-- lớp màn hình đặt SAU khi máy đã lệch, nên dính chặt khung hình
		local c, R, U, B = cam.CFrame.Position, cam.CFrame.RightVector, cam.CFrame.UpVector, cam.CFrame.LookVector
		for i = 1, nMan do
			local o = MAN[i]
			local x = lay("man")
			local xa = 4 - i * .01
			local cao = 2 * xa * math.tan(cam.FieldOfView * rad / 2)
			local X, Y = o.x * cao, o.y * cao
			x.p.Position = V3(c.X + B.X * xa + R.X * X + U.X * Y, c.Y + B.Y * xa + R.Y * X + U.Y * Y, c.Z + B.Z * xa + R.Z * X + U.Z * Y)
			local to = dat(x, o, (o.w or o.c) * cao, o.c * cao, o.q or 0)
			x.g.Size = o.chu and coChu(o, cao) or UD(to, to)
		end
		for k, n in pairs(DUNG) do
			for i = n + 1, #BE[k] do BE[k][i].g.Enabled = false end
		end
		return { sp = DUNG.sp, nam = DUNG.nam, man = DUNG.man, den = DUNG.den, part = tong, muon = #MUON }
	end
	function S.an()
		tra()
		for k, _ in pairs(DUNG) do
			for i = 1, #BE[k] do BE[k][i].g.Enabled = false end
		end
		if CC then
			CC.Enabled = false
			BL.Enabled = false
		end
	end
	return S
end
