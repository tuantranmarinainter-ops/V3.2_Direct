--!nonstrict
-- KIEM_B8: máy kiểm Bước 8 (kiểm chứng, Play), chép luật từ tools/v32/kiem/kiem_b8.py -> <tập>/b8/kiem_b8.json (khuôn cổng).
-- Số đo (đường mới trước, đường tập cũ sau):
--   console Play: b8/console.txt | b7/console.txt (dòng SHOT <id>, CUE, DONE)     mẫu client: b8/do/do_chay.json | b7/do_chay.json
--   tất định L6: b7/tat_dinh.json (tools/v32/kiem/tua_nguoc.py, 20 mốc)            quét Play: b8/do/do_play.json | b8/do_play.json
--   mảng chồng + xuyên vật cả phim (B8.901): b8/do/do_chong.json, b8/do/do_xuyen.json (tools/v32/kiem/do_chong.luau)
--   khung Play thử bằng máy quay thật (B8.902): b8/anh/play/*.jpg|png
--   góc nghiêng máy: b6/do_km*.json ('nghieng') hoặc mẫu do_chay ('nghieng')
-- Dữ liệu tập: b6/shotlist.json (shot, giờ), b6/dope_sheet.json (dao_cu), track VFX (b1/dope_sheet_vfx.json | b6/dope_sheet_vfx.json | b1/vfx.json),
--   câu (bang_duyet_thoai / phan_canh), logs/cong.json (cổng các bước trước), b8/script.txt, shots.json, captions.txt.
-- Ngưỡng: prompt V3.2 Bước 8 (SHOT đủ, 0 lỗi, bảng Rô: shot/phút 27,6–47,1, shot tb 1,27–2,18 s, luật nói xong trước giây 5, twist 62–72%,
--   số shot 60–133, không shot nghiêng), UPDATE_BETA1 B1.905 (độ dài đầy đủ 120–170 s), B8.901, B8.902, L6. Âm thanh tạm bỏ (LUẬT 29/11 ý 2).
-- Chạy trong lune và Studio: chỉ qua `doc`, không @lune/*, game, Instance. Giờ địa phương chỉ qua doc.gio_dia_phuong (= time.mktime).
local KC = require("./KIEM_CHUNG")
local B8 = {}

-- Thứ tự bước của sơ đồ cũ: CHÉP từ tools/kiem_kich_ban/cong.py (hằng TT, dòng 16). Sơ đồ gọn đọc từ tools/v32/khoi_gon.json.
-- tools/tests/test_kiem_luau.py::test_b8_tt_khop_cong so hai nơi này với cong.TT.
local TT = { "B0", "B1", "B2", "B5", "B6", "KM", "B3", "B7", "B4", "B8", "B9" }
local KHOI_GON = "tools/v32/khoi_gon.json"

local truthy, la_dict, la_list, ds, dem = KC.truthy, KC.la_dict, KC.la_list, KC.ds, KC.dem
local nz, py_str = KC.nz, KC.py_str

local function co_khoa(t, k) -- khoá có trong từ điển (kể cả giá trị null): `k in d`
	if type(t) ~= "table" then return false end
	if t[k] ~= nil then return true end
	local m = getmetatable(t)
	return (m and m.thu_tu and m.thu_tu[k]) and true or false
end
local function lon(v) -- len(v or [])
	if not truthy(v) then return 0 end
	if type(v) == "string" then return KC.dai(v) end
	return dem(v)
end
local function bang_ds(a, b) -- hai danh sách chuỗi bằng nhau
	if #a ~= #b then return false end
	for i = 1, #a do if a[i] ~= b[i] then return false end end
	return true
end
local function dau(doc, ...) -- tệp đầu tiên có mặt trong các đường
	for _, f in ipairs({ ... }) do if doc.co(f) then return f end end
	return nil
end
local function so(x) return tonumber(x) end

-- ===== quét console: chép tay các regex Python (re.M, \S, (?i) Unicode) =====
-- \s Unicode của Python (str.isspace)
local function la_trang(cp)
	return (cp >= 9 and cp <= 13) or (cp >= 28 and cp <= 32) or cp == 0x85 or cp == 0xA0 or cp == 0x1680 or (cp >= 0x2000 and cp <= 0x200A)
		or cp == 0x2028 or cp == 0x2029 or cp == 0x202F or cp == 0x205F or cp == 0x3000
end
local MAU_LOI = { { "e", "r", "r", "o", "r" }, { "e", "x", "c", "e", "p", "t", "i", "o", "n" }, { "l", "ỗ", "i" } }

-- (?im)^.*(error|exception|lỗi).*$ trên MỘT dòng: nhóm 1 = lần xuất hiện ngoài cùng bên phải (.* tham lam); nil nếu không có
local function loi_trong_dong(dong)
	local goc, thap = {}, {}
	for _, cp in utf8.codes(dong) do
		local ch = utf8.char(cp)
		goc[#goc + 1] = ch
		thap[#thap + 1] = KC.thuong(ch)
	end
	for i = #thap, 1, -1 do
		for _, mau in ipairs(MAU_LOI) do
			if i + #mau - 1 <= #thap then
				local khop = true
				for j = 1, #mau do if thap[i + j - 1] ~= mau[j] then khop = false; break end end
				if khop then return table.concat(goc, "", i, i + #mau - 1) end
			end
		end
	end
	return nil
end

-- (chuỗi console đã đổi \r\n -> \n) -> { shot = {id}, cue = n, loi = {nhóm 1}, done = bool }
function B8.quet_console(C)
	local shot, cue, loi = {}, 0, {}
	local vi, n = 1, #C
	while vi <= n + 1 do
		local e = C:find("\n", vi, true)
		local dong = C:sub(vi, (e or n + 1) - 1)
		if dong:sub(1, 5) == "SHOT " then -- ^SHOT (\S+)
			local id = {}
			for _, cp in utf8.codes(dong:sub(6)) do
				if la_trang(cp) then break end
				id[#id + 1] = utf8.char(cp)
			end
			if #id > 0 then shot[#shot + 1] = table.concat(id) end
		end
		if dong:sub(1, 4) == "CUE " then cue += 1 end
		local g = loi_trong_dong(dong)
		if g then loi[#loi + 1] = g end
		if not e then break end
		vi = e + 1
	end
	return { shot = KC.mang(shot), cue = cue, loi = KC.mang(loi), done = C:find("DONE", 1, true) ~= nil }
end

-- re.search(r"twist", s, re.I)
function B8.co_twist(s) return KC.thuong(s):find("twist", 1, true) ~= nil end

-- ===== máy =====
function B8.cham(doc, opt)
	local M = KC.May.moi("b8", doc)
	local S = KC.shot_list(doc)
	local ids = {}
	for i, s in ipairs(S) do ids[i] = s.id end
	local dur = #S > 0 and S[#S].t1 or nil
	local thu = KC.ban_thu(doc)
	if #S == 0 then M:thieu("shot list", "có", "b6/shotlist.json", "B6") end

	-- cổng các bước trước
	local T = {}
	if KC.so_do_gon(doc) then
		local g = KC.json_giai(doc.goc(KHOI_GON) or error("không đọc được " .. KHOI_GON))
		for _, k in ipairs(ds(g.khoi)) do T[#T + 1] = k.ma end
	else
		for i, t in ipairs(TT) do T[i] = t end
	end
	local co_k5 = table.find(T, "K5") ~= nil
	local truoc = {}
	for _, t in ipairs(T) do
		if t == (co_k5 and "K5" or "B8") then break end
		truoc[#truoc + 1] = t
	end
	local G = M:J("logs/cong.json", {})
	if not truthy(G) then G = {} end
	local chua = {}
	for _, t in ipairs(truoc) do
		local e = la_dict(G) and G[t] or nil
		if not (la_dict(e) and truthy(e.xanh)) then chua[#chua + 1] = t end
	end
	M:muc("cổng kiểm sớm: " .. table.concat(truoc, " ") .. " xanh", KC.mang(chua), "[]", #chua == 0)
	local l4 = (co_k5 and la_dict(G) and la_dict(G.K4)) and G.K4.luc or nil -- sơ đồ gọn: Play phải chạy sau lần chốt K4
	if truthy(l4) then
		local y, mo, d, h, mi, s = tostring(l4):match("^(%d+)-(%d+)-(%d+) (%d+):(%d+):(%d+)$")
		if not y then error("logs/cong.json K4.luc không đúng %Y-%m-%d %H:%M:%S: " .. tostring(l4)) end
		local t4 = doc.gio_dia_phuong(tonumber(y), tonumber(mo), tonumber(d), tonumber(h), tonumber(mi), tonumber(s))
		local cu_play = {}
		for _, f in ipairs({ "b8/console.txt", "b7/console.txt", "b8/do/do_play.json", "b8/do_play.json" }) do
			local st = doc.stat(f)
			if st.co and st.mtime < t4 then cu_play[#cu_play + 1] = f end
		end
		M:muc("bằng chứng Play mới hơn lần chốt K4 (chạy lại Play sau khi sửa)", KC.mang(cu_play), "[]", #cu_play == 0)
	end

	-- console Play
	local fc = dau(doc, "b8/console.txt", "b7/console.txt")
	local C = fc and (doc.chu(fc) or "") or nil
	if C == nil then
		M:thieu("Play thật: SHOT in đủ, đúng thứ tự", #ids .. "/" .. #ids, "b8/console.txt", "Play + đọc console (get_console_output)")
	else
		local Q = B8.quet_console(C)
		M:muc("Play thật (" .. fc .. "): SHOT in đủ, đúng thứ tự", #Q.shot .. "/" .. #ids, "đủ " .. #ids .. "/" .. #ids .. ", đúng thứ tự", #S > 0 and bang_ds(Q.shot, ids))
		local D = M:J("b6/dope_sheet.json", {})
		local can = 0
		for _, s in ipairs(ds(D)) do
			if la_dict(s) then can += lon(s.dao_cu) end
		end
		M:muc("Play thật: CUE đạo cụ in console = cue trong dope sheet", Q.cue .. "/" .. can, "đủ", Q.cue == can)
		M:muc("Play thật: DONE và 0 dòng lỗi", py_str(Q.done) .. "; " .. #Q.loi, "có; 0", Q.done and #Q.loi == 0)
	end

	-- mẫu client
	local fk = dau(doc, "b8/do/do_chay.json", "b7/do_chay.json")
	local K
	if fk then
		local d = M:J(fk)
		if la_dict(d) then K = d.mau end
	end
	if truthy(K) and #S > 0 then
		local t = {}
		for i, x in ipairs(ds(K)) do t[i] = so(x.t) end
		local gap = 9 -- max(..., default=9)
		for i = 1, #t - 1 do
			local g = t[i + 1] - t[i]
			if i == 1 or g > gap then gap = g end
		end
		M:muc("Play phủ 0→" .. KC.g(dur) .. " s (mẫu client, " .. fk .. ")",
			#t .. " mẫu; " .. py_str(t[1]) .. ".." .. py_str(t[#t]) .. "; khoảng lớn nhất " .. KC.f(gap, 3),
			">= " .. math.floor(dur * 10) .. " mẫu, khoảng <= 0,1 s, phủ 0,1.." .. KC.g(dur - 0.1),
			#t >= math.floor(dur * 10) and t[1] <= 0.1 and t[#t] >= dur - 0.1 and gap <= 0.1)
		local tre, thu_tu = {}, {}
		for _, s in ipairs(S) do
			local f
			for _, x in ipairs(ds(K)) do
				if py_str(x.shot) == s.id then f = so(x.t); break end
			end
			tre[#tre + 1] = f and (f - s.t0) or 9
		end
		for _, x in ipairs(ds(K)) do
			local k = py_str(x.shot)
			if #thu_tu == 0 or thu_tu[#thu_tu] ~= k then thu_tu[#thu_tu + 1] = k end
		end
		local mx, mn = tre[1], tre[1]
		for _, v in ipairs(tre) do if v > mx then mx = v end; if v < mn then mn = v end end
		local dung = bang_ds(thu_tu, ids)
		M:muc("chuyển shot trong Play: " .. #S .. " mốc, lệch lớn nhất (s), thứ tự", KC.f(mx, 3) .. "; thứ tự đúng=" .. py_str(dung),
			"<= 0,1 s và đúng thứ tự", mx <= 0.1 and mn > -0.001 and dung)
	else
		M:thieu("Play phủ cả phim + chuyển shot", "mẫu <= 0,1 s", "b8/do/do_chay.json", "script đo client trong Play (mẫu {t, shot, ...})")
	end

	-- L6 tất định
	local TD = M:J("b7/tat_dinh.json")
	if la_dict(TD) then
		local n = TD.so_moc
		if not co_khoa(TD, "so_moc") then n = lon(TD.moc) end
		local lech = TD.max_lech
		if not truthy(lech) then lech = 0 end
		M:muc("L6 tất định: tua xuôi = tua ngược, Play lần hai khớp, 20 mốc", { so_moc = nz(n), giong = nz(TD.giong), max_lech = nz(TD.max_lech), lan2 = nz(TD.lan2) },
			">= 20 mốc, giống, lệch 0", so(n) ~= nil and n >= 20 and TD.giong == true and so(lech) ~= nil and lech <= 0.0015)
	else
		M:thieu("L6 tất định 20 mốc", "giống", "b7/tat_dinh.json", "tools/v32/kiem/tua_nguoc.luau (Play x2) + tua_nguoc.py")
	end

	-- B8.901 chồng + xuyên cả phim
	local do_, loi = KC.chong(doc, "b8")
	M:muc("B8.901 mảng chồng cả phim (NẶNG)", do_, "0 cặp, 0 trùng", truthy(do_) and #loi == 0, (do_ == nil) and loi[1] or nil)
	local fp = dau(doc, "b8/do/do_play.json", "b8/do_play.json") or "b8/do/do_play.json"
	local R = M:J(fp)
	if not (la_dict(R) and next(R) ~= nil) then R = {} end
	do_, loi = KC.xuyen(doc, "b8")
	if do_ == nil and la_dict(R.xuyen_sau) then
		local ks = KC.khoa_theo_tep(R.xuyen_sau)
		do_ = { cap = #ks, nguon = "b8/do_play.json xuyen_sau (tập cũ)", ds = KC.lst(ks, 5) }
		loi = {}
		for i, k in ipairs(ks) do loi[i] = "xuyên " .. k end
	end
	M:muc("B8.901 xuyên vật cả phim: bộ phận diễn viên sâu > 0,25 stud (NẶNG)", do_, "0 cặp", truthy(do_) and #loi == 0, (do_ == nil) and loi[1] or nil)

	if next(R) ~= nil then
		if co_khoa(R, "chim") then
			M:muc("không rơi/chìm sàn: bộ phận diễn viên và hạt VFX tâm Y < -0,05", { bo_phan = dem(R.chim), vfx_min = nz(R.vfxmin) }, "0; vfx >= -0,05",
				not truthy(R.chim) and (R.vfxmin == nil or R.vfxmin >= -0.05))
		end
		if co_khoa(R, "thong") then
			local th, dk, tat = R.thong, KC.bang({}), true
			if la_dict(th) then
				for _, k in ipairs(KC.khoa_theo_tep(th)) do
					local v = th[k]
					if la_list(v) then v = v[1] end
					dk[k] = nz(v)
					if not (so(v) ~= nil and v >= 0.6) then tat = false end
				end
			end
			M:muc("thông thủy trên đỉnh đầu mọi vai (stud)", next(dk) ~= nil and dk or "không có vật phía trên", ">= 0,6", tat)
		end
		if co_khoa(R, "mai") then
			M:muc("đầu/tay/thân không xuyên mái", nz(R.mai), "{} (0 lần)", not truthy(R.mai))
		end
		local som = KC.bang({})
		for _, k in ipairs(KC.khoa_theo_tep(R)) do
			if k:sub(-4) == "_som" then som[k] = nz(R[k]) end
		end
		if la_dict(R.lo_som) then
			for _, k in ipairs(KC.khoa_theo_tep(R.lo_som)) do som[k] = nz(R.lo_som[k]) end
		end
		if next(som) ~= nil then
			local het = true
			for _, v in pairs(som) do if truthy(v) then het = false end end
			M:muc("lộ sớm vật bất ngờ (part hiện trước mốc)", som, "mọi vật 0", het)
		end
		-- tập cũ: b1/dope_sheet_vfx.json [{track}]; tập mới: b6/dope_sheet_vfx.json [{shot, vfx:[{id}]}], nguồn b1/vfx.json {track:[{id}]}
		local fv = dau(doc, "b1/dope_sheet_vfx.json", "b6/dope_sheet_vfx.json", "b1/vfx.json")
		local vfx = fv and M:J(fv) or nil
		if la_dict(vfx) then vfx = vfx.track end
		if la_list(vfx) and co_khoa(R, "track") then
			local gom = {}
			for _, x in ipairs(ds(vfx)) do
				if la_dict(x) then
					local ben = truthy(x.vfx) and ds(x.vfx) or { x }
					for _, y in ipairs(ben) do if la_dict(y) then gom[#gom + 1] = y end end
				end
			end
			local thay, can = {}, {}
			for _, y in ipairs(gom) do
				local v = truthy(y.track) and y.track or y.id
				if truthy(v) and not thay[v] then thay[v] = true; can[#can + 1] = v end
			end
			can = KC.sap(can)
			local co = truthy(R.track) and R.track or {}
			local thieu, nco = {}, 0
			for _, tn in ipairs(can) do
				if truthy(co[tn]) then nco += 1 else thieu[#thieu + 1] = tn end
			end
			M:muc("VFX: mọi track của dope_sheet_vfx có hạt hiện lúc Play", { can = #can, co = nco, thieu = KC.mang(thieu) }, "thiếu []", #thieu == 0)
		end
		if la_dict(R.o_trong) then
			local o, do2 = R.o_trong, KC.bang({})
			for _, k in ipairs({ "so_o", "o_thieu_mon", "ty_le" }) do
				if co_khoa(o, k) then do2[k] = nz(o[k]) end
			end
			local tl = o.ty_le
			if not co_khoa(o, "ty_le") then tl = 1 end
			M:muc("ô trống trong vùng quay (ô 20x20 < 3 món)", do2, "<= 25% số ô", so(tl) ~= nil and tl <= 0.25)
		end
		if la_dict(R.long_duong) then
			local mon = R.long_duong.mon
			M:muc("lòng đường sạch: món không phải xe/người trong lòng đường", nz(mon), "0", mon == 0)
		end
	else
		M:thieu("quét Play (chìm, thông thủy, lộ sớm, VFX)", "có", "b8/do/do_play.json", "script quét Play của tập (đặt theo t, 0,05 s)")
	end

	-- B8.902 khung thử bằng máy quay thật, mới hơn dữ liệu
	local fr = {}
	for _, f in ipairs(doc.ls("b8/anh/play/*")) do
		local ext = f:match("([^/]*)$"):match("^.+(%.[^%.]*)$")
		ext = ext and ext:lower() or ""
		if ext == ".jpg" or ext == ".png" then fr[#fr + 1] = f end
	end
	local moi = 0
	local dl = {}
	for _, f in ipairs({ "b6/dope_sheet.json", "b6/layout.json", "b6/shotlist.json", "b6/dope_sheet_vfx.json", "b1/vfx.json" }) do
		if doc.co(f) then dl[#dl + 1] = f end
	end
	for _, b in ipairs({ "b5", "b6", "b7" }) do
		if doc.co(b) then
			for _, f in ipairs(doc.ls(b .. "/*Data*.luau")) do dl[#dl + 1] = f end
		end
	end
	for _, f in ipairs(dl) do
		local m = doc.stat(f).mtime
		if m > moi then moi = m end
	end
	local moi_hon = 0
	for _, f in ipairs(fr) do
		if doc.stat(f).mtime > moi then moi_hon += 1 end
	end
	M:muc("B8.902 khung chụp từ Play bằng máy quay thật, mới hơn dữ liệu dope/layout/*Data.luau", (#fr > 0) and { khung = #fr, moi_hon_du_lieu = moi_hon } or nil,
		">= 5 khung mới hơn", moi_hon >= 5)

	-- góc nghiêng máy
	local ng = {}
	for _, f in ipairs(doc.ls("b6/do_km*.json")) do
		local d = doc.json(f)
		if la_list(d) then
			for _, x in ipairs(ds(d)) do
				if la_dict(x) and type(x.nghieng) == "number" then ng[#ng + 1] = math.abs(x.nghieng) end
			end
		end
	end
	if truthy(K) then
		for _, x in ipairs(ds(K)) do
			if la_dict(x) and type(x.nghieng) == "number" then ng[#ng + 1] = math.abs(x.nghieng) end
		end
	end
	local nmax
	for _, v in ipairs(ng) do if nmax == nil or v > nmax then nmax = v end end
	M:muc("không có shot nghiêng: góc nghiêng máy lớn nhất (độ)", nmax and KC.tron(nmax, 3) or nil, "<= 1°", nmax ~= nil and nmax <= 1,
		(nmax == nil) and 'thiếu góc nghiêng (b6/do_km*.json hoặc mẫu do_chay "nghieng")' or nil)

	-- bảng Rô
	if #S > 0 then
		local n = #S
		if thu then
			M:muc("bảng Rô: tổng thời lượng (bản THỬ ~30 s)", dur, "27–33", dur >= 27 and dur <= 33)
		else
			M:muc("bảng Rô + B1.905: tổng thời lượng (s)", dur, "120–170 (trên 2:00, tối đa 2:50)", dur >= 120 and dur <= 170)
			M:muc("bảng Rô: số shot", n, "60–133", n >= 60 and n <= 133)
		end
		M:muc("bảng Rô: shot/phút", KC.tron(n / dur * 60, 1), "27,6–47,1", n / dur * 60 >= 27.6 and n / dur * 60 <= 47.1)
		M:muc("bảng Rô: shot trung bình (s)", KC.tron(dur / n, 2), "1,27–2,18", dur / n >= 1.27 and dur / n <= 2.18)
		local CL = KC.cau_list(doc)
		if #CL > 0 then
			local sx = KC.sap(CL, function(c) return so(c.t0) or 0 end)
			local t1 = so(sx[1].t1)
			M:muc("bảng Rô: luật nói xong trước giây 5 (câu 1 hết, s)", t1, "<= 5", t1 <= 5)
			if not thu then
				local tw
				for _, c in ipairs(CL) do
					local nh = c.nhip == nil and (co_khoa(c, "nhip") and "None" or "") or py_str(c.nhip)
					local lo = c.loai == nil and (co_khoa(c, "loai") and "None" or "") or py_str(c.loai)
					if B8.co_twist(nh .. lo) then tw = c; break end
				end
				local v = tw and KC.tron((so(tw.t0) or 0) / dur, 3) or nil
				M:muc('bảng Rô: twist ở 62–72% thời lượng (câu có nhịp "twist")', v, "0,62–0,72", v ~= nil and v >= 0.62 and v <= 0.72,
					(tw == nil) and "không có câu ghi nhịp twist ở b1/bang_duyet_thoai.json" or nil)
			end
		else
			M:thieu("bảng Rô: luật nói xong trước giây 5", "<= 5", "b1/bang_duyet_thoai.json hoặc b1/phan_canh.json (t0, t1)", "B1")
		end
	end

	-- 3 tệp giao hậu kỳ (sfx.json bỏ trong lúc tạm bỏ âm thanh)
	local tep, ten_tep = KC.bang({}), {}
	for _, k in ipairs({ "script.txt", "shots.json", "captions.txt" }) do
		local st = doc.stat("b8/" .. k)
		if st.co and st.co_byte ~= 0 then tep[k] = st.co_byte; ten_tep[#ten_tep + 1] = k end
	end
	local ss = la_dict(R.serverstorage) and R.serverstorage or nil
	local khop = false
	if ss ~= nil then
		khop = true
		for _, k in ipairs(ten_tep) do if ss[k] ~= tep[k] then khop = false end end
	end
	khop = khop or truthy(R.serverstorage_ok)
	M:muc("script.txt, shots.json, captions.txt: có trên đĩa (b8/) và khớp StringValue ServerStorage", { dia = tep, serverstorage = nz(ss) }, "3 tệp, cỡ khớp", #ten_tep == 3 and khop)

	local ket = M:ket_qua("KIEM_B8.luau")
	local ma = 0
	for _, m in ipairs(M.M) do if not m.dat then ma = 1 end end
	return ket, ma
end

return B8
