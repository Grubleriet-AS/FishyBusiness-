// The fishing along the coast as it really was, and where the fish is from it (B2 of docs/planer/bestand-og-flaate.md, 01.11.2026).
// src/data/fiske.json (tools/npc/fiske.py, B1: Fiskeridirektoratet's landing notes 2024-2025, NLOD) is in the page as a string and is
// read the first time the fishing asks (fkData): as an object literal its 366 kB cost 51 ms at startup in Chromium.
//
//  fkCell(sp, area, m, gear, lg)   kg and landings a year in a location (the coast, '05-29') or a main area (the ocean fleet, '05'), month
//                                  0-11, gear (a name of meta.gear or null for all) and length group (0-4, or null for all)
//  areaF(sp, p, H)                 how much of a species stands at a point and hour, as the factor density() puts where the one table
//                                  av (and the skrei pulse) was: av × the location against Senja, from the catch per landing
//  lokOfCell(p)                    the location (index in RU.lok) and latitude of the 2 km cell a point is in, kept per cell
//  MIG                             the migrations where the notes alone do not show the movement (skrei, herring, mackerel, saithe; HI)
//
// The density from the notes (valg A, Jonas 01.11.2026): the catch per landing in a location and month, set against what a landing
// of that gear and length group takes nationally (so a coastal netter and a 20 m line boat count alike), times the share of the
// location's landings that month that had the species (the effort is all the landings there: the most of any species that month), and
// smoothed: a quarter from each neighbouring month, half from the mean of the neighbouring locations (their polygons in rules.json share
// a corner), and drawn towards the main area's figure while there are under FK.n0 landings. The game uses it as the location against
// the Senja grounds the game was calibrated on, in the same month, so Senja keeps its numbers and k hardly moves; where there is no
// figure (no landings in the location or its main area), the factor is 1 and the old table holds. Cod is split in two: the resident
// coastal cod (the summer level of the location against Senja's) and the skrei, the location's catch over its summer level from January
// to May against Senja's, which comes and goes with the skrei front (MIG.skrei) and the spawning stock (stockF). Bergen's cod has no such
// excess in spring, so Bergen has no skrei. The Greenland halibut and the king crab keep their own geography (eggaArea, kingArea), which
// was taken from the same notes.
let FISKE_T = null; onCoast(D => { FISKE_T = D.fiske; });
// the game's species and their name in fiske.json; the ones with their own geography are not here
const FK_SP = {torsk:'torsk', hyse:'hyse', sei:'sei', lyr:'lyr', lange:'lange', brosme:'brosme', uer:'uer', kveite:'kveite', sild:'sild', makrell:'makrell', snokrabbe:'snokrabbe'};
// season: 'av' (the location against Senja in the same month × the old table av) or 'data' (the location against Senja's mean over the
// year, so the season comes from the notes too, also at Senja; tests/fasit.py measures which agrees better with a year it has not seen)
// season 'data' and torsk 'data' since 02.11.2026: tests/fasit.py with the game built on the notes of 2024 against 2025 (a year it had
// not seen) gave, over location × month, cod 0.44 → 0.54, saithe 0.32 → 0.54, pollack 0.45 → 0.62, ling 0.59 → 0.67, tusk 0.39 → 0.57,
// redfish 0.48 → 0.54, halibut 0.68 → 0.80, haddock 0.44 → 0.47 (Spearman; the ceiling, 2024's notes alone, 0.61-0.82), and through
// the year saithe -0.25 → 0.84 and cod 0.59 → 0.85 (ceiling 0.75 and 0.93)
const FK = {d:null, n0:20, nb:0.5, mo:0.25, lo:0.03, hi:5, skreiM:5, season:'data', torsk:'data', ref:['05-30', '05-25', '05-40'], latRef:69.52799};
function fkData(){
  if (FK.d !== null) return FK.d;
  try { FK.d = typeof FISKE_T === 'string' ? JSON.parse(FISKE_T) : (FISKE_T || false); } catch (e){ FK.d = false; }
  return FK.d;
}
// the cells of a species, by area code: {k: {'05-29': [12 months]}, h: {'05': [...]}} (the months as fiske.json writes them)
function fkIndex(fs){
  const D = fkData(); if (!D || !D.sp[fs]) return null; FK.ix = FK.ix || {};
  if (FK.ix[fs]) return FK.ix[fs];
  const o = D.sp[fs], k = {}, h = {}; for (const [a, ms] of o.k) k[D.meta.lok[a]] = ms; for (const [a, ms] of o.h) h[D.meta.hom[a]] = ms;
  return FK.ix[fs] = {k, h};
}
// kg and landings a year: a location ('05-29') or, with two digits, a main area ('05': the ocean fleet and the notes without a location)
function fkCell(sp, area, m, gear, lg){
  const D = fkData(), fs = FK_SP[sp] || (sp === 'krabbe' ? 'kongekrabbe' : sp), I = fkIndex(fs); if (!I) return {kg:0, n:0};
  const ms = (String(area).length > 2 ? I.k : I.h)[area]; if (!ms) return {kg:0, n:0};
  const gi = gear == null ? -1 : D.meta.gear.indexOf(gear); let kg = 0, n = 0;
  for (const c of [ms[m]]) for (let i = 0; i < c.length; i += 3){ const g = Math.floor(c[i] / 6), l = c[i] % 6; if ((gi < 0 || g === gi) && (lg == null || l === lg)){ kg += c[i + 1]; n += c[i + 2]; } }
  return {kg:kg / D.meta.ny, n:n / D.meta.ny};
}

// ---- the location of a 2 km cell (ruLok kept per cell, plan 5b: looked up per cell and hour, not per point) ----
const LOKC = new Map(), LOKB = new Map();
function lokCands(bx, by){
  const key = bx * 8192 + by; let L = LOKB.get(key); if (L) return L;
  const x0 = bx * 10, y0 = by * 10; L = [];
  RU.lok.forEach((h, i) => { for (const p of h.P){ const b = p.bb; if (b[2] >= x0 && b[0] <= x0 + 10 && b[3] >= y0 && b[1] <= y0 + 10){ L.push(i); break; } } });
  LOKB.set(key, L); return L;
}
// {l: the location's index in RU.lok (-1 outside them all), lat, lon: the cell's middle}
function lokOfCell(p){
  const ix = Math.floor(p.x / 2), iy = Math.floor(p.y / 2), key = gridKey(ix, iy); let c = LOKC.get(key); if (c) return c;
  const cx = (ix + 0.5) * 2, cy = (iy + 0.5) * 2; let l = -1;
  if (RU.ok) for (const i of lokCands(Math.floor(cx / 10), Math.floor(cy / 10))) if (ruIn(RU.lok[i].P, cx, cy)){ l = i; break; }
  if (LOKC.size > 200000) LOKC.clear();
  const ll = natLL({x:cx, y:cy}); c = {l, lat:ll.lat, lon:ll.lon, cx, cy}; LOKC.set(key, c); return c;
}
// the four cells round a point and their weights, as the stock is read (stockW), so what a location gives has no hard edge at a cell's
// side (discord:54); a cell outside the locations (land, a gap between two of them) counts less and less as the others take over, and
// not at all from where they have half the weight
lokOfCell.near = p => {
  const a = stockW(p).map(([k, w]) => [lokOfCell({x:(gridKeyX(k) + 0.5) * 2, y:(gridKeyY(k) + 0.5) * 2}), w]);
  let s = 0; for (const q of a) if (q[0].l >= 0) s += q[1];
  const f = sstep(0, 0.5, s); for (const q of a) q[1] *= q[0].l >= 0 ? f / (s || 1) : s < 1 ? (1 - f) / (1 - s) : 0;
  return a.filter(q => q[1] > 0);
};

