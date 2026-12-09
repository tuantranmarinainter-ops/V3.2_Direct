--!nonstrict
-- Test DOC_CAU qua cầu may_kho THẬT (test_kiem_luau.py dựng cầu cong=0 + tập giả, truyền cổng).
--   lune run tools/v32/kiem_luau/thu/thu_cau.luau <cổng> <gốc dự án giả> <tên tập>
-- So DOC_CAU với doc_lune trên cùng tập: mọi hàm doc phải ra cùng kết quả. Dòng cuối "đạt N · hỏng M".
local net = require("@lune/net")
local process = require("@lune/process")
local KC = require("../KIEM_CHUNG")
local CHAY = require("../CHAY")
local DocLune = require("../doc_lune")
local DocCau = require("../DOC_CAU")
local KiemCau = require("../KIEM_CAU")

local cong, goc, tap = tonumber(process.args[1]), process.args[2]:gsub("\\", "/"), process.args[3]
local dat, hong = 0, 0
local function thu(ten, fn)
	local ok, e = pcall(fn)
	if ok then dat += 1 else hong += 1; print("HỎNG " .. ten .. ": " .. tostring(e)) end
end
local function http(pt, url, than)
	local r = net.request({ url = url, method = pt, body = than })
	return r.statusCode, r.body
end
local function eq(a, b, nhan)
	if a ~= b then error((nhan or "") .. " ra " .. KC.py_repr(a) .. " muốn " .. KC.py_repr(b), 2) end
end
-- so sâu qua mã hoá JSON (khoá sắp theo byte) + thứ tự khoá theo tệp + độ dài mảng
local function sanh(a, b, nhan)
	eq(CHAY.ma_hoa(a), CHAY.ma_hoa(b), nhan)
	if type(a) == "table" and not KC.la_mang(a) then
		eq(table.concat(KC.khoa_theo_tep(a), ","), table.concat(KC.khoa_theo_tep(b), ","), nhan .. " thứ tự khoá")
	end
end

local dl = DocLune.moi(goc, goc .. "/" .. tap)
local dc = DocCau.moi(tap, { cong = cong, http = http })

