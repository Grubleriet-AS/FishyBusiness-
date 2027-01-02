// ===== FARBARHETSKARTET: ONE TRUTH ABOUT WHAT A BOAT CAN SAIL OVER AND UNDER (Autonav 2.0 F1, steg 141, 23.11.2026) =====
// Jonas 23.11.2026: «Målet er null kollisjoner og grunnstøtinger … og at systemet fungerer like presist for den minste båten som for
// det største fartøyet.» The plan and the diagnosis: docs/planer/autonav-2-0.md. Today's Autonav asks three pictures of the world
// (the route's obstacles, the way through a harbour and the boat model's contact, and what the 3D view draws), each with its own
// margins, and checks a line without a width. This is the one picture Autonav 2.0's planner (F2), its steering and watch (F3) and
// the trip in the background are to ask, for a boat's own beam, draught and height:
//   - the fine coast and the harbour units' ground (isLand), and the distance to the coast line;
//   - the water there is: the chart's depth with the tide, the foreshore as the 3D view draws it (the ground stands FARB.shore.top
//     over mean sea level on the coast line and falls 1 in 3 seaward, 1 in 1.5 by a breakwater: view3d/02-mesh-terrain.js COAST3,
//     whose numbers these are). Nothing is dug for a boat: Jonas 22.12.2026, no dredged channels (docs/planer/autonav-2-0.md, valg 12);
//   - everything that stands in the sea, each in its own shape: Senja's and the coast's piers, quay decks, slab piers and
//     breakwaters as the 3D view builds them, the floating docks, Father's naust's and the rorbuer's quays, the harbour units, the
//     sea marks, the wind turbines, the rocks as the 3D view shapes them, the bridges' piers, and a bridge's deck where it is lower
//     than she is high (her height: VESSELS.air, Jonas' choice 6), and the vessels lying still when asked for.
// A point is asked with farbNearest and farbClear (how far to the nearest thing she cannot pass), her hull with farbPose (her
// waterline's outline against the coast's own edges and each thing's own shape, with a margin to the side when asked, and the water
// under the outline against her draught) and farbSweep (the outline swept from one pose to the next). Where the map is not in (a
// pack not loaded, the coast's things not decoded and sorted) the answer is «not known» (NaN, 'ukjent'), never «free».
// Nothing of the game calls this yet: today's Autonav (11-route.js, 11b-obstacles.js, 16b-dyn.js) sails as before. The bench's
// observer (tools/autonav/benk.js) reads the raw data itself, not this, and tools/autonav/farsjekk.py holds the two against each other.
// Metres on the grid throughout: x east, z south, psi from north clockwise (as the boat model); H game hours.
const FARB = {C:250, cap:100, airOver:1, keel:0.5, side:2, eps:0.03, step:0.3, skip:60, slice:0.6, t0:0, live:false,
  shore:{top:2, g:1 / 3, gMole:1 / 1.5, deep:-2.5, reach:13.5}, strip:{turn:0.13, d:1, steep:40, fine:0.02, least:1.2, cells:{v:'', pc:null, g:new Map(), at:new Map(), wait:new Set()}},   // (strip: farbStrip, farbSweep: radians, m, m down for each m along, and m, the closest it asks and the shortest looked at; farbSteep)
  // a breakwater as the 3D view builds it (view3d/05-quays-breakwaters.js MOLO): its rock meets the water at mean sea level half m
  // out from a line (on the outline of one mapped as an area), and falls 1 in run from there down to foot m under it
  molo:{half:8, run:1.4, foot:6},
  // her waterline, the starboard half from the bow aft: fractions of L forward and of B abeam (a rounded bow, a square stern)
  hullF:[[0.5, 0], [0.44, 0.27], [0.33, 0.45], [0.2, 0.5], [-0.5, 0.5]],
  lay:{stat:null, statN:-1, unit:null, unitN:-1, site:null, siteKey:null}, til:new WeakMap(), tq:new Map(), nTil:0, mk:new Map(), rk:new Map(), keelP:new Map(),
  kn:new Map(), knV:'', buf:[], cs:[], pk:new WeakMap(), tp:new Map(), td:{H:NaN, f:null, M:new Map()}, rkm:new Map(), rkV:-1, ovr:new Map(), ovd:new Set(), pz:null, q:0, mole:0, fs:Infinity, test:null, w:null, n:{pose:0, near:0, ms:0}};
const FARB_UNK = {d:NaN, what:'ukjent', id:'', x:0, z:0, o:null}, FARB_NONE = [];
// (the 3D view's own generator for a rock's shape, view3d/00-head.js rng)
const farbRng = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

// ---- the boat as the map asks about her ----
// {L, B, T (draught), air (her highest point over the waterline)} of a type, or of the boat that is sailed now
function farbBoat(type){ const V = type ? VESSELS[type] : BOAT, L = V.len || 8; return {L, B:V.beam || 3, T:V.draft || 1, air:V.air > 0 ? V.air : Math.min(16, Math.max(2, L * 0.35))}; }
// her waterline's outline at a pose (m; from the bow round by starboard): convex
function farbHull(X, Z, psi, boat){ const s = Math.sin(psi), c = Math.cos(psi), F = FARB.hullF, L = boat.L, B = boat.B, P = [];
  for (let i = 0; i < F.length; i++){ const f = F[i][0] * L, g = F[i][1] * B; P.push([X + f * s + g * c, Z - f * c + g * s]); }
  for (let i = F.length - 1; i > 0; i--){ const f = F[i][0] * L, g = -F[i][1] * B; P.push([X + f * s + g * c, Z - f * c + g * s]); }
  return P; }
// half her breadth (m) f metres forward of amidships, from the waterline's outline
function farbHalfW(f, boat){ const P = FARB.hullF, u = f / boat.L; if (u < -0.5 || u > 0.5) return 0; if (u <= P[3][0]) return 0.5 * boat.B;
  for (let i = 3; i > 0; i--) if (u <= P[i - 1][0]){ const a = P[i], b = P[i - 1]; return (a[1] + (b[1] - a[1]) * (u - a[0]) / (b[0] - a[0])) * boat.B; } return 0; }
// Where the water under her is asked (m forward, m to starboard): the points the bench's observer asks (amidships, the centre line
// by the bow and by the stern, and 0.42 B to each side), her outline's corners, and a lattice of 4 m or closer over her whole
// waterline, so the biggest hull is asked as closely as the smallest (a 75 m hull asked at her corners alone had 52 m of each side
// unasked). rim: with her outline every 2 m or closer as well, for where the foreshore is under her: its ground rises 1 in 3 (1 in
// 1.5 by a breakwater), so between two points 2 m apart it is at most 0.33 m (0.67 m) higher than at the nearer of them
function farbKeelPts(boat, rim){ const key = boat.L + '|' + boat.B; let Y = FARB.keelP.get(key);
  if (!Y){ const L = boat.L, B = boat.B, P = [[0, 0], [0.42 * L, 0], [-0.45 * L, 0], [0, 0.42 * B], [0, -0.42 * B]], O = [];
    for (const [f, g] of FARB.hullF) O.push([f * L, g * B]); for (let i = FARB.hullF.length - 1; i > 0; i--) O.push([FARB.hullF[i][0] * L, -FARB.hullF[i][1] * B]);
    for (const q of O) P.push(q);
    const nf = Math.ceil(L / 4); for (let i = 0; i <= nf; i++){ const f = (-0.5 + i / nf) * L, hw = farbHalfW(f, boat), ng = Math.max(1, Math.ceil(2 * hw / 4)); if (!(hw > 0)) continue; for (let j = 0; j <= ng; j++) P.push([f, -hw + 2 * hw * j / ng]); }
    const R = P.slice(); for (let i = 0, j = O.length - 1; i < O.length; j = i++){ const a = O[j], b = O[i], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 2); for (let k = 1; k < n; k++) R.push([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n]); }
    FARB.keelP.set(key, Y = [P, R]); }
  return Y[rim ? 1 : 0]; }

// ---- a thing, and how far a point is from it ----
// k 'c' a circle {x, z, r}; 'b' a box {x, z, l, w (half length and width), ux, uz (the way its length runs)}; 's' a piece of a
// bridge's deck {ax, az, bx, bz, r (half its width), under}; 'p' a closed outline {P}; 'l' an open line with a width {P, r}; 'e' an
// ellipse {x, z, a, b, th}; 'u' a harbour unit's block and fill {U}. Each with what it is (what, as the log names it) and an id.
function farbSegD(x, z, ax, az, bx, bz){ const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2)) : 0; return Math.hypot(x - ax - dx * u, z - az - dz * u); }
function farbInPoly(P, x, z){ let ins = false; for (let i = 0, j = P.length - 1; i < P.length; j = i++){ const xi = P[i][0], zi = P[i][1], xj = P[j][0], zj = P[j][1]; if ((zi > z) !== (zj > z) && x < xi + (z - zi) * (xj - xi) / (zj - zi)) ins = !ins; } return ins; }
// metres from x, z to the thing, 0 on or in it; never more than the true distance (an ellipse's is a floor under it)
function farbD(o, x, z){
  switch (o.k){
    case 'c': return Math.max(0, Math.hypot(x - o.x, z - o.z) - o.r);
    case 'b': { const dx = x - o.x, dz = z - o.z; return Math.hypot(Math.max(0, Math.abs(dx * o.ux + dz * o.uz) - o.l), Math.max(0, Math.abs(dx * o.uz - dz * o.ux) - o.w)); }
    case 's': return Math.max(0, farbSegD(x, z, o.ax, o.az, o.bx, o.bz) - o.r);
    case 'p': { const P = o.P; if (farbInPoly(P, x, z)) return 0; let m = Infinity; for (let i = 0, j = P.length - 1; i < P.length; j = i++){ const d = farbSegD(x, z, P[j][0], P[j][1], P[i][0], P[i][1]); if (d < m) m = d; } return m; }
    case 'l': { const P = o.P; let m = P.length === 1 ? Math.hypot(x - P[0][0], z - P[0][1]) : Infinity; for (let i = 1; i < P.length; i++){ const d = farbSegD(x, z, P[i - 1][0], P[i - 1][1], P[i][0], P[i][1]); if (d < m) m = d; } return Math.max(0, m - o.r); }
    // (two floors under the true distance, the higher of them: the scaled one is close near the foot, the circle round it far off)
    case 'e': { const dx = x - o.x, dz = z - o.z, ct = Math.cos(o.th), st = Math.sin(o.th), k = Math.hypot((dx * ct + dz * st) / o.a, (-dx * st + dz * ct) / o.b); return k <= 1 ? 0 : Math.max((k - 1) * Math.min(o.a, o.b), Math.hypot(dx, dz) - Math.max(o.a, o.b)); }
    case 'u': { const l = unitL(o.U, x, z); return groundOut(o.U, l[0], l[1]); }
  }
  return Infinity;
}
// ---- her outline (a convex polygon P) against a point, a line and a thing ----
// metres from x, z to P, 0 in or on it
function farbPtPoly(P, x, z){ let sg = 0, ins = true;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++){ const cr = (P[i][0] - P[j][0]) * (z - P[j][1]) - (P[i][1] - P[j][1]) * (x - P[j][0]); if (cr > 1e-12 || cr < -1e-12){ const g = cr > 0 ? 1 : -1; if (sg && g !== sg){ ins = false; break; } sg = g; } }
  if (ins) return 0; let m = Infinity; for (let i = 0, j = P.length - 1; i < P.length; j = i++){ const d = farbSegD(x, z, P[j][0], P[j][1], P[i][0], P[i][1]); if (d < m) m = d; } return m; }
const farbTurn = (px, pz, qx, qz, rx, rz) => (qx - px) * (rz - pz) - (qz - pz) * (rx - px);
// metres between the line a-b and P, 0 where they touch or cross (two lines that do not cross are nearest at an end of one of them)
function farbSegPoly(P, ax, az, bx, bz){ if (farbPtPoly(P, ax, az) === 0 || farbPtPoly(P, bx, bz) === 0) return 0; let m = Infinity;
  for (let i = 0, j = P.length - 1; i < P.length; j = i++){ const px = P[j][0], pz = P[j][1], qx = P[i][0], qz = P[i][1];
    const d1 = farbTurn(px, pz, qx, qz, ax, az), d2 = farbTurn(px, pz, qx, qz, bx, bz), d3 = farbTurn(ax, az, bx, bz, px, pz), d4 = farbTurn(ax, az, bx, bz, qx, qz);
    if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) return 0;
    const d = Math.min(farbSegD(px, pz, ax, az, bx, bz), farbSegD(ax, az, px, pz, qx, qz), farbSegD(bx, bz, px, pz, qx, qz)); if (d < m) m = d; }
  return m; }
// a closed outline Q of any shape against P: 0 where they overlap (an edge of Q touches P, or P lies inside Q)
function farbRingD(P, Q){ let m = Infinity; for (let i = 0, j = Q.length - 1; i < Q.length; j = i++){ const d = farbSegPoly(P, Q[j][0], Q[j][1], Q[i][0], Q[i][1]); if (d === 0) return 0; if (d < m) m = d; } return farbInPoly(Q, P[0][0], P[0][1]) ? 0 : m; }
const farbBoxPts = o => { const nx = o.uz, nz = -o.ux; return [[1, 1], [1, -1], [-1, -1], [-1, 1]].map(([a, b]) => [o.x + o.ux * o.l * a + nx * o.w * b, o.z + o.uz * o.l * a + nz * o.w * b]); };
// a harbour unit's ground as outlines: its block, and its fill behind it where it has one
function farbUnitRings(U){ const g = ugeo(U), R = [[[g.E, 0], [g.E, -g.B], [-g.E, -g.B], [-g.E, 0]].map(([lx, lz]) => unitW(U, lx, lz))]; if (U.f){ const F = []; for (let i = 0; i + 1 < U.f.length; i += 2) F.push(unitW(U, U.f[i], U.f[i + 1])); R.push(F); } return R; }
// metres between her outline P and a thing, 0 where they touch (an ellipse's is a floor under the true distance)
function farbPolyD(P, o){
  switch (o.k){
    case 'c': return Math.max(0, farbPtPoly(P, o.x, o.z) - o.r);
    case 's': return Math.max(0, farbSegPoly(P, o.ax, o.az, o.bx, o.bz) - o.r);
    case 'l': { const Q = o.P; let m = Q.length === 1 ? farbPtPoly(P, Q[0][0], Q[0][1]) : Infinity; for (let i = 1; i < Q.length && m > 0; i++){ const d = farbSegPoly(P, Q[i - 1][0], Q[i - 1][1], Q[i][0], Q[i][1]); if (d < m) m = d; } return Math.max(0, m - o.r); }
    case 'b': return farbRingD(P, o.Q || (o.Q = farbBoxPts(o)));
    case 'p': return farbRingD(P, o.P);
    case 'e': { const ct = Math.cos(o.th), st = Math.sin(o.th); return Math.max(Math.max(0, farbPtPoly(P.map(([x, z]) => { const dx = x - o.x, dz = z - o.z; return [(dx * ct + dz * st) / o.a, (-dx * st + dz * ct) / o.b]; }), 0, 0) - 1) * Math.min(o.a, o.b), farbPtPoly(P, o.x, o.z) - Math.max(o.a, o.b)); }
    case 'u': { const G = o.G || (o.G = farbUnitRings(o.U)); let m = farbRingD(P, G[0]); if (m > 0 && G[1]) m = Math.min(m, farbRingD(P, G[1])); return m; }
  }
  return Infinity;
}
// A breakwater for a boat: how far out from its line (outside its outline) its rock stands at her keel's depth, y m under mean sea
// level (under 0: her keel is over it). The line itself where she floats over the crest's shoulder; never beyond the rock's foot
function farbMoloR(o, y){ const M = FARB.molo; return Math.max(0, o.base + M.run * Math.min(M.foot, y)); }
// metres from a point, and from her outline, to a breakwater's line or outline itself
function farbCoreDp(o, x, z){ if (o.k !== 'l') return farbD(o, x, z); const Q = o.P; let m = Q.length === 1 ? Math.hypot(x - Q[0][0], z - Q[0][1]) : Infinity; for (let i = 1; i < Q.length; i++){ const d = farbSegD(x, z, Q[i - 1][0], Q[i - 1][1], Q[i][0], Q[i][1]); if (d < m) m = d; } return m; }
function farbCoreD(P, o){ if (o.k !== 'l') return farbRingD(P, o.P); const Q = o.P; let m = Q.length === 1 ? farbPtPoly(P, Q[0][0], Q[0][1]) : Infinity; for (let i = 1; i < Q.length && m > 0; i++){ const d = farbSegPoly(P, Q[i - 1][0], Q[i - 1][1], Q[i][0], Q[i][1]); if (d < m) m = d; } return m; }
// Whether the points Q (or two, a line), each with r m round it, lie wholly ahead of her, astern or to one side, farther from her middle X, Z than hl along her and hb across (s, c: her heading's
// sine and cosine): then nothing of what is drawn between them is nearer her outline than the margin in hl and hb, and the distance itself is not worked out. What lies by a berth is mostly so, and a
// manoeuvre asks for thousands of places there (steg 142, 29.12.2026)
function farbApart(Q, r, X, Z, s, c, hl, hb){ let a = true, b = true, d = true, e = true; hl += r; hb += r; for (let i = 0; i < Q.length; i++){ const x = Q[i][0] - X, z = Q[i][1] - Z, u = x * s - z * c, v = x * c + z * s; if (u <= hl) a = false; if (u >= -hl) b = false; if (v <= hb) d = false; if (v >= -hb) e = false; if (!a && !b && !d && !e) return false; } return Q.length > 0; }
function farbApartL(ax, az, bx, bz, X, Z, s, c, hl, hb){ ax -= X; az -= Z; bx -= X; bz -= Z; const u = ax * s - az * c, w = bx * s - bz * c; if (u > hl && w > hl || u < -hl && w < -hl) return true; const v = ax * c + az * s, y = bx * c + bz * s; return v > hb && y > hb || v < -hb && y < -hb; }
// the same for a thing (a mole with the farthest its stones reach)
function farbApartO(o, X, Z, s, c, hl, hb){
  switch (o.k){
    case 'c': return farbApartL(o.x, o.z, o.x, o.z, X, Z, s, c, hl + o.r, hb + o.r);
    case 's': return farbApartL(o.ax, o.az, o.bx, o.bz, X, Z, s, c, hl + o.r, hb + o.r);
    case 'b': return farbApart(o.Q || (o.Q = farbBoxPts(o)), 0, X, Z, s, c, hl, hb);
    case 'l': case 'p': return farbApart(o.P, o.molo ? farbMoloR(o, Infinity) : o.k === 'l' ? o.r : 0, X, Z, s, c, hl, hb);
    case 'u': { const G = o.G || (o.G = farbUnitRings(o.U)); return farbApart(G[0], 0, X, Z, s, c, hl, hb) && (!G[1] || farbApart(G[1], 0, X, Z, s, c, hl, hb)); }
  } return false; }
// a thing's box (m), kept on it
function farbBB(o){ if (o.bb) return o.bb; let x0, z0, x1, z1;
  if (o.k === 'c' || o.k === 'e' || o.k === 'b' || o.k === 'u'){ const e = o.k === 'c' ? o.r : o.k === 'e' ? Math.max(o.a, o.b) : o.k === 'b' ? Math.hypot(o.l, o.w) : (o.U.y ? 200 : 120), cx = o.k === 'u' ? o.U.o[0] : o.x, cz = o.k === 'u' ? o.U.o[1] : o.z; x0 = cx - e; x1 = cx + e; z0 = cz - e; z1 = cz + e; }
  else if (o.k === 's'){ x0 = Math.min(o.ax, o.bx) - o.r; x1 = Math.max(o.ax, o.bx) + o.r; z0 = Math.min(o.az, o.bz) - o.r; z1 = Math.max(o.az, o.bz) + o.r; }
  else { const r = (o.k === 'l' ? o.r : 0) + (o.reach || 0); x0 = z0 = Infinity; x1 = z1 = -Infinity; for (const q of o.P){ if (q[0] < x0) x0 = q[0]; if (q[0] > x1) x1 = q[0]; if (q[1] < z0) z0 = q[1]; if (q[1] > z1) z1 = q[1]; } x0 -= r; x1 += r; z0 -= r; z1 += r; }
  return o.bb = [x0, z0, x1, z1]; }
// into a layer: a map from a cell of FARB.C m to the things whose box touches it
function farbPut(M, o){ const b = farbBB(o), C = FARB.C; for (let j = Math.floor(b[1] / C); j <= Math.floor(b[3] / C); j++) for (let i = Math.floor(b[0] / C); i <= Math.floor(b[2] / C); i++){ const k = i * 1048576 + j, a = M.get(k); if (a) a.push(o); else M.set(k, [o]); } return o; }
// a pier's box of the packs or of Senja (PIERBOX: its length q.l along ang), and a bridge's piers and deck pieces (obsBridge, as the 3D view builds them)
const farbPier = (q, what) => ({k:'b', x:q.x, z:q.z, l:q.l / 2, w:q.w / 2, ux:Math.sin(q.ang), uz:Math.cos(q.ang), what:what || (q.made ? 'kai' : q.bw ? 'molo' : 'brygge'), id:(q.made ? 'kai#' : 'brygge#') + Math.round(q.x) + ',' + Math.round(q.z)});
function farbBridge(M, br){ const B = obsBridge(br), id = Math.round(br[4]) + ',' + Math.round(br[5]);
  for (const p of B.piers) farbPut(M, {k:'c', x:p.x, z:p.z, r:p.r, what:'brupilar', id:'bru#' + Math.round(p.x) + ',' + Math.round(p.z)});
  for (const d of B.deck) farbPut(M, {k:'s', ax:d.ax, az:d.az, bx:d.bx, bz:d.bz, r:d.r, under:d.under, what:'brudekke', id:'dekk#' + id}); }

