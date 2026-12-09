--[[ V3.2_Di T5 · do_anim.luau — máy đo animation A1-A6 theo shot (chạy trong Studio, sau khi E = phim_khung đã E.nap).
  local A = _G.DF_NAP("tools/v32di/do_anim.luau")
  local ds, tt = A.do_shot(E, shot, { ghi = true|false, tap = "<tập>" })
  ds = { {ma, muc, loai?, shot, giay, vai, gia_tri, nguong}, ... }    tt = {ok, loi?} (kết quả POST /ghi)
Ngưỡng và mức (C chặn / B báo) đọc từ tools/v32di/nguong.json, không có số cứng ở đây.
Lấy mẫu mỗi 1/20 s trong [t0, t1). Thiếu module (phim_khung, dien, kiem_khung) trong _G.DF_NGUON thì error("chưa nạp ...").
Dữ liệu shot dùng thêm (đều tuỳ chọn): shot.loi = true | {{t0,t1},...}; shot.vai[ten].loi (cùng dạng); shot.vai[ten].moc = {giây};
  shot.vai[ten].cam = { {ben="L"|"R", diem = Vector3|Instance|function(t)->Vector3, t0?, t1?} }  (cho A5).
Cách đo:
  A1 K.dung_yen với ngưỡng a1_dung_yen_s; chỉ tính đoạn yên có lời (shot/vai.loi giao đoạn) hoặc có moc nằm trong đoạn. Bỏ "MÁY".
  A2 chỉ khi đứng/bước (không ngồi, không nằm, không o.nang): góc thấp nhất của Left/Right Leg, raycast xuống sàn.
     Trượt = chân chạm sàn (cao <= a2_chan_lo_lung_stud) ở hai mẫu liền nhau mà dịch ngang THEO THẾ GIỚI (vectơ) > a2_chan_truot_stud mỗi mẫu 1/20 s.
     Vai đi thật (shot.vai[ten].duong) với tốc độ khớp sải chân thì chân chống đứng yên trong thế giới (không báo); đi tại chỗ hoặc đường lệch tốc độ thì báo (trượt thật).
     Lơ lửng = cả hai chân cao hơn sàn > a2_chan_lo_lung_stud.
  A3 bước góc lớn nhất (độ) giữa hai mẫu của 6 khối Head, Torso, Left/Right Arm, Left/Right Leg (góc quay thế giới).
  A4 đo trên BẢNG TƯ THẾ (DV.DT.tai): R6 là khối cứng, không có khớp gối/khuỷu để đo hình học. Gập ngược = kneeL/kneeR/elL/elR < 0, độ lớn > a4_goi_nguoc_do.
  A5 khoảng cách bàn tay (DV.tay) tới điểm gắn đạo cụ (shot.vai[ten].cam), mức B.
  A6 lệch giữa t_vao của clip hành động (clip thứ 2 trở đi, không phải *_idle) và moc gần nhất của vai, mức B.
]]
local A = {}
local H = game:GetService("HttpService")
local V, CF = Vector3.new, CFrame.new
local K = _G.DF_NAP("tools/v32di/direct/kiem_khung.luau")

local _ng
local function ng(ma)
	if not _ng then _ng = H:JSONDecode(_G.DF_GET("tools/v32di/nguong.json")) end
	local e = _ng[ma]
	if not e then error("nguong.json thiếu " .. ma, 0) end
	return e
end

local function can(duong)
	if not (_G.DF_NGUON and _G.DF_NGUON[duong]) then error("chưa nạp " .. duong, 0) end
end

local KHOI = { "Head", "Torso", "Left Arm", "Right Arm", "Left Leg", "Right Leg" }

local function thap(p) -- góc thấp nhất của hộp khối (toạ độ thế giới)
	local c, h = p.CFrame, p.Size / 2
	local tot, vt = math.huge, nil
	for sx = -1, 1, 2 do
		for sy = -1, 1, 2 do
			for sz = -1, 1, 2 do
				local w = (c * CF(h.X * sx, h.Y * sy, h.Z * sz)).Position
				if w.Y < tot then tot, vt = w.Y, w end
			end
		end
	end
	return vt
end

local function giao_loi(l, tu, den)
	if l == true then return true end
	if type(l) == "table" then
		for _, p in l do
			if type(p) == "table" and p[1] < den and p[2] > tu then return true end
		end
	end
	return false
end

local function vi_tri_diem(d, t)
	if type(d) == "function" then d = d(t) end
	if typeof(d) == "Vector3" then return d end
	if typeof(d) == "Instance" then
		if d:IsA("Model") then return d:GetPivot().Position end
		return d.Position
	end
end

