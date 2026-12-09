--!nonstrict
-- Test tối giản cho KIEM_CHUNG, doc_lune, CHAY. Chạy: lune run tools/v32/kiem_luau/thu/thu_kiem.luau
-- Thêm `--tap <thư mục>`: chạy bộ test đọc tập thật (tools/tests/test_kiem_luau.py dựng tập giả + ky_vong.json).
-- Dòng cuối: "đạt N · hỏng M"; mã thoát 1 khi hỏng.
local fs = require("@lune/fs")
local serde = require("@lune/serde")
local process = require("@lune/process")
local KC = require("../KIEM_CHUNG")
local DocLune = require("../doc_lune")
local CHAY = require("../CHAY")

local script = (debug.info(1, "s"):gsub("\\", "/"))
local goc = script:match("^(.*)/tools/v32/kiem_luau/thu/[^/]*$")
local dat, hong = 0, 0
local function thu(ten, fn)
	local ok, e = pcall(fn)
	if ok then dat += 1 else hong += 1; print("HỎNG " .. ten .. ": " .. tostring(e)) end
end
local function bang_nhau(a, b)
	if a == b then return true end
	if type(a) ~= "table" or type(b) ~= "table" then return false end
	for k, v in pairs(a) do if not bang_nhau(v, b[k]) then return false end end
	for k in pairs(b) do if a[k] == nil then return false end end
	return true
end
local function eq(a, b, nhan)
	if not bang_nhau(a, b) then error((nhan or "") .. " ra " .. KC.py_repr(a) .. " muốn " .. KC.py_repr(b), 2) end
end
local function doc_json(rel) return KC.json_giai(fs.readFile(goc .. "/" .. rel)) end -- giải đúng bit (serde của lune lệch 1 ulp)
local function gia(files) -- bộ đọc giả cho test thuần
	local d = { ten_tap = "gia" }
	d.json = function(rel) return files[rel] end
	d.co = function(rel) return files[rel] ~= nil end
	d.stat = function(rel) if files[rel] ~= nil then return { co = true, co_byte = 1, mtime = 0 } end return { co = false, co_byte = 0, mtime = 0 } end
	d.sinh_boi = function(t) return "../tools/v32/kiem_luau/" .. t end
	return d
end

