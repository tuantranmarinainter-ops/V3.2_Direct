--!nonstrict
-- KIEM_B3: máy kiểm Bước 3 (thế giới), chép luật từ tools/v32/kiem/kiem_b3.py -> <tập>/b3/kiem_b3.json (khuôn cổng).
-- Số đo Studio: b3/do/do_b3.json (tools/v32/kiem/do_b3.luau; tập cũ: b3/do_sau.json cùng khuôn khoá),
--   b3/do/do_chong_truoc.json + b3/do/do_chong.json (do_chong.luau kieu="chong").
-- Dữ liệu tập: b2/khoi_xam.json (khối xám phải giữ chỗ), km/video_nhap.mp4 (B3 làm sau KM), độ dài phim (bản THỬ/ĐẦY ĐỦ).
-- Ngưỡng: bảng tự chấm Bước 3 của prompt V3.2 + B3.901, B3.902. Dòng Phong cách, Ảnh trong khung: người soát (không có máy).
-- Chạy trong lune và Studio: chỉ qua `doc`, không @lune/*, game, Instance.
local KC = require("./KIEM_CHUNG")
local B2 = require("./KIEM_B2")
local B3 = {}

local LUAU = "tools/v32/kiem/do_b3.luau"
local truthy = KC.truthy
local la_dict, dem, lst = KC.la_dict, KC.dem, KC.lst

local function so_ps(x) return tonumber(x) end

function B3.cham(doc, opt)
	local M = KC.May.moi("b3", doc)
	local rel = doc.co("b3/do/do_b3.json") and "b3/do/do_b3.json" or "b3/do_sau.json"
	local D = M:J(rel)
	local thu = KC.ban_thu(doc)
	if not la_dict(D) then
		D = {}
		M:thieu("số đo thế giới B3", "có", "b3/do/do_b3.json", LUAU)
	end
	local b3 = truthy(D.b3) and D.b3 or {}

	-- khối xám giữ chỗ so với B2
	local kxraw = M:J("b2/khoi_xam.json", {})
	local kx = B2.khoi_tu(truthy(kxraw) and kxraw or {})
	local do_k = D.khoi
	if #kx > 0 and la_dict(do_k) and truthy(do_k) then
		local lech, tai, thieu = 0, nil, {}
		for _, k in ipairs(kx) do
			local v = k.ten ~= nil and do_k[k.ten] or nil
			if v == nil then
				if KC.thuong(KC.py_str(k.loai)) == "cung" then thieu[#thieu + 1] = k.ten end
			else
				local d
				for i = 1, math.min(#k.hop, KC.dai_mang(v)) do
					local x = math.abs(k.hop[i] - v[i])
					if d == nil or x > d then d = x end
				end
				if d ~= nil and d > lech then lech, tai = d, k.ten end
			end
		end
		M:muc("khối xám giữ chỗ so với B2 (lệch hộp bao lớn nhất, stud; khối cứng thiếu)", { max = KC.tron(lech, 3), tai = KC.nz(tai), thieu = lst(thieu, 8) },
			"<= 0.15 và thiếu []", lech <= 0.15 and #thieu == 0)
	else
		M:thieu("khối xám giữ chỗ so với B2", "<= 0.15", rel .. ' khoá "khoi" (+ b2/khoi_xam.json)', LUAU .. " (cfg.khoi_ten)")
	end

	local nl, nm = b3.loai, b3.mon
	local ng = thu and { 20, 100 } or { 30, 150 }
	M:muc("số loại / số món trong bán kính 150 (" .. (thu and "THỬ" or "ĐẦY ĐỦ") .. ")", nl ~= nil and { loai = nl, mon = KC.nz(nm) } or nil,
		">= " .. ng[1] .. " loại, >= " .. ng[2] .. " món", nl ~= nil and nm ~= nil and nl >= ng[1] and nm >= ng[2])
	local tp, xp = D.tong_part, D.xam_part
	local do_xam = nil -- (chú ý: `cond and nil or X` luôn ra X trong Luau, nên dùng if)
	if truthy(tp) and xp ~= nil then do_xam = { xam = xp, tong = tp, ty_le = KC.tron(xp / tp, 4) } end
	M:muc("part xám trơn / part nhìn thấy", do_xam, "<= 5%", do_xam ~= nil and xp / tp <= 0.05)
	local vl, tex = D.vat_lieu, D.texture
	local do_vl = nil
	if vl ~= nil and tex ~= nil then do_vl = { vat_lieu = dem(vl), be_mat = tex } end
	M:muc("vật liệu: số loại Material; Decal + Texture + SurfaceAppearance", do_vl, ">= 8 vật liệu, >= 150", do_vl ~= nil and dem(vl) >= 8 and tex >= 150)
	if D.duong_phu == nil then
		M:thieu("Cobblestone hoặc Pavement phủ mặt đường", ">= 80%", rel .. ' khoá "duong_phu"', LUAU .. " (cfg.duong)")
	else
		M:muc("Cobblestone hoặc Pavement phủ mặt đường", KC.tron(D.duong_phu, 3), ">= 0.80", D.duong_phu >= 0.8)
	end
	local T = D.terrain
	if la_dict(T) then
		local doi = truthy(T.doi) and T.doi or {}
		local n30 = 0
		for _, v in pairs(doi) do if v >= 30 then n30 += 1 end end
		local nvl = dem(truthy(T.vat_lieu) and T.vat_lieu or {})
		M:muc("terrain: số vật liệu; số hướng có đồi >= 30 stud", { vat_lieu = nvl, huong_doi_30 = n30 }, ">= 3 vật liệu, >= 3 hướng", nvl >= 3 and n30 >= 3)
	else
		M:thieu("terrain", ">= 3 vật liệu, đồi >= 30 stud ở >= 3 hướng", rel .. ' khoá "terrain"', LUAU)
	end
	local ct = D.chan_troi
	local ct_ok = la_dict(ct)
	local ct_tong = ct_ok and (ct.tong == nil and 0 or ct.tong) or 0
	M:muc("chân trời: 5 máy x 36 hướng, tia 400 stud chạm", ct_ok and ct or nil, ">= 80% chạm, đủ 180 tia", ct_ok and ct_tong >= 180 and ct.cham / ct.tong >= 0.8)
	local nha = b3.nha
	if la_dict(nha) and truthy(nha) then
		local mai = D.nha_mai
		local it, phang = {}, {}
		for _, k in ipairs(KC.khoa_theo_tep(nha)) do if nha[k] < 40 then it[#it + 1] = k end end
		local m = (mai ~= nil and truthy(mai)) and mai or {}
		if type(m) == "table" then
			for _, k in ipairs(KC.khoa_theo_tep(m)) do if not truthy(m[k]) then phang[#phang + 1] = k end end
		end
		M:muc("nhà cốt truyện >= 40 part; mái không phải 1 part phẳng",
			{ nha = nha, it_part = lst(it), mai_phang = mai ~= nil and lst(phang) or "chưa đo (nha_mai)" },
			"mỗi nhà >= 40 part, 0 mái phẳng", #it == 0 and mai ~= nil and #phang == 0)
	else
		M:thieu("nhà cốt truyện >= 40 part", ">= 40", rel .. ' khoá "b3.nha"', LUAU .. " (cfg.nha)")
	end
	local ch = D.chu
	M:muc("chữ: TextLabel có dấu mà font thiếu tiếng Việt", la_dict(ch) and ch or nil, "0 lỗi", la_dict(ch) and not truthy(ch.loi))
	local o = D.o_trong
	local o_ok = la_dict(o)
	M:muc("ô trống: ô 20x20 bán kính 120 có < 3 món", o_ok and o or nil, "<= 25% số ô", o_ok and (o.ty_le == nil and 1 or o.ty_le) <= 0.25,
		(not o_ok) and ("thiếu " .. rel .. ' khoá "o_trong" (xuất bằng ' .. LUAU .. ")") or nil)

	-- B3.901 sau KM (sơ đồ gọn: thế giới dựng ở K3, trước K4 nên không áp; đo chồng/thông thủy ngay tại K3)
	local km, f3 = doc.stat("km/video_nhap.mp4"), doc.stat(rel)
	if KC.so_do_gon(doc) then
		M:muc("B3.901 B3 làm sau KM: sơ đồ gọn dựng thế giới ở K3 trước K4, không áp", "không áp (so_do gon)", "không áp", true)
	else
		local do_sau = nil
		if km.co and f3.co then do_sau = KC.tron(f3.mtime - km.mtime) end
		M:muc("B3.901 B3 làm sau KM (số đo B3 mới hơn km/video_nhap.mp4)", do_sau, "> 0 s", km.co and f3.co and f3.mtime > km.mtime)
	end
	-- B3.902 chồng: đo trước khi lắp và đo lại cả map
	local tr = KC.chong(doc, "b3", "do_chong_truoc.json")
	local do_, loi = KC.chong(doc, "b3")
	local moi = do_ ~= nil and f3.co and doc.stat("b3/do/do_chong.json").mtime >= f3.mtime - 1
	local gop
	if do_ ~= nil then
		gop = {}
		for k, v in pairs(do_) do gop[k] = v end
		gop.co_do_truoc = tr ~= nil
		gop.moi = moi and true or false
	end
	M:muc("B3.902 mảng chồng cả map sau khi lắp (NẶNG); có đo trước khi lắp; đo sau lần đo thế giới", gop, "0 cặp, 0 trùng, có đo trước, đo lại sau cùng",
		do_ ~= nil and #loi == 0 and tr ~= nil and moi, do_ == nil and loi[1] or nil)

	local ket = M:ket_qua("KIEM_B3.luau")
	local ma = 0
	for _, m in ipairs(M.M) do if not m.dat then ma = 1 end end
	return ket, ma
end

return B3
