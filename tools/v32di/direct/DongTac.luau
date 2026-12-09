-- BTV32_DongTac (MBH 29/11: +lay_vai ren_bua vo_chan ho_gap): động tác tính sẵn kiểu AnimTuTinh. D[ten] = {dur, f(t, B)}; B = tư thế gốc (đứng/già/ngồi/ngồi già). Nguồn: bao_test_v32/b5/DongTac.luau
-- 20 động tác chép từ tools/anim_tu_tinh/AnimTuTinh.luau (cùng số), 23 động tác ⚠ mới + ghi_chung. Thêm khoá IK: hL/hR (điểm bàn tay), vL/vR (trọng số), rod = {độ ngẩng, lệch trái}
local PI = math.pi
local V = Vector3.new
local M = {}
local function ss(x) x = math.clamp(x, 0, 1) local y = 1 - x return 1 - y * y * y end
local function k(t, ks)
	local n = #ks
	if t <= ks[1] then return ks[2] end
	for i = 1, n - 3, 2 do local a, b = ks[i], ks[i + 2] if t <= b then return ks[i + 1] + (ks[i + 3] - ks[i + 1]) * ss((t - a) / math.max(b - a, 1e-6)) end end
	return ks[n]
end
local function sn(t, chu, bien, pha) return bien * math.sin(2 * PI * (t / chu + (pha or 0))) end
local function nhip(t, moc, bien)
	local v = 0
	for _, t0 in moc do local x = t - t0
		if x >= 0 and x < .08 then v = math.max(v, bien * ss(x / .08)) elseif x >= .08 and x < .22 then v = math.max(v, bien * (1 - ss((x - .08) / .14))) end
	end
	return v
end
local function cong(a, b) local o = table.clone(a) for kk, v in b do if type(v) == "number" then o[kk] = (o[kk] or 0) + v else o[kk] = v end end return o end
local DUNG = { shL = .06, shR = .06, abL = .1, abR = .1, elL = .22, elR = .22, hipL = .03, hipR = .03, kneeL = .05, kneeR = .05, abdL = .04, abdR = .04 }
local GIA = cong(DUNG, { spine = .24, nod = -.18, hipL = .06, hipR = .06, kneeL = .12, kneeR = .12, elL = .18, elR = .18, drop = .03 })
local NGOI = { hipL = 1.55, hipR = 1.55, kneeL = 1.5, kneeR = 1.5, abdL = .1, abdR = .1, shL = .5, shR = .5, abL = .14, abR = .14, elL = .8, elR = .8, feL = -.3, feR = -.3, spine = .06 }
local NGOI_GIA = cong(NGOI, { spine = .24, nod = -.12 })
M.GOC = { dung = DUNG, gia = GIA, ngoi = NGOI, ngoi_gia = NGOI_GIA }
local function tho(t, chu, a) a = a or 1 return { spine = sn(t, chu, .012 * a), shL = sn(t, chu, .008 * a, .1), shR = sn(t, chu, .008 * a, .1), nod = sn(t, chu, -.006 * a, .15) } end
local function buoc(t, c, a, tl, tr)
	local p = 2 * PI * t / c
	local sL, sR = math.sin(p), math.sin(p + PI)
	local gL, gR = math.max(0, math.sin(p - PI / 2)), math.max(0, math.sin(p + PI / 2))
	local hl, hr = tl or 1, tr or 1
	return { hipL = a * sL, hipR = a * sR, kneeL = .12 + 1.7 * a * gL, kneeR = .12 + 1.7 * a * gR, shL = -.7 * a * sL * hl, shR = -.7 * a * sR * hr,
		elL = (.15 + .2 * a * math.max(0, -sL)) * hl, elR = (.15 + .2 * a * math.max(0, -sR)) * hr, pelvisTw = .08 * a * math.sin(p), spineTw = -.1 * a * math.sin(p),
		pelvisSide = .04 * math.sin(p), nod = .02 * math.cos(2 * p) }
end
-- T13 09/12: bước không trượt cho R6 (chân liền một khối, "gối" chỉ kéo chân ra sau nên KHÔNG nhấc gối khi đưa chân).
-- Chân trụ lùi THẲNG ĐỀU trong tỉ lệ r của chu kỳ (đứng yên trên đất khi thân tiến đều), chân đưa vòng nhanh về trước.
-- Clip dùng buoc2 khai `sai` = quãng thân đi mỗi chu kỳ (đo: tầm quét chân / r); phim_khung lấy pha theo quãng đi.
local function chan2(u, a, r)
	u = u % 1
	if u < r then return a - 2 * a * u / r end
	return -a + a * (1 - math.cos(PI * (u - r) / (1 - r)))
end
local function buoc2(t, c, a, r)
	local u = t / c
	local hL, hR = chan2(u, a, r), chan2(u + .5, a, r)
	local p = 2 * PI * u
	return { hipL = hL, hipR = hR, kneeL = .1, kneeR = .1, shL = -.7 * hL, shR = -.7 * hR, elL = .15, elR = .15,
		pelvisTw = .08 * a * math.sin(p), spineTw = -.1 * a * math.sin(p), pelvisSide = .04 * math.sin(p), nod = .02 * math.cos(2 * p) }
