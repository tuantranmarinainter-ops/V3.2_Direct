/* Đạo cụ 3D bài cái loa, three.js r128 (cùng bản với diễn thử). Đơn vị stud, gốc ở giữa đáy, mặt trước nhìn +z.
   var K = DAO_CU_3D(THREE, VL);  VL['loa|Vanh'] = {mau, anh, nham, kim, cu}
   K.dung('loa','to1') -> Group; K.rung(group, giay, muc) rung màng; K.vatLieu('loa|Vanh'); K.anh(ten, mau, cu) -> canvas.
   Ảnh bề mặt vẽ bằng mã, không tải gì. Cây chổi: K.dung('choi','nguyen',{vai:'du'}) gắn kèm vải, để trống thì không vải. */
function DAO_CU_3D(THREE, VL) {
  var N = 256, kho = {}, kmat = {};
  function bam(x, y) { var s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453; return s - Math.floor(s) }
  function nh(x, y, px, py) { // nhiễu lặp khít
    var a = Math.floor(x), b = Math.floor(y), u = x - a, v = y - b; u = u * u * (3 - 2 * u); v = v * v * (3 - 2 * v);
    function h(i, j) { return bam(((i % px) + px) % px, ((j % py) + py) % py) }
    return (h(a, b) * (1 - u) + h(a + 1, b) * u) * (1 - v) + (h(a, b + 1) * (1 - u) + h(a + 1, b + 1) * u) * v
  }
  function nn(x, y, p, q) { return nh(x * p, y * q, p, q) * .6 + nh(x * p * 2, y * q * 2, p * 2, q * 2) * .4 }
  var cos = function (t) { return Math.cos(t * 6.28318) };
  // mỗi hàm: (x,y trong 0..1) -> [cao 0..1, màu phủ hoặc null, tỉ lệ phủ, độ trong]
  var F = {
    phang: function () { return [.5] }, sang: function () { return [.5] },
    kim_xuoc: function (x, y, c) { var s = nh(x * 4, y * 128, 4, 128); return [.45 + .2 * s + (s > .93 ? .25 : 0) + .15 * nn(x, y, 6, 6), '#6b4a33', nn(x, y, 5, 5) > .78 - .12 * c ? .5 : 0] },
    ri: function (x, y, c) { var n = nn(x, y, 6, 6); return [.35 + .5 * nn(x, y, 24, 24), '#8a4a22', n > .62 - .2 * c ? Math.min(1, (n - .42) * 3) : 0] },
    cao_su: function (x, y) { return [.45 + .12 * cos(y * 16) + .15 * nh(x * 64, y * 64, 64, 64)] },
    go_doc: function (x, y, c) { var w = nn(x, y, 14, 2); return [.35 + .35 * Math.abs(cos(x * 6 + w)) * .6 + .4 * nh(x * 64, y * 4, 64, 4), '#a39a8c', c * .45 * nn(x, y, 8, 3)] },
    go_tam: function (x, y, c) { var k = y * 4 % 1, t = Math.floor(y * 4), w = nn(x, y, 2, 14); if (k < .045) return [.02, '#150d07', .75]; return [.35 + .16 * bam(t, 7) + .2 * cos(w * 2 + y * 8) + .28 * nh(x * 5, y * 80, 5, 80), '#a39a8c', c * .2 * nn(x, y, 3, 8)] },
    tre: function (x, y) { var k = y * 2 % 1, m = k < .03; return [m ? .95 : .42 + .2 * nh(x * 60, y * 4, 60, 4), '#6b4a22', m ? .55 : k < .07 ? .3 : 0] },
    cong_choi: function (x, y) { return [.1 + .8 * nh(x * 70, y * 5, 70, 5)] },
    vai_det: function (x, y) { return [.5 + .2 * cos(x * 40) * cos(y * 40) + .2 * nn(x, y, 16, 16)] },
    vai_tron: function (x, y) { return [.5 + .16 * cos(x * 32) * cos(y * 32) + .3 * (nn(x, y, 5, 5) - .5) + .1 * nh(x * 64, y * 64, 64, 64)] },
    vai_soc: function (x, y) { var t = Math.abs(cos(x * 20) * cos(y * 20)), k = x * 5 % 1, lech = .03 * nn(x, y, 8, 16), so = (y < .05 || y > .95) && bam(Math.floor(x * 80), 3) > .45; return [.45 + .22 * t + .15 * nn(x, y, 18, 18), k > .25 + lech && k < .68 + lech ? '#c8322b' : '#f0e3cc', k > .25 + lech && k < .68 + lech ? .9 : 0, so ? 0 : 1] },
    giay: function (x, y) { return [.5 + .12 * (nn(x, y, 40, 14) - .5) * 2] },
    giay_ke: function (x, y) { var d = y * 8 % 1 < .025 || Math.abs(x - .5) < .004; return [.5 + .1 * (nn(x, y, 40, 14) - .5), '#7f96b5', d ? .8 : 0] },
    giay_moi: function (x, y) { var v = y < .09 || y > .91; return [.5 + .12 * (nn(x, y, 40, 14) - .5) * 2, '#1b6f64', v ? 1 : 0] },
    bia: function (x, y, c) { return [.5 + .25 * (nn(x, y, 60, 24) - .5), '#c9b48e', Math.min(x, 1 - x, y, 1 - y) < .02 * nn(x, y, 12, 12) * 2 ? c * 2 : 0] },
    nhua: function (x, y, c) { var s = nh(x * 90, y * 5, 90, 5); return [.5 + (s > .94 ? .14 * c * 3 : 0) + .06 * nn(x, y, 30, 30)] },
    bao: function (x, y) { return [.35 + .35 * nn(x, y, 5, 5) + .12 * cos(x * 50) * cos(y * 50)] },
    coi: function (x, y) { var a = Math.floor(x * 16) + Math.floor(y * 16); return [.4 + .25 * (a % 2 ? Math.abs(cos(x * 32)) : Math.abs(cos(y * 32))) + .15 * nn(x, y, 30, 30)] },
    phong: function (x, y) { return [.5 + .18 * cos(x * 9) + .08 * cos(x * 60) * cos(y * 60)] },
    luoi_mic: function (x, y) { return [.25 + .6 * Math.max(Math.abs(cos(x * 12)), Math.abs(cos(y * 12)))] },
    be_tong: function (x, y, c) { return [.4 + .25 * nn(x, y, 8, 8) + .2 * nh(x * 90, y * 90, 90, 90), '#4d4a42', c * .5 * Math.max(0, nn(x, y, 4, 4) - .5) * 2] },
    vua: function (x, y, c) { return [.42 + .2 * nn(x, y, 20, 20) + .1 * nh(x * 80, y * 80, 80, 80), '#8a7c62', c * .5 * Math.max(0, nn(x, y, 3, 3) - .45) * 2] },
    vo_cay: function (x, y) { var r = Math.abs(cos(x * 7 + .5 * nn(x, y, 6, 6))); return [.15 + .5 * r + .3 * nn(x, y, 40, 10)] },
    tan_la: function (x, y) { var m = 0, i, j, gx = Math.floor(x * 9), gy = Math.floor(y * 9); for (i = -1; i < 2; i++) for (j = -1; j < 2; j++) { var a = gx + i, b = gy + j, pa = (a + 9) % 9, pb = (b + 9) % 9, q = bam(pa, pb), dx = x * 9 - a - q, dy = y * 9 - b - bam(pb, pa + 5), t = q * 6.28, u = dx * Math.cos(t) + dy * Math.sin(t), v = dy * Math.cos(t) - dx * Math.sin(t), d = u * u / .7 + v * v / .22; if (d < 1) m = Math.max(m, .35 + .6 * (1 - d) * .7 + .2 * q - (Math.abs(v) < .04 ? .15 : 0)) } return [Math.max(.12, m)] },
    la_bang: function (x, y) { var t = y, w = .46 * Math.pow(Math.sin(Math.PI * Math.min(1, Math.pow(t, .8))), .7) * (.55 + .45 * t), d = Math.abs(x - .5), gan = d < .016 || (Math.abs(((t - d * .7) * 9 % 1 + 1) % 1 - .5) < .05); return [.42 + .3 * nn(x, y, 10, 10), gan ? '#7a2f18' : '#c98a3a', gan ? .7 : .14 * nn(x, y, 4, 4), d < w || (t < .12 && d < .02) ? 1 : 0] }
  };
  function rgb(h) { var n = parseInt(h.slice(1), 16); return [n >> 16, n >> 8 & 255, n & 255] }
  function anh(ten, mau, cu, cao) {
    var k = [ten, mau, cu, cao].join(); if (kho[k]) return kho[k];
    if (!F[ten]) throw Error('không có ảnh bề mặt ' + ten);
    var c = document.createElement('canvas'); c.width = c.height = N; var g = c.getContext('2d'), I = g.createImageData(N, N), p = rgb(mau), j = 0, r, q, m, t, a;
    for (var y = 0; y < N; y++) for (var x = 0; x < N; x++) {
      r = F[ten](x / N, 1 - y / N, cu); m = r[0];
      if (cao) I.data[j] = I.data[j + 1] = I.data[j + 2] = m * 255; else { t = r[2] || 0; q = t ? rgb(r[1]) : p; for (a = 0; a < 3; a++) I.data[j + a] = (p[a] * (1 - t) + q[a] * t) * (.62 + .76 * m) }
      I.data[j + 3] = cao || r[3] === undefined ? 255 : r[3] * 255; j += 4
    }
    g.putImageData(I, 0, 0); return kho[k] = c
  }
  function chu(cv, ds) { var c = document.createElement('canvas'); c.width = 512; c.height = cv.ti ? 512 / cv.ti : 512; var g = c.getContext('2d'); g.drawImage(cv.c, 0, 0, c.width, c.height); g.textAlign = 'center'; ds.forEach(function (d) { g.fillStyle = d[3] || '#2b2320'; g.font = '700 ' + d[2] + 'px "Segoe UI",sans-serif'; g.fillText(d[0], (d[4] || .5) * c.width, d[1] * c.height, c.width * .9) }); return c }
  function tex(c, lap) { var t = new THREE.Texture(c); t.needsUpdate = true; if (lap) t.wrapS = t.wrapT = THREE.RepeatWrapping; t.anisotropy = 4; return t }
  var HAI = { vai_soc: 1, giay_moi: 1, la_bang: 1, giay_ke: 1, vai_tron: 1, phong: 1 }, TRONG = { vai_soc: 1, la_bang: 1 };
  function vl(k, o) {
    var v = VL[k]; if (!v) throw Error('thiếu vật liệu ' + k); o = o || {};
    var khoa = k + (o.khoa || ''); if (kmat[khoa]) return kmat[khoa];
    var m = { color: 0xffffff, map: tex(o.anh || anh(v.anh, v.mau, v.cu), !o.anh), bumpMap: tex(anh(v.anh, v.mau, v.cu, 1), true), bumpScale: .012, roughness: v.nham, metalness: v.kim * .55 };
    if (HAI[v.anh]) m.side = THREE.DoubleSide; if (TRONG[v.anh]) m.alphaTest = .5;
    if (v.anh === 'sang') { m.emissive = new THREE.Color(o.tat ? '#000000' : v.mau); if (o.tat) m.color = 0x555555 }
    m = new THREE.MeshStandardMaterial(m); m.userData = { khoa: k, dan: v.anh }; return kmat[khoa] = m
  }
  // ---- khối ----
  function bao(G, k, o) { return function (geo, x, y, z) { var m = new THREE.Mesh(geo, vl(k, o)); m.position.set(x || 0, y || 0, z || 0); m.userData.phan = k; m.castShadow = m.receiveShadow = true; G.add(m); return m } }
  function uv(g, f) { var p = g.attributes.position, n = g.attributes.normal, u = g.attributes.uv; for (var i = 0; i < u.count; i++) { var r = f(u.getX(i), u.getY(i), p, n, i); u.setXY(i, r[0], r[1]) } return g }
  function H(w, h, d, vien, xoay) { // hộp, ảnh lặp theo stud: vien = cỡ một ô ảnh
    vien = vien || 2; var g = new THREE.BoxGeometry(w, h, d);
    return uv(g, function (a, b, p, n, i) { var X = p.getX(i), Y = p.getY(i), Z = p.getZ(i), r = Math.abs(n.getX(i)) > .5 ? [Z, Y] : Math.abs(n.getY(i)) > .5 ? [X, Z] : [X, Y]; if (xoay) r = [r[1], r[0]]; return [r[0] / vien, r[1] / vien] })
  }
  function HT(w, h, d) { return new THREE.BoxGeometry(w, h, d) } // ảnh dán trọn mỗi mặt
  function TR(r1, r2, h, vien, n) { vien = vien || 1; var g = new THREE.CylinderGeometry(r1, r2, h, n || 20), c = Math.max(1, Math.round(6.28 * Math.max(r1, r2) / vien)); return uv(g, function (a, b, p, nn, i) { return Math.abs(nn.getY(i)) > .9 ? [a, b] : [a * c, b * h / vien] }) }
  function CAU(r) { return new THREE.SphereGeometry(r, 18, 14) }
  function bo(w, h, d, vien) { var g = new THREE.SphereGeometry(.5, 24, 16), p = g.attributes.position, mu = function (v) { return Math.sign(v) * .5 * Math.pow(Math.abs(v) * 2, .45) }; for (var i = 0; i < p.count; i++)p.setXYZ(i, mu(p.getX(i)) * w, mu(p.getY(i)) * h, mu(p.getZ(i)) * d); g.computeVertexNormals(); return uv(g, function (a, b) { return [a * (vien || 2), b * (vien || 2)] }) }
  function dai(w, l, f, n) { var g = new THREE.PlaneGeometry(w, l, n || 4, n || 12), p = g.attributes.position; for (var i = 0; i < p.count; i++)p.setZ(i, f(p.getX(i) / w, p.getY(i) / l)); g.computeVertexNormals(); return g }
  function ghe(G, k1, k2, x, z) { var a = bao(G, k1), b = bao(G, k2); a(H(1.7, .22, 1.7), x, 1.4, z); a(H(1.7, 1.4, .22), x, 2.2, z - .74); [[-.7, -.7], [.7, -.7], [-.7, .7], [.7, .7]].forEach(function (c) { b(TR(.09, .11, 1.3, 1, 10), x + c[0], .65, z + c[1]) }) }
  function laTam(G, k, x, y, z, s, i) { var m = bao(G, k)(dai(.55 * s, .8 * s, function (u, v) { return .1 * s * (u * u * 4 + v * v) }, 4), x, y, z); m.rotation.set(-1.57 + (bam(i, 1) - .5) * .9, (bam(i, 2) - .5) * .5, bam(i, 3) * 6.28); return m }
    var D = {
    loa: function (G, t) { var L = new THREE.Group(), v = bao(L, 'loa|Vanh'), m = bao(L, 'loa|Mang'), th = bao(L, 'loa|Than'), x; th(new THREE.CylinderGeometry(.8, .3, .8, 28, 1, true), 0, 0, .2).rotation.x = 1.5708; th(TR(.3, .34, .6, 1), 0, 0, -.45).rotation.x = 1.5708; v(new THREE.TorusGeometry(.74, .07, 10, 36), 0, 0, .6); x = m(new THREE.ConeGeometry(.7, .28, 32, 1, true), 0, 0, .46); x.rotation.x = -1.5708; x.material.side = THREE.DoubleSide; x.name = 'mang'; bao(L, 'loa|Lo')(CAU(.17), 0, 0, .42).name = 'lo'; L.children[0].material.side = THREE.DoubleSide; L.rotation.x = .25; L.position.y = .8; L.name = 'than'; G.add(L); G.userData.muc = { im: 0, nho: 1, to1: 2, to2: 3, to3: 4 }[t] },
    cot_loa: function (G) { bao(G, 'cot_loa|Cot')(TR(.36, .4, 10, 2.5), 0, 5, 0);[7.3, 9.4].forEach(function (y) { bao(G, 'cot_loa|Dai')(TR(.41, .41, .2, 1), 0, y, 0) }) },
    choi: function (G, t, o) { var C = new THREE.Group(); bao(C, 'choi|Can')(TR(.08, .09, 3.2, 1.6, 12), 0, 2.8, 0); var cg = bao(C, 'choi|Cong'); var g = new THREE.CylinderGeometry(.14, .45, 1.3, 28, 6, false), p = g.attributes.position; for (var i = 0; i < p.count; i++) { p.setZ(i, p.getZ(i) * .4); if (p.getY(i) < -.6) p.setY(i, p.getY(i) + .12 * bam(i, 9)) } g.computeVertexNormals(); cg(g, 0, .65, 0); for (i = 0; i < 22; i++) { var x = (i / 21 - .5) * .84, m = cg(TR(.012, .018, 1.1, 1, 5), x * .75, .6, (bam(i, 2) - .5) * .28); m.rotation.z = x * .55 } [1.22, 1.02].forEach(function (y) { bao(C, 'choi|Day')(TR(.17, .19, .1, .4), 0, y, 0) }); if (o && o.vai) { var V = dung('vai_soc', o.vai); V.position.y = 2.5; C.add(V) } if (t === 'roi') { C.rotation.z = 1.5708; C.position.set(2.2, .2, 0) } G.add(C) },
    vai_soc: function (G, t) { var b = bao(G, 'vai_soc|Vai'); var n = t === 'thieu' ? 5.55 : 6.2832, g = new THREE.CylinderGeometry(.165, .17, 1.1, 26, 10, true, (6.2832 - n) / 2, n), p = g.attributes.position; for (var i = 0; i < p.count; i++) { var y = p.getY(i), s = 1 + .035 * Math.sin(y * 34); p.setX(i, p.getX(i) * s); p.setZ(i, p.getZ(i) * s) } g.computeVertexNormals(); b(g, 0, .55, 0); if (t === 'quan') { var m = b(dai(.24, .95, function (u, v) { return .12 * Math.sin(v * 5) }), .5, .78, .1); m.rotation.z = 1.2 } if (t === 'du' || t === 'thieu') [0, 1, 2, 3].forEach(function (i) { var m = b(dai(.035, .2, function (u, v) { return .02 * Math.sin(v * 6) }, 2), (i - 1.5) * .07, 0, .165); m.rotation.z = (i - 1.5) * .2 }) },
    soi_vai: function (G, t) { if (t === 'chua') return; var b = bao(G, 'soi_vai|Soi'), m = b(uv(dai(.1, .6, function (u, v) { return .02 * Math.sin(v * 7) }, 8), function (x, y) { return [.015 + x * .15, y * .5] }), 0, .3, 0); m.rotation.z = .08 },
    xe_rac: function (G, t) { var a = bao(G, 'xe_rac|Thung'), b = bao(G, 'xe_rac|TayDay'), c = bao(G, 'xe_rac|Banh'), x; a(H(2.2, 1.7, 2.7), 0, 1.35, .3); a(H(2.4, .14, 2.8), 0, 2.2, .3); bao(G, 'xe_rac|Bao')(bo(1.9, .95, 2.2), 0, 2.5, .3);[-1.05, 1.05].forEach(function (s) { x = b(TR(.06, .06, 1.2, 1, 10), s * .9, 2.2, -1.25); x.rotation.x = -.9; [-.6, 1.2].forEach(function (z) { x = c(TR(.42, .42, .22, .6, 24), s, .42, z); x.rotation.z = 1.5708; x.name = 'banh'; b(TR(.14, .14, .26, 1, 12), s, .42, z).rotation.z = 1.5708 }) }); x = b(TR(.07, .07, 2, 1, 10), 0, 2.6, -1.75); x.rotation.z = 1.5708 },
    dep: function (G, t) { var mot = function (x, z, r) { var M = new THREE.Group(), s = new THREE.Shape(); s.ellipse ? 0 : 0; s.moveTo(-.2, -.55); s.bezierCurveTo(-.3, -.2, -.36, .3, -.2, .48); s.bezierCurveTo(-.08, .6, .12, .58, .22, .46); s.bezierCurveTo(.36, .25, .28, -.25, .2, -.5); s.bezierCurveTo(.1, -.58, -.1, -.58, -.2, -.55); var g = new THREE.ExtrudeGeometry(s, { depth: .12, bevelEnabled: true, bevelSize: .015, bevelThickness: .01, bevelSegments: 2 }); g.rotateX(-1.5708); bao(M, 'dep|De')(g, 0, .02, 0); [-1, 1].forEach(function (k) { var q = new THREE.CatmullRomCurve3([new THREE.Vector3(0, .13, -.32), new THREE.Vector3(k * .12, .24, -.1), new THREE.Vector3(k * .24, .13, .16)]); bao(M, 'dep|Quai')(new THREE.TubeGeometry(q, 14, .04, 8), 0, 0, 0) }); M.position.set(x, 0, z); M.rotation.y = r; G.add(M) }; if (t === 'roi') { mot(-.5, 0, .4); mot(.55, .35, -.9) } else { mot(-.4, 0, 0); mot(.4, 0, 0) } if (t === 'la') [0, 1, 2].forEach(function (i) { laTam(G, 'la_bay|La', -.4 + i * .42, .26, -.1 + .12 * i, .5, i) }) },
    giay_moi: function (G, t) { var v = VL['giay_moi|To']; if (t === 'tui') return; var c = chu({ c: anh('giay_moi', v.mau, v.cu), ti: .714 }, [['GIẤY MỜI', .32, 92], ['ĐÊM VĂN NGHỆ', .54, 58], ['Mời ba mẹ tới xem', .74, 44]]); if (t === 'gap') { var a = bao(G, 'giay_moi|To'); [0, 1, 2, 3].forEach(function (i) { a(dai(.375, .525, function () { return 0 }, 1), 0, .27, i * .012) }) } else if (t === 'doi') { var d = bao(G, 'giay_moi|To');[0, 1].forEach(function (i) { d(dai(.75, .525, function () { return 0 }, 1), 0, .27, i * .015) }) } else bao(G, 'giay_moi|To', { khoa: 'chu', anh: c })(dai(.75, 1.05, function (u, w) { return .06 * Math.sin(w * 3) + (t === 'nhan' ? .05 * Math.sin(w * 17 + u * 11) : 0) }), 0, .525, 0) },
    xap_giay: function (G) { var b = bao(G, 'xap_giay|Xap'); for (var i = 0; i < 6; i++) { b(HT(.75, 1.05, .014), (bam(i, 1) - .5) * .02, .525, (i - 2.5) * .02) } },
    so_co: function (G, t) { var b = bao(G, 'so_co|Bia'), v = VL['so_co|Ruot'], r, trang = function (ds) { return chu({ c: anh('giay_ke', v.mau, v.cu), ti: .72 }, ds) }; if (t === 'dong') { b(HT(1, 1.35, .03), 0, .675, .095); b(HT(1, 1.35, .03), 0, .675, -.095); bao(G, 'so_co|Ruot')(HT(.94, 1.27, .16), .01, .675, 0) } else [-1, 1].forEach(function (s) { b(HT(1, 1.35, .03), s * .5, .675, 0); bao(G, 'so_co|Ruot', { khoa: s, anh: trang(s < 0 ? [['Tên', .14, 70, '#2b2320']] : [['Nghề của mẹ', .14, 70, '#2b2320']]) })(HT(.94, 1.27, .08), s * .49, .675, .055) }) },
    but_co: function (G, t) { bao(G, 'but_co|But')(TR(.05, .05, .75, .5, 14), 0, .525, 0); bao(G, 'but_co|Ngoi')(new THREE.ConeGeometry(.05, .15, 14), 0, .075, 0).rotation.x = 3.1416 },
    giuong: function (G) { var b = bao(G, 'giuong|Khung'); b(H(4.2, .4, 5.9), 0, .9, 0); b(H(4.2, 2.2, .2), 0, 1.1, -2.95); b(H(4.2, 1.5, .2), 0, .75, 2.95); bao(G, 'giuong|Chieu')(H(4, .08, 5.6, 1.4), 0, 1.14, 0) },
    men: function (G, t) { if (t === 'gap') { [0, 1, 2].forEach(function (i) { bao(G, 'men|Men')(H(1.6, .2, 1.2, 2), 0, .12 + i * .22, 0) }); return } var l = t === 'cao' ? 4.6 : 3.3, g = new THREE.PlaneGeometry(3.6, l, 36, 46), p = g.attributes.position; for (var i = 0; i < p.count; i++) { var x = p.getX(i), y = p.getY(i); p.setZ(i, .85 * Math.exp(-Math.pow(x / 1.05, 4)) + .05 * Math.sin(x * 6 + y * 2) + .04 * Math.sin(y * 5)) } g.computeVertexNormals(); uv(g, function (a, b) { return [a * 2, b * 2.6] }); bao(G, 'men|Men')(g, 0, .1, t === 'cao' ? 0 : .65).rotation.x = -1.5708 },
    goi: function (G) { bao(G, 'goi|Goi')(bo(2, .55, 1.1, 3), 0, .27, 0) },
    vach: function (G) { bao(G, 'vach|Vach')(H(9, 8, .3, 4), 0, 4, 0) },
    ghe_me: function (G) { ghe(G, 'ghe_me|Mat', 'ghe_me|Chan', 0, 0) },
    hang_ghe: function (G) { for (var h = 0; h < 2; h++)for (var i = 0; i < 8; i++) if (!(h && i === 4)) ghe(G, 'hang_ghe|Ghe', 'hang_ghe|Ghe', (i - 3.5) * 2.3, h * 6 - 3) },
    san_khau: function (G) { bao(G, 'san_khau|San')(H(20, 1.5, 10, 4), 0, .75, 0); bao(G, 'san_khau|Bac')(H(2, .75, 1, 2), 7, .375, 5.5) },
    phong_sk: function (G) { var v = VL['phong_sk|Phong'], c = chu({ c: anh('phong', v.mau, v.cu), ti: 2 }, [['ĐÊM VĂN NGHỆ', .56, 64, '#f0e3cc']]); bao(G, 'phong_sk|Phong', { khoa: 'chu', anh: c })(dai(18, 9, function (u) { return .04 * Math.sin(u * 56) }, 40), 0, 4.5, 0) },
    mic: function (G, t) { var M = new THREE.Group(); bao(M, 'mic|Can')(TR(.07, .05, .68, .4, 16), 0, .34, 0); bao(M, 'mic|Dau')(CAU(.12), 0, .78, 0); if (t === 'ha') { M.rotation.z = 3.1416; M.position.y = .9 } G.add(M) },
    cong: function (G) { [-4.55, 4.55].forEach(function (x) { bao(G, 'cong|Tru')(H(.9, 8.5, .8, 3), x, 4.25, 0) }); var c = bao(G, 'cong|Canh');[-1, 1].forEach(function (s) { for (var i = 0; i < 5; i++)c(TR(.06, .06, 6.8, 1, 8), s * 4, 3.6, -.3 - i * .45);[.5, 3.6, 6.7].forEach(function (y) { c(H(.12, .14, 2.1, 1), s * 4, y, -1.2) }) }) },
    rao: function (G, t, o) { var n = o && o.ngan ? 7 : 17; for (var i = 0; i < n; i++)bao(G, 'rao|Nan')(H(.9, 6.8, .14, 1.7 + .2 * bam(i, 1)), (i - (n - 1) / 2) * 1.2, 3.4, 0);[.25, 6.55].forEach(function (y) { bao(G, 'rao|Ngang')(H(n * 1.2 - .3, .35, .12, 2, true), 0, y, -.12) }) },
    cay_bang: function (G) { bao(G, 'cay_bang|Goc')(TR(.45, .9, 11, 2.2, 18), 0, 5.5, 0); var t = bao(G, 'cay_bang|Tan'); [[7.8, 6], [10.6, 4.6], [13.2, 3]].forEach(function (a) { for (var i = 0; i < 7; i++) { var k = i / 7 * 6.28, r = a[1] * .55; t(bo(a[1] * .9, 1.5, a[1] * .9, 3), Math.cos(k) * r, a[0] + .4 * bam(i, a[1]), Math.sin(k) * r) } t(bo(a[1], 1.7, a[1], 3), 0, a[0] + .5, 0) }) },
    la_bay: function (G, t) { for (var i = 0; i < 9; i++) { var k = i / 9 * 6.28, r = t === 'sach' ? 4.3 + bam(i, 4) : .5 + 1.6 * bam(i, 4); laTam(G, 'la_bay|La', Math.cos(k) * r, t === 'sach' ? .05 : .3 + 1.8 * bam(i, 5), Math.sin(k) * r, 1, i) } },
    dong_la: function (G) { var g = new THREE.SphereGeometry(1, 28, 12, 0, 6.2832, 0, 1.5708), p = g.attributes.position; for (var i = 0; i < p.count; i++)p.setXYZ(i, p.getX(i) * 1.02, p.getY(i) * (.66 + .04 * bam(i, 3)), p.getZ(i) * 1.02); g.computeVertexNormals(); bao(G, 'dong_la|Dong')(g, 0, 0, 0); for (i = 0; i < 60; i++) { var k = bam(i, 11) * 6.28, r = Math.sqrt(bam(i, 12)) * .9; laTam(G, 'dong_la|La', Math.cos(k) * r, .66 * Math.sqrt(1 - r * r) + .03, Math.sin(k) * r, .5, i) } },
    cua_nha: function (G, t) { var k = bao(G, 'cua_nha|Khung'), w = bao(G, 'cua_nha|Tuong');[-1.8, 1.8].forEach(function (x) { k(H(.2, 7.3, .4), x, 3.65, 0); w(H(.8, 8.2, .3, 3), x * 1.28, 4.1, -.02) }); k(H(3.8, .2, .4, 2, true), 0, 7.2, 0); w(H(3.6, .9, .3, 3), 0, 7.75, -.02); var B = new THREE.Group(); bao(B, 'cua_nha|Canh')(H(3.4, 7.1, .18, 2.4, true), 1.7, 3.55, 0); B.position.x = -1.7; B.rotation.y = t === 'mo' ? 1.25 : 0; B.name = 'canh'; G.add(B) },
    ba_lo: function (G) { var b = bao(G, 'ba_lo|Than'); b(bo(1.1, 1.3, .42, 3), 0, .65, 0); b(bo(.8, .55, .16, 2), 0, .38, .2); [-.28, .28].forEach(function (x) { bao(G, 'ba_lo|Quai')(H(.14, 1.1, .06, .5), x, .7, -.23) }) },
    den_ngu: function (G, t) { bao(G, 'den_ngu|De')(TR(.1, .18, .4, .4, 14), 0, .2, 0); bao(G, 'den_ngu|Bong', { khoa: t, tat: t === 'tat' })(CAU(t === 'mo' ? .2 : .26), 0, .62, 0) },
    vet_choi: function (G, t) { var b = bao(G, 'vet_choi|Vet'); b(H(8, .03, 8, 2), 0, 0, 0); if (t === 'vet') for (var i = 0; i < 26; i++) { var m = b(H(.1, .04, 3.4, 1), -3.7 + i * .29, .03, (i % 2 ? 1 : -1) * 1.1); m.rotation.y = .25 } },
    den_ngo: function (G, t) { bao(G, 'den_ngo|Can')(H(1.6, .12, .12, 1), 0, .5, 0); bao(G, 'den_ngo|Can')(new THREE.ConeGeometry(.3, .3, 20, 1, true), .5, .36, 0); bao(G, 'den_ngo|Bong', { khoa: t, tat: t === 'tat' })(CAU(.15), .5, .22, 0) },
    den_sk: function (G, t) { bao(G, 'den_sk|Vo')(H(12, .1, .1, 1), 0, .65, 0); for (var i = 0; i < 5; i++) { var x = (i - 2) * 2.6; bao(G, 'den_sk|Vo')(TR(.2, .33, .5, 1), x, .36, 0).rotation.x = -.3; bao(G, 'den_sk|Bong', { khoa: t, tat: t === 'tat' })(TR(.27, .27, .05, 1), x, .1, .08).rotation.x = -.3 } }
  };
  function dung(ma, t, o) { var G = new THREE.Group(); if (!D[ma] && o && o.hop) { var b = o.hop; G.add(new THREE.Mesh(new THREE.BoxGeometry(Math.max(b[0], .02), Math.max(b[1], .02), Math.max(b[2], .02)), new THREE.MeshLambertMaterial({ color: parseInt(b[3] || '2a3a44', 16) }))); G.name = ma; G.userData.ma = ma; G.userData.hop = 1; return G }   // N3-7: khối mặt bằng chưa có mẫu 3D đi theo người (thu_vai.theo_nguoi): hộp tâm ở gốc
    if (!D[ma]) throw Error('chưa có món ' + ma); D[ma](G, t, o); G.name = ma; G.userData.ma = ma; G.userData.tt = t; return G }
  function rung(G, s, m) { m = m === undefined ? G.userData.muc || 0 : m; G.traverse(function (x) { if (x.name === 'mang' || x.name === 'lo') x.position.z = (x.name === 'mang' ? .46 : .42) + m * .022 * Math.sin(s * 14) }); if (m > 2) G.position.x = .015 * m * Math.sin(s * 40); else G.position.x = 0 }
  return { dung: dung, rung: rung, vatLieu: vl, anh: anh, mon: Object.keys(D), ten_anh: Object.keys(F) }
}