// ---- the layers ----
// A tile's layer is asked for by the tile a point lies in, but a thing does not stop at a tile's border: Karmsund bru lies in the
// tile west of the sound and reaches 50 m into the next, where a hull under it asked that tile only and saw no bridge (found by
// the field's check against the geometry, 23.11.2026). So each layer's cells that lie in another tile are written down (FARB.ovr: the
// cell, and how to get the layer), and a look at a cell takes those too.
function farbOver(M, tx, ty, id, get){ if (!M || !MAPD.man) return; const T = MAPD.man.tile * 1000, C = FARB.C;
  for (const k of M.keys()){ const i = Math.floor(k / 1048576), j = k - i * 1048576; if (Math.floor(i * C / T) === tx && Math.floor(j * C / T) === ty) continue; const key = k + '|' + id; if (FARB.ovd.has(key)) continue; FARB.ovd.add(key); const a = FARB.ovr.get(k); if (a) a.push(get); else FARB.ovr.set(k, [get]); } }
// Each is built by a generator that stops for breath every few things, so farbNeed can build it in slices between the frames
// (farbRunA); asked without that (the tests, a first look) it is built at once (farbRun). One clock times the slices of a turn of
// the event loop (FARB.t0, set at the first of the map's work in the turn), whichever generators run in it: a thousand small ones
// one after the other were else a thousand slices that never stopped for breath. FARB.slice is the time the map takes before it
// lets go (ms); the longest it was held, by that and the step it was in, is kept in FARB.F.n.slice (farsjekk.py reads it with the
// CPU slowed four times: 4 ms at most).
function farbRun(g){ let r; while (!(r = g.next()).done); return r.value; }
// (one channel for them all, those that wait in turn: made anew and closed for each breath, as it was till 29.12.2026, the breaths of a plan took more time than its reckoning)
const farbBreath = () => new Promise(r => { const W = FARB.wait || (FARB.wait = []); if (typeof MessageChannel !== 'function') return void setTimeout(r, 0);
  if (!FARB.port){ const c = new MessageChannel(); c.port1.onmessage = () => { const f = W.shift(); if (f) f(); if (!W.length && c.port1.unref) c.port1.unref(); }; FARB.port = c; } if (!W.length && FARB.port.port1.ref) FARB.port.port1.ref(); W.push(r); FARB.port.port2.postMessage(0); });   // (ref, unref: Node's, which else never ends)
function farbTurn0(){ if (FARB.live) return; FARB.live = true; FARB.t0 = performance.now(); farbBreath().then(() => { FARB.live = false; }); }
async function farbRunA(g){ let r; const F = FARB.F, note = () => { const dt = performance.now() - FARB.t0; if (!F) return; if (dt > F.n.slice) F.n.slice = dt; F.n.h[dt >= 8 ? 8 : Math.floor(dt)]++; if (dt > 3 && F.n.long.length < 40) F.n.long.push([Math.round(FARB.t0), +dt.toFixed(1), F.at]); };
  const breath = async () => { note(); await farbBreath(); FARB.live = false; farbTurn0(); };
  farbTurn0();
  for (;;){ const t = F && F.steps ? performance.now() : 0; r = g.next(); if (t){ const dt = performance.now() - t; if (dt > F.n.step) F.n.step = dt; if (dt > 1.5 && F.n.long.length < 40) F.n.long.push(['skritt', +dt.toFixed(1), F.at]); }
    if (r.done) break; if (r.value === 1 || performance.now() - FARB.t0 > FARB.slice) await breath(); }   // (yield 1: a step that cannot be cut comes next, and gets a turn of its own)
  // (a generator that had nothing to do is over at once: a thousand of those in a row stop for breath here)
  if (performance.now() - FARB.t0 > FARB.slice) await breath(); else note(); return r.value; }
// Senja's own: the piers, breakwaters and quay decks (PIERBOX), the bridges, the sea marks, and the wind turbines everywhere (which
// of them stand in the sea is asked when the map there is in)
function* farbStatG(){ const at = v => { if (FARB.F) FARB.F.at = 'lag:faste:' + v; }, M = new Map(); let n = 0; at('brygger');
  for (const q of PIERBOX){ farbPut(M, farbPier(q)); if (!(++n & 3)) yield; }
  at('bruer'); for (const br of BRIDGES){ yield 1; if (!bridgeUnderUnit(br)) farbBridge(M, br); }
  at('merker'); for (const mk of SEAMARKS.marks){ const r = obsMarkR[mk[2]]; if (r) farbPut(M, {k:'c', x:mk[0] * 1000, z:mk[1] * 1000, r, what:'merke', id:'merke#' + Math.round(mk[0] * 1000) + ',' + Math.round(mk[1] * 1000), mk}); if (!(++n & 7)) yield; }
  at('turbiner'); if (VIND) for (const q of VIND.t){ farbPut(M, {k:'c', x:q[0], z:q[1], r:Math.max(5, q[2] * 0.11), what:'vindturbin', id:'turbin#' + Math.round(q[0]) + ',' + Math.round(q[1]), turb:true}); if (!(++n & 7)) yield; }
  return M; }
function* farbUnitG(){ const M = new Map(); let n = 0; for (const U of UNITA){ farbPut(M, {k:'u', U, what:'kai', id:'enhet#' + U.id}); if (!(++n & 7)) yield; } return M; }
// Father's naust's pile quay and the rorbuer's quays found so far (the boxes 11b-obstacles.js fixIndex has)
function farbSiteM(){ const M = new Map();
  if (S && S.naust && S.naust.o){ const n = S.naust, nx = -n.u[1], nz = n.u[0], fx = n.o[0] - n.u[0] * 0.5, fz = n.o[1] - n.u[1] * 0.5; farbPut(M, {k:'b', x:fx - nx * 1.7, z:fz - nz * 1.7, l:8.1, w:1.7, ux:n.u[0], uz:n.u[1], what:'naustkai', id:'naust'}); }
  for (const R of RORBUER) if (R.site){ const n = R.site, nx = -n.u[1], nz = n.u[0], w = RORBU.out / 2; farbPut(M, {k:'b', x:n.o[0] - nx * w, z:n.o[1] - nz * w, l:RORBU.hl, w, ux:n.u[0], uz:n.u[1], what:'rorbukai', id:'rorbu#' + R.id}); }
  // The quay the 3D view builds from the shore out to a berth the company holds (view3d/22-docks-air.js quayMod: bays of 6 m along the
  // face about the berth's middle, from 1.5 m (3 m at a coast face) in from the face out to her side): it stands there also while she
  // is away. (Where a boat lies, hers or a harbour's own, the quay is between her and the shore, and she is in the map as a vessel
  // lying still.)
  // (S.havn is read as it is: havnStore() makes it in the save where it is not, and the map writes nothing to a save)
  try { const st = S && S.havn; if (st && st.s) for (const id in st.s){ const b = st.s[id], f = b.face; if (!b.vid || !f || f.dock) continue; let out = f.out; if (out === undefined && typeof berthPose === 'function'){ const bp = berthPose(id, b.vtype); out = bp && bp.face ? bp.face.out : 0; }
      if (!(f.kind === 2 || f.kind === 3 || (out || 0) > 0.3)) continue; out = out || 0; const inl = f.kind === 3 ? 3 : f.tre ? 0.5 : 1.5, nb = Math.ceil(((b.L || 10) + 4) / 6), mid = (out - inl) / 2;
      farbPut(M, {k:'b', x:f.x + f.nx * mid, z:f.z + f.nz * mid, l:nb * 3, w:(out + inl) / 2, ux:f.ux, uz:f.uz, what:'kai', id:'kaiplass#' + id}); } } catch (e){}
  return M; }
function farbGlob(){ const Y = FARB.lay, n = UNITA.length;
  if (!Y.stat || Y.statN !== n){ Y.stat = farbRun(farbStatG()); Y.statN = n; }
  if (!Y.unit || Y.unitN !== n){ Y.unit = farbRun(farbUnitG()); Y.unitN = n; }
  let hk = ''; try { const st = S && S.havn; if (st && st.s) for (const id in st.s) if (st.s[id].vid) hk += id + ':' + st.s[id].vid + ';'; } catch (e){}
  const key = (S && S.naust && S.naust.o ? S.naust.o.join(',') : '') + '|' + (RORBU.ver || 0) + '|' + hk; if (Y.siteKey !== key){ Y.site = farbSiteM(); Y.siteKey = key; }
  return Y; }
// The trade places' zones (11b-obstacles.js portZones), a tile's floating docks and open piers taken away there (vecGone) and what the
// 3D view builds of its piers, slabs and breakwaters (vecDrawn): the same rules, in slices, kept here; where the game has worked one
// out already (the 3D view asks for the tiles round the boat), that one is taken
function* farbZonesG(){ if (PORTZ.list) return PORTZ; if (FARB.pz) return FARB.pz; if (FARB.F) FARB.F.at = 'lag:soner';
  const list = [], cells = new Map(), put = (z, x0, z0, x1, z1) => { for (let i = Math.floor((x0 - 60) / 1000); i <= Math.floor((x1 + 60) / 1000); i++) for (let j = Math.floor((z0 - 60) / 1000); j <= Math.floor((z1 + 60) / 1000); j++){ const k = i * 65536 + j; let a = cells.get(k); if (!a) cells.set(k, a = []); a.push(z); } };
  for (const pt of PORTS){ if (pt.havOnly) continue; let f = null; try { f = quayFace(pt.id, 'main'); } catch (e){}
    const px = pt.p.x * 1000, pz = pt.p.y * 1000, segs = [];
    if (f){ const e = f.hl + PORTZ.past; segs.push([f.x - f.ux * e, f.z - f.uz * e, f.x + f.ux * e, f.z + f.uz * e], [px, pz, f.x, f.z]); }
    else if (pt.coast) segs.push([px, pz, pt.coast.x * 1000, pt.coast.y * 1000]); else segs.push([px, pz, px, pz]);
    for (const g of segs){ list.push(g); put(g, Math.min(g[0], g[2]), Math.min(g[1], g[3]), Math.max(g[0], g[2]), Math.max(g[1], g[3])); } yield; }
  return FARB.pz = {list, cells, r:PORTZ.r}; }   // (kept here: the game's own, which the old Autonav reads, is the game's to build)
function farbInZone(Z, x, z){ const L = Z.cells.get(Math.floor(x / 1000) * 65536 + Math.floor(z / 1000)); if (!L) return false;
  for (const [ax, az, bx, bz] of L){ const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2)) : 0; if (Math.hypot(x - ax - dx * u, z - az - dz * u) < Z.r) return true; }
  return false; }
function* farbGoneG(t){ const o0 = VECGONE.get(t); if (o0) return o0; const PZ = yield* farbZonesG(); if (FARB.F) FARB.F.at = 'lag:borte'; let n = 0;
  const box = q => { const ax = Math.sin(q.ang), az = Math.cos(q.ang), nx = Math.cos(q.ang), nz = -Math.sin(q.ang); for (const s of [-1, -0.5, 0, 0.5, 1]) for (const k of [-1, 0, 1]) if (farbInZone(PZ, q.x + ax * s * q.l / 2 + nx * k * q.w / 2, q.z + az * s * q.l / 2 + nz * k * q.w / 2)) return true; return false; };
  const fmK = q => q.fm ? Math.round(q.fm[0]) + ':' + Math.round(q.fm[1]) : null, hit = new Set(), piers = new Set(), fd = new Set();
  for (const q of t.piers || []){ if (!q.made && !q.bw && !q.closed && fmK(q) && box(q)) hit.add(fmK(q)); yield; }
  yield;
  if (hit.size) for (const q of t.piers || []){ if (!q.made && !q.bw && !q.closed && hit.has(fmK(q))) piers.add(q); if (!(++n & 15)) yield; }
  if (FARB.F) FARB.F.at = 'lag:borte:flyte'; yield 1; const FT = flyteTile(t.tx, t.ty); yield 1;
  for (const d of FT){ if (d.L.some(l => l.p.some(([x, z]) => farbInZone(PZ, x, z)))) fd.add(Math.round(d.mx) + ':' + Math.round(d.mz)); yield; }
  if (fd.size) for (const q of t.piers || []){ if (q.fm){ const rx = Math.round(q.fm[0]), rz = Math.round(q.fm[1]); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (fd.has((rx + a) + ':' + (rz + b))) piers.add(q); } if (!(++n & 15)) yield; }
  return {piers, fd}; }
function* farbDrawnG(t){ const o0 = VECDRAWN.get(t); if (o0 && o0.n === UNITA.length) return o0; if (FARB.F) FARB.F.at = 'lag:tegnet'; let n = 0;
  const T = MAPD.man ? MAPD.man.tile * 1000 : 50000, UN = UNITA.filter(U => U.o[0] > t.x0 - 300 && U.o[0] < t.x0 + T + 300 && U.o[1] > t.z0 - 300 && U.o[1] < t.z0 + T + 300);
  const under = (x, z) => unitCovers(x, z, 3);
  const onU = (x, z) => UN.some(U => { const [lx, lz] = unitL(U, x, z), g = ugeo(U); return groundOut(U, lx, lz) <= 2 || (Math.abs(lx) <= g.basinX && lz >= 0 && lz <= g.basinZ); });
  const boxOnU = q => { const ax = Math.sin(q.ang), az = Math.cos(q.ang), nx = Math.cos(q.ang), nz = -Math.sin(q.ang); for (let s = -1; s <= 1; s += 0.25) for (const k of [-1, 0, 1]) if (onU(q.x + ax * s * q.l / 2 + nx * k * q.w / 2, q.z + az * s * q.l / 2 + nz * k * q.w / 2)) return true; return false; };
  const G = yield* farbGoneG(t), FK = new Set(); if (FARB.F) FARB.F.at = 'lag:tegnet:flyte';
  for (const d of flyteTile(t.tx, t.ty)){ yield; const key = Math.round(d.mx) + ':' + Math.round(d.mz); if (!under(d.mx, d.mz) && !G.fd.has(key)) FK.add(key); }
  if (FARB.F) FARB.F.at = 'lag:tegnet';
  const isF = (x, z) => { if (!FK.size) return false; const rx = Math.round(x), rz = Math.round(z); for (let a = -1; a <= 1; a++) for (let b = -1; b <= 1; b++) if (FK.has((rx + a) + ':' + (rz + b))) return true; return false; };
  const slabF = P => { let cx = 0, cz = 0; for (const [x, z] of P){ cx += x; cz += z; } return isF(cx / P.length, cz / P.length); };
  const flo = new Set(), piers = [], slabs = [], molos = [];
  for (const q of t.piers || []){ yield; if (G.piers.has(q)) continue; if (q.fm && isF(q.fm[0], q.fm[1])){ flo.add(q); if (!under(q.x, q.z)) piers.push(q); } else if (!under(q.x, q.z) && !(UN.length && boxOnU(q))) piers.push(q); }
  // (a slab's corners and a breakwater's line are asked a few at a time: a long breakwater against the harbour units every third
  // metre was one step of 5 ms)
  for (const P of t.slabs || []){ yield; if (!(P && P.length > 3)) continue; let un = false, cx = 0, cz = 0, k = 0; for (const [x, z] of P){ if (under(x, z)){ un = true; break; } cx += x; cz += z; if (!(++k & 15)) yield; } if (!un && !under(cx / P.length, cz / P.length) && !vecGoneSlab(G, P)) slabs.push([P, slabF(P)]); }
  for (const P of t.molos || []){ yield; let on = false, k = 0; if (UN.length) for (let a = 0; a < P.length && !on; a++){ const [ax, az] = P[a], [bx, bz] = P[Math.min(a + 1, P.length - 1)], m = Math.max(1, Math.ceil(Math.hypot(bx - ax, bz - az) / 3)); for (let q = 0; q <= m; q++){ if (onU(ax + (bx - ax) * q / m, az + (bz - az) * q / m)){ on = true; break; } if (!(++k & 15)) yield; } } if (!on) molos.push(P); }
  return {n:UNITA.length, piers, flo, slabs, molos}; }