local function chay_tap(tap)
	local doc = DocLune.moi(goc, tap)
	local kv = doc.json("kv/ky_vong.json")
	thu("doc.json bỏ BOM", function()
		local t = doc.json("tap.json")
		eq(t.so_do, "gon", "so_do"); eq(t.ban, "THỬ", "ban")
		eq(doc.json("khong_co.json"), nil, "thiếu"); eq(doc.json("hong.json"), nil, "hỏng")
	end)
	thu("doc.chu đổi \\r\\n, byte hỏng thành U+FFFD", function()
		eq(doc.chu("crlf.txt"), "dong1\ndong2\nDONE\n", "crlf")
		eq(doc.chu("rac.txt"), "a\u{FFFD}b\n", "rác")
		eq(doc.chu("khong_co.txt"), nil, "thiếu")
	end)
	thu("doc.co / doc.stat", function()
		eq(doc.co("b1/phan_canh.json"), true); eq(doc.co("b1"), true); eq(doc.co("b9"), false)
		local s = doc.stat("b1/phan_canh.json")
		eq(s.co, true); eq(s.co_byte, kv.co_byte, "co_byte")
		assert(math.abs(s.mtime - kv.mtime) <= 1, "mtime lệch " .. (s.mtime - kv.mtime))
		eq(doc.stat("b9/x.json"), { co = false, co_byte = 0, mtime = 0 }, "stat thiếu")
	end)
	thu("doc.ls sắp theo byte, glob * ?", function()
		eq(doc.ls("b1/*.json"), kv.ls_json, "b1/*.json")
		eq(doc.ls("b5/*Data*.luau"), kv.ls_data, "*Data*")
		eq(doc.ls("b1/p?an_canh.json"), { "b1/phan_canh.json" }, "?")
		eq(doc.ls("b8/anh/play/*"), {}, "thư mục thiếu")
		eq(doc.ls("*.json"), kv.ls_goc, "gốc tập")
	end)
	thu("doc.gio_dia_phuong = time.mktime", function()
		for _, c in ipairs(kv.mktime) do
			local p = c[1]
			eq(doc.gio_dia_phuong(p[1], p[2], p[3], p[4], p[5], p[6]), c[2], "mktime " .. KC.py_str(p))
		end
	end)
	thu("doc.goc danh sách trắng", function()
		eq(doc.goc("tools/v32/khoi_gon.json") ~= nil, true, "khoi_gon")
		eq(doc.goc("CLAUDE.md"), nil, "ngoài danh sách"); eq(doc.goc("../x"), nil, "..")
	end)
	thu("doc.sinh_boi", function()
		eq(doc.sinh_boi("KIEM_B2.luau"), kv.sinh_boi, "sinh_boi")
	end)
	thu("KC trên tập thật", function()
		local S, f = KC.shot_list(doc)
		eq(f, "b6/shotlist.json"); eq(#S, 2); eq(S[2].id, "S002"); eq(S[2].t1, 4.5)
		eq(KC.thoi_luong(doc), 4.5); eq(KC.ban_thu(doc), true); eq(KC.so_do_gon(doc), true)
	end)
end

local function chay_don_vi()
	local mau = doc_json("tools/v32/kiem_luau/thu/mau_chuoi.json")
	local doc = DocLune.moi(goc, goc)

	-- ---- mẫu chuỗi vàng (Python) ----
	thu("ascii_ten", function() for _, c in ipairs(mau.ascii_ten) do eq(KC.ascii_ten(c[1]), c[2], c[1]) end end)
	thu("round", function()
		for _, c in ipairs(mau.round) do eq(KC.tron(c[1][1], c[1][2]), c[2], "round " .. KC.py_str(c[1])) end
	end)
	thu("fmt_f", function() for _, c in ipairs(mau.fmt_f) do eq(KC.f(c[1][1], c[1][2]), c[2], "f " .. KC.py_str(c[1])) end end)
	thu("fmt_g", function() for _, c in ipairs(mau.fmt_g) do eq(KC.g(c[1]), c[2], "g " .. KC.py_str(c[1])) end end)
	thu("repr_float", function() for _, c in ipairs(mau.repr_float) do eq(KC.repr(c[1]), c[2], "repr " .. KC.py_str(c[1])) end end)
	thu("mktime", function()
		for _, c in ipairs(mau.mktime) do
			local y, mo, d, h, mi, s = c[1]:match("^(%d+)-(%d+)-(%d+) (%d+):(%d+):(%d+)$")
			eq(doc.gio_dia_phuong(tonumber(y), tonumber(mo), tonumber(d), tonumber(h), tonumber(mi), tonumber(s)), c[2], c[1])
		end
	end)
	thu("bo_dau", function() for _, c in ipairs(mau.bo_dau) do eq(KC.bo_dau(c[1]), c[2], c[1]) end end)
	thu("km_finditer (thuong + dai + tim_het)", function()
		for _, c in ipairs(mau.km_finditer) do
			local loi, chu = KC.thuong(c[1][1]), KC.thuong(c[1][2])
			local o = c[2]
			eq(loi, o.loi_lower, "lower"); eq(chu, o.chu_lower, "lower chu"); eq(KC.dai(loi), o.len_cp, "len_cp " .. loi)
			eq(KC.tim_het(loi, chu), o.cho, "cho " .. loi)
			eq(KC.tron(10 / math.max(1, KC.dai(loi)), 6), o.giay_mau, "giay_mau")
		end
	end)
	thu("KIEM_KM: NGUONG = hằng L20-41 của Python; hinh_mat = re.split('[·+]')[0]", function()
		local KM = require("../KIEM_KM")
		eq(KM.NGUONG, mau.km_nguong, "NGUONG")
		for _, c in ipairs(mau.km_split) do eq(KM.hinh_mat(c[1]), c[2], KC.py_str(c[1])) end
	end)
	thu("b2_ngoai_le (co_tu)", function()
		for _, c in ipairs(mau.b2_ngoai_le) do eq(KC.co_tu(c[1], { "ôm", "dìu" }), c[2], c[1]) end
	end)

	-- ---- Review Focus 2: Unicode theo code point ----
	thu("Unicode", function()
		eq(KC.dai("Đ→⚠ỗ"), 4); eq(#"Đ→⚠ỗ" > 4, true)
		eq(KC.tim_het("đỗ→đỗ", "đỗ"), { 0, 3 }); eq(KC.tim_het("aaaa", "aa"), { 0, 2 }); eq(KC.tim_het("abc", ""), {})
		eq(KC.thuong("ĐỖ Ôm ⚠"), "đỗ ôm ⚠")
		eq(KC.co_tu("Ôm lấy", { "ôm" }), true); eq(KC.co_tu("ômlấy", { "ôm" }), false)
		eq(KC.co_tu("tôm hùm", { "ôm" }), false); eq(KC.co_tu("(ÔM)", { "ôm" }), true)
	end)

	-- ---- Review Focus 3: làm tròn / in số ----
	thu("tròn và in số", function()
		eq(KC.tron(2.675, 2), 2.67); eq(KC.tron(0.5), 0); eq(KC.tron(2.5), 2); eq(KC.tron(1.5), 2); eq(KC.tron(-0.5), 0)
		eq(1 / KC.tron(-0.5) > 0, true, "-0 phải thành +0")
		eq(KC.f(1.005, 2), "1.00"); eq(KC.repr(7.0), "7.0"); eq(KC.repr(7), "7.0"); eq(KC.g(27.646), "27.646")
		eq(KC.g(0 / 0), "nan"); eq(KC.so_str(16.0), "16"); eq(KC.so_str(2.5), "2.5")
	end)

	-- ---- Review Focus 5: sắp ổn định, so kiểu Python ----
	thu("sap ổn định", function()
		local t = { { "a", 1 }, { "b", 0 }, { "c", 1 }, { "d", 0 }, { "e", 1 } }
		local r = KC.sap(t, function(x) return x[2] end)
		eq({ r[1][1], r[2][1], r[3][1], r[4][1], r[5][1] }, { "b", "d", "a", "c", "e" })
		eq(t[1][1], "a", "không đổi bản gốc")
		local d = KC.sap({ { "x", 3 }, { "y", 5 }, { "z", 5 } }, function(x) return -x[2] end) -- Counter.most_common hoà: gặp trước
		eq(d[1][1], "y")
		eq(KC.sap({ 3, 1, 2 }), { 1, 2, 3 }); eq(KC.sap({ "b", "a", "é", "z" }), { "a", "b", "z", "é" })
		local tp = KC.sap({ { 2, "b" }, { 1, "z" }, { 2, "a" } }) -- tuple so từng phần tử
		eq(tp, { { 1, "z" }, { 2, "a" }, { 2, "b" } })
	end)
	thu("so_sanh", function()
		eq(KC.so_sanh(1, 2), -1); eq(KC.so_sanh(2, 2), 0); eq(KC.so_sanh("b", "a"), 1)
		eq(KC.so_sanh({ 1, 2 }, { 1, 2, 3 }), -1); eq(KC.so_sanh({ 1, 3 }, { 1, 2, 9 }), 1); eq(KC.so_sanh(true, 0), 1)
	end)

	-- ---- Review Focus 1: JSON null và bảng rỗng ----
	local TD = { { t0 = 0, t1 = 1 }, { t0 = 1, t1 = 2 } }
	thu("shot_list {shot: []} và null giữa mảng", function()
		local S, f = KC.shot_list(gia({ ["b6/shotlist.json"] = { shot = {} }, ["b6/dope_sheet.json"] = { { start = 0, ["end"] = 2, shot = "S1" } } }))
		eq(f, "b6/dope_sheet.json"); eq(S[1].id, "S1"); eq(S[1].t1, 2)
		local nul = KC.json_giai('[{"t0":0,"t1":1},null,{"t0":1,"t1":2}]')
		local S2, f2 = KC.shot_list(gia({ ["b6/shotlist.json"] = nul, ["b6/cat_shot.json"] = TD }))
		eq(f2, "b6/cat_shot.json"); eq(#S2, 2); eq(S2[2].id, "2")
		local S3, f3 = KC.shot_list(gia({}))
		eq(#S3, 0); eq(f3, nil)
		local S4, f4 = KC.shot_list(gia({ ["b6/shotlist.json"] = { shots = { { id = "A", t0 = "0.5", t1 = 3 } } } }))
		eq(f4, "b6/shotlist.json"); eq(S4[1].t0, 0.5); eq(S4[1].id, "A")
		local S5 = KC.shot_list(gia({ ["b6/shotlist.json"] = { { t0 = 0, t1 = 1, chinh = true, id = 7 } } }))
		eq(S5[1].id, "7"); eq(S5[1].chinh, true)
		eq((KC.shot_list(gia({ ["b6/shotlist.json"] = { shot = { { t0 = 0 } } } }))), {})
	end)
	thu("cau_list / thoi_luong / ban_thu / so_do_gon", function()
		local C = KC.cau_list(gia({ ["b1/bang_duyet_thoai.json"] = { cau = { { t1 = 5 }, { t1 = 9 } } }, ["b1/phan_canh.json"] = { { t1 = 1 } } }))
		eq(#C, 2)
		C = KC.cau_list(gia({ ["b1/bang_duyet_thoai.json"] = { cau = { { t1 = 5 }, {} } }, ["b1/phan_canh.json"] = { { t1 = 1 }, { x = 1 } } }))
		eq(#C, 1); eq(C[1].t1, 1)
		eq(KC.thoi_luong(gia({ ["b1/phan_canh.json"] = { { t1 = 1 }, { t1 = 70 } } })), 70)
		eq(KC.thoi_luong(gia({})), nil)
		eq(KC.ban_thu(gia({ ["b1/phan_canh.json"] = { { t1 = 70 } } })), false)
		eq(KC.ban_thu(gia({ ["b1/phan_canh.json"] = { { t1 = 30 } } })), true)
		eq(KC.ban_thu(gia({ ["tap.json"] = { ban = "Đầy đủ" }, ["b1/phan_canh.json"] = { { t1 = 30 } } })), false)
		eq(KC.ban_thu(gia({ ["tap.json"] = { ban = "thử" }, ["b1/phan_canh.json"] = { { t1 = 300 } } })), true)
		eq(KC.ban_thu(gia({ ["tap.json"] = { ban = "khác" } })), false)
		eq(KC.so_do_gon(gia({ ["tap.json"] = { so_do = " Gon " } })), true)
		eq(KC.so_do_gon(gia({ ["tap.json"] = { so_do = "day" } })), false); eq(KC.so_do_gon(gia({})), false)
	end)
	thu("json_giai", function()
		local v = KC.json_giai('{"a":[1,2.5,"x\\u00e9\\ud83d\\ude00\\n"],"b":{},"c":[],"d":null,"e":true}')
		eq(v.a, { 1, 2.5, "xé😀\n" }); eq(KC.kieu_rong(v.b), "bang"); eq(KC.kieu_rong(v.c), "mang"); eq(v.d, nil); eq(v.e, true)
		eq(KC.json_giai("{hỏng"), nil)
	end)
	thu("chu_sach", function()
		eq(KC.chu_sach("a\r\nb\rc"), "a\nb\nc"); eq(KC.chu_sach("a\255b\128"), "a\u{FFFD}b\u{FFFD}")
	end)
	thu("py_str", function()
		eq(KC.py_str(nil), "None"); eq(KC.py_str(true), "True"); eq(KC.py_str({ 1, "a", 2.5 }), "[1, 'a', 2.5]")
		eq(KC.py_str({ a = 1, b = { "x" } }), "{'a': 1, 'b': ['x']}"); eq(KC.py_repr("it's"), '"it\'s"')
	end)

	-- ---- May ----
	thu("May", function()
		local m = KC.May.moi("b2", gia({ ["b1/the.json"] = { 1 } }))
		eq(m:J("b1/the.json"), { 1 }); eq(m:J("b1/thieu.json", "mac"), "mac")
		m:muc("m1", 5, ">= 1", true); m:muc("m2", nil, ">= 1", true); m:muc("m3", 0, "x", false); m:muc("m4", 1, "y", true, "ghi chú")
		m:thieu("m5", "z", "b2/do.json", "do.luau")
		local M = m.M
		eq(M[1].dat, true); eq(M[2].dat, false); eq(M[2]["do"], nil); eq(M[3].dat, false); eq(M[4].thieu, "ghi chú"); eq(M[1].thieu, nil)
		eq(M[5].thieu, "thiếu b2/do.json (xuất bằng do.luau)"); eq(M[5].dat, false)
		eq(m:ket_qua("KIEM_B2.luau").sinh_boi, "../tools/v32/kiem_luau/KIEM_B2.luau"); eq(m:ket_qua("x").nguon_do, { ["b1/the.json"] = "có" })
	end)

	-- ---- chồng / xuyên / vùng (do_chong.py) ----
	thu("chong xuyen vung", function()
		local H = { luc = 5, cap = {}, trung = {}, so_part = 9, kieu = "chong" }
		local do_, loi = KC.chong(gia({ ["b3/do/do_chong.json"] = H }), "b3")
		eq(do_, { cap = 0, trung = 0, so_part = 9, luc = 5 }); eq(loi, {})
		do_, loi = KC.chong(gia({}), "b3")
		eq(do_, nil); eq(loi, { 'thiếu b3/do/do_chong.json (xuất bằng tools/v32/kiem/do_chong.luau, kieu="chong")' })
		local lon = { cap = { { a = "A", b = "B", s = 1.5, d = 0, c = { -1600.5, 9 } } }, trung = { { a = "X", b = "Y" } }, kieu = "chong" }
		do_, loi = KC.chong(gia({ ["b2/do/do_chong.json"] = serde.encode("json", lon) }), "b2") -- chuỗi JSON lồng
		eq(do_.cap, 1); eq(do_.trung, 1)
		eq(loi[1], "NẶNG LUẬT 29/11 ý 1 (cuối B2): mảng chồng A ↔ B (1.5 stud², cách 0) tại [-1600.5, 9]")
		eq(loi[2], "NẶNG LUẬT 29/11 ý 1 (cuối B2): trùng tên trùng chỗ X ↔ Y")
		do_, loi = KC.xuyen(gia({ ["b8/do/do_xuyen.json"] = { kieu = "xuyen", xuyen = { Xe = { sau = 0.5, n = 3, t0 = 1, t1 = 2 } }, so_moc = 10, cfg = { sau = 0.25 } } }), "b8")
		eq(do_, { cap = 1, so_moc = 10, sau_nguong = 0.25 }); eq(loi, { "NẶNG B8.901: xuyên vật Xe sâu 0.5 stud, 3 mốc, 1..2 s" })
		do_, loi = KC.xuyen(gia({ ["b2/do/do_xuyen.json"] = { kieu = "xuyen", xuyen = {}, so_moc = 16 } }), "b2")
		eq(do_.cap, 0); eq(do_.sau_nguong, KC.NULL); eq(loi, {})
		do_, loi = KC.vung(gia({ ["b2/do/do_vung.json"] = { kieu = "vung", vung = { tong = 4, trong = { Cam1 = { "a", "b", "c", "d" }, Cam2 = {} } } } }), "b2")
		eq(do_.trong, { Cam1 = 4, Cam2 = 0 }); eq(do_.tong, 4)
		eq(loi, { "NẶNG luật dự án: 4 part trong vùng cấm Cam1, ví dụ ['a', 'b', 'c']" })
		eq((KC.vung(gia({ ["b2/do/do_vung.json"] = { kieu = "vung", vung = { tong = 1, trong = {} } } }), "b2")).tong, 1)
	end)

	thu("thứ tự khoá theo tệp: xuyen/vung/chong khớp Python (do_chong.py)", function()
		local v = doc_json("tools/v32/kiem_luau/thu/mau_chong.json")
		local _, l1 = KC.xuyen(gia({ ["b8/do/do_xuyen.json"] = KC.json_giai(v.xuyen_vao) }), "b8")
		eq(l1, v.xuyen_loi, "xuyen")
		local _, l2 = KC.vung(gia({ ["b2/do/do_vung.json"] = KC.json_giai(v.vung_vao) }), "b2")
		eq(l2, v.vung_loi, "vung")
		local _, l3 = KC.chong(gia({ ["b2/do/do_chong.json"] = KC.json_giai(v.chong_vao) }), "b2")
		eq(l3, v.chong_loi, "chong")
		local _, l4 = KC.xuyen(gia({ ["b8/do/do_xuyen.json"] = v.xuyen_vao }), "b8") -- chuỗi JSON lồng
		eq(l4, v.xuyen_loi, "xuyen lồng")
		eq(KC.khoa_theo_tep({ b = 1, a = 2 }), { "a", "b" }, "bảng thường: sắp byte")
	end)
	thu("null cuối mảng: shot_list loại tệp như Python", function()
		local nul = KC.json_giai('[{"t0":0,"t1":1},null]')
		local S, f = KC.shot_list(gia({ ["b6/shotlist.json"] = nul, ["b6/cat_shot.json"] = TD }))
		eq(f, "b6/cat_shot.json"); eq(#S, 2)
		eq(KC.day_du(KC.json_giai("[1,null]")), false); eq(KC.day_du(KC.json_giai("[1,2]")), true)
	end)
	thu("KC.la_dict / la_list / dai_mang / ds / dem / lst", function()
		local nul, rong_m, rong_b = KC.json_giai("[null]"), KC.json_giai("[]"), KC.json_giai("{}")
		eq(KC.la_list(nul), true); eq(KC.la_dict(nul), false); eq(KC.dai_mang(nul), 1); eq(#KC.ds(nul), 0)
		eq(KC.la_list(rong_m), true); eq(KC.la_dict(rong_m), false)
		eq(KC.la_dict(rong_b), true); eq(KC.la_list(rong_b), false)
		eq(KC.la_dict(KC.json_giai('{"a":1}')), true); eq(KC.la_list(KC.json_giai('{"a":1}')), false)
		eq(KC.la_list(KC.json_giai("[1,2]")), true); eq(KC.la_dict(KC.json_giai("[1,2]")), false); eq(KC.la_dict("x"), false); eq(KC.la_list(nil), false)
		eq(KC.dai_mang(KC.json_giai("[1,null]")), 2); eq(KC.dai("ôm"), 2)
		eq(KC.dem(KC.json_giai('{"a":1,"b":null,"c":2}')), 2); eq(KC.dem(KC.json_giai("[1,null]")), 2); eq(KC.dem(nil), 0)
		eq(KC.lst({ 1, 2, 3 }, 2), { 1, 2 }); eq(KC.kieu_rong(KC.lst({})), "mang")
	end)
	thu("KIEM_B4.preset_A khớp Python (mau_chuoi.json: dòng prompt thật + dòng mẫu)", function()
		local B4 = require("../KIEM_B4")
		local function so(R, tt, ra, ten) -- ra: {ra = {...}, khoa_theo_thu_tu = {...}}
			eq(tt, ra.khoa_theo_thu_tu, ten .. " thứ tự khoá")
			eq(R, ra.ra, ten)
			for k, v in pairs(ra.ra) do eq(type(R[k]), type(v), ten .. " kiểu " .. k) end
		end
		for _, c in ipairs(mau.preset_A) do
			local R, tt = B4.preset_A(doc) -- đọc dòng "- **Preset A" của prompt V3.2 thật
			so(R, tt, c[2], "prompt thật")
			local R2, tt2 = B4.phan_tich_dong(c[2].dong)
			so(R2, tt2, c[2], "dòng mẫu")
		end
		for _, c in ipairs(mau.preset_A_dong_mau) do
			local R, tt = B4.phan_tich_dong(c[1])
			so(R, tt, c[2], "dòng nhỏ")
		end
		local R = B4.phan_tich_dong("- **Preset A** Lighting Bloom Intensity 0.4 Intensity 0.9 SunRays bật Atmosphere Density -1.5 x Zeta 3. Last 7")
		eq(R, { ["Bloom.Intensity"] = 0.9, ["Atmosphere.Density"] = -1.5, ["Atmosphere.Zeta"] = 3, ["Atmosphere.Last"] = 7 }, "lặp khoá, số âm, '3.'")
		eq(B4.preset_A({ goc = function() return nil end }), nil, "không có prompt")
	end)
	thu("KIEM_B8.quet_console + co_twist khớp Python (mau_chuoi.json: b8_regex, b8_twist)", function()
		local B8 = require("../KIEM_B8")
		for _, c in ipairs(mau.b8_regex) do
			local o = B8.quet_console(KC.chu_sach(c[1]))
			eq(o.shot, c[2].shot, "shot"); eq(o.cue, c[2].cue, "cue"); eq(o.loi, c[2].loi, "loi " .. KC.py_repr(c[1])); eq(o.done, c[2].done, "done")
		end
		for _, c in ipairs(mau.b8_twist) do eq(B8.co_twist(c[1]), c[2], c[1]) end
	end)
	thu("KIEM_B2.khoi_list: dạng mảng 9+, dạng bảng có hop, bỏ phần tử sai", function()
		local B2 = require("../KIEM_B2")
		local K = B2.khoi_list(gia({ ["b2/khoi_xam.json"] = KC.json_giai('{"khoi":[["A","n","cung",0,1,2,3,4,5,"x"],{"ten":"B","loai":"nen","hop":[1,2,3,4,5,6]},["ngan",1,2],{"ten":"C"},null,["D",null,null,0,0,0,0,0,0]]}') }))
		eq(#K, 3); eq(K[1].ten, "A"); eq(K[1].loai, "cung"); eq(K[1].hop, { 0, 1, 2, 3, 4, 5 })
		eq(K[2].ten, "B"); eq(K[2].hop, { 1, 2, 3, 4, 5, 6 }); eq(K[3].ten, "D"); eq(K[3].loai, nil)
		eq(#B2.khoi_list(gia({})), 0); eq(#B2.khoi_list(gia({ ["b2/khoi_xam.json"] = {} })), 0)
	end)
	thu("KIEM_B2/B3: tập rỗng không văng, mọi mục thiếu là đỏ có ghi chú", function()
		local KB2, KB3 = require("../KIEM_B2"), require("../KIEM_B3")
		for _, may in ipairs({ KB2, KB3 }) do
			local kq, ma = may.cham(gia({}), {})
			eq(ma, 1)
			for _, m in ipairs(kq.muc) do eq(m.dat, false, m.ten) end
		end
	end)
	thu("CHAY: lỗi nạp máy không bị che", function()
		local dir = goc .. "/tools/v32/kiem_luau/"
		if fs.isFile(dir .. "KIEM_B3.luau") then return end -- máy thật đã có, ca này chỉ kiểm khi chưa có
		local ra = {}
		eq(CHAY.chay("b3", gia({}), {}, function() end, function(s) ra[#ra + 1] = s end), 2)
		eq(ra, { "chưa có máy b3" })
	end)

	-- ---- CHAY: mã hoá JSON, dòng in ----
	thu("CHAY.ma_hoa khớp json.dumps", function()
		local kq = {
			sinh_boi = "../x/KIEM_B2.luau",
			muc = {
				{ ten = "Số khối", nguong = ">= 1", dat = false, thieu = "thiếu a.json (xuất bằng x)" },
				{ ten = 't"q\\\n\1Đ', ["do"] = { b = { 1, 2.5, KC.mang({}), KC.NULL, true }, a = KC.bang({}) }, nguong = "x", dat = true },
			},
			nguon_do = { ["b1/a.json"] = "có" },
		}
		eq(CHAY.ma_hoa(kq), fs.readFile(goc .. "/tools/v32/kiem_luau/thu/mau_ma_hoa.txt"))
		eq(CHAY.ma_hoa({ muc = {}, nguon_do = KC.bang({}) }), '{\n "muc": [],\n "nguon_do": {}\n}\n')
		eq(CHAY.ma_hoa({ a = { 16.0, 1e20, 0.1, -3 } }), '{\n "a": [\n  16,\n  1e+20,\n  0.1,\n  -3\n ]\n}\n')
	end)
	thu("CHAY.chay máy giả: dòng in và tệp ghi", function()
		local ghi_ra, in_ra = {}, {}
		local d = gia({})
		local MAY = {
			cham = function(dd)
				local m = KC.May.moi("b2", dd)
				m:muc("Đạt", 3.0, ">= 1", true); m:thieu("Thiếu", "n", "b2/do.json", "x.luau"); m:muc("Đỏ", "0.5", "<= 0.1", false)
				return m:ket_qua("KIEM_B2.luau"), 1
			end,
		}
		local ma = CHAY.chay_may("b2", MAY, d, {}, function(rel, s) ghi_ra[rel] = s end, function(s) in_ra[#in_ra + 1] = s end)
		eq(ma, 1)
		eq(in_ra, { "OK  Đạt | 3 | >= 1 ", "ĐỎ  Thiếu | None | n | thiếu b2/do.json (xuất bằng x.luau)", "ĐỎ  Đỏ | 0.5 | <= 0.1 ", "b2/kiem_b2.json: 1/3 đạt" })
		local j = serde.decode("json", ghi_ra["b2/kiem_b2.json"])
		eq(j.sinh_boi, "../tools/v32/kiem_luau/KIEM_B2.luau"); eq(#j.muc, 3); eq(j.muc[2]["do"], nil)
		assert(ghi_ra["b2/kiem_b2.json"]:find('"do": null', 1, true), "mục thiếu phải có do: null")
		ghi_ra = {}
		CHAY.chay_may("b2", MAY, d, { ra = "C:/ra" }, function(rel, s) ghi_ra[rel] = s end, function() end)
		eq(ghi_ra["C:/ra/kiem_b2.json"] ~= nil, true, "--ra thư mục")
		ghi_ra = {}
		CHAY.chay_may("b2", MAY, d, { ra = "C:/ra/x.json" }, function(rel, s) ghi_ra[rel] = s end, function() end)
		eq(ghi_ra["C:/ra/x.json"] ~= nil, true, "--ra tệp")
	end)
	thu("CHAY: máy trả (nil, 2, {thong_bao}) không ghi tệp; phu.ra_rel và phu.ghi_them (km)", function()
		local ghi_ra, in_ra = {}, {}
		local function ghi(rel, s) ghi_ra[rel] = s end
		local function in_(s) in_ra[#in_ra + 1] = s end
		local LOI2 = { cham = function() return nil, 2, { thong_bao = "LỖI ĐẦU VÀO: thiếu x" } end }
		eq(CHAY.chay_may("km", LOI2, gia({}), {}, ghi, in_), 2)
		eq(in_ra, { "LỖI ĐẦU VÀO: thiếu x" }); eq(next(ghi_ra), nil, "không ghi tệp khi mã 2")
		local PHU = { cham = function()
			return { muc = { { ten = "a", ["do"] = 1, nguong = "n", dat = true } } }, 0, { ra_rel = "km/kiem_km_x.json", ghi_them = { { "km/loi_t1.md", "# x\n" } } }
		end }
		ghi_ra = {}
		eq(CHAY.chay_may("km", PHU, gia({}), {}, ghi, in_), 0)
		eq(ghi_ra["km/kiem_km_x.json"] ~= nil, true, "ra_rel"); eq(ghi_ra["km/loi_t1.md"], "# x\n")
		ghi_ra = {}
		CHAY.chay_may("km", PHU, gia({}), { ra = "C:/o/y.json" }, ghi, in_)
		eq(ghi_ra["C:/o/y.json"] ~= nil, true, "--ra tệp"); eq(ghi_ra["km/loi_t1.md"], "# x\n")
		ghi_ra = {}
		CHAY.chay_may("km", PHU, gia({}), { ra = "C:/o" }, ghi, in_)
		eq(ghi_ra["C:/o/kiem_km.json"] ~= nil, true, "--ra thư mục")
	end)
	thu("CHAY.chay b5 giả và máy chưa có", function()
		local ghi_ra, in_ra = {}, {}
		local B5 = { cham = function() return { md = "# Cổng\nLOI 0\n", ra_rel = "@goc/logs/x_b5.md" }, 0 end }
		local ma = CHAY.chay_may("b5", B5, gia({}), {}, function(rel, s) ghi_ra[rel] = s end, function(s) in_ra[#in_ra + 1] = s end)
		eq(ma, 0); eq(ghi_ra["@goc/logs/x_b5.md"], "# Cổng\nLOI 0\n"); eq(in_ra, { "# Cổng", "LOI 0" })
		ghi_ra = {}
		CHAY.chay_may("b5", B5, gia({}), { ra = "D:/o" }, function(rel, s) ghi_ra[rel] = s end, function() end)
		eq(ghi_ra["D:/o/gia_b5.md"] ~= nil, true)
		for _, b in ipairs({ "b2", "b3", "b4", "b8", "km", "b5" }) do -- khâu nào chưa có máy thì CHAY báo mã 2
			if not fs.isFile(goc .. "/tools/v32/kiem_luau/KIEM_" .. b:upper() .. ".luau") then
				local ra = {}
				eq(CHAY.chay(b, gia({}), {}, function() end, function(s) ra[#ra + 1] = s end), 2, "mã " .. b)
				eq(ra, { "chưa có máy " .. b }); break
			end
		end
		local ra = {}
		eq(CHAY.chay("b9", gia({}), {}, function() end, function(s) ra[#ra + 1] = s end), 2)
	end)
end

local tap
for i, a in ipairs(process.args) do if a == "--tap" then tap = process.args[i + 1] end end
if tap then chay_tap(tap:gsub("\\", "/")) else chay_don_vi() end
print(string.format("đạt %d · hỏng %d", dat, hong))
process.exit(hong == 0 and 0 or 1)