end
local D = {}
local function T(t, B, a) return cong(B, tho(t, 3.6, a or .5)) end
-- ===== 20 động tác có sẵn =====
D.sitting_idle = { dur = 3.6, f = function(t, B) return T(t, B, 1) end }
D.sitting_laughing = { dur = 1.2, f = function(t, B) local v = k(t, { 0, 0, .12, 1, .85, .8, 1.2, .35 }) local r = nhip(t, { .2, .42, .64 }, .07) * v
	return cong(B, { spine = -.2 * v + r, nod = -.28 * v + r * .8, shL = .12 * v + r, shR = .12 * v + r, elL = .2 * v, elR = .2 * v, tilt = .08 * v }) end }
D.sitting_talking = { dur = 2.2, f = function(t, B) local v = k(t, { 0, 0, .18, 1, 1.95, 1, 2.2, .4 }) local n = nhip(t, { .3, .75, 1.2, 1.65 }, 1)
	return cong(T(t, B), { shR = (.4 - .14 * n) * v, elR = (.75 - .3 * n) * v, feR = .6 * v, abR = .05 * v, spine = .08 * v, nod = (.1 * n - .03) * v }) end }
D.sitting_disbelief = { dur = .8, f = function(t, B) local v = k(t, { 0, 0, .1, 1.08, .22, 1, .8, 1 })
	return cong(B, { spine = -.22 * v, nod = -.28 * v, shL = .32 * v, shR = .32 * v, elL = .65 * v, elR = .65 * v, back = .05 * v }) end }
D.sitting_dazed = { dur = 4, f = function(t, B) local g = nhip(t, { 1.2, 2.6 }, 1)
	return cong(B, { spine = .32 - .08 * g, nod = .42 - .3 * g + k(t % 1.3, { 0, 0, 1.2, .08 }), tilt = .06, shL = -.12, shR = -.12, elL = -.35, elR = -.35 }) end }
D.dizzy_idle = { dur = 3, f = function(t, B) local s = k(t, { 0, 0, .35, 1, 1.1, 1, 1.45, -1, 2.3, -1, 2.65, 0, 3, 0 })
	return cong(B, { pelvisSide = .08 * s, spineSide = -.06 * s, nod = .14 + .06 * math.abs(s), tilt = .1 * s, abL = .18 + .1 * math.max(0, -s), abR = .18 + .1 * math.max(0, s), kneeL = .06 + .12 * math.max(0, s), kneeR = .06 + .12 * math.max(0, -s) }) end }
D.injured_stumble_idle = { dur = .7, f = function(t, B) local v = k(t, { 0, 0, .12, 1.1, .3, 1, .7, .4 })
	return cong(B, { spine = .3 * v, pelvis = .1 * v, kneeL = .55 * v, hipL = .32 * v, kneeR = .15 * v, shR = .8 * v, abR = .3 * v, elR = .3 * v, shL = .3 * v, nod = -.22 * v, pelvisSide = .06 * v }) end }
D.standing_idle = { dur = 3.6, f = function(t, B) return T(t, B, 1) end }
D.hands_forward_gesture = { dur = .7, f = function(t, B) local v = k(t, { 0, 0, .18, 1.06, .3, 1, .7, 1 }) local ve = k(t - .04, { 0, 0, .18, 1, .7, 1 })
	return cong(T(t, B), { shL = 1.05 * v, shR = 1.05 * v, abL = -.12 * v, abR = -.12 * v, elL = .35 * ve, elR = .35 * ve, feL = -.9 * ve, feR = -.9 * ve, spine = .12 * v, nod = .18 * v }) end }
D.thoughtful_head_shake = { dur = .8, f = function(t, B) return cong(T(t, B), { turn = k(t, { 0, 0, .1, .3, .26, -.3, .42, .26, .58, -.2, .72, 0 }), nod = k(t, { 0, 0, .1, .12, .72, .12, .8, .04 }), spine = .04 }) end }
D.thoughtful_head_nod = { dur = .8, f = function(t, B) return cong(T(t, B), { nod = .06 + nhip(t, { .15, .45 }, .2), tilt = k(t, { 0, 0, .12, .1, .8, .1 }) }) end }
D.hard_head_nod = { dur = .7, f = function(t, B) return cong(T(t, B), { nod = k(t, { 0, 0, .1, -.12, .2, .5, .45, .4, .7, .05 }), spine = k(t, { 0, 0, .2, .1, .7, .02 }) }) end }
D.head_nod_yes = { dur = 1.2, f = function(t, B) return cong(T(t, B), { nod = nhip(t, { .1, .45, .8 }, .24) }) end }
D.thinking = { dur = .65, f = function(t, B) local v = k(t, { 0, 0, .2, 1, .65, 1 }) local ve = k(t - .05, { 0, 0, .2, 1, .65, 1 })
	return cong(T(t, B), { shR = .75 * v, abR = -.3 * v, twR = .2 * v, elR = 2 * ve, feR = .5 * ve, shL = .4 * v, elL = 1.2 * ve, abL = -.2 * v, nod = -.18 * v, tilt = -.1 * v, turn = .12 * v }) end }
