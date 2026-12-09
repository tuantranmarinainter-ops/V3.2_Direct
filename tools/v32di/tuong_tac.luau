--[[ V3.2_Di T11 · tuong_tac.luau — clip tương tác HAI vai, ghép theo mốc bàn tay chung (R6 không khuỷu: tay thẳng, dài cố định).
shot.tt = { { loai = "bat_tay"|"trao", a = "A", b = "B", tu = s, den = s, cao = hệ số (tuỳ chọn) }, ... }
  bat_tay : tay phải a + tay phải b gặp nhau ở điểm W trên đường nối hai thân, lắc nhẹ lên xuống.
  trao    : tay phải a giữ một đầu vật ở W; hai tay b giữ đầu kia (W + u*dai_vat, lệch ngang ±ngang_b).
Cách ghép: a đứng yên; W ngay trước vai phải a, |vai a - W| = dài tay a; b được dời ngang (vai phải đối vai phải / thân trên đường sách) rồi dọc trục a→b sao cho
mỗi tay b vừa đúng tầm tới điểm của nó (dời cả shot, không trượt giữa shot). Tay vào/ra êm trong vao_s.
Gọi từ phim_khung E.dat SAU khi đã đặt mọi người: TT.ap(s.tt, t, ds, DV) với ds[ten] = {m, S, vt, yaw, o}.
TT.do_cham(m1, n1, m2, n2) -> khoảng cách hai đầu tay (stud) cho phép thử. ]]
local TT = {}
local V, CF = Vector3.new, CFrame.new
local LEN = V(0, 1, 0)
TT.vao_s = .3
TT.dai_vat = 1.8 -- khoảng giữa tay a và hai tay b khi trao (lần 2: 1,3 làm sách 2,0 chọc vào thân b)
TT.ngang_b = .42

local function khop(m, n)
	local T = m:FindFirstChild("Torso", true)
	local j = T and T:FindFirstChild(n == "L" and "Left Shoulder" or "Right Shoulder")
	return T, j
end
function TT.vai_khop(m, n)
	local T, j = khop(m, n)
	return (T.CFrame * j.C0).Position
end
function TT.dau_tay(m, n)
	local a = m:FindFirstChild(n == "L" and "Left Arm" or "Right Arm", true)
	return (a.CFrame * CF(0, -a.Size.Y / 2 + .15, 0)).Position
end
function TT.dai_tay(m, n)
	return (TT.dau_tay(m, n) - TT.vai_khop(m, n)).Magnitude
end
function TT.do_cham(m1, n1, m2, n2)
	return (TT.dau_tay(m1, n1) - TT.dau_tay(m2, n2)).Magnitude
end
local function ss(x) x = math.clamp(x, 0, 1) return x * x * (3 - 2 * x) end
local function phang(v) return V(v.X, 0, v.Z) end

-- dời δ dọc u để vai J (của b, b ở phía +u so với P) vừa tầm L tới P: (J + uδ - P)·u = sqrt(L² - ngang² - dọc²)
local function doi_can(J, P, L, u, lat)
	local dl = (J - P):Dot(lat)
	local dy = J.Y - P.Y
	local g = math.sqrt(math.max(L * L - dl * dl - dy * dy, .04))
	return P:Dot(u) + g - J:Dot(u)
end

-- điểm đích có trọng số: w = 0 tay buông thẳng, w = 1 đúng điểm P
local function dich(J, P, L, w)
	local d = (P - J)
	if d.Magnitude < 1e-3 then return P end
	local huong = (-LEN):Lerp(d.Unit, w)
	return J + huong.Unit * L
end

