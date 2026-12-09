--[[ Direct Foundation · dien.luau — áp tư thế R6 + IK tay + hướng nhìn + đạo cụ theo tay + mặt TFE + nội suy khoá.
Công cụ chung, không chứa dữ liệu tập. Dùng riêng từng hàm được, không bắt buộc trình tự.
Gộp từ: 02B b5/dang.luau (áp tư thế, chạm sàn), 02B b7/may.luau (nội suy khoá), 02C code/phim.luau (IK điểm thế giới, góc nghỉ chuẩn).

  local DV = _G.DF_NAP("tools/v32di/direct/dien.luau")
  local S = DV.DT.tai(ds, t, DV.GOC.dung)              -- DongTac (tools/v32di/direct/DongTac.luau), không đổi
  DV.dung(m, S, pos, yaw, { hRw = Vector3, ghe = yMatGhe })
  DV.nhin(m, S, nguoiKia, .8)                          -- nhìn người khác: gọi SAU khi đã đặt xong mọi người (tất định khi tua)
  DV.gan(vat, m, "R", CFrame.new(0, 0, -.3))           -- đạo cụ bám tay phải
  DV.mat(m, "vui")                                     -- TFE, chỉ gọi lại khi mã đổi

Góc nghỉ (sửa lỗi 02C nạp lại sai khớp): hướng nghỉ của C0 lấy từ C1.Rotation (R6 chuẩn: C0 và C1 cùng hướng lúc nghỉ,
mà công cụ không bao giờ đổi C1), vị trí lấy từ thuộc tính đã lưu hoặc C0 lúc đầu. Mỗi lần áp tính lại từ góc nghỉ,
nên kết quả tại một t không phụ thuộc lần gọi trước, nạp lại code hay tua tới/lùi.
]]
local M = {}
local V, CF, A = Vector3.new, CFrame.new, CFrame.Angles
local XUONG = V(0, -1, 0)
local KHOP = { "Neck", "RootJoint", "Left Shoulder", "Right Shoulder", "Left Hip", "Right Hip" }

-- ===== góc nghỉ =====
local function nghi(j)
	local p = j:GetAttribute("DF_C0Nghi")
	if typeof(p) ~= "Vector3" then
		local cu = j:GetAttribute("C0Goc") or j:GetAttribute("C0_goc") -- 02B / 02C đã lưu: chỉ tin phần vị trí
		p = typeof(cu) == "CFrame" and cu.Position or j.C0.Position
		j:SetAttribute("DF_C0Nghi", p)
	end
	return CF(p) * j.C1.Rotation
end
M.nghi = nghi
local function khop(m)
	local T = m:FindFirstChild("Torso", true)
	local H = m:FindFirstChild("HumanoidRootPart", true)
	local k = { T = T, H = H }
	k.RootJoint = H and (H:FindFirstChild("RootJoint") or H:FindFirstChildWhichIsA("Motor6D"))
	for _, n in KHOP do if n ~= "RootJoint" then k[n] = T and T:FindFirstChild(n) end end
	return k
end
M.khop = khop
-- đưa mọi khớp về nghỉ
function M.ve_nghi(m)
	local k = khop(m)
	for _, n in KHOP do if k[n] then k[n].C0 = nghi(k[n]) end end
end
-- độ lệch hướng (rad) giữa C0 hiện tại và nghỉ, để kiểm sau nạp lại
function M.lech_nghi(m)
	local k, ra = khop(m), {}
	for _, n in KHOP do local j = k[n]
		if j then local _, g = (nghi(j).Rotation:Inverse() * j.C0.Rotation):ToAxisAngle() ra[n] = math.abs(g) end end
	return ra
end

local function xoay(j, R, dich)
	local c = nghi(j)
	j.C0 = CF(c.Position + (dich or Vector3.zero)) * R * c.Rotation
end
local function quay(a, b)
	local tr = a:Cross(b)
	if tr.Magnitude < 1e-5 then return b:Dot(a) > 0 and CFrame.identity or A(math.pi, 0, 0) end
	return CFrame.fromAxisAngle(tr.Unit, math.atan2(tr.Magnitude, a:Dot(b)))