D.step_backward = { dur = .7, f = function(t, B) local c = k(t, { 0, 0, .15, 1, .45, 1, .7, 0 })
	return cong(B, { hipR = -.38 * c, kneeR = .45 * c, hipL = .1 * c, kneeL = .12 * c, spine = -.1 * c, dz = -k(t, { 0, 0, .2, .5, .7, .5 }), shL = .18 * c, shR = -.1 * c, nod = -.08 * c }) end }
D.walk = { dur = .9, sai = 2.72, f = function(t, B) return cong(B, buoc2(t, .9, .42, .6)) end }
D.nervously_look_around = { dur = .9, f = function(t, B) return cong(T(t, B), { turn = k(t, { 0, 0, .1, .55, .4, .55, .5, -.5, .8, -.5, .9, -.3 }), spineTw = k(t, { 0, 0, .1, .12, .4, .12, .5, -.1, .9, -.05 }), shL = .35, shR = .35, abL = -.15, abR = -.15, elL = 1, elR = 1, nod = .06 }) end }
D.acknowledging = { dur = 1.8, f = function(t, B) return cong(T(t, B), { nod = nhip(t, { .2, 1.1 }, .14), shR = .28, elR = .9, feR = .8, tilt = .04 }) end }
D.looking_around = { dur = 4, f = function(t, B) return cong(T(t, B), { turn = k(t, { 0, 0, .25, .5, 1.2, .5, 1.45, 0, 2.2, 0, 2.45, -.5, 3.5, -.5, 3.8, 0, 4, 0 }), spineTw = k(t, { 0, 0, .3, .1, 1.2, .1, 1.5, 0, 2.2, 0, 2.5, -.1, 3.5, -.1, 3.85, 0 }) }) end }
D.lying_down = { dur = 2, nam = true, f = function(t, B) return cong(B, { anchorRx = 1.52, kneeL = .5, hipL = .35 + sn(t, .8, .1), kneeR = .2, hipR = .1 - sn(t, .8, .1), abL = .5, abR = .4, shL = .5 + sn(t, .7, .2), shR = .5 - sn(t, .7, .2) }) end }
-- ===== động tác ⚠ mới =====
-- cầm cần một tay (phải): cần chếch lên trước, tay trái buông; thế đợi
local function mot(p, e, az) return { hR = p, rod = { e, az or .1 } } end
D.cam_can = { dur = 2.4, f = function(t, B) local d = sn(t, 2.4, .03) return cong(T(t, B), cong(mot(V(-1.25, -.75 + d, 1.05), .55 + d, .08), { spine = .04, nod = .06, shL = .12 })) end }
D.vac_can = { dur = .9, f = function(t, B) return cong(cong(B, buoc(t, .9, .42, 1, 0)), { hR = V(-1.3, -.75, .75), rod = { 1.05, -.1 } }) end } -- đi vác cần (walk + cam_can)
-- hai tay ghì: đứng nghiêng (vai trái ra trước), ngả sau, gối khuỵu, rung tay; B ngồi thì không đổi chân
local function ghi(t, B, luc, e, ngoi)
	local r = sn(t, .16, .035) * luc + sn(t, .11, .015) * luc
	-- R6 tay thẳng: hai bàn tay chụm giữa ngực, cần kẹp giữa
	local o = { yaw = -.12, spineTw = -.1, turn = .2, spine = -.12 - .18 * luc + r, spineSide = .04 * luc, nod = .12 * luc - r,
		hR = V(-.46, -.42 + r, 1.2), hL = V(.46, -.42 + r, 1.2), rod = { e + r, .05, V(.46, 0, .05) } }
	if not ngoi then o.hipL = .3 + .25 * luc o.kneeL = .1 + .16 * luc o.abdL = .12 o.hipR = -.02 + .18 * luc o.kneeR = .2 + .55 * luc o.abdR = .16 end
	return cong(B, o)
end
D.ghi_can = { dur = 1.6, f = function(t, B) return ghi(t, B, k(t, { 0, .25, .25, 1, .8, .75, 1.1, 1.05, 1.6, .9 }), k(t, { 0, .6, .25, .42, .8, .5, 1.1, .36, 1.6, .45 }), (B.hipL or 0) > 1) end }
-- kéo lên: lấy đà chúi 0,18 s -> giật ngửa 0,16 s, cần dựng, giữ
D.keo_len = { dur = 1.3, f = function(t, B) local ng = (B.hipL or 0) > 1 local v = k(t, { 0, 0, .18, 0, .36, 1.08, .5, 1, 1.3, 1 }) local da = k(t, { 0, 0, .18, 1, .3, 0, 1.3, 0 })
	local o = { yaw = -.12, spineTw = -.1, turn = .2, spine = .1 + .25 * da - .34 * v, nod = .06 - .3 * v, hR = V(-.46, -.85 + 1.05 * v, 1.15), hL = V(.46, -.85 + 1.05 * v, 1.15), rod = { .4 + .85 * v, .05, V(.46, 0, .05) } }
	if not ng then o.hipL = .35 * da + .1 o.kneeL = .5 * da o.hipR = -.05 o.kneeR = .4 * da + .06 o.abdL = .1 o.abdR = .14 end
	return cong(B, o) end }
