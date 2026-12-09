--[[ V3.2_Di T3 · phim_khung.luau — khung phim chạy theo bảng shot; E.dat(t) THUẦN theo t.
  local E = _G.DF_NAP("tools/v32di/phim_khung.luau")
  E.nap(shot_tbl, { vai = {[ten]=Model}, vi_tri = {[ten]=Vector3 chân}, yaw = {[ten]=rad}, goc = {[ten]="dung"|"gia"|"ngoi"|...},
                    kho = "<tập>/di/kho_<tập>.luau" (tuỳ chọn: đăng ký clip mixamo42 vào CHÍNH E.DV.DT), tap = "<tập>" (tuỳ chọn) })
  E.shot_tai(t) -> shot ; E.ds_mau(shot) -> {giây} ; E.dat(t) ; E.goc_vai(ten, t) -> Vector3 chân (gốc vai) theo t
Mọi giây là giây tuyệt đối của phim. Tự nạp dien + nap_dt (58 động tác mới) trên DV.DT của chính nó.
Lưu ý: _G.DF_NAP không cache, mỗi lần nạp phim_khung là một E (và DV.DT) mới; clip Mixamo phải đăng ký trên E đang dùng (opt.kho).
Trường tuỳ chọn của shot (E.dat vẫn THUẦN theo t):
  shot.vai[ten].duong = {{t, x, z, yaw}, ...}   nội suy tuyến tính vị trí + hướng; thiếu thì giữ vi_tri/yaw của E.nap (y = y của vi_tri)
  shot.vai[ten].mat   = {{t, ma}, ...}          DV.mat(model, ma) với ma của khoá gần nhất có t_khoá <= t (chỉ khi DV.mat có; pcall)
  shot.tt             = {{loai="bat_tay"|"trao", a, b, tu, den, ra?, cao?}} clip tương tác hai vai (tools/v32di/tuong_tac.luau), đặt sau mọi vai
  shot.may            = {{t, pos={x,y,z}, nhin={x,y,z}, fov}, ...}   nội suy tuyến tính rồi đặt workspace.CurrentCamera (Scriptable)
                        shot không có may (rỗng/nil) thì lấy E.may_sinh[shot.id] (<tập>/di/may_sinh.luau, opt.may_sinh hoặc opt.tap; sinh bởi sinh_may.py)
Vai không có mặt trong shot hiện tại: cất ở y = vi_tri.Y - 500 (tư thế standing_idle t=0), không phụ thuộc lần gọi trước.
]]
local E = {}
local DV = _G.DF_NAP("tools/v32di/direct/dien.luau")
local NDT = _G.DF_NAP("tools/v32di/dt/nap_dt.luau")
local TT = _G.DF_NAP("tools/v32di/tuong_tac.luau") -- T11: nạp một lần (DF_NAP không cache)
E.DV = DV
E.so_them, E.trung = NDT.nap_moi(DV.DT)

local khuon, cau_hinh = nil, nil
local ten_vai = {} -- thứ tự cố định
local DO_SAU_CAT = 500 -- chỗ cất vai vắng mặt: thấp hơn vi_tri bấy nhiêu stud

