--[[ T14 (thử 5) · máy đo ĐỘ MƯỢT và BỐ CỤC 9:16 cho phim_khung (V3.2_Di). Chỉ đọc, không sửa phim.
  local DK = _G.DF_NAP("tools/v32di/do_khung.luau")
  DK.muot(E, {fps = 24, nguong_khop = 9, nguong_may = 1.5})  -> bảng chỗ giật + chuỗi tóm tắt
  DK.bo_cuc(E, {mau = {.1, .5, .9}})                        -> bảng từng shot + chuỗi tóm tắt + đề xuất sửa máy
Khung 9:16 = dải giữa viewport, cao bằng viewport (khớp crop của chup_nhanh: 653x1161 giữa 2002x1161).
ĐỘ MƯỢT
  - khớp: mỗi khối (đầu, tay, chân) đo góc quay SO VỚI THÂN mỗi khung (độ/khung) và GIA TỐC góc = |Δ(độ/khung)| giữa hai khung
    liền nhau. Giật = gia tốc > nguong_khop (độ/khung²). Khung đầu shot (cắt cảnh) không tính.
  - máy: đổi hướng (độ/khung) và dời (stud/khung) mỗi khung; giật = gia tốc hướng > nguong_may (độ/khung²) hoặc nhảy dời.
BỐ CỤC (theo B6_layout_shot.md: mặt 1/3 trên, cỡ đầu theo cỡ cảnh, không cắt khớp)
  - mặt chính = vai có đầu chiếu to nhất trong khung (đầu nằm trong khung).
  - mat_y = tâm mặt tính từ mép trên (0..1); đạt 0,25–0,40 (shot toàn: tâm mặt ≤ 0,45 hoặc bỏ qua nếu đầu < 3% cao).
  - dau = chiều cao đầu / chiều cao khung: cận 0,18–0,30 · cận đôi/trung 0,10–0,18 · toàn ≤ 0,11.
  - cắt khớp: mép dưới khung nằm trong ±3% cao khung quanh cổ, eo (đáy thân), gối (giữa chân), cổ chân (đáy chân) của mặt chính.
  - đầu chạm mép trên (đỉnh đầu < 0) ở shot không phải cận = lỗi.
]]
local DK = {}

