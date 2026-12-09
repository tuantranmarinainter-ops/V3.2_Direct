-- T9 Bóng bay · nạp lại shot.luau vào E + bóng; do = true thì chạy máy đo A/S/quét và trả chuỗi tóm tắt.
-- local N = _G.DF_NAP("tap_bong_bay_di/di/nap_lai.luau"); return N.chay(true)
local N = {}
function N.chay(do_)
	local goc = workspace.DI_tap_bong_bay_di
	local shot = _G.DF_NAP("tap_bong_bay_di/di/shot.luau")
	-- T10: mỗi lần nạp tạo E mới (DF_NAP không cache) để lấy dien.luau mới (DV.mat đã sửa)
	_G.DI_E = _G.DF_NAP("tools/v32di/phim_khung.luau")
	local E, vai = _G.DI_E, _G.BB.vai
	local vt = {} for k, p in shot.vi_tri do vt[k] = Vector3.new(p[1], p[2], p[3]) end
	E.nap(shot, { vai = vai, vi_tri = vt, kho = "tap_bong_bay_di/di/kho_tap_bong_bay_di.luau", tap = "tap_bong_bay_di" })
	local B = _G.DF_NAP("tap_bong_bay_di/di/bong.luau") B.nap(goc, shot, vai)
	_G.BB.shot, _G.BB.B = shot, B
	if not do_ then return "nap" end
	local A = _G.DF_NAP("tools/v32di/do_anim.luau") local S = _G.DF_NAP("tools/v32di/do_sang.luau")
	local r = {}
	for _, s in shot.shot do
		local _, d1 = pcall(A.do_shot, E, s, { tap = "tap_bong_bay_di" })
		local _, d2 = pcall(S.do_shot, E, s, { tap = "tap_bong_bay_di" })
		local _, d3 = pcall(A.quet, E, s, { tap = "tap_bong_bay_di" })
		local c = {}
		for _, L in { d1, d2, d3 } do
			if type(L) == "table" then for _, x in L do if type(x) == "table" and x.ma then
				local k = x.ma .. (x.muc or "") .. (x.muc == "C" and ("@" .. tostring(x.vai) .. string.format("%.1f", x.giay or 0)) or "")
				c[k] = (c[k] or 0) + 1
			end end end
		end
		local t = {} for k, v in c do table.insert(t, k .. "=" .. v) end
		table.insert(r, s.id .. " " .. table.concat(t, " "))
		task.wait()
	end
	return table.concat(r, "\n")
end
function N.chup(cong)
	local H = game:GetService("HttpService") local E, B = _G.DI_E, _G.BB.B
	local n = 0
	for _, s in _G.BB.shot.shot do for _, g in E.ds_mau(s) do
		E.dat(g) B.dat(g) task.wait(0.35)
		H:GetAsync(("http://127.0.0.1:%d/chup/%s_%.2f"):format(cong or 8895, s.id, g)) n += 1
	end end
	H:GetAsync(("http://127.0.0.1:%d/xong"):format(cong or 8895))
	return n
end
return N