// The small boats of a marina, as the 3D view lays them (view3d/17g-marina.js marinaBuild), for the map: which berths are taken
// changes with the season and by a fixed chance, so the map takes every berth there can be a boat in.
//  - At a floating dock: bow in at the fingers on both sides, 0.6 m off the dock, a boat up to 9 m long: nobody within
//    w / 2 + 9.6 m of the dock's line (a piece of it 4 m or longer; shorter has no berths).
//  - With no berth at a dock: on buoys in rows, 10 m apart and 14 m between the rows, inside the outline, each swinging with the
//    wind: a circle of 7 m round each (her half length 4.5 m, and the buoy 2 m ahead of her).
//    (The view leaves out a buoy under a pier; the map keeps its circle there, where the pier is a thing anyway.)
// docks: [{w, p:[[x, z] ...]}] the lines of the floating docks that are drawn there; water(x, z): whether a boat can lie there
// (not on land, not in a trade place's zone, where the way to the quay goes)
function farbMarina(cx, cz, rel, docks, water){ const out = [], P = []; let x0 = 1e18, x1 = -1e18, z0 = 1e18, z1 = -1e18;
  for (let i = 0; i < rel.length; i += 2){ const x = rel[i] + cx, z = rel[i + 1] + cz; P.push([x, z]); if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  for (const L of docks) for (let k = 1; k < L.p.length; k++){ const a = L.p[k - 1], b = L.p[k]; if (Math.hypot(b[0] - a[0], b[1] - a[1]) < 4) continue; out.push({k:'l', P:[a, b], r:L.w / 2 + 9.6, what:'småbåt', id:'marina#' + Math.round(a[0]) + ',' + Math.round(a[1])}); }
  if (!out.length) for (let z = z0 + 5; z < z1; z += 14) for (let x = x0 + 5; x < x1; x += 10) if (farbInPoly(P, x, z) && water(x, z)) out.push({k:'c', x, z, r:7, what:'småbåt', id:'bøye#' + Math.round(x) + ',' + Math.round(z)});
  return out; }
// a vec tile's own: its piers and quay decks as boxes (a pier mapped as an area as its outline instead), its slab piers and closed
// breakwaters as outlines, a breakwater mapped as a line as a line 9 m wide, and its bridges
function* farbTileG(t){ const M = new Map(), V = yield* farbDrawnG(t); if (FARB.F) FARB.F.at = 'lag:flis'; let n = 0;
  for (const q of V.piers){ if (!(++n & 3)) yield; if (q.closed && !q.bw && !q.made && t.slabs && t.slabs[q.src]) continue; farbPut(M, farbPier(q, V.flo.has(q) ? 'flytebrygge' : null)); }
  for (const [P, f] of V.slabs){ if (!(++n & 3)) yield; farbPut(M, {k:'p', P, what:f ? 'flytebrygge' : 'brygge', id:'flate#' + Math.round(P[0][0]) + ',' + Math.round(P[0][1])}); }
  for (const P of V.molos){ if (!(++n & 3)) yield; if (!P || P.length < 2) continue; const cl = P.length > 3 && Math.hypot(P[0][0] - P[P.length - 1][0], P[0][1] - P[P.length - 1][1]) < 1;
    // (what nobody passes is what stands dry at the highest tide; how near a boat can go is by her draught and the water, farbMoloR)
    const base = cl ? 0 : FARB.molo.half, r0 = Math.max(0, base - FARB.molo.run * farbHat(P[0][0], P[0][1])), id = 'molo#' + Math.round(P[0][0]) + ',' + Math.round(P[0][1]);
    farbPut(M, cl ? {k:'p', P, what:'molo', id, molo:1, base, reach:FARB.molo.run * FARB.molo.foot} : {k:'l', P, r:r0, what:'molo', id, molo:1, base, reach:base - r0 + FARB.molo.run * FARB.molo.foot}); }
  for (const br of t.bridges || []){ yield 1; if (!bridgeUnderUnit(br)) farbBridge(M, br); }
  // the marinas whose middle lies in the tile (the view takes the floating docks of that tile), with the docks that are drawn
  if (typeof MARINA !== 'undefined' && MARINA && MAPD.man){ if (FARB.F) FARB.F.at = 'lag:marina'; const T = MAPD.man.tile * 1000, G = yield* farbGoneG(t), PZ = yield* farbZonesG(), FT = flyteTile(t.tx, t.ty);
    for (const [cx, cz, rel] of MARINA.m){ if (Math.floor(cx / T) !== t.tx || Math.floor(cz / T) !== t.ty) continue; yield;
      let x0 = 1e18, x1 = -1e18, z0 = 1e18, z1 = -1e18; for (let i = 0; i < rel.length; i += 2){ const x = rel[i] + cx, z = rel[i + 1] + cz; if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
      const docks = []; for (const d of FT) if (d.mx > x0 - 30 && d.mx < x1 + 30 && d.mz > z0 - 30 && d.mz < z1 + 30 && !unitCovers(d.mx, d.mz, 3) && !G.fd.has(Math.round(d.mx) + ':' + Math.round(d.mz))) for (const L of d.L) docks.push(L);
      for (const o of farbMarina(cx, cz, rel, docks, (x, z) => !farbInZone(PZ, x, z) && farbLand(x, z) === 0)){ farbPut(M, o); if (!(++n & 7)) yield; } } }
  return {M, n:UNITA.length, dock:null, dockV:-1}; }
// the tile's layer where it is built (null where not: farbNeed builds it), and the coast harbours' floating docks and gangways in it,
// which come when a harbour is moored (05-vessels.js moorHarbour, FDOCK.ver)
function farbTile(t){ const Y = FARB.til.get(t); if (!Y || Y.n !== UNITA.length) return null;
  if (Y.dockV !== FDOCK.ver){ const M = new Map(); for (const h of t.npc || []) for (const d of h.docks || []){ const L = d.np * FDOCK.PL, sm = d.s0 + L / 2;
      farbPut(M, {k:'b', x:d.o[0] + d.n[0] * sm, z:d.o[1] + d.n[1] * sm, l:L / 2, w:FDOCK.PW / 2, ux:d.n[0], uz:d.n[1], what:'flytebrygge', id:'fb#' + Math.round(d.o[0]) + ',' + Math.round(d.o[1])});
      farbPut(M, {k:'b', x:d.o[0] + d.n[0] * d.s0 / 2, z:d.o[1] + d.n[1] * d.s0 / 2, l:d.s0 / 2, w:0.8, ux:d.n[0], uz:d.n[1], what:'flytebrygge', id:'lg#' + Math.round(d.o[0]) + ',' + Math.round(d.o[1])}); }
    Y.dock = M; Y.dockV = FDOCK.ver; if (M.size){ const tk = t.tx + ':' + t.ty; farbOver(M, t.tx, t.ty, 'd' + tk, () => { const tt = VEC.tiles.get(tk), Q = tt && FARB.til.get(tt); return Q && Q.dockV === FDOCK.ver ? Q.dock : null; }); } }
  return Y; }
// a chart tile's sea marks (01e-marks.js MARKS.tiles), built when first asked (a tile has some hundreds)
function* farbMarksG(k){ const t = MARKS.tiles.get(k); if (!t) return null; let Y = FARB.mk.get(k); if (Y && Y.t === t) return Y.M; let n = 0;
  const M = new Map(); for (const mk of t.marks){ const r = obsMarkR[mk[2]]; if (r) farbPut(M, {k:'c', x:mk[0] * 1000, z:mk[1] * 1000, r, what:'merke', id:'merke#' + Math.round(mk[0] * 1000) + ',' + Math.round(mk[1] * 1000), mk}); if (!(++n & 3)) yield; }
  FARB.mk.set(k, {t, M}); { const q = k.split(':'); farbOver(M, +q[0], +q[1], 'm' + k, () => { const Q = FARB.mk.get(k); return Q ? Q.M : null; }); } return M; }
function farbMarks(k){ const t = MARKS.tiles.get(k); if (!t) return null; const Y = FARB.mk.get(k); return Y && Y.t === t ? Y.M : farbRun(farbMarksG(k)); }
// The ground of the foreshore at x, z as the 3D view draws it (m over mean sea level): FARB.shore.top on the coast line and on land,
// falling seaward to FARB.shore.deep; null off it (the chart's depth holds there), NaN where the coast is not known. From the coast's
// line as it is (raw): the view draws the ramp from the line whether or not a pocket lies over it
function farbShoreG(x, z){ const c = farbCoast(x, z, FARB.shore.reach + 2, true); if (c !== c) return NaN; FARB.fs = FARB.mole ? 100 + Math.max(c, Math.min(FARB.moleC, c * FARB.shore.gMole / FARB.shore.g)) : c; if (c === 0) return FARB.shore.top;
  if (c >= FARB.shore.reach + 2) return null; const g = FARB.shore.top - c * (FARB.mole ? FARB.shore.gMole : FARB.shore.g); return g > FARB.shore.deep ? g : null; }
// A rock as the 3D view shapes it (view3d/17i-rocks.js rockShape: the same seed and the same draws): an ellipse of its whole foot, which
// lies 2.4 m under mean sea level, so no boat is sent over any of it. Not one well inside a harbour's water or under the foreshore's
// ground, which the view does not draw. Shaped a square km at a time (the game's index of the rocks is by the km: asked for a cell of
// 250 m it gave the whole km's, sixteen times over) and laid in the cells of FARB.C m each one's foot can reach; kept while the
// marks are the same. In steps: farbNeed and the field's job shape them between the frames; asked before that, at once
// (with the chart's own depths in, 01b-mapdata.js depthFine, the ground is theirs, as in the view: shaped again when a window comes)
const farbRocksVer = () => SJO.on ? MARKS.ver + '|' + SJO.ver : MARKS.ver;
function* farbRocksKmG(gx, gy){ if (FARB.rkV !== farbRocksVer()){ FARB.rkV = farbRocksVer(); FARB.rkm.clear(); FARB.rk.clear(); } const kk = gx * 65536 + gy; if (FARB.rkm.has(kk)) return true;
  let Q, n = 0, whole = true; const C = FARB.C, L = [];
  yield 1; try { Q = rocksIn(gx + 0.001, gy + 0.001, gx + 0.999, gy + 0.999); } catch (e){ return false; }
  yield; for (const q of Q){ if (Math.floor(q[0]) !== gx || Math.floor(q[1]) !== gy) continue; yield;
    try { const p = {x:q[0], y:q[1]};
      if (inHarbour(p) && inHarbour({x:p.x + 0.015, y:p.y}) && inHarbour({x:p.x - 0.015, y:p.y}) && inHarbour({x:p.x, y:p.y + 0.015}) && inHarbour({x:p.x, y:p.y - 0.015})) continue;
      const r = farbRng((Math.imul(Math.round(q[0] * 1e4), 73856093) ^ Math.imul(Math.round(q[1] * 1e4), 19349663)) | 0), Cc = farbTideP(q[0] * 1000, q[1] * 1000).C, A = Math.max(0.35, Cc[0][0] + Cc[1][0]);
      const a = 3.6 + 5.2 * r() * r(), b = a * (0.5 + 0.38 * r()), th = r() * Math.PI, top = A * (-0.1 + 0.85 * r()), f = depthFineM(q[0] * 1000, q[1] * 1000), g = f && f.b < 1 ? -farbDepth(q[0] * 1000, q[1] * 1000) - farbZC(q[0] * 1000, q[1] * 1000) : farbShoreG(q[0] * 1000, q[1] * 1000);
      if (g !== g){ whole = false; continue; } if (g != null && g > top - 0.25) continue;
      L.push({k:'e', x:q[0] * 1000, z:q[1] * 1000, a, b, th, top, what:'skjær', id:'skjær#' + Math.round(q[0] * 1000) + ',' + Math.round(q[1] * 1000)}); } catch (e){ return false; } }
  if (!whole) return false;
  for (const o of L){ if (!(++n & 7)) yield; const e = Math.max(o.a, o.b); for (let j = Math.floor((o.z - e) / C); j <= Math.floor((o.z + e) / C); j++) for (let i = Math.floor((o.x - e) / C); i <= Math.floor((o.x + e) / C); i++){ const k = i * 1048576 + j, A = FARB.rk.get(k); if (A) A.push(o); else FARB.rk.set(k, [o]); } }
  FARB.rkm.set(kk, 1); return true; }
// the rocks whose foot can reach into the cell i, j of FARB.C m (a foot is 8.8 m at the most): null where the map there is not in
function* farbRocksG(i, j){ const C = FARB.C;
  for (let gy = Math.floor((j * C - 9) / 1000); gy <= Math.floor(((j + 1) * C + 9) / 1000); gy++) for (let gx = Math.floor((i * C - 9) / 1000); gx <= Math.floor(((i + 1) * C + 9) / 1000); gx++) if (!(FARB.rkV === farbRocksVer() && FARB.rkm.has(gx * 65536 + gy)) && !(yield* farbRocksKmG(gx, gy))) return null;
  return FARB.rk.get(i * 1048576 + j) || FARB_NONE; }
function farbRocks(i, j){ return farbRun(farbRocksG(i, j)); }

// ---- the harbours' pockets ----
// A harbour unit's dredged basin and the 50 m in front of a designer's quay face are water whatever the coast says (01-world.js
// inHarbourPocket, pocketHit): boxes. So the land a boat can touch by a harbour is the coast's line outside the boxes, and a box's
// own side where it cuts through the coast's land (the wall of what is dug out). A boat whose middle is in a basin reaches out of it,
// so the distance to the land there is to those two, not «far» (the check against the bench's observer, 23.11.2026: 5 poses with the
// hull on land and 26 to 35 m of clearance at her middle).
// the boxes near x, z: {x, z (its middle), ux, uz (along the face), nx, nz (out from it), l, w (half along and out)}; null where none
function farbPockets(x, z){ if (!harbourNear(x, z)) return null; const c = HCELL.get(Math.floor(x / 200) * 65536 + Math.floor(z / 200)); if (!c) return null;
  let Y = FARB.pk.get(c); if (Y && Y.n === c.U.length + c.Q.length) return Y.L;
  const L = [];
  for (const U of c.U){ let b = FARB.pk.get(U); if (!b){ const g = ugeo(U), m = unitW(U, 0, g.basinZ / 2); FARB.pk.set(U, b = {x:m[0], z:m[1], ux:U.u[0], uz:U.u[1], nx:U.n[0], nz:U.n[1], l:g.basinX, w:g.basinZ / 2, walls:null, wv:''}); } L.push(b); }
  for (const f of c.Q){ let b = FARB.pk.get(f); if (!b) FARB.pk.set(f, b = {x:f.x + f.nx * POCKET / 2, z:f.z + f.nz * POCKET / 2, ux:f.ux, uz:f.uz, nx:f.nx, nz:f.nz, l:f.hl + 4, w:POCKET / 2, walls:null, wv:''}); L.push(b); }
  FARB.pk.set(c, {n:c.U.length + c.Q.length, L}); return L.length ? L : null; }
const farbInBox = (b, x, z) => { const dx = x - b.x, dz = z - b.z; return Math.abs(dx * b.ux + dz * b.uz) <= b.l && Math.abs(dx * b.nx + dz * b.nz) <= b.w; };
// The squared distance from x, z to the part of the line a-b that lies outside every box of PK (Infinity where none of it does). The
// distance along a line has one low point, so the nearest point outside is that point, or an end of a piece taken away
function farbSegOutD2(PK, x, z, ax, az, bx, bz){ const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2)) : 0;
  const out = t => { const qx = ax + dx * t, qz = az + dz * t; for (const b of PK) if (farbInBox(b, qx, qz)) return Infinity; return (qx - x) * (qx - x) + (qz - z) * (qz - z); };
  let best = out(u); if (best < Infinity) return best;
  for (const b of PK){ const s0 = (ax - b.x) * b.ux + (az - b.z) * b.uz, ds = dx * b.ux + dz * b.uz, n0 = (ax - b.x) * b.nx + (az - b.z) * b.nz, dn = dx * b.nx + dz * b.nz; let t0 = 0, t1 = 1, ok = true;
    for (const [v0, dv, h] of [[s0, ds, b.l], [n0, dn, b.w]]){ if (Math.abs(dv) < 1e-12){ if (Math.abs(v0) > h){ ok = false; break; } continue; } let a = (-h - v0) / dv, c = (h - v0) / dv; if (a > c){ const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1){ ok = false; break; } }
    if (!ok) continue; const e = 1e-6 + 0.001 / Math.sqrt(L2 || 1);   // (a millimetre outside the box's side)
    if (t0 - e >= 0){ const d = out(t0 - e); if (d < best) best = d; } if (t1 + e <= 1){ const d = out(t1 + e); if (d < best) best = d; } }
  return best; }
// A box's sides where the land stands just outside them (asked every metre, 5 cm out): pieces [ax, az, bx, bz]. Kept while the coast's
// tiles are the same; throws where the map there is not in. In steps (farbNeed finds them between the frames; asked before that, at once)
function* farbWallsG(b){ const v = COAST.built + '|' + UNITA.length; if (b.walls && b.wv === v) return b.walls; const W = []; let m = 0;
  const C = [[-1, -1], [1, -1], [1, 1], [-1, 1]].map(([a, c]) => [b.x + b.ux * b.l * a + b.nx * b.w * c, b.z + b.uz * b.l * a + b.nz * b.w * c]);
  for (let i = 0; i < 4; i++){ const p = C[i], q = C[(i + 1) % 4], len = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.max(1, Math.ceil(len)), mx = (p[0] + q[0]) / 2 - b.x, mz = (p[1] + q[1]) / 2 - b.z, ml = Math.hypot(mx, mz) || 1, ox = mx / ml * 0.05, oz = mz / ml * 0.05; let run = -1;
    for (let k = 0; k <= n; k++){ if (!(++m & 3)) yield; const u = k / n, land = isLand({x:(p[0] + (q[0] - p[0]) * u + ox) / 1000, y:(p[1] + (q[1] - p[1]) * u + oz) / 1000}); if (land && run < 0) run = k;
      if (run >= 0 && (!land || k === n)){ const k1 = land ? k : k - 1, u0 = Math.max(0, (run - 0.5) / n), u1 = Math.min(1, (k1 + 0.5) / n); W.push([p[0] + (q[0] - p[0]) * u0, p[1] + (q[1] - p[1]) * u0, p[0] + (q[0] - p[0]) * u1, p[1] + (q[1] - p[1]) * u1]); run = -1; } } }
  b.walls = W; b.wv = v; return W; }
function farbWalls(b){ return b.walls && b.wv === COAST.built + '|' + UNITA.length ? b.walls : farbRun(farbWallsG(b)); }

// ---- the world under the things: land, the coast's distance, the depth, the tide ----
// 0 water, 1 land, 2 a harbour unit's block or fill; NaN where the map is not in
function farbLand(x, z){ if (FARB.w) return FARB.w.land(x, z); const p = {x:x / 1000, y:z / 1000}; try { return onUnitGround(p) ? 2 : isLand(p) ? 1 : 0; } catch (e){ return NaN; } }
// Metres to the land a boat can touch (0 on it, cap where it is farther off), NaN where it is not known; FARB.mole says whether the
// nearest edge was a breakwater's. The fine coast's line, of every tile the reach touches (01d-coast.js coastDistQ asks the point's
// own tile and the cells round its own: an edge just across a tile's border, or more than a cell away, was not seen); by a harbour
// the line outside the pockets and the pockets' walls (farbPockets). A tile without a fine coast (the open sea) has the coarse
// distance. raw: the coast's line as it is, the pockets not taken out: what the foreshore's ground is drawn from; then FARB.moleC is
// the metres to the nearest edge that is no breakwater's (0: not known)
function farbCoast(x, z, cap, raw){ FARB.mole = 0; FARB.moleC = 0;
  if (FARB.w){ const r = FARB.w.coast(x, z, cap); if (!r) return NaN; if (FARB.w.land(x, z)) return 0; FARB.mole = r[1]; FARB.moleC = Math.min(cap, r[2] || 0); return Math.min(cap, r[0]); }
  const p = {x:x / 1000, y:z / 1000};
  try { if (isLand(p)) return 0; if (raw && inHarbourPocket(p) && coastAt(p) > 0) return 0;
    const PK = raw ? null : farbPockets(x, z), T = MAPD.man.tile * 1000, CC = COAST.CC, tx0 = Math.floor(x / T), ty0 = Math.floor(z / T); let d2 = cap * cap, own = false, mole = 0, c2 = d2;
    for (let ty = Math.floor((z - cap) / T); ty <= Math.floor((z + cap) / T); ty++) for (let tx = Math.floor((x - cap) / T); tx <= Math.floor((x + cap) / T); tx++){
      const pk = MAPD.byTile.get('chart:' + tx + ':' + ty); if (!pk) continue; const I = pk.coast; if (!I) return NaN; if (tx === tx0 && ty === ty0) own = true; const N = I.N; if (!N) continue;
      const ox = tx * T, oz = ty * T, lx = x - ox, lz = z - oz, ed = I.ed, i0 = Math.max(0, Math.floor((lx - cap - COAST.COX) / CC) + 1), i1 = Math.min(N - 1, Math.floor((lx + cap - COAST.COX) / CC) + 1), j0 = Math.max(0, Math.floor((lz - cap - COAST.COY) / CC) + 1), j1 = Math.min(N - 1, Math.floor((lz + cap - COAST.COY) / CC) + 1);
      for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){ const c = j * N + i;
        for (let q = I.cs[c]; q < I.cs[c + 1]; q++){ const e = I.ce[q], o = e * 4, ax = ed[o], az = ed[o + 1], dx = ed[o + 2] - ax, dz = ed[o + 3] - az, L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((lx - ax) * dx + (lz - az) * dz) / L2)) : 0, ex = ax + u * dx - lx, ez = az + u * dz - lz; let dd = ex * ex + ez * ez;
          if (raw && dd < c2 && !I.K[e]) c2 = dd; if (dd >= d2) continue; if (PK){ dd = farbSegOutD2(PK, x, z, ax + ox, az + oz, ed[o + 2] + ox, ed[o + 3] + oz); if (dd >= d2) continue; }
          d2 = dd; mole = I.K[e]; } } }
    if (PK) for (const b of PK) for (const w of farbWalls(b)){ const d = farbSegD(x, z, w[0], w[1], w[2], w[3]); if (d * d < d2){ d2 = d * d; mole = 0; } }
    if (!own){ const far = Math.min(cap, coastDist(p) * 1000), near = Math.sqrt(d2); if (near < far){ FARB.mole = mole; FARB.moleC = Math.min(far, Math.sqrt(c2)); return near; } return far; }   // (the coarse distance, or a neighbour tile's fine line where that is nearer)
    FARB.mole = mole; FARB.moleC = Math.sqrt(c2); return Math.sqrt(d2); } catch (e){ return NaN; } }
// the chart's depth for navigation at chart datum (07-harbours.js depthNav: the harbours dredged), before the foreshore
function farbDepthRaw(x, z){ if (FARB.w) return FARB.w.rawDepth ? FARB.w.rawDepth(x, z) : 50; try { return depthNav({x:x / 1000, y:z / 1000}); } catch (e){ return NaN; } }
// (the tide's place by the km, kept: 03-simulation.js tidePlace keeps only the last km asked for and sorts the stations for every other,
// 40 µs, and a hull or a lattice over a km's border asked for the two in turn)
function farbTideP(x, z){ const rx = Math.round(x / 1000), rz = Math.round(z / 1000), k = rx * 65536 + rz; let v = FARB.tp.get(k); if (!v){ if (FARB.tp.size > 4000) FARB.tp.clear(); FARB.tp.set(k, v = tidePlace({x:rx, y:rz})); } return v; }
const farbZC = (x, z) => FARB.w ? FARB.w.zc(x, z) : farbTideP(x, z).zc;
// A bridge's deck is drawn from mean sea level, and the water comes up under it: the room under a deck is from the highest tide
// (what a bridge's sailing height is measured from), the sum of the tide's parts at the place. Kept on the piece
const farbHat = (x, z) => { if (FARB.w) return FARB.w.hat ? FARB.w.hat(x, z) : 0; let a = 0; for (const c of farbTideP(x, z).C) a += c[0]; return a; };
const farbUnder = o => o.uh !== undefined ? o.uh : (o.uh = o.under - farbHat((o.ax + o.bx) / 2, (o.az + o.bz) / 2));
// the water level over chart datum at H (game hours). Kept by the km for the hour asked last, and for the tide's function (a test puts its own there): it is asked for every place her hull is laid
// down at, a tenth of a way's whole check and half of it where the ways looked at lay over a km's border (29.12.2026)
function farbTide(H, x, z){ if (FARB.w) return FARB.w.tide(H, x, z); const T = FARB.td; if (T.H !== H || T.f !== tideH || T.M.size > 4000){ T.H = H; T.f = tideH; T.M.clear(); }
  const rx = Math.round(x / 1000), rz = Math.round(z / 1000), k = rx * 65536 + rz; let v = T.M.get(k); if (v === undefined) T.M.set(k, v = tideCD(H, {x:rx, y:rz})); return v; }
// Whether x, z lies in the pit the 3D view digs in front of Father's naust's or a rorbu's quay (view3d/03-berths-naust.js siteTerr:
// the bank in front of the face cut down to the berth's depth, «also where the 3D shore stood over the sea there»): the pocket the
// simulation dredges (07-harbours.js sitePockE: 12 m each way along the face, 14 m out and as far as the quay is built to her),
// from a metre off the face, where the view's bank under the deck begins. The foreshore is not there. (The bench, steg 142: the
// skiff had no bane to the naust at Tufjord and Vallersund, for the map had the foreshore across the berth the view digs out.)
function farbSitePit(x, z, all){ if (FARB.w) return FARB.w.site ? !!FARB.w.site(x, z) : false;   // (all: other places that are to lie in the same one, [x, z, x, z ...])
  const inn = (s, x, z) => -(x - s.o[0]) * s.u[1] + (z - s.o[1]) * s.u[0] >= 1 && sitePockE(s, x, z) === 0, one = s => { if (!s || !s.o || !s.u || Math.abs(x - s.o[0]) > 80 || Math.abs(z - s.o[1]) > 80 || !inn(s, x, z)) return false; if (all) for (let i = 0; i < all.length; i += 2) if (!inn(s, all[i], all[i + 1])) return false; return true; };
  try { if (typeof S !== 'undefined' && S && S.naust && one(S.naust)) return true; for (const Rb of siteCandidates(x, z)) if (one(Rb.site)) return true; } catch (e){} return false; }
// Whether the two places lie in one and the same harbour's pocket, or the same pit: each is a rectangle, so all between them lies in it too. e: how far to the side of the straight line between them the way can go (m)
function farbSameBox(x, z, u, v, e = 0){ if (FARB.w) return FARB.w.box ? !!FARB.w.box(x, z, u, v, e) : false; const A = e > 0 ? [x - e, z - e, x + e, z - e, x - e, z + e, x + e, z + e, u - e, v - e, u + e, v - e, u - e, v + e, u + e, v + e] : [x, z, u, v];
  if (farbSitePit(x, z, A)) return true; if (!harbourNear(x, z)) return false; const c = HCELL.get(Math.floor(x / 200) * 65536 + Math.floor(z / 200)), inn = (U, Q) => { for (let i = 0; i < A.length; i += 2) if (!pocketHit(U, Q, A[i], A[i + 1])) return false; return true; }; if (!c) return false;
  for (const U of c.U) if (inn([U], FARB_NONE)) return true; for (const f of c.Q) if (inn(FARB_NONE, [f])) return true; return false; }