end
local function g(S, k) return S[k] or 0 end

-- tư thế gốc: DongTac.GOC + nằm ngửa/nằm sấp (từ 02B may.luau)
local okDT, DT = pcall(function() return _G.DF_NAP and _G.DF_NAP("tools/v32di/direct/DongTac.luau") end)
local function tron(a, b) local o = table.clone(a) for k, v in b do o[k] = v end return o end
M.GOC = {}
if okDT and DT then
	M.DT = DT
	for k, v in DT.GOC do M.GOC[k] = v end
	M.GOC.nam = tron(DT.GOC.dung, { nod = -.9, anchorRx = -1.52, kneeL = .2, kneeR = .2, hipL = .1, hipR = .1, abL = .3, abR = .3, shL = 1.2, shR = 1.2 })
	M.GOC.sap = tron(DT.GOC.dung, { anchorRx = -1.5, shL = 1.45, shR = 1.45, abL = .12, abR = .12, elL = 0, elR = 0, nod = -.75, hipL = 0, hipR = 0, kneeL = 0, kneeR = 0 })
end

-- ===== áp tư thế S (bảng tham số DongTac) lên R6; trả true nếu là ngồi =====
-- Khung: thân Roblox -Z = trước; DongTac x+ = trái, z+ = trước → đổi dấu X, Z của điểm tay. R6 không có khuỷu/gối.
local function huong_tay(k, n, S, don, yv)
	local j = k[n == "L" and "Left Shoulder" or "Right Shoulder"]
	local ben = n == "L" and -1 or 1
	local R = A(0, 0, ben * g(S, "ab" .. n)) * A(g(S, "sh" .. n), 0, 0)
	local d = R * (XUONG * .5 + A(g(S, "el" .. n), 0, 0) * XUONG * .5)
	local h, w = S["h" .. n], math.min(S["v" .. n] or 1, 1)
	if h and w > 0 then
		local den = (V(-h.X, h.Y, -h.Z) * don + V(0, yv, 0)) - V(nghi(j).Position.X, yv, 0)
		if den.Magnitude > 1e-3 then d = d.Unit:Lerp(den.Unit, w) end
	end
	return j, d
end
function M.dat(m, S)
	local k = khop(m)
	local T = k.T
	local L, R = k["Left Shoulder"], k["Right Shoulder"]
	local don = math.abs(nghi(L).Position.X - nghi(R).Position.X) / 3 -- điểm tay DongTac tính theo bề ngang vai → hợp mọi body
	local yv = nghi(L).Position.Y
	local cui = g(S, "spine") + g(S, "pelvis")
	local Rg = A(g(S, "anchorRx"), 0, 0) * A(0, g(S, "yaw") + g(S, "pelvisTw") + g(S, "spineTw"), 0) * A(0, 0, -g(S, "pelvisSide") - g(S, "spineSide")) * A(-cui, 0, 0)
	local cao = T.Size.Y
	xoay(k.RootJoint, Rg, V(0, -g(S, "drop") * cao + g(S, "dy") * cao / 2, -g(S, "dz") * cao / 2))
	xoay(k.Neck, A(0, g(S, "turn"), 0) * A(-g(S, "nod"), 0, 0) * A(0, 0, g(S, "tilt")))
	for _, n in { "L", "R" } do local j, d = huong_tay(k, n, S, don, yv) xoay(j, quay(XUONG, d.Unit) * A(0, g(S, "twA" .. n), 0)) end -- T4: xoắn dọc tay twAL/twAR (mặc định 0; KHÔNG dùng twL/twR vì thinking đã đặt twR = .2 từ trước)
	local ngoi = g(S, "hipL") > 1.2 and g(S, "hipR") > 1.2
	for n, ben in { L = -1, R = 1 } do
		local hp = ngoi and g(S, "hip" .. n) or g(S, "hip" .. n) - g(S, "knee" .. n) * .4
		xoay(k[(n == "L" and "Left" or "Right") .. " Hip"], A(0, 0, ben * g(S, "abd" .. n)) * A(hp + cui, 0, 0) * A(0, g(S, "twH" .. n), 0)) -- T4: xoắn dọc chân twHL/twHR (mặc định 0)
	end
	return ngoi
