--[[ V3.2_Di T6 (phần Luau) · K0: mở tập.
Controller đã nạp tools/v32di/direct/nap.luau (có _G.DF_NAP, _G.DF_GOC).
  local K0 = _G.DF_NAP("tools/v32di/k0.luau")
  local r = K0.mo("rua_xe_di", { dang = "chuan" })   -- -> { ok, loi = {string}, goc = Model|nil, canh_bao = {string}, E = phim_khung, kho = đường|nil }

opt (tuỳ chọn):
  dang       "chuan" (mặc định) | "hoc_sinh" | "tre_em" | "nguoi_gia"  -> kho_kit/loi/than/<dang>.rbxm
  vi_tri     Vector3, mặc định (-9000, 0, 0)
  cho_mat_s  giây chờ mặt tải, mặc định 10
  kiem_mat   hàm giả lập function(ga) -> boolean (CHỈ dùng khi thử; true = mặt đã tải)
  gia_http_tat  true = giả lập HttpEnabled tắt (CHỈ dùng khi thử)
  kho_duong  đường kho clip Mixamo, mặc định "<tập>/di/kho_<tập>.luau" (chỉ nạp khi có trên máy chủ, DF_GET pcall)

Kho Mixamo: có file thì K0 gọi E.nap(khung rỗng, { vai = {ga}, kho = đường, tap = tập }) trên E của chính K0 và trả r.E, r.kho.
Dùng tiếp r.E cho K1-K5 (vì _G.DF_NAP không cache: nạp phim_khung lần nữa là một DT mới, chưa có clip mixamo42);
hoặc gọi E.nap(bảng_shot, { ..., kho = r.kho }) trên E bất kỳ. Hỏng nạp kho thì ok = false.

Các bước: kiểm HttpEnabled (không bật hộ) -> kiểm vị trí -> nạp module Direct (dien, phim_khung)
-> xoá workspace.DI_<tap> cũ -> nạp thân R6 -> chờ mặt IsLoaded -> trả.
Hỏng thì dọn DI_<tap>, goc = nil.

VÙNG CẤM (không tạo gì trong đó): x trong 300..1030, hoặc trong 100 stud quanh gốc (|x| < 100 và |z| < 100).

Kiểm mặt: dự án không có chuẩn IsLoaded cho TFE (mặt là SurfaceGui + ImageLabel, tải bằng PreloadAsync).
Nên kiểm mọi Decal / MeshPart / SurfaceAppearance / ImageLabel / ImageButton dưới Head có thuộc tính IsLoaded.
Không có gì để kiểm thì coi là đạt, kèm canh_bao "không thấy mặt TFE để kiểm".
]]
local K0 = {}

local function vung_cam(p)
	if p.X >= 300 and p.X <= 1030 then return true end
	if math.abs(p.X) < 100 and math.abs(p.Z) < 100 then return true end
	return false
end

-- trả (so_phan_tu_kiem_duoc, so_chua_tai)
local function dem_mat(ga)
	local head = ga:FindFirstChild("Head", true)
	local co, chua = 0, 0
	if not head then return 0, 0 end
	for _, x in head:GetDescendants() do
		if x:IsA("Decal") or x:IsA("MeshPart") or x:IsA("SurfaceAppearance") or x:IsA("ImageLabel") or x:IsA("ImageButton") then
			local ok, v = pcall(function() return (x :: any).IsLoaded end)
			if ok and type(v) == "boolean" then
				co += 1
				if not v then chua += 1 end
			end
		end
	end
	return co, chua
end

local function mac_dinh_kiem(ga)
	local _, chua = dem_mat(ga)
	return chua == 0
end

