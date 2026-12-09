/* Người Gà R6 cho thử vai + phát thử (three.js r128), giống trang "Xem động tác kho 3D": 6 phần lưới cứng (không khuỷu/gối),
   tư thế vẫn là 6 khối của máy động tác kho dope; mặt là ảnh Tuan Emotion Face dán cong trên trụ đầu.
   Cần GA_R6 (tools/kit/ga_r6.py js_du_lieu, nhúng trước file này): phan[0] đầu {pos, uv, idx} (UV ga.png), phan[1..5] thân/chân/tay
   {pos tách theo tam giác, f mặt hộp trội [+x,-x,+y,-y,+z,-z], uvb (u, v) trên mặt đó}; chuan = cỡ khối người lớn; mat = {y, a, r} dải mặt.
   NGUOI_3D(THREE, S, v, MAT): v.sz = 6 cỡ khối (đầu, thân, chân T, chân P, tay T, tay P) -> mỗi phần phóng v.sz / chuan;
   v.mau = [da, áo, quần, tóc]; v.ga = 1: vai Gà giữ đầu Gà (vàng, chỏm, băng đô, nền ga.png), vai khác đầu trơn (GA_R6.phan[0].idx_tron) màu v.mau[0]; v.mu = {kieu, mau}: mũ vải; MAT = {khoá: dataURI} gồm mặt ("nhóm-mã", nền trong suốt), 'ga:nen' (ga.png bỏ mặt cười).
   v.tex = {ao, quan: khoá atlas, vung: {mặt: [u, v, rộng, cao], v từ trên}} (tools/kit/ve_texture_vai.py, vẽ bằng tool V3.2):
   có thì áo dán thân + tay, quần dán chân (mặt trước -z, phải nhân vật +x); đáy tay màu da, đỉnh chân màu quần;
   không có hoặc thiếu ảnh thì thân/tay màu áo, chân màu quần (phẳng). Trả mảng 6 nhóm; mảng mang P.mat (vật liệu mặt).
   doi_mat(P, khoa): đổi ảnh mặt; mỗi khoá nạp một texture; mặt ẩn tới khi có ảnh (không vẽ mặt giả). */
var _MAT_KHO = new WeakMap(), _MAT_CHO = [], _TEX_KHO = new WeakMap(), _GEO = {};
var _GA_TEN = { 1: ['than_R', 'than_L', 'than_U', 'than_U', 'than_B', 'than_F'], 2: ['chan_R', 'chan_L', 'quan', 'chan_D', 'chan_B', 'chan_F'],
  4: ['tay', 'tay', 'tay_U', 'da', 'tay', 'tay'] };