-- Gà đứng phải sát bố, hai tay với sang trái giữ cán cần của bố
D.ghi_chung = { dur = 1.6, f = function(t, B) local r = sn(t, .16, .03) return cong(B, { yaw = .55, spineTw = .3, turn = -.5, spine = -.12 + r, nod = -.1, hipL = .3, kneeL = .25, hipR = .12, kneeR = .5, abdL = .12, abdR = .14, hR = V(-.55, .05 + r, 1.15), hL = V(.6, -.05 + r, 1.15) }) end }
D.cuoi_dung = { dur = 1.4, f = function(t, B) local v = k(t, { 0, 0, .14, 1, 1.1, .9, 1.4, .5 }) local r = nhip(t, { .2, .44, .68, .92 }, .08) * v
	return cong(B, { spine = -.16 * v + r * 1.6, nod = -.22 * v + r, tilt = .08 * v, hR = V(-1.1, -.1 + r, 1.2), vR = v, hL = V(.7, -1.05 + r, .78), vL = v, kneeL = .12 * v, kneeR = .12 * v }) end }
D.treo_len = { dur = 1.4, f = function(t, B) local v = k(t, { 0, 0, .3, 1, .95, 1, 1.4, .1 }) return cong(T(t, B), { hR = V(-1.0, .95, .95), vR = v, nod = -.34 * v, spine = -.05 * v, shL = .1 }) end }
D.cao_rau = { dur = 1.2, f = function(t, B) local s = math.abs((t / .6) % 1 * 2 - 1) return cong(T(t, B), { hL = V(1.0, -.55, 1.1), hR = V(-.75, -.2 - .45 * ss(s), 1.15), nod = .26, spine = .12 }) end }
D.hat_cam = { dur = 1, f = function(t, B) local v = k(t, { 0, 0, .12, 1.1, .25, 1, .8, 1, 1, .6 }) return cong(T(t, B), { nod = -.34 * v, tilt = .08 * v, spine = -.06 * v, hL = V(1.62, -1.0, .35), vL = v, hR = V(-1.62, -1.0, .35), vR = v, rod = nil }) end }
D.keo_balo = { dur = 1.6, f = function(t, B) local v = k(t, { 0, 0, .2, 1, 1.6, 1 }) local y = nhip(t, { .35, .9 }, .16) return cong(T(t, B), { hL = V(1.05, -.3 - y, .85), vL = v, hR = V(-1.05, -.3 - y, .85), vR = v, nod = .2 * v + y * .3, spine = .06 * v, kneeL = .05, pelvisTw = sn(t, 1.6, .03) }) end }
D.ngu_gat = { dur = 3, f = function(t, B) local g = nhip(t, { 1.15, 2.5 }, 1) local u = k(t % 1.35, { 0, .1, 1.1, .5, 1.3, .52 }) return cong(T(t, B, 1.4), { nod = u - .35 * g, spine = .1 + .3 * u - .1 * g, tilt = .1, shL = -.05, shR = -.05 }) end }
D.nhay_lui = { dur = .9, f = function(t, B) local b = math.clamp((t - .08) / .34, 0, 1) local v = k(t, { 0, 0, .12, 1, .5, 1, .9, .55 })
	return cong(B, { dy = .95 * 4 * b * (1 - b), dz = -1.3 * b, spine = -.18 * v, nod = -.12 * v, hL = V(1.7, .25, .9), vL = v, hR = V(-1.7, .25, .9), vR = v, kneeL = .7 * 4 * b * (1 - b) + .2 * v, kneeR = .9 * 4 * b * (1 - b) + .15 * v, hipL = .5 * 4 * b * (1 - b) + .1 * v, hipR = .5 * 4 * b * (1 - b) + .05 * v }) end }
