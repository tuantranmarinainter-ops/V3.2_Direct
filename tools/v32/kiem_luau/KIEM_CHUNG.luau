--!nonstrict
-- KIEM_CHUNG: phần dùng chung của 6 máy chấm V3.2 (thay tools/v32/kiem/chung.py + do_chong.py).
-- Chạy trong lune và Studio: KHÔNG dùng @lune/*, game, Instance. Mọi hàm nhận `doc` (bộ đọc doc_lune / DOC_CAU).
-- Quy ước số: Luau không phân biệt 1 và 1.0 -> số nguyên giá trị (|x|<1e15) in dạng nguyên, số thực in KC.repr.
-- Quy ước tên: `do` là từ khoá Luau -> mục dùng m["do"]; tham số tên do_.
local KC = {}

-- ===== giá trị đặc biệt =====
local NULL = table.freeze(setmetatable({}, { __tostring = function() return "null" end }))
KC.NULL = NULL
local MT_MANG, MT_BANG = { kieu = "mang" }, { kieu = "bang" }
function KC.mang(t) return setmetatable(t, MT_MANG) end -- bảng rỗng này mã hoá thành []
function KC.bang(t) return setmetatable(t, MT_BANG) end -- bảng rỗng này mã hoá thành {}
function KC.kieu_rong(t) local m = getmetatable(t); return m and m.kieu or nil end
local function nz(v) if v == nil then return NULL end return v end
KC.nz = nz
local function truthy(v)
	if v == nil or v == false or v == NULL or v == 0 or v == "" then return false end
	if type(v) == "table" and next(v) == nil then return false end
	return true
end
KC.truthy = truthy

-- ===== JSON: mảng / bảng =====
function KC.la_mang(t)
	if type(t) ~= "table" then return false end
	for k in pairs(t) do if type(k) ~= "number" then return false end end
	return true
end
function KC.la_bang(t)
	if type(t) ~= "table" then return false end
	if next(t) == nil then return true end
	for k in pairs(t) do if type(k) == "string" then return true end end
	return false
end
local la_mang, la_bang = KC.la_mang, KC.la_bang
-- mảng đủ phần tử (không thủng do null giữa mảng)
-- json_giai ghi độ dài thật (kể cả null cuối mảng) vào metatable.n
local function day_du(t)
	local n, mx = 0, 0
	for k in pairs(t) do n += 1; if k > mx then mx = k end end
	local m = getmetatable(t)
	return n == (m and m.n or mx)
end
KC.day_du = day_du

-- ===== bảng Unicode (sinh từ Python unicodedata; phủ Latin, Hy Lạp, Kirin, Latin mở rộng, tiếng Việt) =====
local LOWER_RUNS = "c0,23,1,32;d8,7,1,32;100,24,2,1;132,3,2,1;139,8,2,1;14a,23,2,1;178,1,1,-121;179,3,2,1;181,1,1,210;182,2,2,1;186,1,1,206;187,1,1,1;189,2,1,205;18b,1,1,1;18e,1,1,79;18f,1,1,202;190,1,1,203;191,1,1,1;193,1,1,205;194,1,1,207;196,1,1,211;197,1,1,209;198,1,1,1;19c,1,1,211;19d,1,1,213;19f,1,1,214;1a0,3,2,1;1a6,1,1,218;1a7,1,1,1;1a9,1,1,218;1ac,1,1,1;1ae,1,1,218;1af,1,1,1;1b1,2,1,217;1b3,2,2,1;1b7,1,1,219;1b8,1,1,1;1bc,1,1,1;1c4,1,1,2;1c5,1,1,1;1c7,1,1,2;1c8,1,1,1;1ca,1,1,2;1cb,9,2,1;1de,9,2,1;1f1,1,1,2;1f2,2,2,1;1f6,1,1,-97;1f7,1,1,-56;1f8,20,2,1;220,1,1,-130;222,9,2,1;23a,1,1,10795;23b,1,1,1;23d,1,1,-163;23e,1,1,10792;241,1,1,1;243,1,1,-195;244,1,1,69;245,1,1,71;246,5,2,1;370,2,2,1;376,1,1,1;37f,1,1,116;386,1,1,38;388,3,1,37;38c,1,1,64;38e,2,1,63;391,17,1,32;3a3,9,1,32;3cf,1,1,8;3d8,12,2,1;3f4,1,1,-60;3f7,1,1,1;3f9,1,1,-7;3fa,1,1,1;3fd,3,1,-130;400,16,1,80;410,32,1,32;460,17,2,1;48a,27,2,1;4c0,1,1,15;4c1,7,2,1;4d0,48,2,1;1e00,75,2,1;1e9e,1,1,-7615;1ea0,48,2,1;1f08,8,1,-8;1f18,6,1,-8;1f28,8,1,-8;1f38,8,1,-8;1f48,6,1,-8;1f59,4,2,-8;1f68,8,1,-8;1f88,8,1,-8;1f98,8,1,-8;1fa8,8,1,-8;1fb8,2,1,-8;1fba,2,1,-74;1fbc,1,1,-9;1fc8,4,1,-86;1fcc,1,1,-9;1fd8,2,1,-8;1fda,2,1,-100;1fe8,2,1,-8;1fea,2,1,-112;1fec,1,1,-7;1ff8,2,1,-128;1ffa,2,1,-126;1ffc,1,1,-9;2160,16,1,16;ff21,26,1,32"
local DECOMP1 = "AAAAAA_CEEEEIIII_NOOOOO__UUUUY__aaaaaa_ceeeeiiii_nooooo__uuuuy_yAaAaAaCcCcCcCcDd__EeEeEeEeEeGgGgGgGgHh__IiIiIiIiI___JjKk_LlLlLl____NnNnNn___OoOoOo__RrRrRrSsSsSsSsTtTt__UuUuUuUuUuUuWwYyYZzZzZz_________________________________Oo_____________Uu____________________________AaIiOoUuUuUuUuUu_AaAa____GgKkOoOo__j___Gg__NnAa____AaAaEeEeIiIiOoOoRrRrUuUuSsTt__Hh______AaEeOoOoOoOoYy____________________________" -- U+00C0..U+024F: chữ cái gốc ASCII sau NFD ("_" nếu không có)
local DECOMP2 = "AaBbBbBbCcDdDdDdDdDdEeEeEeEeEeFfGgHhHhHhHhHhIiIiKkKkKkLlLlLlLlMmMmMmNnNnNnNnOoOoOoOoPpPpRrRrRrRrSsSsSsSsSsTtTtTtTtUuUuUuUuUuVvVvWwWwWwWwWwXxXxYyZzZzZzhtwy______AaAaAaAaAaAaAaAaAaAaAaAaEeEeEeEeEeEeEeEeIiIiOoOoOoOoOoOoOoOoOoOoOoOoUuUuUuUuUuUuUuYyYyYyYy______" -- U+1E00..U+1EFF
local LOWER, DECOMP = {}, {}
for s, n, st, d in LOWER_RUNS:gmatch("(%x+),(%d+),(%d+),(%-?%d+)") do
	local cp = tonumber(s, 16)
	for _ = 1, tonumber(n) do LOWER[cp] = cp + tonumber(d); cp += tonumber(st) end
end
for i = 1, #DECOMP1 do local c = DECOMP1:sub(i, i); if c ~= "_" then DECOMP[0xC0 + i - 1] = c end end
for i = 1, #DECOMP2 do local c = DECOMP2:sub(i, i); if c ~= "_" then DECOMP[0x1E00 + i - 1] = c end end
local CP = utf8.charpattern
local function la_dau_ket_hop(cp) -- Mn thường gặp
	return (cp >= 0x300 and cp <= 0x36F) or (cp >= 0x1AB0 and cp <= 0x1AFF) or (cp >= 0x1DC0 and cp <= 0x1DFF)
		or (cp >= 0x20D0 and cp <= 0x20FF) or (cp >= 0xFE20 and cp <= 0xFE2F)
end

-- UTF-8 hỏng -> mỗi byte hỏng thành U+FFFD; \r\n và \r lẻ -> \n (như Path.read_text)
function KC.chu_sach(s)
	s = s:gsub("\r\n", "\n")
	s = s:gsub("\r", "\n")
	if utf8.len(s) then return s end
	local out, i = {}, 1
	while i <= #s do
		local ok, pos = utf8.len(s, i)
		if ok then out[#out + 1] = s:sub(i); break end
		out[#out + 1] = s:sub(i, pos - 1); out[#out + 1] = "\u{FFFD}"; i = pos + 1
	end
	return table.concat(out)
end

function KC.dai(s) return utf8.len(s) or #s end

function KC.thuong(s) -- lower Unicode (như str.lower, trừ sigma cuối từ)
	s = tostring(s)
	if not s:find("[\128-\255]") then return (s:lower()) end
	if not utf8.len(s) then s = KC.chu_sach(s) end
	return (s:gsub(CP, function(ch)
		local cp = utf8.codepoint(ch)
		if cp < 128 then return ch:lower() end
		if cp == 0x130 then return "i\u{307}" end
		local l = LOWER[cp]
		return l and utf8.char(l) or ch
	end))
end
local thuong = KC.thuong

local function phan_ra(s, bo_dau_d) -- NFD rồi bỏ dấu: chữ có dấu -> chữ gốc, dấu kết hợp bỏ
	return (s:gsub(CP, function(ch)
		local cp = utf8.codepoint(ch)
		if cp < 128 then return ch end
		if cp == 0x111 and bo_dau_d then return "d" end
		if la_dau_ket_hop(cp) then return "" end
		return DECOMP[cp] or ch
	end))
end

function KC.bo_dau(s) -- lower, đ->d, bỏ dấu
	return phan_ra(thuong(s), true)
end

function KC.ascii_ten(s) -- 'Bạn gái' -> 'BanGai'
	s = tostring(s):gsub("đ", "d"):gsub("Đ", "D")
	if not utf8.len(s) then s = KC.chu_sach(s) end
	s = phan_ra(s, false)
	local out = {}
	for w in s:gmatch("[A-Za-z0-9]+") do out[#out + 1] = w:sub(1, 1):upper() .. w:sub(2) end
	return table.concat(out)
end

function KC.trim(s) return (tostring(s):gsub("^%s+", ""):gsub("%s+$", "")) end

-- vị trí code point (0-based) của chu trong s, không chồng; chu rỗng -> {}. (Gọi sau KC.thuong nếu cần không phân biệt hoa thường.)
function KC.tim_het(s, chu)
	local kq = {}
	if chu == "" then return kq end
	local init, dem, vi = 1, 0, 1 -- dem = số cp trong s[1 .. vi-1]
	while true do
		local a, b = s:find(chu, init, true)
		if not a then break end
		dem += (utf8.len(s, vi, a - 1) or (a - vi)); vi = a
		kq[#kq + 1] = dem
		init = b + 1
	end
	return kq
end

local function la_chu(cp) -- \w Unicode (xấp xỉ: chữ cái, chữ số, gạch dưới)
	if cp < 128 then return (cp >= 48 and cp <= 57) or (cp >= 65 and cp <= 90) or (cp >= 97 and cp <= 122) or cp == 95 end
	if cp < 0xC0 then return cp == 0xAA or cp == 0xB5 or cp == 0xBA or cp == 0xB2 or cp == 0xB3 or cp == 0xB9 or (cp >= 0xBC and cp <= 0xBE) end
	if cp == 0xD7 or cp == 0xF7 then return false end
	if cp < 0x2B0 then return true end
	if cp >= 0x370 and cp <= 0x58F then return true end
	return (cp >= 0x1E00 and cp <= 0x1FFF) or (cp >= 0x3040 and cp <= 0x30FF) or (cp >= 0x3400 and cp <= 0x9FFF)
		or (cp >= 0xAC00 and cp <= 0xD7A3) or (cp >= 0xFF10 and cp <= 0xFF19) or (cp >= 0xFF21 and cp <= 0xFF3A) or (cp >= 0xFF41 and cp <= 0xFF5A)
end
KC.la_chu = la_chu

-- (?<!\w)(từ1|từ2)(?!\w) không phân biệt hoa thường
function KC.co_tu(s, tu)
	local t = thuong(s)
	if not utf8.len(t) then t = KC.chu_sach(t) end
	for _, w in ipairs(tu) do
		local wl = thuong(w)
		if wl ~= "" then
			local init = 1
			while true do
				local a, b = t:find(wl, init, true)
				if not a then break end
				local truoc = a == 1 or not la_chu(utf8.codepoint(t, utf8.offset(t, -1, a)))
				local sau = b == #t or not la_chu(utf8.codepoint(t, b + 1))
				if truoc and sau then return true end
				init = a + 1
			end
		end
	end
	return false
end

-- ===== số =====
local function so_nguyen(x) return x == math.floor(x) and math.abs(x) < 1e15 end
function KC.tron(x, n) -- round(x, n) Python (n nil: round(x))
	if x ~= x or math.abs(x) == math.huge then return x end
	return tonumber(string.format("%." .. (n or 0) .. "f", x)) + 0
end
function KC.f(x, n) return string.format("%." .. n .. "f", x) end -- f"{x:.nf}"
function KC.g(x) -- f"{x:g}"
	if x ~= x then return "nan" end
	if x == math.huge then return "inf" elseif x == -math.huge then return "-inf" end
	return string.format("%g", x)
end
function KC.repr(x) -- repr(float) Python (mạch ngắn nhất khứ hồi); 3 -> "3.0"
	if x ~= x then return "nan" end
	if x == math.huge then return "inf" elseif x == -math.huge then return "-inf" end
	if x == 0 then return (1 / x < 0) and "-0.0" or "0.0" end
	local s
	for p = 0, 16 do s = string.format("%." .. p .. "e", x); if tonumber(s) == x then break end end
	local dau, mant, ex = s:match("^(%-?)([%d%.]+)e([+-]%d+)$")
	local digits = mant:gsub("%.", ""):gsub("0+$", "")
	if digits == "" then digits = "0" end
	local e10 = tonumber(ex)
	if e10 >= -4 and e10 < 16 then
		if e10 >= 0 then
			local ip = digits:sub(1, e10 + 1)
			if #ip < e10 + 1 then ip ..= string.rep("0", e10 + 1 - #ip) end
			local fp = digits:sub(e10 + 2)
			return dau .. ip .. "." .. (fp == "" and "0" or fp)
		end
		return dau .. "0." .. string.rep("0", -e10 - 1) .. digits
	end
	local m = digits:sub(1, 1) .. (#digits > 1 and ("." .. digits:sub(2)) or "")
	return dau .. m .. "e" .. (e10 < 0 and "-" or "+") .. string.format("%02d", math.abs(e10))
end
function KC.so_str(x) -- str(số) trong f-string: nguyên giá trị -> dạng nguyên
	if x ~= x or math.abs(x) == math.huge then return KC.repr(x) end
	if x == 0 then return (1 / x < 0) and "-0.0" or "0" end
	if so_nguyen(x) then return string.format("%.0f", x) end
	return KC.repr(x)
end

local function py_repr(v)
	if type(v) == "string" then
		local q = (v:find("'", 1, true) and not v:find('"', 1, true)) and '"' or "'"
		local e = v:gsub("\\", "\\\\"):gsub("\n", "\\n"):gsub("\r", "\\r"):gsub("\t", "\\t")
		if q == "'" then e = e:gsub("'", "\\'") end
		return q .. e .. q
	end
	return nil
end
local function py_str(v) -- str() Python (None/True/False, danh sách [a, b], từ điển {'k': v})
	local t = type(v)
	if v == nil or v == NULL then return "None" end
	if t == "boolean" then return v and "True" or "False" end
	if t == "number" then return KC.so_str(v) end
	if t == "string" then return v end
	if t == "table" then
		local ph = {}
		if la_mang(v) then
			if next(v) == nil then return KC.kieu_rong(v) == "bang" and "{}" or "[]" end
			local mx = 0
			for k in pairs(v) do if k > mx then mx = k end end
			for i = 1, mx do ph[i] = py_repr(v[i]) or py_str(v[i]) end
			return "[" .. table.concat(ph, ", ") .. "]"
		end
		local ks = {}
		for k in pairs(v) do ks[#ks + 1] = k end
		table.sort(ks, function(a, b) return tostring(a) < tostring(b) end)
		for i, k in ipairs(ks) do ph[i] = (py_repr(tostring(k))) .. ": " .. (py_repr(v[k]) or py_str(v[k])) end
		return "{" .. table.concat(ph, ", ") .. "}"
	end
	return tostring(v)
end
KC.py_str = py_str
KC.py_repr = function(v) return py_repr(v) or py_str(v) end

-- ===== so sánh / sắp ổn định =====
local function hang(v)
	if v == nil or v == NULL then return 0 end
	local t = type(v)
	if t == "boolean" or t == "number" then return 1 end
	if t == "string" then return 2 end
	return 3
end
local function so_sanh(a, b)
	local ha, hb = hang(a), hang(b)
	if ha ~= hb then return ha < hb and -1 or 1 end
	if ha == 0 then return 0 end
	if ha == 1 then
		if type(a) == "boolean" then a = a and 1 or 0 end
		if type(b) == "boolean" then b = b and 1 or 0 end
		return a < b and -1 or (a > b and 1 or 0)
	end
	if ha == 2 then return a < b and -1 or (a > b and 1 or 0) end
	local ma, mb = 0, 0
	for k in pairs(a) do if type(k) == "number" and k > ma then ma = k end end
	for k in pairs(b) do if type(k) == "number" and k > mb then mb = k end end
	for i = 1, math.min(ma, mb) do
		local c = so_sanh(a[i], b[i])
		if c ~= 0 then return c end
	end
	return ma < mb and -1 or (ma > mb and 1 or 0)
end
KC.so_sanh = so_sanh
function KC.sap(t, khoa) -- trả BẢN SAO đã sắp ổn định (như sorted); khoa(v) -> số|chuỗi|bảng-tuple
	local it = {}
	for i, v in ipairs(t) do
		local k = v
		if khoa then k = khoa(v) end
		it[i] = { k = k, i = i, v = v }
	end
	table.sort(it, function(x, y)
		local c = so_sanh(x.k, y.k)
		if c ~= 0 then return c < 0 end
		return x.i < y.i
	end)
	local kq = {}
	for i, e in ipairs(it) do kq[i] = e.v end
	return kq
end

-- ===== bộ giải JSON thuần Luau (chỉ để mở chuỗi JSON lồng); null -> nil =====
local ESC = { ['"'] = '"', ["\\"] = "\\", ["/"] = "/", b = "\b", f = "\f", n = "\n", r = "\r", t = "\t" }
function KC.json_giai(s)
	local pos = 1
	local val
	local function ws() pos = s:find("[^ \t\r\n]", pos) or #s + 1 end
	local function chuoi()
		local out = {}
		pos += 1
		while true do
			local a = s:find('["\\]', pos)
			if not a then error("json") end
			out[#out + 1] = s:sub(pos, a - 1)
			if s:sub(a, a) == '"' then pos = a + 1; break end
			local e = s:sub(a + 1, a + 1)
			if e == "u" then
				local cp = tonumber(s:sub(a + 2, a + 5), 16) or error("json")
				pos = a + 6
				if cp >= 0xD800 and cp < 0xDC00 and s:sub(pos, pos + 1) == "\\u" then
					local lo = tonumber(s:sub(pos + 2, pos + 5), 16)
					if lo and lo >= 0xDC00 and lo < 0xE000 then cp = 0x10000 + (cp - 0xD800) * 0x400 + (lo - 0xDC00); pos += 6 end
				end
				out[#out + 1] = (cp >= 0xD800 and cp < 0xE000) and "\u{FFFD}" or utf8.char(cp)
			else
				out[#out + 1] = ESC[e] or error("json"); pos = a + 2
			end
		end
		return table.concat(out)
	end
	function val()
		ws()
		local c = s:sub(pos, pos)
		if c == "{" then
			local o, ks = {}, {}
			pos += 1; ws()
			if s:sub(pos, pos) == "}" then pos += 1; return KC.bang(o) end
			setmetatable(o, { kieu = "bang", thu_tu = ks }) -- thu_tu: khoá theo thứ tự xuất hiện trong tệp
			while true do
				ws(); if s:sub(pos, pos) ~= '"' then error("json") end
				local k = chuoi(); ws()
				if s:sub(pos, pos) ~= ":" then error("json") end
				if ks[k] == nil then ks[k] = true; ks[#ks + 1] = k end
				pos += 1; o[k] = val(); ws()
				local d = s:sub(pos, pos); pos += 1
				if d == "}" then return o elseif d ~= "," then error("json") end
			end
		elseif c == "[" then
			local a, n = {}, 0
			pos += 1; ws()
			if s:sub(pos, pos) == "]" then pos += 1; return KC.mang(a) end
			local mt = { kieu = "mang", n = 0 }
			setmetatable(a, mt)
			while true do
				n += 1; a[n] = val(); ws()
				local d = s:sub(pos, pos); pos += 1
				if d == "]" then mt.n = n; return a elseif d ~= "," then error("json") end
			end
		elseif c == '"' then return chuoi()
		elseif s:sub(pos, pos + 3) == "true" then pos += 4; return true
		elseif s:sub(pos, pos + 4) == "false" then pos += 5; return false
		elseif s:sub(pos, pos + 3) == "null" then pos += 4; return nil
		end
		local num = s:match("^-?%d+%.?%d*[eE]?[+-]?%d*", pos)
		if not num then error("json") end
		pos += #num
		return tonumber(num) or error("json")
	end
	local ok, kq = pcall(function() local v = val(); ws(); if pos <= #s then error("json") end; return v end)
	if ok then return kq end
	return nil
end

-- ===== dữ liệu tập: shot, câu, thời lượng, bản =====
function KC.so_do_gon(doc)
	local t = doc.json("tap.json")
	if type(t) ~= "table" or la_mang(t) and next(t) ~= nil then return false end
	local v = t.so_do
	if v == nil then v = "" end
	return thuong(KC.trim(py_str(v))) == "gon"
end

local DS_SHOT = { { "b6/shotlist.json", "t0", "t1" }, { "b6/cat_shot.json", "t0", "t1" }, { "b6/dope_sheet.json", "start", "end" } }
function KC.shot_list(doc) -- ({ {id, t0, t1, ...} }, tên tệp | nil) theo thứ tự phim
	for _, e in ipairs(DS_SHOT) do
		local f, a, b = e[1], e[2], e[3]
		local d = doc.json(f)
		if type(d) == "table" and next(d) ~= nil and la_bang(d) then
			d = (truthy(d.shot) and d.shot) or (truthy(d.shots) and d.shots) or {}
		end
		if type(d) == "table" and next(d) ~= nil and la_mang(d) and day_du(d) then
			local hop = true
			for _, s in ipairs(d) do
				if not (type(s) == "table" and s[a] ~= nil and s[b] ~= nil and tonumber(s[a]) and tonumber(s[b])) then hop = false; break end
			end
			if hop then
				local kq = {}
				for i, s in ipairs(d) do
					local o = {}
					for k, v in pairs(s) do o[k] = v end
					local id = s.id
					if id == nil then id = s.shot end
					if id == nil then id = i end
					o.id = py_str(id); o.t0 = tonumber(s[a]); o.t1 = tonumber(s[b])
					kq[i] = o
				end
				return kq, f
			end
		end
	end
	return {}, nil
end

function KC.cau_list(doc)
	local d = doc.json("b1/bang_duyet_thoai.json")
	local L = (type(d) == "table" and la_bang(d)) and d.cau or nil
	local ok = type(L) == "table" and next(L) ~= nil and la_mang(L) and day_du(L)
	if ok then for _, c in ipairs(L) do if not (type(c) == "table" and c.t1 ~= nil) then ok = false; break end end end
	if not ok then L = doc.json("b1/phan_canh.json") end
	local kq = {}
	if type(L) == "table" and la_mang(L) then
		local mx = 0
		for k in pairs(L) do if k > mx then mx = k end end
		for i = 1, mx do
			local c = L[i]
			if type(c) == "table" and c.t1 ~= nil then kq[#kq + 1] = c end
		end
	end
	return kq
end

function KC.thoi_luong(doc)
	local S = KC.shot_list(doc)
	if #S > 0 then return S[#S].t1 end
	local mx
	for _, c in ipairs(KC.cau_list(doc)) do
		local v = tonumber(c.t1)
		if v and (mx == nil or v > mx) then mx = v end
	end
	return mx
end

local BAN = { thu = true, ["thử"] = true, day_du = true, ["đầy đủ"] = true }
function KC.ban_thu(doc)
	local t = doc.json("tap.json")
	if type(t) == "table" and t.ban ~= nil then
		local b = thuong(py_str(t.ban))
		if BAN[b] then return b == "thu" or b == "thử" end
	end
	local d = KC.thoi_luong(doc)
	return d ~= nil and d < 60
end

-- ===== May: gom mục theo khuôn cổng =====
local May = {}
May.__index = May
function May.moi(b, doc)
	return setmetatable({ b = b, doc = doc, M = KC.mang({}), nguon = KC.bang({}) }, May)
end
function May:J(rel, mac)
	if self.doc.co(rel) then self.nguon[rel] = "có" end
	local d = self.doc.json(rel)
	if d == nil then return mac end
	return d
end
function May:muc(ten, do_, nguong, dat, thieu)
	local m = { ten = ten, ["do"] = do_, nguong = nguong, dat = truthy(dat) and do_ ~= nil and do_ ~= NULL }
	if truthy(thieu) then m.thieu = thieu end
	self.M[#self.M + 1] = m
end
function May:thieu(ten, nguong, tep, ai)
	self:muc(ten, nil, nguong, false, "thiếu " .. tep .. " (xuất bằng " .. ai .. ")")
end
function May:ket_qua(ten_module)
	return { sinh_boi = self.doc.sinh_boi(ten_module), muc = self.M, nguon_do = self.nguon }
end
KC.May = May

-- ===== mảng chồng / xuyên vật / vùng cấm (thay do_chong.py) =====
local LUAU = "tools/v32/kiem/do_chong.luau"
local MA = { b2 = { "LUẬT 29/11 ý 1 (cuối B2)", "B2.902" }, b3 = { "B3.902", nil }, b5 = { nil, "B5.905" }, b8 = { "B8.901", "B8.901" } }
local function doc_do(doc, rel)
	local d = doc.json(rel)
	if type(d) == "string" then d = KC.json_giai(d) end
	return d
end
local function ma0(b) local m = MA[b]; return m and py_str(m[1]) or "?" end
local function ma1(b) local m = MA[b]; return m and py_str(m[2]) or "?" end
local function thieu_do(b, ten, kieu) return nil, { "thiếu " .. b .. "/do/" .. ten .. " (xuất bằng " .. LUAU .. ', kieu="' .. kieu .. '")' } end
local function ds(v) if type(v) == "table" and la_mang(v) then return v end return {} end
local function khoa_sap(t) local ks = {}; for k in pairs(t) do ks[#ks + 1] = k end; table.sort(ks); return ks end
-- khoá theo thứ tự trong tệp (như dict Python); bảng không do json_giai sinh -> sắp theo byte
function KC.khoa_theo_tep(t)
	local m = getmetatable(t)
	local tt = m and m.thu_tu
	if not tt then return khoa_sap(t) end
	local kq = {}
	for _, k in ipairs(tt) do if t[k] ~= nil then kq[#kq + 1] = k end end
	return kq
end

function KC.chong(doc, b, ten)
	ten = ten or "do_chong.json"
	local d = doc_do(doc, b .. "/do/" .. ten)
	if type(d) ~= "table" or d.kieu ~= "chong" then return thieu_do(b, ten, "chong") end
	local cap, trung = ds(d.cap), ds(d.trung)
	local loi = {}
	for _, c in ipairs(cap) do
		loi[#loi + 1] = "NẶNG " .. ma0(b) .. ": mảng chồng " .. py_str(c.a) .. " ↔ " .. py_str(c.b) .. " (" .. py_str(c.s) .. " stud², cách " .. py_str(c.d) .. ") tại " .. py_str(c.c)
	end
	for _, t in ipairs(trung) do
		loi[#loi + 1] = "NẶNG " .. ma0(b) .. ": trùng tên trùng chỗ " .. py_str(t.a) .. " ↔ " .. py_str(t.b)
	end
	return { cap = #cap, trung = #trung, so_part = nz(d.so_part), luc = nz(d.luc) }, loi
end

function KC.xuyen(doc, b, ten)
	ten = ten or "do_xuyen.json"
	local d = doc_do(doc, b .. "/do/" .. ten)
	if type(d) ~= "table" or d.kieu ~= "xuyen" then return thieu_do(b, ten, "xuyen") end
	local X = d.xuyen
	if not truthy(X) or (la_mang(X) and next(X) ~= nil) then X = {} end
	local loi, n = {}, 0
	for _, k in ipairs(KC.khoa_theo_tep(X)) do
		local v = X[k]; n += 1
		loi[#loi + 1] = "NẶNG " .. ma1(b) .. ": xuyên vật " .. k .. " sâu " .. py_str(v.sau) .. " stud, " .. py_str(v.n) .. " mốc, " .. py_str(v.t0) .. ".." .. py_str(v.t1) .. " s"
	end
	local cfg = truthy(d.cfg) and d.cfg or {}
	return { cap = n, so_moc = nz(d.so_moc), sau_nguong = nz(cfg.sau) }, loi
end

function KC.vung(doc, b, ten)
	ten = ten or "do_vung.json"
	local d = doc_do(doc, b .. "/do/" .. ten)
	if type(d) ~= "table" or d.kieu ~= "vung" then return thieu_do(b, ten, "vung") end
	local V = truthy(d.vung) and d.vung or {}
	local tr = truthy(V.trong) and V.trong or {}
	if la_mang(tr) and next(tr) ~= nil then tr = {} end
	local dem, loi = KC.bang({}), {}
	for _, k in ipairs(KC.khoa_theo_tep(tr)) do
		local v = tr[k]
		dem[k] = #v
		if #v > 0 then
			local ba = {}
			for i = 1, math.min(3, #v) do ba[i] = v[i] end
			loi[#loi + 1] = "NẶNG luật dự án: " .. #v .. " part trong vùng cấm " .. k .. ", ví dụ " .. KC.py_repr(ba)
		end
	end
	return { trong = dem, tong = nz(V.tong) }, loi
end

-- ===== tiện ích mảng/bảng JSON dùng chung cho các máy =====
function KC.dai_mang(t) -- len() của mảng JSON (kể cả null cuối mảng; không lẫn KC.dai đếm code point)
	local m = getmetatable(t)
	if m and m.n then return m.n end
	local mx = 0
	for k in pairs(t) do if type(k) == "number" and k > mx then mx = k end end
	return mx
end
function KC.la_dict(v) return type(v) == "table" and KC.la_bang(v) and KC.kieu_rong(v) ~= "mang" end -- isinstance(v, dict)
function KC.la_list(v) return type(v) == "table" and KC.la_mang(v) and KC.kieu_rong(v) ~= "bang" end -- isinstance(v, list)
function KC.ds(v) -- phần tử mảng (bỏ nil) theo thứ tự; không phải mảng -> rỗng
	local kq = {}
	if type(v) == "table" and KC.la_mang(v) then
		for i = 1, KC.dai_mang(v) do if v[i] ~= nil then kq[#kq + 1] = v[i] end end
	end
	return kq
end
function KC.lst(t, n) -- t[:n] thành mảng JSON (rỗng -> [])
	local kq = {}
	for i = 1, math.min(n or #t, #t) do kq[i] = t[i] end
	return KC.mang(kq)
end
function KC.dem(t) -- len() của list/dict
	if type(t) ~= "table" then return 0 end
	if KC.la_mang(t) and next(t) ~= nil then return KC.dai_mang(t) end
	local n = 0
	for _ in pairs(t) do n += 1 end
	return n
end

return KC
