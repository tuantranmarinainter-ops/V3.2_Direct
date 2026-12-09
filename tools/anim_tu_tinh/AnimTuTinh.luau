--!strict
-- AnimTuTinh: animation do Claude tính (không dùng thư viện DuLieu/Anim_*). Mỗi động tác = hàm tư thế theo thời gian
-- (khoá + nội suy dứt khoát ease-out + thở nhẹ + trễ khớp con; bản 2 ngày 24/11), lấy mẫu 60 Hz (bản 3, 24/11), xuất chuỗi đúng định dạng DienVienPlayer
-- ("d <tick>", "<xương> rx t:v ..."; v = rad*1e4 hoặc block*1e4). Dien gọi P.sua(ten, chuoi) khi RS:GetAttribute("AnimTuTinh").
-- Nguồn: tools/anim_tu_tinh/AnimTuTinh.luau. Quy ước trục (đã dò bằng FK, mặt nhân vật = +z, trái nhân vật = +x):
--   đùi/bắp tay rx+ = đưa ra trước; rz+ = sang trái nhân vật; cẳng chân rx− = gập gối; cẳng tay rx+ = gập khuỷu;
--   low_body rx− = cúi trước, rz+ = nghiêng trái; head rx+ = cúi, ry+ = quay trái, rz+ = nghiêng phải; body ly = lên (nhân CHAN).
local TICK = 20 -- tick của DienVienPlayer (KhungXuong.TICK_GIAY)
local MAU = 60 -- 24/11: lấy mẫu 60 Hz, ghi mốc tick lẻ (t = i/3): cú gật 0,07 s có ≥4 mẫu, không bị nội suy 20 Hz làm mềm
local PI = math.pi
local M = {}

-- nội suy DỨT KHOÁT (bản 2, 24/11): vào nhanh rồi đậu lại (ease-out bậc 3), không trôi lơ lửng như smootherstep
local function ss(x: number): number x = math.clamp(x, 0, 1) local y = 1 - x return 1 - y * y * y end
-- khoá: {t0, v0, t1, v1, ...}
local function k(t: number, ks: { number }): number
	local n = #ks
	if t <= ks[1] then return ks[2] end
	for i = 1, n - 3, 2 do
		local a, b = ks[i], ks[i + 2]
		if t <= b then return ks[i + 1] + (ks[i + 3] - ks[i + 1]) * ss((t - a) / math.max(b - a, 1e-6)) end
	end
	return ks[n]
end
local function sn(t: number, chu_ky: number, bien: number, pha: number?): number return bien * math.sin(2 * PI * (t / chu_ky + (pha or 0))) end
-- nhịp gật: mỗi mốc t0 cúi nhanh 0,08 s rồi nảy về 0,14 s (rõ từng cái, không lượn sin)
local function nhip(t: number, moc: { number }, bien: number): number
	local v = 0
	for _, t0 in ipairs(moc) do
		local x = t - t0
		if x >= 0 and x < 0.08 then v = math.max(v, bien * ss(x / 0.08))
		elseif x >= 0.08 and x < 0.22 then v = math.max(v, bien * (1 - ss((x - 0.08) / 0.14))) end
	end
	return v
end

-- tư thế ngữ nghĩa -> kênh xương
type S = { [string]: number }
local function cong(a: S, b: S): S local o = table.clone(a) for kk, v in pairs(b) do o[kk] = (o[kk] or 0) + v end return o end
local function kenh(s: S)
	local g = function(n) return s[n] or 0 end
	return {
		left_leg = { g("hipL"), 0, g("abdL") }, right_leg = { g("hipR"), 0, -g("abdR") },
		low_left_leg = { -g("kneeL"), 0, 0 }, low_leg_right = { -g("kneeR"), 0, 0 },
		left_arm = { g("shL"), g("twL"), g("abL") }, right_arm = { g("shR"), -g("twR"), -g("abR") },
		low_left_arm = { g("elL"), g("feL"), 0 }, low_right_arm = { g("elR"), -g("feR"), 0 },
		low_body = { -g("spine"), g("spineTw"), g("spineSide") },
		body = { -g("pelvis"), g("pelvisTw"), g("pelvisSide"), 0, -g("drop"), g("back") },
		head = { g("nod"), g("turn"), g("tilt") },
	}
end

