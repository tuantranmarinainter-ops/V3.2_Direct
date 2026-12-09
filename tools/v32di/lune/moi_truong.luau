--!nonstrict
-- moi_truong.luau · V3.2_Di T26.3 · môi trường giả Studio tối thiểu để chạy module Luau của V3.2_Di bằng lune.
--   local MT = require("./moi_truong"); MT.dung(thay)   -- thay = {[rel] = module giả} (tuỳ chọn)
-- Đặt: Vector3, CFrame (roblox lib), typeof, _G.DF_GET/DF_FNV/DF_NGUON/DF_NAP. Instance/game/workspace để nil (gọi là lỗi rõ).
-- Module nạp bằng luau.load với environment = bảng ENV (chứa thư viện chuẩn + các global trên + _G).
local fs = require("@lune/fs")
local luau = require("@lune/luau")
local roblox = require("@lune/roblox")

local M = {}

local ENV = {
	math = math, string = string, table = table, bit32 = bit32, os = os, utf8 = utf8, buffer = buffer,
	ipairs = ipairs, pairs = pairs, next = next, select = select, type = type, typeof = typeof,
	tonumber = tonumber, tostring = tostring, assert = assert, error = error, pcall = pcall, xpcall = xpcall,
	unpack = table.unpack, setmetatable = setmetatable, getmetatable = getmetatable, rawget = rawget,
	rawset = rawset, rawequal = rawequal, rawlen = rawlen, print = print, warn = warn, tick = os.clock,
	Vector3 = roblox.Vector3, CFrame = roblox.CFrame,
}
local G = {}
ENV._G = G
M.ENV = ENV

-- cùng thuật toán tools/v32di/direct/nap.luau
local function nhan(h)
	local lo, hi = h % 65536, math.floor(h / 65536)
	return (lo * 16777619 + ((hi * 16777619) % 65536) * 65536) % 4294967296
end
local function fnv(s)
	local h = 2166136261
	for i = 1, #s do h = nhan(bit32.bxor(h, string.byte(s, i))) end
	return string.format("%08x", h)
end

-- nạp mã nguồn (chuỗi) thành giá trị module trả về
function M.nap_src(src, ten)
	if src:sub(1, 3) == "\239\187\191" then src = src:sub(4) end
	local fn = luau.load(src, { debugName = ten or "?", environment = ENV, injectGlobals = false })
	return fn()
end

function M.dung(thay)
	thay = thay or {}
	local dem = {}
	G.DF_FNV = fnv
	G.DF_NGUON = {}
	G.DF_GET = function(rel)
		assert(not string.find(rel, "..", 1, true) and not string.find(rel, "^[/\\]") and not string.find(rel, "^%a:"), "DF_GET: rel phải nằm trong gốc kho: " .. rel)
		return fs.readFile(rel)
	end
	G.DF_NAP = function(rel)
		if thay[rel] ~= nil then return thay[rel] end
		if dem[rel] ~= nil then return dem[rel] end
		local src = G.DF_GET(rel)
		local kq = M.nap_src(src, rel)
		G.DF_NGUON[rel] = { fnv = fnv(src), dai = #src, luc = "lune" }
		dem[rel] = kq
		return kq
	end
	return G
end

return M
