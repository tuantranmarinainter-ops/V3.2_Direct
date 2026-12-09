--[[ Direct Foundation · nap.luau — nạp module qua HTTP và GHI LẠI bản đã nạp (băm FNV-1a 32 của đúng chuỗi mã Studio biên dịch).
Máy: python -m http.server 8896 --bind 127.0.0.1 --directory "<gốc repo hoặc worktree>"
Studio (execute_luau với nội dung file này, một lần mỗi phiên Studio):
  _G.DF_NAP("tools/v32di/direct/dien.luau")      -- require module, ghi _G.DF_NGUON[đường] = {fnv, dai, luc}
  _G.DF_NGUON                               -- bản đã nạp thật; quay.luau chép vào manifest
So với đĩa: python -I tools/v32di/direct/ghep.py fnv <file>  (cùng thuật toán). Khác nhau = Studio chưa chạy bản vừa sửa.
]]
local H = game:GetService("HttpService")
_G.DF_GOC = _G.DF_GOC or "http://127.0.0.1:8896/"
_G.DF_NGUON = _G.DF_NGUON or {}
-- nhân an toàn: (h * p) mod 2^32 với h < 2^32, p = 16777619 < 2^25 → h*p < 2^57 vượt 2^53, nên tách
local function nhan(h)
	local lo, hi = h % 65536, math.floor(h / 65536)
	return (lo * 16777619 + ((hi * 16777619) % 65536) * 65536) % 4294967296
end
local function fnv(s)
	local h = 2166136261
	for i = 1, #s do h = nhan(bit32.bxor(h, string.byte(s, i))) end
	return string.format("%08x", h)
end
_G.DF_FNV = fnv
_G.DF_GET = function(f) return H:GetAsync(_G.DF_GOC .. f:gsub(" ", "%%20") .. "?t=" .. os.clock(), true) end
_G.DF_NAP = function(f)
	local src = _G.DF_GET(f)
	local m = Instance.new("ModuleScript")
	m.Archivable = false
	m.Name = f:match("([^/]+)%.luau?$") or "DF"
	m.Source = src
	local kq = require(m)
	_G.DF_NGUON[f] = { fnv = fnv(src), dai = #src, luc = os.date("!%Y-%m-%dT%H:%M:%SZ") }
	return kq
end
return "DF_NAP sẵn: " .. _G.DF_GOC