// ---- the migrations (MIG): HI's descriptions, as curves of time and place ----
// mf: the month as a float, 0 = 1 January, 12 = the next; a bump that is 1 at c and 0 beyond w months, round the year
const migBump = (mf, c, w) => { let d = Math.abs(mf - c) % 12; if (d > 6) d = 12 - d; return d >= w ? 0 : 0.5 + 0.5 * Math.cos(Math.PI * d / w); };
const migBand = (x, a, b, e) => sstep(a - e, a + e, x) * (1 - sstep(b - e, b + e, x));
const MIG = {
  // The skrei (HI, «Skrei» and the cod's spawning migration, hi.no; the landing notes per location): the spawning cod comes in from the
  // Barents Sea to Finnmark and Troms from January and to Vesterålen and Lofoten in February-April, and leaves in May. The front goes
  // south along the coast: the game's skrei pulse (SPECIES.torsk.skrei) is the one at Senja's latitude, and it comes days earlier per
  // degree further north and later further south, so Båtsfjord (70.7° N) has the skrei three weeks before Røst (67.5° N). How much is
  // the location's own excess over its summer level in the notes (areaF) and the spawning stock (stockF).
  skreiDays:7, latRef:69.3,
  // the front runs along the skrei's coast, Helgeland to Øst-Finnmark (66-71.2° N); south of it the skrei hardly comes (areaF)
  skreiShiftH(lat){ return (clamp(lat, 66, 71.2) - MIG.latRef) * MIG.skreiDays * 24; },
  // Norwegian spring-spawning herring (HI, «Norsk vårgytande sild», hi.no, and the herring's migration in the Norwegian Sea): spawns
  // on the banks off Møre and on Haltenbanken (62-65.5° N) in February-March, feeds out in the Norwegian Sea in summer (outside the
  // frame), and winters off Troms and Vesterålen (the fjords and the shelf, 68.5-71° N) from October to January.
  // From H1b R6 (05.11.2026) the frame has the Norwegian Sea: the summer feeding there (April-August, peak June-July) out to Jan Mayen
  // and towards Iceland, 64-74° N west of 8° E, is the third part (HI: the herring feeds in the Norwegian Sea in summer, in recent
  // years far west towards Iceland and Jan Mayen).
  sild(lat, lon, mf){
    const spawn = migBump(mf, 1.9, 1.6) * migBand(lat, 62, 65.5, 0.4) * (lon < 13 ? 1 : 0.2);
    const winter = migBump(mf, 11.5, 2.4) * migBand(lat, 68.3, 71, 0.4) * (lon > 13 && lon < 23 ? 1 : 0.3);
    const feed = migBump(mf, 6, 2.6) * migBand(lat, 64, 74, 0.8) * (1 - sstep(6, 10, lon)) * sstep(-20, -14, lon);
    return Math.min(1, spawn + winter + feed + 0.04);
  },
  // Mackerel (HI, «Makrell», hi.no): winters and spawns west of the British Isles and comes into the North Sea and up the coast in
  // early summer; along the Norwegian coast north to Lofoten and Vesterålen in July-September, south and out to sea in October-November.
  // None along the coast December-April. The northern edge goes from 58° N in May to 69° N in August.
  makrell(lat, lon, mf){
    const on = migBump(mf, 7.8, 4.3); if (on <= 0) return 0;
    const edge = 58 + 11 * migBump(mf, 7.6, 2.8);
    return on * (1 - sstep(edge - 0.6, edge + 0.6, lat));
  },
  // Saithe (HI, «Sei», hi.no; the landing notes): spawns offshore on the banks off Møre and Haltenbanken (62-65.5° N) in February-March,
  // and the schools come in along the coast in spring, strongest in May. A factor round 1 that lifts the spawning grounds in late winter
  // and the coast north of 65° N in May; where the notes have the location, they rule, and this fills in where they are thin (areaF).
  sei(lat, lon, mf){
    return 1 + 1.2 * migBump(mf, 1.8, 1.4) * migBand(lat, 62, 65.5, 0.4) + 0.8 * migBump(mf, 4.5, 1.2) * sstep(64.5, 65.5, lat);
  },
  // Capelin (HI, «Lodde», hi.no): spawns along the coast of Finnmark and Kola in March-April, and the cod follows it in to the coast
  // (the «loddetorsk»). A pulse with the same weight over the season as the skrei pulse (peak 3.7 against 2.5, narrower), on the
  // Finnmark coast from Loppa east (lon > 21.5, lat > 70.2); there the cod's spring comes half with the skrei front and half with it.
  lodde(lat, lon, mf){ return 3.7 * migBump(mf, 3.3, 1.6); },
  // (the coast only: the capelin spawns by the shore, so out in the Barents Sea, north of 72° N, the cod's spring is the skrei front's, H1b R6)
  loddeW(lat, lon){ return 0.5 * sstep(70.0, 70.4, lat) * sstep(21.2, 21.8, lon) * (1 - sstep(71.6, 72.2, lat)); },
  // (Snow crab: the box north of 72.4° N and east of 26.5° E went in H3a, 06.11.2026; where it is comes from the landing notes by location
  // and month, the depth of the banks and Norway's shelf, snoArea in 10d-snokrabbe.js, which fkAvail asks)
};

