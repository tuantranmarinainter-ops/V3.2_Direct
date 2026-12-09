--[[ Direct Foundation · kiem_khung.luau — đo khung hình bằng số để HỖ TRỢ đạo diễn. Không sửa máy, không chấm đạt/không đạt.
Mỗi cảnh báo có: thời điểm, vai, loại, số đo, nguyên nhân. Quay lưng, che một phần, cận cắt người, đứng yên… có thể là chủ ý:
AI tự quyết. Raycast chỉ là gợi ý: luôn xem ảnh thật trước khi kết luận.

  local K = _G.DF_NAP("tools/v32di/direct/kiem_khung.luau")
  K.KHUNG = { x0 = .062, y0 = 0, x1 = .92, y1 = 1 }  -- vùng crop trong viewport (tỉ lệ 0..1), lấy từ  ghep.py do-khung
  K.XOAY = 90                                       -- ảnh xoay khi chụp (--xoay 90): số đo quy về khung cuối
  local bc = K.quet(P.dat, { 0, 1.2, 2.5, 3.9 }, { m1, m2 }, { dao_cu = { workspace.DaoCu }, vat = { workspace.DaoCu.Cup } })
  print(K.chu(bc))

Số đo mỗi vai: u,v (tâm mặt trong khung cuối, 0..1, gốc trên-trái), co_dau (% chiều cao khung), goc_mat (0° = nhìn thẳng máy,
180° = quay lưng), cat (phần hộp bao ngoài khung theo cạnh), che (số điểm mặt bị chắn / 3 + vật chắn).
Raycast tạm bật CanQuery cho phụ kiện/tóc (CanQuery=false) rồi trả lại đúng giá trị cũ, kể cả khi lỗi.
]]
local K = { KHUNG = { x0 = 0, y0 = 0, x1 = 1, y1 = 1 }, XOAY = 0 }
K.NGUONG = { cat = .25, co_dau_nho = 1.5, quay_lung = 110, dung_yen = .02, dung_yen_giay = .8 }
local V = Vector3.new

-- toạ độ màn hình → khung cuối (0..1)
local function khung_cuoi(cam, w)
	local p = cam:WorldToViewportPoint(w)
	local truoc = p.Z > 0 -- trước máy (cờ thứ 2 của WorldToViewportPoint là "trong viewport", không dùng)
	local vs = cam.ViewportSize
	local k = K.KHUNG
	local sx = (p.X / vs.X - k.x0) / (k.x1 - k.x0)
	local sy = (p.Y / vs.Y - k.y0) / (k.y1 - k.y0)
	if K.XOAY == 90 then return sy, 1 - sx, truoc, p.Z end -- PIL rotate(90) ngược chiều kim đồng hồ
	if K.XOAY == -90 or K.XOAY == 270 then return 1 - sy, sx, truoc, p.Z end
	return sx, sy, truoc, p.Z
end
K.khung_cuoi = khung_cuoi

local function hop(m)
	local u0, v0, u1, v1, co = math.huge, math.huge, -math.huge, -math.huge, false
	local cam = workspace.CurrentCamera
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < .9 and p.Name ~= "HumanoidRootPart" then
			local h = p.Size / 2
			for _, s in { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) } do
				local u, v, truoc = khung_cuoi(cam, (p.CFrame * CFrame.new(h * s)).Position)
				if truoc then co = true u0, v0, u1, v1 = math.min(u0, u), math.min(v0, v), math.max(u1, u), math.max(v1, v) end
			end
		end
	end
	return co and { u0, v0, u1, v1 } or nil
end

-- bật CanQuery tạm cho mọi BasePart đang tắt (tóc, phụ kiện, đồ trang trí); trả bảng cũ để khôi phục
local function bat_query()
	local cu = {}
	for _, p in workspace:GetDescendants() do
		if p:IsA("BasePart") and not p.CanQuery and p.Transparency < .9 and p.Name ~= "DF_MAN" then cu[p] = false p.CanQuery = true end
	end
	return cu
end
local function tra_query(cu) for p, v in cu do if p.Parent then p.CanQuery = v end end end

local function loai_vat(hit, m, vai, dc)
	if hit:IsDescendantOf(m) then
		local acc = hit:FindFirstAncestorWhichIsA("Accessory")
		if hit.Name == "Head" or (hit.Parent and hit.Parent.Name == "Head") then return nil end
		local pk = m:FindFirstChild("PhuKien")
		local matK = pk and pk:FindFirstChild("Mat")
		if matK and hit:IsDescendantOf(matK) then return nil end -- dải mặt TFE của Character Kit = chính mặt
		return "của chính vai: " .. (acc and acc.Name or (hit.Parent and hit.Parent.Name .. "/" or "") .. hit.Name)
	end
	for _, x in vai do if x ~= m and hit:IsDescendantOf(x) then return "người khác: " .. x.Name end end
	for _, f in dc or {} do if hit:IsDescendantOf(f) then return "đạo cụ: " .. hit.Name end end
	return "bối cảnh: " .. hit:GetFullName():gsub("^Workspace%.", "")