function K0.mo(tap, opt)
	opt = opt or {}
	local loi, canh_bao = {}, {}
	local function hong(m)
		table.insert(loi, m)
		return { ok = false, loi = loi, goc = nil, canh_bao = canh_bao }
	end
	local H = game:GetService("HttpService")
	local ten = "DI_" .. tostring(tap)
	local dang = opt.dang or "chuan"
	local vi_tri = opt.vi_tri or Vector3.new(-9000, 0, 0)
	local cho = opt.cho_mat_s or 10

	-- 1. HttpEnabled: không bật hộ
	if opt.gia_http_tat or not H.HttpEnabled then
		return hong("HttpService.HttpEnabled đang tắt: hãy bật Game Settings > Security > Allow HTTP Requests (K0 không tự bật)")
	end

	-- 2. vị trí
	if vung_cam(vi_tri) then
		return hong(("vi_tri (%g, %g, %g) nằm trong vùng cấm (x 300..1030 hoặc quanh gốc 100 stud)"):format(vi_tri.X, vi_tri.Y, vi_tri.Z))
	end

	-- 3. module Direct
	if type(_G.DF_NAP) ~= "function" or type(_G.DF_GOC) ~= "string" then
		return hong("chưa nạp direct/nap.luau (thiếu _G.DF_NAP / _G.DF_GOC)")
	end
	local E
	for _, duong in { "tools/v32di/direct/dien.luau", "tools/v32di/phim_khung.luau" } do
		local ok, e = pcall(_G.DF_NAP, duong)
		if not ok then return hong("không nạp được " .. duong .. ": " .. tostring(e)) end
		E = e
	end

	-- 4. xoá bản cũ
	local c = workspace:FindFirstChild(ten)
	while c do c:Destroy() c = workspace:FindFirstChild(ten) end

	-- 5. nạp thân R6
	local goc = Instance.new("Model")
	goc.Name = ten
	local ok, e = pcall(function()
		local bo = H:GetAsync(_G.DF_GOC .. "kho_kit/loi/than/" .. dang .. ".rbxm", true)
		local ds = game:GetService("SerializationService"):DeserializeInstancesAsync(buffer.fromstring(bo))
		local ga = ds[1]
		if not ga then error("rbxm rỗng") end
		if not ga:IsA("Model") then ga = ga:FindFirstChildWhichIsA("Model", true) end
		if not ga then error("rbxm không có Model") end
		ga.Name = "ga"
		ga.Parent = goc
		for _, p in ga:GetDescendants() do if p:IsA("BasePart") then p.Anchored = true end end
		ga:PivotTo(CFrame.new(vi_tri))
	end)
	if not ok then
		goc:Destroy()
		return hong("không nạp được thân R6 '" .. dang .. "': " .. tostring(e))
	end
	goc.Parent = workspace
	local ga = goc:FindFirstChild("ga")

	-- 6. chờ mặt IsLoaded
	local kiem = opt.kiem_mat or mac_dinh_kiem
	local han = os.clock() + cho
	local tai = kiem(ga)
	while not tai and os.clock() < han do
		task.wait(0.1)
		tai = kiem(ga)
	end
	if not tai then
		goc:Destroy()
		return hong(("mặt chưa tải sau %g s (IsLoaded = false)"):format(cho))
	end
	if not opt.kiem_mat then
		local co = dem_mat(ga)
		if co == 0 then table.insert(canh_bao, "không thấy mặt TFE để kiểm") end
	end

	-- 7. kho clip Mixamo của tập (nếu có trên máy chủ)
	local kho
	local duong_kho = opt.kho_duong or (tostring(tap) .. "/di/kho_" .. tostring(tap) .. ".luau")
	if pcall(_G.DF_GET, duong_kho) then
		local ok2, e2 = pcall(E.nap, { fps = 24, dai_s = 0, shot = {} }, { vai = { ga = ga }, kho = duong_kho, tap = tostring(tap) })
		if not ok2 then
			goc:Destroy()
			return hong("không nạp được kho Mixamo " .. duong_kho .. ": " .. tostring(e2))
		end
		kho = duong_kho
	else
		table.insert(canh_bao, "không có " .. duong_kho .. " trên máy chủ (không nạp clip Mixamo)")
	end
	return { ok = true, loi = loi, goc = goc, canh_bao = canh_bao, E = E, kho = kho }
end

return K0
