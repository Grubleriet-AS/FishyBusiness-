// The boat models' numbers in Node (moved from tests/vessel3d.py 01.11.2026, Jonas: «flytt tallsjekkene til en rask Node-test»): each type
// with a model is built from src/data/ as the page builds it (vessel3d.js needs no WebGL), and checked as vessel3d.py checked it in
// SwiftShader: the points near and in the middle version against the budget, no NaN, the hull's length and beam against VESSELS, every
// place the 3D view needs, and the local fleet's kit models (scale, budget, livery). vessel3d.py keeps the pictures, the showroom and
// another player's boat.
export const scripts = ['js/vessel3d.js'];
export const data = true;

export default function (t){
  const {VESSELS, vesselSpec, glbHas, glbPart, buildVesselModel, FLEET, npcKit, npcModel} = t.K;
  const types = Object.keys(VESSELS).filter(k => vesselSpec(k) && (!vesselSpec(k).hand || glbHas(k)));
  t.ok(types.length >= 15, 'typene med modell: ' + types.length);
  for (const k of types){
    const V = VESSELS[k], m = buildVesselModel(k, 2), mid = buildVesselModel(k, 1).o.p.length / 3, verts = m.o.p.length / 3;
    const nan = m.o.p.some(x => !isFinite(x)) || m.o.n.some(x => !isFinite(x));
    // a detailed model from tools/boats is drawn as triangles without shared corners: about three points to a triangle. Your own boat near
    // (lod 2) up to some 300 000 triangles since F1 (30.10.2026), its middle version (lod 1: lodm, else lod0) at 120 000 points
    const budget = m.glb ? 900000 : V.cls === 'hav' ? 45000 : 25000, bmid = m.glb ? 120000 : budget;
    t.ok(verts <= budget && mid <= bmid && !nan, `${k}: ${verts} punkter nær (budsjett ${budget}), ${mid} middels (budsjett ${bmid}), uten NaN`);
    if (m.glb){
      // the hull from 0.3 m under the waterline to 1.5 m over it (the fender strake, the stem up to it), without the bow roller, the riding
      // sail's boom and the gantry over the stern; a raked stem over a bulb makes it up to 6 % shorter than the length over all
      const H = glbPart(k, 'lod0') || m.o; let z0 = 1e9, z1 = -1e9, x0 = 1e9, x1 = -1e9;
      for (let i = 0; i < H.p.length; i += 3){ const y = H.p[i + 1]; if (y < -0.3 || y > 1.5) continue; const x = H.p[i], z = H.p[i + 2]; z0 = Math.min(z0, z); z1 = Math.max(z1, z); x0 = Math.min(x0, x); x1 = Math.max(x1, x); }
      const len = z1 - z0, beam = x1 - x0, need = ['eye', 'skipperAt', 'crewSpots', 'lights', 'hauler', 'pole', 'deck', 'stern', 'bow'], miss = need.filter(q => !m.geo || m.geo[q] == null);
      t.ok(-0.06 < (len - V.len) / V.len && (len - V.len) / V.len < 0.03 && Math.abs(beam - V.beam) / V.beam < 0.05 && !miss.length,
        `${k} (GLB): skroget ${len.toFixed(2)} × ${beam.toFixed(2)} m mot ${V.len} × ${V.beam}` + (miss.length ? ', mangler ' + miss.join(', ') : ', alle plassene finnes'));
    } else {
      let z0 = 1e9, z1 = -1e9; for (let i = 2; i < m.o.p.length; i += 3){ z0 = Math.min(z0, m.o.p[i]); z1 = Math.max(z1, m.o.p[i]); }
      t.ok(Math.abs(z1 - z0 - V.len) / V.len < 0.08, `${k}: modellen er ${(z1 - z0).toFixed(2)} m lang mot ${V.len}`);
    }
  }
  // the local fleet: each boat on the nearest kit model within 30 % of her length and beam, the versions within their budgets, liveries
  const kits = FLEET.map(f => { const k = npcKit(f.L, f.B), V = VESSELS[k]; return [f.n, k, f.L / V.len, f.B / V.beam]; });
  t.ok(kits.every(q => q[1] && q[2] >= 0.75 && q[2] <= 1.3 && q[3] >= 0.75 && q[3] <= 1.3), 'hver båt i lokalflåten får en modell innenfor 30 % av lengden og bredden', kits.filter(q => !(q[2] >= 0.75 && q[2] <= 1.3 && q[3] >= 0.75 && q[3] <= 1.3)));
  for (const k of [...new Set(kits.map(q => q[1]))]){
    const near = npcModel(k, 1, 1), far = npcModel(k, 0.3, 2), a = near.o.p.length / 3, b = far.o.p.length / 3, g = !!near.glb;
    t.ok(a <= (g ? 120000 : 25000) && b <= (g ? 12000 : 6000), `lokalflåten ${k}: ${a} punkter nær (${g ? 120000 : 25000}), ${b} fjern (${g ? 12000 : 6000})`);
  }
  const c0 = npcModel('sjark', 0.3, 0).o.c, c1 = npcModel('sjark', 0.3, 1).o.c; let d = 0; for (let i = 0; i < c0.length; i++) if (Math.abs(c0[i] - c1[i]) > 1e-3) d++;
  t.ok(d > 0, 'utgavene (livery) endrer fargene');
  // the painted places on every hull (07.11.2026: the ringnotbåt had no place for the company logo, so it was never drawn on her): the
  // logo, the registration mark and the call sign on both sides, and the logo on none of the name, the mark and the call sign
  const {logoStrips, markStrips, callStrips, nameStrips, stripProud, stripPaint} = t.K;
  const box = s => { const P = s[0].concat(s[1]), z = P.map(p => p[2]), y = P.map(p => p[1]); return [Math.min(...z), Math.max(...z), Math.min(...y), Math.max(...y), Math.sign(P.reduce((a, p) => a + p[0], 0))]; };
  const all = Object.keys(VESSELS), miss = all.filter(k => !(logoStrips(k) && markStrips(k) && callStrips(k)));
  t.ok(!miss.length, `hver type (${all.length}) har plass til rederilogoen, registreringsmerket og kallesignalet på skroget` + (miss.length ? ', mangler: ' + miss.join(', ') : ''));
  const laps = []; for (const k of all){ const L = logoStrips(k); if (!L) continue;
    for (const [n, st] of [['navnet', nameStrips(k)], ['merket', markStrips(k)], ['kallesignalet', callStrips(k)]]) if (st && L.some(a => st.some(b => { const p = box(a), q = box(b); return p[4] === q[4] && p[0] < q[1] && p[1] > q[0] && p[2] < q[3] && p[3] > q[2]; }))) laps.push(k + ' på ' + n); }
  t.ok(!laps.length, 'logoen ligger ikke på navnet, merket eller kallesignalet' + (laps.length ? ': ' + laps.join(', ') : ''));
  // the ringnotbåt's logo stands on the blue band of her topsides near midships, on each side: no porthole, outlet or strake under it
  // or within a quarter of its height round it, one even hull paint
  const {stripBare} = t.K, R = logoStrips('ringnot38'), Rb = R && R.map(box), z0 = Math.min(...t.K.HULLT.ringnot38.flatMap(q => [q[2], q[5], q[8]])), Lr = VESSELS.ringnot38.len;
  t.ok(R && R.every(s => { const p = stripPaint('ringnot38', s); return !stripProud('ringnot38', s) && !stripBare('ringnot38', s) && p && p.even >= 0.9 && p.zone1 >= 0.9; })
    && Rb.every(b => b[3] - b[2] >= 0.9 && Math.abs((b[0] + b[1]) / 2 - z0 - Lr / 2) < 0.15 * Lr),
    'ringnot38: logoen nær midtskips på skrogets egen maling, uten koøyer, utløp eller lister under eller rundt den på noen side, minst 0,9 m høy'
    + (R ? ' (' + Rb.map((b, i) => `${i ? 'babord' : 'styrbord'} ${(b[3] - b[2]).toFixed(2)} m, z ${b[0].toFixed(2)}–${b[1].toFixed(2)}, y ${b[2].toFixed(2)}–${b[3].toFixed(2)}`).join('; ') + ')' : ''));
  // (28.12.2026) the old wooden boat unpainted: her mark on the bows and her name on the quarters are light letters, so the wood under
  // them must be dark enough to read them in the sun (on the bare planks, 0.3-0.4 light, they could not be read), on both sides; and
  // the name lies on her planks, not floating off them
  { const {namePlaces, placeRGB, markRGB, stripOut} = t.K, li = c => 0.3 * c[0] + 0.59 * c[1] + 0.11 * c[2], pl = namePlaces('trebat'), lum = markStrips('trebat').map(s => li(stripPaint('trebat', s).rgb)).concat(pl.map(p => li(p.paint.rgb)));
    t.ok(lum.length === 4 && lum.every(l => l < 0.28), 'trebåten umalt: merket og navnet står på mørke felt på begge sider (' + lum.map(l => l.toFixed(2)).join(', ') + ')');
    t.ok(pl.every(p => p.kind === 'quarter' && p.B.every(q => q[2] > 0)) && Math.sign(pl[0].B[0][0]) !== Math.sign(pl[1].B[0][0]), 'trebåten: navnet står på akterskarpen, ett på hver side');
    const T = t.K.HULLT.trebat, far = pl.flatMap(p => [p.B, p.T].flatMap(r => r.map(q => { let d = 9; for (const f of T){ if (Math.abs((f[2] + f[5] + f[8]) / 3 - q[2]) > 0.12) continue; const u = [f[3] - f[0], f[4] - f[1], f[5] - f[2]], v = [f[6] - f[0], f[7] - f[1], f[8] - f[2]], n = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], l = Math.hypot(...n); if (l < 1e-9) continue;
      const w = [Math.abs(q[0]) - f[0], q[1] - f[1], q[2] - f[2]], h = (w[0] * n[0] + w[1] * n[1] + w[2] * n[2]) / l, P = w.map((c, k) => c - h * n[k] / l), uu = u[0] * u[0] + u[1] * u[1] + u[2] * u[2], uv = u[0] * v[0] + u[1] * v[1] + u[2] * v[2], vv = v[0] * v[0] + v[1] * v[1] + v[2] * v[2], pu = P[0] * u[0] + P[1] * u[1] + P[2] * u[2], pv = P[0] * v[0] + P[1] * v[1] + P[2] * v[2], D = uu * vv - uv * uv, a = (vv * pu - uv * pv) / D, b = (uu * pv - uv * pu) / D;
      if (a > -0.02 && b > -0.02 && a + b < 1.02) d = Math.min(d, Math.abs(h)); } return d; })));
    t.ok(Math.max(...far) < 0.02, 'trebåten: navnet ligger på bordene, høyst 2 cm utenfor (' + Math.max(...far).toFixed(3) + ' m)');
    // (28.12.2026) the name on the quarters in one ink on both sides; the bare aluminium boat's came out black to starboard and white to port
    { const {nameInkLight} = t.K, two = all.map(k => [k, namePlaces(k).filter(p => p.kind === 'quarter').map(p => nameInkLight(placeRGB(k, p)))]).filter(r => r[1].length);
      t.ok(two.length >= 2 && two.every(r => r[1].length === 2 && r[1][0] === r[1][1]), 'navnet på akterskarpen har samme farge på begge sider (' + two.map(r => r[0] + ' ' + r[1].map(l => l ? 'hvit' : 'svart').join('/')).join(', ') + ')'); }
    t.ok(pl.every(p => li(placeRGB('trebat', p)) < 0.28 && placeRGB('trebat', p, {hull:[0.9, 0.9, 0.9]})[0] === 0.9) && markRGB('trebat', {hull:[0.9, 0.9, 0.9]})[0] === 0.9, 'fargen under skriften er den som er der, og skrogets når skroget er malt');
    // the light on the letters: every strip of every type faces out from her own side, forward off the house, aft off the stern
    const bad = []; for (const k of all){ for (const [n, st] of [['merket', markStrips(k)], ['kallesignalet', callStrips(k)], ['logoen', logoStrips(k)]]) for (const s of st || []) if (stripOut(...s)[0] * Math.sign(s[0][0][0]) < 0.5) bad.push(k + ' ' + n);
      for (const p of namePlaces(k)){ const o = stripOut(p.B, p.T); if (p.kind === 'house' ? o[2] > -0.5 : p.kind === 'stern' ? o[2] < 0.5 : o[0] * Math.sign(p.B[0][0]) < 0.5) bad.push(k + ' navnet ' + p.kind); } }
    t.ok(!bad.length, 'skriften på alle typene vender ut fra sin egen side, så den får lyset som maling der får' + (bad.length ? ': ' + bad.join(', ') : '')); }
  // (28.12.2026) the mark and the call sign are drawn on a picture four times as wide as it is high (view3d/13-instruments.js markTex): a
  // model's own places must have that shape, or the letters are squashed (the snekke's mark stood in a strip seven times as long as high).
  // Seen red against that model.
  // And on one paint, not half on a band (red for kyst15, 0.79, before sideStrip followed the lower rail past a shelter's end).
  // (29.12.2026) And the paint is always found: a strip inside one big face had none, and the letters took the hull's colour for it, so the
  // 15 m boat's mark came out white on her white topside. Seen red against that code (kyst15, both marks and a call sign)
  { const len = r => r.slice(1).reduce((a, p, i) => a + Math.hypot(...p.map((v, k) => v - r[i][k])), 0), asp = ([B, T]) => len(B) / (B.reduce((a, p, i) => a + Math.hypot(...p.map((v, k) => v - T[i][k])), 0) / B.length), bad = [];
    for (const k of all) for (const [n, st] of [['merket', markStrips(k)], ['kallesignalet', callStrips(k)]]) for (const s of st || []) { const P = stripPaint(k, s); if (asp(s) < 2.8 || asp(s) > 5.4 || !P || P.even < 0.88) bad.push(k + ' ' + n + ' ' + asp(s).toFixed(1) + ' ' + (P ? P.even.toFixed(2) : '-')); }
    t.ok(!bad.length, 'merket og kallesignalet på alle typene står på felt med bokstavenes egen form (4:1, innen en tredel) og på én farge' + (bad.length ? ': ' + bad.join(', ') : '')); }
  // (28.12.2026) nothing of the hull stands out through the name or the home port on the stern: a lapped plank's lower edge cut every letter
  // in two on the snekke. Seen red against that code (2 mm through, on a strip 12 mm off the planks)
  { const {facingTris, rayZ, namePlaces} = t.K, out = [];
    for (const k of all){ const pl = namePlaces(k).filter(p => p.kind === 'stern'), P = pl.length && glbPart(k, 'lod0'); if (!P) continue;
      const T = facingTris(P, 1, v => P.zone && [1, 2, 3].includes(P.zone[v])); let d = -1;
      for (const p of pl) p.B.forEach((b, i) => { const c = p.T[i]; for (let j = 1; j < 24; j++){ const f = j / 24, z = b[2] + (c[2] - b[2]) * f, h = rayZ(T, b[0], b[1] + (c[1] - b[1]) * f, 1, z - 0.3, z + 0.04); if (h) d = Math.max(d, h.z - z); } });
      if (d > 0.001) out.push(k + ' ' + (d * 1000).toFixed(0) + ' mm'); }
    t.ok(!out.length, 'ingen plankekant skjærer gjennom navnet på hekken' + (out.length ? ': ' + out.join(', ') : '')); }
  // (28.12.2026) the live screens at the wheel (geo.scr, 13-instruments.js drawScreens): each reads from port to starboard and upwards, faces
  // the skipper's eye and is within his arm's reach. Seen red with the plotter's corners the other way round
  { const w = [], bad = []; for (const k of all){ const G = t.K.geoOf(k), A = G && !G.hand && G.scr; if (!A) continue; w.push(k);
      for (const [n, q] of Object.entries(A)){ const u = q[1].map((v, i) => v - q[0][i]), v = q[3].map((c, i) => c - q[0][i]), f = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]], c = [0, 1, 2].map(i => (q[0][i] + q[2][i]) / 2), e = G.eye.map((x, i) => x - c[i]), d = Math.hypot(...e);
        if (!(u[0] > 0.05 && v[1] > 0.01 && (f[0] * e[0] + f[1] * e[1] + f[2] * e[2]) / d / Math.hypot(...f) > 0.5 && d < 1.3)) bad.push(k + ' ' + n); } }
    t.ok(w.includes('snekke') && !bad.length, 'de levende skjermene ved rattet vender mot øyet og leses riktig vei (' + w.join(', ') + ')' + (bad.length ? ': ' + bad.join(', ') : '')); }
  // (29.12.2026) the deck map is made from the middle version of a model. Nobody stands on glass: the new snekke's raked windscreen counted as a
  // floor and joined her deck to the coach roof and the hard top (seen red against that). And the floor at the wheel is the one the model names
  // (anchors.skipperAt): the new plastsjark's middle version had no sole in the wheelhouse, and the map gave the skipper the hull's bottom, 0.6 m
  // too low (seen red with that model)
  { const glas = [], feil = [], ror = []; for (const k of all){ const m = t.K.vesselModel(k), G = m && m.geo, M = m && t.K.deckMap(k); if (!M) continue; const Q = m.glass && m.glass.p || [], at = new Map();
      for (let q = 0; q + 9 <= Q.length; q += 9){ const [ax, ay, az, bx, by, bz, cx, cy, cz] = Q.slice(q, q + 9), D = (bx - ax) * (cz - az) - (cx - ax) * (bz - az); if (Math.abs(D) < 1e-9) continue;
        for (let i = Math.floor((Math.min(ax, bx, cx) - M.x0) / M.c); i <= (Math.max(ax, bx, cx) - M.x0) / M.c; i++) for (let j = Math.floor((Math.min(az, bz, cz) - M.z0) / M.c); j <= (Math.max(az, bz, cz) - M.z0) / M.c; j++){
          const x = M.x0 + (i + 0.5) * M.c, z = M.z0 + (j + 0.5) * M.c, u = ((x - ax) * (cz - az) - (cx - ax) * (z - az)) / D, w = ((bx - ax) * (z - az) - (x - ax) * (bz - az)) / D; if (u < 0 || w < 0 || u + w > 1) continue;
          const c = j * M.nx + i; (at.get(c) || at.set(c, []).get(c)).push(ay + u * (by - ay) + w * (cy - ay)); } }
      let n = 0; for (const [c, Y] of at) if (M._floors[c] && Y.some(y => M._floors[c].some(f => Math.abs(f[0] - y) < 0.001))) n++; if (n) glas.push(k + ' ' + n);
      const D = t.K.deckPoints(k); if (G.hand || !G.skipperAt || !D || !D.ror) continue; ror.push(k); const d = M.at(D.ror.k)[1] - G.skipperAt[1]; if (Math.abs(d) > 0.12) feil.push(k + ' ' + d.toFixed(2)); }
    t.ok(!glas.length, 'dekkskartet regner aldri glass som gulv' + (glas.length ? ' (ruter): ' + glas.join(', ') : ''));
    t.ok(ror.length >= 10 && !feil.length, 'gulvet ved rattet er der modellen sier skipperen står (' + ror.length + ' båter)' + (feil.length ? ': ' + feil.join(', ') : '')); }
  // The places along her rail where the crew take their breaks lie on both sides as the rail does (29.12.2026: every second of a list from
  // forward to aft put them on one side: seen red on eight boats, the teinekat with all ten to port, the pelagisk and the snekke among them; crewclip's
  // lunch on the new snekke found it), and who fills her tank stands within reach of the filler, not on the steps down
  // to the cabin (seen red with the snekke's filler at 4.36 m, 1.44 m over the feet). Reckoned of the places clear of her own fish tubs
  // (1.2 x 1.0 m), her ice box and where the gear goes over the stern (leanFree); a tenth too narrow for a body as she rolls may go to another side (kyst15's side deck past the house)
  { const skeiv = [], lavt = []; let nl = 0, nf = 0;
    for (const k of types){ const M = t.K.deckMap(k), D = t.K.deckPoints(k), G = t.K.geoOf(k); if (!M || !D || !D.lean || !D.leanAll) continue;
      const Q = G.kit || {}, ved = l => { const p = M.at(l.k); return (Q.iskasse && Math.hypot(p[0] - Q.iskasse[0], p[2] - Q.iskasse[2]) < 0.5) || (Q.tubs || []).some(q => { const x = p[0] - q[0], z = p[2] - q[2], c = Math.cos(q[3] || 0), n = Math.sin(q[3] || 0); return Math.abs(x * c - z * n) < 0.7 && Math.abs(x * n + z * c) < 0.8; }); };
      const fri = D.leanFree || D.leanAll, del = L => [0, 1, 2].map(q => L.filter(l => (l.h > 3 ? 2 : l.h > 0 ? 1 : 0) === q).length / L.length);
      if (D.lean.some(ved)) skeiv.push(k + ' ved karet eller isboksen'); if (fri.length >= 10){ nl++; const a = del(fri), b = del(D.lean); if (a.some((v, i) => Math.abs(v - b[i]) > 0.17)) skeiv.push(k + ' ' + b.map(v => v.toFixed(1)).join('/') + ' av ' + a.map(v => v.toFixed(2)).join('/')); }
      if (G.filler && D.filler){ nf++; const d = G.filler[1] - M.at(D.filler.k)[1]; if (d > 1.2) lavt.push(k + ' ' + d.toFixed(2)); } }
    t.ok(nl >= 15 && !skeiv.length, 'pauseplassene langs rekka fordeler seg som rekka på babord, styrbord og akter (' + nl + ' båter)' + (skeiv.length ? ': ' + skeiv.join(', ') : ''));
    t.ok(nf >= 15 && !lavt.length, 'den som fyller tanken, når fyllingen fra der han står (' + nf + ' båter)' + (lavt.length ? ': ' + lavt.join(', ') : '')); }
  // TP1 (steg 108): another player's model is keyed on the part of her paint code that changes it (livPaint: h o d r t v s g x), not on
  // her registration mark, logo or flag, so two boats painted alike share one model; a partner's design ('x:') is a model of its own.
  // Seen red 13.11.2026 against vessel3d.js before the change: npcModel gave each code its own model.
  const {livPaint, livFlag} = t.K;
  const A = 'h:kobolt;r:hvit;f:SE.vimpel;m:T.112.LK;l:g.anker.JH.marine.hvit', B = 'h:kobolt;r:hvit;f:NO.rekt;m:N.12.B;l:u.3', C = 'h:kobolt;r:hvit;x:-9', D = 'h:oksblod;r:hvit;m:T.112.LK';
  t.ok(npcModel('sjark', 0.3, A) === npcModel('sjark', 0.3, B), 'to spillerbåter med lik maling og ulikt merke, logo og flagg får samme modell');
  t.ok(npcModel('sjark', 0.3, A) !== npcModel('sjark', 0.3, D), 'ulik skrogfarge gir egen modell');
  t.eq(typeof livPaint === 'function' && livPaint(A), 'h:kobolt;r:hvit', 'livPaint: bare malingen blir igjen');
  t.ok(typeof livPaint === 'function' && livPaint(C) !== livPaint(A) && livPaint(C).endsWith('x:-9'), 'livPaint: et sponset design gir en ny nøkkel');
  t.eq(typeof livPaint === 'function' && [livPaint('f:SE.rekt;m:T.1.LK'), livPaint(3), livPaint('m:T.1.LK;h:hvit;g:1;h:rod')], ['', 3, 'h:rod;g:1'], 'livPaint: tom uten maling, tallene for lokalflåten som de er, fast rekkefølge, den siste av to like (som livParse)');
  t.eq(typeof livFlag === 'function' && [livFlag(A), livFlag(''), livFlag('h:hvit;f:LOGO.splitt'), livFlag('f:XX.rekt'), livFlag('f:SE.bred')].map(f => f.code + '.' + f.shape),
    ['SE.vimpel', 'NO.rekt', 'LOGO.splitt', 'NO.rekt', 'SE.rekt'], 'livFlag: det kjøpte flagget, ellers Norge i rektangel');
  // Juleflagget (steg 271): a flag that is won, with one shape of its own and its own thing to own (not the flags). Seen red 22.12.2026
  // against vessel3d.js before the change: the code was read as Norway's flag, and flagOwn and COSWON were not there. Its shape is the
  // nisse from 22.12.2026 (a pennant before; the checks of the shape seen red against that)
  { const {FLAGS, flagOf, flagOwn, COS, COSWON, livStr} = t.K;
    t.eq(typeof livFlag === 'function' && ['f:JUL.nisse', 'h:hvit;f:JUL.rekt;m:T.1.LK', 'f:JUL.vimpel'].map(c => { const f = livFlag(c); return f.code + '.' + f.shape; }), ['JUL.nisse', 'JUL.nisse', 'JUL.nisse'], 'juleflagget hos en annen spiller: alltid nissen, uansett hva koden sier om formen');
    t.eq(flagOf({flag:{c:'JUL', s:'rekt'}}), {code:'JUL', shape:'nisse'}, 'flagOf: juleflagget har én form');
    t.eq(flagOf({flag:{c:'SE', s:'nisse'}}), {code:'SE', shape:'rekt'}, 'flagOf: en nasjons flagg kan ikke være nissen');
    t.eq(flagOf({flag:{c:'SE', s:'splitt'}}), {code:'SE', shape:'splitt'}, 'flagOf: en nasjons flagg har formen som er valgt, som før');
    t.eq(typeof flagOwn === 'function' && ['JUL', 'SE', 'NO', 'LOGO', 'XX'].map(flagOwn), ['julflagg', 'flagg', 'flagg', 'logo', 'flagg'], 'flagOwn: juleflagget trenger sitt eget (ikke flaggpakken), rederiflagget logoen, alle andre flaggpakken');
    t.ok(Array.isArray(COSWON) && COSWON.includes('julflagg') && !COS.includes('julflagg'), 'juleflagget er vunnet, ikke solgt: i COSWON og ikke i COS');
    t.eq(Object.keys(FLAGS).filter(k => FLAGS[k][3]), ['JUL'], 'bare juleflagget er et vunnet flagg');
    t.K.set('S', t.K.newState());   // (livStr asks whose boat it is)
    t.ok(/(^|;)f:JUL\.nisse(;|$)/.test(livStr({type:'sjark', liv:{flag:{c:'JUL', s:'nisse'}}})), 'livStr: juleflagget sendes som f:JUL.nisse (serveren avgjør om de andre får se det)'); }
}