// ---- where the fish swim: the heading of the schools and of the good patches, by species, season and place ----
// A compass bearing (0 north, clockwise, in the grid) blended from the species' migration at that time and place and a slow local
// wander. Sources as the curves above (HI): the skrei goes south-west along the coast to the spawning grounds in January-March and
// north-east back to the Barents Sea in April-May, and in Finnmark in to the coast after the capelin in March-April; the saithe out to
// the spawning banks in January-March and in along the coast in April-June; the haddock out to the shelf edge to spawn in March-May;
// the herring in to the spawning grounds in February-March, out to the Norwegian Sea in April-July and north-east to the wintering
// fjords of Troms in September-November; the mackerel north along the coast in May-August and south and out in September-November.
// The rest (pollack, ling, tusk, redfish, halibut, Greenland halibut) only wander. Out to sea is a smooth bearing by stretch of coast.
const RAD_ = Math.PI / 180;
function migOffshore(lat, lon){
  // west off Vestlandet, west-north-west off Møre to Lofoten, north-west off Troms, north off Finnmark, south in the Skagerrak
  const v = (b, w) => [Math.sin(b * RAD_) * w, -Math.cos(b * RAD_) * w];
  const sk = 1 - sstep(58.3, 58.9, lat), fm = sstep(70.2, 70.7, lat) * sstep(21, 22.5, lon), tr = sstep(68.8, 69.4, lat) * (1 - fm), mo = sstep(61.5, 62.5, lat) * (1 - tr) * (1 - fm), we = Math.max(0, 1 - sk - mo - tr - fm);
  const a = [[180, sk], [270, we], [295, mo], [325, tr], [5, fm]]; let x = 0, y = 0; for (const [b, w] of a){ const q = v(b, w); x += q[0]; y += q[1]; }
  return Math.atan2(x, -y) / RAD_;
}
// {b: bearing in degrees, w: 0-1 how strongly the species is migrating there now}
function migHeading(sp, lat, lon, mf){
  const off = migOffshore(lat, lon), parts = [];
  if (sp === 'torsk' && lat > 65.5){ const k = sstep(65.5, 66.5, lat); parts.push([225, 0.8 * k * migBump(mf, 1.5, 1.8)], [45, 0.8 * k * migBump(mf, 4.4, 1.2)]);
    if (MIG.loddeW(lat, lon) > 0) parts.push([off + 180, 1.2 * MIG.loddeW(lat, lon) * migBump(mf, 3.2, 1.2)]); }
  else if (sp === 'sei') parts.push([off, 0.6 * migBump(mf, 1.4, 1.5)], [off + 180, 0.6 * migBump(mf, 4.6, 1.6)]);
  else if (sp === 'hyse') parts.push([off, 0.4 * migBump(mf, 3.8, 1.5)], [off + 180, 0.3 * migBump(mf, 7, 1.5)]);
  else if (sp === 'sild') parts.push([off + 180, 0.8 * migBump(mf, 1.5, 1.1)], [off, 0.8 * migBump(mf, 5.2, 2)], [45, 0.7 * migBump(mf, 9.6, 1.5)]);
  else if (sp === 'makrell') parts.push([0, 0.8 * migBump(mf, 6.2, 2.4)], [210, 0.8 * migBump(mf, 10, 1.5)]);
  let x = 0, y = 0, w = 0; for (const [b, k] of parts){ if (k <= 0) continue; x += Math.sin(b * RAD_) * k; y += Math.cos(b * RAD_) * k; w += k; }
  return w > 0 ? {b:Math.atan2(x, y) / RAD_, w:Math.min(1, Math.hypot(x, y))} : {b:0, w:0};
}
// The heading of a species' schools or patches in a period k (of T hours): the migration blended with a slow wander that differs from
// place to place (a noise over ~100 km) and from period to period; mw is how much the migration may steer (the patches drift more
// freely). It is worked out at the nodes of a 20 km grid, kept per node, period and kind, and read between the four nodes round a point,
// so the pattern bends smoothly and has no seams. migDir gives the direction as a vector [east, north] (length 1 or less).
const MIGN = {c:20, ll:new Map(), a:new Map()};
function migNode(si, sp, ix, iy, k, T, mw, kind){
  // the node (a million of them), the period (65 536), the species (32) and the kind each have their own place in the key (31.12.2026: with 16
  // species and 256 periods the anglerfish, the seventeenth, had the cod's place a period later, and who was asked about first decided for both)
  const key = (((iy + 512) * 1024 + ix + 512) * 65536 + (k & 65535)) * 64 + si * 2 + kind; let v = MIGN.a.get(key); if (v) return v;
  const nk = gridKey(ix, iy); let ll = MIGN.ll.get(nk); if (!ll){ ll = natLL({x:(ix + 0.5) * MIGN.c, y:(iy + 0.5) * MIGN.c}); MIGN.ll.set(nk, ll); }
  const seed = kind ? 700 : 740, wa = 2 * Math.PI * (h2(k, seed + si) + 0.35 * (noise2(ll.lon * 0.6, ll.lat * 1.2, seed + 13 * si + (k & 127)) - 0.5));
  const m = migHeading(sp, ll.lat, ll.lon, mfOfH(k * T + T / 2)), w = m.w * mw;
  v = [Math.sin(wa) * (1 - w) + Math.sin(m.b * RAD_) * w, Math.cos(wa) * (1 - w) + Math.cos(m.b * RAD_) * w];
  if (MIGN.a.size > 60000) MIGN.a.clear(); MIGN.a.set(key, v); return v;
}
function migDir(sp, p, k, T, mw, kind){
  const si = ALLSP.indexOf(sp), gx = p.x / MIGN.c - 0.5, gy = p.y / MIGN.c - 0.5, ix = Math.floor(gx), iy = Math.floor(gy), fx = gx - ix, fy = gy - iy;
  const a = migNode(si, sp, ix, iy, k, T, mw, kind), b = migNode(si, sp, ix + 1, iy, k, T, mw, kind), c = migNode(si, sp, ix, iy + 1, k, T, mw, kind), d = migNode(si, sp, ix + 1, iy + 1, k, T, mw, kind);
  const e = (a[0] * (1 - fx) + b[0] * fx) * (1 - fy) + (c[0] * (1 - fx) + d[0] * fx) * fy, n = (a[1] * (1 - fx) + b[1] * fx) * (1 - fy) + (c[1] * (1 - fx) + d[1] * fx) * fy;
  const l = Math.hypot(e, n) || 1; return [e / l, n / l];
}
// the month as a float (0 = 1 January) for an hour
function mfOfH(H){ const d = gDate(H); return d.getUTCMonth() + (d.getUTCDate() - 1) / 31; }

// ---- the fish up and down in the water: by night most species rise from the bottom (HI; the diel vertical migration) ----
// z: the share of the water column above the bottom where the fish stands, by day and by night. Bottom nets and lines fish what
// stands near the bottom, the floating net what stands high; the jig is dropped to the fish, and bites best at dusk and dawn.
const VERT = {torsk:[0.06, 0.25], hyse:[0.03, 0.1], sei:[0.3, 0.6], lyr:[0.2, 0.4], lange:[0.02, 0.05], brosme:[0.02, 0.05], uer:[0.1, 0.25],
  kveite:[0.05, 0.15], blakveite:[0.03, 0.08], sild:[0.25, 0.75], makrell:[0.45, 0.6]};