// The depth at chart datum for navigation at x, z (m; under 0: dry at chart datum): the chart's, and the foreshore's ramp where that
// is shallower. NaN where it is not known
// (off: the caller knows the foreshore is not there, the coast being farther off than it reaches)
// FARB.fs: what was found of the foreshore there. Infinity: not asked for, there is none; -1 in a harbour's pocket, -2 in a pit, where it is not; else m to the coast, and by a breakwater 100 and how far from the coast its ground is as deep (farbShoreOk)
function farbDepth(x, z, off){ FARB.fs = Infinity; if (FARB.w && FARB.w.depth) return FARB.w.depth(x, z);
  let d = farbDepthRaw(x, z); if (d !== d) return NaN;
  // (the foreshore is a guess: where the chart's own depths hold, 01b-mapdata.js depthFine, there is none, steg 288, and at the edge of
  // a window it goes over into them with the rest of the depth, as the 3D view's ground does, terrRaw)
  const f = FARB.w ? null : depthFineM(x, z), fb = f ? f.b : 1, fa = f ? f.a : 0, fc = f ? f.c : 0;
  if (!off && fb > 0){ if (FARB.w ? FARB.w.pocket(x, z) : inHarbourPocket({x:x / 1000, y:z / 1000})) FARB.fs = -1; else { const g = farbShoreG(x, z); if (g !== g) return NaN; if (g != null){ if (farbSitePit(x, z)) FARB.fs = -2; else { const r = -g - farbZC(x, z); d = Math.min(d, fb < 1 ? sjoMix({a:fa, b:fb, c:fc}, r) : r); } } } }
  return d; }
// the water under her keel at x, z now (m; under 0 she is on the bottom): squat is hers at the speed she has, when the caller knows it
function farbKeel(x, z, boat, H, squat, off){ return farbDepth(x, z, off) + farbTide(H, x, z) - boat.T - (squat || 0); }

// ---- what is known ----
// Whether everything within R of x, z is in: the simulation's and the chart's packs with the coast's index (mapReadyAt), and every
// vec tile there decoded and sorted into its layer. Kept per cell of 1 km until a pack comes or a layer is built
function farbTilesIn(x0, z0, x1, z1, R, T){ const f = (v, d) => Math.floor((Math.floor(v / 1000) * 1000 + d) / T), out = []; for (let ty = f(z0, -R); ty <= f(z1, 1000 + R); ty++) for (let tx = f(x0, -R); tx <= f(x1, 1000 + R); tx++) out.push([tx, ty]); return out; }   // (the tiles of T m within R m of the km cells that the box touches)
function farbKnown(x, z, R){ if (FARB.w) return FARB.w.known ? !!FARB.w.known(x, z, R) : true;
  if (!MAPD.man) return false;
  const v = VEC.ver + '|' + COAST.built + '|' + FARB.nTil + '|' + UNITA.length; if (v !== FARB.knV){ FARB.knV = v; FARB.kn.clear(); }
  const key = Math.floor(x / 1000) * 1048576 + Math.floor(z / 1000), e = FARB.kn.get(key); if (e >= R) return true;
  const T = MAPD.man.tile * 1000, Rk = Math.max(R, 150); let ok = true; try { ok = mapReadyAt({x:x / 1000, y:z / 1000}, (Rk + 1500) / 1000); } catch (e2){ ok = false; }
  // (a cell's answer holds for the whole cell: the look is Rk m round it. It was 1.5 km round what was asked, which farbNeed had not always fetched: «the map is not loaded
  // there» for the first trip in Båtsfjord, 1.3 km from the next tile, and a way the second time)
  if (ok) for (const [tx, ty] of farbTilesIn(x, z, x, z, Rk, T)){ if (!vecHas(tx, ty)) continue; const t = VEC.tiles.get(tx + ':' + ty); if (!t || !farbTile(t)){ ok = false; break; } }
  if (ok) FARB.kn.set(key, Rk); return ok; }
// the rasters' blocks over a box (m), unpacked off this thread before they are read (01b-mapdata.js mapBlockWarm): the depth's, and
// the 25 m mask's where a tile has no fine coast
async function farbBlocks(x0, z0, x1, z1){ if (typeof mapBlockWarm !== 'function' || !MAPD.L) return; const W = [];
  for (const L of [MAPD.L.depth, MAPD.L.mask]){ if (!L) continue; const c = L.c * 1000;
    for (let by = Math.floor((z0 / c - 2) / L.n); by <= Math.floor((z1 / c + 2) / L.n); by++) for (let bx = Math.floor((x0 / c - 2) / L.n); bx <= Math.floor((x1 / c + 2) / L.n); bx++) W.push(mapBlockWarm(L, bx, by)); }
  try { await Promise.all(W); } catch (e){} }
// Everything within the box round the points (km) made known: the packs loaded, the coast's tiles decoded, and each tile's layer built
// in slices of FARB.slice ms between the frames. True when all is in (ms: how long to wait for the packs)
async function farbNeed(pts, padKm = 1.5, ms = 60000){ if (FARB.w || !MAPD.man || !pts.length) return true;
  const T = MAPD.man.tile, x0 = Math.min(...pts.map(p => p.x)) - padKm, x1 = Math.max(...pts.map(p => p.x)) + padKm, y0 = Math.min(...pts.map(p => p.y)) - padKm, y1 = Math.max(...pts.map(p => p.y)) + padKm, t0 = performance.now();
  const lat = []; for (let y = y0; y < y1 + 3; y += 3) for (let x = x0; x < x1 + 3; x += 3) lat.push({x:Math.min(x, x1), y:Math.min(y, y1)});
  if (FARB.F) FARB.F.at = 'vent:pakker'; try { for (const p of lat) await mapNeed(p, 3); } catch (e){ return false; }
  const tiles = []; for (const [tx, ty] of farbTilesIn(x0 * 1000, y0 * 1000, x1 * 1000, y1 * 1000, 150, T * 1000)) if (vecHas(tx, ty)){   // (what farbKnown asks for each km the box is in)
    tiles.push([tx, ty]); vecWant(tx * T, ty * T, (tx + 1) * T - 0.001, (ty + 1) * T - 0.001); }
  if (FARB.F) FARB.F.at = 'vent:vec'; while (!tiles.every(([tx, ty]) => vecTile(tx, ty))){ if (performance.now() - t0 > ms) return false; await new Promise(r => setTimeout(r, 50)); }
  const Y = FARB.lay, n = UNITA.length;
  if (!Y.stat || Y.statN !== n){ Y.stat = await farbRunA(farbStatG()); Y.statN = n; } if (!Y.unit || Y.unitN !== n){ Y.unit = await farbRunA(farbUnitG()); Y.unitN = n; }
  for (const [tx, ty] of tiles){ const t = VEC.tiles.get(tx + ':' + ty); if (!t) return false; const o = FARB.til.get(t); if (o && o.n === n) continue;
    // (one builds it, and who asks meanwhile waits for that one: the warm-up as the chart opens, and the trip plotted before it is done)
    let q = FARB.tq.get(t); if (!q || q.n !== n){ q = {n, p:farbRunA(farbTileG(t))}; FARB.tq.set(t, q); } let r = null; try { r = await q.p; } finally { if (r === null) FARB.tq.delete(t); } if (FARB.tq.get(t) !== q) continue; FARB.tq.delete(t);
    FARB.til.set(t, r); FARB.nTil++; farbOver(FARB.til.get(t).M, tx, ty, 'v' + tx + ':' + ty, () => { const tt = VEC.tiles.get(tx + ':' + ty), Y = tt && FARB.til.get(tt); return Y ? Y.M : null; }); }
  // the harbours' pockets there with their walls, and the rocks' shapes (where the box is under 250 km2: a longer way has them
  // shaped as it is asked, a cell at a time), so what asks afterwards finds them made
  if (FARB.F) FARB.F.at = 'vent:blokker'; await farbBlocks(x0 * 1000, y0 * 1000, x1 * 1000, y1 * 1000);
  try { await farbRunA(farbWarmG(x0 * 1000, y0 * 1000, x1 * 1000, y1 * 1000)); } catch (e){ return false; }
  return true; }
function* farbWarmG(x0, z0, x1, z1){ const seen = new Set(); let n = 0; if (FARB.F) FARB.F.at = 'lag:merker';
  { const T = MAPD.man.tile * 1000; for (let ty = Math.floor(z0 / T); ty <= Math.floor(z1 / T); ty++) for (let tx = Math.floor(x0 / T); tx <= Math.floor(x1 / T); tx++) yield* farbMarksG(tx + ':' + ty); }
  if (FARB.F) FARB.F.at = 'lag:lommer';
  for (let z = z0; z <= z1 + 100; z += 100) for (let x = x0; x <= x1 + 100; x += 100){ if (!(++n & 63)) yield; const L = farbPockets(x, z); if (L) for (const b of L) if (!seen.has(b)){ seen.add(b); yield* farbWallsG(b); } }
  if (FARB.F) FARB.F.at = 'lag:skjær';
  if ((x1 - x0) * (z1 - z0) <= 250e6) for (let j = Math.floor(z0 / FARB.C); j <= Math.floor(z1 / FARB.C); j++) for (let i = Math.floor(x0 / FARB.C); i <= Math.floor(x1 / FARB.C); i++){ yield* farbRocksG(i, j); if (!(++n & 15)) yield; } }

// ---- the questions ----
// the things whose cell lies within R of x, z, each once, into FARB.buf; how many
function farbGather(x, z, R){ const buf = FARB.buf, C = FARB.C, q = ++FARB.q, Y = farbGlob(); let n = 0;
  const i0 = Math.floor((x - R) / C), i1 = Math.floor((x + R) / C), j0 = Math.floor((z - R) / C), j1 = Math.floor((z + R) / C), Ms = [Y.stat, Y.unit, Y.site];
  if (!FARB.w && MAPD.man){ const T = MAPD.man.tile * 1000;
    for (let ty = Math.floor((z - R) / T); ty <= Math.floor((z + R) / T); ty++) for (let tx = Math.floor((x - R) / T); tx <= Math.floor((x + R) / T); tx++){ const k = tx + ':' + ty, t = VEC.tiles.get(k), Yt = t && farbTile(t); if (Yt){ Ms.push(Yt.M); if (Yt.dock.size) Ms.push(Yt.dock); } const mk = farbMarks(k); if (mk) Ms.push(mk); } }
  for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){ const k = i * 1048576 + j;
    for (const M of Ms){ const a = M.get(k); if (a) for (const o of a) if (o.q !== q){ o.q = q; buf[n++] = o; } }
    const ov = FARB.ovr.get(k); if (ov) for (const g of ov){ const M = g(), a = M && M.get(k); if (a) for (const o of a) if (o.q !== q){ o.q = q; buf[n++] = o; } }
    if (!FARB.w && MAPD.man){ const a = farbRocks(i, j); if (a) for (const o of a) if (o.q !== q){ o.q = q; buf[n++] = o; } } }
  if (FARB.test) for (const o of FARB.test) buf[n++] = o;
  return n; }
// the same in steps, into a list of its own (the field's job: a tile's reach has some thousands of things)
function* farbGatherG(x, z, R){ const out = [], C = FARB.C, q = ++FARB.q, Y = farbGlob(), Ms = [Y.stat, Y.unit, Y.site];
  if (!FARB.w && MAPD.man){ const T = MAPD.man.tile * 1000;
    for (let ty = Math.floor((z - R) / T); ty <= Math.floor((z + R) / T); ty++) for (let tx = Math.floor((x - R) / T); tx <= Math.floor((x + R) / T); tx++){ const k = tx + ':' + ty, t = VEC.tiles.get(k), Yt = t && farbTile(t); if (Yt){ Ms.push(Yt.M); if (Yt.dock.size) Ms.push(Yt.dock); } const mk = yield* farbMarksG(k); if (mk) Ms.push(mk); } }
  for (let j = Math.floor((z - R) / C); j <= Math.floor((z + R) / C); j++) for (let i = Math.floor((x - R) / C); i <= Math.floor((x + R) / C); i++){ const k = i * 1048576 + j; yield;
    for (const M of Ms){ const a = M.get(k); if (a) for (const o of a) if (o.q !== q){ o.q = q; out.push(o); } }
    const ov = FARB.ovr.get(k); if (ov) for (const g of ov){ const M = g(), a = M && M.get(k); if (a) for (const o of a) if (o.q !== q){ o.q = q; out.push(o); } }
    if (!FARB.w && MAPD.man){ const a = yield* farbRocksG(i, j); if (a) for (const o of a) if (o.q !== q){ o.q = q; out.push(o); } } }
  return out; }
// a sea mark that hangs on a bridge (a bridge's own lights and the signs of the passage under it: within 3.6 m of a deck's edge,
// 11b-obstacles.js markOnDeck) is no post in the water; and a turbine on land is not in the sea
function farbGone(o, n, buf = FARB.buf){ if (o.mk){ if (o.hung === undefined){ let h = false; if (MK_HUNG.has(o.mk[2])) for (let i = 0; i < n; i++){ const d = buf[i]; if (d.k === 's' && farbD(d, o.x, o.z) < 3.6){ h = true; break; } } if (FARB.w || farbKnown(o.x, o.z, 50)) o.hung = h; return h; } return o.hung; }
  if (o.turb){ if (o.sea === undefined){ const l = farbLand(o.x, o.z); if (l !== l) return false; o.sea = !l; } return !o.sea; }
  return false; }
// The vessels lying still near x, z for the map (11b-obstacles.js fixBoats: boxes of the hulls at a quay and at anchor, t 1, and the
// circles the boats on mooring buoys swing on, t 0). A boat on a buoy is in the list as her hull too, where she lies now, and that
// is what counts here: the observer sees her hull as the 3D view draws it, and the whole circle of a buoy laid in the mouth of a
// basin shut the place to every boat (Værøy verft, steg 142, 27.11.2026). That she swings when the wind turns is the watch's to see
// (F3), as a vessel that comes in after the plan was made. FARB.swing true: the circles too
// (true again from the fifth session the same day: a buoy now lies with a free lane round its circle, 05-vessels.js moorBuoyRoom,
// Jonas' choice 9, so the circle no longer shuts a passage, and it is the careful answer when the wind turns)
FARB.swing = true;
function farbBoats(x, z){ const L = fixBoats(x, z); return FARB.swing ? L : L.filter(o => o.t !== 0); }
// The nearest thing she cannot pass within cap of x, z: {d (metres to it, 0 on it), what, id, x, z, o}; null where there is none;
// FARB_UNK (d NaN) where the map is not in. The land, the coast line, the things, a bridge's deck lower than boat.air and
// FARB.airOver, and with opt.boats the vessels lying still (11b-obstacles.js fixBoats); a vessel's touch has x, z her middle and R how far
// she reaches from it
function farbNearest(x, z, cap, boat, opt){ FARB.n.near++;
  if (!farbKnown(x, z, cap)) return FARB_UNK;
  const land = farbLand(x, z); if (land !== land) return FARB_UNK; if (land) return {d:0, what:land === 2 ? 'kai' : 'land', id:Math.round(x / 50) + ',' + Math.round(z / 50), x, z, o:null};
  let d = cap, hit = null, what = '', id = '';
  const c = farbCoast(x, z, cap); if (c !== c) return FARB_UNK; if (c < d){ d = c; what = 'land'; id = Math.round(x / 50) + ',' + Math.round(z / 50); }
  const air = boat ? boat.air + FARB.airOver : Infinity, n = farbGather(x, z, cap), buf = FARB.buf;
  for (let i = 0; i < n; i++){ const o = buf[i]; if (o.k === 's' && !(farbUnder(o) < air)) continue; const b = o.bb || farbBB(o); if (x < b[0] - d || x > b[2] + d || z < b[1] - d || z > b[3] + d) continue;
    const e = o.molo && boat && boat.T > 0 ? Math.max(0, farbCoreDp(o, x, z) - farbMoloR(o, boat.T + FARB.eps + farbZC(x, z))) : farbD(o, x, z); if (e < d && !farbGone(o, n)){ d = e; hit = o; what = o.what; id = o.id; } }   // (a breakwater for her at the lowest water)
  if (opt && opt.boats && !FARB.w) try { for (const o of farbBoats(x, z)){ const e = o.t === 0 ? Math.max(0, Math.hypot(x - o.x, z - o.z) - o.r) : Math.hypot(Math.max(0, Math.abs((x - o.x) * o.ux + (z - o.z) * o.uz) - o.l), Math.max(0, Math.abs((x - o.x) * o.uz - (z - o.z) * o.ux) - o.w)); if (e < d){ d = e; hit = o; what = 'båt'; id = 'båt#' + Math.round(o.x) + ',' + Math.round(o.z); } } } catch (e){}
  return what || hit ? {d, what, id, x, z, o:hit} : null; }
// metres from x, z to the nearest thing she cannot pass, cap where there is none within it, NaN where the map is not in
function farbClear(x, z, boat, cap, opt){ const n = farbNearest(x, z, cap || FARB.cap, boat, opt); return n ? n.d : (cap || FARB.cap); }
// The fine coast's edges in the cells the box touches (m), five numbers an edge in FARB.cs (ax, az, bx, bz, a breakwater's): how
// many numbers; -1 where a tile's coast is not indexed. An edge comes once per cell it touches.
function farbCoastSegs(x0, z0, x1, z1){ const out = FARB.cs; let n = 0;
  if (FARB.w){ if (FARB.w.segs) for (const e of FARB.w.segs(x0, z0, x1, z1)){ out[n++] = e[0]; out[n++] = e[1]; out[n++] = e[2]; out[n++] = e[3]; out[n++] = e[4] || 0; } return n; }
  const T = MAPD.man.tile * 1000, CC = COAST.CC;
  for (let ty = Math.floor(z0 / T); ty <= Math.floor(z1 / T); ty++) for (let tx = Math.floor(x0 / T); tx <= Math.floor(x1 / T); tx++){
    const pk = MAPD.byTile.get('chart:' + tx + ':' + ty); if (!pk) continue; const I = pk.coast; if (!I) return -1; const N = I.N; if (!N) continue;
    const ox = tx * T, oz = ty * T, ed = I.ed, i0 = Math.max(0, Math.floor((x0 - ox - COAST.COX) / CC) + 1), i1 = Math.min(N - 1, Math.floor((x1 - ox - COAST.COX) / CC) + 1), j0 = Math.max(0, Math.floor((z0 - oz - COAST.COY) / CC) + 1), j1 = Math.min(N - 1, Math.floor((z1 - oz - COAST.COY) / CC) + 1);
    for (let j = j0; j <= j1; j++) for (let i = i0; i <= i1; i++){ const c = j * N + i; for (let q = I.cs[c]; q < I.cs[c + 1]; q++){ const e = I.ce[q], o = e * 4; out[n++] = ed[o] + ox; out[n++] = ed[o + 1] + oz; out[n++] = ed[o + 2] + ox; out[n++] = ed[o + 3] + oz; out[n++] = I.K[e]; } } }
  return n; }
// Her hull at a pose: null when it is free, else what it touches {what, id, x, z}: the land under a corner of her outline, the
// coast's line or a thing within opt.m of the outline (0: touching it), or less water under the outline than she draws ('grunn';
// opt.squat hers at the speed she has, opt.keel a margin under her keel); 'ukjent' where the map is not in
// (opt.skip(touch, X, Z): true for a touch that does not count, such as the quay she lies at: the planner's rule for her own berth)
// The first of a pocket's walls ([[ax, az, bx, bz] ...]) her outline P touches within the margin m, and where: the wall's point
// nearest her middle (X, Z), not its end. bb: her outline's box with the margin [x0, z0, x1, z1]. null when none. (The bench, steg
// 142: a wall's touch was reported at the wall's own first end, 35 and 59 m from her at senjahopen and Sandshamn verft, so the
// planner's rule for her own berth did not take it, and shutting the cells round it changed nothing.)
function farbWallTouch(P, X, Z, W, m, bb){ for (const w of W){ if (Math.max(w[0], w[2]) < bb[0] || Math.min(w[0], w[2]) > bb[2] || Math.max(w[1], w[3]) < bb[1] || Math.min(w[1], w[3]) > bb[3]) continue;
    const dW = farbSegPoly(P, w[0], w[1], w[2], w[3]); if (dW > m) continue; const dx = w[2] - w[0], dz = w[3] - w[1], L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((X - w[0]) * dx + (Z - w[1]) * dz) / L2)) : 0; return {x:w[0] + dx * u, z:w[1] + dz * u, d:dW}; }
  return null; }
