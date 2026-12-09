local RS = game:GetService("ReplicatedStorage")
local function thu(cha, ten) local f = cha:FindFirstChild(ten) if not f then f = Instance.new("Folder") f.Name = ten f.Parent = cha end return f end
local K = thu(RS, "KIT_LOI")
local T = thu(K, "Mat") local s = T:FindFirstChild("TuanFaceEmoticon") if not s then s = Instance.new("ModuleScript") s.Name = "TuanFaceEmoticon" s.Parent = T end
s.Source = [====[
-- TuanFaceEmoticon bản gọn GỐC (R12, tất định, chạy được ở Edit). Dữ liệu: ReplicatedStorage.NHAN_VAT.BTV32_MatDuLieu (mat_rect_1..N, mat_clip_1..N, mat_cam tuỳ chọn).
-- Nguồn DUY NHẤT: tools/mat_dong/tfe_chung/TuanFaceEmoticon.luau. Chép vào tập bằng tools/mat_dong/tfe_chung/chep_mat.py (kiểm md5, lệch = LỖI). Đừng sửa bản chép trong tập.
-- 29/11/2026: tấm KHÔNG hỏng; lỗi là lần tải hụt `rbxassetid://` (IsLoaded=false mãi). Mỗi tấm có một ImageLabel dò gắn trong cảnh; quá M.CHO_TAI giây chưa IsLoaded thì đổi sang M.DU_PHONG..id;
--   vẫn hụt thì dat trả false + lý do. dat/ve KHÔNG chờ; chỉ taiTruoc và kiemTai chờ có giới hạn (M.CHO_TOI_DA). Mã cấm (mat_cam: 25 28 29 64 69 74) là dữ liệu rời.
-- dat(model, khoa, tuoi?) -> true | false, lydo ; noi(model, viseme?|nil) | ve(model, giay) | tat(model) | taiTruoc(ds) | kiemTai(ds?, khongCho?) -> {ok, dat, hut, cho, chiTiet} | kiemMa(khoa, tuoi)
local M = { TI_LE = 2, CHO_TAI = 4, CHO_TOI_DA = 14, DU_PHONG = "https://assetdelivery.roblox.com/v1/asset/?id=" } -- CHO_TAI: giây chờ mỗi đường tải; CHO_TOI_DA: trần chờ của taiTruoc/kiemTai
local DL = game:GetService("ReplicatedStorage"):WaitForChild("NHAN_VAT"):WaitForChild("BTV32_MatDuLieu")
local function cacTep(ten) -- mọi module mat_xxx_1..N (gen_mat tự thêm khi quá cỡ)
	local t, i = {}, 1
	while i <= 3 or DL:FindFirstChild(ten .. i) do table.insert(t, DL:WaitForChild(ten .. i)) i += 1 end
	return t
end
local RECT, IDS, CLIP = {}, {}, {}
local CAM, TEN = {}, {} -- CAM[tuoi hoặc "*"][ma] = true; TEN[assetId] = "tuoi-trang" (báo tên tấm)
local tuoi
for _, md in cacTep("mat_rect_") do
	for ln in require(md):gmatch("[^\n]+") do
		for w in ln:gmatch("%S+") do
			if w:sub(1, 1) == "@" then tuoi = w:sub(2) RECT[tuoi] = {}
			elseif not w:find(":") then IDS[tuoi] = w:split(",")
			else local n, s = w:match("^(.-):(.+)$") local t = {} for x in s:gmatch("[^,]+") do table.insert(t, tonumber(x)) end RECT[tuoi][n] = t end
		end
	end
end
for _, md in cacTep("mat_clip_") do
	for ln in require(md):gmatch("[^\n]+") do
		local ma, dur, lf, con = ln:match("^(%S+) (%S+) (%S+) ?(.*)$")
		local c = { dur = tonumber(dur), lap = tonumber(lf), tr = {} }
		for n, ks in con:gmatch("(%a)=(%S+)") do
			local tr = {}
			for k in ks:gmatch("[^;]+") do local t = {} for x in k:gmatch("[^,]+") do table.insert(t, tonumber(x)) end table.insert(tr, t) end
			c.tr[n] = tr
		end
		CLIP[ma] = c
	end
end
local MC = DL:FindFirstChild("mat_cam") -- tuỳ chọn: dòng "cam <tuoi|*> <ma> <ma>..."
if MC then
	for ln in require(MC):gmatch("[^\n]+") do
		local w = {} for x in ln:gmatch("%S+") do table.insert(w, x) end
		if w[1] == "cam" and w[2] then CAM[w[2]] = CAM[w[2]] or {} for i = 3, #w do CAM[w[2]][w[i]] = true end end
	end
end
for tu, ds in IDS do for i, id in ds do if id ~= "0" then TEN[id] = tu .. "-" .. i end end end
M.CLIP, M.RECT, M.CAM = CLIP, RECT, CAM
local KHONG_CHOP = {} for w in ("03 06 07 23 36 54 62 78 79 85 99"):gmatch("%d+") do KHONG_CHOP[w] = true end
local LOP = { "f", "b", "e", "m" }
local ST = {} -- 26/11: bỏ bảng yếu (khoá Instance bị GC xoá → khung mặt bị dựng lại liên tục, ~1000 GUI/s, mặt tắt/khựng)
-- Dò tải: mỗi tấm một ImageLabel gắn trong cảnh (SurfaceGui trên Part nhỏ dưới map). TAM[id] = { pt = "rbx"|"url", kq = nil|"ok"|"hut", pb = nhãn dò, t0 }
local TAM, DANG, NHAN = {}, false, setmetatable({}, { __mode = "k" }) -- NHAN: nhãn mặt thật đang dùng tấm (đổi đường khi chuyển)
local KHO
local function khoDo()
	if KHO and KHO.Parent then return KHO end
	local p = workspace:FindFirstChild("TFE_Do") or Instance.new("Part")
	p.Name = "TFE_Do" p.Anchored = true p.CanCollide = false p.CanQuery = false p.CanTouch = false p.Size = Vector3.new(.05, .05, .05) p.Transparency = 1 p.Archivable = false p.Position = Vector3.new(0, -400, 0) p.Parent = workspace
	local g = p:FindFirstChild("Gui") or Instance.new("SurfaceGui") g.Name = "Gui" g.Face = Enum.NormalId.Front g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize g.CanvasSize = Vector2.new(64, 64) g.Parent = p
	if not g:FindFirstChild("doiChung") then local c = Instance.new("ImageLabel") c.Name = "doiChung" c.BackgroundTransparency = 1 c.Size = UDim2.fromScale(.1, .1) c.Image = "rbxasset://textures/face.png" c.Parent = g end
	KHO = g return g
end
-- SurfaceGui ngoài khung nhìn không được vẽ nên IsLoaded=false dù ảnh tốt (đo 29/11): lúc dò để Part ngay trước máy; nhãn đối chứng chưa hiện = chưa vẽ, không tính giờ.
local function duaTruocMay(hien)
	local g = khoDo() local p, cam = g.Parent, workspace.CurrentCamera
	if hien and cam then p.CFrame = cam.CFrame * CFrame.new(0, 0, -20) * CFrame.Angles(0, math.pi, 0) else p.CFrame = CFrame.new(0, -400, 0) end
	return g.doiChung.IsLoaded
end
local function duongTam(id, pt) return pt == "url" and (M.DU_PHONG .. id) or ("rbxassetid://" .. id) end
local function giamSat()
	if DANG then return end
	DANG = true
	task.spawn(function()
		local het = os.clock() + 60 -- trần vòng dò; lần theoDoi sau chạy tiếp
		repeat
			local con, ve = false, duaTruocMay(true)
			for id, s in TAM do
				if not s.kq then
					if s.pb.IsLoaded then s.kq = "ok"
					elseif not ve then s.t0 = os.clock() con = true
					elseif os.clock() - s.t0 > M.CHO_TAI then
						if s.pt == "rbx" then
							local cu = duongTam(id, "rbx") s.pt = "url" s.t0 = os.clock() s.pb.Image = duongTam(id, "url") con = true
							for l in NHAN do if l.Image == cu then l.Image = duongTam(id, "url") end end
						else s.kq = "hut" end
					else con = true end
				end
			end
			if con then task.wait(.25) end
		until not con or os.clock() > het
		duaTruocMay(false)
		DANG = false
	end)
end
local function theoDoi(id) -- bắt đầu dò tấm id, không chờ
	local s = TAM[id]
	if s then if not s.kq then giamSat() end return s end
	local im = Instance.new("ImageLabel") im.Name = "d" .. id im.BackgroundTransparency = 1 im.Size = UDim2.fromScale(.1, .1) im.Image = duongTam(id, "rbx") im.Parent = khoDo()
	s = { pt = "rbx", t0 = os.clock(), pb = im } TAM[id] = s
	giamSat()
	return s
end
local function tamHut(ids, r) local id = ids and ids[r[1]] local s = id and TAM[id] return s and s.kq == "hut" and id or nil end
local function khung(m)
	local o = ST[m]
	if o and o.canv[1] and o.canv[1].e.Parent and o.canv[1].e:IsDescendantOf(workspace) then return o end
	local K = M.TI_LE
	o = { canv = {} }
	for _, d in m.PhuKien.Mat:GetChildren() do
		local g = d:FindFirstChild("TFE") if g then g:Destroy() end
		g = Instance.new("SurfaceGui") g.Name = "TFE" g.Face = Enum.NormalId.Front g.SizingMode = Enum.SurfaceGuiSizingMode.FixedSize
		local spt = d:GetAttribute("SPT")
		g.CanvasSize = Vector2.new(d.Size.X / spt * 256 * K, 256 * K) g.ClipsDescendants = true g.LightInfluence = 1 g.Brightness = 1
		local c = Instance.new("Frame") c.Name = "Canvas" c.BackgroundTransparency = 1 c.BorderSizePixel = 0 c.Size = UDim2.fromOffset(256 * K, 256 * K)
		local ty, ha = m:GetAttribute("MatTyLe") or 1, m:GetAttribute("MatHa") or 0 -- thu mặt quanh tâm + hạ (đơn vị canvas 256)
		c.Position = UDim2.fromOffset((-d:GetAttribute("U") / 1.83 * 256 + 128 * (1 - ty)) * K, (128 * (1 - ty) + ha) * K) c.Parent = g
		if ty ~= 1 then local us = Instance.new("UIScale") us.Scale = ty us.Parent = c end
		local l = {}
		for i, n in LOP do local im = Instance.new("ImageLabel") im.Name = n im.BackgroundTransparency = 1 im.AnchorPoint = Vector2.new(.5, .5) im.ZIndex = i im.Visible = false im.Parent = c l[n] = im end
		g.Parent = d table.insert(o.canv, l)
	end
	local h = 7 for i = 1, #m.Name do h = (h * 31 + m.Name:byte(i)) % 997 end
	o.seed, o.per = h / 997 * 2.2, 2.2 + (h % 41) / 100
	ST[m] = o
	return o
end
local function mau(tr, t)
	local n = #tr
	if t <= tr[1][1] then return tr[1] end
	for i = 1, n - 1 do
		local a, b = tr[i], tr[i + 1]
		if t <= b[1] then
			local x = (t - a[1]) / math.max(b[1] - a[1], 1e-6) x = x * x * (3 - 2 * x)
			local r = {} for k = 1, 7 do r[k] = a[k] + (b[k] - a[k]) * x end
			return r
		end
	end
	return tr[n]
end
local function hien(o, n, ids, r, k, kep)
	local K = M.TI_LE
	for _, l in o.canv do
		local im = l[n]
		if not r then im.Visible = false else
			im.Visible = true local id = ids[r[1]] im.Image = duongTam(id, id ~= "0" and theoDoi(id).pt or "rbx") NHAN[im] = true im.ImageRectOffset = Vector2.new(r[2], r[3]) im.ImageRectSize = Vector2.new(r[4], r[5])
			im.Position = UDim2.fromOffset((r[6] + r[4] / 2 + k[2]) * K, (r[7] + r[5] / 2 + k[3]) * K)
			im.Size = UDim2.fromOffset(r[4] * k[4] * (kep or 1) * K, r[5] * k[5] * (kep or 1) * K) im.Rotation = k[6] im.ImageTransparency = 1 - k[7]
		end
	end
end
-- true | false, lý do (mã cấm / tuổi chưa nạp / không có ô / không có clip / tấm của mã đã hụt cả hai đường tải). KHÔNG chờ.
function M.kiemMa(khoa, tu)
	local R, ids = RECT[tu], IDS[tu]
	if not R then return false, "tuổi chưa nạp: " .. tostring(tu) end
	if (CAM["*"] and CAM["*"][khoa]) or (CAM[tu] and CAM[tu][khoa]) then return false, "mã cấm: " .. tostring(khoa) end
	if not R[khoa .. "e"] then return false, "không có ô mắt: " .. tostring(khoa) .. " (" .. tu .. ")" end
	if not CLIP[khoa] then return false, "không có clip: " .. tostring(khoa) end
	local bo = tonumber(khoa) <= 36 and "g" or "h"
	for _, ten in { khoa .. "b", khoa .. "e", khoa .. "m", khoa .. "f", bo .. "k", bo .. "vnghi" } do
		local r = R[ten]
		local id = r and tamHut(ids, r)
		if id then return false, "tấm tải hụt: " .. tostring(TEN[id]) .. " (id " .. id .. ", mã " .. khoa .. ")" end
	end
	return true
end
function M.dat(m, khoa, tuoi2)
	local tu = tuoi2 or m:GetAttribute("Tuoi")
	local ok, ly = M.kiemMa(khoa, tu)
	if not ok then return false, ly end
	local o = khung(m) o.khoa, o.tuoi = khoa, tu
	M.ve(m, 0.6)
	return true
end
function M.noi(m, vis) khung(m).vis = vis end
-- t = giây kể từ lúc đổi mặt
function M.ve(m, t)
	local o = khung(m) if not o.khoa then return end
	local R, ids, c = RECT[o.tuoi], IDS[o.tuoi], CLIP[o.khoa]
	local u = t
	if c.lap then if u > c.dur then u = c.lap + (u - c.lap) % math.max(c.dur - c.lap, .01) end elseif u > c.dur then local a = c.dur * .45 local L = c.dur - a local x = (u - c.dur) % (2 * L) u = x < L and c.dur - x or a + (x - L) end -- 26/11: clip không lặp chạy qua lại nửa sau (trước: đứng hình sau ~1 s, người xem thấy như mặt tắt)
	local tho = math.sin(2 * math.pi * t / 3.2)
	local bo = tonumber(o.khoa) <= 36 and "g" or "h"
	for _, n in LOP do
		local r = R[o.khoa .. n]
		if not r and n == "m" and R[o.khoa .. "e"] then r = R[bo .. "vnghi"] or R["gvnghi"] end -- 26/11: tre-em 07 thiếu ô miệng → dùng miệng nghỉ (trước: mặt mất miệng ở 44.1, ~t157)
		if r then
			local k = c.tr[n] and mau(c.tr[n], u) or { 0, 0, 0, 1, 1, 0, 1 }
			k = table.clone(k) k[3] += tho * .6
			local rr, kep = r, nil
			if n == "e" and not KHONG_CHOP[o.khoa] and R[bo .. "k"] then
				if (t + o.seed) % o.per < .12 and t > .3 then
					local b = R[bo .. "k"] kep = math.min(r[4] / b[4], 1.15)
					rr = { b[1], b[2], b[3], b[4], b[5], r[6] + r[4] / 2 - b[4] / 2, r[7] + r[5] / 2 - b[5] / 2 }
				end
			elseif n == "m" and o.vis then
				local b = R[bo .. "v" .. o.vis] or R["gv" .. o.vis]
				if b then rr = b k = { 0, 0, tho * .6, 1, 1, 0, 1 } end
			end
			hien(o, n, ids, rr, k, kep)
		else hien(o, n) end
	end
end
function M.tat(m) local o = khung(m) o.khoa = nil for _, n in LOP do hien(o, n) end end
M.IDS = IDS -- 26/11: lộ bảng id sprite sheet để client tải trước
local function dsTuoi(ds) if type(ds) == "string" then return { ds } end if ds then return ds end local t = {} for tu in IDS do table.insert(t, tu) end return t end -- mặc định: mọi nhóm tuổi đã nạp
-- Tải trước bằng ImageLabel (PreloadAsync nhận chuỗi id trả Failure). Chờ tối đa M.CHO_TOI_DA giây, không treo. Trả số tấm.
function M.taiTruoc(ds)
	local ls = {}
	for _, tu in dsTuoi(ds) do for _, id in IDS[tu] or {} do if id ~= "0" then table.insert(ls, theoDoi(id).pb) end end end
	local xong = false
	task.spawn(function() pcall(function() game:GetService("ContentProvider"):PreloadAsync(ls) end) xong = true end)
	local t0 = os.clock() while not xong and os.clock() - t0 < M.CHO_TOI_DA do task.wait(.1) end
	return #ls
end
-- Cổng đầu phiên: kiểm các tấm của tuổi (chuỗi | danh sách | nil = mọi tuổi đã nạp). Chờ có giới hạn trừ khi khongCho.
-- Trả { ok = mọi tấm đạt, dat = {tên}, hut = {tên}, cho = {tên}, chiTiet = { [tên] = { id, duong = "rbx"|"url", kq } } }
function M.kiemTai(ds, khongCho)
	local ten = {}
	for _, tu in dsTuoi(ds) do for i, id in IDS[tu] or {} do if id ~= "0" then theoDoi(id) ten[tu .. "-" .. i] = id end end end
	local t0 = os.clock()
	while not khongCho and os.clock() - t0 < M.CHO_TOI_DA do
		local con = false for _, id in ten do if not TAM[id].kq then con = true end end
		if not con then break end
		task.wait(.2)
	end
	local kq = { ok = true, dat = {}, hut = {}, cho = {}, chiTiet = {} }
	for tn, id in ten do
		local s = TAM[id]
		kq.chiTiet[tn] = { id = id, duong = s.pt, kq = s.kq or "cho" }
		table.insert(s.kq == "ok" and kq.dat or s.kq == "hut" and kq.hut or kq.cho, tn)
		if s.kq ~= "ok" then kq.ok = false end
	end
	table.sort(kq.dat) table.sort(kq.hut) table.sort(kq.cho)
	return kq
end
return M
]====]
return "TuanFaceEmoticon ok " .. #s.Source
