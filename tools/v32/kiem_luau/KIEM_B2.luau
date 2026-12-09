--!nonstrict
-- KIEM_B2: máy kiểm Bước 2 (khối xám), chép luật từ tools/v32/kiem/kiem_b2.py -> <tập>/b2/kiem_b2.json (khuôn cổng).
-- Đọc: b2/khoi_xam.json (khoi, moc, may, truc_pho_do), b1/the.json (moc, noi), b1/phan_canh.json (câu: vai moc_dau/moc_cuoi/di, nhịp).
-- Số đo Studio: b2/do/do_chong.json, do_xuyen.json, do_vung.json (tập cũ: b2/do_studio.json['vung']).
-- Ngưỡng: prompt V3.2 Bước 2 (trục phố 30-60 độ, số bối cảnh THỬ 3-4 / ĐẦY ĐỦ 6-7), B2.901 (người >= 3 stud trừ ôm/dìu, đường không cắt vật),
--   B2.902 (xuyên vật lần đầu), LUẬT 29/11 ý 1 (mảng chồng cuối B2: 0 cặp), luật dự án (không đụng quanh (0,0,0), x 300..1030).
-- Chạy trong lune và Studio: chỉ qua `doc`, không @lune/*, game, Instance.
local KC = require("./KIEM_CHUNG")
local B2 = {}

local DEM = 1.0 -- đệm thân khi xét đường đi cắt vật (stud)
local CACH = 3.0 -- B2.901
local NGOAI_LE = { "ôm", "dìu" } -- (?<!\w)(ôm|dìu)(?!\w), không phân biệt hoa thường

local truthy, la_mang, la_bang = KC.truthy, KC.la_mang, KC.la_bang

local dai, la_dict, la_list, ds, lst, dem = KC.dai_mang, KC.la_dict, KC.la_list, KC.ds, KC.lst, KC.dem
local function co_khoa(t, k) -- khoá có trong bảng (kể cả giá trị null)
	if t[k] ~= nil then return true end
	local m = getmetatable(t)
	return (m and m.thu_tu and m.thu_tu[k]) and true or false
end
local function so(x) return tonumber(x) or error("float(): không phải số: " .. KC.py_str(x)) end
local function dist2(a, b) return math.sqrt((a[1] - b[1]) ^ 2 + (a[2] - b[2]) ^ 2) end
local function chuoi(v) return KC.py_str(v) end

-- khối: {ten, nhom, loai, hop = {6 số}} từ bảng khoi_xam (kx)
function B2.khoi_tu(kx)
	local R = {}
	local K = (type(kx) == "table" and truthy(kx.khoi)) and kx.khoi or {}
	for _, k in ipairs(ds(K)) do
		if la_list(k) and dai(k) >= 9 then
			local hop = {}
			for i = 4, 9 do hop[#hop + 1] = so(k[i]) end
			R[#R + 1] = { ten = k[1], nhom = k[2], loai = k[3], hop = hop }
		elseif la_dict(k) and k.hop ~= nil then
			local hop = {}
			for _, x in ipairs(ds(k.hop)) do hop[#hop + 1] = so(x) end
			R[#R + 1] = { ten = k.ten, nhom = k.nhom, loai = k.loai, hop = hop }
		end
	end
	return R
end
function B2.khoi_list(doc) -- B3 dùng (không ghi nguon_do; máy B3 gọi khoi_tu với bảng đã đọc qua May:J)
	return B2.khoi_tu(doc.json("b2/khoi_xam.json"))
end

local function la_cung(k) return KC.thuong(chuoi(k.loai)) == "cung" end

function B2.cham(doc, opt)
	local M = KC.May.moi("b2", doc)
	local kx = M:J("b2/khoi_xam.json", {})
	if not truthy(kx) then kx = {} end
	local the = M:J("b1/the.json", {})
	if not truthy(the) then the = {} end
	local PCraw = M:J("b1/phan_canh.json", {})
	local PC = ds(truthy(PCraw) and PCraw or {})
	local co_pc = #PC > 0
	local K = B2.khoi_tu(kx)

	local moc = {}
	if la_dict(the) and type(the.moc) == "table" then
		for k, v in pairs(the.moc) do
			local xz = v
			if la_dict(v) then xz = v.xz end
			if la_list(xz) and dai(xz) >= 2 then moc[k] = { so(xz[1]), so(xz[dai(xz)]) } end
		end
	end
	if type(kx.moc) == "table" then
		for k, v in pairs(kx.moc) do
			if la_list(v) and dai(v) >= 2 then moc[k] = { so(v[1]), so(v[dai(v)]) } end
		end
	end

	if #K == 0 then
		M:thieu("khối xám có dữ liệu (b2/khoi_xam.json, khoi)", "> 0 khối", "b2/khoi_xam.json", "agent B2 (đo lại bằng Luau dựng/đo khối của tập)")
	else
		M:muc("số khối xám", #K, "> 0", true)
	end

	-- mốc của phân cảnh
	local dung_set, dung = {}, {}
	for _, c in ipairs(PC) do
		for _, v in ipairs(ds(c.vai)) do
			local d = la_dict(v.di) and v.di or {}
			for _, m in ipairs({ v.moc_dau or false, v.moc_cuoi or false, d.tu or false, d.den or false }) do
				if truthy(m) and not dung_set[m] then dung_set[m] = true; dung[#dung + 1] = m end
			end
		end
	end
	dung = KC.sap(dung)
	local thieu_moc = {}
	for _, m in ipairs(dung) do if not moc[m] then thieu_moc[#thieu_moc + 1] = m end end
	M:muc("mốc phân cảnh có toạ độ (moc_dau, moc_cuoi, đường đi mọi vai mọi câu)", co_pc and KC.mang(thieu_moc) or nil, "[]", co_pc and #thieu_moc == 0)

	-- B2.901 người cách ≥ 3 stud
	local gan, xau = nil, {}
	for _, c in ipairs(PC) do
		local ph = {}
		for _, v in ipairs(ds(c.vai)) do
			for _, b in ipairs(ds(v.nhip)) do
				for _, k in ipairs({ "tay", "than", "chu" }) do ph[#ph + 1] = b[k] == nil and "" or chuoi(b[k]) end
			end
		end
		local chu = table.concat(ph, " ") .. " " .. (c.loi == nil and "" or chuoi(c.loi))
		local mien = KC.co_tu(chu, NGOAI_LE)
		for _, khoa in ipairs({ "moc_dau", "moc_cuoi" }) do
			local o = {}
			for _, v in ipairs(ds(c.vai)) do
				local mk = v[khoa]
				if mk ~= nil and moc[mk] then o[#o + 1] = { v.vai, moc[mk] } end
			end
			for i = 1, #o do
				for j = i + 1, #o do
					local a, pa, b, pb = o[i][1], o[i][2], o[j][1], o[j][2]
					if a ~= b then
						local d = dist2(pa, pb)
						if not mien then
							if gan == nil or d < gan then gan = d end
							if d < CACH then
								xau[#xau + 1] = "câu " .. chuoi(c.cau) .. " " .. khoa .. ": " .. chuoi(a) .. "–" .. chuoi(b) .. " " .. KC.f(d, 2)
							end
						end
					end
				end
			end
		end
	end
	M:muc("B2.901 người cách người nhỏ nhất (đầu/cuối câu, trừ câu ôm/dìu), stud",
		gan ~= nil and { min = KC.tron(gan, 2), duoi_3 = lst(xau, 10) } or nil, ">= " .. KC.repr(CACH), gan ~= nil and #xau == 0)

	-- B2.901 đường đi không cắt vật cứng
	local cung = {}
	for _, k in ipairs(K) do if la_cung(k) then cung[#cung + 1] = k end end
	local function cat(p, q, h)
		local x0, x1, z0, z1 = h[1] - DEM, h[2] + DEM, h[5] - DEM, h[6] + DEM
		for i = 0, 40 do
			local t = i / 40
			local x, z = p[1] + (q[1] - p[1]) * t, p[2] + (q[2] - p[2]) * t
			if x0 < x and x < x1 and z0 < z and z < z1 then return true end
		end
		return false
	end
	local luot, cat_ds = 0, {}
	for _, c in ipairs(PC) do
		for _, v in ipairs(ds(c.vai)) do
			local d = v.di
			if la_dict(d) and d.tu ~= nil and d.den ~= nil and moc[d.tu] and moc[d.den] then
				luot += 1
				for _, k in ipairs(cung) do
					if cat(moc[d.tu], moc[d.den], k.hop) then
						cat_ds[#cat_ds + 1] = "câu " .. chuoi(c.cau) .. " " .. chuoi(v.vai) .. " " .. chuoi(d.tu) .. "→" .. chuoi(d.den) .. " × " .. chuoi(k.ten)
					end
				end
			end
		end
	end
	local co_k = #K > 0
	M:muc("B2.901 lượt đi cắt khối cứng (đệm thân " .. KC.repr(DEM) .. " stud)", co_k and { so_luot = luot, cat = lst(cat_ds, 10) } or nil, "0 cắt", co_k and #cat_ds == 0)

	-- khối cứng chồng thể tích
	local ch = {}
	for i = 1, #cung do
		for j = i + 1, #cung do
			local a, b = cung[i], cung[j]
			local ov, tot = {}, true
			for _, ix in ipairs({ 1, 3, 5 }) do
				local o = math.min(a.hop[ix + 1], b.hop[ix + 1]) - math.max(a.hop[ix], b.hop[ix])
				ov[#ov + 1] = o
				if not (o > 0.01) then tot = false end
			end
			if tot then ch[#ch + 1] = chuoi(a.ten) .. "×" .. chuoi(b.ten) .. " " .. KC.f(ov[1] * ov[2] * ov[3], 2) end
		end
	end
	M:muc("khối cứng chồng thể tích (hộp trục)", co_k and lst(ch, 10) or nil, "[]", co_k and #ch == 0)

	-- máy đánh dấu
	local may = {}
	if type(kx.may) == "table" then
		for _, m in ipairs(ds(kx.may)) do
			if la_dict(m) and truthy(m.p) then may[#may + 1] = m end
		end
	end
	local trong, sat = {}, {}
	for _, m in ipairs(may) do
		local p = m.p
		for _, k in ipairs(cung) do
			local h = k.hop
			if h[1] < p[1] and p[1] < h[2] and h[3] < p[2] and p[2] < h[4] and h[5] < p[3] and p[3] < h[6] then
				trong[#trong + 1] = "máy " .. chuoi(m.id) .. " trong " .. chuoi(k.ten)
			end
		end
		-- mốc có người trong lúc máy dùng (câu chồng khung giờ máy); máy/câu không ghi giờ thì xét mọi mốc đang dùng
		local co_gio = m.t0 ~= nil and m.t1 ~= nil
		local mm = {}
		if co_pc then
			for _, c in ipairs(PC) do
				if not co_gio or c.t0 == nil or (c.t0 < m.t1 and c.t1 > m.t0) then
					for _, v in ipairs(ds(c.vai)) do
						if v.moc_dau ~= nil then mm[v.moc_dau] = true end
						if v.moc_cuoi ~= nil then mm[v.moc_cuoi] = true end
					end
				end
			end
		else
			for n in pairs(moc) do mm[n] = true end
		end
		local ten = {}
		for n in pairs(mm) do if moc[n] then ten[#ten + 1] = n end end
		for _, n in ipairs(KC.sap(ten)) do
			if dist2({ p[1], p[3] }, moc[n]) < 1 then sat[#sat + 1] = "máy " .. chuoi(m.id) .. " sát mốc " .. chuoi(n) end
		end
	end
	M:muc("điểm máy đánh dấu: số máy; máy trong khối cứng; máy sát mốc người < 1 stud",
		truthy(kx) and { so_may = #may, trong = lst(trong, 5), sat = lst(sat, 5) } or nil, ">= 1 máy, 0 trong khối, 0 sát", #may > 0 and #trong == 0 and #sat == 0)

	-- hướng trục phố
	local tp
	if co_khoa(kx, "truc_pho_do") then tp = kx.truc_pho_do else tp = the.truc_pho_do end
	if tp == nil then
		M:thieu("hướng trục phố chính lệch trục X (độ)", "30–60", 'khoá "truc_pho_do" trong b2/khoi_xam.json', "agent B2 ghi góc khi dựng (đo hướng dãy nhà trong Studio)")
	else
		local a = math.abs(so(tp)) % 180
		a = math.min(a, 180 - a)
		M:muc("hướng trục phố chính lệch trục X (độ)", KC.tron(a, 1), "30–60", a >= 30 and a <= 60)
	end

	-- số bối cảnh
	local noi = la_dict(the.noi) and the.noi or nil
	local sb
	if noi and truthy(noi) then
		sb = dem(noi)
	else
		local tap, n = {}, 0
		for _, c in ipairs(PC) do
			if truthy(c.noi) and not tap[c.noi] then tap[c.noi] = true; n += 1 end
		end
		sb = n > 0 and n or nil
	end
	local thu = KC.ban_thu(doc)
	M:muc("số bối cảnh (" .. (thu and "THỬ" or "ĐẦY ĐỦ") .. ")", sb, thu and "3–4" or "6–7",
		sb ~= nil and (thu and (sb >= 3 and sb <= 4) or (not thu and (sb >= 6 and sb <= 7))))

	-- đo Studio
	local do_, loi = KC.chong(doc, "b2")
	M:muc("LUẬT 29/11 ý 1: mảng chồng cuối B2 (cặp mặt cùng phẳng chồng ≥ 0,25 stud², trùng tên trùng chỗ)", do_, "0 cặp, 0 trùng", do_ ~= nil and #loi == 0,
		do_ == nil and loi[1] or nil)
	do_, loi = KC.xuyen(doc, "b2")
	M:muc("B2.902 xuyên vật lần đầu (bộ phận diễn viên sâu > 0,25 stud vào vật)", do_, "0 cặp", do_ ~= nil and #loi == 0, do_ == nil and loi[1] or nil)
	do_, loi = KC.vung(doc, "b2")
	if do_ == nil then
		local ds_ = M:J("b2/do_studio.json", {})
		local cu = la_dict(ds_) and ds_.vung or nil
		if la_dict(cu) then
			local qg, x3 = dem(cu.vat_quanh_goc or {}), dem(cu.vat_x300_1030 or {})
			do_ = { trong = { quanh_0_0_0 = qg, x_300_1030 = x3 }, tong = KC.nz(cu.tong), nguon = "b2/do_studio.json (tập cũ)" }
			loi = (qg == 0 and x3 == 0) and {} or { "có vật trong vùng cấm" }
		end
	end
	M:muc("luật dự án: không có part quanh (0,0,0) |x|,|z| <= 300 và x 300..1030", do_, "0 part", do_ ~= nil and #loi == 0, do_ == nil and loi[1] or nil)

	local ket = M:ket_qua("KIEM_B2.luau")
	local ma = 0
	for _, m in ipairs(M.M) do if not m.dat then ma = 1 end end
	return ket, ma
end

return B2