_GA_TEN[3] = _GA_TEN[2]; _GA_TEN[5] = _GA_TEN[4];
var _GA_DA = 0xffe000;   // da Gà (ga.png), như chỗ trong suốt của atlas (thu_vai.bang_mat)
function _anh(P, khoa) {   // một texture cho mỗi ảnh trong MAT (dùng chung mọi người, mọi phần)
  var kho = _TEX_KHO.get(P.MAT); if (!kho) { kho = {}; _TEX_KHO.set(P.MAT, kho); }
  if (!kho[khoa]) {
    var im = new Image(), t = kho[khoa] = new P.THREE.Texture(im); t.generateMipmaps = false; t.minFilter = P.THREE.LinearFilter;
    _MAT_CHO.push(new Promise(function (ok) { im.onload = function () { t.needsUpdate = true; ok(); }; im.onerror = ok; }));
    im.src = P.MAT[khoa]; if (im.complete && im.naturalWidth) t.needsUpdate = true;
  }
  return kho[khoa];
}
function nap_truoc(THREE, MAT) {   // nạp trước mọi atlas + nền Gà (một lần cho mỗi MAT) để cho_mat chờ đủ: trang gọi lúc khởi động, vì người dựng lười khi tua tới câu (câu đầu có thể không có vai)
  MAT = MAT || {}; if (_TEX_KHO.get(MAT)) return; var P = { THREE: THREE, MAT: MAT };
  for (var k in MAT) if (/^(tex|ga):/.test(k)) _anh(P, k);
}
function cho_mat() { return Promise.all(_MAT_CHO); }   // chờ mọi texture đã yêu cầu nạp xong (chụp lưới / ảnh tĩnh gọi trước khi vẽ lần cuối)
function _geo_dau(THREE, tron) {   // tron: đầu trơn (idx_tron: bỏ chỏm, băng đô) cho mọi vai không phải Gà
  var k = tron ? 'dau_tron' : 'dau';
  if (!_GEO[k]) {
    var p = GA_R6.phan[0], g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(p.pos, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(p.uv, 2));
    g.setIndex(tron && p.idx_tron ? p.idx_tron : p.idx); g.computeVertexNormals(); _GEO[k] = g;
  }
  return _GEO[k];
}
function _mu(THREE, mu) {   // mũ vải (v.mu = {kieu: 'vai', mau}): chóp tròn trên đỉnh đầu trơn (đỉnh y 0,54) + lưỡi trai phía trước (-z); con của đầu nên phóng theo đầu
  var M = new THREE.MeshLambertMaterial({ color: parseInt(mu.mau || 'e8731a', 16) }), G = new THREE.Group();
  var than = new THREE.Mesh(new THREE.CylinderGeometry(.83, .85, .3, 28), M); than.position.set(0, .6, -.07);
  var chop = new THREE.Mesh(new THREE.SphereGeometry(.83, 28, 8, 0, Math.PI * 2, 0, Math.PI / 2), M); chop.scale.y = .42; chop.position.set(0, .75, -.07);
  var luoi = new THREE.Mesh(new THREE.CylinderGeometry(.7, .7, .05, 24, 1, false, Math.PI / 2, Math.PI), M); luoi.scale.z = 1.25; luoi.position.set(0, .47, -.6); luoi.rotation.x = -.12;
  G.add(than, chop, luoi); return G;
}
function _geo_hop(THREE, k, vung) {   // thân/chân/tay: vung có thì uv = vùng atlas theo mặt hộp, tam giác mặt màu phẳng xếp sau (nhóm vật liệu 1)
  var khoa = k + '|' + (vung ? JSON.stringify(vung) : '');
  if (_GEO[khoa]) return _GEO[khoa];
  var h = GA_R6.phan[k], ten = _GA_TEN[k], pos = [], uv = [], phang = [], g = new THREE.BufferGeometry();
  function them(t, ra) {
    var u = vung && vung[ten[h.f[t]]];
    for (var j = 0; j < 3; j++) {
      var d = 3 * t + j; ra.p.push(h.pos[3 * d], h.pos[3 * d + 1], h.pos[3 * d + 2]);
      ra.u.push(u ? u[0] + h.uvb[2 * d] * u[2] : 0, u ? 1 - u[1] - u[3] + h.uvb[2 * d + 1] * u[3] : 0);
    }
  }
  var A = { p: pos, u: uv }, B = { p: [], u: [] };
  for (var t = 0; t < h.f.length; t++) { var ph = vung && !vung[ten[h.f[t]]]; if (ph) phang.push(t); them(t, ph ? B : A); }
  var n0 = pos.length / 3;
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos.concat(B.p), 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(uv.concat(B.u), 2));
  if (vung) { g.addGroup(0, n0, 0); if (phang.length) g.addGroup(n0, 3 * phang.length, 1); }
  g.computeVertexNormals(); return _GEO[khoa] = g;
}
function NGUOI_3D(THREE, S, v, MAT) {
  var P = [], M = function (h) { return new THREE.MeshLambertMaterial({ color: typeof h === 'number' ? h : parseInt(h, 16) }); };
  P.THREE = THREE; P.MAT = MAT || {}; P.khoa = null;
  nap_truoc(THREE, P.MAT);
  var T = v.tex && P.MAT[v.tex.ao] && P.MAT[v.tex.quan] ? v.tex : null, C = GA_R6.chuan;
  v.sz.forEach(function (s, i) {
    var G = new THREE.Group(), m;
    if (i === 0) {
      m = v.ga ? new THREE.Mesh(_geo_dau(THREE), P.MAT['ga:nen'] ? new THREE.MeshLambertMaterial({ map: _anh(P, 'ga:nen'), alphaTest: .1 }) : M(_GA_DA))
        : new THREE.Mesh(_geo_dau(THREE, true), M(v.mau[0]));   // vai thường: đầu trơn màu da hồ sơ (04/12), không chỏm, không băng đô
      if (!v.ga && v.mu) m.add(_mu(THREE, v.mu));
      var D = GA_R6.mat, tl = (D.w || D.a) / D.r,   // dải cong ôm mặt trụ trước (-z) của đầu, dưới băng đô; con của đầu nên phóng theo đầu
        fm = new THREE.MeshBasicMaterial({ transparent: true, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2, visible: false }),
        gm = new THREE.CylinderGeometry(D.r, D.r, D.a, 24, 1, true, Math.PI - tl / 2, tl), mt = new THREE.Mesh(gm, fm);
      if (D.v) { var ua = gm.attributes.uv; for (var q = 0; q < ua.count; q++) ua.setY(q, 1 - D.v[1] + ua.getY(q) * (D.v[1] - D.v[0])); } mt.position.y = D.y; m.add(mt); P.mat = fm;
    } else {
      var ao = i === 1 || i > 3, mau = ao ? v.mau[1] : v.mau[2];
      m = T ? new THREE.Mesh(_geo_hop(THREE, i, T.vung), [new THREE.MeshLambertMaterial({ map: _anh(P, ao ? T.ao : T.quan) }), M(ao ? (v.ga ? _GA_DA : v.mau[0]) : v.mau[2])])
        : new THREE.Mesh(_geo_hop(THREE, i, null), M(mau));
    }
    m.scale.set(s[0] / C[i][0], s[1] / C[i][1], s[2] / C[i][2]); G.add(m);
    G.traverse(function (x) { x.castShadow = true; });
    S.add(G); P.push(G);
  });
  return P;
}
function doi_mat(P, khoa) {
  if (!P || !P.mat || !khoa || P.khoa === khoa) return;
  var u = P.MAT[khoa]; if (!u) return;
  var kho = _MAT_KHO.get(P.MAT); if (!kho) { kho = {}; _MAT_KHO.set(P.MAT, kho); }
  var t = kho[khoa];
  if (!t) {
    var im = new Image(); t = new P.THREE.Texture(im); t.generateMipmaps = false; t.minFilter = P.THREE.LinearFilter;
    _MAT_CHO.push(new Promise(function (ok) { im.onload = function () { t.needsUpdate = true; ok(); }; im.onerror = ok; })); im.src = u; if (im.complete && im.naturalWidth) t.needsUpdate = true;
    kho[khoa] = t;
  }
  P.mat.map = t; P.mat.color.setHex(0xffffff); P.mat.visible = true; P.mat.needsUpdate = true; P.khoa = khoa;
}