// The watch also runs during catch-up. Check only traffic on an already swept curve, building
// the waterline lazily when a hull or mooring circle can actually reach the boat.
function farbBoatTouch(X, Z, psi, boat, m, out, P){
  const reach = Math.hypot(boat.L, boat.B) / 2 + m, s = Math.sin(psi), c = Math.cos(psi), hl = boat.L / 2 + m + 1e-6, hb = boat.B / 2 + m + 1e-6;
  for (const o of farbBoats(X, Z)){
    const limit = reach + (o.t === 0 ? o.r : o.l + o.w);
    if (Math.abs(o.x - X) > limit || Math.abs(o.z - Z) > limit) continue;
    if (o.t === 0 ? farbApartL(o.x, o.z, o.x, o.z, X, Z, s, c, hl + o.r, hb + o.r) : farbApart(o.Q || (o.Q = farbBoxPts(o)), 0, X, Z, s, c, hl, hb)) continue;
    if (!P) P = farbHull(X, Z, psi, boat);
    const d = o.t === 0 ? Math.max(0, farbPtPoly(P, o.x, o.z) - o.r) : farbRingD(P, o.Q || (o.Q = farbBoxPts(o)));
    if (d <= m){
      const h = out({what:'båt', id:'båt#' + Math.round(o.x) + ',' + Math.round(o.z), x:o.x, z:o.z, R:o.t === 0 ? o.r : Math.hypot(o.l, o.w), box:o.t === 0 ? null : [o.ux, o.uz, o.l, o.w], d});
      if (h) return h;
    }
  }
  return null;
}
// (a touch of the land, a quay or a thing carries d: how far from her outline it is, 0 where it is under her. The planner's rule
// for her own berth asks it, 17c-plan.js planSkip: by her quay she may be nearer than the margin, but not in it)
// Whether there is need m of water (at the chart's zero) at all four corners of the metre x, z lies in, the corners' depths kept in M: a search that lays her down a thousand times in the same basin asks the
// map once for each metre of it. false: ask at the point itself
function farbWet(M, x, z, off, need){ const i = Math.floor(x), j = Math.floor(z); for (let q = 0; q < 4; q++){ const u = i + (q & 1), v = j + (q >> 1), k = u * 4194304 + v; let d = M.get(k); if (d === undefined) M.set(k, d = farbDepth(u, v, off)); if (!(d >= need)) return false; } return true; }
function farbPose(X, Z, psi, boat, H, opt){ FARB.n.pose++; const m = opt && opt.m || 0, sk = opt && opt.skip, out = h => (sk && sk(h, X, Z) ? null : h);
  if (opt && opt.trafficOnly) return FARB.w ? null : farbBoatTouch(X, Z, psi, boat, m, out);
  const P = farbHull(X, Z, psi, boat), R = Math.hypot(boat.L, boat.B) / 2 + m + 4, s = Math.sin(psi), c = Math.cos(psi), hl = boat.L / 2 + m + 1e-6, hb = boat.B / 2 + m + 1e-6;
  if (!farbKnown(X, Z, R)) return {what:'ukjent', id:'', x:X, z:Z};
  let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const [x, z] of P){ const l = farbLand(x, z); if (l !== l) return {what:'ukjent', id:'', x, z}; if (l) { const h_ = out({what:l === 2 ? 'kai' : 'land', id:Math.round(x / 50) + ',' + Math.round(z / 50), x, z, d:0}); if (h_) return h_; } if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
  x0 -= m; z0 -= m; x1 += m; z1 += m;
  // the coast's line between her corners and within the margin (a crossing in a harbour unit's basin does not count: the basin is water)
  const cs = FARB.cs, nc = farbCoastSegs(x0, z0, x1, z1); if (nc < 0) return {what:'ukjent', id:'', x:X, z:Z}; let pkN;   // (pkN: whether a harbour's pocket is by her, asked once and only where a line is near)
  for (let k = 0; k < nc; k += 5){ const ax = cs[k], az = cs[k + 1], bx = cs[k + 2], bz = cs[k + 3]; if (Math.max(ax, bx) < x0 || Math.min(ax, bx) > x1 || Math.max(az, bz) < z0 || Math.min(az, bz) > z1 || farbApartL(ax, az, bx, bz, X, Z, s, c, hl, hb)) continue;
    const dC = farbSegPoly(P, ax, az, bx, bz); if (dC > m) continue;
    // where: each place it crosses her outline, or (within the margin, or wholly under her) its point nearest her middle
    let hx = 0, hz = 0, hit = false, crossed = false;
    for (let i = 0, j = P.length - 1; i < P.length && !hit; j = i++){ const px = P[j][0], pz = P[j][1], qx = P[i][0], qz = P[i][1], d1 = farbTurn(px, pz, qx, qz, ax, az), d2 = farbTurn(px, pz, qx, qz, bx, bz), d3 = farbTurn(ax, az, bx, bz, px, pz), d4 = farbTurn(ax, az, bx, bz, qx, qz);
      if (!(((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0)))) continue; crossed = true; const t = d3 / (d3 - d4); hx = px + (qx - px) * t; hz = pz + (qz - pz) * t; hit = !!FARB.w || !inHarbourPocket({x:hx / 1000, y:hz / 1000}); }
    let dL = crossed ? 0 : dC;
    if (!crossed){ const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((X - ax) * dx + (Z - az) * dz) / L2)) : 0; hx = ax + dx * u; hz = az + dz * u; hit = !!FARB.w || !inHarbourPocket({x:hx / 1000, y:hz / 1000});
      // (a line that runs from the land into a basin is land only outside it: how far off it is, by the part outside the pocket,
      // every half metre of it. The whole line's distance made the old coast under her stern in a unit's basin, water where it
      // crossed her, «land 4 cm off» once she was warped 0.3 m from the quay: mF201 with the 21 m boat, --alle 28.11.2026.
      // Wherever a pocket is by her: there both ends of the line were land, and 3 m of it by her stern in the basin)
      if (hit && !FARB.w && (pkN === undefined ? (pkN = (() => { try { const q = farbPockets(X, Z); return !!(q && q.length); } catch (e){ return false; } })()) : pkN)){ const n = Math.max(1, Math.ceil(Math.sqrt(L2) / 0.5)); dL = Infinity;
        for (let i = 0; i <= n; i++){ const x = ax + dx * i / n, z = az + dz * i / n; if (inHarbourPocket({x:x / 1000, y:z / 1000})) continue; const d = farbPtPoly(P, x, z); if (d < dL){ dL = d; hx = x; hz = z; } }
        if (dL > m) hit = false; } }
    if (hit) { const h_ = out({what:'land', id:Math.round(hx / 50) + ',' + Math.round(hz / 50), x:hx, z:hz, d:dL}); if (h_) return h_; } }
  // (and a pocket's wall: the land outside a basin's side, where it runs in between her corners)
  if (!FARB.w){ const PK = farbPockets(X, Z); if (PK) try { for (const b of PK){ const w = farbWallTouch(P, X, Z, farbWalls(b), m, [x0, z0, x1, z1]); if (w){ const h_ = out({what:'land', id:Math.round(w.x / 50) + ',' + Math.round(w.z / 50), x:w.x, z:w.z, d:w.d}); if (h_) return h_; } } } catch (e){ return {what:'ukjent', id:'', x:X, z:Z}; } }
  // (a test's world without the coast's edges: the distance at her corners)
  if (FARB.w && !FARB.w.segs) for (const [x, z] of P){ const c = farbCoast(x, z, m + 1); if (c !== c) return {what:'ukjent', id:'', x, z}; if (m > 0 && c <= m) { const h_ = out({what:'land', id:Math.round(x / 50) + ',' + Math.round(z / 50), x, z, d:Math.max(0, c)}); if (h_) return h_; } }
  // the things
  const air = boat.air + FARB.airOver, n = farbGather(X, Z, R), buf = FARB.buf;
  for (let i = 0; i < n; i++){ const o = buf[i]; if (o.k === 's' && !(farbUnder(o) < air)) continue; const b = o.bb || farbBB(o); if (b[0] > x1 || b[2] < x0 || b[1] > z1 || b[3] < z0 || farbApartO(o, X, Z, s, c, hl, hb)) continue;
    const dT = o.molo ? farbCoreD(P, o) - farbMoloR(o, boat.T + (opt && opt.squat || 0) + (opt && opt.keel || 0) + FARB.eps - farbTide(H, X, Z) + farbZC(X, Z)) : farbPolyD(P, o);
    if (dT <= m && !farbGone(o, n)) { const h_ = out({what:o.what, id:o.id, x:o.x != null ? o.x : (b[0] + b[2]) / 2, z:o.z != null ? o.z : (b[1] + b[3]) / 2, d:Math.max(0, dT)}); if (h_) return h_; } }
  if (opt && opt.boats && !FARB.w) try { const hit = farbBoatTouch(X, Z, psi, boat, m, out, P); if (hit) return hit; } catch (e){}
  // the water under her: with the foreshore where the coast is near enough for it to reach in under her, and then her outline closely
  const sq = opt && opt.squat || 0, kl = opt && opt.keel || 0, reach = Math.hypot(boat.L, boat.B) / 2 + FARB.shore.reach + 2, cd = farbCoast(X, Z, reach, true);
  if (cd !== cd) return {what:'ukjent', id:'', x:X, z:Z}; const off = cd >= reach;
  // (the tide at her middle: it is the same along a hull, and the tide's place is looked up by the km. The game's own answer within
  // a km is that of the point it was last asked there, so two askers can be some mm apart: FARB.eps, 3 cm of water, covers that.
  // The check against the bench's observer found it: 2 poses of 27 360, each 2 cm past the edge of the foreshore)
  const lvl = farbTide(H, X, Z) - boat.T - sq;
  for (const [f, g] of farbKeelPts(boat, !off)){ const x = X + f * s + g * c, z = Z - f * c + g * s; if (opt && opt.wet && farbWet(opt.wet, x, z, off, kl + FARB.eps - lvl)) continue; const k = farbDepth(x, z, off) + lvl; if (k !== k) return {what:'ukjent', id:'', x, z}; if (k < kl + FARB.eps) { const h_ = out({what:'grunn', id:Math.round(x / 50) + ',' + Math.round(z / 50), x, z, keel:k}); if (h_) return h_; } }
  return null; }
// ---- the strip her hull goes over, looked at once ----
// Along a quay or down a sound her hull was laid down every 0.3 m, and the same water, coast and things asked about each time: most of the wait for a short trip once its way was found (steg 142,
// 29.12.2026). Where nothing touches the whole strip between two poses, with the margin, nothing touches her on any of them: one question for up to twenty metres. true only then. Whatever the
// strip comes near, a quay's own pocket, a part of the map that is not in, is false, and farbSweep goes on as before there, pose by pose, with the caller's rule for what does not count.
// The strip is the smallest convex outline round her at both ends; turning no more than FARB.strip.turn between them, she is nowhere more than an
// eighth of her length from corner to corner times half its square outside it. The margin is the one farbSweep lays her down with, half a step more than asked for, so the two say the same
function farbStrip(a, b, boat, H, opt){ const W = FARB.w; if (W && !W.segs) return false; const T = b.psi - a.psi; if (!(Math.abs(T) <= FARB.strip.turn)) return false;
  const m = (opt && opt.m || 0) + FARB.step / 2 + Math.hypot(boat.L, boat.B) * T * T / 16, P = farbAround(farbHull(a.X, a.Z, a.psi, boat).concat(farbHull(b.X, b.Z, b.psi, boat))), X = (a.X + b.X) / 2, Z = (a.Z + b.Z) / 2; let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
  for (const [x, z] of P){ if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; } x0 -= m; z0 -= m; x1 += m; z1 += m; const half = Math.hypot(x1 - x0, z1 - z0) / 2, R = half + 4; if (!farbKnown(X, Z, R)) return false;
  if (!W){ const K = MAPD.man.tile * 1000; for (let ty = Math.floor(z0 / K); ty <= Math.floor(z1 / K); ty++) for (let tx = Math.floor(x0 / K); tx <= Math.floor(x1 / K); tx++) if (!MAPD.byTile.get('chart:' + tx + ':' + ty)) return false; }   // (no fine coast there: the land is known by its squares alone)
  for (const [x, z] of P) if (farbLand(x, z) !== 0) return false;
  const cs = FARB.cs, nc = farbCoastSegs(x0, z0, x1, z1); if (nc < 0) return false;
  for (let k = 0; k < nc; k += 5) if (!(Math.max(cs[k], cs[k + 2]) < x0 || Math.min(cs[k], cs[k + 2]) > x1 || Math.max(cs[k + 1], cs[k + 3]) < z0 || Math.min(cs[k + 1], cs[k + 3]) > z1) && farbSegPoly(P, cs[k], cs[k + 1], cs[k + 2], cs[k + 3]) <= m) return false;
  if (!W) try { for (const q of [a, b]){ const PK = farbPockets(q.X, q.Z); if (PK) for (const p of PK) if (farbWallTouch(P, X, Z, farbWalls(p), m, [x0, z0, x1, z1])) return false; } } catch (e){ return false; }
  const air = boat.air + FARB.airOver, sq = opt && opt.squat || 0, kl = opt && opt.keel || 0, tide = Math.min(farbTide(H, a.X, a.Z), farbTide(H, b.X, b.Z)), n = farbGather(X, Z, R), buf = FARB.buf;
  for (let i = 0; i < n; i++){ const o = buf[i]; if (o.k === 's' && !(farbUnder(o) < air)) continue; const q = o.bb || farbBB(o); if (q[0] > x1 || q[2] < x0 || q[1] > z1 || q[3] < z0) continue;
    if ((o.molo ? farbCoreD(P, o) - farbMoloR(o, boat.T + sq + kl + FARB.eps - tide + farbZC(X, Z)) : farbPolyD(P, o)) <= m && !farbGone(o, n)) return false; }
  if (opt && opt.boats && !W) try { if (farbBoatTouch(X, Z, a.psi, {L:2 * half, B:2 * half}, m, h => h, P)) return false; } catch (e){ return false; }
  return farbStripWater(a, b, boat, tide - boat.T - sq, kl + FARB.eps, farbCoast(X, Z, half + FARB.shore.reach + 2, true) >= half + FARB.shore.reach + 2); }
// and whether there is water enough on all of it: asked every FARB.strip.d m along the ways the places of her outline and her keel go over the ground (arcs, where she turns: farbSweep's own poses lay them down on those same ways), and half as far again and again wherever a bottom as steep as it is
// there (farbSteep) would reach up to her between two of the places. Still in doubt FARB.strip.fine m apart, it is not said to be free. (Till 30.12.2026 every 25 cm by a place with under 1.5 m to spare: a
// ridge 16 cm wide across her way lay between; the independent control.) lvl: what is added to the chart's depth, lim: what is to be left. off: farbDepth's.
// seek: not whether, but where: seek(u, f, g, x, z) is told of a place f, g of hers too shallow at x, z, u (0-1) of the way along, and says whether that counts; the first that does is its answer, or null. It asks
// four times as close (as close, where the foreshore is the doubt), or till what is left of the doubt is under FARB.eps. Between two poses 0.3 m apart a top is seen or not by where the poses happen to fall, and with the strips between them they fall
// elsewhere than without (the independent control, 30.12.2026)
function farbStripWater(a, b, boat, lvl, lim, off, seek){ const D = FARB.strip, dx = b.X - a.X, dz = b.Z - a.Z, T = b.psi - a.psi, tr = Math.hypot(dx, dz), sa = Math.sin(a.psi), ca = Math.cos(a.psi);
  // (one place f, g of hers from u0 to u1 of the way: at(u) where it is then, and h how far it can have gone between two of them, so what lies between is under her on no other way than that)
  let f = 0, g = 0, X = 0, Z = 0, low = null; const at = T ? u => { const s = Math.sin(a.psi + T * u), c = Math.cos(a.psi + T * u); X = a.X + dx * u + f * s + g * c; Z = a.Z + dz * u - f * c + g * s; } : u => { X = a.X + dx * u + f * sa + g * ca; Z = a.Z + dz * u - f * ca + g * sa; }, ask = () => farbDepth(X, Z, off) + lvl - lim, base = lvl - lim - FARB.shore.top - (off ? 0 : Math.max(farbZC(a.X, a.Z), farbZC(b.X, b.Z)));
  const on = (k, u) => k >= 0 || !!seek && !(seek(u, f, g, X, Z) && (low = u, true));   // (enough here, or a place too shallow that does not count)
  // (e: how far the way, an arc where she turns, goes to the side of the straight line between the two at the most. s, t: FARB.fs at the two. The bound holds for a bottom that goes evenly; where the foreshore can begin or end between them, farbShoreOk says whether that matters)
  const clear = (u, x, z, k, s, v, p, q, m, t, h, G, e) => { if (k < 0 && m < 0) return true; const J = !(s === Infinity && t === Infinity) && k >= 0 && m >= 0 && !farbShoreOk(x, z, s, p, q, t, h, base, e); if (!J && k >= 0 && m >= 0 && G >= 0 && k + m >= G * h) return true; if (seek ? h <= D.fine / 4 || !J && G >= 0 && G * h <= 2 * FARB.eps : h <= D.fine || G < 0 || G === Infinity) return !!seek;
    const w = (u + v) / 2; at(w); const y = X, o = Z, n = ask(), r = FARB.fs; return on(n, w) && clear(u, x, z, k, s, w, y, o, n, r, h / 2, G, e) && clear(w, y, o, n, r, v, p, q, m, t, h / 2, G, e); };
  // (seeking: a dry square's corner on her way, however little of it: halved as long as the way between the two can go over one, to a tenth of a millimetre)
  const nick = (u, x, z, v, p, q, h, e) => { if (h < 1e-4 || farbSteep(x, z, p, q, e) !== Infinity) return true; const w = (u + v) / 2; at(w); const y = X, o = Z, k = ask(); return on(k, w) && nick(u, x, z, w, y, o, h / 2, e / 4) && nick(w, y, o, v, p, q, h / 2, e / 4); };
  const line = (u0, u1) => { const r = Math.hypot(f, g), L = (tr + r * Math.abs(T)) * (u1 - u0), n = Math.max(1, Math.ceil(L / D.d)), w = T * (u1 - u0) / n, e = r * w * w / 8; at(u0); let x = X, z = Z, k = ask(), s = FARB.fs, u = u0; if (!on(k, u0)) return false;
    for (let i = 1; i <= n; i++){ const v = u0 + (u1 - u0) * i / n; at(v); const p = X, q = Z, m = ask(), t = FARB.fs; if (!on(m, v)) return false; let G = farbSteep(x, z, p, q, e); if (seek && G === Infinity){ if (!nick(u, x, z, v, p, q, L / n, e)) return false; G = -D.steep; } if (!clear(u, x, z, k, s, v, p, q, m, t, L / n, G, e)) return false; u = v; x = p; z = q; k = m; s = t; } return true; };
  // (straight ahead or astern her whole length draws the same few lines, one for each distance to the side she is asked at in one position, farbKeelSide: from its aftermost place at the after end to its
  // foremost at the other; else each place of her outline and keel its own. Straight: the places go no more than a thousandth of a millimetre beside one another's way in her whole length. A thousandth of the
  // way to the side was taken for straight till 31.12.2026, and by the bow of a boat of 75 m the line lay 7 cm off: the independent control)
  if (seek){ let to = 1; for (const [e, o] of farbKeelPts(boat, !off)){ f = e; g = o; if (!line(0, to)){ to = low; if (!(to > 0)) break; } } return low; }
  if (tr > 0 && (Math.abs(dx * ca + dz * sa) + Math.abs(T) * (tr + boat.L)) * boat.L <= 1e-6 * tr){ const on = dx * sa - dz * ca > 0 ? 1 : -1; for (const [e, f0, f1] of farbKeelSide(boat)){ g = e; f = on > 0 ? f0 : f1; if (!line(0, 1 + (f1 - f0) / tr)) return false; } return true; }
  for (const [e, o] of farbKeelPts(boat, true)){ f = e; g = o; if (!line(0, 1)) return false; } return true; }
// Whether the foreshore leaves her water enough all the way between two places h m apart. The depth goes in steps there: it ends in one 13.5 m from the coast, it is not in a pocket nor in a pit, and by a
// breakwater it is steeper; so two places with deep water can have a wedge of it between them, where she goes out of the pit in front of a boathouse (31.12.2026). Never shallower than the coast's own
// where she is nearest the coast, though, and she is nowhere nearer than half of what is left of the two distances. s, t: FARB.fs at the two; base: the water to spare on the coast's line, under 0. In one
// and the same pocket or pit there is none. A breakwater's ground c m out is the coast's own twice as far out, and it ends in a step as far down, 6.75 m out: FARB.fs has that distance there (the coast's
// own, where that is less), and it goes at most twice as fast as she does. (Before, it was taken for even ground there, and a way 12 cm in over the end of one between two places was free: found by the
// long search along every edge, 31.12.2026)
function farbShoreOk(x, z, s, p, q, t, h, base, e){ if (s < 0 || t < 0){ if (farbSameBox(x, z, p, q, e)) return true; if (s < 0 && t < 0) s = farbCoast(x, z, FARB.shore.reach + 2, true); }
  const no = v => v < 0 || v === Infinity, c = s % 100, d = t % 100, w = s >= 100 && s < Infinity || t >= 100 && t < Infinity ? h * FARB.shore.gMole / FARB.shore.g : h, low = no(s) ? d - w : no(t) ? c - w : (c + d - w) / 2; return low >= FARB.shore.reach || base + low * FARB.shore.g >= 0; }
// How steep the bottom can be (m down for each m along) between two places a metre or less apart: read off the chart's own points, the cells of 5 m its measured depths come in (01b-mapdata.js sjoRead), kept
// cell by cell. Between four points the depth goes evenly from one to the next, so it is nowhere steeper than from corner to corner; half as much again for where a window goes over into the coarser depths
// (cells of 50 m), and never under 1, the steepest the foreshore is drawn being 1 in 1.5. By a cell the chart has as land or dry, and where nothing says what the bottom is made of (a test's), FARB.strip.steep:
// near four times the steepest cell with under 9 m of water in all 370 windows (11; of 8 million, 99.96 % are under 2). Where it can go in a step (farbCellCut) the same, under 0: then the two say
// nothing of what is between them, and the strip is not free. Infinity: the way between them can go over a dry square neither of them is in. e: how far to the side of the straight line between them it can go
function farbSteep(x, z, u, v, e = 0){ const D = FARB.strip; if (FARB.w) return FARB.w.steep ? FARB.w.steep(x, z, u, v, e) : D.steep; if (!PCELL) inHarbour({x:x / 1000, y:z / 1000}); const C = D.cells, V = SJO.ver + '|' + VEC.ver + '|' + UNITA.length + '|' + FARB.nTil + '|' + (RORBU.ver || 0) + '|' + (S && S.naust && S.naust.o ? S.naust.o[0] : ''); let old = C.v !== V || C.pc !== PCELL || C.g.size > 2e5; for (const R of C.wait) if (R.site !== undefined) old = true; if (old){ C.v = V; C.pc = PCELL; C.g.clear(); C.at.clear(); C.wait.clear(); }
  const node = (i, j) => { const k = i * 4194304 + j; let o = C.at.get(k); if (!o) C.at.set(k, o = farbNode(i * 5 + 2.5, j * 5 + 2.5)); return o; }, bed = (i, j) => { const o = node(i, j); return [o[2], false]; };
  return farbSteepOn(node, x, z, u, v, (i, j) => { const k = i * 4194304 + j; let g = C.g.get(k); if (g === undefined) { const w = farbCoarse(node, i, j); C.g.set(k, g = w > D.steep || farbCellCut(node, i, j) ? -D.steep : Math.min(D.steep, w + Math.max(farbCellSteep(node, i, j), farbCellSteep(bed, i, j)))); } return g; }, e); }