// night (0 day, 1 night) and twilight (0-1, the sun between 6° below and 4° above the horizon) of a 2 km cell, kept for the hour
function cellNight(c, H){
  const h = Math.floor(H); if (c.nH === h) return c;
  const e = sunAt(h + 0.5, P(c.lat, c.lon)).el; c.nH = h; c.nt = 1 - sstep(-12, -2, e); const dt = Math.min(1, Math.abs(e + 1) / 5); c.tw = 0.5 + 0.5 * Math.cos(Math.PI * dt); return c;
}
function vertZ(sp, night){ const v = VERT[sp]; return v ? v[0] + (v[1] - v[0]) * night : 0.1; }
// what a set gear gets of the species at the hour against the day's mean: bottom gear the fish near the bottom, the floating net the
// fish high up (the mean over a day and a night is about 1, so the calibration of the gear holds)
// In a gale the bottom fish come off the bottom: Cape hake rise in the water with strong winds and are less available to the bottom trawl
// (Rhodes University, the hake off South Africa's west coast; the near-bottom currents the wind sets up); used here as an analogy for cod,
// haddock, saithe and pollack, not measured on them: up to 0.15 higher in the water from 10 to 20 m/s of wind
const STORMZ = {torsk:1, hyse:1, sei:1, lyr:1};
// AR2 (steg 173, 30.11.2026; Jonas: «Fisk høyt, gratis»): the jig fished high in the water, off the bottom, with the same fly hooks and
// pilk. What it takes of a species is how high the species stands (vertZ) against the saithe's own mean, so the saithe is as with the
// plain jig over a day and a night (more by night, when it stands highest, less by day), the pollack about two thirds, the cod a third,
// the haddock a seventh, ling and tusk next to nothing. The game's own estimate from VERT: no source gives a number for this.
// p: where (for the night there); without it the mean of day and night
const JIGHIGH = (VERT.sei[0] + VERT.sei[1]) / 2;
function jigHighF(sp, p, H){ return vertZ(sp, p ? cellNight(lokOfCell(p), H).nt : 0.5) / JIGHIGH; }
const jigHigh = () => S.target === 'hoyt';
// MK1 (steg 178, 01.12.2026; Jonas: «Kjør på», docs/planer/arter-i-sor.md S1): the mackerel harp («makrellsnøre», a string of feathered
// hooks), fished high in the water. The mackerel at its full (the plain jig's 0.15 lifted to 1), and of the rest what stands high, a
// third of what the jig high in the water takes (jigHighF): saithe and pollack some, cod and haddock next to none. The game's own
// figures; the landing notes' jig mackerel is mackerel and little else (fiske.json, «jukse» in 07, 08, 09 and 28)
const jigMak = () => S.target === 'makrell';
// MK2 (steg 179, 01.12.2026): the brown crab by main area and month, from the landing notes (fiske.json 'krabbe', all gears, boats under
// 28 m with a location): the kilos per landing against 700 kg (Helgeland's and Trøndelag's summer), times the share of a full fishery
// the landings make (30 a month in a year, the notes' years divided out, with a tenth of each neighbouring month; a quarter, tried
// first, gave Helgeland full crab in May and December where the notes have a landing or two, the independent control), so a main area with a handful of landings has
// little crab and one with none has none (Troms and Finnmark). The location's own index (fkAvail) is not used: with few landings it
// rests on a floor and gave crab in Finnmark
const TASKE_AV = {ref:700, n:30, mo:0.1};
function taskeAv(c, H, fk){
  const T = TASKE_AV; if (!T.t){ T.t = {}; const D = fkData(); if (D && D.sp.krabbe){ const kg = {}, n = {}, ny = D.meta.ny || 1;
      for (const [a, ms] of D.sp.krabbe.k){ const h = D.meta.lok[a].slice(0, 2); kg[h] = kg[h] || new Float64Array(12); n[h] = n[h] || new Float64Array(12);
        for (let m = 0; m < 12; m++){ const cl = ms[m]; for (let i = 0; i < cl.length; i += 3){ kg[h][m] += cl[i + 1]; n[h][m] += cl[i + 2]; } } }
      for (const h in kg){ const s = X => { const Y = new Float64Array(12); for (let m = 0; m < 12; m++) Y[m] = X[m] + T.mo * (X[(m + 11) % 12] + X[(m + 1) % 12]); return Y; }, K = s(kg[h]), N = s(n[h]), A = new Float32Array(12);
        for (let m = 0; m < 12; m++) A[m] = N[m] > 0 ? Math.min(1.4, K[m] / N[m] / T.ref) * Math.min(1, N[m] / ny / T.n) : 0; T.t[h] = A; } } }
  if (c === 'nat'){ let best = 0; const v = new Float32Array(12); for (const h in T.t) for (let m = 0; m < 12; m++){ v[m] += T.t[h][m]; best = Math.max(best, v[m]); } return v.map(x => best ? x / best : 0); }   // (the coast's shape by month, for the guide)
  if (!c || c.l < 0 || !RU.ok) return 0; const A = T.t[c.hm || (c.hm = RU.lok[c.l].c.slice(0, 2))]; if (!A) return 0; fk = fk || fkMonth(H); return A[fk.i0] * (1 - fk.f) + A[fk.i1] * fk.f; }
// S6 (steg 190, 02.12.2026; Jonas: «Sjøkreps i teiner», «Valg når teina settes»; docs/planer/arter-i-sor.md S6): the species from the
// landing notes that are not in fiske.json (tools/npc/fiske.py arter: hummer, leppefisk, sjokreps, breiflabb, brisling), in a file of
// their own, read the first time it is asked. They are kept out of fiske.json because fkBuild counts every species there as the effort
// in a location (NALL): a species added there would move the fish of the others. Nothing in fkBuild reads this file.
let FISKEA_T = null; onCoast(D => { FISKEA_T = D.fiskeArter; });
const FKA = {d:null};
function fkaData(){
  if (FKA.d !== null) return FKA.d;
  try { FKA.d = typeof FISKEA_T === 'string' ? JSON.parse(FISKEA_T) : (FISKEA_T || false); } catch (e){ FKA.d = false; }
  return FKA.d;
}
// The Norway lobster (sjøkreps) in pots, by main area and month, as the brown crab's taskeAv: the pot landings (gear teine) of boats
// under 11 m, kilos per landing against KREPS_AV.ref (Møre's, 97 kg), times the share of a full fishery the pot landings of all lengths
// make (n a month in a year, a tenth from each neighbouring month). Møre 1, Vestlandet and Rogaland about 0.4, Skagerrak 0.24, Helgeland
// a trace; none from Nordland north. Within the main area the locations where the notes have Norway lobster in pots or trawl (where
// it lives) get all of it, their neighbours half and the rest of the area lo: the lobster lives in its burrows in the soft bottom of
// the fjord basins and the deep channels (HI), and the game has no map of the bottom
const KREPS_AV = {sp:'sjokreps', ref:97, n:30, mo:0.1, nb:0.5, lo:0.15};
// (S4, steg 191, 03.12.2026) the lobster the same way: the pot landings of boats under 11 m by main area and month against 43 kg
// (Vestlandet's, the largest; Rogaland 38, Møre 36, Skagerrak 22), the locations with lobster in the notes all of it, their neighbours
// half, the rest of the main area a tenth (it keeps to the hard bottom of its own skerries and points, HI). The months are the notes'
// (October-December: the season, hummerOpen); a tenth from each neighbouring month, which the season's rule cuts off
const HUMMER_AV = {sp:'hummer', ref:43, n:30, mo:0.1, nb:0.5, lo:0.1};
// (steg 192, 03.12.2026) the anglerfish the same way, from the net landings (g 0, gear garn in fiske.py) of boats under 11 m against
// 300 kg (Møre's season: 321-403 kg in June-July, 310 in September; Helgeland 264-314 in June-September, Røstbanken–Malangsgrunnen 283 in
// September, Vestfjorden 216, Vestlandet 343 in August). The north's winter months (12-20 kg a landing) are the cod nets' bycatch, as
// the notes have it. A fish of the bottom along the whole coast (HI), so the rest of the main area keeps 0.3 and the neighbours 0.6
const BREIF_AV = {sp:'breiflabb', g:0, ref:300, n:30, mo:0.1, nb:0.6, lo:0.3};
// (S5, steg 193, 03.12.2026) the wrasse the same way, from the pot landings of boats under 11 m against 100 kg (Vestlandet's in July-
// September, 100; Rogaland 89, Møre 53, the Skagerrak 26). It keeps to the kelp and the rocky shore of its own stretch of coast (HI's
// reports),
// so the rest of the main area a fifth and the neighbours half; the months are the notes' (July-October: the season, lepOpen)
const LEPPE_AV = {sp:'leppefisk', ref:100, n:30, mo:0, nb:0.5, lo:0.2};   // (mo 0: no share from the neighbouring months, which would fill June and November from July's and October's landings)
// (T.g: the gear in the notes' code, gear × 6 + length group: 4 the pots, 0 the nets)
function teineAv(T, c, H, fk){
  if (!T.t){ T.t = {}; T.lok = null; const D = fkaData(), o = D && D.sp && D.sp[T.sp];
    if (o){ const M = D.meta, ny = M.ny || 1, kg = {}, n = {}, nAll = {}, at = (code, m, cl) => { const h = code.slice(0, 2);
        kg[h] = kg[h] || new Float64Array(12); n[h] = n[h] || new Float64Array(12); nAll[h] = nAll[h] || new Float64Array(12);
        for (let i = 0; i < cl.length; i += 3){ const g = Math.floor(cl[i] / 6), lg = cl[i] % 6; if (g !== (T.g == null ? 4 : T.g)) continue; nAll[h][m] += cl[i + 2]; if (lg === 0){ kg[h][m] += cl[i + 1]; n[h][m] += cl[i + 2]; } } };
      for (const [a, ms] of o.k) for (let m = 0; m < 12; m++) at(M.lok[a], m, ms[m]);
      for (const [a, ms] of o.h) for (let m = 0; m < 12; m++) at(M.hom[a], m, ms[m]);
      const s = X => { const Y = new Float64Array(12); for (let m = 0; m < 12; m++) Y[m] = X[m] + T.mo * (X[(m + 11) % 12] + X[(m + 1) % 12]); return Y; };
      for (const h in nAll){ const K = s(kg[h]), N = s(n[h]), NA = s(nAll[h]), A = new Float32Array(12);
        for (let m = 0; m < 12; m++) A[m] = N[m] > 0 ? Math.min(1.4, K[m] / N[m] / T.ref) * Math.min(1, NA[m] / ny / T.n) : 0; T.t[h] = A; }
      T.codes = new Set(o.k.map(([a]) => M.lok[a])); } }
  if (c === 'nat'){ let best = 0; const v = new Float32Array(12); for (const h in T.t) for (let m = 0; m < 12; m++){ v[m] += T.t[h][m]; best = Math.max(best, v[m]); } return v.map(x => best ? x / best : 0); }   // (the coast's shape by month, for the guide)
  if (!c || c.l < 0 || !RU.ok) return 0; const A = T.t[c.hm || (c.hm = RU.lok[c.l].c.slice(0, 2))]; if (!A) return 0;
  // the locations with the species in the notes, their neighbours, the rest of the main area (by RU.lok index, built once)
  if (!T.lok && T.codes){ const L = new Float32Array(RU.lok.length).fill(T.lo), NB = fkNeighbours(), has = RU.lok.map(h => T.codes.has(h.c));
    has.forEach((y, i) => { if (y){ L[i] = 1; for (const j of NB[i]) if (!has[j]) L[j] = Math.max(L[j], T.nb); } }); T.lok = L; }
  fk = fk || fkMonth(H); return (A[fk.i0] * (1 - fk.f) + A[fk.i1] * fk.f) * (T.lok ? T.lok[c.l] : 1); }