end

-- tia từ máy tới điểm; bỏ qua vật gần như trong suốt (tối đa 6 lần)
local function tia(goc, dich, bo)
	local rp = RaycastParams.new()
	rp.FilterType = Enum.RaycastFilterType.Exclude
	local ds = table.clone(bo)
	for _ = 1, 6 do
		rp.FilterDescendantsInstances = ds
		local r = workspace:Raycast(goc, (dich - goc) * .995, rp)
		if not r then return nil end
		if r.Instance.Transparency < .7 then return r.Instance end
		table.insert(ds, r.Instance)
	end
end

local function mot_vai(m, vai, o, t, ra, cb)
	local cam = workspace.CurrentCamera
	local h = m:FindFirstChild("Head", true)
	if not h then return end
	local mat = (h.CFrame * CFrame.new(0, 0, -h.Size.Z / 2 * .9)).Position
	local u, v, truoc, sau = khung_cuoi(cam, mat)
	-- cỡ đầu = chiều cao hộp chiếu của Head + tóc/mũ/phụ kiện gắn quanh đầu (theo chiều dọc khung cuối)
	local vT, vD, r = math.huge, -math.huge, h.Size.Magnitude * .9
	for _, p in m:GetDescendants() do
		if p:IsA("BasePart") and p.Transparency < .9 and (p == h or ((p.Position - h.Position).Magnitude < r and p:FindFirstAncestor("PhuKien"))) then
			local s = p.Size / 2
			for _, k in { V(1, 1, 1), V(1, 1, -1), V(1, -1, 1), V(1, -1, -1), V(-1, 1, 1), V(-1, 1, -1), V(-1, -1, 1), V(-1, -1, -1) } do
				local _, vv, tr = khung_cuoi(cam, (p.CFrame * CFrame.new(s * k)).Position)
				if tr then vT, vD = math.min(vT, vv), math.max(vD, vv) end
			end
		end
	end
	local co_dau = (truoc and vD > vT) and (vD - vT) * 100 or 0
	local toi = (cam.CFrame.Position - h.Position).Unit
	local goc_mat = math.deg(math.acos(math.clamp(h.CFrame.LookVector:Dot(toi), -1, 1)))
	local b = hop(m)
	local cat = {}
	if b then
		local du, dv = math.max(b[3] - b[1], 1e-6), math.max(b[4] - b[2], 1e-6)
		if b[1] < 0 then cat.trai = -b[1] / du end
		if b[3] > 1 then cat.phai = (b[3] - 1) / du end
		if b[2] < 0 then cat.tren = -b[2] / dv end
		if b[4] > 1 then cat.duoi = (b[4] - 1) / dv end
	end
	-- che mặt: 3 điểm (giữa mặt, hai mắt)
	local che, vat = 0, {}
	if truoc then
		for _, dx in { 0, -.22, .22 } do
			local d = (h.CFrame * CFrame.new(h.Size.X * dx, h.Size.Y * (dx == 0 and 0 or .08), -h.Size.Z / 2 * .9)).Position
			local hit = tia(cam.CFrame.Position, d, { workspace:FindFirstChild("DF_MAN") })
			local l = hit and loai_vat(hit, m, vai, o.dao_cu)
			if l then che += 1 vat[l] = true end
		end
	end
	local vl = {} for k in vat do table.insert(vl, k) end
	local so = { t = t, vai = m.Name, u = u, v = v, truoc_may = truoc, xa = sau, co_dau = co_dau, goc_mat = goc_mat, cat = cat, che = che, vat_che = vl }
	table.insert(ra, so)
	local N = K.NGUONG
	local function bao(loai, ly_do) table.insert(cb, { t = t, vai = m.Name, loai = loai, ly_do = ly_do }) end
	if not truoc then bao("sau_may", "mặt nằm sau máy")
	elseif u < 0 or u > 1 or v < 0 or v > 1 then bao("mat_ngoai_khung", string.format("tâm mặt u=%.2f v=%.2f", u, v)) end
	for canh, x in cat do if x > N.cat then bao("cat_nguoi", string.format("%.0f%% hộp bao ra ngoài cạnh %s", x * 100, canh)) end end
	if che > 0 then bao("mat_bi_che", string.format("%d/3 điểm mặt bị chắn bởi %s", che, table.concat(vl, "; "))) end
	if truoc and goc_mat > N.quay_lung then bao("quay_lung", string.format("mặt lệch máy %.0f°", goc_mat)) end
	if truoc and co_dau < N.co_dau_nho and u >= 0 and u <= 1 then bao("dau_nho", string.format("đầu cao %.1f%% khung", co_dau)) end