// what the bottom is made of at one of the chart's points: [the depth (never over 0 where the chart has land, whatever is dug there and however little of it is the chart's: a square with a step round it), false, the depth before anything is dug, how much of it is not the chart's
// own (depthFine's b), 0 land on the chart, 1 water, 2 not charted]
function farbNode(x, z){ let d = NaN, r = NaN, b = 1, c = 2; try { const p = {x:x / 1000, y:z / 1000}, o = depthBed(p), f = depthFineM(x, z); r = o; if (f){ b = f.b; c = f.k ? 1 : 0; if (o > 0) r = sjoMix(f, o); } d = c === 0 ? Math.min(r, 0) : farbDepthRaw(x, z); } catch (e){} return [d, false, r, b, c]; }
// the most of g(i, j), a cell's own, over the cells the way between the two can be in, on points node(i, j): [the depth there, whether it is in a harbour]. A square the chart has as land is land out to its
// edges, with deep water right by it: by the shop in Tromsø up to 6 m of water 30 cm outside the corner of one, and there the sweep pose by pose had not seen it either (30.12.2026); and in a turn a place of hers
// goes in over the edge of one and out again with both ends outside (31.12.2026, the independent control: 0.04 mm in)
function farbSteepOn(node, x, z, u, v, g, e = 0){ const r = e + 1e-7, x0 = Math.min(x, u) - r, x1 = Math.max(x, u) + r, z0 = Math.min(z, v) - r, z1 = Math.max(z, v) + r; let s = 1, cut = false;
  for (let j = Math.floor(z0 / 5); j <= Math.floor(z1 / 5); j++) for (let i = Math.floor(x0 / 5); i <= Math.floor(x1 / 5); i++) if (node(i, j)[0] <= 0){ if (Math.floor(x / 5) === i && Math.floor(z / 5) === j || Math.floor(u / 5) === i && Math.floor(v / 5) === j) cut = true; else if (farbClip(x, z, u, v, 5 * i - r, 5 * j - r, 5 * i + 5 + r, 5 * j + 5 + r)) return Infinity; }
  for (let j = Math.floor(z0 / 5 - 0.5); j <= Math.floor(z1 / 5 - 0.5); j++) for (let i = Math.floor(x0 / 5 - 0.5); i <= Math.floor(x1 / 5 - 0.5); i++){ const q = g(i, j); if (q < 0) cut = true; s = Math.max(s, Math.abs(q)); }
  return cut ? -Math.max(s, FARB.strip.steep) : s; }
// whether the straight line between the two goes through the box
function farbClip(x, z, u, v, x0, z0, x1, z1){ let a = 0, b = 1; for (const [p, d, lo, hi] of [[x, u - x, x0, x1], [z, v - z, z0, z1]]){ if (Math.abs(d) < 1e-12){ if (p < lo || p > hi) return false; continue; } const s = (lo - p) / d, t = (hi - p) / d; a = Math.max(a, Math.min(s, t)); b = Math.min(b, Math.max(s, t)); } return a <= b; }
// one cell's
function farbCellSteep(node, i, j){ const [a, p] = node(i, j), [b, q] = node(i + 1, j), [c, r] = node(i, j + 1), [d, t] = node(i + 1, j + 1); if (!(a > 0 && b > 0 && c > 0 && d > 0) || p !== q || p !== r || p !== t) return FARB.strip.steep;
  return Math.min(FARB.strip.steep, Math.max(1, 0.3 * Math.hypot(Math.max(Math.abs(b - a), Math.abs(d - c)), Math.max(Math.abs(c - a), Math.abs(d - b))))); }
// How much steeper it can be there for the coarser depths (cells of 50 m, 03-simulation.js depthWater), as much of them as there is in the cell: 0 where the four nearest of them all are water, and it goes evenly.
// Only those of the four that are water count, though. So round one that is land the depth goes from the one neighbour's to the other's however near it one is, m between them a m apart as 1 to the distance (the
// most it can be, by the four's own sums: the difference over the distance to the land one, or 1.42 of it a cell), and a ridge can go straight out from it that no corner of the cell sees; and between two that
// are land it goes in a step. Infinity: a step, or one that is land, in the cell; the same where the depth out at sea is taken from something else (depthF). Found by ways laid by every cabin on the coast
// (31.12.2026: 1 of 193 strips said free there had 42 cm too little)
function farbCoarse(node, i, j){ const f = Math.max(node(i, j)[3], node(i + 1, j)[3], node(i, j + 1)[3], node(i + 1, j + 1)[3]); if (!(f > 0)) return 0; const L = MAPD.L.depth, c = L && L.c * 1000, x0 = i * 5 + 2.5, z0 = j * 5 + 2.5, x1 = x0 + 5, z1 = z0 + 5; let s = 0;
  try { const from = (x, z) => { const p = {x:x / 1000, y:z / 1000}; return DEPTH && mapSimAt(p) && depthHas(p) ? 2 : deepAt(p) > 5 ? 1 : 0; }, t = from(x0, z0); if (from(x1, z0) !== t || from(x0, z1) !== t || from(x1, z1) !== t) return Infinity; if (t < 2) return 0;
    const cell = v => Math.floor(v / c - 0.5), a0 = cell(x0), a1 = cell(x1), b0 = cell(z0), b1 = cell(z1), wet = (a, b) => Math.max(0, depthCell(L, a, b)) * L.k, off = (a, b) => Math.hypot(Math.max(0, x0 - (a + 0.5) * c, (a + 0.5) * c - x1), Math.max(0, z0 - (b + 0.5) * c, (b + 0.5) * c - z1));
    if (a1 > a0) for (let b = b0; b <= b1; b++) if (!wet(a1, b) && !wet(a1, b + 1)) return Infinity; if (b1 > b0) for (let a = a0; a <= a1; a++) if (!wet(a, b1) && !wet(a + 1, b1)) return Infinity;
    for (let b = b0; b <= b1; b++) for (let a = a0; a <= a1; a++){ let lo = Infinity, hi = 0, r = Infinity; for (const [u, v] of [[a, b], [a + 1, b], [a, b + 1], [a + 1, b + 1]]){ const d = wet(u, v); if (d){ lo = Math.min(lo, d); hi = Math.max(hi, d); } else r = Math.min(r, off(u, v)); } if (r < Infinity && hi > lo){ if (!(r > 0)) return Infinity; s = Math.max(s, (hi - lo) * Math.max(1 / r, Math.SQRT2 / c)); } }
  } catch (e){ return Infinity; } return s * f; }
// and whether the depth can go in a step inside it, but for the chart's dry squares: where a harbour's dredged water ends (inHarbour: circles), by the front of a unit's basin, along the shore in it and where the
// chart's own depths take over in it (unitDredge), the same by a rorbu's or the naust's pit (siteDredge), between what is not charted and land on the chart, and where a
// window goes over into the coarser depths by the shore: the foreshore is mixed with the chart's own there, and can be shallower than farbShoreOk takes it for. A step in a gap narrower than her own places are
// asked apart was passed over (found by a search along every such edge, 31.12.2026: 48 of 8 000 strips said free there). The strip is never free over such a cell; farbSweep goes on pose by pose, and looks for the first shallow place 5 mm at a time
function farbCellCut(node, i, j){ const Q = [node(i, j), node(i + 1, j), node(i, j + 1), node(i + 1, j + 1)]; let lo = Infinity, b0 = 1, b1 = 0, land = false, none = false; for (const [d, , r, b, c] of Q){ if (d !== d || r !== r) return true; lo = Math.min(lo, r); b0 = Math.min(b0, b); b1 = Math.max(b1, b); if (c === 0) land = true; if (c === 2) none = true; }
  if (land && none) return true; if (!(b1 > 0)) return false; const x = i * 5 + 5, z = j * 5 + 5, over = b0 < 0.5 && b1 >= 0.5; if (b0 < 1 && !(farbCoast(x, z, FARB.shore.reach + 3.6, true) >= FARB.shore.reach + 3.6)) return true;
  if (lo < HARB_DRAFT){ let part = false, full = false; for (const pt of PCELL.get(Math.floor(x / 1000) * 65536 + Math.floor(z / 1000)) || FARB_NONE) for (const [c, r] of [[pt.p, 600], [pt.app, 350]]){ if (!c) continue; const a = Math.abs(c.x * 1000 - x), b = Math.abs(c.y * 1000 - z); if (Math.hypot(a + 2.5, b + 2.5) < r) full = true; else if (Math.hypot(Math.max(0, a - 2.5), Math.max(0, b - 2.5)) <= r + 0.01) part = true; } if (part && !full) return true; }
  if (b1 >= 0.5) try { for (const U of unitsAt(x, z)){ const [lx, lz] = unitL(U, x, z), g = ugeo(U); if (lz > -4 && Math.hypot(Math.max(0, Math.abs(lx) - g.basinX), Math.max(0, lz - g.basinZ)) < 2 * g.dredge + 4 && (lz < 4 || over || !(farbCoast(x, z, 5, true) > 4))) return true; }
    const want = SITE_DRAFT + 0.5; if (lo < want){ const one = s => { if (!s || !s.o || !s.u) return false; const dx = x - s.o[0], dz = z - s.o[1], n = -dx * s.u[1] + dz * s.u[0], far = want / SITE_POCK.slope + 4; if (Math.abs(n) < 4) return Math.abs(dx * s.u[0] + dz * s.u[1]) < SITE_POCK.a + far; return over && n > 0 && sitePockE(s, x, z) < far; }; if (S && one(S.naust)) return true; for (const Rb of siteCandidates(x, z)){ if (Rb.site === undefined) FARB.strip.cells.wait.add(Rb); if (one(Rb.site)) return true; } } } catch (e){ return true; }   // (wait: the ones not put yet: asked anew once they are)
  return false; }
// The lines her keel draws straight ahead, [to the side, from, to] (m along her, from her middle): her whole length at least every 2 m across, and each place of farbKeelPts that is not on one of them, from
// the aftermost to the foremost that far to the side. There were only the first till 30.12.2026, and a ridge under 0.42 of her beam lay between two of them (the independent control)
function farbKeelSide(boat){ const Y = farbKeelPts(boat, true); if (!Y.side){ const n = Math.max(2, Math.ceil(boat.B / 2)), O = Array.from({length:n + 1}, (_, j) => [-boat.B / 2 + boat.B * j / n, -boat.L / 2, boat.L / 2]), G = new Map();
  for (const [f, g] of Y){ if (O.some(o => Math.abs(o[0] - g) < 1e-6)) continue; const k = Math.round(g * 1e6), o = G.get(k); if (!o) G.set(k, [g, f, f]); else { o[1] = Math.min(o[1], f); o[2] = Math.max(o[2], f); } }
  Y.side = O.concat([...G.values()]); } return Y.side; }
// the convex outline round some points
function farbAround(Q){ Q.sort((p, q) => p[0] - q[0] || p[1] - q[1]); const H = []; for (const s of [1, -1]){ const k0 = H.length; for (let i = s > 0 ? 0 : Q.length - 1; i >= 0 && i < Q.length; i += s){ while (H.length >= k0 + 2 && farbTurn(H[H.length - 2][0], H[H.length - 2][1], H[H.length - 1][0], H[H.length - 1][1], Q[i][0], Q[i][1]) <= 0) H.pop(); H.push(Q[i]); } H.pop(); } return H; }
// Her hull swept from one pose to another ({X, Z, psi}): the first thing it touches, or null; 'ukjent' where the map is not in. A pose
// every FARB.step m of the farthest any point of her moves, each with half a step's margin so nothing slips between two of them.
// Where nothing is within her reach she goes on over the open water at once, with the water under her asked at each stop. Two
// things the independent control found (23.11.2026) are in the rule for that:
//  - the foreshore is drawn from the coast's line as it is, also the line inside a harbour's pocket, so «nothing within reach»
//    takes the raw line too (1 336 sweeps along the outside of the basins at 20 harbour units went over the foreshore);
//  - a jump is never longer than her waterline reaches along her way where she stands (her length ahead, her beam sideways, the
//    lesser of them in a turn), so the water is asked under every metre she passes (a 7.9 m boat stepped 12.5 m over a bar).
function farbSweep(p0, p1, boat, H, opt){ const dx = p1.X - p0.X, dz = p1.Z - p0.Z; let dpsi = p1.psi - p0.psi; while (dpsi > Math.PI) dpsi -= 2 * Math.PI; while (dpsi < -Math.PI) dpsi += 2 * Math.PI;
  const m = opt && opt.m || 0, tr = Math.hypot(dx, dz), move = tr + Math.abs(dpsi) * boat.L / 2, R = Math.hypot(boat.L, boat.B) / 2 + m + FARB.step + FARB.shore.reach + 2, o2 = Object.assign({}, opt, {m:m + FARB.step / 2}), sq = opt && opt.squat || 0, kl = opt && opt.keel || 0, sk = opt && opt.skip; let u = 0;
  let prev = 0, thin = false, wasThin = false, h = 1, hold = 0, low = null; const at = v => ({X:p0.X + dx * v, Z:p0.Z + dz * v, psi:p0.psi + dpsi * v}), least = move > 0 ? FARB.strip.least / move : 1;
  const water = (X, Z, psi) => {
    const s = Math.sin(psi), cs = Math.cos(psi), lvl = farbTide(H, X, Z) - boat.T - sq;
    thin = false;
    for (const [f, g] of farbKeelPts(boat)){
      const x = X + f * s + g * cs, z = Z - f * cs + g * s, k = farbDepth(x, z, true) + lvl;
      if (k < kl + FARB.eps + 1) thin = true;
      if (k >= kl + FARB.eps) continue;
      const h = {what:k !== k ? 'ukjent' : 'grunn', id:Math.round(x / 50) + ',' + Math.round(z / 50), x, z, keel:k, px:X, pz:Z};
      if (h.what === 'ukjent' || !(sk && sk(h, X, Z))) return h;
    }
    return null;
  };
  // (between v and w, where the strip is not free: the first place there is too little under her, by the pose's own rule for which of her places are asked and what does not count: [how far, the touch], or null)
  const ground = (v, w, off) => { if (!(w > v)) return null; const a = at(v), b = at(w), lvl = Math.min(farbTide(H, a.X, a.Z), farbTide(H, b.X, b.Z)) - boat.T - sq, reach = Math.hypot(boat.L, boat.B) / 2 + FARB.shore.reach + 2, few = farbKeelPts(boat); let low = null;
    if (!farbStripWater(a, b, boat, lvl, kl + FARB.eps, off)) farbStripWater(a, b, boat, lvl, kl + FARB.eps, off, (s, f, g, x, z) => { const t = v + (w - v) * s, q = at(t), far = off || !(farbCoast(q.X, q.Z, reach, true) < reach); if (far && !few.some(p => p[0] === f && p[1] === g)) return false;
      const k = farbDepth(x, z, far) + farbTide(H, q.X, q.Z) - boat.T - sq; if (k >= kl + FARB.eps) return false; const h = {what:k !== k ? 'ukjent' : 'grunn', id:Math.round(x / 50) + ',' + Math.round(z / 50), x, z, keel:k, px:q.X, pz:q.Z}; if (k === k && sk && sk(h, q.X, q.Z)) return false; low = [t, h]; return true; });
    return low; };
  for (let guard = 0; guard < 4e5; guard++){ if (low && low[0] <= u) return low[1]; const X = p0.X + dx * u, Z = p0.Z + dz * u, psi = p0.psi + dpsi * u; let adv = FARB.step;
    let c = farbClear(X, Z, boat, R + FARB.skip, opt); if (c !== c) return {what:'ukjent', id:'', x:X, z:Z};
    if (c > R){ const cr = farbCoast(X, Z, R + FARB.skip, true); if (cr !== cr) return {what:'ukjent', id:'', x:X, z:Z}; if (cr < c) c = cr; }
    if (c > R){ const s = Math.sin(psi), cs = Math.cos(psi), al = tr > 1e-6 ? Math.min(1, Math.abs((dx * s - dz * cs) / tr)) : 0;
      const ext = Math.abs(dpsi) > 0.02 || tr <= 1e-6 ? Math.min(boat.L, boat.B) : al * boat.L + Math.sqrt(1 - al * al) * boat.B;
      adv = Math.min(c - R, 12.5, Math.max(FARB.step, ext));
      const hit = water(X, Z, psi);
      if (hit) return hit;
    } else {
      thin = true;
      // (the strip on from here at once, half as far where something is in it, and pose by pose past that)
      if (u < 1 && u >= hold && (u - prev) * move <= FARB.step + 1e-6){ const u0 = u; let on = true; while (on && u < 1){ on = false; for (h = Math.min(h, 1 - u); h >= Math.min(least, 1 - u); h /= 2) if (farbStrip(at(u), at(u + h), boat, H, opt)){ u = u + h > 1 - 1e-9 ? 1 : u + h; h *= 2; on = true; break; } }
        if (u >= 1) return null; h = 2 * least; hold = u + h; low = ground(u, Math.min(1, hold + FARB.step / move), false); if (u > u0){ prev = u; wasThin = true; u = Math.min(1, u + FARB.step / move); continue; } }
      const t = farbPose(X, Z, psi, boat, H, o2); if (t){ t.px = X; t.pz = Z; return t; }
    }
    // A long step cleared the coast, not necessarily the bottom. At Urangsvåg the
    // keel had 40 cm between two samples that both passed the 50 cm check. Keep
    // the original samples and fill the gap if either end is within a metre of
    // the limit. Only long steps over open water need this extra depth check.
    const n = Math.ceil((u - prev) * move / FARB.step - 1e-8), endThin = thin;
    const long = n > 2 && Math.abs(dpsi) <= FARB.strip.turn;
    if ((wasThin || endThin) && !(long && farbStripWater(at(prev), at(u), boat, Math.min(farbTide(H, p0.X, p0.Z), farbTide(H, p1.X, p1.Z)) - boat.T - sq, kl + FARB.eps, true))){ for (let i = 1; i < n; i++){
        const t = prev + (u - prev) * i / n;
        const hit = water(p0.X + dx * t, p0.Z + dz * t, p0.psi + dpsi * t);
        if (hit) return hit;
      }
      const g = long && ground(prev, u, true); if (g) return g[1]; }
    prev = u; wasThin = endThin;
    if (u >= 1) return null; u = move > 0 ? Math.min(1, u + Math.max(adv, FARB.step) / move) : 1; }
  return {what:'ukjent', id:'', x:p1.X, z:p1.Z}; }   // (a way too long to be swept in one go is not known to be free)