// a place where the species is at some time of the year (the «Sett ut» fan offers the pots set for it there, 10-gear-ui.js)
function teineHere(T, p){ if (!p) return false; const c = lokOfCell(p); if (!c || c.l < 0 || !RU.ok) return false; teineAv(T, c, 0); const A = T.t[c.hm || (c.hm = RU.lok[c.l].c.slice(0, 2))]; return !!A && Math.max(...A) > 0.02; }
function krepsAv(c, H, fk){ return teineAv(KREPS_AV, c, H, fk); }
function krepsHere(p){ return teineHere(KREPS_AV, p); }
function hummerAv(c, H, fk){ return teineAv(HUMMER_AV, c, H, fk); }
function hummerHere(p){ return teineHere(HUMMER_AV, p); }
function breiflabbAv(c, H, fk){ return teineAv(BREIF_AV, c, H, fk); }
function lepAv(c, H, fk){ return teineAv(LEPPE_AV, c, H, fk); }
function lepHere(p){ return teineHere(LEPPE_AV, p); }
function jigMakF(sp, p, H){ return sp === 'makrell' ? 1 / SPECIES.makrell.jig : jigHighF(sp, p, H) / 3; }
function gearVertF(sp, key, p, H){
  const v = VERT[sp]; if (!v) return 1; const n = cellNight(lokOfCell(p), H).nt, zm = (v[0] + v[1]) / 2;
  const z = Math.min(0.95, vertZ(sp, n) + (STORMZ[sp] ? 0.15 * sstep(10, 20, windAt(H, p)) : 0));
  return key === 'garn:flyt' ? z / zm : (1 - z) / (1 - zm);
}
// the jig's bite through the day: best at dusk and dawn, when the fish feeds (up to +15 %); and for cod a smaller peak when the tidal
// current is weak (+8 % at slack water): acoustic telemetry of cod at artificial reefs in the North Sea found them most active at twilight
// and next most at low current velocity (VLIZ, Reubens et al.); the halibut's slack-water bite is targetF's own
function biteF(sp, p, H){
  if (!VERT[sp]) return 1; let f = 1 + 0.15 * cellNight(lokOfCell(p), H).tw;
  if (sp === 'torsk'){ const cur = Math.abs(tideH(H + 0.5) - tideH(H - 0.5)); f *= 1 + 0.08 * (1 - clamp(cur / 0.35, 0, 1)); }
  return f;
}

