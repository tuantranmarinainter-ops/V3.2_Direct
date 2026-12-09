--!nonstrict
-- thu_dong_tac.luau · V3.2_Di T26.3 · phép thử động tác + phát Mixamo bằng lune (không cần Studio).
-- Chạy: lune run tools/v32di/lune/thu_dong_tac.luau [--hong]   (cwd = gốc kho)
--   In `so_dt N`, rồi `THU dong_tac DAT` (thoát 0) hoặc `THU dong_tac HONG <n>` + từng lỗi (thoát 1).
--   --hong: thêm D.zz_hong (f trả NaN) để chứng minh phép thử bắt được lỗi.
-- Tư thế nghỉ B = DongTac.GOC.dung (bảng tư thế đứng nghỉ của module).
local process = require("@lune/process")
local MT = require("./moi_truong")

local hong = false
for _, a in process.args do if a == "--hong" then hong = true end end

local G = MT.dung()
local loi = {}
local function bao(s) loi[#loi + 1] = s end

-- động tác: nạp DongTac + ghép mảnh dong_tac_moi trước dòng "M.D = D" (như nap_dt.nap_moi, không cần Instance)
local goc = G.DF_GET("tools/v32di/direct/DongTac.luau")
local manh = G.DF_GET("tools/v32di/dt/dong_tac_moi.luau")
local a = string.find(goc, "\nM.D = D", 1, true)
assert(a, "DongTac.luau không có dòng 'M.D = D'")
local DT = MT.nap_src(string.sub(goc, 1, a) .. manh .. "\n" .. string.sub(goc, a + 1), "DongTacGhep")
local D = DT.D
local B = (DT.GOC and DT.GOC.dung) or {}

if hong then
	D.zz_hong = { dur = 1, f = function(t, B2) return { spine = 0 / 0 } end }
end

local function huu_han(n) return n == n and n ~= math.huge and n ~= -math.huge end
local function kiem_bang(id, tt, o, duong)
	for k, v in o do
		local kieu = typeof(v)
		local ten = duong .. "." .. tostring(k)
		if kieu == "number" then
			if not huu_han(v) then bao(id .. " t=" .. tt .. ": " .. ten .. " không hữu hạn (" .. tostring(v) .. ")") end
		elseif kieu == "Vector3" then
			if not (huu_han(v.X) and huu_han(v.Y) and huu_han(v.Z)) then bao(id .. " t=" .. tt .. ": " .. ten .. " Vector3 không hữu hạn") end
		elseif kieu == "table" then
			kiem_bang(id, tt, v, ten)
		end
	end
end

local ids = {}
for id, e in D do
	if type(e) == "table" and e.dur and e.f then ids[#ids + 1] = id end
end
table.sort(ids)
print("so_dt " .. #ids)
for _, id in ids do
	local e = D[id]
	for _, t in { 0, e.dur / 2, e.dur } do
		local ok, o = pcall(e.f, t, B)
		if not ok then
			bao(id .. " t=" .. t .. ": văng lỗi: " .. tostring(o):match("^[^\n]*"))
		elseif type(o) ~= "table" then
			bao(id .. " t=" .. t .. ": f không trả bảng (" .. typeof(o) .. ")")
		else
			kiem_bang(id, t, o, "o")
		end
	end
end

-- Mixamo: phat_mixamo với NDT giả ghi vào bảng
do
	local DTgia = { D = {}, LAP = {} }
	local NDTgia = {
		dang_ky = function(DT2, bang, lap)
			local n = 0
			for ten, e in bang do DT2.D[ten] = e n += 1 end
			return n, {}
		end,
	}
	local G2 = MT.dung({ ["tools/v32di/dt/nap_dt.luau"] = NDTgia })
	local ok, PM = pcall(G2.DF_NAP, "tools/v32di/phat_mixamo.luau")
	if not ok then
		bao("phat_mixamo: không nạp được: " .. tostring(PM):match("^[^\n]*"))
	else
		local kho = { clip1 = { dur = 1, fps = 1, khoa = { "spine" }, k = { { 0, { 0 } }, { 1, { 1 } } } } }
		local ok2, n = pcall(PM.dang_ky, DTgia, kho)
		local c = DTgia.D.clip1
		if not ok2 or n ~= 1 or not c then
			bao("phat_mixamo: dang_ky lỗi: " .. tostring(n))
		else
			local function so(t, mong)
				local o = c.f(t, {})
				if o.spine ~= mong then bao("phat_mixamo: f(" .. t .. ").spine=" .. tostring(o.spine) .. " mong " .. mong) end
			end
			so(0.5, 0.5) so(-1, 0) so(2, 1)
		end
	end
end

if #loi == 0 then
	print("THU dong_tac DAT")
	process.exit(0)
else
	print("THU dong_tac HONG " .. #loi)
	for _, s in loi do print("  " .. s) end
	process.exit(1)
end