end

-- ===== đo =====
local function bien(m, tren)
	local v, pk = tren and -math.huge or math.huge, m:FindFirstChild("PhuKien")
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < .9 and p.Name ~= "HumanoidRootPart" and (tren or not (pk and p:IsDescendantOf(pk))) then
			local c, h = p.CFrame, p.Size / 2
			local e = math.abs(c.RightVector.Y) * h.X + math.abs(c.UpVector.Y) * h.Y + math.abs(c.LookVector.Y) * h.Z
			v = tren and math.max(v, c.Y + e) or math.min(v, c.Y - e)
		end
	end
	return v
end
function M.day(m) return bien(m, false) end -- điểm thấp nhất khối nhìn thấy (bỏ HRP, PhuKien)
function M.dinh(m) return bien(m, true) end
local function mong(m)
	local T = m:FindFirstChild("Torso", true)
	return T.Position.Y - T.Size.Y / 2 + (m:GetAttribute("MongBu") or 0) * T.Size.Y
end

-- ===== hậu kỳ sau khi đặt: tay theo điểm thế giới, đầu nhìn điểm =====
local function diem(x)
	if typeof(x) == "Vector3" then return x end
	if typeof(x) == "Instance" then
		local h = x:IsA("Model") and x:FindFirstChild("Head", true)
		if h then return h.Position end
		return x:IsA("Model") and x:GetPivot().Position or x.Position
	end
end
local function tay_the_gioi(k, n, W)
	local j = k[n == "L" and "Left Shoulder" or "Right Shoulder"]
	local c = nghi(j)
	local den = k.T.CFrame:PointToObjectSpace(W) - c.Position
	if den.Magnitude > 1e-3 then xoay(j, quay(XUONG, den.Unit)) end
end
-- giới hạn quay đầu (rad); w = trọng số 0..1
M.NHIN = { ngang = 1.15, doc = .7 }
local function nhin_k(k, S, W, w)
	local co = k.T.CFrame * nghi(k.Neck).Position
	local l = (k.T.CFrame - k.T.Position):PointToObjectSpace(W - co)
	-- thân R6: -Z trước, +Y lên (khung Torso)
	local yaw = math.atan2(-l.X, -l.Z)
	local pit = math.atan2(l.Y, math.sqrt(l.X * l.X + l.Z * l.Z))
	local turn = g(S, "turn") + math.clamp(yaw, -M.NHIN.ngang, M.NHIN.ngang) * w
	local nod = g(S, "nod") - math.clamp(pit, -M.NHIN.doc, M.NHIN.doc) * w
	xoay(k.Neck, A(0, turn, 0) * A(-nod, 0, 0) * A(0, 0, g(S, "tilt")))
end

-- quay đầu nhìn điểm / người (gọi sau khi mọi người đã đặt xong khung này)
function M.nhin(m, S, dich, w)
	local W = diem(dich)
	if W then nhin_k(khop(m), S, W, w or 1) end
end

--[[ đặt người: chân chạm pos.Y (ngồi + o.ghe: mông chạm o.ghe), quay theo yaw (rad)
o = { ghe = y, nhin = Vector3|Part, nhin_w = 0..1 (mặc định 1), hLw/hRw = Vector3 (tay theo điểm thế giới), nang = stud }
Nhìn vào NGƯỜI KHÁC: đặt mọi người trước, rồi mới gọi M.nhin(m, S, nguoi_kia) cho từng người theo thứ tự cố định.
Nếu nhìn ngay trong dung() vào người chưa đặt khung này, kết quả phụ thuộc khung trước (đo được 132° khi tua lùi).
]]
function M.dung(m, S, pos, yaw, o)
	o = o or {}
	local ngoi = M.dat(m, S)
	m:PivotTo(CF(pos) * A(0, yaw or 0, 0))
	local ghe = o.ghe or o[1]
	local thap = (ghe and ngoi) and mong(m) or M.day(m)
	local muc = (ghe and ngoi) and ghe or pos.Y
	m:PivotTo(m:GetPivot() + V(0, muc - thap + (o.nang or 0), 0))
	if o.hLw or o.hRw or o.nhin then
		local k = khop(m)
		if o.hLw then tay_the_gioi(k, "L", o.hLw) end
		if o.hRw then tay_the_gioi(k, "R", o.hRw) end
		local W = o.nhin and diem(o.nhin)
		if W then nhin_k(k, S, W, o.nhin_w or 1) end
	end
	return ngoi