local KHOI = { "Head", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

local function khung()
	local cam = workspace.CurrentCamera
	local vs = cam.ViewportSize
	local w = vs.Y * 9 / 16
	return cam, (vs.X - w) / 2, w, vs.Y
end

-- điểm thế giới -> (x, y) trong khung 9:16 (0..1), z>0 nếu trước máy
local function chieu(p)
	local cam, x0, w, h = khung()
	local v = cam:WorldToViewportPoint(p)
	return (v.X - x0) / w, v.Y / h, v.Z
end

local function goc_deg(a, b)
	local _, g = (a:Inverse() * b):ToAxisAngle()
	return math.deg(math.abs(g))
end

function DK.muot(E, o)
	o = o or {}
	local fps = o.fps or 24
	local ngk, ngm = o.nguong_khop or 9, o.nguong_may or 1.5
	local V = o.vai or (E.cfg and E.cfg.vai) or {}
	local cam = workspace.CurrentCamera
	local giat, so_khung = {}, 0
	for _, s in E.khuon.shot do
		local i0, i1 = math.ceil(s.t0 * fps - 1e-6), math.ceil(s.t1 * fps - 1e-6) - 1 -- đúng khung của shot (E.shot_tai: t >= t0)
		local truoc = {} -- [ten][khoi] = {cf, toc}
		local mc = nil -- {cf, toc_g, toc_d}
		for i = i0, i1 do
			local t = i / fps
			E.dat(t)
			so_khung += 1
			for ten in (s.vai or {}) do
				local m = V[ten]
				local th = m and m:FindFirstChild("Torso")
				if th then
					truoc[ten] = truoc[ten] or {}
					for _, kn in KHOI do
						local p = m:FindFirstChild(kn)
						if p then
							local cf = th.CFrame:ToObjectSpace(p.CFrame)
							local c = truoc[ten][kn]
							if c then
								local toc = goc_deg(c.cf, cf)
								if c.toc then
									local gt = math.abs(toc - c.toc)
									if gt > ngk then
										table.insert(giat, { shot = s.id, t = t, vai = ten, khoi = kn, gia_toc = gt, toc = toc })
									end
								end
								truoc[ten][kn] = { cf = cf, toc = toc }
							else
								truoc[ten][kn] = { cf = cf }
							end
						end
					end
				end
			end
			local cf = cam.CFrame
			if mc then
				local tg = goc_deg(mc.cf.Rotation, cf.Rotation)
				local td = (cf.Position - mc.cf.Position).Magnitude
				if mc.tg then
					local gg, gd = math.abs(tg - mc.tg), math.abs(td - mc.td)
					if gg > ngm or gd > .25 then
						table.insert(giat, { shot = s.id, t = t, vai = "MAY", khoi = gg > ngm and "huong" or "doi", gia_toc = math.max(gg, gd), toc = tg })
					end
				end
				mc = { cf = cf, tg = tg, td = td }
			else
				mc = { cf = cf }
			end
		end
	end
	-- gộp: mỗi (shot, vai, khoi) một dòng: số khung giật + nặng nhất
	local gop, thu_tu = {}, {}
	for _, g in giat do
		local k = g.shot .. "|" .. g.vai .. "|" .. g.khoi
		if not gop[k] then gop[k] = { shot = g.shot, vai = g.vai, khoi = g.khoi, n = 0, max = 0, t = g.t } table.insert(thu_tu, k) end
		local x = gop[k]
		x.n += 1
		if g.gia_toc > x.max then x.max, x.t = g.gia_toc, g.t end
	end
	local dong = {}
	for _, k in thu_tu do
		local x = gop[k]
		table.insert(dong, string.format("%s %s/%s %d khung, nặng %.1f @%.2f", x.shot, x.vai, x.khoi, x.n, x.max, x.t))
	end
	return giat, string.format("MƯỢT: %d khung, %d khung-giật (%d nhóm)\n", so_khung, #giat, #thu_tu) .. table.concat(dong, "\n")
end

local function chu_the(V, s)
	local best
	for ten in (s.vai or {}) do
		local m = V[ten]
		local hd = m and m:FindFirstChild("Head")
		if hd then
			local c = hd.Position
			local nua = hd.Size.Y / 2
			local _, yt, zt = chieu(c + Vector3.new(0, nua, 0))
			local xc, yc, zc = chieu(c)
			local _, yd = chieu(c - Vector3.new(0, nua, 0))
			if zc > 0 and xc > 0 and xc < 1 and yc > -.05 and yc < 1.05 then
				local cao = math.abs(yd - yt)
				if not best or cao > best.dau then best = { ten = ten, m = m, dau = cao, y = yc, x = xc, yt = yt } end
			end
		end
	end
	return best
end

local function khop(m)
	local th, ll = m:FindFirstChild("Torso"), m:FindFirstChild("Left Leg")
	if not (th and ll) then return {} end
	local function y(p) local _, yy = chieu(p) return yy end
	local tc = th.CFrame
	local lc = ll.CFrame
	return {
		{ "cổ", y((tc * CFrame.new(0, th.Size.Y / 2, 0)).Position) },
		{ "eo", y((tc * CFrame.new(0, -th.Size.Y / 2, 0)).Position) },
		{ "gối", y(lc.Position) },
		{ "cổ chân", y((lc * CFrame.new(0, -ll.Size.Y / 2, 0)).Position) },
	}
end

local function nguong_dau(co)
	co = co or ""
	if string.find(co, "trung toàn") then return .07, .13, "trung_toan" end
	if string.find(co, "cận trung") then return .12, .22, "can_trung" end
	if string.find(co, "rồi") then co = string.match(co, "^(.-) rồi") or co end -- "toàn rồi trung": lấy cỡ đầu shot
	if string.find(co, "toàn") or string.find(co, "rộng") then return 0, .11, "toan" end
	if string.find(co, "đôi") or string.find(co, "trung") then return .10, .18, "trung" end
	if string.find(co, "cận") or string.find(co, "đặc") then return .18, .30, "can" end
	return .10, .18, "trung"
end

function DK.bo_cuc(E, o)
	o = o or {}
	local mau = o.mau or { .1, .5, .9 }
	local V = o.vai or (E.cfg and E.cfg.vai) or {}
	local ra, dong, n_loi = {}, {}, 0
	for _, s in E.khuon.shot do
		local co = s.phieu and s.phieu.co_canh or ""
		local lo, hi, loai = nguong_dau(co)
		local r = { shot = s.id, co = co, mau = {} }
		for _, f in mau do
			local t = s.t0 + (s.t1 - s.t0) * f
			E.dat(t)
			local c = chu_the(V, s)
			local mu = { t = t }
			if c then
				mu.vai, mu.mat_y, mu.dau, mu.x = c.ten, c.y, c.dau, c.x
				local loi = {}
				local bo_mat = loai == "toan" and c.dau < .03
				if not bo_mat then
					local tren = loai == "toan" and .45 or .40
					if c.y < .25 or c.y > tren then table.insert(loi, string.format("mặt y %.2f", c.y)) end
				end
				if c.dau < lo or c.dau > hi then table.insert(loi, string.format("đầu %.0f%% (%s %.0f–%.0f)", c.dau * 100, loai, lo * 100, hi * 100)) end
				if c.yt < 0 and loai ~= "can" then table.insert(loi, "chạm mép trên") end
				for _, k in khop(c.m) do
					if math.abs(k[2] - 1) < .03 then table.insert(loi, "cắt " .. k[1]) end
				end
				mu.loi = loi
				-- đề xuất: dời điểm nhìn theo dọc để tâm mặt về 0,33 (bằng tỉ lệ chiều cao khung tại khoảng cách mặt)
				local cam = workspace.CurrentCamera
				local d = (c.m.Head.Position - cam.CFrame.Position).Magnitude
				local cao_the_gioi = 2 * d * math.tan(math.rad(cam.FieldOfView) / 2)
				mu.de_xuat_nhin_dy = (c.y - .33) * cao_the_gioi
				mu.de_xuat_fov = nil
				local muc = (lo + hi) / 2
				if loai == "toan" then muc = math.min(c.dau, .09) end
				if c.dau > 0 and (c.dau < lo or c.dau > hi) then
					local tn = math.tan(math.rad(cam.FieldOfView) / 2) * c.dau / muc
					mu.de_xuat_fov = math.deg(2 * math.atan(tn))
				end
				n_loi += #loi
			else
				mu.loi = { "không thấy mặt nào" }
				n_loi += 1
			end
			table.insert(r.mau, mu)
		end
		table.insert(ra, r)
		local p = {}
		for _, mu in r.mau do
			table.insert(p, string.format("%.1f:%s y%.2f đ%.0f%%%s", mu.t, mu.vai or "-", mu.mat_y or -1, (mu.dau or 0) * 100,
				#mu.loi > 0 and (" [" .. table.concat(mu.loi, ", ") .. "]") or ""))
		end
		table.insert(dong, s.id .. " (" .. co .. ") " .. table.concat(p, " · "))
	end
	return ra, string.format("BỐ CỤC: %d lỗi\n", n_loi) .. table.concat(dong, "\n")
end

-- T14: tự chỉnh máy từng khoá theo bố cục: fov cho cỡ đầu, nghiêng/lia cho mặt về 1/3 trên + chừa khoảng phía mặt nhìn.
-- Sửa thẳng E.khuon.shot[i].may (trong bộ nhớ); trả bảng {id -> may mới} để ghi ra JSON cho sinh_shot.py.
local function quay_huong(cf, d_doc, d_ngang)
	-- d_doc > 0: chúi xuống; d_ngang > 0: lia phải (radian)
	return (cf * CFrame.Angles(0, -d_ngang, 0) * CFrame.Angles(-d_doc, 0, 0)).LookVector
end
function DK.sua_may(E, o)
	o = o or {}
	local V = o.vai or (E.cfg and E.cfg.vai) or {}
	local fps = E.khuon.fps or 24
	local ra = {}
	for _, s in E.khuon.shot do
		local lo, hi, loai = nguong_dau(s.phieu and s.phieu.co_canh)
		local yt = (loai == "toan") and .38 or .33
		if s.may and #s.may > 0 and not (o.bo and o.bo[s.id]) then
			for lap = 1, (o.lap or 3) do
				for _, k in s.may do
					local tk = math.clamp(k.t, s.t0, s.t1 - 1 / fps)
					E.dat(tk)
					if o.dat then o.dat(tk) end
					local c = chu_the(V, s)
					if c then
						local cam = workspace.CurrentCamera
						local F = math.rad(k.fov or 70)
						local Fm = F
						-- T14 vòng sửa: vật chung (bóng của chủ thể) phải nằm trong khung, người thứ hai không bị mép cắt.
						k._yt = k._yt or yt
						k._thu = k._thu or 1
						local ymax = (loai == "toan") and .42 or .38
						local yb = 2
						for _, p in workspace:GetDescendants() do
							if p:IsA("BasePart") and p.Transparency < .5 and p:FindFirstChildOfClass("SpecialMesh") and p:FindFirstAncestor("BongBay") then
								local x1, y1, z1 = chieu(p.Position + Vector3.new(0, p.Size.Y / 2, 0))
								if z1 > 0 and x1 > -.1 and x1 < 1.1 and p.Position.Y > c.m.Head.Position.Y then yb = math.min(yb, y1) end
							end
						end
						local cat_nguoi = false
						for ten2 in (s.vai or {}) do
							local m2 = V[ten2]
							local h2 = m2 and ten2 ~= c.ten and m2:FindFirstChild("Head")
							if h2 then
								local x2, y2, z2 = chieu(h2.Position)
								if z2 > 0 and y2 > 0 and y2 < 1 and ((x2 > -.08 and x2 < .07) or (x2 > .93 and x2 < 1.08)) then cat_nguoi = true end
							end
						end
						if yb < .03 then
							if k._yt < ymax - 1e-3 then k._yt = math.min(ymax, k._yt + .04) else k._thu = math.max(o.thu_min or .75, k._thu * .88) end
						end
						if cat_nguoi then k._thu = math.max(o.thu_min or .75, k._thu * .9) end
						local ytk = k._yt
						if not (loai == "toan" and c.dau < .03) then
							if not k._muc0 then
								k._muc0 = math.clamp(c.dau, lo, hi)
								if loai == "toan" then k._muc0 = math.min(c.dau, (lo + hi) / 2) end
							end
							local muc = k._muc0 * k._thu
							if math.abs(c.dau - muc) > .004 then
								Fm = 2 * math.atan(math.tan(F / 2) * c.dau / muc)
								Fm = math.clamp(Fm, math.rad(20), math.rad(80))
								-- trần FOV 62° (rộng hơn méo hình): phần còn lại lùi máy dọc trục nhìn (dolly)
								local CAP = math.rad(o.fov_tran or 62)
								if Fm > CAP and Fm > F then
									local kp = Vector3.new(k.pos[1], k.pos[2], k.pos[3])
									local hp = c.m.Head.Position
									local dd = (hp - kp).Magnitude
									local dn = dd * math.tan(Fm / 2) / math.tan(CAP / 2)
									local lui = (kp - hp).Unit * (dn - dd)
									lui = Vector3.new(lui.X, lui.Y * .3, lui.Z)
									local kn = Vector3.new(k.nhin[1], k.nhin[2], k.nhin[3]) + lui
									k.pos = { kp.X + lui.X, kp.Y + lui.Y, kp.Z + lui.Z }
									k.nhin = { kn.X, kn.Y, kn.Z }
									Fm = CAP
								end
							end
						end
						-- góc hiện tại của mặt so với trục quang (theo F cũ), góc đích theo F mới
						local th, thm = math.tan(F / 2), math.tan(Fm / 2)
						local phi_f = math.atan((c.y - .5) * 2 * th)
						local phi_t = math.atan((ytk - .5) * 2 * thm)
						local w = 9 / 16
						local psi_f = math.atan((c.x - .5) * 2 * th * w)
						-- khoảng phía mặt nhìn: hướng nhìn của đầu chiếu ngang trên khung
						local hd = c.m.Head
						local xa = chieu(hd.Position + hd.CFrame.LookVector * 1.5)
						local xt = c.x
						if math.abs(xa - c.x) > .03 then
							if xa > c.x and c.x > .55 then xt = .45 elseif xa < c.x and c.x < .45 then xt = .55 end
						end
						if c.x < .2 then xt = .3 elseif c.x > .8 then xt = .7 end
						local psi_t = math.atan((xt - .5) * 2 * thm * w)
						local pos = Vector3.new(k.pos[1], k.pos[2], k.pos[3])
						local nh = Vector3.new(k.nhin[1], k.nhin[2], k.nhin[3])
						local cf = CFrame.lookAt(pos, nh)
						local d = quay_huong(cf, phi_f - phi_t, psi_f - psi_t) * (nh - pos).Magnitude
						local n2 = pos + d
						k.nhin = { n2.X, n2.Y, n2.Z }
						k.fov = math.floor(math.deg(Fm) * 10 + .5) / 10
					end
				end
			end
			local m2 = {}
			for _, k in s.may do
				table.insert(m2, { t = k.t, pos = { math.floor(k.pos[1] * 100 + .5) / 100, math.floor(k.pos[2] * 100 + .5) / 100, math.floor(k.pos[3] * 100 + .5) / 100 }, nhin = { math.floor(k.nhin[1] * 100 + .5) / 100, math.floor(k.nhin[2] * 100 + .5) / 100, math.floor(k.nhin[3] * 100 + .5) / 100 }, fov = k.fov })
			end
			ra[s.id] = m2
		end
	end
	return ra
end


-- T14 (góp ý người dùng 09/12): S = V x T TRƯỚC KHI RÁP. Mỗi vai có duong trong shot: S = quãng đi, T = thời gian đi,
-- V = S/T; clip đang chạy lúc đó có v0 = sai/dur (tốc độ tự nhiên của bước). Lệch V/v0 ngoài [.75, 1.33] = sai tốc:
-- bước quá dài/ngắn so với thân (pha theo quãng vẫn khớp chân nhưng nhịp bước lạ). Clip chưa có `sai` thì đo tầm quét chân
-- (sai ~ 2 x quét, giả định trụ 50%) và ghi tạm vào D[ten].sai để phim_khung khoá pha theo quãng.
local function quet_chan(E, ten_clip)
	local DV, DT = E.DV, E.DV.DT
	local d = DT.D[ten_clip]
	local m
	for _, x in (E.cfg and E.cfg.vai or {}) do m = x break end
	if not (d and m) then return nil end
	local p0 = Vector3.new(-8990, .5, 30)
	local mn, mx = 1e9, -1e9
	for i = 0, 47 do
		local S = DT.tai({ { ten_clip, 0 } }, d.dur * i / 48, DV.GOC.dung)
		DV.dung(m, S, p0, 0, nil)
		local L = m["Left Leg"]
		local z = -m.HumanoidRootPart.CFrame:PointToObjectSpace((L.CFrame * CFrame.new(0, -L.Size.Y / 2, 0)).Position).Z
		mn, mx = math.min(mn, z), math.max(mx, z)
	end
	return mx - mn
end
function DK.svt(E, o)
	o = o or {}
	local D = E.DV.DT.D
	local dong, n_lech, ra = {}, 0, {}
	for _, s in E.khuon.shot do
		for ten, v in (s.vai or {}) do
			local du = v.duong
			if du and #du > 1 then
				-- quãng và thời gian thật sự di chuyển (bỏ đoạn đứng)
				local S, T = 0, 0
				for i = 2, #du do
					local d = math.sqrt((du[i][2] - du[i - 1][2]) ^ 2 + (du[i][3] - du[i - 1][3]) ^ 2)
					if d > 1e-3 then S += d T += du[i][1] - du[i - 1][1] end
				end
				if S > .3 and T > 0 then
					local V = S / T
					local clip = v.dt and v.dt[#v.dt] and v.dt[#v.dt][1]
					for _, e in (v.dt or {}) do if e[2] <= du[1][1] + .3 then clip = e[1] end end
					local c = clip and D[clip]
					local ghi = ""
					if c and not c.sai then
						local q = quet_chan(E, clip)
						if q and q > .3 then c.sai = 2 * q ghi = " (sai đo tạm)" end
					end
					local v0 = c and c.sai and c.sai / c.dur
					local kq
					if not v0 then
						kq = "KHÔNG BƯỚC: clip " .. tostring(clip) .. " không có bước mà thân đi " .. string.format("%.2f", S) .. " stud -> TRƯỢT"
						n_lech += 1
					else
						local r = V / v0
						if r < .75 or r > 1.33 then
							n_lech += 1
							kq = string.format("LỆCH x%.2f: muốn khớp thì T=%.2fs (giữ S) hoặc S=%.2f (giữ T) hoặc clip nhanh/chậm hơn", r, S / v0, v0 * T)
						else
							kq = string.format("khớp x%.2f", r)
						end
					end
					table.insert(ra, { shot = s.id, vai = ten, S = S, T = T, V = V, clip = clip, v0 = v0 })
					table.insert(dong, string.format("%s %s %s: S %.2f T %.2f V %.2f | v0 %s%s -> %s", s.id, ten, tostring(clip), S, T, V,
						v0 and string.format("%.2f", v0) or "-", ghi, kq))
				end
			end
		end
	end
	table.sort(dong)
	return ra, string.format("S=VxT: %d dòng lệch\n", n_lech) .. table.concat(dong, "\n")
end

return DK
