// ===== DANISH SEINE (snurrevad), SN1 of docs/planer/snurrevad.md (steg 278, 22.12.2026): THE RING =====
// The boat drops a buoy with the end of the first rope, lays that rope, the net and the second rope in a ring on the bottom back to the
// buoy, and hauls both ropes in. This file has the ring and whether it can lie there; the cast itself, the catch and the gear to buy come
// in the steps after (SN2–SN4), so nothing calls it yet but the tests and tools/kalibrering/snurrevad_lov.mjs. What the law says of a
// place is rulesAt with gear 'snurrevad' (03e-rules.js); what it says of the rope and of gear standing in the sea is here.
//   snvPlace(p, h, q)   the ring from the buoy at p, laid off on course h and round to starboard, with the rope that boat may use there
//   snvCheck(ring, q)   the reasons it cannot lie there, [{k, no, en, p}], the first the one to say; [] when it can
// q is the question of rulesAt without the place and the gear: {H, len, wid, rom, sp, hav}. p, c and pts are in the grid (km), h in radians.
//
// The ropes, km on each side, in coils of 220 m: 9 (høstingsforskriften § 15 c, at most 2 000 m within 4 nm; more outside is allowed and not in
// the game), 5 on the inside of Lofoten in the season (forskrift om lofotfisket § 9: «fem kveiler tau på innersiden av Lofoten innenfor en
// rett linje fra Lofotodden til Landegode fyr»), and 4 for a boat under 11 m with the small net § 32 d gives her in the fjords. She has the
// one net and uses it everywhere, so the player chooses no rope. net: the ground rope between them (§ 15 a, § 32 d).
// The limits of the bottom are not in any regulation: they are set by the casts Norwegian vessels of 15 to 28 m reported in 2025 and
// 2026, looked up on the game's own chart (tools/kalibrering/snurrevad_lov.mjs; the numbers stand in the plan, «Målingen i S1»)
const SNV = {full:1.98, lofot:1.1, small:0.88, net:0.12, netS:0.09, step:0.05, grid:0.1, minD:15, steep:0.25, scope:2.5, keep:0.2, keepRost:0.5};
// the line of § 9, from Lofotodden (the point J-209-2026 § 32 gives it) to Landegode fyr (src/data/fyr.json)
const SNV_LF = [P(67 + 49.61 / 60, 12 + 49.25 / 60), P(67.4481, 14.3808)];
const snvLofIn = (p, md) => { if (!ruLofot(p, md)) return false; const [a, b] = SNV_LF, s = q => Math.sign((b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x)); return s(p) === s(RU_SVV); };
const snvSmall = q => q.len > 0 && q.len < RU_SNV.len;
// the most rope a boat may have out on each side at p
function snvRopeMax(p, q){ return snvSmall(q) || insideFjord(p) || ruAt(6, p).length ? SNV.small : snvLofIn(p, ruMD(q.H == null ? S.t / 60 : q.H)) ? SNV.lofot : SNV.full; }
// the ring: two ropes and the net between them as a circle, the buoy at p on its edge
function snvRing(p, h, rope){
  const net = rope <= SNV.small ? SNV.netS : SNV.net, C = 2 * rope + net, R = C / (2 * Math.PI) * gridScale(p), c = {x:p.x + Math.cos(h) * R, y:p.y + Math.sin(h) * R}, n = Math.ceil(C / SNV.step), pts = [];
  for (let i = 0; i < n; i++){ const a = h + i / n * 2 * Math.PI; pts.push({x:c.x - Math.cos(a) * R, y:c.y - Math.sin(a) * R}); }
  return {p:{x:p.x, y:p.y}, h, rope, net, R, c, pts};
}
function snvPlace(p, h, q){
  const r0 = snvRing(p, h, snvRopeMax(p, q)), m = Math.min(...r0.pts.map(z => snvRopeMax(z, q)));
  return m < r0.rope ? snvRing(p, h, m) : r0;
}
// the bottom under the ring, along the rope and over the ground it sweeps when it is hauled: whether there is land, the least and the most
// depth (m), and the steepest slope over 200 m, each with its place. The chart must be in (mapReadyAt)
function snvBottom(ring){
  const {pts, c, R} = ring, n = pts.length, o = {land:null, min:1e9, max:0, steep:0, minP:null, maxP:null, steepP:null}, D = [];
  const see = (p, d) => { if (d < o.min){ o.min = d; o.minP = p; } if (d > o.max){ o.max = d; o.maxP = p; } };
  const slope = (a, b, da, db, p) => { const s = Math.abs(da - db) / 1000 / dist(a, b); if (s > o.steep){ o.steep = s; o.steepP = p; } };
  for (let i = 0; i < n; i++){ const p = pts[i], q = pts[(i + 1) % n]; if (isLand(p) || !legClear(p, q)){ o.land = p; return o; } D.push(depthF(p)); see(p, D[i]); }
  const k = Math.max(1, Math.round(0.2 / SNV.step)); for (let i = 0; i < n; i++) slope(pts[i], pts[(i + k) % n], D[i], D[(i + k) % n], pts[i]);
  const m = Math.floor(R / SNV.grid), W = 2 * m + 1, G = new Float64Array(W * W).fill(-1), at = (i, j) => ({x:c.x + i * SNV.grid, y:c.y + j * SNV.grid});
  for (let j = -m; j <= m; j++) for (let i = -m; i <= m; i++){ if (i * i + j * j > R * R / SNV.grid / SNV.grid) continue; const p = at(i, j); if (isLand(p)){ o.land = p; return o; } const d = G[(j + m) * W + i + m] = depthF(p); see(p, d);
    for (const g of [i - 2 >= -m ? G[(j + m) * W + i - 2 + m] : -1, j - 2 >= -m ? G[(j - 2 + m) * W + i + m] : -1]) if (g >= 0){ const s = Math.abs(d - g) / 1000 / (2 * SNV.grid); if (s > o.steep){ o.steep = s; o.steepP = p; } } }
  return o;
}
// how near gear standing in the sea the seine may come, km (forskrift om lofotfisket § 8, both ways: 0.2 nm, and 0.5 nm in locations 00–03 and
// 00–04 off Røst). Outside Lofoten and its season no regulation names a distance; the game keeps the 0.2 nm there too, so the ropes do not
// take another's gear with them
const snvKeep = (p, H) => (ruLofot(p, ruMD(H)) && ['00-03', '00-04'].includes(ruLok(p)) ? SNV.keepRost : SNV.keep) * NM * gridScale(p);
// the gear in the sea too near the ring or inside it: ours (all our boats'), the other players' and the coast's and ocean fleet's
function snvGearNear(ring, H){
  const m = snvKeep(ring.c, H) + ring.R; for (const s of [...(S.sets || []).filter(s => !s.lost), ...PEERGEAR, ...NPCGEAR]) if (s.a && s.b && segDist(ring.c, s.a, s.b) < m) return s;
  return null;
}
function snvCheck(ring, q){
  const H = q.H == null ? S.t / 60 : q.H, out = [], add = (k, p, no, en) => out.push({k, p, no, en});
  if (!mapReadyAt(ring.c, ring.R + 0.3)) return [{k:'kart', p:ring.c, no:'Kartet er ikke lastet her ennå. Prøv igjen om litt.', en:'The chart is not loaded here yet. Try again in a moment.'}];
  const b = snvBottom(ring);
  if (b.land) add('land', b.land, 'Ringen går over land.', 'The ring goes over land.');
  else {
    if (b.min < SNV.minD) add('grunt', b.minP, 'For grunt for snurrevad: ' + ruF1(b.min) + ' m på det grunneste i ringen. Det må være minst ' + SNV.minD + ' m.', 'Too shallow for Danish seine: ' + ruF1(b.min) + ' m at the shallowest in the ring. It must be at least ' + SNV.minD + ' m.');
    const deep = ring.rope * 1000 / SNV.scope; if (b.max > deep) add('dypt', b.maxP, 'For dypt for tauet: ' + Math.round(b.max) + ' m på det dypeste i ringen. Med ' + Math.round(ring.rope * 1000) + ' m tau på hver side kan det være høyst ' + Math.round(deep) + ' m.', 'Too deep for the rope: ' + Math.round(b.max) + ' m at the deepest in the ring. With ' + Math.round(ring.rope * 1000) + ' m of rope on each side it can be at most ' + Math.round(deep) + ' m.');
    if (b.steep > SNV.steep) add('bratt', b.steepP, 'Bunnen er for bratt i ringen: nota setter seg fast.', 'The bottom is too steep in the ring: the net gets stuck.');
  }
  // the rules along the whole rope, every 100 m (their cells are 100 m), and the rope the place allows
  let tau = null; for (let i = 0; i < ring.pts.length; i += 2){ const p = ring.pts[i];
    for (const r of rulesAt({...q, p, H, gear:'snurrevad'}).items) if (r.block && r.v === 'no' && !out.some(o => o.k === r.k)) out.push({k:r.k, p, no:r.no, en:r.en, ref:r.ref, url:r.url});
    if (!tau && snvRopeMax(p, {...q, H}) < ring.rope - 1e-9) tau = p; }
  if (tau){ const m = Math.round(snvRopeMax(tau, {...q, H}) * 1000); add('tau', tau, 'For mye tau her: høyst ' + m + ' m på hver side.', 'Too much rope here: at most ' + m + ' m on each side.'); }
  const g = snvGearNear(ring, H); if (g){ const nm = ruF1(snvKeep(ring.c, H) / NM / gridScale(ring.c)); add('redskap', {x:(g.a.x + g.b.x) / 2, y:(g.a.y + g.b.y) / 2}, 'For nær redskap som står i sjøen. Ringen må ligge minst ' + nm + ' nautiske mil unna.', 'Too near gear standing in the sea. The ring must lie at least ' + nm + ' nautical miles away.'); }
  return out;
}