-- tư thế gốc
local DUNG: S = { shL = 0.06, shR = 0.06, abL = 0.1, abR = 0.1, elL = 0.22, elR = 0.22, hipL = 0.03, hipR = 0.03, kneeL = 0.05, kneeR = 0.05, abdL = 0.04, abdR = 0.04 }
local GIA = cong(DUNG, { spine = 0.24, nod = -0.18, hipL = 0.06, hipR = 0.06, kneeL = 0.12, kneeR = 0.12, elL = 0.18, elR = 0.18, drop = 0.03 })
local NGOI: S = { hipL = 1.55, hipR = 1.55, kneeL = 1.5, kneeR = 1.5, abdL = 0.1, abdR = 0.1, drop = 0.786,
	shL = 0.5, shR = 0.5, abL = 0.14, abR = 0.14, elL = 0.8, elR = 0.8, feL = -0.3, feR = -0.3, spine = 0.14 }
local NGOI_GIA = cong(NGOI, { spine = 0.16, nod = -0.12 })

-- thở: chỉ ngực/vai lên xuống, bỏ lắc đầu trôi (bản 1 lắc 0,03 rad trông lờ đờ)
local function tho(t: number, chu: number, sau: number?): S
	local a = sau or 1
	return { spine = sn(t, chu, 0.012 * a), shL = sn(t, chu, 0.008 * a, 0.1), shR = sn(t, chu, 0.008 * a, 0.1), nod = sn(t, chu, -0.006 * a, 0.15) }
end

-- bước đi tại chỗ (chu kỳ c giây = 2 bước), biên độ đùi a; hệ số vung tay trái/phải (0 = không vung)
local function buoc(t: number, c: number, a: number, tayL: number?, tayR: number?): S
	local p = 2 * PI * t / c
	local sL, sR = math.sin(p), math.sin(p + PI)
	local gL = math.max(0, math.sin(p - PI / 2)) -- gập gối pha đưa chân
	local gR = math.max(0, math.sin(p + PI / 2))
	local hl, hr = tayL or 1, tayR or 1
	return { hipL = a * sL, hipR = a * sR, kneeL = 0.12 + 1.7 * a * gL, kneeR = 0.12 + 1.7 * a * gR,
		shL = -0.7 * a * sL * hl, shR = -0.7 * a * sR * hr, elL = (0.15 + 0.2 * a * math.max(0, -sL)) * hl, elR = (0.15 + 0.2 * a * math.max(0, -sR)) * hr,
		drop = -0.02 + 0.035 * math.abs(math.cos(p)), pelvisTw = 0.08 * a * math.sin(p), spineTw = -0.1 * a * math.sin(p),
		pelvisSide = 0.04 * math.sin(p), nod = 0.02 * math.cos(2 * p) }
end

-- ===== các động tác (tên trùng tên trong thư viện để thay đúng chỗ) =====
-- Nguyên tắc bản 2: mỗi động tác = vào nhanh 0,1–0,2 s -> GIỮ tư thế rõ -> nhả nhanh. Biên độ lớn hơn bản 1, dao động nền nhỏ hơn.
local D: { [string]: { dur: number, f: (number) -> S } } = {}

-- ÔNG ngồi
D.sitting_idle = { dur = 3.6, f = function(t) return cong(NGOI_GIA, tho(t, 3.6)) end }
D.sitting_rubbing_arm = { dur = 1.2, f = function(t) -- tay phải xoa cẳng tay trái: 3 lượt xoa rõ
	local v = k(t, { 0, 0, 0.15, 1, 1.05, 1, 1.2, 0.7 })
	local s = math.sin(2 * PI * t / 0.36)
	local x = v * 0.14 * math.sign(s) * math.sqrt(math.abs(s))
	return cong(cong(NGOI_GIA, tho(t, 3.6)), { shR = 0.4 * v + x, abR = -0.4 * v, twR = 0.3 * v, elR = 0.8 * v, spine = 0.08 * v, spineSide = -0.06 * v,
		elL = 0.25 * v, nod = 0.16 * v, turn = 0.18 * v }) end }
D.sitting_laughing = { dur = 1.2, f = function(t) -- bật ngửa (0,12 s) rồi 3 tràng rung vai, tắt dần
	local v = k(t, { 0, 0, 0.12, 1, 0.85, 0.8, 1.2, 0.35 })
	local rung = nhip(t, { 0.2, 0.42, 0.64 }, 0.07) * v
	return cong(NGOI_GIA, { spine = -0.2 * v + rung, nod = -0.28 * v + rung * 0.8, shL = 0.12 * v + rung, shR = 0.12 * v + rung, elL = 0.2 * v, elR = 0.2 * v, tilt = 0.08 * v }) end }
