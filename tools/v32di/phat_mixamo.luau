--[[ V3.2_Di T4 · phat_mixamo.luau — phát clip Mixamo V4.2 (kho_<tập>.luau) qua DV.DT.tai như động tác Lua.
  local PM = _G.DF_NAP("tools/v32di/phat_mixamo.luau")
  local so_them = PM.dang_ky(DV.DT, kho_tbl)   -- kho_tbl = bảng kho_<tập>.luau trả về; tên trùng giữ bản cũ (NDT.dang_ky)
Định dạng kho: { [id] = { dur, lap, fps, nguon, khoa = {tên khoá...}, k = { {t, {giá trị theo khoa}} ... } } }
  Khung cách đều 1/fps. Giá trị là radian TUYỆT ĐỐI so với nghỉ R6 (Mixamo), nên GHI ĐÈ lên tư thế nền B
  (khoá B không có trong clip, ví dụ drop của GIA, giữ nguyên). Nội suy tuyến tính giữa 2 khung; t ngoài [0,dur] kẹp.
]]
local NDT = _G.DF_NAP("tools/v32di/dt/nap_dt.luau")
local M = {}

local function tao(clip)
	local khoa, k, fps = clip.khoa, clip.k, clip.fps
	local n = #k
	return {
		dur = clip.dur,
		f = function(t, B)
			local x = math.clamp(t * fps, 0, n - 1)
			local i = math.min(math.floor(x), n - 2)
			if i < 0 then i = 0 end
			local fr = x - i
			local a, b = k[i + 1][2], k[math.min(i + 2, n)][2]
			local o = table.clone(B)
			for j, ten in khoa do
				local va = a[j]
				o[ten] = va + (b[j] - va) * fr
			end
			return o
		end,
	}
end

function M.dang_ky(DT, kho)
	local bang, lap = {}, {}
	for id, clip in kho do
		bang[id] = tao(clip)
		if clip.lap then lap[id] = true end
	end
	local so_them = NDT.dang_ky(DT, bang, lap)
	return so_them
end

return M