function TT.mot(tt, t, ds, DV)
	local A, B = ds[tt.a], ds[tt.b]
	if not (A and B) then return nil, "thiếu vai " .. tostring(tt.a) .. "/" .. tostring(tt.b) end
	local ma, mb = A.m, B.m
	local ca, cb = ma.Torso.Position, mb.Torso.Position
	local u = phang(cb - ca)
	if u.Magnitude < .1 then return nil, "hai vai trùng chỗ" end
	u = u.Unit
	local lat = u:Cross(LEN).Unit
	local Ja = TT.vai_khop(ma, "R")
	local La = TT.dai_tay(ma, "R")
	-- W: ngay trước vai phải a (cùng lệch ngang la với vai), thấp hơn vai; tay a gần thẳng ra trước.
	-- (T11 lần 1 ép W vào giữa trục -> b phải đứng sát, hai thân cách 0,42 stud = chồng nhau.) Người thật bắt tay cũng đứng lệch vai phải - vai phải.
	local la = (Ja - ca):Dot(lat)
	local dy = -(tt.cao or .55) * La
	local f = math.sqrt(math.max(La * La - dy * dy, .04))
	local W = V(ca.X, Ja.Y + dy, ca.Z) + u * ((Ja - ca):Dot(u) + f) + lat * la
	-- dời ngang b: bắt tay -> vai phải b cùng lệch la; trao -> thân b nằm trên đường sách (lệch la)
	local ngang
	if tt.loai == "trao" then ngang = la - (cb - ca):Dot(lat)
	else ngang = la - (TT.vai_khop(mb, "R") - ca):Dot(lat) end
	local diem_b
	if tt.loai == "trao" then
		local Wb = W + u * TT.dai_vat
		-- lat hướng sang phải của a; b quay mặt lại nên phải của b = -lat: tay phải b ở phía -lat
		diem_b = { L = Wb + lat * TT.ngang_b, R = Wb - lat * TT.ngang_b }
	else
		diem_b = { R = W }
	end
	-- dời b dọc u cho vừa tầm (trung bình các tay), tính sau khi đã dời ngang
	local tong, so = 0, 0
	for n, P in diem_b do
		tong += doi_can(TT.vai_khop(mb, n) + lat * ngang, P, TT.dai_tay(mb, n), u, lat) so += 1
	end
	local doi = lat * ngang + u * (tong / so)
	local delta = (tong / so)
	-- trọng số tay: vào êm sau tu, ra êm trước den (nếu tt.ra)
	local w = ss((t - tt.tu) / TT.vao_s)
	if tt.ra then w = w * (1 - ss((t - (tt.den - TT.vao_s)) / TT.vao_s)) end
	if tt.loai == "bat_tay" and w > .99 then
		local lac = .12 * math.sin(2 * math.pi * 2.4 * (t - tt.tu - TT.vao_s))
		W = W + V(0, lac, 0)
		diem_b.R = W
	end
	-- đặt lại b (dời) rồi a; mỗi người nhìn đầu người kia
	-- T14: dời b và hướng nhìn cũng vào/ra êm theo w (trước: nhảy ở tu/den -> giật đầu, thân b trượt tức thì)
	doi = doi * w
	local vt_b = B.vt + doi
	local ob = table.clone(B.o or {})
	for n, P in diem_b do
		local Jb = TT.vai_khop(mb, n) + doi
		ob["h" .. n .. "w"] = dich(Jb, P, TT.dai_tay(mb, n), w)
	end
	ob.nhin = ma:FindFirstChild("Head", true)
	ob.nhin_w = w * (ob.nhin_w or 1)
	DV.dung(mb, B.S, vt_b, B.yaw, ob)
	local oa = table.clone(A.o or {})
	oa.hRw = dich(Ja, W, La, w)
	oa.nhin = mb:FindFirstChild("Head", true)
	oa.nhin_w = w * (oa.nhin_w or 1)
	DV.dung(ma, A.S, A.vt, A.yaw, oa)
	B.vt = vt_b
	return { W = W, delta = delta, ngang = ngang, w = w }
end

function TT.ap(ds_tt, t, ds, DV)
	local ra = {}
	for i, tt in ds_tt do
		if t >= tt.tu and t < tt.den then
			local r, loi = TT.mot(tt, t, ds, DV)
			ra[i] = r or { loi = loi }
		end
	end
	return ra
end

return TT
