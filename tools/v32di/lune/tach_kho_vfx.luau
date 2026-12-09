--!nonstrict
-- tach_kho_vfx.luau · V3.2_Di T26.4 · tách ModuleScript dưới ReplicatedStorage/KHO của .rbxlx ra <ra>/<Tên>.luau (phẳng, LF).
-- Chạy: lune run tools/v32di/lune/tach_kho_vfx.luau <rbxlx> <thư mục ra>
-- In 1 JSON: {"ok":true,"ten":[...theo thứ tự trong file...],"so_tep":N,"bo_qua":[...]} hoặc {"ok":false,"loi":"..."} (thoát 0).
-- Tên trùng: giữ bản đầu (ghi vào bo_qua). `p3_may` -> thêm `dieu_phoi` nếu chưa có module tên đó.
local fs = require("@lune/fs")
local roblox = require("@lune/roblox")
local serde = require("@lune/serde")
local process = require("@lune/process")

local function ra_json(t)
	print(serde.encode("json", t))
end
local function loi(msg)
	ra_json({ ok = false, loi = msg })
	process.exit(0)
end

local duong, thu_muc = process.args[1], process.args[2]
if not duong or not thu_muc then loi("thiếu đối số: <rbxlx> <thư mục ra>") end
local okd, data = pcall(fs.readFile, duong)
if not okd then loi("không đọc được file rbxlx: " .. duong) end
local okp, place = pcall(roblox.deserializePlace, data)
if not okp then loi("rbxlx không đọc được (" .. duong .. "): " .. tostring(place)) end

local kho
local rs = place:FindFirstChildOfClass("ReplicatedStorage")
if rs then kho = rs:FindFirstChild("KHO") end
if not kho then loi("rbxlx không có ReplicatedStorage/KHO: " .. duong) end

local ten, nguon, bo_qua = {}, {}, {}
for _, it in ipairs(kho:GetDescendants()) do
	if it.ClassName == "ModuleScript" then
		local n = it.Name
		if n == nil or n == "" then
			table.insert(bo_qua, "bỏ ModuleScript thiếu tên/Source: ''")
		elseif string.find(n, '[/\\:%*%?"<>|]') or string.find(n, "..", 1, true) then
			table.insert(bo_qua, "bỏ tên không hợp lệ làm tên tệp: '" .. n .. "'")
		elseif nguon[n] ~= nil then
			table.insert(bo_qua, "tên trùng '" .. n .. "': giữ bản đầu")
		else
			table.insert(ten, n)
			nguon[n] = it.Source or ""
		end
	end
end
if nguon["p3_may"] ~= nil and nguon["dieu_phoi"] == nil then
	table.insert(ten, "dieu_phoi")
	nguon["dieu_phoi"] = nguon["p3_may"]
end

fs.writeDir(thu_muc)
for _, n in ipairs(ten) do
	local s = nguon[n]:gsub("\r\n", "\n"):gsub("\r", "\n")
	fs.writeFile(thu_muc .. "/" .. n .. ".luau", s)
end
ra_json({ ok = true, ten = ten, so_tep = #ten, bo_qua = bo_qua })
