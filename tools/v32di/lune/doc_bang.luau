--!nonstrict
-- doc_bang.luau · V3.2_Di T26.1 · đọc `return {...}` của một file Luau (shot.luau) bằng chính Luau, in đúng 1 JSON ra stdout.
-- Chạy: lune run tools/v32di/lune/doc_bang.luau <đường file>
--   {"ok":true,"bang":...}  hoặc  {"ok":false,"loi":"dòng N: ..."}  (luôn thoát 0 trừ khi lune hỏng)
-- Môi trường (injectGlobals = false: require/print/pcall/os/debug/getfenv/loadstring/_G... đều nil): chỉ math, string, table, ipairs, pairs, tonumber, tostring, type, select, next, unpack. Không game/require/os/io.
-- Đổi bảng sang JSON: khoá đúng 1..n -> mảng; mọi khoá chuỗi -> object; còn lại (khoá số lẻ, hỗn hợp, hàm, userdata, nan/inf) -> lỗi "dòng 0: <đường khoá>: <lý do>".
-- Bảng rỗng `{}` -> `[]` (bộ đọc Python cũ doc_luau trả list cho `{}`; so khớp trên shot.luau thật xác nhận: may = {} -> []).
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local serde = require("@lune/serde")
local process = require("@lune/process")

local function ra(t)
	print(serde.encode("json", t))
end
local function loi(msg)
	ra({ ok = false, loi = msg })
	process.exit(0)
end

local duong = process.args[1]
if not duong then loi("dòng 0: thiếu đường file") end
local okd, src = pcall(fs.readFile, duong)
if not okd then loi("dòng 0: không đọc được file " .. duong) end
if src:sub(1, 3) == "\239\187\191" then src = src:sub(4) end

-- thông báo lỗi lune -> "dòng N: nội dung"
local function lam_sach(e)
	e = tostring(e)
	e = e:gsub("^<LuaError%(%s*", ""):gsub("^syntax error:%s*", "")
	e = e:match("^[^\n]*") or e
	local n, rest = e:match("%]:(%d+):%s*(.*)$")
	if n then return "dòng " .. n .. ": " .. rest end
	return "dòng 0: " .. e
end

local MT = {
	math = math, string = string, table = table, ipairs = ipairs, pairs = pairs,
	tonumber = tonumber, tostring = tostring, type = type, select = select, next = next,
	unpack = table.unpack,
}
local okl, fn = pcall(luau.load, src, { debugName = duong, environment = MT, injectGlobals = false })
if not okl then loi(lam_sach(fn)) end
local okr, val = pcall(fn)
if not okr then loi(lam_sach(val)) end

local function so_json(n)
	return serde.encode("json", n)
end
local function chuoi_json(s)
	return serde.encode("json", s)
end

local dang_xet = {}
local function doi(v, duong_khoa)
	local kieu = type(v)
	if kieu == "string" then return chuoi_json(v) end
	if kieu == "boolean" then return v and "true" or "false" end
	if kieu == "number" then
		if v ~= v or v == math.huge or v == -math.huge then
			loi("dòng 0: " .. duong_khoa .. ": số không hữu hạn")
		end
		return so_json(v)
	end
	if kieu ~= "table" then
		loi("dòng 0: " .. duong_khoa .. ": giá trị kiểu " .. (kieu == "nil" and "nil" or typeof and typeof(v) or kieu) .. " không đổi được sang JSON")
	end
	if dang_xet[v] then loi("dòng 0: " .. duong_khoa .. ": bảng tham chiếu vòng") end
	dang_xet[v] = true
	local tong, chuoi_het, so_het = 0, true, true
	for k in pairs(v) do
		tong += 1
		if type(k) ~= "string" then chuoi_het = false end
		if type(k) ~= "number" then so_het = false end
	end
	if tong == 0 then dang_xet[v] = nil return "[]" end
	if so_het then
		for i = 1, tong do
			if v[i] == nil then loi("dòng 0: " .. duong_khoa .. ": khoá số không liền 1..n") end
		end
		local out = {}
		for i = 1, tong do out[i] = doi(v[i], duong_khoa .. "[" .. i .. "]") end
		dang_xet[v] = nil
		return "[" .. table.concat(out, ",") .. "]"
	end
	if not chuoi_het then loi("dòng 0: " .. duong_khoa .. ": khoá hỗn hợp (số lẫn chữ)") end
	local ten = {}
	for k in pairs(v) do ten[#ten + 1] = k end
	table.sort(ten)
	local out = {}
	for _, k in ipairs(ten) do out[#out + 1] = chuoi_json(k) .. ":" .. doi(v[k], duong_khoa .. "." .. k) end
	dang_xet[v] = nil
	return "{" .. table.concat(out, ",") .. "}"
end

if type(val) ~= "table" then loi("dòng 0: file không return một bảng (return " .. type(val) .. ")") end
local json = doi(val, "shot")
print('{"ok":true,"bang":' .. json .. "}")