D.dong_cua = { dur = .7, f = function(t, B) local v = k(t, { 0, 0, .1, 1, .7, .7 }) local d = k(t, { 0, 0, .12, 0, .26, 1, .7, 1 }) return cong(B, { hR = V(-1.5 + .7 * d, -.1, 1.25 - .2 * d), vR = v, spineTw = -.25 + .5 * d, spine = .1 + .1 * d, hipL = .2 * d, kneeL = .15, nod = .1 }) end }
D.chay = { dur = .7, sai = 4.25, f = function(t, B) local o = cong(B, buoc2(t, .7, .5, .45)) return cong(o, { spine = .22, nod = -.12, elL = 1.1, elR = 1.1, abL = .05, abR = .05, dy = .12 * math.abs(math.sin(2 * PI * t / .5)) }) end }
D.chay_hoang = { dur = .7, f = function(t, B) local o = D.chay.f(t, B) local s = sn(t, .25, .15) o.hL = V(1.6, .7 + s, .6) o.hR = V(-1.6, .7 - s, .6) return o end }
D.loi_tay = { dur = .7, f = function(t, B) return cong(cong(B, buoc(t, .7, .5, .6, 0)), { spine = .28, nod = -.05, spineTw = -.35, turn = .2, hR = V(-1.75, -.75, -.85) }) end }
D.dan_giay = { dur = 1.2, f = function(t, B) local v = k(t, { 0, 0, .18, 1, 1.2, 1 }) local y = nhip(t, { .3, .62 }, .18) return cong(T(t, B), { hL = V(.65, .35, 1.0 + y), vL = v, hR = V(-.65, .35, 1.0 + y), vR = v, nod = -.1, spine = .05 + y * .3 }) end }
D.bam_khoa = { dur = 1.6, f = function(t, B) local v = k(t, { 0, 0, .2, 1, 1.6, 1 }) local y = nhip(t, { .4, .8 }, .1) return cong(T(t, B), { hL = V(.62, -.62, 1.08), vL = v, hR = V(-.62, -.62 + y, 1.08), vR = v, nod = .36 * v, spine = .14 * v }) end }
D.mo_khoa = { dur = 1.8, f = function(t, B) local v = k(t, { 0, 0, .25, 1, 1.8, 1 }) local ke = k(t, { 0, 0, 1.05, 0, 1.4, 1, 1.8, 1 }) local y = sn(t, .3, .04)
	return cong(T(t, B), { hL = V(.62 + .5 * ke, -.4, 1.1 - .2 * ke), vL = v, hR = V(-.62 - .6 * ke, -.4 + y * (1 - ke), 1.1 - .35 * ke), vR = v, nod = .3 - .2 * ke, spine = .14 - .12 * ke, kneeL = .3, kneeR = .3, hipL = .2, hipR = .2 }) end }
D.ngui = { dur = 1.6, f = function(t, B) local v = k(t, { 0, 0, .25, 1, 1.6, 1 }) local y = nhip(t, { .5, .8, 1.1 }, .06) return cong(T(t, B), { hL = V(.6, .3 + y, 1.08), vL = v, hR = V(-.6, .3 + y, 1.08), vR = v, nod = .26 * v - y, spine = -.04 - y }) end }
D.om_hu = { dur = .9, f = function(t, B) return cong(cong(B, buoc(t, .9, .32, 0, 0)), { hL = V(.6, -.55, 1.08), hR = V(-.6, -.55, 1.08), spine = .08, nod = .04 }) end }
D.tha_moi = { dur = 1.6, f = function(t, B) local v = k(t, { 0, 0, .3, 1, 1, 1, 1.4, .12, 1.6, .05 }) local th = k(t, { 0, 0, .55, 0, .65, 1, 1.6, 1 })
	return cong(B, { hipL = 1.0 * v, kneeL = 1.25 * v, hipR = .75 * v, kneeR = 1.35 * v, spine = .4 * v, pelvis = .15 * v, nod = .2 * v, hR = V(-.9, -1.1 + .15 * th, 1.15), vR = v, hL = V(1.1, -1.1, .9), vL = v }) end }
D.het = { dur = 1, f = function(t, B) local v = k(t, { 0, 0, .14, 1, .85, 1, 1, .6 }) local r = sn(t, .12, .012) return cong(B, { spine = .16 * v + r, nod = -.3 * v, hL = V(.78, .55, .95), vL = v, hR = V(-.78, .55, .95), vR = v, hipR = -.12 * v, hipL = .2 * v, kneeL = .2 * v }) end }
D.het_can = { dur = 1, f = function(t, B) local v = k(t, { 0, 0, .14, 1, .85, 1, 1, .8 }) local r = sn(t, .12, .012) return cong(B, { spine = .1 * v + r, nod = -.22 * v, hL = V(1.15, .45, 1.05), vL = v, hR = V(-1.2, -.6, 1.1), rod = { .55, .1 }, hipL = .2, kneeL = .2, hipR = -.1 }) end }
-- bị kéo trượt: ngả sau, hai gót bám, người trượt tới 1,6 stud/s
D.truot = { dur = 1.4, f = function(t, B) local r = sn(t, .13, .03) return cong(B, { yaw = -.1, spineTw = -.08, turn = .15, pelvis = -.22, spine = -.12 + r, nod = .2, hipL = .62, kneeL = .12, hipR = .4, kneeR = .3, abdL = .14, abdR = .14, hR = V(-.46, -.1 + r, 1.28), hL = V(.46, -.1 + r, 1.28), rod = { .12 + r, .05, V(.46, 0, .05) }, dz = 1.6 * t }) end }
D.khoc_thet = { dur = 1.2, f = function(t, B) local v = k(t, { 0, 0, .15, 1, 1.2, 1 }) local r = sn(t, .14, .03) return cong(B, { nod = -.42 * v + r, spine = -.1 * v + r, shL = -.15, shR = -.15, abL = .35 * v, abR = .35 * v, elL = .5 * v, elR = .5 * v, kneeL = .15 + r, kneeR = .15 - r, tilt = r * 2 }) end }
-- bò lên bờ: quỳ chống hai tay, hai tay thay nhau với tới
D.bo_len = { dur = 1.4, quy = true, f = function(t, B) local p = sn(t, 1.4, 1) return cong(B, { quy = 1, pelvis = 1.05, spine = .12, nod = -.65, hipL = 1.1 + .2 * p, kneeL = 1.45, hipR = 1.1 - .2 * p, kneeR = 1.45, shL = 1.15 + .35 * p, shR = 1.15 - .35 * p, elL = .15, elR = .15, dz = .25 * t }) end }
-- ===== Rửa siêu xe (28/11, I.1.1.1 B5): 3 động tác ⚠ chính của 1F =====
-- chi_tay (câu 2, 7, 9, 23, 34): tay phải duỗi thẳng tới trước hơi cao, tay trái chống hông, ngửa nhẹ (khinh)
D.chi_tay = { dur = 1.2, f = function(t, B) local v = k(t, { 0, 0, .25, 1, 1.2, 1 }) local g = nhip(t, { .5, .85 }, .05)
	return cong(T(t, B), { hR = V(-1.25, .12 + g, 1.45), vR = v, hL = V(1.72, -1.12, .05), vL = v, spine = -.06 * v, nod = -.08 * v, turn = -.06 * v }) end }
