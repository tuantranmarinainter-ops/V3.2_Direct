--[[ T9 · phép thử dung_vai: chạy trong place có workspace.DI_VAI + ServerStorage.RX_DIEN_VIEN (place_phim Rửa xe).
  loadstring(game:GetService("HttpService"):GetAsync("http://127.0.0.1:8896/tools/v32di/direct/nap.luau"))()
  print(_G.DF_NAP("tools/v32di/thu/thu_dung_vai.luau")())   -- in "DAT ..." hoặc "HONG ..."
Lần chạy 09/12: 4 vai kiem <= 0,0005; bản hỏng 0,219 -> han_lai 32 mối -> 0,0005 DAT. ]]
return function()
	local V = _G.DF_NAP("tools/v32di/dung_vai.luau")
	local G = game.ServerStorage.RX_DIEN_VIEN
	local c = workspace.DI_VAI.No:Clone()
	c.Name = "No_thu"
	c.Parent = workspace
	for _, d in c:GetDescendants() do
		if d:IsA("BasePart") and d.Name:match("^Dai") then
			local w = d:FindFirstChildOfClass("WeldConstraint")
			w.Enabled = false
			d.CFrame = d.CFrame * CFrame.new(0, 0.15, 0.16)
			w.Enabled = true
		end
	end
	local truoc = V.kiem(c, G.No)
	local r = V.han_lai(c, G.No)
	local sau = V.kiem(c, G.No)
	c:Destroy()
	local dat = truoc > 0.1 and sau < 0.01 and #r.thieu == 0
	return ("%s truoc %.3f sau %.4f moi %d"):format(dat and "DAT" or "HONG", truoc, sau, r.so)
end