-- nội suy tuyến tính bảng khoá {{t, a, b, ...}}: kẹp hai đầu
local function noi_khoa(ks, t)
	local n = #ks
	if t <= ks[1][1] then return ks[1] end
	if t >= ks[n][1] then return ks[n] end
	for i = 1, n - 1 do
		local a, b = ks[i], ks[i + 1]
		if t <= b[1] then
			local x = (t - a[1]) / math.max(b[1] - a[1], 1e-9)
			local r = { t }
			for k = 2, math.max(#a, #b) do
				local va, vb = a[k], b[k]
				if va and vb then r[k] = va + (vb - va) * x else r[k] = va or vb end
			end
			return r
		end
	end
	return ks[n]
end

local function v3(p)
	return Vector3.new(p.x or p[1] or 0, p.y or p[2] or 0, p.z or p[3] or 0)
end

-- gốc vai (chân) + hướng tại t theo duong; không có duong thì giữ vi_tri/yaw
local function goc_tai(ten, v, t)
	local vt, yaw = cau_hinh.vi_tri[ten], cau_hinh.yaw[ten] or 0
	if v and v.duong and #v.duong > 0 then
		local k = noi_khoa(v.duong, t)
		vt = Vector3.new(k[2] or vt.X, vt.Y, k[3] or vt.Z)
		yaw = k[4] or yaw
	end
	return vt, yaw
end

-- T13: clip bước có `sai` (stud mỗi chu kỳ) khi vai đi theo duong: pha clip = quãng đã đi / sai * dur
-- (không theo đồng hồ) -> chân đặt đúng chỗ, không trượt; vai đứng yên thì chân giữ nguyên tư thế.
local function quang(ten, v, a, b)
	if b <= a then return 0 end
	local n = math.max(2, math.ceil((b - a) * 20))
	local d, p0 = 0, goc_tai(ten, v, a)
	for i = 1, n do
		local p1 = goc_tai(ten, v, a + (b - a) * i / n)
		d += Vector3.new(p1.X - p0.X, 0, p1.Z - p0.Z).Magnitude
		p0 = p1
	end
	return d
end
local function dt_theo_buoc(ten, v, t)
	local ds = v.dt
	if not (ds and v.duong and #v.duong > 1) then return ds end
	local i = 1 for j = 2, #ds do if t >= ds[j][2] then i = j end end
	local e = ds[i]
	local c = DV.DT.D[e[1]]
	if not (c and c.sai and c.sai > 0 and t >= e[2]) then return ds end
	local tl = quang(ten, v, e[2], t) / c.sai * c.dur
	local ra = table.clone(ds)
	ra[i] = { e[1], t - tl }
	return ra
end
E.dt_theo_buoc = dt_theo_buoc

-- T14: lọc dáng theo thời gian (nhân 3 mẫu .25/.5/.25 cách MUOT_H giây) để bẻ gãy góc ở khoá tuyến tính của clip;
-- không lấy mẫu ra ngoài shot (kẹp vào [t0, t1]). Số -> trung bình; Vector3 -> trung bình; còn lại lấy mẫu giữa.
E.MUOT_H = 1 / 12
local function tai_muot(ds, t, B, s)
	local h = E.MUOT_H
	local S = DV.DT.tai(ds, t, B)
	if not h or h <= 0 then return S end
	local ta, tb = math.max(s.t0, t - h), math.min(s.t1, t + h)
	local Sa, Sb = DV.DT.tai(ds, ta, B), DV.DT.tai(ds, tb, B)
	local o = {}
	for k, v in S do
		local a, b = Sa[k], Sb[k]
		if type(v) == "number" and type(a) == "number" and type(b) == "number" then
			o[k] = .25 * a + .5 * v + .25 * b
		elseif typeof(v) == "Vector3" and typeof(a) == "Vector3" and typeof(b) == "Vector3" then
			o[k] = a * .25 + v * .5 + b * .25
		else
			o[k] = v
		end
	end
	return o
end

local function dat_may(may, t)
	local ks = {}
	for _, k in may do table.insert(ks, k) end
	table.sort(ks, function(a, b) return a.t < b.t end)
	local cam = workspace.CurrentCamera
	if not cam then return end
	local a, b = ks[1], ks[#ks]
	for i = 1, #ks - 1 do
		if t >= ks[i].t then a, b = ks[i], ks[i + 1] end
	end
	if t <= ks[1].t then a, b = ks[1], ks[1] end
	if t >= ks[#ks].t then a, b = ks[#ks], ks[#ks] end
	local x = (a == b) and 0 or math.clamp((t - a.t) / math.max(b.t - a.t, 1e-9), 0, 1)
	x = x * x * (3 - 2 * x) -- T14: máy có easing (smoothstep) giữa hai khoá, không đổi tốc gắt ở khoá
	local pos = v3(a.pos):Lerp(v3(b.pos), x)
	local nhin = v3(a.nhin):Lerp(v3(b.nhin), x)
	local fa, fb = a.fov or 70, b.fov or a.fov or 70
	cam.CameraType = Enum.CameraType.Scriptable
	cam.CFrame = CFrame.lookAt(pos, nhin)
	cam.FieldOfView = fa + (fb - fa) * x
end

function E.nap(shot_tbl, ch)
	ch = ch or {}
	local cfg = { vai = ch.vai or {}, vi_tri = {}, yaw = ch.yaw or {}, goc = ch.goc or {} }
	for ten, m in cfg.vai do
		local p = ch.vi_tri and ch.vi_tri[ten]
		if not p then
			-- mặc định: x, z của tâm mô hình; y = đáy khối hiện tại
			local c = m:GetPivot().Position
			p = Vector3.new(c.X, DV.day(m), c.Z)
		end
		cfg.vi_tri[ten] = p
	end
	ten_vai = {}
	for ten in cfg.vai do table.insert(ten_vai, ten) end
	table.sort(ten_vai)
	khuon, cau_hinh = shot_tbl, cfg
	E.khuon, E.cfg = shot_tbl, cfg
	E.tap = ch.tap
	-- clip Mixamo (kho_<tập>.luau): đăng ký lên CHÍNH DT của E (DF_NAP không cache nên không dùng DT khác)
	if ch.kho then
		local PM = _G.DF_NAP("tools/v32di/phat_mixamo.luau")
		local kho = _G.DF_NAP(ch.kho)
		E.so_kho = PM.dang_ky(DV.DT, kho)
		E.kho = ch.kho
	end
	-- T24.4: key máy sinh từ 50 mẫu (sinh_may.py ghi <tập>/di/may_sinh.luau); chỉ dùng khi shot không có may tay; thiếu file thì bỏ qua
	E.may_sinh = {}
	local dm = ch.may_sinh or (ch.tap and (ch.tap .. "/di/may_sinh.luau"))
	if dm then
		local ok, ms = pcall(function() return _G.DF_NAP(dm) end)
		if ok and type(ms) == "table" then E.may_sinh = ms end
	end
	return E
end

function E.goc_vai(ten, t)
	local s = E.shot_tai(t)
	local vt = goc_tai(ten, s.vai and s.vai[ten], t)
	return vt
end

function E.shot_tai(t)
	local ds = khuon.shot
	local r = ds[1]
	for _, s in ds do if t >= s.t0 then r = s end end
	return r
end

function E.ds_mau(shot)
	local fps = khuon and khuon.fps or 24
	local ra = { shot.t0, (shot.t0 + shot.t1) / 2, shot.t1 - 1 / fps }
	for _, v in shot.vai or {} do
		for _, mo in v.moc or {} do table.insert(ra, mo) end
	end
	table.sort(ra)
	local sach = {}
	for _, x in ra do
		if #sach == 0 or x - sach[#sach] > 1e-6 then table.insert(sach, x) end
	end
	return sach
end

function E.dat(t)
	local s = E.shot_tai(t)
	local cfg = cau_hinh
	-- đặt xong mọi người (theo thứ tự tên) rồi mới nhìn (nếu có dùng DV.nhin sau này)
	local ds_tt = {} -- T11: tư thế từng vai để clip tương tác hai vai (shot.tt) đặt lại sau cùng
	for _, ten in ten_vai do
		local v = s.vai and s.vai[ten]
		local m = cfg.vai[ten]
		if m then
			local B = DV.GOC[cfg.goc[ten] or "dung"]
			if v then
				local vt, yaw = goc_tai(ten, v, t)
				local S = tai_muot(dt_theo_buoc(ten, v, t), t, B, s)
				DV.dung(m, S, vt, yaw, v.o)
				ds_tt[ten] = { m = m, S = S, vt = vt, yaw = yaw, o = v.o }
				if v.mat and DV.mat then
					local ma
					for _, k in v.mat do
						if k[1] <= t and (not ma or k[1] >= ma[1]) then ma = k end
					end
					if ma then
						pcall(DV.mat, m, ma[2])
						-- như RX_Dien.datMat (V3.2): vẽ mặt theo giây kể từ khoá (chớp mắt, chuyển nét)
						local T = DV.tfe and DV.tfe()
						if T and T.ve then pcall(T.ve, m, t - ma[1]) end
					end
				end
			else
				-- vắng mặt trong shot này: chỗ cất cố định, không phụ thuộc lần gọi trước
				local p = cfg.vi_tri[ten]
				local S = DV.DT.tai({ { "standing_idle", 0 } }, 0, B)
				DV.dung(m, S, Vector3.new(p.X, p.Y - DO_SAU_CAT, p.Z), cfg.yaw[ten] or 0, nil)
			end
		end
	end
	if s.tt and #s.tt > 0 then
		E.tt_ket_qua = TT.ap(s.tt, t, ds_tt, DV)
	end
	local may = s.may
	if (not may or #may == 0) and E.may_sinh then may = E.may_sinh[s.id] end
	if may and #may > 0 then dat_may(may, t) end
end

return E