-- che_mieng_cuoi (câu 3): tay phải che miệng, vai rung nhẹ, hơi nghiêng đầu
D.che_mieng_cuoi = { dur = 1.4, f = function(t, B) local v = k(t, { 0, 0, .25, 1, 1.4, 1 }) local r = nhip(t, { .35, .6, .85, 1.1 }, .05) * v
	return cong(T(t, B), { hR = V(-.18, .42, .62), vR = v, spine = .08 * v + r, nod = .06 * v + r * .6, shL = r, shR = r, tilt = .08 * v, elL = .3 * v }) end }
-- lau_xe (câu 1, 5): cúi người, tay phải xoa vòng tròn ngang thắt lưng phía trước, 2 vòng/s
D.lau_xe = { dur = 1, f = function(t, B) local v = math.min(1, t / .25) local p = 2 * PI * t * 2
	return cong(T(t, B), { hR = V(-1.05 + .22 * math.cos(p), -.95 + .16 * math.sin(p), 1.05), vR = v, spine = .32 * v, nod = .28 * v, hipL = .05 * v, hipR = .05 * v, kneeL = .1 * v, kneeR = .1 * v }) end }
-- ===== 5F làm lại (28/11, A.1.6): anim mới cho mọi ⚠ còn lại của 1F (tay R6 thẳng: hL/hR = hướng tay, gốc = đỉnh thân, x+ = trái nhân vật, z+ = trước mặt) =====
local function giu(t, a) return k(t, { 0, 0, a or .25, 1, 99, 1 }) end
-- bam_chia (c28): giơ chìa khoá về phía xe, ngón bấm 2 nhịp
D.bam_chia = { dur = 1.2, f = function(t, B) local v = giu(t) local y = nhip(t, { .5, .85 }, .06)
	return cong(T(t, B), { hR = V(-1.15, .02 - y, 1.45), vR = v, turn = -.08 * v, nod = -.04 * v, spine = -.03 * v }) end }
-- bung_tay (c12, c40): giơ tay phải ngang vai, búng 1 cái, hất cằm
D.bung_tay = { dur = 1, f = function(t, B) local v = giu(t, .2) local y = nhip(t, { .45 }, .14)
	return cong(T(t, B), { hR = V(-1.05, .32 + y, 1.1), vR = v, nod = -.1 * v - y * .4, tilt = .05 * v, spine = -.05 * v }) end }
-- chap_tay (c42): chắp hai tay trước ngực, hơi cúi, nhún nhẹ (xin)
D.chap_tay = { dur = 1.6, f = function(t, B) local v = giu(t, .3) local y = nhip(t, { .6, 1.1 }, .05)
	return cong(T(t, B), { hL = V(.12, -.25 + y, .95), vL = v, hR = V(-.12, -.25 + y, .95), vR = v, nod = .12 * v + y, spine = .1 * v, tilt = .06 * v }) end }
-- chi_nguc (c7, c35): tay phải chỉ vào ngực mình, ưỡn ngực
D.chi_nguc = { dur = 1, f = function(t, B) local v = giu(t) local y = nhip(t, { .45, .75 }, .05)
	return cong(T(t, B), { hR = V(.15, -.45 - y, .62), vR = v, spine = -.1 * v, nod = -.12 * v }) end }
-- cui_nhin_vai (c24): quay đầu sang vai trái, cúi nhìn vết dầu
D.cui_nhin_vai = { dur = 1.2, f = function(t, B) local v = giu(t, .35)
	return cong(T(t, B), { turn = .62 * v, nod = .42 * v, tilt = .14 * v, spineTw = .1 * v, shL = .1 * v }) end }