// ===== THE FIELD: THE DISTANCE AND THE DEPTH ON A GRID, WORKED OUT IN A WORKER =====
// A search (F2) asks millions of points, so what the geometry above answers exactly is laid out on a grid, a tile at a time:
// FARB.F.N x N cells of `cell` m (2 m: a tile of 500 m, for a harbour; 4 and 8 m for the sounds and the open coast), each with
//   d: metres from the cell's middle to the nearest thing nobody can pass (the land, the coast's line outside the harbours' pockets
//      and the pockets' walls, everything fixed in the sea but the bridges' decks), in steps of FARB.F.q rounded down, FARB.F.cap at
//      most. Never more than the geometry's answer at the middle; anywhere else in the cell up to 0.71 x cell less is true;
//   z: the least water (steps of 1 / FARB.F.zs m, 5 cm, at chart datum; the foreshore in it) at the middles
//      of the cell and its eight neighbours: 0 dry, 254 (12.7 m) that or more, 255 not known. (In dm till steg 142: a harbour dredged
//      to 4.35 m was 4.3 in the field, and shut to the boats it is dredged for);
//   u: the lowest underside (steps of 0.25 m) of a bridge's deck within FARB.F.deck m of the cell's middle; 255 none;
//   du (only with a bridge): sixteenths of a quarter metre left over in u. Both parts together
//     are rounded down once, to 1/64 m. The hull is still checked against the actual deck.
//   m (only where the tile has a breakwater): the water over the breakwater's foot, as z; 255 off it.
// The search goes on the field; the way it finds is checked on the geometry (farbSweep) before she is sent along it.
// farbFieldJob gathers what a tile needs as plain numbers on the main thread, in slices; farbFieldBuild works the tile out from them
// in a worker (it is self-contained, and runs in Node for the unit tests); farbFieldNeed asks for the tiles over a box, and
// farbFieldAt reads a cell. The vessels lying still are not in it (they come and go): the geometry has them.
FARB.F = {N:250, cap:60, q:0.25, zs:20, deck:8, lat:40, pad:3.5, max:96, fld:new Map(), use:0, worker:null, pool:[], pend:new Map(), id:0, wait:new Map(), at:'', steps:false, n:{built:0, ms:0, job:0, slice:0, step:0, bytes:0, long:[], h:[0, 0, 0, 0, 0, 0, 0, 0, 0]}};   // (h: the slices by their length, whole ms, 8 and over last)
function farbFieldBuild(J){
  const N = J.N, cell = J.cell, cap = J.cap, NN = N * N, S = J.shore, reach = S.reach + 2, t0 = Date.now();
  const D = new Float32Array(NN).fill(cap), SH = new Float32Array(NN).fill(reach), MO = new Uint8Array(NN), U = new Uint8Array(NN).fill(255), Z = new Float32Array(NN);
  let DU = null;
  const ML = J.molo ? new Float32Array(NN).fill(99) : null, mreach = J.molo ? J.molo.run * J.molo.foot : 0;   // (a breakwater's slope: metres out from where its rock meets mean sea level)
  const segD2 = (x, z, ax, az, bx, bz) => { const dx = bx - ax, dz = bz - az, L2 = dx * dx + dz * dz, u = L2 ? Math.max(0, Math.min(1, ((x - ax) * dx + (z - az) * dz) / L2)) : 0, ex = x - ax - dx * u, ez = z - az - dz * u; return ex * ex + ez * ez; };
  // the cells whose middles lie between lo - r and hi + r
  const lo = (v, r) => Math.max(0, Math.ceil((v - r) / cell - 0.5)), hi = (v, r) => Math.min(N - 1, Math.floor((v + r) / cell - 0.5));
  // a line with half its width w into F: the distance from each middle within reach of it, where that is less than what is there
  const line = (F, rc, ax, az, bx, bz, w, M, mv) => { const R = rc + w, i0 = lo(Math.min(ax, bx), R), i1 = hi(Math.max(ax, bx), R), j0 = lo(Math.min(az, bz), R), j1 = hi(Math.max(az, bz), R);
    for (let j = j0; j <= j1; j++){ const z = (j + 0.5) * cell; for (let i = i0; i <= i1; i++){ const k = j * N + i, lim = F[k] + w, d2 = segD2((i + 0.5) * cell, z, ax, az, bx, bz); if (d2 < lim * lim){ const d = Math.sqrt(d2) - w; F[k] = d > 0 ? d : 0; if (M) M[k] = mv; } } } };
  const inPoly = (T, p, n, x, z) => { let ins = false; for (let i = 0, j = n - 1; i < n; j = i++){ const xi = T[p + i * 2], zi = T[p + i * 2 + 1], xj = T[p + j * 2], zj = T[p + j * 2 + 1]; if ((zi > z) !== (zj > z) && x < xi + (z - zi) * (xj - xi) / (zj - zi)) ins = !ins; } return ins; };
  // the coast's line: the land a boat can touch (the pockets taken out, their walls in) for the distance, and as it is for the foreshore
  const EO = J.eo, EC = J.ec || J.eo;
  for (let k = 0; k < EC.length; k += 5) line(D, cap, EC[k], EC[k + 1], EC[k + 2], EC[k + 3], 0);
  for (let k = 0; k < EO.length; k += 5) line(SH, reach, EO[k], EO[k + 1], EO[k + 2], EO[k + 3], 0, MO, EO[k + 4] ? 1 : 0);
  // the things: 1 a circle, 2 a box, 3 a line with a width, 4 a closed outline, 5 an ellipse, 6 a piece of a bridge's deck, 7 a
  // breakwater's line (what nobody passes, and its slope as depth), 8 a breakwater's outline (the same)
  const slope = (ax, az, bx, bz, base) => { const R = base + mreach, i0 = lo(Math.min(ax, bx), R), i1 = hi(Math.max(ax, bx), R), j0 = lo(Math.min(az, bz), R), j1 = hi(Math.max(az, bz), R);
    for (let j = j0; j <= j1; j++){ const z = (j + 0.5) * cell; for (let i = i0; i <= i1; i++){ const k = j * N + i, v = Math.sqrt(segD2((i + 0.5) * cell, z, ax, az, bx, bz)) - base; if (v < ML[k]) ML[k] = v; } } };
  const ringIn = (T, p, n, sl) => { let x0 = Infinity, z0 = Infinity, x1 = -Infinity, z1 = -Infinity;
    for (let i = 0, j = n - 1; i < n; j = i++){ const x = T[p + i * 2], z = T[p + i * 2 + 1]; line(D, cap, T[p + j * 2], T[p + j * 2 + 1], x, z, 0); if (sl) slope(T[p + j * 2], T[p + j * 2 + 1], x, z, 0); if (x < x0) x0 = x; if (x > x1) x1 = x; if (z < z0) z0 = z; if (z > z1) z1 = z; }
    for (let j = lo(z0, 0); j <= hi(z1, 0); j++) for (let i = lo(x0, 0); i <= hi(x1, 0); i++) if (D[j * N + i] > 0 && inPoly(T, p, n, (i + 0.5) * cell, (j + 0.5) * cell)) D[j * N + i] = 0; };
  const T = J.th;
  for (let p = 0; p < T.length;){ const k = T[p++];
    if (k === 1){ line(D, cap, T[p], T[p + 1], T[p], T[p + 1], T[p + 2]); p += 3; }
    else if (k === 2){ const x = T[p], z = T[p + 1], l = T[p + 2], w = T[p + 3], ux = T[p + 4], uz = T[p + 5], e = Math.hypot(l, w) + cap; p += 6;
      for (let j = lo(z, e); j <= hi(z, e); j++) for (let i = lo(x, e); i <= hi(x, e); i++){ const dx = (i + 0.5) * cell - x, dz = (j + 0.5) * cell - z, d = Math.hypot(Math.max(0, Math.abs(dx * ux + dz * uz) - l), Math.max(0, Math.abs(dx * uz - dz * ux) - w)); if (d < D[j * N + i]) D[j * N + i] = d; } }
    else if (k === 3){ const r = T[p++], n = T[p++]; if (n === 1) line(D, cap, T[p], T[p + 1], T[p], T[p + 1], r); for (let i = 1; i < n; i++) line(D, cap, T[p + i * 2 - 2], T[p + i * 2 - 1], T[p + i * 2], T[p + i * 2 + 1], r); p += n * 2; }
    else if (k === 4){ const n = T[p++]; ringIn(T, p, n, false); p += n * 2; }
    else if (k === 8){ const n = T[p++]; ringIn(T, p, n, !!ML); p += n * 2; }
    else if (k === 7){ const base = T[p++], r0 = T[p++], n = T[p++]; if (n === 1){ line(D, cap, T[p], T[p + 1], T[p], T[p + 1], r0); if (ML) slope(T[p], T[p + 1], T[p], T[p + 1], base); }
      for (let i = 1; i < n; i++){ line(D, cap, T[p + i * 2 - 2], T[p + i * 2 - 1], T[p + i * 2], T[p + i * 2 + 1], r0); if (ML) slope(T[p + i * 2 - 2], T[p + i * 2 - 1], T[p + i * 2], T[p + i * 2 + 1], base); } p += n * 2; }
    else if (k === 5){ const x = T[p], z = T[p + 1], a = T[p + 2], b = T[p + 3], th = T[p + 4], ct = Math.cos(th), st = Math.sin(th), mn = Math.min(a, b), e = Math.max(a, b) + cap; p += 5;
      for (let j = lo(z, e); j <= hi(z, e); j++) for (let i = lo(x, e); i <= hi(x, e); i++){ const dx = (i + 0.5) * cell - x, dz = (j + 0.5) * cell - z, q = Math.hypot((dx * ct + dz * st) / a, (-dx * st + dz * ct) / b), d = q <= 1 ? 0 : Math.max((q - 1) * mn, Math.hypot(dx, dz) - Math.max(a, b)); if (d < D[j * N + i]) D[j * N + i] = d; } }
    else if (k === 6){
      const ax = T[p], az = T[p + 1], bx = T[p + 2], bz = T[p + 3], R = T[p + 4] + J.deck;
      const v = Math.max(0, Math.min(254 * 16, Math.floor(T[p + 5] * 64))); p += 6;
      for (let j = lo(Math.min(az, bz), R); j <= hi(Math.max(az, bz), R); j++) for (let i = lo(Math.min(ax, bx), R); i <= hi(Math.max(ax, bx), R); i++){
        const k2 = j * N + i;
        if (!(v < U[k2] * 16 + (DU ? DU[k2] : 0)) || segD2((i + 0.5) * cell, (j + 0.5) * cell, ax, az, bx, bz) > R * R) continue;
        if (!DU) DU = new Uint8Array(NN);
        U[k2] = v >> 4; DU[k2] = v & 15;
      }
    }
    else break; }
  // what is land: the coast's own (01d-coast.js coastQuery, on the cells that were sent), but for a harbour's pocket
  const C = J.co, PK = J.pk;
  const inPk = (x, z) => { for (let k = 0; k < PK.length; k += 8){ const dx = x - PK[k], dz = z - PK[k + 1]; if (Math.abs(dx * PK[k + 2] + dz * PK[k + 3]) <= PK[k + 6] && Math.abs(dx * PK[k + 4] + dz * PK[k + 5]) <= PK[k + 7]) return true; } return false; };
  const land = (x, z) => { if (!C) return false; const i = Math.floor((x - C.cx0) / C.CC), j = Math.floor((z - C.cz0) / C.CC); if (i < 0 || j < 0 || i >= C.n || j >= C.m) return false;
    const c = j * C.n + i, s0 = C.cs[c], s1 = C.cs[c + 1]; let wl = C.wl[c], wb = C.wb[c];
    if (s0 < s1){ const x0 = C.cx0 + i * C.CC, y0 = C.cz0 + j * C.CC, ed = C.ed;
      for (let q = s0; q < s1; q++){ const e = C.ce[q], o = e * 4, ax = ed[o], ay = ed[o + 1], bx = ed[o + 2], by = ed[o + 3]; let d = 0;
        if ((ax < x0) !== (bx < x0)){ const yc = ay + (x0 - ax) * (by - ay) / (bx - ax); if (yc >= y0 && yc <= z) d += bx > ax ? 1 : -1; }   // to the row itself, as coastQuery
        if ((ay <= z) !== (by <= z)){ const xc = ax + (z - ay) * (bx - ax) / (by - ay); if (xc >= x0 && xc < x) d += by > ay ? -1 : 1; }
        if (d){ if (C.K[e]) wb += d; else wl += d; } } }
    return !!(wl || wb); };
  // the chart's depth from the lattice (latAt): the least of the water among the four round the point (a lattice point on land is under 0),
  // the water two round where all four are land, and 0.8 m where there is none (a sound the mask closed); NaN where one is not known
  // Or, where the tile lies on the chart's depth (J.dr), the depth as the game itself works it out (03-simulation.js depthWater and
  // depthF, 07-harbours.js unitDredge, siteDredge and depthNav), from the chart's own cells over the tile and what dredges: the water
  // between the four cells round a point that are water (the cells two round where none is; 2 m where there are none), at least
  // 0.8 m; 0 on a harbour unit's ground, its basin dredged and rising 0.5 a metre outside it; the berth in front of a naust's or a
  // rorbu's quay; and a harbour's own depth within its circles. So this thread only copies numbers, and the answer is the
  // geometry's own at the cell's middle. Off the lattice what dredges is in the numbers, but for where a window of the chart's own
  // depths lies over the tile (dep.dg, farbFieldJob): there the lattice is the depth without it, and the rest is done here
  const DR = J.dr, dep = J.dep || {n:2, step:1, v:[]}, ln = dep.n, V = dep.v, DG = DR || dep.dg || {un:[], st:[], hb:[], site:{a:0, w:0, slope:1, max:0, want:0}, harb:0};
  const water = (x, z) => { const gx = (x - DR.lx0) / DR.c - 0.5, gy = (z - DR.lz0) / DR.c - 0.5, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy, W = DR.W, Q = DR.v;
    const a = Q[iy * W + ix], b = Q[iy * W + ix + 1], c = Q[(iy + 1) * W + ix], d = Q[(iy + 1) * W + ix + 1];
    if (a > 0 && b > 0 && c > 0 && d > 0) return ((a * (1 - fx) + b * fx) * (1 - fy) + (c * (1 - fx) + d * fx) * fy) * DR.k;
    const wa = a > 0 ? (1 - fx) * (1 - fy) : 0, wb = b > 0 ? fx * (1 - fy) : 0, wc = c > 0 ? (1 - fx) * fy : 0, wd = d > 0 ? fx * fy : 0, w = wa + wb + wc + wd;
    if (w > 1e-6) return (a * wa + b * wb + c * wc + d * wd) / w * DR.k;
    let sm = 0, n = 0; for (let j = iy - 1; j <= iy + 2; j++) for (let i = ix - 1; i <= ix + 2; i++){ const v = Q[j * W + i]; if (v > 0){ sm += v; n++; } }
    return n ? sm / n * DR.k : 2; };
  // (J.fw: the windows of the chart's own depths over the tile, 01b-mapdata.js sjoCut, read by the game's own reader, sjoRead: f after
  // navAt is what it said at that point, null off them)
  const FW = J.fw && J.fw.length ? J.fw : null, FO = {a:0, b:1, c:0, k:0}; let f = null;
  const latAt = (x, z) => { let gi = Math.floor(x / dep.step), gj = Math.floor(z / dep.step); gi = gi < 0 ? 0 : gi > ln - 2 ? ln - 2 : gi; gj = gj < 0 ? 0 : gj > ln - 2 ? ln - 2 : gj; let m = Infinity;
    for (let b = 0; b < 2; b++) for (let a = 0; a < 2; a++){ const v = V[(gj + b) * ln + gi + a]; if (v !== v) return NaN; if (v >= 0 && v < m) m = v; }
    if (m < Infinity) return m;
    for (let b = -1; b < 3; b++) for (let a = -1; a < 3; a++){ const i = gi + a, j = gj + b; if (i < 0 || j < 0 || i >= ln || j >= ln) continue; const v = V[j * ln + i]; if (v >= 0 && v < m) m = v; }
    return m < Infinity ? m : 0.8; };
  // (and where they hold nothing is dug: 07-harbours.js unitDredge, quayFoot and siteDredge, steg 289)
  const F2 = {a:0, b:1, c:0, k:0}, foot = (x, z, nx, nz) => { for (let s = 2.5; s <= 10; s += 2.5) if (sjoRead(FW, x + nx * s, z + nz * s, F2) && F2.k && F2.b < 0.5) return sjoMix(F2, 0); return -99; };
  const navAt = (x, z) => { let d = DR ? Math.max(0.8, water(x, z)) : latAt(x, z); if (d !== d) return NaN; f = FW && sjoRead(FW, x, z, FO) ? FO : null; const on = !!f && f.b < 0.5, quay = on && !f.k; if (f) d = sjoMix(f, d) || -1e-9; const UN = DG.un, ST = DG.st, HB = DG.hb, SP = DG.site;
    for (let p = 0; p < UN.length; p += 13 + UN[p + 12]){ const R = UN[p + 11], dx = x - UN[p], dz = z - UN[p + 1]; if (Math.abs(dx) > R || Math.abs(dz) > R) continue;
      const lx = dx * UN[p + 2] + dz * UN[p + 3], lz = dx * UN[p + 4] + dz * UN[p + 5], nf = UN[p + 12];
      if (Math.abs(lx) <= UN[p + 6] && lz <= 0 && lz >= -UN[p + 7]) return 0;
      if (nf){ let ins = false; for (let i = 0, j = nf - 2; i < nf; j = i, i += 2){ const ax = UN[p + 13 + j], az = UN[p + 14 + j], bx = UN[p + 13 + i], bz = UN[p + 14 + i]; if ((az > lz) !== (bz > lz) && lx < ax + (lz - az) * (bx - ax) / (bz - az)) ins = !ins; } if (ins) return 0; }
      if (lz > 0){ const dO = Math.hypot(Math.max(0, Math.abs(lx) - UN[p + 8]), Math.max(0, lz - UN[p + 9])), v = !on ? UN[p + 10] - J.zc - 0.5 * dO : quay && !dO ? foot(x, z, UN[p + 4], UN[p + 5]) : -99; if (v > d) d = v; } }
    if (!on && (d > 0 || d < 0) && d < SP.want) for (let p = 0; p < ST.length; p += 5){ const R = SP.a + SP.w + SP.max + SP.want / SP.slope, dx = x - ST[p], dz = z - ST[p + 1]; if (Math.abs(dx) > R || Math.abs(dz) > R) continue;
      const al = Math.abs(dx * ST[p + 2] + dz * ST[p + 3]), n = -dx * ST[p + 3] + dz * ST[p + 2]; if (n < 0) continue; const v = SP.want - SP.slope * Math.max(0, al - SP.a, n - SP.w - ST[p + 4]); if (v > d) d = v; }
    if ((d > 0 || d < 0) && d < DG.harb) for (let p = 0; p < HB.length; p += 3) if (Math.hypot(x - HB[p], z - HB[p + 1]) < HB[p + 2]){ d = f ? d + (DG.harb - d) * f.b : DG.harb; break; }
    return d; };
  // (the pit the 3D view digs in front of a naust's or a rorbu's quay, farbSitePit: no foreshore there. J.sit: [x, z of the face's middle, ux, uz along it, how far the quay is built out] ...)
  const ST2 = J.sit || [], SA = J.sitP ? J.sitP.a : 12, SW = J.sitP ? J.sitP.w : 14;
  const inSite = (x, z) => { for (let p = 0; p < ST2.length; p += 5){ const dx = x - ST2[p], dz = z - ST2[p + 1]; if (Math.abs(dx) > 80 || Math.abs(dz) > 80) continue; const n = -dx * ST2[p + 3] + dz * ST2[p + 2]; if (n >= 1 && n <= SW + ST2[p + 4] && Math.abs(dx * ST2[p + 2] + dz * ST2[p + 3]) <= SA) return true; } return false; };
  for (let j = 0; j < N; j++){ const z = (j + 0.5) * cell; for (let i = 0; i < N; i++){ const k = j * N + i, x = (i + 0.5) * cell, pk = PK.length ? inPk(x, z) : false, ld = !pk && land(x, z);
      if (ld){ D[k] = 0; Z[k] = -S.top - J.zc; continue; }
      let d = navAt(x, z); if (d !== d){ Z[k] = NaN; continue; }
      if (!pk && SH[k] < reach && !(f && f.b === 0) && !inSite(x, z)){ const g = S.top - SH[k] * (MO[k] ? S.gMole : S.g); if (g > S.deep) d = Math.min(d, f ? sjoMix(f, -g - J.zc) : -g - J.zc); }
      if (ML && ML[k] < mreach){ const dm = ML[k] / J.molo.run - J.zc; if (dm < d) d = dm; }   // (a breakwater's slope)
      Z[k] = d; } }
  const d = new Uint8Array(NN), z = new Uint8Array(NN), dmax = Math.round(cap / J.q), zs = J.zs || 10;   // (zs: the water's steps to the metre; the game's field has 20)
  for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ const k = j * N + i; d[k] = Math.min(dmax, Math.floor(D[k] / J.q + 1e-6)); let m = Infinity;
    for (let b = j > 0 ? j - 1 : 0; b <= j + 1 && b < N; b++) for (let a = i > 0 ? i - 1 : 0; a <= i + 1 && a < N; a++){ const v = Z[b * N + a]; if (v !== v){ m = NaN; break; } if (v < m) m = v; }
    z[k] = m !== m ? 255 : m <= 0 ? 0 : Math.min(254, Math.floor(m * zs + 1e-3)); }   // (1e-3 of a step: the lattice is kept as 32-bit numbers, where 4.35 is 4.3499999)
  // (a breakwater's foot as a layer of its own, m: the water over its slope in the same steps, the least at the cell and its eight
  // neighbours, 255 off it; null where the tile has none. Its stone is in z as depth, where the foreshore is too: the second
  // search, 17c-plan.js J.soft, goes over the one at a cost and never over the other)
  let mo = null; if (ML){ const run = J.molo.run; for (let j = 0; j < N; j++) for (let i = 0; i < N; i++){ let m = Infinity;
      for (let b = j > 0 ? j - 1 : 0; b <= j + 1 && b < N; b++) for (let a = i > 0 ? i - 1 : 0; a <= i + 1 && a < N; a++){ const v = ML[b * N + a]; if (v < mreach && D[b * N + a] > 0){ const dm = v / run - J.zc; if (dm < m) m = dm; } }
      if (m < Infinity){ if (!mo) mo = new Uint8Array(NN).fill(255); mo[j * N + i] = m <= 0 ? 0 : Math.min(254, Math.floor(m * zs + 1e-3)); } } }
  return {d, z, u:U, du:DU, m:mo, ms:Date.now() - t0}; }
// the outside pieces of the line a-b: [t0, t1] along it, where it does not lie in a box of PK
function farbSegOutParts(PK, ax, az, bx, bz){ const dx = bx - ax, dz = bz - az, ins = [];
  for (const b of PK){ const s0 = (ax - b.x) * b.ux + (az - b.z) * b.uz, ds = dx * b.ux + dz * b.uz, n0 = (ax - b.x) * b.nx + (az - b.z) * b.nz, dn = dx * b.nx + dz * b.nz; let t0 = 0, t1 = 1, ok = true;
    for (const [v0, dv, h] of [[s0, ds, b.l], [n0, dn, b.w]]){ if (Math.abs(dv) < 1e-12){ if (Math.abs(v0) > h){ ok = false; break; } continue; } let a = (-h - v0) / dv, c = (h - v0) / dv; if (a > c){ const q = a; a = c; c = q; } if (a > t0) t0 = a; if (c < t1) t1 = c; if (t0 > t1){ ok = false; break; } }
    if (ok) ins.push([t0, t1]); }
  if (!ins.length) return [[0, 1]]; ins.sort((p, q) => p[0] - q[0]); const out = []; let t = 0;
  for (const [a, c] of ins){ if (a > t) out.push([t, a]); if (c > t) t = c; } if (t < 1) out.push([t, 1]); return out; }