D.sitting_talking = { dur = 2.2, f = function(t) -- tay phải chặt nhịp theo lời (4 nhịp), gật theo
	local v = k(t, { 0, 0, 0.18, 1, 1.95, 1, 2.2, 0.4 })
	local n = nhip(t, { 0.3, 0.75, 1.2, 1.65 }, 1)
	return cong(cong(NGOI_GIA, tho(t, 3.6, 0.5)), { shR = (0.4 - 0.14 * n) * v, elR = (0.75 - 0.3 * n) * v, feR = 0.6 * v, abR = 0.05 * v,
		spine = 0.08 * v, nod = (0.1 * n - 0.03) * v }) end }
D.sitting_disbelief = { dur = 0.8, f = function(t) -- giật lùi (0,1 s), ngửa đầu, hai tay nhấc — giữ
	local v = k(t, { 0, 0, 0.1, 1.08, 0.22, 1, 0.8, 1 })
	return cong(NGOI_GIA, { spine = -0.22 * v, nod = -0.28 * v, shL = 0.32 * v, shR = 0.32 * v, elL = 0.65 * v, elR = 0.65 * v, back = 0.05 * v }) end }
D.sitting_dazed = { dur = 4.0, f = function(t) -- rũ dần, 2 lần gục rồi giật mình ngẩng (không ngủ được)
	local giat = nhip(t, { 1.2, 2.6 }, 1)
	return cong(NGOI_GIA, { spine = 0.32 - 0.08 * giat, nod = 0.42 - 0.3 * giat + k(t % 1.3, { 0, 0, 1.2, 0.08 }), tilt = 0.06,
		shL = -0.12, shR = -0.12, elL = -0.35, elR = -0.35 }) end }

-- ÔNG đứng (câu 20–21)
D.dizzy_idle = { dur = 3.0, f = function(t) -- lảo đảo: dồn trọng tâm trái/phải từng nhịp (không trôi đều), dồn bên nào khuỵu gối bên đó
	local s = k(t, { 0, 0, 0.35, 1, 1.1, 1, 1.45, -1, 2.3, -1, 2.65, 0, 3.0, 0 })
	return cong(GIA, { pelvisSide = 0.08 * s, spineSide = -0.06 * s, nod = 0.14 + 0.06 * math.abs(s), tilt = 0.1 * s,
		abL = 0.18 + 0.1 * math.max(0, -s), abR = 0.18 + 0.1 * math.max(0, s), kneeL = 0.06 + 0.12 * math.max(0, s), kneeR = 0.06 + 0.12 * math.max(0, -s) }) end }
D.injured_stumble_idle = { dur = 0.7, f = function(t) -- loạng choạng: chúi trước (0,12 s), gối trái khuỵu, tay với — đứng lại
	local v = k(t, { 0, 0, 0.12, 1.1, 0.3, 1, 0.7, 0.4 })
	return cong(GIA, { spine = 0.3 * v, pelvis = 0.1 * v, kneeL = 0.55 * v, hipL = 0.32 * v, kneeR = 0.15 * v, shR = 0.8 * v, abR = 0.3 * v, elR = 0.3 * v,
		shL = 0.3 * v, nod = -0.22 * v, drop = 0.09 * v, pelvisSide = 0.06 * v }) end }
D.old_man_walk = { dur = 1.2, f = function(t) return cong(GIA, buoc(t, 1.2, 0.22)) end }
-- câu 21: ông xách túi gạo tay PHẢI (phía máy S43; đổi từ tay trái 24/11 vì thân ông che dòng gạo), đi thẳng (TruotDeu 4 stud/2,88 s; chu kỳ 1,2 s = 2 bước 0,83 stud), mắt díp, không biết túi nghiêng.
-- Tay phải không vung (đang xách), mỏi dần: vai chùng, cẳng tay xoay úp (túi nghiêng theo), người nghiêng trái bù sức nặng.
-- 1,55 s: khuỵu gối trái nửa nhịp (suýt ngủ gục) rồi đi tiếp.
D.old_man_walk_tui = { dur = 2.9, f = function(t)
	local moi = k(t, { 0, 0, 1.0, 1, 2.9, 1.15 })
	local khuyu = nhip(t, { 1.55 }, 1)
	return cong(cong(GIA, buoc(t, 1.2, 0.2, 1, 0.15)), { shR = -0.06 * moi, abR = 0.06, elR = 0.1 - 0.06 * moi, feR = 0.55 * moi, twR = 0.15 * moi,
		spineSide = 0.06, pelvisSide = -0.03, spine = 0.06 * moi + 0.1 * khuyu, nod = 0.12 + 0.1 * moi + 0.22 * khuyu, tilt = 0.06 * moi,
		kneeL = 0.35 * khuyu, drop = 0.06 * khuyu }) end }