-- POST list bản ghi; hỏng thì trả ok=false + warn (không im lặng)
function A.ghi(E, shot, ten_tep, kq, o)
	if o.ghi == false then return { ok = false, bo = true } end
	local tap = o.tap or (E and E.tap) or "tap"
	local goc = _G.DF_GHI_GOC or "http://127.0.0.1:8895/ghi/"
	local url = goc .. tap .. "/di/do/" .. ten_tep
	local ok, e = pcall(function()
		return H:PostAsync(url, H:JSONEncode(kq), Enum.HttpContentType.ApplicationJson)
	end)
	if not ok then
		warn("CẢNH BÁO: chưa ghi được " .. ten_tep .. " tới " .. url .. " (" .. tostring(e) .. "): kết quả đo chưa vào phiếu/nợ")
	end
	return { ok = ok, loi = (not ok) and tostring(e) or nil }
end

function A.do_shot(E, shot, o)
	o = o or {}
	can("tools/v32di/phim_khung.luau")
	can("tools/v32di/direct/dien.luau")
	can("tools/v32di/direct/kiem_khung.luau")
	local DV, cfg = E.DV, E.cfg
	local fps = E.khuon and E.khuon.fps or 24
	local kq = {}
	local function them(ma, loai, giay, vai, gia_tri, khoa)
		local n = ng(khoa)
		table.insert(kq, { ma = ma, muc = n.muc, loai = loai, shot = shot.id, giay = giay, vai = vai, gia_tri = gia_tri, nguong = n.gia_tri })
	end

	local tens = {}
	for ten, v in shot.vai or {} do
		if cfg.vai[ten] then table.insert(tens, ten) end
	end
	table.sort(tens)
	local models, theo_ten = {}, {}
	for _, ten in tens do
		table.insert(models, cfg.vai[ten])
		theo_ten[cfg.vai[ten].Name] = ten
	end

	-- ===== A1 =====
	if #tens > 0 then
		local giu = K.NGUONG.dung_yen_giay
		K.NGUONG.dung_yen_giay = ng("a1_dung_yen_s").gia_tri
		local ok, ra = pcall(K.dung_yen, E.dat, shot.t0, shot.t1 - 1 / fps, 1 / 20, models)
		K.NGUONG.dung_yen_giay = giu
		if not ok then error(ra, 0) end
		for _, r in ra do
			local ten = theo_ten[r.vai]
			if ten then
				local v = shot.vai[ten]
				local co = giao_loi(shot.loi, r.tu, r.den) or giao_loi(v.loi, r.tu, r.den)
				if not co then
					for _, mo in v.moc or {} do
						if mo >= r.tu - 1e-6 and mo <= r.den + 1e-6 then co = true break end
					end
				end
				if co then them("A1", nil, r.tu, ten, r.den - r.tu, "a1_dung_yen_s") end
			end
		end
	end

	-- ===== A2, A3, A4, A5 (một lượt lấy mẫu) =====
	local excl = {}
	for _, m in cfg.vai do table.insert(excl, m) end
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	rp.FilterDescendantsInstances = excl
	local function san(p, ten)
		local r = workspace:Raycast(V(p.X, p.Y + 2, p.Z), V(0, -60, 0), rp)
		return r and r.Position.Y or cfg.vi_tri[ten].Y
	end
	local lo_lung = ng("a2_chan_lo_lung_stud").gia_tri
	local buoc = 1 / 20
	local n = math.max(1, math.ceil((shot.t1 - shot.t0) / buoc - 1e-6))
	local st = {}
	for _, ten in tens do st[ten] = { rot = {}, chan = {}, truot = { 0, 0 }, treo = { 0, 0 }, goc = { 0, 0 }, nguoc = { 0, 0 }, tay = { 0, 0 } } end
	local dem = 0
	for i = 0, n - 1 do
		local t = shot.t0 + i * buoc
		E.dat(t)
		for _, ten in tens do
			local m, v, s = cfg.vai[ten], shot.vai[ten], st[ten]
			local S = DV.DT.tai(v.dt, t, DV.GOC[cfg.goc[ten] or "dung"])
			-- A4 (bảng tư thế)
			local bw = math.max(-(S.kneeL or 0), -(S.kneeR or 0), -(S.elL or 0), -(S.elR or 0))
			bw = math.deg(bw)
			if bw > s.nguoc[1] then s.nguoc = { bw, t } end
			-- A3
			for _, kn in KHOI do
				local p = m:FindFirstChild(kn, true)
				if p then
					local truoc = s.rot[kn]
					local nay = p.CFrame.Rotation
					if truoc then
						local _, g = (truoc:Inverse() * nay):ToAxisAngle()
						g = math.deg(math.abs(g))
						if g > s.goc[1] then s.goc = { g, t } end
					end
					s.rot[kn] = nay
				end
			end
			-- A2
			local dung = not ((S.hipL or 0) > 1.2 and (S.hipR or 0) > 1.2) and math.abs(S.anchorRx or 0) < .1 and not (v.o and v.o.nang and v.o.nang > 0)
			if dung then
				local hmin = math.huge
				for j, kn in { "Left Leg", "Right Leg" } do
					local p = m:FindFirstChild(kn, true)
					if p then
						local w = thap(p)
						local cao = w.Y - san(w, ten)
						hmin = math.min(hmin, cao)
						local cu = s.chan[j]
						local cham = cao <= lo_lung
						if cu and cu.cham and cham then
							local d = V(w.X - cu.w.X, 0, w.Z - cu.w.Z).Magnitude
							if d > s.truot[1] then s.truot = { d, t } end
						end
						s.chan[j] = { w = w, cham = cham }
					end
				end
				if hmin < math.huge and hmin > s.treo[1] then s.treo = { hmin, t } end
			else
				s.chan = {}
			end
			-- A5
			for _, c in v.cam or {} do
				if t >= (c.t0 or -math.huge) and t <= (c.t1 or math.huge) then
					local dich = vi_tri_diem(c.diem, t)
					local ok_tay, tay = pcall(DV.tay, m, c.ben or "R")
					if dich and ok_tay then
						local d = (tay.Position - dich).Magnitude
						if d > s.tay[1] then s.tay = { d, t } end
					end
				end
			end
		end
		dem += 1
		if dem % 200 == 0 then task.wait() end
	end
	for _, ten in tens do
		local s = st[ten]
		if s.truot[1] > ng("a2_chan_truot_stud").gia_tri then them("A2", "truot", s.truot[2], ten, s.truot[1], "a2_chan_truot_stud") end
		if s.treo[1] > lo_lung then them("A2", "lo_lung", s.treo[2], ten, s.treo[1], "a2_chan_lo_lung_stud") end
		if s.goc[1] > ng("a3_buoc_goc_do").gia_tri then them("A3", nil, s.goc[2], ten, s.goc[1], "a3_buoc_goc_do") end
		if s.nguoc[1] > ng("a4_goi_nguoc_do").gia_tri then them("A4", nil, s.nguoc[2], ten, s.nguoc[1], "a4_goi_nguoc_do") end
		if s.tay[1] > ng("a5_bam_tay_stud").gia_tri then them("A5", nil, s.tay[2], ten, s.tay[1], "a5_bam_tay_stud") end
	end

	-- ===== A6 =====
	for _, ten in tens do
		local v = shot.vai[ten]
		if v.moc and #v.moc > 0 then
			for i, d in v.dt or {} do
				local id, tv = d[1], d[2]
				if i > 1 and tv > shot.t0 + 1e-6 and tv < shot.t1 and not string.find(id, "_idle$") then
					local gan = math.huge
					for _, mo in v.moc do gan = math.min(gan, math.abs(mo - tv)) end
					if gan > ng("a6_lech_moc_s").gia_tri then them("A6", nil, tv, ten, gan, "a6_lech_moc_s") end
				end
			end
		end
	end

	local tt = A.ghi(E, shot, shot.id .. ".json", kq, o)
	return kq, tt