-- cuoi_ngua_dung (c6): ngửa người cười, hai tay ôm bụng, rung
D.cuoi_ngua_dung = { dur = 1.2, f = function(t, B) local v = k(t, { 0, 0, .15, 1, 1.2, 1 }) local r = nhip(t, { .2, .45, .7, .95 }, .07) * v
	return cong(T(t, B), { spine = -.24 * v + r, nod = -.42 * v + r, hL = V(.5, -.95 + r, .82), vL = v, hR = V(-.5, -.95 + r, .82), vR = v, kneeL = .1 * v, kneeR = .1 * v }) end }
-- dat_tay_noc_xe (c15): tay phải đặt lên nóc xe bên cạnh, nghiêng người tựa
D.dat_tay_noc_xe = { dur = 1, f = function(t, B) local v = giu(t, .3)
	return cong(T(t, B), { hR = V(-1.7, -.25, .75), vR = v, spine = .06 * v, tilt = -.06 * v, turn = -.1 * v, hipR = .04 * v }) end }
-- day_xo (c39): khom, hai tay đẩy xô thấp ra trước
D.day_xo = { dur = 1, f = function(t, B) local v = giu(t, .3) local d = k(t, { 0, 0, .4, 0, .75, 1, 1, 1 })
	return cong(T(t, B), { hL = V(.55, -1.25, 1.1 + .4 * d), vL = v, hR = V(-.55, -1.25, 1.1 + .4 * d), vR = v, spine = .36 * v, nod = .15 * v, kneeL = .2 * v, kneeR = .2 * v, hipL = .12 * v, hipR = .12 * v }) end }
-- gai_dau (c38): gãi đầu sau gáy, ngượng
D.gai_dau = { dur = 1, f = function(t, B) local v = math.min(1, t / .25) local g = sn(t, .25, .08)
	return cong(T(t, B), { hR = V(-.55, 1.35 + g, -.05), vR = v, tilt = .14 * v, nod = .08 * v, spine = .04 * v }) end }
-- gio_hai_ngon (c44): giơ tay phải cao ngang mặt (hai ngón), nghiêng đầu
D.gio_hai_ngon = { dur = 1, f = function(t, B) local v = giu(t, .25)
	return cong(T(t, B), { hR = V(-1.15, 1.05, .75), vR = v, tilt = -.1 * v, nod = -.05 * v }) end }
-- gio_tien (c11): giơ tờ tiền ra trước, vẫy nhẹ
D.gio_tien = { dur = 1.2, f = function(t, B) local v = giu(t, .25) local y = sn(t, .4, .05) * v
	return cong(T(t, B), { hR = V(-1.05, .45 + y, 1.25), vR = v, nod = -.08 * v, spine = -.05 * v }) end }
-- keo_tay (c19): với tay trái kéo tay người bên cạnh, ngả người về sau
D.keo_tay = { dur = 1.2, f = function(t, B) local v = giu(t, .2) local ke = k(t, { 0, 0, .35, 0, .8, 1, 1.2, 1 })
	return cong(T(t, B), { hL = V(1.3 + .2 * ke, -.55, 1.35 - .7 * ke), vL = v, spine = -.12 * ke, turn = .2 * v, spineTw = .15 * v, hipL = -.08 * ke }) end }
-- khoanh_tay (c27): khoanh tay trước ngực, ngửa cằm
D.khoanh_tay = { dur = 1, f = function(t, B) local v = giu(t, .3)
	return cong(T(t, B), { hR = V(.7, -.75, .62), vR = v, hL = V(-.7, -.68, .58), vL = v, nod = -.1 * v, spine = -.05 * v }) end }
-- nghieng_dau (c8): thinking (tay chống cằm) + nghiêng đầu
D.nghieng_dau = { dur = .8, f = function(t, B) return cong(D.thinking.f(math.min(t, .65), B), { tilt = .24 * giu(t, .3) }) end }
-- om_xo (c39–41, 47, 48): ôm xô trước bụng (đứng hoặc đi)
D.om_xo = { dur = 3.6, f = function(t, B) return cong(T(t, B), { hL = V(.72, -.85, 1.0), hR = V(-.72, -.85, 1.0), spine = .05, nod = .14 }) end }
-- tay_vao_tui (c15, c27): tay phải đút túi quần (tay sát hông, hơi ra sau)
D.tay_vao_tui = { dur = .8, f = function(t, B) local v = giu(t, .3)
	return cong(T(t, B), { hR = V(-1.25, -2.0, .05), vR = v, tilt = -.04 * v, hipR = -.03 * v }) end }
-- vat_khan (c36): vắt khăn lên vai phải (tay từ trước vung lên vai)
D.vat_khan = { dur = 1, f = function(t, B) local v = giu(t, .15) local u = k(t, { 0, 0, .2, 0, .55, 1, 1, 1 })
	return cong(T(t, B), { hR = V(-1.0 + .45 * u, -.3 + .95 * u, 1.1 - 1.2 * u), vR = v, turn = -.1 * u, nod = -.06 * u }) end }
