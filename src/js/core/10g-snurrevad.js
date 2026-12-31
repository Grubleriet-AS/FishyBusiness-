// ===== DANISH SEINE (snurrevad), docs/planer/snurrevad.md: SN1 THE RING (steg 278, 22.12.2026) and SN2 THE CAST (steg 279, 23.12.2026) =====
// The boat drops a buoy with the end of the first rope, lays that rope, the net and the second rope in a ring on the bottom back to the
// buoy, and hauls both ropes in. The first part of this file has the ring and whether it can lie there, the second the cast itself, minute
// by minute, and the catch. The gear to buy and the screens come in SN3 and SN4, so a cast is started only by the tests and by
// snvDev() in the admins' console. What the law says of a place is rulesAt with gear 'snurrevad' (03e-rules.js); what it says of the
// rope and of gear standing in the sea is here.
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
function snvRopeMax(p, q){ return RB.tau(p, q); }   // (the coast's own, 01f-land.js; Norway's below)
function snvRopeMaxNo(p, q){ return snvSmall(q) || insideFjord(p) || ruAt(6, p).length ? SNV.small : snvLofIn(p, ruMD(q.H == null ? S.t / 60 : q.H)) ? SNV.lofot : SNV.full; }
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
// and the other way: in the Lofoten fishery nets and lines are not set so near a boat that fishes with the seine. The only boats the game
// knows the gear of are the company's own: the reason when a string from a to c would be too near one of them, else null
function snvBoatNear(a, c, H){
  if (!ruLofot(a, ruMD(H)) && !ruLofot(c, ruMD(H))) return null;
  for (const v of S.fleet || []){ const k = v.id !== S.cur && (vget(v, 'boat') || {}).kast; if (!k) continue; const R = snvRing(k.p, k.h, k.rope), m = snvKeep(R.c, H);
    if (segDist(R.c, a, c) < m + R.R){ const nm = ruF1(m / NM / gridScale(R.c)); return gL('For nær «' + vget(v, 'boatName') + '», som fisker med snurrevad: garn og line skal stå minst ' + nm + ' nautiske mil unna (forskrift om lofotfisket § 8).', 'Too near the «' + vget(v, 'boatName') + '», fishing with Danish seine: nets and lines must stand at least ' + nm + ' nautical miles away (forskrift om lofotfisket § 8).'); } }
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
// ---- THE CAST (SN2). S.boat.kast is a cast under way: a state of its own on the boat, not b.gop, whose readers look its kind up in GEAR:
// an edition from before the seine opens a save with it, does not know it, and goes on. It holds what a minute needs and nothing that can be
// worked out again:
//   st  'tau' the first rope out, 'not' the net, 'tau2' the second rope back to the buoy, 'hiv' the ropes hauled in, 'sekk' the bag emptied
//   f   how far that part has come, 0-1;  p, h, rope  the ring (snvRing);  d  the mean depth under it, m;  t0  the minute she began
//   from 'sekk': bag {species: kg} what is in it and tot their sum, out what has been taken out of it, kg and sp what of that is aboard, rel the
//   fish let go, left the kilos that went back or stayed in the sea, why 'bom' (the gear fouled: no fish) or 'hull' (a hole in the bag)
// The time: set at 7 knots, the net in a minute and a half, and hauled at 35 m of rope a minute after the ropes have sunk, with the bag
// aboard in six minutes and one more for each 400 kg. That gives 94 minutes for 1 980 m of rope and 1 300 kg, where the logbooks of 15-21 m
// have a median of 95 (75-115), and theirs grow with the catch: 90 minutes with nothing in the bag, 128 with 12-20 tonnes. Only the whole
// cast is measured; how it is split is assumed.
const SNK = {kn:7, net:1.5, sink:20, haul:0.035, bag:6, lift:400, crew:[2, 3], next:{tau:'not', not:'tau2', tau2:'hiv', hiv:'sekk'},
  // The catch: q kilos a cast by species and month (January first) for the whole ring at a density of 1, a boat of 26.8 m and a crew
  // that knows the seine; nt what the night does to it; len the size of the boat and her net, a metre; sd the spread from cast to cast and,
  // the same for all who fish within 10 km that day, from day to day by species; bom and hull how often the gear fouls and the bag tears.
  // sor: south of 64° N the seiners take this much of what the density gives them north of 67°. liten: the short ropes and the small net of
  // a boat under 11 m, which is worked close to land and opens low: more cod and haddock for its ring, little saithe, and a wider spread.
  // From 52 899 casts by Norwegian vessels of 18-28 m in 2023-2026, each asked the game's own density at its place, date and hour, and
  // 5 624 days of boats of 10-11 m on the landing notes (tools/kalibrering/snurrevad_fangst.mjs; the numbers in the plan, «Målingen i S2»)
  q:{torsk:[3000, 7900, 6250, 4100, 950, 3000, 4400, 3300, 3100, 2700, 3800, 6700], hyse:[8500, 3700, 15800, 14500, 8300, 6300, 6900, 7900, 3300, 7900, 3400, 7200], sei:[1000, 3600, 4900, 1850, 1700, 2350, 1250, 2500, 1630, 1300, 1800, 800],
    lyr:450, lange:340, brosme:35, uer:760, kveite:265, blakveite:15800}, nt:{torsk:0.5, hyse:0.45, sei:2.6}, sor:{torsk:0.38, hyse:0.41, sei:0.53}, liten:{torsk:2.4, hyse:2.4, sei:0.3, sd:1.75}, len:[26.8, 0.026], sd:[0.75, 0.4], bom:0.03, hull:0.005, usual:1300,
  // skill: what the crew's hand with the seine (1-5) gives of the catch, 1 at 3 (the game's), and the share of the net skill they begin with
  skill:[0.7, 0.1, 0.75, 1.1], start:0.5,
  // the mesh, 130 mm square (høstingsforskriften § 5): the length half the fish go out at, cm for each mm of mesh, and the range from a
  // quarter to three quarters, cm. Set so the landed sizes are the landing notes' (the plan)
  mesh:130, sel:{torsk:[0.43, 9], hyse:[0.355, 7], sei:[0.375, 9]}};
// what the rules must know of a boat to answer for the seine (§ 32 d asks for all three), in one place so that no caller forgets one: the
// length and width in m and the hold in m³
const snvBoat = (type = S.boat.type) => { const v = VESSELS[type] || {}; return {len:v.len || 0, wid:v.beam || 0, rom:(v.hold && v.hold.m3) || 0}; };
const snvCrewMin = (len = BOAT.len) => SNK.crew[len < RU_SNV.len ? 0 : 1];
const snvKastRing = k => { const c = SNK.ring; if (c && c.x === k.p.x && c.y === k.p.y && c.h === k.h && c.rope === k.rope) return c.R; const R = snvRing(k.p, k.h, k.rope); SNK.ring = {x:k.p.x, y:k.p.y, h:k.h, rope:k.rope, R}; return R; };
// minutes a part of the cast takes with nothing in the way
function snvMin(k, st){
  if (st === 'tau' || st === 'tau2') return k.rope / (SNK.kn * NM / 60);
  if (st === 'not') return SNK.net * (k.rope <= SNV.small ? SNV.netS / SNV.net : 1);
  if (st === 'hiv') return k.rope / SNK.haul + (k.d || 0) / SNK.sink;
  return SNK.bag + (k.tot || 0) / SNK.lift;
}
// minutes left of the cast at an even pace (the bag's own is not known before it is up)
function snvLeft(k){ let m = 0, on = false; for (const st of ['tau', 'not', 'tau2', 'hiv', 'sekk']){ if (st === k.st){ on = true; m += snvMin(k, st) * (1 - k.f); } else if (on) m += snvMin(k, st); } return m; }
// where she is on the ring: laying it she follows it round, hauling she lies at the buoy
function snvAt(k){
  const R = snvKastRing(k), C = 2 * k.rope + R.net, u = (k.st === 'tau' ? k.f * k.rope : k.st === 'not' ? k.rope + k.f * R.net : k.st === 'tau2' ? k.rope + R.net + k.f * k.rope : C) / C, a = k.h + u * 2 * Math.PI;
  return {x:R.c.x - Math.cos(a) * R.R, y:R.c.y - Math.sin(a) * R.R, h:a};
}
// the points the catch is reckoned at and taken from: the ring and what is inside it, half its radius apart
function snvPts(R){ const o = []; for (let j = -2; j <= 2; j++) for (let i = -2; i <= 2; i++) if (i * i + j * j <= 4) o.push({x:R.c.x + i * R.R / 2, y:R.c.y + j * R.R / 2}); return o; }
// the crew's hand with the seine: each begins with half of what they can with the nets, the first time they cast (V3 of the plan), and
// learns it at the hauler (14-crewlife.js). Kept as c.gear.snurrevad, which an older edition does not read
function snvSkill(){
  const C = crewAboard(null, true).filter(c => c.gear); for (const c of C) if (c.gear.snurrevad == null) c.gear.snurrevad = Math.max(1, Math.round((c.gear.garn || 1) * SNK.start * 100) / 100);
  const [a, b, lo, hi] = SNK.skill; return C.length ? clamp(a + b * C.reduce((n, c) => n + c.gear.snurrevad, 0) / C.length, lo, hi) : lo;
}
// the day's draw for a species around p, a standard normal: the same for every boat within 10 km that day
function snvDay(sp, p, H){ const n = Math.imul(Math.floor(p.x / 10), 73856093) ^ Math.imul(Math.floor(p.y / 10), 19349663) ^ Math.imul(Math.floor(H / 24), 83492791) ^ Math.imul(SP.indexOf(sp) + 1, 2654435); return gauss(hash(n), hash(n + 1)); }
// what a cast in the ring takes: {kg:{species: kg}, w:{species: the share taken at each of pts}, pts}. o: {len, skill, z the cast's own
// draw (a standard normal, drawn when not given), day:false leaves the day's spread out}
function snvCatch(R, H, o = {}){
  const pts = snvPts(R), Q = pts.map(denPlace), T = denTime(H), nt = cellNight(lokOfCell(R.c), H).nt, kg = {}, w = {}, z = o.z == null ? gauss(Math.random(), Math.random()) : o.z;
  const len = o.len || BOAT.len, lit = len < RU_SNV.len ? SNK.liten : {sd:1}, sd = SNK.sd.map(x => x * lit.sd), nord = clamp((LL(R.c).lat - 64) / 3, 0, 1);
  const area = Math.pow((2 * R.rope + R.net) / (2 * SNV.full + SNV.net), 2), base = area * (1 + SNK.len[1] * (len - SNK.len[0])) * (o.skill == null ? 1 : o.skill) * Math.exp(sd[0] * (z - sd[0] / 2));
  for (const sp in SNK.q){
    const q = Array.isArray(SNK.q[sp]) ? seasonal(SNK.q[sp], H) : SNK.q[sp], D = Q.map(x => x ? denSp(sp, x, H, T) : 0), m = D.reduce((a, b) => a + b, 0); if (!(m > 0)) continue;
    const dg = o.day === false ? 1 : Math.exp(sd[1] * (snvDay(sp, R.c, H) - sd[1] / 2)), sor = SNK.sor[sp] || 1;
    kg[sp] = q * m / pts.length * (1 + ((SNK.nt[sp] || 1) - 1) * nt) * (sor + (1 - sor) * nord) * (lit[sp] || 1) * base * dg * luck(sp); w[sp] = D.map(d => d / m);
  }
  return {kg, w, pts};
}
// the share of the fish of weight w the mesh keeps
function snvRetain(sp, w){ const q = SNK.sel[sp] || SNK.sel.torsk; return 1 / (1 + Math.exp(-2 * Math.log(3) / q[1] * (netLen(w) - q[0] * SNK.mesh))); }
function snvSample(sp, p, H){ let w = 0; for (let i = 0; i < 24; i++){ w = sampleFish(sp, p, H); if (Math.random() < snvRetain(sp, w)) return w; } return w; }
// whether a cast may begin: the reasons of snvCheck now, and what the clock forbids before the net is up again. The bans by the hour
// (Lofoten 20-06 and the common grounds outside 10-17, Nordland 18-08) are bans on fishing, not on setting, and the net fishes until
// it is up, so a cast that would end inside one is not begun. One that is late for its crew's or the weather's sake is hauled all the same
function snvMay(ring, q){
  const H = q.H == null ? S.t / 60 : q.H, a = snvCheck(ring, {...q, H}); if (a.length) return a;
  const k = {st:'tau', f:0, rope:ring.rope, d:snvBottom(ring).max}; return snvCheck(ring, {...q, H:H + snvLeft(k) / 60}).filter(r => r.k !== 'redskap').map(r => ({...r, no:'Kastet blir ikke ferdig før det er forbudt. ' + r.no, en:'The cast is not done before it is banned. ' + r.en}));
}
// begins a cast from where she lies, laid off on course h. null when it is under way, else the reason {k, no, en}
function snvStart(h, o = {}){
  const b = S.boat, q = snvBoat(b.type), ring = snvPlace(b.pos, h, q), no = (k, a, c) => ({k, no:a, en:c});
  if (b.kast || b.gop) return no('opptatt', 'Det er redskap i arbeid allerede.', 'Gear is being worked already.');
  if (!['idle', 'fishing'].includes(b.status) || b.anch || b.tow) return no('ligg', 'Båten må ligge stille og fri på feltet.', 'The boat must lie still and free on the ground.');
  if (gearHands() < snvCrewMin(q.len)) return no('folk', 'Snurrevad krever minst ' + snvCrewMin(q.len) + ' om bord.', 'Danish seine needs at least ' + snvCrewMin(q.len) + ' aboard.');
  if (holdLoad() >= capHold() - 1) return no('full', 'Lasten er full.', 'The hold is full.');
  const bad = o.any ? [] : snvMay(ring, q); if (bad.length) return bad[0];
  const D = ring.pts.filter((_, i) => i % 8 === 0).map(depthF);
  const k = b.kast = {st:'tau', f:0, p:{x:b.pos.x, y:b.pos.y}, h, rope:ring.rope, d:Math.round(D.reduce((a, d) => a + d, 0) / D.length), t0:S.t};
  // (fishUntil: an edition that does not know the cast ends its fishing about when the cast would have been done)
  b.status = 'fishing'; b.deckStop = false; b.deckEnd = null; b.fishUntil = S.t + Math.round(snvLeft(k)); S.fsess = null; snvSkill();
  log('Kaster snurrevad: ' + Math.round(k.rope * 1000) + ' m tau på hver side, ' + k.d + ' m dybde.', 'Shooting the Danish seine: ' + Math.round(k.rope * 1000) + ' m of rope on each side, ' + k.d + ' m deep.', 'nav');
  // the species taken on purpose over the quota (05-vessels.js setIntent), read in the ring as the net is shot, as finishSet reads nets and lines
  try { const ti = setIntent(ring.c, q.H == null ? S.t / 60 : q.H, 'snurrevad'); if (ti.length) k.ti = ti; } catch (e){}
  if (k.ti){ const w = tiWarn(k.ti), tx = [w[0] + ' Kastet regnes etter det som gjaldt da nota ble satt.', w[1] + ' The cast counts by what held when the net was shot.']; log(tx[0], tx[1]); if (typeof toast === 'function' && vSeen()) toast(S.lang === 'no' ? tx[0] : tx[1], 8000); }
  return null;
}
// a cast from the admins' console until SN3 gives the button: snvDev() on the course she lies on, or on one in degrees
function snvDev(deg){ if (typeof adminOk !== 'function' || !adminOk()) return null; return snvStart(deg == null ? S.boat.heading || 0 : deg * Math.PI / 180); }
// one minute of the cast (05-vessels.js fish)
function snvMinute(H, W, hs){
  const b = S.boat, k = b.kast;
  if (gearHands() < snvCrewMin()){ snvAbort('crew'); return; }
  if (S.fsess) S.fsess = null;   // (no catch mark of the jig's from the hours of a cast)
  const set = k.st !== 'hiv' && k.st !== 'sekk';
  // the winch hauls at its own pace: more hands do not make it faster, tired or cold ones slow it (as the autoline, gopUnitMin)
  const pace = set ? 1 : Math.min(1, snvTeam(H, hs)) / (1 + coldPen(H, hs));
  k.f += pace / snvMin(k, k.st); if (k.st === 'sekk') snvLand(k, H, k.f); b.fishUntil = S.t + Math.max(1, Math.round(snvLeft(k)));
  while (b.kast === k && k.f >= 1 - 1e-9){
    if (k.st === 'sekk'){ snvLand(k, H, 1); snvEnd(k, H); return; }
    const over = (k.f - 1) * snvMin(k, k.st); k.st = SNK.next[k.st]; k.f = 0;
    if (k.st === 'sekk') snvBag(k, H); k.f = Math.max(0, over) / snvMin(k, k.st);
  }
  const a = snvAt(k); if (set){ k.mv = {x:a.x - b.pos.x, y:a.y - b.pos.y, t:S.t}; b.pos = {x:a.x, y:a.y}; b.heading = Math.atan2(Math.sin(a.h), Math.cos(a.h)); b.v = SNK.kn; } else { delete k.mv; b.pos = {x:k.p.x, y:k.p.y}; b.v = 0.5; }
}
// the pace of those at the winch and the bag, 1 for a fair crew
function snvTeam(H, hs){ const T = workTeam('haling', 'snurrevad'); return T.n ? T.eff : teamEff(crewAboard(H), meAboard(), 'snurrevad'); }
// the bag comes up: what the ring held of fish is taken from the sea there, by where each species stood. The bag's size is set for the
// room aboard (the catch limiter of § 11: fish over it swim out at the bottom, alive, and are never taken); south of 62° N, where § 11 does
// not open for one, what there is no room for is left in the sea dead
function snvBag(k, H){
  const b = S.boat, R = snvKastRing(k), C = snvCatch(R, H, {len:BOAT.len, skill:snvSkill()}), r = Math.random(); let tot = 0, room = 0;
  k.bag = {}; k.kg = 0; k.sp = {}; k.rel = 0; k.left = 0;
  if (r < SNK.bom){ k.why = 'bom'; k.tot = 0; return; }
  for (const sp in C.kg) if (C.kg[sp] >= 0.5){ tot += C.kg[sp]; room += C.kg[sp] * (roomPerKg(sp) || 1); } else delete C.kg[sp];
  const free = Math.max(0, capHold() - holdLoad()), fit = room > free ? free / room : 1, lim = RB.begrens(R.c);
  if (r < SNK.bom + SNK.hull) k.why = 'hull'; const keep = (k.why === 'hull' ? 0.5 * Math.random() : 1) * (lim ? 1 : fit); k.tot = 0;
  for (const sp in C.kg){ const kg = C.kg[sp] * (lim ? fit : 1); C.pts.forEach((p, i) => { if (C.w[sp][i] > 0 && SPECIES[sp].stk) takeStock(p, kg * C.w[sp][i], sp); });
    const on = Math.round(kg * keep * 100) / 100; if (on > 0) k.bag[sp] = on; k.tot += on; k.left += kg - on; C.kg[sp] = kg; }
  // (the species that share the common stock in one sum a point, as soakHour takes them)
  C.pts.forEach((p, i) => { let kg = 0; for (const sp in C.kg) if (!SPECIES[sp].stk && !SPECIES[sp].nostk) kg += C.kg[sp] * C.w[sp][i]; if (kg > 0) takeStock(p, kg); });
  if (k.tot > 0) (b.tripGear = b.tripGear || {}).snurrevad = S.t;
}
// the bag is emptied a lift at a time: F the share of it aboard after this minute. Fish by fish, and from 3 000 kg in lots of one size, so a
// cast of twenty tonnes is no more work for the machine than one of three
function snvLand(k, H, F){
  const lot = Math.max(1, Math.round(k.tot / 3000)), nx = k.nx || (k.nx = {}), out = k.out || (k.out = {});
  for (const sp in k.bag){
    let kg = k.bag[sp] * Math.min(1, F) - (out[sp] || 0);
    while (kg > 1e-6){
      const w = nx[sp] || (nx[sp] = snvSample(sp, k.p, H)); if (kg < w && F < 1) break;   // (what is less than the next fish waits for the next lift)
      const n = clamp(Math.floor(kg / w), 1, lot), q = Math.min(kg, w * n); kg -= q; delete nx[sp]; out[sp] = (out[sp] || 0) + q;
      if (letGo(sp, w, k.p, H)){ S.stats.released = (S.stats.released || 0) + n; k.rel += n; k.left += q; continue; }
      snvAboard(sp, w, q, n, !!k.ti && k.ti.includes(sp)); k.kg += q; k.sp[sp] = (k.sp[sp] || 0) + q;
    }
  }
}
// n fish of weight w aboard, q kilos in all: the first through addCatch, for the records, the feed and the rest that go by the one fish. how: the gear it
// was taken with (the record's, and the zones' count), the trawl's too (10f-trawl.js trwLand)
function snvAboard(sp, w, q, n, ti, how = 'snurrevad'){
  const x = addCatch(sp, n > 1 ? w : q, clsOf(sp, w), false, {how, ti}); if (n < 2) return;
  const r = q - w, T = tripOf(); x.kg += r; x.n += n - 1; bycAdd(sp, r, how); if (T.settled) T.settled.added += r;
}
const snvName = sp => [SPECIES[sp].no.toLowerCase(), SPECIES[sp].en.toLowerCase()];
// the cast is done, the net aboard: the deck log, the trip's line and the crew's word
function snvEnd(k, H){
  const b = S.boat, R = snvKastRing(k), m = S.t - k.t0, L = Object.entries(k.sp).filter(x => x[1] >= 0.5).sort((x, y) => y[1] - x[1]).slice(0, 3), mix = i => L.map(x => fmt(x[1], 0) + ' ' + snvName(x[0])[i]).join(', ');
  const usual = SNK.usual * Math.pow((2 * R.rope + R.net) / (2 * SNV.full + SNV.net), 2) * (1 + SNK.len[1] * (BOAT.len - SNK.len[0])), T = tripOf(b), G = T.g || (T.g = {n:0, kg:0, fair:0, r:0, rL:0, r0:0, k:{}});
  G.n++; G.kg += k.kg; G.fair += usual; G.k.snurrevad = 1;
  if (k.why === 'bom') log('Bomkast. Nota kom opp vridd, uten fisk, etter ' + m + ' minutter.', 'A lost cast. The net came up twisted, with no fish, after ' + m + ' minutes.');
  else log('Kastet er om bord etter ' + m + ' minutter: ' + fmt(k.kg, 0) + ' kg' + (L.length ? ' (' + mix(0) + ')' : '') + '.' + (k.why === 'hull' ? ' Det var hull i sekken, og mye av fangsten gikk tapt.' : ''), 'The cast is aboard after ' + m + ' minutes: ' + fmt(k.kg, 0) + ' kg' + (L.length ? ' (' + mix(1) + ')' : '') + '.' + (k.why === 'hull' ? ' There was a hole in the bag, and much of the catch was lost.' : ''));
  crewSay(null, k.kg > usual * 1.4 ? 'haulGood' : k.kg < usual * 0.35 ? 'haulBad' : null);
  // cod where it may only be a bycatch (§ 5 of the cod regulation south of 62° N, «i de enkelte fangster»): said once a trip, as fish() does
  { const z = k.kg >= 20 ? bycHere('snurrevad') : null, cod = (k.sp.torsk || 0) / k.kg, R = z ? ruBycWarn(z, Math.round(cod * 100)) : null, c = R && b.byc && b.byc[z];
    if (c && cod > R.share && !c.zTold){ c.zTold = 1; log(R.no, R.en); const w = ORD.lov.land ? '; ' + ORD.lov.land[0] : ''; msg('Regler', R.no + ' (' + R.ref + w + ')', R.en + ' (' + R.ref + w + ')'); } }
  // (the boat's last cast, for the deck log and the bag's picture in SN3)
  b.kastL = {t:S.t, x:+R.c.x.toFixed(3), y:+R.c.y.toFixed(3), min:m, kg:Math.round(k.kg), left:Math.round(k.left), rel:k.rel, why:k.why || null, sp:Object.fromEntries(L.map(x => [x[0], Math.round(x[1])]))};
  snvDone();
}
function snvDone(){ const b = S.boat; b.kast = null; if (b.status !== 'fishing') return; b.v = 0; b.gopQuiet = true; b.fishUntil = S.t; }
// the cast is broken off: the ropes and the net come aboard with no fish; with the bag alongside, what is still in it is left in the sea, dead
function snvAbort(why){
  const b = S.boat, k = b.kast; if (!k) return; let left = 0; for (const sp in k.bag || {}) left += k.bag[sp] - ((k.out || {})[sp] || 0);
  const no = Array.isArray(why) ? why[0] + ' ' : why === 'crew' ? 'For få om bord til å hive. ' : '', en = Array.isArray(why) ? why[1] + ' ' : why === 'crew' ? 'Too few aboard to haul. ' : '';
  if (k.st === 'sekk') log(no + 'Kastet er avbrutt med ' + fmt(k.kg, 0) + ' kg om bord' + (left >= 1 ? '. ' + fmt(left, 0) + ' kg ble igjen i sjøen.' : '.'), en + 'The cast is broken off with ' + fmt(k.kg, 0) + ' kg aboard' + (left >= 1 ? '. ' + fmt(left, 0) + ' kg were left in the sea.' : '.'));
  else log(no + 'Kastet er avbrutt. Tauene og nota er om bord, uten fangst.', en + 'The cast is broken off. The ropes and the net are aboard, with no catch.');
  snvDone();
}
// a boat that is not where her cast is, or not fishing any more, has none: towed, sent home, anchored or sailed off by an edition that
// does not know the cast (05-vessels.js vesselStep, each minute she has one)
function snvStill(b = S.boat){ const k = b.kast; return !!k && b.status === 'fishing' && !b.anch && !b.tow && !b.port && !!k.p && dist(b.pos, k.p) < 3 * gridScale(b.pos); }
