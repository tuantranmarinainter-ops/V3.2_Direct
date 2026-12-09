--[[ V3.2_Di T3 · nap_dt.luau — nạp 58 động tác Lua mới (dt/dong_tac_moi.luau) vào DongTac đang dùng.
  local NDT = _G.DF_NAP("tools/v32di/dt/nap_dt.luau")
  local so_them, trung = NDT.nap_moi(DV.DT)        -- tải mảnh, ghép trước "M.D = D", đăng ký mục mới
  local so_them, trung = NDT.dang_ky(DT, bang, lap) -- bang = {[ten] = {dur, f}}; tên trùng giữ bản cũ; lap = {[ten]=true} tuỳ chọn
Cần nap.luau đã chạy (_G.DF_GET, _G.DF_FNV, _G.DF_NGUON). Băm của bản ghép (không có trên đĩa) ghi ở _G.DF_NGUON_PHU, không ở DF_NGUON.
]]
local M = {}
local DUONG_MANH = "tools/v32di/dt/dong_tac_moi.luau"
local DUONG_DT = "tools/v32di/direct/DongTac.luau"

function M.dang_ky(DT, bang, lap)
	local so_them, trung = 0, {}
	for ten, e in bang do
		if DT.D[ten] ~= nil then
			table.insert(trung, ten)
		else
			DT.D[ten] = e
			so_them += 1
			if lap and lap[ten] and DT.LAP then DT.LAP[ten] = true end
			-- T13: clip mới tự khai `lap = true` (danh sách LAP của DongTac không biết clip mới; T11 khom_let đứng chân sau 1 chu kỳ)
			if type(e) == "table" and e.lap and DT.LAP then DT.LAP[ten] = true end
		end
	end
	table.sort(trung)
	return so_them, trung
end

function M.nap_moi(DT)
	local manh = _G.DF_GET(DUONG_MANH)
	local goc = _G.DF_GET(DUONG_DT)
	local moc = "\nM.D = D"
	local a = string.find(goc, moc, 1, true)
	assert(a, "DongTac.luau không có dòng 'M.D = D'")
	local ghep = string.sub(goc, 1, a) .. manh .. "\n" .. string.sub(goc, a + 1)
	local m = Instance.new("ModuleScript")
	m.Archivable = false
	m.Name = "DongTacGhep"
	m.Source = ghep
	local G = require(m)
	_G.DF_NGUON[DUONG_MANH] = { fnv = _G.DF_FNV(manh), dai = #manh, luc = os.date("!%Y-%m-%dT%H:%M:%SZ") }
	-- bản ghép không có trên đĩa: ghi vào bảng phụ, KHÔNG vào DF_NGUON (quay.luau chép cả DF_NGUON vào manifest, ghep.py kiem sẽ báo "không còn trên đĩa")
	_G.DF_NGUON_PHU = _G.DF_NGUON_PHU or {}
	_G.DF_NGUON_PHU[DUONG_MANH .. "#ghep"] = { fnv = _G.DF_FNV(ghep), dai = #ghep, luc = os.date("!%Y-%m-%dT%H:%M:%SZ") }
	for khoa in _G.DF_NGUON do -- dọn khoá giả còn sót từ bản cũ trong cùng phiên Studio
		if string.find(khoa, "#", 1, true) then _G.DF_NGUON[khoa] = nil end
	end
	local bang = {}
	for ten in string.gmatch("\n" .. manh, "\nD%.([%w_]+)%s*=") do
		if G.D[ten] then bang[ten] = G.D[ten] end
	end
	return M.dang_ky(DT, bang, G.LAP)
end

return M