// ---- the field from the notes: per species a Float32Array of locations × 12 months against Senja (NaN: no figure) ----
// the neighbours of each location: the polygons in rules.json that share a corner (to 50 m)
function fkNeighbours(){
  if (FK.nb_) return FK.nb_;
  const cell = new Map(), q = v => Math.round(v / 0.05);
  RU.lok.forEach((h, i) => { for (const p of h.P) for (const r of p.rings) for (let j = 0; j + 1 < r.length; j += 2){ const k = q(r[j]) * 1e6 + q(r[j + 1]); let s = cell.get(k); if (!s) cell.set(k, s = new Set()); s.add(i); } });
  const nb = RU.lok.map(() => new Set());
  for (const s of cell.values()) if (s.size > 1) for (const a of s) for (const b of s) if (a !== b) nb[a].add(b);
  return FK.nb_ = nb.map(s => [...s]);
}
function fkBuild(){
  if (FK.af !== undefined) return FK.af;
  const D = fkData(); if (!D || !RU.ok){ FK.af = null; return null; }
  const t0 = typeof performance !== 'undefined' ? performance.now() : 0;
  const NL = RU.lok.length, lokI = new Map(RU.lok.map((h, i) => [h.c, i])), NB = fkNeighbours(), M = D.meta;
  const map = M.lok.map(c => lokI.has(c) ? lokI.get(c) : -1), hom = RU.lok.map(h => h.c.slice(0, 2));
  // all landings in a location and month: the most of any species (one landing with cod and saithe is one landing)
  const NALL = new Float64Array(NL * 12);
  for (const fs in D.sp) for (const [a, ms] of D.sp[fs].k){ const l = map[a]; if (l < 0) continue; for (let m = 0; m < 12; m++){ const c = ms[m]; let n = 0; for (let i = 2; i < c.length; i += 3) n += c[i]; if (n > NALL[l * 12 + m]) NALL[l * 12 + m] = n; } }
  // smoothing: a quarter from each neighbouring month, then half of the neighbours' mean
  const smooth = X => { const Y = new Float64Array(NL * 12), Z = new Float64Array(NL * 12);
    for (let l = 0; l < NL; l++) for (let m = 0; m < 12; m++) Y[l * 12 + m] = X[l * 12 + m] + FK.mo * (X[l * 12 + (m + 11) % 12] + X[l * 12 + (m + 1) % 12]);
    for (let l = 0; l < NL; l++){ const nb = NB[l]; for (let m = 0; m < 12; m++){ let s = 0; for (const b of nb) s += Y[b * 12 + m]; Z[l * 12 + m] = Y[l * 12 + m] + (nb.length ? FK.nb * s / nb.length : 0); } }
    return Z; };
  const NA = smooth(NALL);
  // the Senja locations the game is calibrated on, as fixed points (Ø14 F2: no longer read from GROUNDS, which are no grounds any more):
  // 05-30 (Husøy, Mefjorden), 05-25 (Gryllefjord) and 05-40 (Malangsgapet), and their mean latitude (the four points of GROUNDS 0-3, 69.528° N)
  const ref = FK.ref.map(c => lokI.get(c)).filter(l => l !== undefined);
  MIG.latRef = FK.latRef;
  const af = {};
  // the h table by main area (H1b R6): all landings per month (the most of any species, as NALL) and per species kg, landings and what
  // they would take at the national rate, smoothed with a quarter of each neighbouring month
  const HH = {}, hmo = a => { const b = new Float64Array(12); for (let m = 0; m < 12; m++) b[m] = a[m] + FK.mo * (a[(m + 11) % 12] + a[(m + 1) % 12]); return b; };
  for (const fs in D.sp) for (const [a, ms] of D.sp[fs].h){ const code = M.hom[a], hh = HH[code] || (HH[code] = {na:new Float64Array(12), sp:{}});
    for (let m = 0; m < 12; m++){ const c = ms[m]; let n = 0; for (let i = 2; i < c.length; i += 3) n += c[i]; if (n > hh.na[m]) hh.na[m] = n; } }
  for (const code in HH) HH[code].na = hmo(HH[code].na);
  for (const sp in FK_SP){
    const o = D.sp[FK_SP[sp]]; if (!o) continue;
    // what a landing of each gear × length group takes nationally (both tables)
    const E = new Float64Array(54 * 2);
    for (const tab of ['k', 'h']) for (const [, ms] of o[tab]) for (const c of ms) for (let i = 0; i < c.length; i += 3){ E[c[i] * 2] += c[i + 1]; E[c[i] * 2 + 1] += c[i + 2]; }
    for (const [a, ms] of o.h){ const hh = HH[M.hom[a]]; if (!hh) continue; const kg = new Float64Array(12), ex = new Float64Array(12), n = new Float64Array(12);
      for (let m = 0; m < 12; m++){ const c = ms[m]; for (let i = 0; i < c.length; i += 3){ kg[m] += c[i + 1]; n[m] += c[i + 2]; ex[m] += c[i + 2] * E[c[i] * 2] / Math.max(1, E[c[i] * 2 + 1]); } }
      hh.sp[sp] = {kg:hmo(kg), ex:hmo(ex), n:hmo(n)}; }
    const KG = new Float64Array(NL * 12), EX = new Float64Array(NL * 12), N = new Float64Array(NL * 12);
    for (const [a, ms] of o.k){ const l = map[a]; if (l < 0) continue; for (let m = 0; m < 12; m++){ const c = ms[m], j = l * 12 + m;
      for (let i = 0; i < c.length; i += 3){ KG[j] += c[i + 1]; N[j] += c[i + 2]; EX[j] += c[i + 2] * E[c[i] * 2] / Math.max(1, E[c[i] * 2 + 1]); } } }
    const SK = smooth(KG), SE = smooth(EX), SN = smooth(N);
    // the main area's figure per month, from the same smoothed sums
    const H = {}; for (let l = 0; l < NL; l++){ const h = H[hom[l]] || (H[hom[l]] = {kg:new Float64Array(12), ex:new Float64Array(12), n:new Float64Array(12), na:new Float64Array(12)});
      for (let m = 0; m < 12; m++){ const j = l * 12 + m; h.kg[m] += SK[j]; h.ex[m] += SE[j]; h.n[m] += SN[j]; h.na[m] += NA[j]; } }
    const idxOf = (kg, ex, n, na) => n > 0 && ex > 0 && na > 0 ? (kg / ex) * Math.min(1, n / na) : NaN;
    const idx = new Float64Array(NL * 12);
    for (let l = 0; l < NL; l++){ const h = H[hom[l]]; for (let m = 0; m < 12; m++){ const j = l * 12 + m, ih = idxOf(h.kg[m], h.ex[m], h.n[m], h.na[m]), il = idxOf(SK[j], SE[j], SN[j], NA[j]);
      const w = SN[j] / (SN[j] + FK.n0); idx[j] = isNaN(il) ? ih : isNaN(ih) ? il : w * il + (1 - w) * ih; } }
    // the coast's own figures end here: what is NaN now is the open sea, where only the ocean fleet fishes (H1b R6)
    const coastOnly = idx.slice();
    // (H1b R6, 05.11.2026) a main area with no figure from the coastal fleet (Bjørnøya 20, the snow crab's 24, 15 and 23, the east of the
    // Barents Sea 13, Shetland and the Faroes 31, Iceland and Greenland 61, west of Spitsbergen 21, the Russian zone 01, the Norwegian
    // Sea): the ocean fleet's notes there (the h table: 28 m and over, and the landings with no location), measured the same way, kilos
    // per landing against what that gear and length take nationally, times the share of the area's landings that had the species,
    // smoothed over the months only. It fills only what the coast left empty, so no figure along the coast changes.
    for (let l = 0; l < NL; l++){ const hh = HH[hom[l]]; if (!hh) continue; const g = hh.sp[sp]; if (!g) continue;
      for (let m = 0; m < 12; m++){ const j = l * 12 + m; if (!isNaN(idx[j])) continue; idx[j] = idxOf(g.kg[m], g.ex[m], g.n[m], hh.na[m]); } }
    // Senja's figure per month (the reference locations pooled)
    const R = new Float64Array(12); for (let m = 0; m < 12; m++){ let kg = 0, ex = 0, n = 0, na = 0; for (const l of ref){ const j = l * 12 + m; kg += SK[j]; ex += SE[j]; n += SN[j]; na += NA[j]; } R[m] = idxOf(kg, ex, n, na); }
    const A = new Float32Array(NL * 12).fill(NaN);
    if (sp === 'torsk'){
      // the resident cod: the location's summer level (June-September) against Senja's; the skrei: its excess January-May against Senja's
      const summer = (get) => { let s = 0, k = 0; for (let m = 5; m <= 8; m++){ const v = get(m); if (!isNaN(v)){ s += v; k++; } } return k ? s / k : NaN; };
      const rb = summer(m => R[m]); let rx = 0; for (let m = 0; m < FK.skreiM; m++) rx += Math.max(0, (R[m] || 0) - rb);
      const B = new Float32Array(NL).fill(NaN), X = new Float32Array(NL).fill(NaN);
      for (let l = 0; l < NL; l++){ const b = summer(m => idx[l * 12 + m]); if (isNaN(b)) continue; let x = 0; for (let m = 0; m < FK.skreiM; m++){ const v = idx[l * 12 + m]; if (!isNaN(v)) x += Math.max(0, v - b); }
        B[l] = clamp(b / rb, FK.lo, FK.hi); X[l] = clamp(x / rx, 0, FK.hi); }
      // the month by month table as for the other species (FK.torsk = 'data' uses it; tests/fasit.py measures it)
      let rs = 0, rk = 0; for (let m = 0; m < 12; m++) if (R[m] > 0){ rs += R[m]; rk++; } const rm = rk ? rs / rk : 0;
      if (rm > 0) for (let j = 0; j < NL * 12; j++) if (!isNaN(idx[j])) A[j] = clamp(idx[j] / rm, FK.lo, FK.hi * 2);
      af[sp] = {base:B, skrei:X, m:A}; FK.rb = rm > 0 ? rb / rm : 0;
    } else {
      if (FK.season === 'data'){
        // against Senja's mean over the year, and the old table divided out again (density() multiplies by av)
        let rs = 0, rk = 0; for (let m = 0; m < 12; m++) if (R[m] > 0){ rs += R[m]; rk++; } const rm = rk ? rs / rk : 0, av = SPECIES[sp].av;
        if (rm > 0) for (let j = 0; j < NL * 12; j++) if (!isNaN(idx[j])) A[j] = clamp(idx[j] / rm / (av[j % 12] || 1), FK.lo, FK.hi * 2);
      } else for (let j = 0; j < NL * 12; j++){ const r = R[j % 12]; if (!isNaN(idx[j]) && r > 0) A[j] = clamp(idx[j] / r, FK.lo, FK.hi); }
      // no Senja figure for the species (herring, mackerel, snow crab are not fished there): against the coast's mean instead
      if (!R.some(r => r > 0)){ let s = 0, k = 0; for (let j = 0; j < NL * 12; j++) if (!isNaN(coastOnly[j])){ s += coastOnly[j]; k++; } const mu = k ? s / k : 1;
        for (let j = 0; j < NL * 12; j++) A[j] = isNaN(idx[j]) ? NaN : clamp(idx[j] / mu, 0, FK.hi); }
      af[sp] = {m:A};
    }
  }
  FK.ms = typeof performance !== 'undefined' ? performance.now() - t0 : 0;
  return FK.af = af;
}
// the month weights of an hour, as seasonal() reads its tables (mid-month points, linear between them); mf is the month as a float
function fkMonth(H){ const d = gDate(H), mf = d.getUTCMonth() + (d.getUTCDate() - 1) / 31, i0 = Math.floor(mf - 0.5), f = mf - 0.5 - i0; return {i0:((i0 % 12) + 12) % 12, i1:(((i0 + 1) % 12) + 12) % 12, f, mf}; }
// the location's factor for the hour (NaN where the notes have nothing)
function fkAt(a, l, T){ const v0 = a[l * 12 + T.i0], v1 = a[l * 12 + T.i1]; if (v0 !== v0 || v1 !== v1) return v0 === v0 ? v0 : v1; return v0 * (1 - T.f) + v1 * T.f; }
// the skrei pulse at a latitude: the game's own curve, moved by the front (kept per whole day of shift for the hour, in denTime's T)
function skreiFront(lat, H, T){
  const d = Math.round(MIG.skreiShiftH(lat) / 24), c = T && T.skf, ck = lat < 62.6 ? 'g' + Math.round(lat * 10) : d; if (c && c[ck] !== undefined) return c[ck];
  // the spawning grounds go from Møre to Finnmark (HI): none south of Stad
  const v = seasonal(SPECIES.torsk.skrei, H + d * 24) * sstep(61.8, 62.6, lat); if (c) c[ck] = v; return v;
}
// the spring cod's pulse at a cell: the skrei front, and in Finnmark half of it with the capelin (MIG.lodde)
function skreiPulse(c, H, T){
  const lw = MIG.loddeW(c.lat, c.lon), f = skreiFront(c.lat, H, T); if (lw <= 0) return f;
  return f * (1 - lw) + lw * MIG.lodde(c.lat, c.lon, T && T.fk ? T.fk.mf : mfOfH(H));
}
// What density() puts where av was: the species' availability at a place (q from denPlace, q.c the cell) in the hour T (denTime), with
// the spawning stock (T[sp].av and .skrei carry stockF). The cell's location is looked up once per 2 km cell, the month once per hour.
// The cod by main area against the landing notes per vessel-day (05.11.2026, Jonas: «Ta finnmark først»): the location index from the
// notes (kilos per landing for its gear and length) gave Finnmark too little against Senja. The landing notes 2025-2026, cod with jig on
// boats under 11 m, median kilos per vessel-day against Senja (05, locations 20-39): West Finnmark (04) 1.74 / 2.07 / 2.03 in
// February / March / April, 1.81 in June-August and 1.12 in October-November; East Finnmark (03) 1.23 / 1.54 / 1.79, 2.55 and 2.48.
// The game gave 1.12 / 1.16 and 0.62 / 0.76 in February and March. [the resident cod, the skrei] per main area; elsewhere 1
const COD_AREA = {'04':[1.1, 1.9], '03':[1.4, 2.2]};
// AR4 (steg 177, 30.11.2026; Jonas: «Ja, kjør justering», «Fiks også dette»): the level of a species in a main area by month against
// the landing notes 2024-2025 (fiske.json: the jig on boats under 11 m, kilos per landing against Senja, locations 05-20 to 05-39),
// where the location's own index (from every gear's landings) had drifted from what a jig boat gets. A factor per month, read between
// the mid-months as the season tables, laid on the notes' level before it is shared between the resident cod and the skrei:
//   cod, Vestfjorden and Lofoten's inner side (00): the notes 0.46 in January-March (1 078 landings) and 1.09 in April-June (226), the
//     game at its best places 0.30 and 1.39: up in the winter, down in the spring
//   cod, Helgeland (06): the notes 0.45 and 1.22 (161 and 38 landings), the game 0.18 and 0.62: up, but less than the notes ask for,
//     with so few landings to measure against
//   saithe, 00: the nets' and the seine's winter saithe had lifted the index to 3.0 times Senja's in January-March, where the jig's is
//     0.99 (305 landings); April-June 0.53 against the game's 0.89 (481); the autumn 1.45 against 0.88 (138), held at 1.3
const AREA_MON = {torsk:{'00':[1.5, 1.5, 1.5, 0.8, 0.8, 0.8, 1, 1, 1, 1, 1, 1], '06':[2.0, 2.0, 2.0, 1.6, 1.6, 1.6, 1, 1, 1, 1, 1, 1]},
  sei:{'00':[0.35, 0.35, 0.35, 0.6, 0.6, 0.6, 1, 1, 1, 1.3, 1.3, 1.3]},
  // mackerel, the Skagerrak (09; MK1, steg 178, 01.12.2026): the notes' jig landings there are small, 150-200 kg on boats under 11 m in
  // June-September (304 a year) against 1 556-1 961 in Rogaland, where the game's mackerel stood three quarters as thick as in Rogaland.
  // 0.2 leaves the south coast 25-35 kg an hour with the harp, a day of 200-280 kg against the notes' 150-200 (0.3 gave 1.6-2.4 times
  // the notes, the independent control), with the many small landings in «blandet» too
  // and Western Norway (28): the notes' jig landings there are the biggest, 3 857 kg in August, 2 436 in September and 2 120 in October
  // (boats under 11 m, 28, 47 and 5 landings), where the game gave about half of that over a day: 1.5
  makrell:{'09':[0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2, 0.2], '28':[1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5, 1.5]}};
