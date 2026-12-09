--!nonstrict
-- KIEM_B4: máy kiểm Bước 4 (ánh sáng), chép luật từ tools/v32/kiem/kiem_b4.py -> <tập>/b4/kiem_b4.json (khuôn cổng).
-- Số đo Studio: b4/do/do_anh_sang_A.json (tools/v32/kiem/do_anh_sang.luau sau Ap("A")); tập cũ: b4/anh/tho/thuoc_tinh.json.
-- Số đo pixel (bước đo Python, không có ngưỡng): b4/do/do_anh_goc.json + b4/do/do_anh_shot.json (do_anh.py --b4), km/do_nhay.json (do_nhay.py).
-- Dữ liệu tập: b6/shotlist.json (người nói 'chinh'), b4/dieu_chinh.json (chỉnh riêng theo shot), km/video_nhap.mp4 (nháy ở chỗ cắt).
-- Ngưỡng: prompt V3.2 Bước 4: preset A (đọc thẳng từ dòng "Preset A" của prompt), LightingStyle = Realistic, độ sáng 4 góc A 95–125,
--   B thấp hơn A 5–15, mặt trời cao 22–28°. UPDATE_BETA1 B4.902/L9: <= 20% shot chỉnh riêng, nháy ở chỗ cắt đo trên nháp.
--   Da mặt [0,40; 0,85], cháy < 2%, đen < 5%, liền kề <= 0,15, nháy 20/255: ngưỡng của bản tập Rửa xe (prompt chưa ghi số).
-- Chạy trong lune và Studio: chỉ qua `doc`, không @lune/*, game, Instance.
local KC = require("./KIEM_CHUNG")
local B4 = {}

local LUAU = "tools/v32/kiem/do_anh_sang.luau"
local DO_ANH = "tools/v32/kiem/do_anh.py --b4"
local DO_NHAY = "tools/v32/kiem/do_nhay.py"
local CHUP_A = 'chụp CN (noi_chung.luau, cho = 5) sau Ap("A")'
local truthy, la_dict, la_list, dem, lst = KC.truthy, KC.la_dict, KC.la_list, KC.dem, KC.lst
local PROMPT = "Roblox_Story_Director_Prompt_V3_2_Ro.md"
local NHOM = { "ColorCorrection", "Bloom", "SunRays", "Atmosphere", "Lighting" }

-- ===== preset A: quét dòng "- **Preset A" như re.finditer của Python =====
-- \b(ColorCorrection|Bloom|SunRays|Atmosphere|Lighting)\b  |  \b([A-Z][A-Za-z_]+) (\(\d+, ?\d+, ?\d+\)|-?\d+(?:\.\d+)?|bật)
local function chu_truoc(s, i) -- ký tự ngay trước byte i có là \w
	if i <= 1 then return false end
	local b = utf8.offset(s, -1, i)
	return b ~= nil and KC.la_chu(utf8.codepoint(s, b))
end
local function chu_tai(s, i)
	if i > #s then return false end
	return KC.la_chu(utf8.codepoint(s, i))
end

-- (dong) -> ({khoá: số | {r,g,b} | true}, {khoá theo thứ tự chèn})
function B4.phan_tich_dong(dong)
	local R, tt, nhom = {}, {}, ""
	local i, n = 1, #dong
	while i <= n do
		local c = dong:byte(i)
		local tiep = i + 1
		if not (c >= 0x80 and c < 0xC0) and not chu_truoc(dong, i) then
			local gap = false
			for _, kw in ipairs(NHOM) do
				if dong:sub(i, i + #kw - 1) == kw and not chu_tai(dong, i + #kw) then
					nhom = (kw == "Lighting") and "" or kw
					tiep = i + #kw; gap = true
					break
				end
			end
			if not gap and c >= 65 and c <= 90 then
				local j = i + 1
				while j <= n and dong:sub(j, j):match("^[A-Za-z_]$") do j += 1 end
				if j > i + 1 and dong:sub(j, j) == " " then
					local k, p = dong:sub(i, j - 1), j + 1
					local v, e
					local r, g, b, e1 = dong:match("^%((%d+), ?(%d+), ?(%d+)%)()", p)
					if r then
						v, e = KC.mang({ tonumber(r), tonumber(g), tonumber(b) }), e1
					else
						local e2 = dong:match("^%-?%d+()", p)
						if e2 then
							if dong:sub(e2, e2) == "." and dong:sub(e2 + 1, e2 + 1):match("^%d$") then e2 = dong:match("^%d+()", e2 + 1) end
							v, e = tonumber(dong:sub(p, e2 - 1)), e2
						elseif dong:sub(p, p + #"bật" - 1) == "bật" then
							v, e = true, p + #"bật"
						end
					end
					if v ~= nil then
						local khoa = (nhom ~= "" and (nhom .. ".") or "") .. k
						if R[khoa] == nil then tt[#tt + 1] = khoa end
						R[khoa] = v
						tiep = e
					end
				end
			end
		end
		i = tiep
	end
	return R, tt
end

-- preset_A(doc) -> ({khoá: giá trị}, {khoá theo thứ tự}) hoặc nil nếu không đọc được prompt / dòng Preset A
function B4.preset_A(doc)
	local t = doc.goc(PROMPT)
	if t == nil then return nil, nil end
	for l in (t .. "\n"):gmatch("([^\n]*)\n") do
		if l:sub(1, #"- **Preset A") == "- **Preset A" then return B4.phan_tich_dong(l) end
	end
	return nil, nil
end

-- ===== tiện ích =====
local function tong(t) local s = 0; for _, x in ipairs(t) do s += x end; return s end
local function max_cua(t) local m = t[1]; for _, x in ipairs(t) do if x > m then m = x end end; return m end
local function min_cua(t) local m = t[1]; for _, x in ipairs(t) do if x < m then m = x end end; return m end
local function so_hay_nil(x) -- float(x) của Python cho số/chuỗi số/bool
	if type(x) == "boolean" then return x and 1 or 0 end
	return tonumber(x)
end
local function dem_anh(doc, mau)
	local n = 0
	for _, f in ipairs(doc.ls(mau)) do
		local l = f:lower()
		if l:match("%.png$") or l:match("%.jpg$") or l:match("%.jpeg$") then n += 1 end
	end
	return n
end
local function ds_L(g, k) -- các số L đo được của nhóm góc k
	local r = {}
	if la_dict(g) then
		for _, e in ipairs(KC.ds(g[k])) do
			if type(e) == "table" and tonumber(e.L) ~= nil then r[#r + 1] = tonumber(e.L) end
		end
	end
	return r
end
local function khoa_ke_ca_null(t) -- khoá dict theo thứ tự tệp, kể cả giá trị null
	local mt = getmetatable(t)
	local tt = mt and mt.thu_tu
	if not tt then return KC.khoa_theo_tep(t) end
	local kq = {}
	for _, k in ipairs(tt) do kq[#kq + 1] = k end
	return kq
end
local function js(v) -- json.dumps(v, sort_keys=True) (chỉ cần đơn ánh để so bằng nhau)
	local t = type(v)
	if v == nil then return "null" end
	if t == "boolean" then return v and "true" or "false" end
	if t == "number" then return KC.so_str(v) end
	if t == "string" then return KC.py_repr(v) end
	if la_list(v) then
		local ph = {}
		for i = 1, KC.dai_mang(v) do ph[i] = js(v[i]) end
		return "[" .. table.concat(ph, ", ") .. "]"
	end
	local ks = khoa_ke_ca_null(v)
	table.sort(ks)
	local ph = {}
	for i, k in ipairs(ks) do ph[i] = KC.py_repr(k) .. ": " .. js(v[k]) end
	return "{" .. table.concat(ph, ", ") .. "}"
end

-- nhay_cat: độ nhảy sáng 1–2 khung quanh mỗi chỗ cắt, từ độ sáng trung bình từng khung (do_nhay.json "mean")
local function nhay_cat(m, cats, fps)
	local out = {}
	local nm = #m
	for _, t in ipairs(cats) do
		local c = KC.tron(t * fps)
		local best = 0.0
		for i = math.max(1, c - 2), math.min(nm - 2, c + 3) - 1 do
			for w = 1, 2 do
				if i + w < nm then
					local lo, hi = m[i], m[i + w + 1] -- Python m[i-1], m[i+w]
					local sm = (w == 1) and m[i + 1] or (m[i + 1] + m[i + 2]) / 2
					local a, b = sm - lo, sm - hi
					local d = 0
					if a * b > 0 then d = math.min(math.abs(a), math.abs(b)) end
					if d > best then best = d end
				end
			end
		end
		out[KC.repr(KC.tron(t, 2))] = KC.tron(best, 1)
	end
	return out
end

local function chuoi_so(v, tu_prompt) -- f"{v}" cho số: preset (float) -> repr; số từ tệp -> dạng nguyên nếu nguyên
	if type(v) == "number" then return tu_prompt and KC.repr(v) or KC.so_str(v) end
	return KC.py_str(v)
end

function B4.cham(doc, opt)
	local M = KC.May.moi("b4", doc)
	local S = KC.shot_list(doc)
	local D = M:J("b4/do/do_anh_sang_A.json")
	if type(D) == "string" then D = KC.json_giai(D) end
	local cu = nil
	if not la_dict(D) then cu = M:J("b4/anh/tho/thuoc_tinh.json") end
	local A, tt = B4.preset_A(doc)

	-- thuộc tính so preset A
	if la_dict(D) then
		if A ~= nil then
			local sai = {}
			for _, k in ipairs(tt) do
				if k ~= "ClockTime" then -- điểm xuất phát; giữ độ cao mặt trời 22–28° là luật (dòng riêng)
					local v = A[k]
					local tu_prompt = true
					local g, kk
					local nhom, sau = k:match("^([^.]*)%.(.*)$")
					if nhom then
						g = truthy(D[nhom]) and D[nhom] or {}
						kk = sau
					else
						g, kk = D, k
					end
					local x = nil
					if la_dict(g) then x = g[kk] end
					local bo_qua = false
					if k == "ExposureCompensation" then
						v = D.exposure_do
						tu_prompt = false
						if v == nil then
							sai[#sai + 1] = "ExposureCompensation: chưa ghi mức đã dò (exposure_do)"
							bo_qua = true
						end
					end
					if not bo_qua then
						local msg = k .. ": " .. KC.py_str(x) .. " ≠ " .. (la_list(v) and KC.py_str(v) or chuoi_so(v, tu_prompt))
						if x == nil then
							sai[#sai + 1] = k .. ": thiếu"
						elseif la_list(v) then
							local sl = false
							if type(x) ~= "table" then
								sl = true
							else
								for i = 1, math.min(KC.dai_mang(v), KC.dai_mang(x)) do
									local a, b = so_hay_nil(v[i]), so_hay_nil(x[i])
									if a == nil or b == nil or math.abs(a - b) > 1 then sl = true; break end
								end
							end
							if sl then sai[#sai + 1] = msg end
						elseif type(v) == "boolean" then
							if x ~= v then sai[#sai + 1] = msg end
						else
							local xn, vn = so_hay_nil(x), so_hay_nil(v)
							if type(x) == "table" or xn == nil or vn == nil or math.abs(xn - vn) > 0.011 then sai[#sai + 1] = msg end
						end
					end
				end
			end
			M:muc("thuộc tính Lighting + hậu kỳ so preset A của prompt (Exposure so mức đã dò)", { so_khoa = #tt, sai = lst(sai) }, "sai = []", #sai == 0)
		else
			M:thieu("thuộc tính Lighting + hậu kỳ so preset A của prompt", "sai = []", 'dòng "- **Preset A" trong ' .. PROMPT, "người soạn prompt V3.2")
		end
		local cao = D.do_cao_mat_troi
		M:muc("độ cao mặt trời preset A (độ)", cao ~= nil and KC.tron(cao, 1) or nil, "22–28", cao ~= nil and cao >= 22 and cao <= 28)
		local st = D.LightingStyle
		if not truthy(st) then
			st = nil
			if D.Technology == "Future" then st = "Future (bản cũ)" end
		end
		M:muc("LightingStyle", st, "Realistic (bản cũ: Technology = Future)", st == "Realistic" or st == "Future (bản cũ)")
	elseif la_dict(cu) and la_dict(cu.kiem) then
		local sai = {}
		for _, k in ipairs(khoa_ke_ca_null(cu.kiem)) do
			if cu.kiem[k] ~= true then sai[#sai + 1] = k end
		end
		M:muc("thuộc tính Lighting + hậu kỳ (b4/anh/tho/thuoc_tinh.json, tập cũ: cờ đúng/sai, không có số để so preset A)", { sai = lst(sai) }, "sai = []", #sai == 0)
		M:thieu("độ cao mặt trời preset A (độ)", "22–28", "b4/do/do_anh_sang_A.json", LUAU)
		local ls = cu.kiem.LightingStyle
		M:muc("LightingStyle (cờ tập cũ)", ls == true and "đúng" or ls, "Realistic", ls == true)
	else
		for _, e in ipairs({ { "thuộc tính Lighting + hậu kỳ so preset A", "sai = []" }, { "độ cao mặt trời preset A (độ)", "22–28" }, { "LightingStyle", "Realistic" } }) do
			M:thieu(e[1], e[2], "b4/do/do_anh_sang_A.json", LUAU)
		end
	end

	-- độ sáng 4 góc
	local G = M:J("b4/do/do_anh_goc.json")
	local la, lb = ds_L(G, "A"), ds_L(G, "B")
	if not la_dict(G) and (dem_anh(doc, "b4/anh/goc_A_*") > 0 or dem_anh(doc, "b4/anh/goc_B_*") > 0) then
		M:thieu("độ sáng 4 góc preset A", "95–125", "b4/do/do_anh_goc.json", DO_ANH)
		M:thieu("preset B thấp hơn A", "5–15", "b4/do/do_anh_goc.json", DO_ANH)
	elseif #la >= 4 then
		local tb = tong(la) / #la
		local tung = {}
		for i, x in ipairs(la) do tung[i] = KC.tron(x, 1) end
		M:muc("độ sáng 4 góc preset A (PIL kênh L, trung bình)", { tb = KC.tron(tb, 1), tung_goc = KC.mang(tung) }, "95–125 (4 góc)", #la == 4 and tb >= 95 and tb <= 125)
		if #lb > 0 then
			local hieu = tb - tong(lb) / #lb
			M:muc("preset B thấp hơn A", KC.tron(hieu, 1), "5–15", hieu >= 5 and hieu <= 15)
		else
			M:thieu("preset B thấp hơn A", "5–15", "b4/anh/goc_B_*.png", 'chụp CN (noi_chung.luau, cho = 5) sau Ap("B")')
		end
	else
		M:thieu("độ sáng 4 góc preset A", "95–125", "b4/anh/goc_A_*.png (có " .. #la .. "/4)", CHUP_A)
		M:thieu("preset B thấp hơn A", "5–15", "b4/anh/goc_B_*.png", "chụp CN sau " .. 'Ap("B")')
	end

	-- ảnh theo shot (B4.902 đo da, biên người)
	local hop = M:J("b4/anh/tho/hop.json")
	local DS = M:J("b4/do/do_anh_shot.json")
	if #S > 0 and la_dict(hop) then
		if not la_dict(DS) then
			M:thieu("ảnh theo shot: da mặt, cháy, đen, liền kề", "[0.40, 0.85]; < 0.02; < 0.05; <= 0.15", "b4/do/do_anh_shot.json", DO_ANH)
		else
			local V, vk = {}, {}
			for _, s in ipairs(S) do
				for _, ab in ipairs({ "A", "B" }) do
					local key = "s" .. s.id .. ab
					if V[key] == nil and type(DS[key]) == "table" then V[key] = DS[key]; vk[#vk + 1] = key end
				end
			end
			if #vk > 0 then
				local lien, dm, dk = {}, {}, {}
				for i = 1, #S - 1 do
					local ka, kb = "s" .. S[i].id .. "B", "s" .. S[i + 1].id .. "A"
					if V[ka] ~= nil and V[kb] ~= nil then lien[#lien + 1] = math.abs(V[ka].sang - V[kb].sang) end
				end
				for _, key in ipairs(vk) do
					if V[key].da ~= nil then dm[#dm + 1] = V[key].da; dk[#dk + 1] = key end
				end
				local ngoai, tat_ca = {}, #dm > 0
				for i, v in ipairs(dm) do
					if not (v >= 0.40 and v <= 0.85) then ngoai[#ngoai + 1] = dk[i]; tat_ca = false end
				end
				M:muc("da mặt người nói (" .. #vk .. " ảnh, đo được " .. #dm .. ")", {
					min = #dm > 0 and KC.tron(min_cua(dm), 3) or KC.NULL, max = #dm > 0 and KC.tron(max_cua(dm), 3) or KC.NULL, ngoai = lst(ngoai),
				}, "[0.40, 0.85]", tat_ca)
				local chay, den = {}, {}
				for i, key in ipairs(vk) do chay[i] = V[key].chay; den[i] = V[key].den end
				local ok_chay, ok_den = true, true
				for i = 1, #vk do
					if not (chay[i] < 0.02) then ok_chay = false end
					if not (den[i] < 0.05) then ok_den = false end
				end
				M:muc("cháy (kênh >= 250) tỉ lệ khung", KC.tron(max_cua(chay), 4), "< 0.02", ok_chay)
				M:muc("đen (L < 8) tỉ lệ khung", KC.tron(max_cua(den), 4), "< 0.05", ok_den)
				if #lien > 0 then
					M:muc("độ sáng cặp shot liền kề (cuối shot trước ↔ đầu shot sau)", KC.tron(max_cua(lien), 3), "<= 0.15", max_cua(lien) <= 0.15)
				end
			end
		end
	end

	-- <= 20% shot chỉnh riêng (L9)
	local dc = M:J("b4/dieu_chinh.json")
	if la_dict(dc) and #S > 0 then
		local ks = khoa_ke_ca_null(dc)
		local dk, thu_tu, nk = {}, {}, {}
		for _, k in ipairs(ks) do
			local v = dc[k]
			local items = {}
			if la_list(v) then
				for i = 1, KC.dai_mang(v) do if type(v[i]) ~= "string" then items[#items + 1] = js(v[i]) end end
			elseif type(v) ~= "string" then
				items[1] = js(v)
			end
			local key = "[" .. table.concat(items, ", ") .. "]"
			nk[k] = key
			if dk[key] == nil then dk[key] = 0; thu_tu[#thu_tu + 1] = key end
			dk[key] += 1
		end
		local mau, nhieu = nil, 0
		for _, key in ipairs(thu_tu) do if dk[key] > nhieu then mau, nhieu = key, dk[key] end end
		local rieng = 0
		for _, k in ipairs(ks) do if nk[k] ~= mau then rieng += 1 end end
		M:muc("L9: shot chỉnh sáng riêng (khác bộ mẫu chung) / số shot", { rieng = rieng, shot = #S, ty_le = KC.tron(rieng / #S, 3) }, "<= 20%", rieng / #S <= 0.2)
	elseif #S > 0 then
		M:muc("L9: shot chỉnh sáng riêng", "không có b4/dieu_chinh.json (0 shot chỉnh riêng)", "<= 20%", true)
	end

	-- nháy ở chỗ cắt trên nháp
	local TEN_NHAY = "B4.902 nháy sáng ở chỗ cắt trên video nháp"
	if doc.co("km/video_nhap.mp4") and #S > 0 then
		local DN = M:J("km/do_nhay.json")
		if not la_dict(DN) then
			M:thieu(TEN_NHAY, "<= 20", "km/do_nhay.json", DO_NHAY)
		else
			local m = KC.ds(DN.mean)
			local nh, mx = nil, nil
			if #m > 0 then
				local cats = {}
				for i = 2, #S do cats[#cats + 1] = S[i].t0 end
				nh = nhay_cat(m, cats, tonumber(DN.fps) or 30)
				mx = 0
				for _, v in pairs(nh) do if v > mx then mx = v end end
			end
			local do_ = nil
			if nh ~= nil then
				local tren = KC.bang({})
				for k, v in pairs(nh) do if v > 20 then tren[k] = v end end
				do_ = { max = mx, tren_20 = tren }
			end
			M:muc(TEN_NHAY .. " (đỉnh 1–2 khung, 0–255)", do_, "<= 20 (ngưỡng tạm)", nh ~= nil and mx <= 20)
		end
	else
		M:thieu(TEN_NHAY, "<= 20", "km/video_nhap.mp4", "quay nháp KM")
	end

	local ket = M:ket_qua("KIEM_B4.luau")
	local ma = 0
	for _, m in ipairs(M.M) do if not m.dat then ma = 1 end end
	return ket, ma
end

return B4
