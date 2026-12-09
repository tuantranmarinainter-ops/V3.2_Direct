-- KhoVfx: phát kho hạt theo THỜI GIAN PHIM. Viết bằng phần chung của Luau và Lua 5.1 để thử được ngoài Studio.
-- KhoVfx(kho, tim): kho = bảng giải từ kho.json (kho.id = {khoá = "rbxassetid://..."} của ảnh đã tải); tim(vao) trả CFrame của neo, nil nếu chưa có.
-- Dòng dữ liệu: {tu = 12.4, ma = "bui_nga", vao = "NhanVat.Head", co = 1, manh = 1, mau = "#ff0000", dai = 2, san = true, qua_cat = true, dich = "X.Head"}
return function(kho, tim)
	local K = {ds = {}, toc = 1, loi = {}, nghieng = 0}   -- nghieng: độ cộng vào Rotation khi quay dọc (camera lăn 90 độ), dấu theo phép thử 13
	local goc, song, tTruoc, shotTruoc = nil, {}, nil, nil
	local function mauCua(h, ep)
		local c = Color3.fromHex(h)
		if not ep then return c end
		local m, s = Color3.fromHex(ep), math.max(c.R, c.G, c.B)
		return Color3.new(m.R * s, m.G * s, m.B * s)
	end
	local TEN = {Shape = "ParticleEmitterShape", ShapeStyle = "ParticleEmitterShapeStyle", ShapeInOut = "ParticleEmitterShapeInOut", Orientation = "ParticleOrientation",
		FlipbookLayout = "ParticleFlipbookLayout", FlipbookMode = "ParticleFlipbookMode", TextureMode = "TextureMode", EmissionDirection = "NormalId", Face = "NormalId"}
	local NHAN = {Size = 1, Speed = 1, Acceleration = 1, Width0 = 1, Width1 = 1, Range = 1, CurveSize0 = 1, CurveSize1 = 1}   -- nhân theo cỡ
	-- ảnh chưa tải lên thì dùng ảnh dự phòng có sẵn; lưới flipbook đi theo ảnh thật dùng
	function K.anh(k)
		local t = kho.texture[k]
		if t.uri:sub(1, 3) ~= "up:" then return t.uri, t.luoi end
		if kho.id and kho.id[k] then return kho.id[k], t.luoi end
		return K.anh(t.du_phong)
	end
	local function ep(k, v, r, loai)
		local co = NHAN[k] and (r.co or 1) or 1
		if TEN[k] then return Enum[TEN[k]][v] end
		if k == "Color" then
			if type(v) == "string" then return mauCua(v, r.mau) end
			local a = {} for i, p in ipairs(v) do a[i] = ColorSequenceKeypoint.new(p[1], mauCua(p[2], r.mau)) end
			return ColorSequence.new(a)
		end
		if type(v) ~= "table" then return type(v) == "number" and v * co or v end
		if type(v[1]) == "table" then
			local a = {} for i, p in ipairs(v) do a[i] = NumberSequenceKeypoint.new(p[1], p[2] * co) end
			return NumberSequence.new(a)
		end
		if k == "Acceleration" then return Vector3.new(v[1] * co, v[2] * co, v[3] * co) end
		if k == "SpreadAngle" then return Vector2.new(v[1], v[2]) end
		return NumberRange.new(v[1] * co, v[2] * co)
	end
	local function gan(x, l, r)
		local uri, luoi
		if l.props.Texture then uri, luoi = K.anh(l.props.Texture) end
		for k, v in pairs(l.props) do
			local bo = k == "Texture" or (k:sub(1, 8) == "Flipbook" and luoi == 1)
			if k == "FlipbookLayout" then v = "Grid" .. luoi .. "x" .. luoi end
			if not bo then
				local ok, e = pcall(function() x[k] = ep(k, v, r, l.loai) end)
				if not ok then table.insert(K.loi, r.ma .. "." .. k .. ": " .. tostring(e)) end
			end
		end
		if K.nghieng ~= 0 and l.loai == "emitter" and l.props.Orientation == "FacingCamera" then
			x.Rotation = NumberRange.new(l.props.Rotation[1] + K.nghieng, l.props.Rotation[2] + K.nghieng)
		end
		if uri then x.Texture = uri end
		if l.loai == "emitter" and luoi > 1 and not l.props.FlipbookLayout then
			x.FlipbookLayout = Enum.ParticleFlipbookLayout["Grid" .. luoi .. "x" .. luoi]
		end
	end
	local function phan(cha, cf, kich)
		local p = Instance.new("Part")
		p.Anchored, p.CanCollide, p.CanQuery, p.CanTouch, p.CastShadow, p.Transparency = true, false, false, false, false, 1
		p.Size, p.CFrame, p.Archivable, p.Parent = kich, cf, false, cha
		return p
	end
	local function att(cha, x, y, z)
		local a = Instance.new("Attachment")
		a.Position, a.Parent = Vector3.new(x, y, z), cha
		return a
	end
	local function boMa(h) for _, x in ipairs(h.tra) do x:Destroy() end end
	local function dai(l, r) return l.dai and (l.n and l.dai or (r.dai or l.dai)) or 0 end
	local function duong(k, u, t)
		if k == "tat" then return 1 - u elseif k == "len" then return u
		elseif k == "nhay" then return .75 + .25 * math.sin(t * 31) * math.sin(t * 17)
		elseif k == "chop" then return (math.sin(math.floor(t * 18) * 91.7) % 1) > .4 and 1 or .1
		elseif k == "tho" then return .6 + .4 * math.sin(t * 6)
		elseif k == "nhip" then return t % .4 < .2 and 1 or 0 elseif k == "nhip2" then return t % .4 < .2 and 0 or 1 end
		return 1
	end
	local function dung1(r)   -- dựng thực thể của một dòng, chưa phát
		local e, cf = kho.hieu_ung[r.ma], tim(r.vao)
		if not e then table.insert(K.loi, "không có mã " .. tostring(r.ma)) return nil end
		if not cf then if not r.bao_ then r.bao_ = true table.insert(K.loi, "không thấy neo " .. tostring(r.vao)) end return nil end
		local co = r.co or 1
		local h = {r = r, lop = {}, tra = {}, cf = cf}
		h.chu = phan(goc, cf, Vector3.new(.1, .1, .1)) table.insert(h.tra, h.chu)
		for i, l in ipairs(e.lop) do
			local q = {l = l, te = (r.san and not l.n) and r.tu - 2.5 or r.tu + l.tre, het = 0}
			q.het = r.tu + l.tre + dai(l, r)
			local o = l.lech or {0, 0, 0}
			if l.loai == "emitter" then
				local cha
				if l.hop then
					q.off = CFrame.new(o[1] * co, o[2] * co, o[3] * co)
					q.phan = phan(goc, cf * q.off, Vector3.new(l.hop[1] * co, l.hop[2] * co, l.hop[3] * co))
					cha = q.phan table.insert(h.tra, cha)
				else cha = att(h.chu, o[1] * co, o[2] * co, o[3] * co) end
				local x = Instance.new("ParticleEmitter")
				x.Enabled = false gan(x, l, r)
				if not l.n then x.Rate = l.props.Rate * (r.manh or 1) end
				x.TimeScale = K.toc x.Parent = cha q.x = x
			elseif l.loai == "den" then
				local x = Instance.new(l.lop)
				gan(x, l, r) x.Enabled = false x.Parent = att(h.chu, o[1] * co, o[2] * co, o[3] * co) q.x = x
			elseif l.loai == "trail" then
				local x = Instance.new("Trail")
				gan(x, l, r) x.Enabled = false
				x.Attachment0, x.Attachment1 = att(h.chu, l.a0[1] * co, l.a0[2] * co, l.a0[3] * co), att(h.chu, l.a1[1] * co, l.a1[2] * co, l.a1[3] * co)
				x.Lifetime = l.props.Lifetime / K.toc x.Parent = h.chu q.x = x
			else   -- beam: có rung thì chia 6 khúc, mỗi khúc một Beam
				local n = (l.rung or 0) > 0 and 6 or 1
				q.a, q.b = {}, {}
				for j = 0, n do q.a[j] = att(h.chu, 0, 0, 0) end
				for j = 1, n do
					local x = Instance.new("Beam")
					gan(x, l, r) x.Enabled = false
					x.Attachment0, x.Attachment1, x.Parent = q.a[j - 1], q.a[j], h.chu
					local w0, w1 = l.props.Width0 * co, l.props.Width1 * co
					x.Width0, x.Width1 = w0 + (w1 - w0) * (j - 1) / n, w0 + (w1 - w0) * j / n
					q.b[j] = x
				end
			end
			h.lop[i] = q
		end
		return h
	end
	-- phần hàm thuần của t: đèn và beam
	local function thuan(h, q, t)
		local l, r, co = q.l, h.r, h.r.co or 1
		local bat = t >= q.te and t < q.het
		if l.loai == "den" then
			q.x.Enabled = bat
			if bat then q.x.Brightness = l.props.Brightness * (r.manh or 1) * duong(l.duong, (t - q.te) / math.max(q.het - q.te, .01), t) end
		elseif l.loai == "beam" then
			local A, B = l.tu, l.den
			if bat then
				if type(B) == "string" then
					local c = r.dich and tim(r.dich)
					local p = c and h.chu.CFrame:PointToObjectSpace(c.Position)
					B = p and {p.X / co, p.Y / co, p.Z / co} or {5, 2, 1}
				end
				local n, buoc = #q.b, math.floor(t * 14)
				for j = 0, n do
					local f, g = j / n, (j > 0 and j < n) and l.rung or 0
					local function nh(k) return ((math.sin(buoc * 12.9898 + j * 78.233 + k * 37.719) * 43758.5453) % 1 * 2 - 1) * g end
					q.a[j].Position = Vector3.new((A[1] + (B[1] - A[1]) * f + nh(1)) * co, (A[2] + (B[2] - A[2]) * f + nh(2) * .5) * co, (A[3] + (B[3] - A[3]) * f + nh(3) * .3) * co)
				end
			end
			for _, x in ipairs(q.b) do x.Enabled = bat end
		end
	end
	local function lam(h, t0, t1)   -- phát phần nằm trong (t0, t1]
		local cf = tim(h.r.vao)
		if cf and cf ~= h.cf then h.chu.CFrame = cf h.cf = cf end
		for _, q in ipairs(h.lop) do
			if q.phan then q.phan.CFrame = h.cf * q.off end
			if q.l.loai == "emitter" then
				if q.l.n then
					if t0 < q.te and q.te <= t1 then q.x:Emit(math.max(1, math.floor(q.l.n * (h.r.manh or 1) + .5))) end
				else local e = math.min(t1, q.het) if e >= q.te then local n = math.floor((e - q.te) * q.x.Rate + 1e-6) + 1 if n > (q.da or 0) then q.x:Emit(n - (q.da or 0)) q.da = n end end end
			elseif q.l.loai == "trail" then
				if q.choi then q.choi = false else q.x.Enabled = t1 >= q.te and t1 < q.het end
			else thuan(h, q, t1) end
		end
	end
	local function xoa(h)
		for _, q in ipairs(h.lop) do
			if q.l.loai == "emitter" then q.x.Enabled = false q.x:Clear() elseif q.l.loai == "trail" then q.x.Enabled = false q.x:Clear() q.choi = true end
		end
	end
	local function datToc(v)
		if v == K.toc then return end
		K.toc = v
		for _, h in pairs(song) do
			for _, q in ipairs(h.lop) do
				if q.l.loai == "emitter" then q.x.TimeScale = v
				elseif q.l.loai == "trail" and v > 0 then q.x.Lifetime = math.min(20, q.l.props.Lifetime / v) end
			end
		end
	end
	local function hetDong(r)
		if not r.het_ then
			local d = 0
			for _, l in ipairs(kho.hieu_ung[r.ma].lop) do
				local L = l.props.Lifetime
				d = math.max(d, l.tre + dai(l, r) + (type(L) == "table" and L[2] or L or 0))
			end
			r.het_ = r.tu + d
		end
		return r.het_
	end
	-- một nhịp theo thời gian phim tv. shot = {t0, t1}. toc = tốc độ thật của phim (quay 12 khung video mỗi khung phim thì 2/12).
	-- TRONG khoảng chờ 2,5 s trước S0, tv < shot.t0: chỉ dòng qua_cat và dòng san chạy, nên vào shot là hạt đã đầy.
	function K.nhip(tv, shot, toc)
		if not goc then goc = Instance.new("Folder") goc.Name = "VFX_TAM" goc.Archivable = false goc.Parent = workspace end
		datToc(toc or 1)
		local khac = shotTruoc ~= nil and (shotTruoc.t0 ~= shot.t0 or shotTruoc.t1 ~= shot.t1)
		local nhay = tTruoc == nil or tv < tTruoc or tv - tTruoc > .25
		for k, h in pairs(song) do
			if (khac or nhay) and not (h.r.qua_cat and not nhay) then boMa(h) song[k] = nil
			elseif tv > hetDong(h.r) + .1 then boMa(h) song[k] = nil end
		end
		local t0 = nhay and tv - 1e-4 or tTruoc
		if nhay and tv <= shot.t0 + 1e-3 then t0 = math.min(t0, tv - 1e-4) end
		for k, r in ipairs(K.ds) do
			if kho.hieu_ung[r.ma] then
				local cung = r.tu >= shot.t0 - 1e-3 and r.tu < shot.t1 - 1e-3
				local bd = r.san and r.tu - 2.5 or r.tu
				if (cung or r.qua_cat) and tv >= bd - .1 and tv <= hetDong(r) and not song[k] then
					song[k] = dung1(r)   -- dựng sớm 0,1 s để Emit không rơi vào khung vừa tạo
					if song[k] then xoa(song[k]) end
				end
				if song[k] then lam(song[k], (khac and not r.qua_cat) and math.min(t0, r.tu - 1e-4) or t0, tv) end
			elseif not r.bao_ then r.bao_ = true table.insert(K.loi, "không có mã " .. tostring(r.ma)) end
		end
		tTruoc, shotTruoc = tv, shot
	end
	-- thời gian ảo lúc quay: i = khung phim đang giữ, v = khung video, S0 = khung video đầu của khung phim i (sau phần chờ)
	function K.gioQuay(o, i, v, S0)
		local t = (o.tu + i) / 30
		if v < S0[i] then return t - (S0[i] - v) / 60, 1 end
		return t + math.min((v - S0[i]) / (30 * o.buoc), 1 / 30), 2 / o.buoc
	end
	-- tua tay, ảnh tĩnh: phát lại thật 2,5 s trước t rồi đứng hình. Gọi K.duoi(dt) mỗi Heartbeat tới khi trả true.
	function K.tua(t, shot)
		K.dung() K.dichT, K.ao, K.shotT = t, math.max(t - 2.5, shot.t0 - 1e-3), shot
		for _, r in ipairs(K.ds) do if r.san or r.qua_cat then K.ao = t - 2.5 end end
	end
	function K.duoi(dt)
		if not K.dichT then return true end
		K.ao = math.min(K.ao + math.min(dt, .1), K.dichT)
		K.nhip(K.ao, K.shotT, 1)
		if K.ao >= K.dichT then K.dichT = nil datToc(0) return true end
		return false
	end
	function K.dung()
		for k, h in pairs(song) do boMa(h) song[k] = nil end
		if goc then goc:Destroy() goc = nil end
		tTruoc, shotTruoc, K.dichT, K.toc = nil, nil, nil, 1
	end
	return K
end