function areaMon(sp, l, fk){ const A = AREA_MON[sp], a = A && l >= 0 ? A[RU.lok[l].c.slice(0, 2)] : null; return a ? a[fk.i0] * (1 - fk.f) + a[fk.i1] * fk.f : 1; }
function fkAvail(sp, q, T){
  const t = T[sp], c = q.c, l = c.l, F = FK.af ? FK.af[sp] : fkBuild() && FK.af[sp];
  if (sp === 'torsk' && FK.torsk === 'data' && F && F.m && l >= 0){
    // The cod's level in the location and month is the notes' (against Senja's mean over the year). Within the month it is shared
    // between the resident coastal cod (the location's summer level, base) and the skrei (what is over it), and the skrei part moves
    // with the front and the capelin day by day (the pulse against its mean over the month, so the month's level stays the notes'),
    // stands thicker on the skrei spots (skreiSpot against a mean of about 0.6), and thins with what the fleet has taken (skreiLeft)
    // and follows the spawning stock (stockF); the coastal cod follows its own stock (kystF).
    let v = fkAt(F.m, l, T.fk); if (v !== v) v = 1; v *= areaMon('torsk', l, T.fk);
    const bl = F.base[l] === F.base[l] ? F.base[l] * (FK.rb || 0) : v, res = Math.min(v, bl), sk = v - res;
    if (q.skr < 0) q.skr = skreiSpot(q.p, q.d, q.E);
    if (T.skl === undefined) T.skl = skreiLeft(T.H);
    const kk = T.kf || (T.kf = {}), kl = Math.round(c.lat * 5), kf = kk[kl] !== undefined ? kk[kl] : (kk[kl] = kystF(c.lat, T.H));
    let rel = 1; if (sk > 0){ const pm = T.pm || (T.pm = {}); let mean = pm[kl]; if (mean === undefined){ const d0 = gDate(T.H), y = d0.getUTCFullYear(), mo = d0.getUTCMonth(); mean = 0;
        for (const day of [3, 10, 17, 24]) mean += skreiPulse(c, (Date.UTC(y, mo, day, 12) - EPOCH) / 3.6e6) / 4; pm[kl] = mean; }
      rel = clamp(skreiPulse(c, T.H, T) / Math.max(0.05, mean), 0, 3); }
    const f = t.av / (t.sf || 1);   // the table av is flat for cod, the stock is put on below
    const ca = COD_AREA[RU.lok[l].c.slice(0, 2)];
    return f * (res * kf * (ca ? ca[0] : 1) + sk * rel * clamp((0.4 + q.skr) / 1.0, 0, 1.6) * T.skl * (t.sf || 1) * (ca ? ca[1] : 1));
  }
  if (sp === 'torsk'){
    if (q.skr < 0) q.skr = skreiSpot(q.p, q.d, q.E);
    const b = F && l >= 0 && F.base[l] === F.base[l] ? F.base[l] : 1, x = F && l >= 0 && F.skrei[l] === F.skrei[l] ? F.skrei[l] : 1;
    // the skrei is one body of fish: what the fleet has taken of it so far this season is not there further along (skreiLeft, 03g-trykk.js)
    if (T.skl === undefined) T.skl = skreiLeft(T.H);
    // the resident coastal cod is not the Northeast Arctic cod: it does not follow that stock's spawners (stockF), only the skrei does
    // the coastal cod's own stock year by year (ICES: north of 67° N and 62-67° N; kystF in 03d-quota.js), kept for the hour per latitude
    const kk = T.kf || (T.kf = {}), kl = Math.round(c.lat * 5), kf = kk[kl] !== undefined ? kk[kl] : (kk[kl] = kystF(c.lat, T.H));
    return t.av / (t.sf || 1) * b * kf + skreiPulse(c, T.H, T) * t.sf * q.skr * x * T.skl;
  }
  if (sp === 'snokrabbe') return t.av * snoArea(q.p, T.H);   // (H3a: the notes by location and month, 10d-snokrabbe.js)
  let v = F && l >= 0 ? fkAt(F.m, l, T.fk) : NaN;
  const mig = MIG[sp];
  if (sp === 'sei'){ if (v !== v) v = mig(c.lat, c.lon, T.fk.mf) / mig(MIG.latRef, 17, T.fk.mf);
    else v *= areaMon('sei', l, T.fk); }
  else if (mig){ v = (v === v ? v : 1) * mig(c.lat, c.lon, T.fk.mf); if (AREA_MON[sp]) v *= areaMon(sp, l, T.fk); }
  return t.av * (v === v ? v : 1);
}
// The same for any point and hour, outside density() (the tests, the guide, the fleet pressure of B3)
function areaF(sp, p, H){
  const T = {H, fk:fkMonth(H), skf:{}}, s = SPECIES[sp];
  T[sp] = {av:seasonal(s.av, H), sf:1};
  return fkAvail(sp, {p, d:depthF(p), E:exposure(p), skr:-1, c:lokOfCell(p)}, T);
}
// the share of the cod at a point and hour that is skrei (the bigger spawning fish, sampleFish)
function skreiShare(p, H){
  const c = lokOfCell(p), F = fkBuild() && FK.af.torsk, l = c.l;
  const b = F && l >= 0 && F.base[l] === F.base[l] ? F.base[l] : 1, x = F && l >= 0 && F.skrei[l] === F.skrei[l] ? F.skrei[l] : 1;
  const k = seasonal(SPECIES.torsk.av, H) * b, sk = skreiPulse(c, H) * skreiSpot(p) * x; return sk / (k + sk + 1e-9);
}
// How much skrei is passing through a 2 km stock cell (gridKey of S.stock) at an hour, 0-1: the spring pulse at the cell against its top,
// times how much skrei the location has in the notes. A fished cell on the skrei's way fills faster while it passes (stockHour).
function skreiFlow(K, H){
  const F = fkBuild() && FK.af.torsk; if (!F) return 0;
  const c = lokOfCell({x:(gridKeyX(K) + 0.5) * 2, y:(gridKeyY(K) + 0.5) * 2}), l = c.l; if (l < 0) return 0;
  const x = F.skrei[l] === F.skrei[l] ? Math.min(1, F.skrei[l]) : 0; if (x <= 0) return 0;
  return x * clamp(skreiPulse(c, H) / 2.5, 0, 1);
}

// ---- the sea's warmth: the fish go deeper when the surface is warmer than they like (B4, 02.11.2026) ----
// The cod keeps best to water of 0-10 °C on the coast, in the fjords and on the banks (Svein Sundby, Bergen University, 2012), and HI
// notes that the coastal cod of the Skagerrak lives in the warm end of what it likes and is stressed by small rises, and gets through
// a warm summer surface by keeping deeper. The upper limit per species (°C): cod and haddock 10 (that source), saithe 12, pollack 14,
// halibut 10 (estimates); over it the preferred depth goes 12 % deeper per degree, at most twice as deep (an estimate). The surface
// temperature is seaTemp (Senja's year moved by the marine API's monthly means at the place), kept per 2 km cell and hour.
const TWARM = {torsk:10, hyse:10, sei:12, lyr:14, kveite:10};
function tempDepthK(sp, c, H){
  const tw = TWARM[sp]; if (!tw || !c) return 1;
  const h = Math.floor(H); if (c.sH !== h){ c.sH = h; c.sst = seaTemp(h + 0.5, {x:c.cx, y:c.cy}); }
  return c.sst > tw ? Math.min(2, 1 + 0.12 * (c.sst - tw)) : 1;
}
