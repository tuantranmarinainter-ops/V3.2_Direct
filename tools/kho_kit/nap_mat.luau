--!strict
-- nap_mat.luau · hàm kit MẶT theo HOI_DONG (logs/toi_uu_v4_kit/HOI_DONG.md mục 3.1, 3.5 ý 1-2, bảng C4).
--
-- *** CHƯA CHẠY THẬT trong Studio. *** Viết ngoài Studio (29/11/2026), chỉ có test Python kiểm văn bản
-- (tools/kho_kit/test_nap_mat.py: danh sách mã cấm khớp mat_cam.json, có đủ hàm). Lần đầu dùng phải chạy thử
-- ở place kho/phiên bảo trì trước, rồi mới bỏ dòng này. Chưa gọi mcp Roblox khi viết.
--
-- Việc làm (đúng 3 luật của HOI_DONG):
--   1) TỪ CHỐI mã cấm trong mat_cam.json (mọi tuổi 25 28 29 64 69 74), kể cả dạng chuỗi/tiền tố ("TFE_64", "47·2", "47-nguoi-tre").
--   2) Chỉ nạp mặt có RenderOK == true trong bảng kit MAT (mã chưa kiểm render bị từ chối).
--   3) Diễn viên phải có thân CanQuery = true (bộ giải máy "thấy" người; CanQuery=false làm máy nằm trong người,
--      MBH giải lại 102 shot). Mặc định chỉ BÁO; opts.tuSua = true thì sửa thân về true, phụ kiện về false.
--
-- Dùng (dán vào execute_luau hoặc require):
--   local MAT = <ModuleScript này>
--   local ok, loi = MAT.nap(dienVien, "10")                  -- bảng lấy từ ServerStorage.KIT.MAT
--   local ok, loi = MAT.nap(dienVien, "10", {bang = {["10"] = {RenderOK = true, Image = "rbxassetid://..."}}, tuSua = true})
--   MAT.datBangCam(HttpService:JSONDecode(<mat_cam.json>))  -- BẮT BUỘC trước khi nạp
--   MAT.laCam("TFE_64", "nguoi-tre")  --> true, "47"
--   MAT.kiemCanQuery(dienVien)  --> {tenPart, ...} các part thân đang CanQuery=false
-- Bảng kit MAT: Folder ServerStorage.KIT.MAT, mỗi con tên = mã mặt, thuộc tính RenderOK (bool), Image (string)
-- hoặc bảng Lua {[ma] = {RenderOK = bool, Image = string}}.

local MAT = {}

-- KHÔNG giữ danh sách mã cấm riêng. Dữ liệu là tools/kho_kit/mat_cam.json (cùng file kiem_b5.py / kiem_b1.py đọc):
-- nạp bằng MAT.datBangCam(game:GetService("HttpService"):JSONDecode(<nội dung mat_cam.json>)).
-- Chưa nạp bảng thì MỌI mã bị từ chối (đóng an toàn).
local bangCam: {nhom_mac_dinh: string, moi_tuoi: {string}, nhom_tuoi: {string}, theo_nhom: {[string]: {string}}}? = nil

function MAT.datBangCam(duLieu: any)
	bangCam = {nhom_mac_dinh = duLieu.nhom_mac_dinh, moi_tuoi = duLieu.moi_tuoi, nhom_tuoi = duLieu.nhom_tuoi, theo_nhom = duLieu.theo_nhom}
end

local function maCamCua(nhom: string?): {string}
	local ds = table.clone((bangCam :: any).moi_tuoi)
	local n = if nhom and table.find((bangCam :: any).nhom_tuoi, nhom) then nhom else (bangCam :: any).nhom_mac_dinh  -- nhóm tuổi biết mà không có danh sách riêng: chỉ cấm moi_tuoi
	for _, m in ipairs((bangCam :: any).theo_nhom[n] or {}) do
		table.insert(ds, m)
	end
	return ds
end

local THAN = {Head = true, Torso = true, HumanoidRootPart = true, ["Left Arm"] = true, ["Right Arm"] = true,
	["Left Leg"] = true, ["Right Leg"] = true, UpperTorso = true, LowerTorso = true}