end

-- ===== đạo cụ theo tay (Anchored, đặt lại mỗi khung; không weld nên tua tới/lùi vẫn đúng) =====
function M.tay(m, ben)
	local a = m:FindFirstChild(ben == "L" and "Left Arm" or "Right Arm", true)
	return a.CFrame * CF(0, -a.Size.Y / 2 + .15, 0)
end
function M.gan(vat, m, ben, lech)
	local cf = M.tay(m, ben) * (lech or CFrame.identity)
	if vat:IsA("Model") then vat:PivotTo(cf) else vat.CFrame = cf end
	return cf
end

-- ===== mặt TFE: so với thuộc tính MatHien do TFE ghi (không giữ biến riêng → nạp lại code không lệch) =====
-- trả ok, lỗi. TFE lấy từ _G.TFE hoặc KIT_LOI.Mat.TuanFaceEmoticon
function M.tfe()
	if _G.TFE then return _G.TFE end
	local kl = game:GetService("ReplicatedStorage"):FindFirstChild("KIT_LOI", true) or workspace:FindFirstChild("KIT_LOI", true)
	local md = kl and kl:FindFirstChild("TuanFaceEmoticon", true)
	if md then _G.TFE = require(md) end
	return _G.TFE
end
function M.mat(m, khoa, tuoi, ep)
	local TFE = M.tfe()
	if not TFE then return false, "không có TFE" end
	-- TFE chung (tools/mat_dong/tfe_chung) không có .ma và không ghi MatHien: tự chuẩn hoá mã + ghi MatHien ở đây
	-- (trước 09/12: gọi TFE.ma nil -> lỗi bị pcall nuốt -> mặt không bao giờ đặt, ra mặt mặc định)
	local ma = TFE.ma and TFE.ma(khoa) or string.format("%02d", tonumber(khoa) or 0)
	if tonumber(khoa) == nil then ma = tostring(khoa) end
	if not ep and m:GetAttribute("MatHien") == ma then return true end
	local ok, ly = TFE.dat(m, ma, tuoi or m:GetAttribute("Tuoi"))
	if ok then m:SetAttribute("MatHien", ma) end
	return ok, ly
end

-- ===== nội suy khoá: ks = {{t, v1, v2, ...}, ...}; số / Vector3 / CFrame nội suy êm, kiểu khác lấy giá trị bên trái =====
local function ss(x) x = math.clamp(x, 0, 1) return x * x * (3 - 2 * x) end
M.ss = ss
function M.noi(ks, t)
	if t <= ks[1][1] then return ks[1] end
	for i = 1, #ks - 1 do
		local a, b = ks[i], ks[i + 1]
		if t <= b[1] then
			local x = (t - a[1]) / math.max(b[1] - a[1], 1e-6)
			x = a.thang and math.clamp(x, 0, 1) or ss(x)
			local r = { t }
			for k = 2, math.max(#a, #b) do
				local va, vb = a[k], b[k]
				local ta, tb = typeof(va), typeof(vb)
				if ta == "number" and tb == "number" then r[k] = va + (vb - va) * x
				elseif ta == tb and (ta == "Vector3" or ta == "CFrame") then r[k] = va:Lerp(vb, x)
				else r[k] = (t >= b[1]) and vb or va end
			end
			return r
		end
	end
	return ks[#ks]
end
function M.cuoi(ks, t) local r = ks[1] for _, k in ks do if t >= k[1] then r = k end end return r end

return M