-- BÉ đứng
D.standing_idle = { dur = 3.6, f = function(t) return cong(DUNG, tho(t, 3.6)) end }
D.idle = D.standing_idle
D.hands_forward_gesture = { dur = 0.7, f = function(t) -- hai tay đưa thẳng ra trước (0,18 s), cẳng tay trễ 0,04 s, giữ
	local v = k(t, { 0, 0, 0.18, 1.06, 0.3, 1, 0.7, 1 })
	local ve = k(t - 0.04, { 0, 0, 0.18, 1, 0.7, 1 })
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { shL = 1.05 * v, shR = 1.05 * v, abL = -0.12 * v, abR = -0.12 * v, elL = 0.35 * ve, elR = 0.35 * ve,
		feL = -0.9 * ve, feR = -0.9 * ve, spine = 0.12 * v, nod = 0.18 * v }) end }
D.thoughtful_head_shake = { dur = 0.8, f = function(t) -- lắc 2 cái rõ: trái–phải–trái–giữa
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { turn = k(t, { 0, 0, 0.1, 0.3, 0.26, -0.3, 0.42, 0.26, 0.58, -0.2, 0.72, 0 }), nod = k(t, { 0, 0, 0.1, 0.12, 0.72, 0.12, 0.8, 0.04 }), spine = 0.04 }) end }
D.thoughtful_head_nod = { dur = 0.8, f = function(t) -- nghiêng đầu nghĩ rồi gật 2 cái
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { nod = 0.06 + nhip(t, { 0.15, 0.45 }, 0.2), tilt = k(t, { 0, 0, 0.12, 0.1, 0.8, 0.1 }) }) end }
D.hard_head_nod = { dur = 0.7, f = function(t) -- ngẩng lấy đà rồi gật mạnh 1 cái, giữ
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { nod = k(t, { 0, 0, 0.1, -0.12, 0.2, 0.5, 0.45, 0.4, 0.7, 0.05 }), spine = k(t, { 0, 0, 0.2, 0.1, 0.7, 0.02 }) }) end }
D.head_nod_yes = { dur = 1.2, f = function(t) -- 3 cái gật đều
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { nod = nhip(t, { 0.1, 0.45, 0.8 }, 0.24) }) end }
D.thinking = { dur = 0.65, f = function(t) -- tay phải lên cằm (0,2 s), ngước nhìn — giữ
	local v = k(t, { 0, 0, 0.2, 1, 0.65, 1 })
	local ve = k(t - 0.05, { 0, 0, 0.2, 1, 0.65, 1 })
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { shR = 0.75 * v, abR = -0.3 * v, twR = 0.2 * v, elR = 2.0 * ve, feR = 0.5 * ve, shL = 0.4 * v, elL = 1.2 * ve, abL = -0.2 * v,
		nod = -0.18 * v, tilt = -0.1 * v, turn = 0.12 * v }) end }
D.step_backward = { dur = 0.7, f = function(t) -- giật lùi chân phải (0,15 s), người ngả sau rồi dồn lại
	local c = k(t, { 0, 0, 0.15, 1, 0.45, 1, 0.7, 0 })
	return cong(DUNG, { hipR = -0.38 * c, kneeR = 0.45 * c, hipL = 0.1 * c, kneeL = 0.12 * c, spine = -0.1 * c, back = k(t, { 0, 0, 0.2, 0.07, 0.7, 0.07 }),
		shL = 0.18 * c, shR = -0.1 * c, nod = -0.08 * c }) end }
D.walk = { dur = 0.9, f = function(t) return cong(DUNG, buoc(t, 0.9, 0.42)) end }
D.nervously_look_around = { dur = 0.9, f = function(t) -- liếc trái (giữ) – liếc phải (giữ), vai co, hai tay nắm trước bụng
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { turn = k(t, { 0, 0, 0.1, 0.55, 0.4, 0.55, 0.5, -0.5, 0.8, -0.5, 0.9, -0.3 }), spineTw = k(t, { 0, 0, 0.1, 0.12, 0.4, 0.12, 0.5, -0.1, 0.9, -0.05 }),
		shL = 0.35, shR = 0.35, abL = -0.15, abR = -0.15, elL = 1.0, elR = 1.0, nod = 0.06 }) end }