-- Mã cấm (theo nhóm tuổi `nhom`; không biết thì nhóm mặc định) nằm trong chuỗi `s` (số đứng riêng: không dính chữ số khác hay số thập phân). Trả (true, mã) hoặc (false, nil).
function MAT.laCam(s: any, nhom: string?): (boolean, string?)
	if not bangCam then
		return true, "chưa nạp bảng cấm (gọi MAT.datBangCam)"
	end
	local str = tostring(s)
	for _, m in ipairs(maCamCua(nhom)) do
		local init = 1
		while true do
			local i, j = string.find(str, m, init, true)
			if not i then break end
			local truoc = if i > 1 then string.sub(str, i - 1, i - 1) else ""
			local truoc2 = if i > 2 then string.sub(str, i - 2, i - 2) else ""
			local sau = string.sub(str, j + 1, j + 1)
			local sau2 = string.sub(str, j + 2, j + 2)
			local truocLaSo = string.match(truoc, "%d") ~= nil
			local thapPhanTruoc = (truoc == ".") and (string.match(truoc2, "%d") ~= nil)
			local sauLaSo = string.match(sau, "%d") ~= nil
			local thapPhanSau = (sau == ".") and (string.match(sau2, "%d") ~= nil)
			if not (truocLaSo or thapPhanTruoc or sauLaSo or thapPhanSau) then
				return true, m
			end
			init = i + 1
		end
	end
	return false, nil
end

-- Danh sách tên part THÂN đang CanQuery = false (rỗng = đạt).
function MAT.kiemCanQuery(dienVien: Instance): {string}
	local hong = {}
	for _, p in ipairs(dienVien:GetDescendants()) do
		if p:IsA("BasePart") and THAN[p.Name] and p.CanQuery == false then
			table.insert(hong, p.Name)
		end
	end
	return hong
end

-- Đặt CanQuery chuẩn: thân true, phụ kiện (BasePart ngoài THAN) false. Trả số part đã đổi.
function MAT.suaCanQuery(dienVien: Instance): number
	local n = 0
	for _, p in ipairs(dienVien:GetDescendants()) do
		if p:IsA("BasePart") then
			local muon = THAN[p.Name] == true
			if p.CanQuery ~= muon then
				p.CanQuery = muon
				n += 1
			end
		end
	end
	return n
end

-- Lấy bản ghi mặt từ bảng Lua hoặc Folder KIT.MAT.
local function layBanGhi(ma: string, bang: any?): {RenderOK: boolean?, Image: string?}?
	if bang then
		return bang[ma]
	end
	local ss = game:GetService("ServerStorage")
	local kit = ss:FindFirstChild("KIT")
	local thuMuc = kit and kit:FindFirstChild("MAT")
	local con = thuMuc and thuMuc:FindFirstChild(ma)
	if not con then
		return nil
	end
	return {RenderOK = con:GetAttribute("RenderOK") :: boolean?, Image = con:GetAttribute("Image") :: string?}
end

-- Nạp mặt `ma` lên `dienVien` (Model R6). Trả (true) hoặc (false, lý do). Không ném lỗi.
-- opts: nhom (nhóm tuổi của vai; bỏ trống = nhóm mặc định), bang (bảng thay Folder), tuSua (sửa CanQuery), apDung(dienVien, ma, banGhi) (thay cách gắn mặt mặc định).
function MAT.nap(dienVien: Instance, ma: any, opts: {[string]: any}?)
	opts = opts or {}
	local maStr = tostring(ma)
	local cam, trung = MAT.laCam(maStr, (opts :: any).nhom)
	if cam then
		return false, ("mã mặt %s bị CẤM (trùng mã cấm %s)"):format(maStr, tostring(trung))
	end
	local bg = layBanGhi(maStr, (opts :: any).bang)
	if not bg then
		return false, ("mã mặt %s không có trong kit MAT"):format(maStr)
	end
	if bg.RenderOK ~= true then
		return false, ("mã mặt %s chưa RenderOK (chưa kiểm render): không nạp"):format(maStr)
	end
	local hong = MAT.kiemCanQuery(dienVien)
	if #hong > 0 then
		if (opts :: any).tuSua then
			MAT.suaCanQuery(dienVien)
		else
			return false, ("diễn viên %s có thân CanQuery=false (%s): chạy với tuSua=true hoặc sửa kit"):format(dienVien.Name, table.concat(hong, ", "))
		end
	end
	local apDung = (opts :: any).apDung
	if apDung then
		apDung(dienVien, maStr, bg)
		return true
	end
	-- cách gắn mặc định: Decal "face" trên Head (kiểu R6 chuẩn). Cách thật của tập (PhuKien.Mat / sprite) truyền qua opts.apDung.
	local dau = dienVien:FindFirstChild("Head")
	if not (dau and dau:IsA("BasePart")) then
		return false, ("diễn viên %s không có Head"):format(dienVien.Name)
	end
	local decal = dau:FindFirstChildOfClass("Decal") or Instance.new("Decal")
	decal.Name = "face"
	decal.Face = Enum.NormalId.Front
	decal.Texture = bg.Image or ""
	decal:SetAttribute("MaMat", maStr)
	decal.Parent = dau
	return true
end

return MAT
