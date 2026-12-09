--!nonstrict
-- Chạy KIEM_CAU.chay thật qua cầu may_kho (cong=0 do test dựng). Dùng trong cây giả có KIEM_B2/KIEM_B5 giả.
--   lune run .../thu/thu_cau_ghi.luau <cổng> <khâu> <tập> [thu]
local net = require("@lune/net")
local process = require("@lune/process")
local KiemCau = require("../KIEM_CAU")
local a = process.args
local function http(pt, url, than)
	local r = net.request({ url = url, method = pt, body = than })
	return r.statusCode, r.body
end
local ok, kq = pcall(KiemCau.chay, a[2], a[3], { cong = tonumber(a[1]), http = http, thu = a[4] == "thu" })
print(ok and "OK" or "LOI")
print(tostring(kq))