// what the field's tiles were built from: a tile is built again when any of it has changed
// (siteKey: the naust, the rorbuer and the berths held, farbGlob. The windows of the chart's own depths, with the try-out on: those over
// the tile when one is given, so a window that comes 20 km on does not build this tile again; how many have come at all when none is)
const farbFieldVer = (cell, fx, fz) => { const v = VEC.ver + '|' + COAST.built + '|' + MARKS.ver + '|' + UNITA.length + '|' + FDOCK.ver + '|' + (FARB.lay.siteKey || ''); if (!SJO.on) return v; const T = FARB.F.N * cell; return v + (cell ? sjoVer(fx * T - 10, fz * T - 10, (fx + 1) * T + 10, (fz + 1) * T + 10) : '|sjo' + SJO.ver); };
function* farbPackG(a){ const out = new Float32Array(a.length); for (let i = 0; i < a.length;){ const e = Math.min(a.length, i + 1024); for (; i < e; i++) out[i] = a[i]; yield; } return out; }
// The chart's depth over a tile for the worker: the depth layer's own cells (two round the tile, as depthWater reads) and what dredges
// (farbDredgeG: the harbour units near with what unitDredge needs, the naust's and the rorbuer's berths with what siteDredge needs, and
// the harbours' circles, inHarbour). null where the worker cannot work it out as the game does: a tile by the layer's own edge, or a block no pack has
// (the game then has the offshore model there); throws where a block is not loaded
function* farbDepthJobG(x0, z0, Tf){ const L = MAPD.L.depth, c = L.c * 1000, i0 = Math.floor(x0 / c - 0.5) - 1, i1 = Math.floor((x0 + Tf) / c - 0.5) + 2, j0 = Math.floor(z0 / c - 0.5) - 1, j1 = Math.floor((z0 + Tf) / c - 0.5) + 2, W = i1 - i0 + 1, Hh = j1 - j0 + 1;
  if (i0 < L.ix0 + 1 || j0 < L.iy0 + 1 || i1 > L.ix0 + L.nx - 3 || j1 > L.iy0 + L.ny - 3) return null;
  for (let by = Math.floor(j0 / L.n); by <= Math.floor(j1 / L.n); by++) for (let bx = Math.floor(i0 / L.n); bx <= Math.floor(i1 / L.n); bx++) if (!mapPackOf(L, bx, by)) return null;
  const v = new Float32Array(W * Hh); for (let j = j0; j <= j1; j++){ for (let i = i0; i <= i1; i++) v[(j - j0) * W + i - i0] = rcell(L, i, j); yield; }
  return Object.assign({W, Hh, c, lx0:i0 * c - x0, lz0:j0 * c - z0, k:L.k, v}, yield* farbDredgeG(x0, z0, Tf)); }
function* farbDredgeG(x0, z0, Tf){
  const un = []; for (const U of UNITA){ const R = U.y ? 200 : 100; if (U.o[0] + R < x0 || U.o[0] - R > x0 + Tf || U.o[1] + R < z0 || U.o[1] - R > z0 + Tf) continue; const g = ugeo(U), f = U.f || []; un.push(U.o[0] - x0, U.o[1] - z0, U.u[0], U.u[1], U.n[0], U.n[1], g.E, g.B, g.basinX, g.basinZ, g.dredge, R, f.length); for (const q of f) un.push(q); }
  yield; const st = [], sites = []; if (S && S.naust) sites.push(S.naust); for (const Rb of siteCandidates(x0, z0, Tf)) sites.push(Rb.site);
  for (const q of sites){ if (!q || !q.o || !q.u) continue; yield 1; const o = siteOut(q); st.push(q.o[0] - x0, q.o[1] - z0, q.u[0], q.u[1], o === o ? o : 0); }
  yield; inHarbour({x:x0 / 1000, y:z0 / 1000}); const hb = [], seen = new Set();
  for (let gy = Math.floor((z0 - 600) / 1000); gy <= Math.floor((z0 + Tf + 600) / 1000); gy++) for (let gx = Math.floor((x0 - 600) / 1000); gx <= Math.floor((x0 + Tf + 600) / 1000); gx++) for (const pt of PCELL.get(gx * 65536 + gy) || []){ if (seen.has(pt)) continue; seen.add(pt); hb.push(pt.p.x * 1000 - x0, pt.p.y * 1000 - z0, 600); if (pt.app) hb.push(pt.app.x * 1000 - x0, pt.app.y * 1000 - z0, 350); }
  return {un:Float32Array.from(un), st:Float32Array.from(st), hb:Float32Array.from(hb), site:{a:SITE_POCK.a, w:SITE_POCK.w, slope:SITE_POCK.slope, max:QOUT.max, want:SITE_DRAFT + 0.5}, harb:HARB_DRAFT}; }
// What the tile fx, fz of `cell` m needs, as plain numbers from its own corner (m): null where the map is not in, or where the tile
// has no fine coast and the coarse one has land in it (the geometry answers there). In slices: it stops for breath as it goes
function* farbFieldJob(cell, fx, fz){ const F = FARB.F, N = F.N, Tf = N * cell, x0 = fx * Tf, z0 = fz * Tf, cap = F.cap, T = MAPD.man.tile * 1000, CC = COAST.CC, COX = COAST.COX, COY = COAST.COY, cl = (v, n) => v < 0 ? 0 : v > n ? n : v;
  if (!farbKnown(x0 + Tf / 2, z0 + Tf / 2, Tf * 0.7072 + cap + 20)) return null;   // (never from a neighbourhood that is half in)
  // what is land: the cells of the tile's own chart tile that it lies over
  F.at = 'kyst'; const tx = Math.floor((x0 + Tf / 2) / T), ty = Math.floor((z0 + Tf / 2) / T), pk = MAPD.byTile.get('chart:' + tx + ':' + ty); let co = null;
  if (pk && !pk.coast) return null;
  if (pk && pk.coast.N){ const I = pk.coast, lx0 = x0 - tx * T, lz0 = z0 - ty * T, i0 = cl(Math.floor((lx0 - COX) / CC) + 1, I.N - 1), i1 = cl(Math.floor((lx0 + Tf - COX) / CC) + 1, I.N - 1), j0 = cl(Math.floor((lz0 - COY) / CC) + 1, I.N - 1), j1 = cl(Math.floor((lz0 + Tf - COY) / CC) + 1, I.N - 1), n = i1 - i0 + 1, m = j1 - j0 + 1;
    const wl = new Int8Array(n * m), wb = new Int8Array(n * m), cs = new Int32Array(n * m + 1), ce = [], ed = [], K = [], at = new Map();
    for (let j = 0; j < m; j++){ for (let i = 0; i < n; i++){ const c = (j0 + j) * I.N + i0 + i, k = j * n + i; wl[k] = I.wl[c]; wb[k] = I.wb[c]; cs[k] = ce.length;
        for (let q = I.cs[c]; q < I.cs[c + 1]; q++){ const e = I.ce[q]; let a = at.get(e); if (a === undefined){ a = K.length; at.set(e, a); const o = e * 4; ed.push(I.ed[o] - lx0, I.ed[o + 1] - lz0, I.ed[o + 2] - lx0, I.ed[o + 3] - lz0); K.push(I.K[e]); } ce.push(a); if (!(q & 31)) yield; } yield; } }
    cs[n * m] = ce.length; co = {CC, n, m, cx0:COX + (i0 - 1) * CC - lx0, cz0:COY + (j0 - 1) * CC - lz0, wl, wb, cs, ce:Int32Array.from(ce), ed:Float32Array.from(ed), K:Uint8Array.from(K)}; }
  else if (!pk) for (let z = z0; z <= z0 + Tf; z += 50){ for (let x = x0; x <= x0 + Tf; x += 50){ let l; try { l = isLand({x:x / 1000, y:z / 1000}); } catch (e){ return null; } if (l) return null; } yield; }
  // the coast's line within reach of the tile, of every chart tile that has some of it
  F.at = 'kanter'; const eo = []; let nt = 0;
  for (let ty2 = Math.floor((z0 - cap) / T); ty2 <= Math.floor((z0 + Tf + cap) / T); ty2++) for (let tx2 = Math.floor((x0 - cap) / T); tx2 <= Math.floor((x0 + Tf + cap) / T); tx2++){
    const p2 = MAPD.byTile.get('chart:' + tx2 + ':' + ty2); if (!p2) continue; const I = p2.coast; if (!I) return null; if (!I.N) continue; const ox = tx2 * T, oz = ty2 * T, seen = new Set(); nt++;
    const i0 = cl(Math.floor((x0 - cap - ox - COX) / CC) + 1, I.N - 1), i1 = cl(Math.floor((x0 + Tf + cap - ox - COX) / CC) + 1, I.N - 1), j0 = cl(Math.floor((z0 - cap - oz - COY) / CC) + 1, I.N - 1), j1 = cl(Math.floor((z0 + Tf + cap - oz - COY) / CC) + 1, I.N - 1);
    for (let j = j0; j <= j1; j++){ for (let i = i0; i <= i1; i++){ const c = j * I.N + i; for (let q = I.cs[c]; q < I.cs[c + 1]; q++){ const e = I.ce[q]; if (seen.has(e)) continue; seen.add(e); const o = e * 4; eo.push(I.ed[o] + ox - x0, I.ed[o + 1] + oz - z0, I.ed[o + 2] + ox - x0, I.ed[o + 3] + oz - z0, I.K[e]); if (!(q & 31)) yield; } yield; } } }
  // the harbours' pockets over it: the line outside them, and their walls
  F.at = 'lommer'; const PKs = new Set(); for (let z = z0 - cap - 100; z <= z0 + Tf + cap + 100; z += 100){ for (let x = x0 - cap - 100; x <= x0 + Tf + cap + 100; x += 100){ const L = farbPockets(x, z); if (L) for (const b of L) PKs.add(b); } yield; }
  const PK = [...PKs], pkA = []; let ec = null; yield;
  if (PK.length){ ec = []; for (const b of PK) pkA.push(b.x - x0, b.z - z0, b.ux, b.uz, b.nx, b.nz, b.l, b.w);
    for (let k = 0; k < eo.length; k += 5){ const ax = eo[k] + x0, az = eo[k + 1] + z0, bx = eo[k + 2] + x0, bz = eo[k + 3] + z0; for (const [a, c] of farbSegOutParts(PK, ax, az, bx, bz)) if (c - a > 1e-9) ec.push(eo[k] + (eo[k + 2] - eo[k]) * a, eo[k + 1] + (eo[k + 3] - eo[k + 1]) * a, eo[k] + (eo[k + 2] - eo[k]) * c, eo[k + 1] + (eo[k + 3] - eo[k + 1]) * c, eo[k + 4]); if (!(k % 20)) yield; }
    for (const b of PK){ let W; try { W = yield* farbWallsG(b); } catch (e){ return null; } for (const w of W) ec.push(w[0] - x0, w[1] - z0, w[2] - x0, w[3] - z0, 0); yield; } }
  // the things within reach of the tile (the rocks cell by cell first: a cell's are shaped when first asked for)
  F.at = 'skjær'; const cx = x0 + Tf / 2, cz = z0 + Tf / 2, R = Tf * 0.7072 + cap + 20, th = [];
  for (let j = Math.floor((cz - R) / FARB.C); j <= Math.floor((cz + R) / FARB.C); j++) for (let i = Math.floor((cx - R) / FARB.C); i <= Math.floor((cx + R) / FARB.C); i++){ yield* farbRocksG(i, j); yield; }
  F.at = 'ting'; const all = yield* farbGatherG(cx, cz, R), n = all.length, list = []; for (let i = 0; i < n; i++){ if (!farbGone(all[i], n, all)) list.push(all[i]); if (!(i & 3)) yield; }
  const ring = P => { th.push(4, P.length); for (const q of P) th.push(q[0] - x0, q[1] - z0); }; let k = 0;
  for (const o of list){ if (!(++k & 3)) yield;
    if (o.k === 'c') th.push(1, o.x - x0, o.z - z0, o.r);
    else if (o.k === 'b') th.push(2, o.x - x0, o.z - z0, o.l, o.w, o.ux, o.uz);
    else if (o.molo){ if (o.k === 'l') th.push(7, o.base, o.r, o.P.length); else th.push(8, o.P.length); for (const q of o.P) th.push(q[0] - x0, q[1] - z0); }
    else if (o.k === 'l'){ th.push(3, o.r, o.P.length); for (const q of o.P) th.push(q[0] - x0, q[1] - z0); }
    else if (o.k === 'p') ring(o.P);
    else if (o.k === 'e') th.push(5, o.x - x0, o.z - z0, o.a, o.b, o.th);
    else if (o.k === 's') th.push(6, o.ax - x0, o.az - z0, o.bx - x0, o.bz - z0, o.r, farbUnder(o));
    else if (o.k === 'u') for (const P of o.G || (o.G = farbUnitRings(o.U))) ring(P); }
  // the chart's depth: its own cells for the worker (farbDepthJobG); where that cannot be, on a lattice here (under 0 on land),
  // twice as close where a harbour's pockets or a naust's or a rorbu's berth lie (the dredged ramps meet the chart's depth in
  // valleys a lattice of 12.5 m stepped over). With a window of the chart's own depths over the tile (fw, steg 288) the lattice has
  // the depth without them and before anything is dredged (depthBed), and what dredges goes along (dg): the worker reads the window at every cell and then dredges, as in
  // unitDredge, for a lattice of the depths with it in had what dries (under 0) for land and stepped over the shoals between its points
  F.at = 'dybde'; let dr = null, dep = null; const fw = SJO.on ? sjoCut(x0, z0, x0 + Tf, z0 + Tf) : null;
  if (co && DEPTH && !(F.lattice)) try { if (mapSimAt({x:cx / 1000, y:cz / 1000})) dr = yield* farbDepthJobG(x0, z0, Tf); } catch (e){ dr = null; }
  if (!dr){ let fine = PK.length > 0; if (!fine) try { fine = siteCandidates(x0, z0, Tf).some(Rb => Rb.site) || !!(S && S.naust && S.naust.o && Math.abs(S.naust.o[0] - cx) < Tf && Math.abs(S.naust.o[1] - cz) < Tf); } catch (e){}
    let dg = null; if (fw && fw.length) try { dg = yield* farbDredgeG(x0, z0, Tf); } catch (e){ return null; }   // (the geometry answers there)
    const nl = fine ? F.lat * 2 : F.lat, ln = nl + 1, step = Tf / nl, v = new Float32Array(ln * ln), raw = dg ? (x, z) => { try { return depthBed({x:x / 1000, y:z / 1000}); } catch (e){ return NaN; } } : farbDepthRaw;
    for (let j = 0; j < ln; j++) for (let i = 0; i < ln; i++){ const x = x0 + i * step, z = z0 + j * step, l = farbLand(x, z); v[j * ln + i] = l !== l ? NaN : l ? -1 : raw(x, z); yield; }
    dep = {n:ln, step, v, dg}; }
  F.at = 'pakking'; yield; const eoA = yield* farbPackG(eo), ecA = ec ? yield* farbPackG(ec) : null, thA = yield* farbPackG(th);
  // (the naust's and the rorbuer's pits, farbSitePit: where the foreshore is dug out)
  const sit = []; try { const ss = []; if (S && S.naust) ss.push(S.naust); for (const Rb of siteCandidates(x0, z0, Tf)) ss.push(Rb.site); for (const q of ss){ if (!q || !q.o || !q.u) continue; yield 1; const o = siteOut(q); sit.push(q.o[0] - x0, q.o[1] - z0, q.u[0], q.u[1], o === o ? o : 0); } } catch (e){}
  return {N, cell, cap, q:F.q, zs:F.zs, deck:F.deck, shore:FARB.shore, molo:FARB.molo, zc:farbZC(cx, cz), fw, co, eo:eoA, ec:ecA, pk:Float32Array.from(pkA), th:thA, dep, dr, sit:Float32Array.from(sit), sitP:{a:SITE_POCK.a, w:SITE_POCK.w}}; }
// the worker (false where one cannot start: then no field is built, and what asks goes to the geometry)
// (as many of them as the machine has room for beside the page and the search, three at most: a trip's tiles were built one by one, and were half of the wait. Each is given the next
// tile when it has the fewest waiting: farbFieldAsk)
function farbFieldWorker(){ const F = FARB.F; if (F.worker !== null) return F.worker;
  try { const src = sjoRead.toString() + '\n' + sjoMix.toString() + '\n' + farbFieldBuild.toString() + '\nonmessage = e => { try { const r = farbFieldBuild(e.data.J); postMessage({id:e.data.id, r}, [r.d, r.z, r.u, r.du, r.m].filter(Boolean).map(a => a.buffer)); } catch (err){ postMessage({id:e.data.id, err:String(err)}); } };';
    const url = URL.createObjectURL(new Blob([src], {type:'text/javascript'})), n = Math.max(1, Math.min(3, ((typeof navigator !== 'undefined' && navigator.hardwareConcurrency) || 2) - 1));
    for (let k = 0; k < n; k++){ const w = new Worker(url), P = {w, n:0}; F.pool.push(P);
      w.onmessage = e => { const q = F.wait.get(e.data.id); if (!q) return; F.wait.delete(e.data.id); P.n--; if (e.data.err) q.rej(new Error(e.data.err)); else q.res(e.data.r); };
      w.onerror = () => { F.worker = false; for (const q of F.wait.values()) q.rej(new Error('the field worker failed')); F.wait.clear(); }; }
    F.worker = F.pool[0].w; } catch (e){ F.worker = false; }
  return F.worker; }
function farbFieldAsk(J){ const F = FARB.F, P = F.pool.reduce((a, b) => b.n < a.n ? b : a); P.n++; return new Promise((res, rej) => { const id = ++F.id; F.wait.set(id, {res, rej}); P.w.postMessage({id, J}, [J.eo.buffer, J.th.buffer, (J.dr || J.dep).v.buffer]); }); }
// the tile of `cell` m at fx, fz where it is built and still holds; null where not
function farbFieldTile(cell, fx, fz){ const F = FARB.F, Y = F.fld.get(cell + '|' + fx + '|' + fz); if (!Y || Y.v !== farbFieldVer(cell, fx, fz)) return null; Y.use = ++F.use; return Y; }
// The tiles of `cell` m over the box (m) built: each gathered in slices on this thread and worked out in a worker, several at a time. True when every
// one is in; a tile the map has no answer for (farbFieldJob null) is kept as {none:true}. opt.here: worked out on this thread (tests)
async function farbFieldNeed(x0, z0, x1, z1, cell = 2, opt){ const F = FARB.F, Tf = F.N * cell; if (!MAPD.man) return false;
  if (!await farbNeed([{x:x0 / 1000, y:z0 / 1000}, {x:x1 / 1000, y:z1 / 1000}], F.pad)) return false;
  const here = !!(opt && opt.here); if (!here && !farbFieldWorker()) return false; const L = [];
  for (let fz = Math.floor(z0 / Tf); fz <= Math.floor(z1 / Tf); fz++) for (let fx = Math.floor(x0 / Tf); fx <= Math.floor(x1 / Tf); fx++){ const key = cell + '|' + fx + '|' + fz, ver = farbFieldVer(cell, fx, fz), Y = F.fld.get(key); if (Y && Y.v === ver){ Y.use = ++F.use; continue; }
    // (one that is being built is waited for, not built twice)
    let q = F.pend.get(key + ver); if (!q || here){ q = farbFieldOne(cell, fx, fz, key, ver, here); if (!here){ F.pend.set(key + ver, q); q.then(() => F.pend.delete(key + ver)); } } if (here) await q; L.push(q); }
  return (await Promise.all(L)).every(Boolean); }
async function farbFieldOne(cell, fx, fz, key, ver, here){ const F = FARB.F, Tf = F.N * cell;
  try { F.at = 'vent:blokker'; await farbBlocks(fx * Tf - 100, fz * Tf - 100, (fx + 1) * Tf + 100, (fz + 1) * Tf + 100);
    const t0 = performance.now(), J = await farbRunA(farbFieldJob(cell, fx, fz)); F.n.job += performance.now() - t0;
    if (farbFieldVer(cell, fx, fz) !== ver) return false;   // (the map changed under it: asked for again)
    if (!J){ F.fld.set(key, {none:true, v:ver, use:++F.use, cell, fx, fz}); return true; }
    F.at = 'vent:worker'; const r = here ? farbFieldBuild(J) : await farbFieldAsk(J);
    F.fld.set(key, {d:r.d, z:r.z, u:r.u, du:r.du, m:r.m || null, v:ver, use:++F.use, cell, fx, fz, x0:fx * Tf, z0:fz * Tf}); F.n.built++; F.n.ms += r.ms; F.n.bytes = r.d.byteLength + r.z.byteLength + r.u.byteLength + (r.du ? r.du.byteLength : 0);
    if (F.fld.size > F.max){ let old = null, ou = Infinity; for (const [k2, y] of F.fld) if (y.use < ou){ ou = y.use; old = k2; } F.fld.delete(old); } return true; } catch (e){ return false; } }
// one cell read: {d (m to the nearest thing nobody can pass, from the cell's middle), z (m of water at chart datum, the least round
// the cell; NaN not known), u (m, the lowest deck's underside near; Infinity none)}; null where the tile is not built or has no answer
function farbFieldAt(x, z, cell = 2){ const F = FARB.F, Tf = F.N * cell, Y = farbFieldTile(cell, Math.floor(x / Tf), Math.floor(z / Tf)); if (!Y || Y.none) return null;
  const k = Math.floor((z - Y.z0) / cell) * F.N + Math.floor((x - Y.x0) / cell), zz = Y.z[k], uu = Y.u[k]; return {d:Y.d[k] * F.q, z:zz === 255 ? NaN : zz / F.zs, u:uu === 255 ? Infinity : uu * 0.25 + (Y.du ? Y.du[k] / 64 : 0)}; }
