--!nonstrict
-- doc_lune: bộ đọc tập cho máy chấm V3.2 chạy bằng lune (cùng hàm với DOC_CAU của Studio).
-- doc = DocLune.moi(goc_du_an, thu_muc_tap), cả hai là đường tuyệt đối. Chỉ đọc; không ghi.
local fs = require("@lune/fs")
local datetime = require("@lune/datetime")
local KC = require("./KIEM_CHUNG")

local DocLune = {}

-- tệp gốc dự án máy được đọc (Quyết định 4 của kế hoạch)
local GOC_TRANG = {
	["Roblox_Story_Director_Prompt_V3_2_Ro.md"] = true,
	["tools/v32/khoi_gon.json"] = true,
	["tools/kho_kit/mat_cam.json"] = true,
	["tools/mat_dong/kiem_hien/render_ok.json"] = true,
}
local DIR_KIEM = "tools/v32/kiem_luau/"

local function chuan(p) return (p:gsub("\\", "/"):gsub("/+$", "")) end
local function an_toan(rel) -- tương đối, không ".." và không tuyệt đối
	if type(rel) ~= "string" or rel:find("^/") or rel:find("^%a:") then return false end
	for seg in rel:gmatch("[^/\\]+") do if seg == ".." then return false end end
	return true
end
local function glob_sang_mau(g) -- *, ? -> mẫu Lua (không phân biệt hoa thường như glob của pathlib trên Windows)
	local m = g:lower():gsub("[%^%$%(%)%%%.%[%]%+%-]", "%%%0"):gsub("%*", ".*"):gsub("%?", ".")
	return "^" .. m .. "$"
end
-- đường tương đối từ thư mục `tu` tới `den` (cả hai tuyệt đối); khác ổ -> trả `den`
local function relpath(tu, den)
	local a, b = {}, {}
	for s in chuan(tu):gmatch("[^/]+") do a[#a + 1] = s end
	for s in chuan(den):gmatch("[^/]+") do b[#b + 1] = s end
	if (a[1] or ""):lower() ~= (b[1] or ""):lower() then return chuan(den) end
	local i = 1
	while i <= #a and i <= #b and a[i]:lower() == b[i]:lower() do i += 1 end
	local out = {}
	for _ = i, #a do out[#out + 1] = ".." end
	for j = i, #b do out[#out + 1] = b[j] end
	return table.concat(out, "/")
end
DocLune.relpath = relpath

function DocLune.moi(goc, tap)
	goc, tap = chuan(goc), chuan(tap)
	local doc = { ten_tap = tap:match("([^/]+)$") or tap, dir_goc = goc, dir_tap = tap }

	local function tho(p) -- nội dung tệp (byte) hoặc nil
		if not fs.isFile(p) then return nil end
		local ok, s = pcall(fs.readFile, p)
		if ok then return s end
		return nil
	end
	local function json_cua(s) -- bộ giải thuần Luau: số đúng từng bit như Python (serde của lune lệch 1 ulp ở số 17 chữ số)
		if s == nil then return nil end
		if s:sub(1, 3) == "\239\187\191" then s = s:sub(4) end
		return KC.json_giai(s)
	end

	function doc.json(rel)
		if not an_toan(rel) then return nil end
		return json_cua(tho(tap .. "/" .. rel))
	end
	function doc.chu(rel)
		if not an_toan(rel) then return nil end
		local s = tho(tap .. "/" .. rel)
		if s == nil then return nil end
		return KC.chu_sach(s)
	end
	function doc.co(rel)
		if not an_toan(rel) then return false end
		local p = tap .. "/" .. rel
		return fs.isFile(p) or fs.isDir(p)
	end
	function doc.stat(rel)
		local khong = { co = false, co_byte = 0, mtime = 0 }
		if not doc.co(rel) then return khong end
		local ok, m = pcall(fs.metadata, tap .. "/" .. rel)
		if not ok then return khong end
		return { co = true, co_byte = m.size or 0, mtime = m.modifiedAt.unixTimestampMillis / 1000 }
	end
	function doc.ls(mau)
		if not an_toan(mau) then return {} end
		local dir, pat = mau:match("^(.*)/([^/]*)$")
		if not dir then dir, pat = "", mau end
		local full = dir == "" and tap or (tap .. "/" .. dir)
		if not fs.isDir(full) then return {} end
		local ok, ten = pcall(fs.readDir, full)
		if not ok then return {} end
		local mp, kq = glob_sang_mau(pat), {}
		for _, t in ipairs(ten) do
			if t:lower():find(mp) then kq[#kq + 1] = dir == "" and t or (dir .. "/" .. t) end
		end
		table.sort(kq)
		return kq
	end
	function doc.goc(rel)
		if not GOC_TRANG[rel] then return nil end
		local s = tho(goc .. "/" .. rel)
		if s == nil then return nil end
		return KC.chu_sach(s)
	end
	function doc.gio_dia_phuong(y, mo, d, h, mi, s)
		return datetime.fromLocalTime({ year = y, month = mo, day = d, hour = h, minute = mi, second = s }).unixTimestamp
	end
	function doc.sinh_boi(ten_tep)
		return relpath(tap, goc .. "/" .. DIR_KIEM .. ten_tep)
	end
	return doc
end

return DocLune