D.acknowledging = { dur = 1.8, f = function(t) -- mở bàn tay phải, gật 2 nhịp
	return cong(cong(DUNG, tho(t, 3.6, 0.5)), { nod = nhip(t, { 0.2, 1.1 }, 0.14), shR = 0.28, elR = 0.9, feR = 0.8, tilt = 0.04 }) end }

-- ĐÁM ĐÔNG / KHÁCH (câu 20–21)
D.yawn = { dur = 2.4, f = function(t) -- vươn vai ngáp
	local v = k(t, { 0, 0, 0.6, 1, 1.6, 1, 2.1, 0, 2.4, 0 })
	return cong(DUNG, { shL = 2.5 * v, shR = 2.5 * v, abL = 0.3 * v, abR = 0.3 * v, elL = 0.5 * v, elR = 0.5 * v, spine = -0.12 * v, nod = -0.3 * v, drop = -0.02 * v }) end }
D.looking_around = { dur = 4.0, f = function(t) -- quay đầu từng chặng (trái, giữa, phải), không lia đều
	return cong(cong(DUNG, tho(t, 4, 0.6)), { turn = k(t, { 0, 0, 0.25, 0.5, 1.2, 0.5, 1.45, 0, 2.2, 0, 2.45, -0.5, 3.5, -0.5, 3.8, 0, 4, 0 }),
		spineTw = k(t, { 0, 0, 0.3, 0.1, 1.2, 0.1, 1.5, 0, 2.2, 0, 2.5, -0.1, 3.5, -0.1, 3.85, 0 }) }) end }
D.lying_down = { dur = 6.0, f = function(t) -- 0–5 s nằm xuống, 5–6 s nằm ngửa yên
	local v = k(t, { 0, 0, 5.0, 1, 6.0, 1 })
	local s = cong(DUNG, { drop = 0.62 * v, pelvis = 0, spine = -0.05 * v, kneeL = 0.5 * v, kneeR = 0.2 * v, hipL = 0.35 * v, hipR = 0.1 * v, abL = 0.5 * v, abR = 0.4 * v, nod = -0.15 * v })
	s.anchorRx = 1.5 * v -- ngả cả người ra sau
	return s
end }

-- ===== lấy mẫu -> chuỗi =====
local TEN = { "rx", "ry", "rz", "lx", "ly", "lz" }
local function maHoa(dc): string
	local n = math.max(1, math.floor(dc.dur * MAU + 0.5))
	local cols: { [string]: { { number } } } = {}
	for i = 0, n do
		local s = dc.f(i / MAU)
		local kn = kenh(s)
		if s.anchorRx then kn.anchor = { s.anchorRx, 0, 0 } end
		for b, v in pairs(kn) do
			cols[b] = cols[b] or {}
			for c = 1, #v do cols[b][c] = cols[b][c] or {} table.insert(cols[b][c], v[c]) end
		end
	end
	local out = { "d " .. string.format("%.4f", n * TICK / MAU) }
	for b, chs in pairs(cols) do
		for c, vals in ipairs(chs) do
			local mx = 0 for _, x in ipairs(vals) do mx = math.max(mx, math.abs(x)) end
			if mx > 1e-5 then
				local parts = {}
				local Q = {} for i, x in ipairs(vals) do Q[i] = math.round(x * 1e4) end
				for i, q in ipairs(Q) do -- giữ điểm đầu, cuối và mọi điểm khác điểm trước hoặc điểm sau
					if i == 1 or i == #Q or q ~= Q[i - 1] or q ~= Q[i + 1] then table.insert(parts, string.format("%.4f", (i - 1) * TICK / MAU):gsub("%.?0+$", "") .. ":" .. q) end
				end
				table.insert(out, b .. " " .. TEN[c] .. " " .. table.concat(parts, " "))
			end
		end
	end
	return table.concat(out, "\n")
end

M.clip = {}
for ten, dc in pairs(D) do M.clip[ten] = maHoa(dc) end
M.ten = {} for ten in pairs(D) do table.insert(M.ten, ten) end table.sort(M.ten)
-- gắn vào DienVienPlayer: thay chuỗi + bỏ bản tay sửa của thư viện (TaySua) cho các tên này
function M.ap(P, TAY)
	for ten, chu in pairs(M.clip) do P.sua(ten, chu) if TAY then TAY[ten] = nil end end
	return #M.ten
end
return M