-- vo_vai (c21): vỗ vai người trước mặt 2 cái
D.vo_vai = { dur = 1.2, f = function(t, B) local v = giu(t, .25) local y = nhip(t, { .45, .8 }, .12)
	return cong(T(t, B), { hR = V(-.45, .32 - y, 1.5), vR = v, spine = .06 * v, nod = .02 * v }) end }
-- xua_tay (c20): xua tay phải qua lại trước ngực
D.xua_tay = { dur = .8, f = function(t, B) local v = math.min(1, t / .2) local x = sn(t, .4, .4)
	return cong(T(t, B), { hR = V(-.9 + x, .05, 1.2), vR = v, spine = -.06 * v, nod = .05 * v, turn = .08 * v }) end }
-- ===== MBH 5F (29/11, Ma bắt hồn): 4 động tác ⚠ của B1 làm anim mới =====
D.lay_vai = { dur = 1.2, f = function(t, B) local v = k(t, { 0, 0, .2, 1, 1.2, 1 }) local l = sn(t, .4, .1) * v return cong(T(t, B), { spine = .38 * v, nod = .22 * v, hL = V(.45, -1.05 + l * .4, 1.35 + l), vL = v, hR = V(-.35, -1.0 + l * .4, 1.4 + l), vR = v }) end }
D.ren_bua = { dur = .5, f = function(t, B) local x = k(t, { 0, 0, .22, 1, .3, 0, .5, 0 }) return cong(T(t, B), { spine = .22, nod = .3, hL = V(.55, -.95, 1.05), vL = 1, hR = V(-.85, -.95 + 1.6 * x, 1.05 - .2 * x), vR = 1, pelvisTw = -.04 * x }) end }
D.vo_chan = { dur = 1.2, f = function(t, B) local n = nhip(t, { .15, .55, .95 }, 1) return cong(T(t, B), { spine = .28, nod = .3, hR = V(-.25, -1.15 + .35 * n, 1.25), vR = 1, shL = .1 }) end }
D.ho_gap = { dur = 1.2, f = function(t, B) local n = nhip(t, { .1, .4, .7 }, 1) return cong(T(t, B), { spine = .42 + .16 * n, nod = .25 + .2 * n, kneeL = .12, kneeR = .12, hR = V(-.2, -.3, .95), vR = 1, hL = V(.45, -1.1, .75), vL = .8, pelvis = .05 * n }) end }
M.D = D
-- chuỗi động tác: ds = {{ten, tu}, ...}; trả tư thế tại giây t (lặp động tác nền, chuyển 0,15 s)
local LAP = {} for w in ("om_xo gai_dau xua_tay cuoi_ngua_dung lau_xe che_mieng_cuoi sitting_idle standing_idle cam_can vac_can walk chay chay_hoang loi_tay om_hu dizzy_idle looking_around lying_down sitting_dazed ghi_can ghi_chung cao_rau sitting_talking ngu_gat cuoi_dung bo_len khoc_thet nervously_look_around sitting_laughing keo_balo lay_vai ren_bua vo_chan ho_gap"):gmatch("%S+") do LAP[w] = true end
M.LAP = LAP
local function mot1(ten, t, B) local d = D[ten] return d.f(LAP[ten] and (t % d.dur) or math.min(t, d.dur), B) end
local SO0 = {}
function M.tron(a, b, x)
	local o = {}
	for kk in b do o[kk] = b[kk] end
	for kk, va in a do local vb = b[kk]
		if type(va) == "number" then o[kk] = va + ((vb or 0) - va) * x
		elseif typeof(va) == "Vector3" then if vb then o[kk] = va:Lerp(vb, x) else o[kk] = va o["v" .. kk:sub(2)] = (a["v" .. kk:sub(2)] or 1) * (1 - x) end end
	end
	for kk, vb in b do if type(vb) == "number" and a[kk] == nil and kk:sub(1, 1) ~= "v" then o[kk] = vb * x elseif typeof(vb) == "Vector3" and not a[kk] then o["v" .. kk:sub(2)] = (b["v" .. kk:sub(2)] or 1) * x end end
	if a.rod and b.rod then o.rod = { a.rod[1] + (b.rod[1] - a.rod[1]) * x, a.rod[2] + (b.rod[2] - a.rod[2]) * x, b.rod[3] or a.rod[3] } end
	return o
end
function M.tai(ds, t, B)
	local i = 1 for j = 2, #ds do if t >= ds[j][2] then i = j end end
	local S = mot1(ds[i][1], t - ds[i][2], B)
	-- T14: trộn chuyển clip .35 s, smoothstep (vào/ra êm; trước .15 s ease-out bắt đầu gắt -> giật ở khung đầu)
	local TR = M.TRON_S or .35
	if i > 1 and t - ds[i][2] < TR then local tr = ds[i - 1] local x = math.clamp((t - ds[i][2]) / TR, 0, 1) S = M.tron(mot1(tr[1], t - tr[2], B), S, x * x * (3 - 2 * x)) end
	return S, ds[i][1]
end
return M
