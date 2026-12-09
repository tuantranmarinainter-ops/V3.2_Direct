--!nonstrict
-- CHAY: gọi máy theo mã khâu, mã hoá JSON đúng khuôn cổng, in dòng OK/ĐỎ, trả mã thoát.
-- Chạy trong lune và Studio: KHÔNG dùng @lune/*, game, Instance. Mọi I/O đi qua `ghi` và `in_` do bên gọi đưa vào.
local KC = require("./KIEM_CHUNG")
local CHAY = {}

CHAY.GOC = "@goc/" -- tiền tố đường tương đối GỐC DỰ ÁN (không phải tập) khi gọi ghi(); b5 mặc định ghi logs/kiem_kich_ban/<tập>_b5.md

local MAY = {
	b2 = function() return require("./KIEM_B2") end,
	b3 = function() return require("./KIEM_B3") end,
	b4 = function() return require("./KIEM_B4") end,
	b8 = function() return require("./KIEM_B8") end,
	km = function() return require("./KIEM_KM") end,
	b5 = function() return require("./KIEM_B5") end,
}
local BAT_BUOC_MUC = { "ten", "do", "nguong", "dat" } -- mục thiếu số đo vẫn phải có "do": null

-- ===== mã hoá JSON như json.dumps(ensure_ascii=False, indent=1) + khoá sắp theo byte =====
local ESC = { ['"'] = '\\"', ["\\"] = "\\\\", ["\n"] = "\\n", ["\r"] = "\\r", ["\t"] = "\\t", ["\b"] = "\\b", ["\f"] = "\\f" }
local function chuoi(s)
	return '"' .. s:gsub('[%c"\\]', function(c)
		if ESC[c] then return ESC[c] end
		if c == "\127" then return c end
		return string.format("\\u%04x", string.byte(c))
	end) .. '"'
end
local function so(x)
	if x ~= x then return "NaN" end
	if x == math.huge then return "Infinity" elseif x == -math.huge then return "-Infinity" end
	return KC.so_str(x)
end

local ma_hoa
function ma_hoa(v, sau, bat_buoc, khoa_cha)
	local t = type(v)
	if v == nil or v == KC.NULL then return "null" end
	if t == "boolean" then return v and "true" or "false" end
	if t == "number" then return so(v) end
	if t == "string" then return chuoi(v) end
	if t ~= "table" then return "null" end
	local vao, ra = string.rep(" ", sau + 1), string.rep(" ", sau)
	if next(v) == nil then return KC.kieu_rong(v) == "bang" and "{}" or "[]" end
	local ph = {}
	if KC.la_mang(v) then
		local mx = 0
		for k in pairs(v) do if k > mx then mx = k end end
		local con_bb = (khoa_cha == "muc") and BAT_BUOC_MUC or nil
		for i = 1, mx do ph[i] = vao .. ma_hoa(v[i], sau + 1, con_bb, nil) end
		return "[\n" .. table.concat(ph, ",\n") .. "\n" .. ra .. "]"
	end
	local ks, co = {}, {}
	for k in pairs(v) do local s = tostring(k); ks[#ks + 1] = s; co[s] = true end
	for _, k in ipairs(bat_buoc or {}) do if not co[k] then ks[#ks + 1] = k end end
	table.sort(ks)
	for i, k in ipairs(ks) do
		local val = v[k]
		if val == nil then val = v[tonumber(k) or k] end
		ph[i] = vao .. chuoi(k) .. ": " .. ma_hoa(val, sau + 1, nil, (sau == 0) and k or nil)
	end
	return "{\n" .. table.concat(ph, ",\n") .. "\n" .. ra .. "}"
end
CHAY.ma_hoa = function(v) return ma_hoa(v, 0, nil, nil) .. "\n" end

local function dai_hon(s, n) -- str(do)[:120] theo code point
	if utf8.len(s) and utf8.len(s) > n then return s:sub(1, utf8.offset(s, n + 1) - 1) end
	return s
end

local function duong_ra(opt, mac_dinh, ten_ra, duoi)
	local ra = opt and opt.ra
	if not ra or ra == "" then return mac_dinh end
	if ra:lower():sub(-#duoi) == duoi then return ra end
	return (ra:gsub("/+$", "")) .. "/" .. ten_ra
end

-- chay_may(b, may, doc, opt, ghi, in_): chạy một máy đã nạp (tách ra để test bằng máy giả)
function CHAY.chay_may(b, may, doc, opt, ghi, in_)
	opt = opt or {}
	local kq, ma = may.cham(doc, opt)
	ma = ma or 0
	if b == "b5" then
		local f = duong_ra(opt, kq.ra_rel or (CHAY.GOC .. "logs/kiem_kich_ban/" .. doc.ten_tap .. "_b5.md"), doc.ten_tap .. "_b5.md", ".md")
		ghi(f, kq.md)
		for dong in (kq.md:gsub("\n+$", "") .. "\n"):gmatch("([^\n]*)\n") do in_(dong) end
		return ma
	end
	local f = duong_ra(opt, b .. "/kiem_" .. b .. ".json", "kiem_" .. b .. ".json", ".json")
	ghi(f, CHAY.ma_hoa(kq))
	local muc, do_dem = kq.muc or {}, 0
	for i = 1, #muc do
		local m = muc[i]
		if not m.dat then do_dem += 1 end
		local tl = (m.thieu and m.thieu ~= "") and ("| " .. m.thieu) or ""
		in_((m.dat and "OK " or "ĐỎ ") .. " " .. m.ten .. " | " .. dai_hon(KC.py_str(m["do"]), 120) .. " | " .. KC.py_str(m.nguong) .. " " .. tl)
	end
	in_(f .. ": " .. (#muc - do_dem) .. "/" .. #muc .. " đạt")
	return ma
end

-- chay(b, doc, opt, ghi, in_) -> mã thoát (0 đạt, 1 còn mục đỏ, 2 chưa có máy / khâu không rõ / lỗi đầu vào của máy)
function CHAY.chay(b, doc, opt, ghi, in_)
	local nap = MAY[b]
	if not nap then in_("khâu không rõ: " .. tostring(b)); return 2 end
	local ok, may = pcall(nap)
	if not ok then
		-- chỉ "không tìm thấy module KIEM_<B>" mới là chưa có máy; lỗi cú pháp/nạp khác phải hiện ra
		local e, ten = tostring(may), "KIEM_" .. b:upper()
		if e:find(ten, 1, true) and (e:find("could not resolve", 1, true) or e:find("not a valid member", 1, true) or e:find("Infinite yield", 1, true)) and not e:find("syntax error", 1, true) then
			in_("chưa có máy " .. b)
		else
			in_("lỗi nạp máy " .. b .. ": " .. e)
		end
		return 2
	end
	if type(may) ~= "table" or type(may.cham) ~= "function" then
		in_("lỗi nạp máy " .. b .. ": module không trả {cham = hàm}")
		return 2
	end
	return CHAY.chay_may(b, may, doc, opt, ghi, in_)
end

return CHAY