thu("ten_tap", function() eq(dc.ten_tap, dl.ten_tap) end)
thu("json", function()
	for _, rel in ipairs({ "tap.json", "b1/phan_canh.json", "b6/shotlist.json", "b1/the.json", "hong.json", "khong_co.json", "../x.json", "..\\x.json", "/abs.json", "C:/x.json", "b1" }) do
		sanh(dc.json(rel), dl.json(rel), "json " .. rel)
	end
	eq(dc.json("tap.json").ban, "THỬ")
	-- khoá giữ thứ tự tệp, mảng giữ độ dài thật (null cuối) -- thứ JSONDecode làm mất
	local d = dc.json("thu_tu.json")
	eq(table.concat(KC.khoa_theo_tep(d), ","), "zeta,alpha,mid,mang", "thứ tự khoá")
	eq(getmetatable(d.mang).n, 3, "độ dài mảng có null cuối")
end)
thu("chu", function()
	for _, rel in ipairs({ "crlf.txt", "rac.txt", "tap.json", "khong_co.txt", "../x" }) do eq(dc.chu(rel), dl.chu(rel), "chu " .. rel) end
	eq(dc.chu("crlf.txt"), "dong1\ndong2\nDONE\n")
end)
thu("co + stat", function()
	for _, rel in ipairs({ "tap.json", "b1", "b1/the.json", "khong_co.json", "../x", "b5/KmData.luau", "tên có dấu/ỗ.txt" }) do
		eq(dc.co(rel), dl.co(rel), "co " .. rel)
		local a, b = dc.stat(rel), dl.stat(rel)
		eq(a.co, b.co, "stat.co " .. rel)
		if rel ~= "b1" then eq(a.co_byte, b.co_byte, "stat.co_byte " .. rel) end
		if math.abs(a.mtime - b.mtime) > 0.002 then error("mtime " .. rel .. " " .. a.mtime .. " vs " .. b.mtime) end
	end
	eq(dc.stat("khong_co.json").mtime, 0)
end)
thu("ls", function()
	for _, m in ipairs({ "b1/*.json", "b5/*Data*.luau", "*.json", "b5/*", "b5/?data.luau", "B5/*DATA*.LUAU", "khong/*", "*", "tên có dấu/*", "b1/the.json", "../*" }) do
		eq(table.concat(dc.ls(m), "|"), table.concat(dl.ls(m), "|"), "ls " .. m)
	end
	eq(table.concat(dc.ls("b1/*.json"), "|"), "b1/bang_duyet_thoai.json|b1/phan_canh.json|b1/the.json")
end)
thu("goc trắng", function()
	for _, rel in ipairs({ "tools/v32/khoi_gon.json", "tools/kho_kit/mat_cam.json", "tools/mat_dong/kiem_hien/render_ok.json", "Roblox_Story_Director_Prompt_V3_2_Ro.md", "CLAUDE.md", "../x", "tools/v32/khong_co.json" }) do
		eq(dc.goc(rel), dl.goc(rel), "goc " .. rel)
	end
	eq(dc.goc("CLAUDE.md"), nil)
	eq(dc.goc("tools/v32/khoi_gon.json"), '{"gon": true}')
end)
thu("gio_dia_phuong", function()
	for _, p in ipairs({ { 2026, 12, 9, 10, 0, 0 }, { 2026, 1, 1, 0, 0, 0 }, { 2026, 12, 31, 23, 59, 59 }, { 2026, 3, 29, 2, 30, 0 }, { 1970, 1, 2, 0, 0, 0 } }) do
		eq(dc.gio_dia_phuong(table.unpack(p)), dl.gio_dia_phuong(table.unpack(p)), "gio " .. table.concat(p, "-"))
	end
end)
thu("sinh_boi", function() eq(dc.sinh_boi("KIEM_B2.luau"), dl.sinh_boi("KIEM_B2.luau")) end)
thu("dir_goc báo lỗi rõ", function()
	local ok, e = pcall(function() return dc.dir_goc end)
	eq(ok, false); assert(tostring(e):find("lune", 1, true), tostring(e))
	eq(dc.khong_co_gi, nil)
end)
thu("lỗi kết nối rõ", function()
	local d = DocCau.moi(tap, { cong = cong, http = function() error("DOC_CAU: không gọi được máy cầu may_kho cổng 1 (x)", 0) end })
	local ok, e = pcall(d.json, "tap.json")
	eq(ok, false); assert(tostring(e):find("may_kho", 1, true), tostring(e))
end)
thu("mã lạ -> lỗi, 404 -> nil", function()
	local d = DocCau.moi(tap, { cong = cong, http = function() return 500, "loi" end })
	local ok, e = pcall(d.json, "tap.json")
	eq(ok, false); assert(tostring(e):find("500", 1, true), tostring(e))
	eq(DocCau.moi(tap, { cong = cong, http = function() return 404, "" end }).json("a.json"), nil)
end)
thu("tên tập lạ -> lỗi 404 của cầu coi là nil", function()
	local d = DocCau.moi("khong_co_tap_nay", { cong = cong, http = http })
	eq(d.json("tap.json"), nil); eq(d.co("tap.json"), false)
end)

-- KIEM_CAU.chay ghi cổng thật: xem thu_cau_ghi.luau (test_kiem_luau.py dựng cây có máy giả)
thu("KIEM_CAU từ chối rel lạ + khâu lạ", function()
	local ok, e = pcall(KiemCau.chay, "b9", tap, { cong = cong, http = http })
	eq(ok, true); assert(tostring(e):find("khâu không rõ", 1, true) and tostring(e):find("mã thoát 2", 1, true), tostring(e))
end)

print("đạt " .. dat .. " · hỏng " .. hong)
process.exit(hong == 0 and 0 or 1)
