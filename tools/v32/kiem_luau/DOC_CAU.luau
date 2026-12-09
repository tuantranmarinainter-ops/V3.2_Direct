--!nonstrict
-- DOC_CAU: bộ đọc tập cho máy chấm V3.2 chạy trong Roblox Studio. Cùng giao diện `doc` với doc_lune.
-- Studio không đọc được đĩa: mọi đọc đi qua cầu HTTP tools/kho_kit/may_kho.py (chạy với --tap-goc <gốc dự án>, 127.0.0.1).
-- JSON tệp tập giải bằng KC.json_giai (giữ thứ tự khoá + độ dài mảng), KHÔNG dùng HttpService:JSONDecode.
-- Không dùng `game` ở mức module: chuyên chở HTTP (opt.http) tiêm được để test dưới lune.
local KC = require("./KIEM_CHUNG")
local DocCau = {}

DocCau.CONG = 8786
local DIR_KIEM = "tools/v32/kiem_luau/"

-- ===== chuyên chở HTTP: http(phuong_thuc, url, than) -> (ma_http, than_tra_ve) =====
function DocCau.http_studio(cong)
	cong = cong or DocCau.CONG
	return function(pt, url, than)
		local H = game:GetService("HttpService")
		local ok, kq = pcall(function()
			return H:RequestAsync({ Url = url, Method = pt, Body = than, Headers = { ["Content-Type"] = "text/plain; charset=utf-8" } })
		end)
		if not ok then
			error(string.format("DOC_CAU: không gọi được máy cầu may_kho cổng %d (%s). Bật: python -I -X utf8 tools/kho_kit/may_kho.py --cong %d --tap-goc .", cong, tostring(kq), cong), 0)
		end
		return kq.StatusCode, kq.Body
	end
end

local function ma_url(s) -- %-mã hoá từng byte UTF-8; giữ "/" khi s là đường nhiều đoạn
	return (s:gsub("[^%w%-%._~/]", function(c) return string.format("%%%02X", string.byte(c)) end))
end
local function an_toan(rel) -- như doc_lune: tương đối, không ".." và không tuyệt đối
	if type(rel) ~= "string" or rel:find("^/") or rel:find("^%a:") then return false end
	for seg in rel:gmatch("[^/\\]+") do if seg == ".." then return false end end
	return true
end

-- DocCau.moi(ten_tap, opt?) ; opt = { cong = 8786, http = hàm chuyên chở }
function DocCau.moi(ten_tap, opt)
	opt = opt or {}
	assert(type(ten_tap) == "string" and ten_tap ~= "", "DOC_CAU.moi: cần tên tập")
	local cong = opt.cong or DocCau.CONG
	local http = opt.http or DocCau.http_studio(cong)
	local goc_url = string.format("http://127.0.0.1:%d", cong)
	local tap_seg = "/" .. ma_url(ten_tap) .. "/"
	local doc = { ten_tap = ten_tap }

	-- GET; 200 -> thân; 404 -> nil; mã khác -> lỗi rõ (400/403 = tên bị cầu chặn, 500 = cầu hỏng)
	local function lay(url)
		local ma, than = http("GET", url, nil)
		if ma == 200 then return than end
		if ma == 404 then return nil end
		error(string.format("DOC_CAU: máy cầu trả %s cho %s: %s", tostring(ma), url, tostring(than)), 0)
	end
	local function url_tap(lenh, rel) return goc_url .. "/" .. lenh .. tap_seg .. ma_url(rel) end

	function doc.json(rel)
		if not an_toan(rel) then return nil end
		local s = lay(url_tap("tap", rel))
		if s == nil then return nil end
		if s:sub(1, 3) == "\239\187\191" then s = s:sub(4) end
		return KC.json_giai(s)
	end
	function doc.chu(rel)
		if not an_toan(rel) then return nil end
		local s = lay(url_tap("tap", rel))
		if s == nil then return nil end
		return KC.chu_sach(s)
	end
	function doc.stat(rel)
		local khong = { co = false, co_byte = 0, mtime = 0 }
		if not an_toan(rel) then return khong end
		local s = lay(url_tap("stat", rel))
		local d = s and KC.json_giai(s)
		if type(d) ~= "table" or not d.co then return khong end
		return { co = true, co_byte = d.co_byte or 0, mtime = d.mtime or 0 }
	end
	function doc.co(rel) return doc.stat(rel).co end
	function doc.ls(mau)
		if not an_toan(mau) then return {} end
		local dir, pat = mau:match("^(.*)/([^/]*)$")
		if not dir then dir, pat = "", mau end
		local s = lay(url_tap("ls", dir) .. "?mau=" .. ma_url(pat))
		local d = s and KC.json_giai(s)
		local kq = {}
		if type(d) == "table" then
			for _, t in ipairs(d) do kq[#kq + 1] = dir == "" and t or (dir .. "/" .. t) end
		end
		table.sort(kq)
		return kq
	end
	function doc.goc(rel)
		if type(rel) ~= "string" then return nil end
		local ma, than = http("GET", goc_url .. "/goc/" .. ma_url(rel), nil)
		if ma == 200 then return KC.chu_sach(than) end
		if ma == 404 or ma == 403 then return nil end -- ngoài danh sách trắng (403) hoặc chưa có tệp
		error(string.format("DOC_CAU: máy cầu trả %s cho /goc/%s: %s", tostring(ma), rel, tostring(than)), 0)
	end
	function doc.gio_dia_phuong(y, mo, d, h, mi, s)
		local ma, than = http("GET", string.format("%s/gio?y=%d&mo=%d&d=%d&h=%d&mi=%d&s=%d", goc_url, y, mo, d, h, mi, s), nil)
		if ma ~= 200 then error(string.format("DOC_CAU: /gio trả %s: %s", tostring(ma), tostring(than)), 0) end
		return tonumber(than)
	end
	-- tập nằm trực tiếp dưới gốc dự án (cầu chỉ nhận tập kiểu đó) nên đường từ tập tới máy luôn "../tools/..."
	function doc.sinh_boi(ten_tep) return "../" .. DIR_KIEM .. ten_tep end
	-- doc.dir_goc / doc.dir_tap (đường đĩa của doc_lune) không có nghĩa trong Studio: dùng sẽ lỗi rõ
	setmetatable(doc, { __index = function(_, k)
		if k == "dir_goc" or k == "dir_tap" then error("DOC_CAU: doc." .. k .. " chỉ có ở bộ đọc lune (Studio không đọc được đĩa)", 2) end
		return nil
	end })
	doc.cong = cong
	doc.http = http
	return doc
end

return DocCau
