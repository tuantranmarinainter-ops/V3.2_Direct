--!nonstrict
-- KIEM_CAU (tên module trong Studio: KIEM; nap_kiem.py đổi tên): cửa vào Studio của máy chấm V3.2.
--   require(game.ServerStorage.KIEM_LUAU.KIEM).chay("b2", "<tập>", opt?) -> chuỗi (các dòng in + "mã thoát N")
-- Đọc tập qua cầu (DOC_CAU), ghi cổng qua POST /cong/<tập>/<b>. Cầu may_kho.py phải chạy với --tap-goc <gốc dự án>.
-- opt: { cong = 8786, thu = true (ghi .studio.json để so với bản lune), http = chuyên chở (test), + opt của máy: cfg, t1, chi, ... }
local DocCau = require("./DOC_CAU")
local CHAY = require("./CHAY")
local KIEM = {}

local function ma_url(s) return (s:gsub("[^%w%-%._~]", function(c) return string.format("%%%02X", string.byte(c)) end)) end

function KIEM.chay(b, tap, opt)
	opt = opt or {}
	assert(type(b) == "string" and type(tap) == "string" and tap ~= "", "KIEM.chay(b, tap, opt?)")
	b = b:lower()
	local cong = opt.cong or DocCau.CONG
	local http = opt.http or DocCau.http_studio(cong)
	local doc = DocCau.moi(tap, { cong = cong, http = http })
	local dong = {}
	local function in_(s) dong[#dong + 1] = s end
	-- Cầu chỉ ghi đúng tệp kiểm của khâu: rel khác (--ra, đường lạ) bị từ chối ngay tại đây
	local hop_le = (b == "b5") and ("^" .. CHAY.GOC:gsub("%p", "%%%0") .. "logs/kiem_kich_ban/[^/]+_b5%.md$") or nil
	local function ghi(rel, s)
		local ok_rel = (b == "b5") and rel:find(hop_le) ~= nil or rel == (b .. "/kiem_" .. b .. ".json")
		if not ok_rel then error("KIEM: Studio chỉ ghi cổng của khâu " .. b .. ", không ghi " .. tostring(rel), 0) end
		local url = string.format("http://127.0.0.1:%d/cong/%s/%s%s", cong, ma_url(tap), b, opt.thu and "?thu=1" or "")
		local ma, than = http("POST", url, s)
		if ma ~= 200 then error(string.format("KIEM: cầu từ chối ghi cổng %s (%s): %s", b, tostring(ma), tostring(than)), 0) end
	end
	local ma = CHAY.chay(b, doc, opt, ghi, in_)
	in_("mã thoát " .. tostring(ma))
	return table.concat(dong, "\n")
end

return KIEM