end

-- đo trạng thái hiện tại (đã gọi dat(t) trước); vai = danh sách Model
function K.kiem(vai, o, t)
	o = o or {}
	local ra, cb = {}, {}
	local cu = bat_query()
	local ok, e = pcall(function()
		for _, m in vai do mot_vai(m, vai, o, t, ra, cb) end
		for _, x in o.vat or {} do -- vật quan trọng (đạo cụ chính, bảng chữ): chỉ đo phần ra ngoài khung
			local b = hop(x)
			if not b then table.insert(cb, { t = t, vai = x.Name, loai = "vat_ngoai_khung", ly_do = "không thấy trước máy" })
			else
				local du, dv = math.max(b[3] - b[1], 1e-6), math.max(b[4] - b[2], 1e-6)
				local cat = { trai = -b[1] / du, phai = (b[3] - 1) / du, tren = -b[2] / dv, duoi = (b[4] - 1) / dv }
				for canh, v in cat do if v > .02 then table.insert(cb, { t = t, vai = x.Name, loai = "vat_cat_mep", ly_do = string.format("%.0f%% ra ngoài cạnh %s", math.min(v, 1) * 100, canh) }) end end
			end
		end
	end)
	tra_query(cu)
	if not ok then error(e) end
	return { so = ra, canh_bao = cb }
end

-- quét các mốc (đầu/giữa/cuối shot + mốc hành động quan trọng do AI chọn); vai = danh sách hoặc function(t) -> danh sách
function K.quet(dat, moc, vai, o)
	local tong = { so = {}, canh_bao = {} }
	for _, t in moc do
		dat(t)
		local ds = type(vai) == "function" and vai(t) or vai
		local r = K.kiem(ds, o, t)
		for _, x in r.so do table.insert(tong.so, x) end
		for _, x in r.canh_bao do table.insert(tong.canh_bao, x) end
	end
	return tong
end

-- đứng yên: lấy mẫu dày, đo dịch chuyển lớn nhất của các khối mỗi vai (và máy, tên "MÁY") giữa hai mẫu liền nhau;
-- báo đoạn yên ≥ dung_yen_giay. Đứng yên có thể là chủ ý (khoảnh khắc lặng): AI tự quyết.
function K.dung_yen(dat, t0, t1, buoc, vai)
	buoc = buoc or 1 / 12
	local N, ra = K.NGUONG, {}
	local truoc, bat_dau = {}, {}
	local function chup(m) local r = {} for _, p in m:GetDescendants() do if p:IsA("BasePart") and p.Name ~= "HumanoidRootPart" then r[p] = p.Position end end return r end
	local MAY = { Name = "MÁY" }
	local t = t0
	while t <= t1 + 1e-6 do
		dat(t)
		local ds = table.clone(type(vai) == "function" and vai(t) or vai)
		table.insert(ds, MAY)
		for _, m in ds do
			local now
			if m == MAY then local c = workspace.CurrentCamera.CFrame now = { p = c.Position, l = c.Position + c.LookVector * 10 }
			else now = chup(m) end
			local p = truoc[m]
			if p then
				local mx = 0 for k, x in now do if p[k] then mx = math.max(mx, (x - p[k]).Magnitude) end end
				if mx < N.dung_yen then bat_dau[m] = bat_dau[m] or (t - buoc)
				elseif bat_dau[m] then
					if t - buoc - bat_dau[m] >= N.dung_yen_giay then table.insert(ra, { vai = m.Name, tu = bat_dau[m], den = t - buoc }) end
					bat_dau[m] = nil
				end
			end
			truoc[m] = now
		end
		t += buoc
	end
	for m, b in bat_dau do if t1 - b >= N.dung_yen_giay then table.insert(ra, { vai = m.Name, tu = b, den = t1 }) end end
	return ra
end

-- in gọn
function K.chu(bc)
	local d = {}
	for _, s in bc.so do
		local cat = {} for k, x in s.cat do table.insert(cat, string.format("%s %.0f%%", k, x * 100)) end
		table.insert(d, string.format("t=%.2f %s mặt(%.2f,%.2f) đầu %.1f%% góc %.0f° cắt[%s] che %d/3 %s", s.t, s.vai, s.u, s.v, s.co_dau, s.goc_mat,
			table.concat(cat, ","), s.che, table.concat(s.vat_che, "; ")))
	end
	for _, c in bc.canh_bao or {} do table.insert(d, string.format("! t=%.2f %s %s: %s", c.t, c.vai, c.loai, c.ly_do)) end
	return table.concat(d, "\n")
end

return K
