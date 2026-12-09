--!nonstrict
-- kiem.luau: CLI lune của máy chấm V3.2 (thay 6 máy Python).
--   lune run tools/v32/kiem_luau/kiem.luau <b2|b3|b4|b8|km|b5> <tập> [--ra <thư mục|tệp>] [--cfg f] [--t1 f]
--            [--chi S005,S009] [--render-ok f] [--sau-thu-vai] [--khong-studio]
-- <tập>: tuyệt đối hoặc tương đối gốc dự án; chạy từ thư mục nào cũng được. Mã thoát do máy quyết (0|1|2).
local fs = require("@lune/fs")
local process = require("@lune/process")
local DocLune = require("./doc_lune")
local CHAY = require("./CHAY")

local function chuan(p) return (p:gsub("\\", "/"):gsub("/+$", "")) end
local function tuyet_doi(p) return p:find("^%a:") ~= nil or p:find("^/") ~= nil end

-- gốc dự án = thư mục chứa tools/ (script nằm ở <gốc>/tools/v32/kiem_luau/kiem)
local script = chuan(debug.info(1, "s"))
local goc = script:match("^(.*)/tools/v32/kiem_luau/[^/]*$")
if not goc then print("không tìm được gốc dự án từ đường script: " .. script); process.exit(1) end

local args = process.args
local b, tap_arg = args[1], args[2]
if not b or not tap_arg then
	print("dùng: lune run tools/v32/kiem_luau/kiem.luau <b2|b3|b4|b8|km|b5> <tập> [--ra ...] [--cfg f] [--t1 f] [--chi S005,S009] [--render-ok f] [--sau-thu-vai] [--khong-studio]")
	process.exit(1)
end
b = b:lower()

local opt = {}
local i = 3
while i <= #args do
	local a = args[i]
	if a == "--ra" then opt.ra = chuan(args[i + 1] or ""); i += 2
	elseif a == "--cfg" then opt.cfg = args[i + 1]; i += 2
	elseif a == "--t1" then opt.t1 = args[i + 1]; i += 2
	elseif a == "--render-ok" then opt.render_ok = args[i + 1]; i += 2
	elseif a == "--chi" then
		opt.chi = {}
		for s in (args[i + 1] or ""):gmatch("[^,]+") do opt.chi[#opt.chi + 1] = s end
		i += 2
	elseif a == "--sau-thu-vai" then opt.sau_thu_vai = true; i += 1
	elseif a == "--khong-studio" then opt.khong_studio = true; i += 1
	else print("cờ không rõ: " .. a); process.exit(1) end
end
-- đường --ra tương đối thì tính từ thư mục đang chạy (như Python), đổi sang tuyệt đối
if opt.ra and opt.ra ~= "" and not tuyet_doi(opt.ra) then opt.ra = chuan(process.cwd) .. "/" .. opt.ra end

local tap = tuyet_doi(tap_arg) and chuan(tap_arg) or (goc .. "/" .. chuan(tap_arg))
if not fs.isDir(tap) then print("không có thư mục tập " .. tap); process.exit(1) end

local function mkdir_cha(p)
	local cha = p:match("^(.*)/[^/]+$")
	if cha and cha ~= "" and not fs.isDir(cha) then fs.writeDir(cha) end
end
local function ghi(rel, s)
	local p
	if tuyet_doi(rel) then p = rel
	elseif rel:sub(1, #CHAY.GOC) == CHAY.GOC then p = goc .. "/" .. rel:sub(#CHAY.GOC + 1)
	else p = tap .. "/" .. rel end
	mkdir_cha(p)
	fs.writeFile(p, s)
end

local doc = DocLune.moi(goc, tap)
process.exit(CHAY.chay(b, doc, opt, ghi, print))