end

-- F2 (lưng): K.quet trên E.ds_mau(shot), ngưỡng f2_lung_do từ nguong.json (đặt vào K.NGUONG.quay_lung lúc chạy rồi trả lại).
-- Ghi <shot>.quet.json (list bản ghi F2). Trả (ds_F2, tt, ket_qua_K.quet).
function A.quet(E, shot, o)
	o = o or {}
	can("tools/v32di/phim_khung.luau")
	can("tools/v32di/direct/dien.luau")
	can("tools/v32di/direct/kiem_khung.luau")
	local cfg = E.cfg
	local tens = {}
	for ten in shot.vai or {} do
		if cfg.vai[ten] then table.insert(tens, ten) end
	end
	table.sort(tens)
	local models, theo_ten = {}, {}
	for _, ten in tens do
		table.insert(models, cfg.vai[ten])
		theo_ten[cfg.vai[ten].Name] = ten
	end
	local nf = ng("f2_lung_do")
	local giu = K.NGUONG.quay_lung
	K.NGUONG.quay_lung = nf.gia_tri
	local ok, ra = pcall(K.quet, E.dat, E.ds_mau(shot), models, o.kiem)
	K.NGUONG.quay_lung = giu
	if not ok then error(ra, 0) end
	local kq = {}
	for _, c in ra.canh_bao do
		if c.loai == "quay_lung" then
			local goc_mat = nf.gia_tri
			for _, so in ra.so do
				if so.t == c.t and so.vai == c.vai then goc_mat = so.goc_mat break end
			end
			table.insert(kq, { ma = "F2", muc = nf.muc, loai = "quay_lung", shot = shot.id, giay = c.t, vai = theo_ten[c.vai] or c.vai, gia_tri = goc_mat, nguong = nf.gia_tri })
		end
	end
	local tt = A.ghi(E, shot, shot.id .. ".quet.json", kq, o)
	return kq, tt, ra
end

return A
