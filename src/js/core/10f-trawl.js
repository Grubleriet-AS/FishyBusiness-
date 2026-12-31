// ===== THE BOTTOM TRAWL (H4a of docs/planer/havsteget-h4-tral.md, steg 32a, 23.12.2026) =====
// The freezer trawler (VESSELS trawl) shoots her trawl where she lies, tows it in a straight line to the place tapped on the chart and
// hauls it there, minute by minute on the world's clock (05-vessels.js fish). The gear is the ship's own, as the autoline is: one
// large-mesh bottom trawl of 130 mm with a sorting grid (V1 A). Three parts: what the law says of a place (trwRules, asked by rulesAt with gear
// 'tral'), the fish on the grounds, and the tow; the quotas year by year are in 03d-quota.js (HAVREG, HAVVES). The boat is locked (lock), so a tow is started only by the tests
// and the administrators until the factory and the landing are in (H4b, steg 32b).
//
// ---- THE LAW OF A PLACE ----
// Read word for word 23.12.2026: høstingsforskriften as amended by J-240-2026 (§§ 4, 12, 15, 39-41, 49, 51, 56, 58, 62),
// havressurslova § 20 (no trawling inside the territorial limit off the mainland), J-61-2019 (bottom gear deeper than 1 000 m, corals and
// sponges), J-78-2023 (the coral reefs), J-44-2026 and J-233-2026 (beaked redfish 2026 and 2027).
// Left out: § 16 (the depths inside the baseline) can never decide for a large-mesh trawl, which § 20 and § 62 keep outside 6 nm.
const TRL_J61 = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-61-2019', TRL_J78 = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-78-2023', TRL_HAV = 'https://lovdata.no/lov/2008-06-06-37/§20';
const trlDM = s => s.split(' ').map(x => { const [a, b] = x.split('/'); return [+a.slice(0, 2) + +a.slice(2) / 60, +b.slice(0, 2) + +b.slice(2) / 60]; });   // 'DDmm.mm/DDmm.mm …' (north/east, degrees and minutes) to [lat, lon]
// § 56 a and b. a: «fra 20. oktober til og med 20. mars»; its first and last points lie on the territorial limit, which
// closes it, so two points on land are added here (§ 20 holds inside the limit).
// b: vessels over 35 m, all year. Both are bans on trawling
const TRL_56 = {
  a:{per:[1020, 320], no:'Jennegga–Malangsgrunnen', ll:[[68 + 50 / 60, 13 + 50 / 60], [69 + 9 / 60, 13 + 37 / 60], [69 + 33 / 60, 15 + 32 / 60], [70, 16 + 28 / 60], [70, 17 + 28 / 60], [69.5, 18], [68.7, 15]]},
  b:{over:35, no:'Storegga', ll:[[63, 5.25], [63, 4 + 53 / 60], [63.45, 5.4], [63.45, 5.8]]}};
// The coral reefs (J-78-2023). lev 3: closed to gear that is towed and may touch the bottom; 4: also to nets, lines and pots; 5: also to
// all hook gear
const TRL_REV = [
  [3, 'Sotbakken', '7047.17/1829.29 7045.90/1847.15 7040.92/1840.51 7039.88/1827.82 7044.56/1819.20'],
  [3, 'Fugløyrevene', '7020.23/2027.81 7018.55/2029.41 7017.73/2033.71 7018.52/2037.70 7021.79/2045.00 7022.34/2042.26'],
  [3, 'Røstrevet', '6736.2/0932.9 6733.8/0940.2 6717.3/0857.1 6719.8/0849.5'],
  [3, 'Trænarevet', '6701.20/1046.20 6701.20/1121.00 6651.60/1119.80 6651.60/1046.20'],
  [3, 'Iverryggen', '6455.0/0902.0 6455.0/0930.0 6510.0/0930.0 6510.0/0920.0 6506.0/0908.0'],
  [3, 'Sularevet', '6418.0/0753.0 6410.5/0817.0 6352.5/0751.5 6356.0/0740.0 6409.5/0740.0'],
  [3, 'Storneset', '6343.68/0534.26 6345.63/0549.91 6335.29/0549.08'],
  [3, 'Breisunddjupet', '6237.80/0507.20 6239.11/0513.66 6238.27/0512.38 6237.84/0511.12 6237.10/0510.63 6236.51/0511.51 6235.10/0513.00 6233.40/0516.60 6232.40/0521.60 6231.20/0519.50 6230.00/0513.80 6233.27/0511.80'],
  [3, 'Aktivneset', '6232.23/0318.30 6237.69/0320.42 6241.07/0337.11 6235.52/0347.01 6234.87/0346.08 6234.62/0344.68 6234.55/0342.13 6234.11/0340.09 6232.46/0337.12 6230.47/0336.28 6228.19/0330.62'],
  [4, 'Korallen', '7056.40/2211.48 7055.80/2213.80 7054.90/2211.40 7055.38/2209.30'],
  [4, 'Hola', '6902.04/1415.54 6852.38/1433.42 6851.36/1430.00 6852.98/1420.88 6859.58/1409.54'],
  [4, 'Midtsundrevet', '5923.13/0602.23 5923.37/0602.47 5923.33/0602.66 5923.10/0602.45'],
  [4, 'Fjellknausene', '5904.62/1043.82 5904.71/1044.28 5904.23/1044.81 5903.48/1044.76 5903.48/1043.90 5903.10/1043.95'],
  [4, 'Tisler', '5900.15/1057.20 5859.70/1057.20 5859.25/1059.10 5859.85/1059.10'],
  [4, 'Rauerfjorden', '5915.24/1042.23 5915.24/1043.46 5913.67/1043.78 5912.73/1044.16 5912.38/1042.73 5912.76/1042.30'],
  [4, 'Søndre Søster', '5906.15/1047.44 5906.15/1048.23 5905.54/1048.17 5905.53/1047.50 5905.66/1047.55 5905.84/1047.43'],
  [5, 'Straumsneset', '5956.52/0527.90 5956.62/0528.19 5956.30/0528.87 5956.17/0528.64'],
  [5, 'Nakken', '5949.87/0533.14 5950.11/0533.79 5949.75/0533.95 5949.62/0533.48']];
// Beaked redfish with bottom trawl in Norway's economic zone north of 65° 20′ N, north and west of these lines (J-44-2026 and J-233-2026,
// the same areas both years; drawn here as polygons closed far out, the sea outside the zone being ruSea's to tell). vaar: before the closed
// season; host: from 10 May; boks: the box that opens on 1 July
const TRL_SNA = {
  vaar:[[76, 17.5], [72, 17.5], [72, 14 + 40 / 60], [71.75, 14.75], [71, 16.8], [70 + 27.81 / 60, 16 + 53 / 60], [68, 9.4], [67 + 10 / 60, 8 + 35 / 60], [67, 8.3], [66 + 50 / 60, 8.15], [66.5, 6 + 59 / 60], [66.35, 6 + 44 / 60], [65 + 43 / 60, 6], [65 + 20 / 60, 6], [65 + 20 / 60, -5], [76, -5]],
  host:[[76, 24], [73, 23], [73, 17.5], [72, 17.5], [72, 14 + 40 / 60], [71.75, 14.75], [71, 16.8], [70 + 27.81 / 60, 16 + 53 / 60], [68, 9.4], [67 + 10 / 60, 8 + 35 / 60], [67, 8.3], [66 + 50 / 60, 8.15], [66.5, 6 + 59 / 60], [66.35, 6 + 44 / 60], [65 + 43 / 60, 6], [65 + 20 / 60, 6], [65 + 20 / 60, -5], [76, -5]],
  boks:[[72, 17.5], [72, 14 + 40 / 60], [71.75, 14.75], [71, 16.8], [70 + 27.81 / 60, 16 + 53 / 60], [70 + 40 / 60, 17.5]]};
// a polygon in the grid with its box, a point every 25 km along the sides (a parallel is no straight line in the grid), made when it is first asked for
const TRL_P = {};
function trlIn(k, ll, p){
  let g = TRL_P[k]; if (!g){ const r = [], L = typeof ll === 'string' ? trlDM(ll) : ll; L.forEach((a, i) => { const b = L[(i + 1) % L.length], n = Math.max(1, Math.ceil(Math.max(Math.abs(a[0] - b[0]) * 111, Math.abs(a[1] - b[1]) * 45) / 25)); for (let j = 0; j < n; j++){ const q = P(a[0] + (b[0] - a[0]) * j / n, a[1] + (b[1] - a[1]) * j / n); r.push(q.x, q.y); } });
    let bb = [1e9, 1e9, -1e9, -1e9]; for (let i = 0; i < r.length; i += 2) bb = [Math.min(bb[0], r[i]), Math.min(bb[1], r[i + 1]), Math.max(bb[2], r[i]), Math.max(bb[3], r[i + 1])]; g = TRL_P[k] = {r, bb}; }
  return p.x >= g.bb[0] && p.x <= g.bb[2] && p.y >= g.bb[1] && p.y <= g.bb[3] && ruPip([g.r], p.x, p.y);
}
// the reef a gear may not be used on at p, or null
const trlRevLev = gear => gear === 'tral' || gear === 'snurrevad' ? 3 : gear === 'line' || gear === 'garn' || gear === 'teiner' ? 4 : 5;
function trlReef(p, gear){ const lev = trlRevLev(gear); for (const R of TRL_REV) if (R[0] >= lev && trlIn(R[1], R[2], p)) return R; return null; }
// the distance (km) from p to the nearest reef's edge, 0 on one, at most far
function trlReefKm(p, far = 30){ let m = far; for (const R of TRL_REV){ if (trlIn(R[1], R[2], p)) return 0; const g = TRL_P[R[1]]; if (p.x < g.bb[0] - m || p.x > g.bb[2] + m || p.y < g.bb[1] - m || p.y > g.bb[3] + m) continue; for (let i = 0; i < g.r.length; i += 2){ const j = (i + 2) % g.r.length; m = Math.min(m, segDist(p, {x:g.r[i], y:g.r[i + 1]}, {x:g.r[j], y:g.r[j + 1]})); } } return m; }
// the beaked redfish: 'direkte' where and when the bottom trawl may fish it, else 'bifangst'. The closed season is 1 March – 9 May in 2026
// (J-44-2026) and 10 February – 9 May from 2027 (J-233-2026, held after it)
const TRL_SNASTOPP = y => [y <= 2026 ? 301 : 210, 509];
function trlSna(p, H){
  const md = ruMD(H), st = TRL_SNASTOPP(yearH(H)); if (ruSea(p) !== 'no' || ruIn2(md, st[0], st[1])) return 'bifangst';
  if (md < st[0]) return trlIn('vaar', TRL_SNA.vaar, p) ? 'direkte' : 'bifangst';
  return trlIn('host', TRL_SNA.host, p) || (md >= 701 && trlIn('boks', TRL_SNA.boks, p)) ? 'direkte' : 'bifangst';
}
// its share of a haul as bycatch, by weight: 20 % with a large-mesh trawl, 10 % inside 12 nm
const trlSnaBy = p => blNm(p) < 12 ? 0.1 : 0.2;
// what the trawl may do at p, given to rulesAt's add. q as rulesAt has it, bt the vessel's gross tonnage (VESSELS bt; unknown: over 1 200)
function trwRules(q, c, add){
  const {p, H, md, nm, inBL, n62, ll, len, sp, sea} = c, bt = q.bt || 1e9, land = !['sv', 'svt', 'jm', 'jmt'].includes(sea);
  if (land && (nm < 12 || inBL)){
    if (nm >= 6 && !inBL && bt <= 1200) add('ok', 'trl62', 'Mellom 6 og 12 nm er stormasket bunntrål lov for fartøy på inntil 1 200 bruttotonn. Fangsten skal i land i Norge, og ikke som filet.', 'Between 6 and 12 nm large-mesh bottom trawl is allowed for vessels of up to 1,200 gross tonnage. The catch must be landed in Norway, and not as fillets.', 'Høstingsforskriften § 62', RU_HF);
    else add('no', 'trl12', 'Tråling er forbudt innenfor 12 nautiske mil fra grunnlinjen.' + (nm >= 6 && !inBL ? ' Mellom 6 og 12 nm er stormasket trål bare lov for fartøy på inntil 1 200 bruttotonn' + (q.bt ? ', og båten er på ' + fmtC(q.bt) : '') + '.' : ''), 'Trawling is banned within 12 nautical miles of the baseline.' + (nm >= 6 && !inBL ? ' Between 6 and 12 nm large-mesh trawl is only allowed for vessels of up to 1,200 gross tonnage' + (q.bt ? ', and the boat is of ' + fmtC(q.bt) : '') + '.' : ''), 'Havressurslova § 20, høstingsforskriften § 62', TRL_HAV, true); }
  if (!n62 && land) add('no', 'trl62s', 'Trålernes kvoter i spillet gjelder nord for 62° N. Reglene for trålfisket sør for det er ikke lagt inn, så spillet stenger det her.', 'The trawlers\' quotas in the game hold north of 62° N. The rules for trawling south of it are not in, so the game closes it here.', 'J-254-2026 § 1', 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-254-2026', true);
  const A = TRL_56.a, B = TRL_56.b;
  if (ruIn2(md, A.per[0], A.per[1]) && trlIn('56a', A.ll, p)) add('no', 'trl56a', 'Trålforbud fra Jennegga til Malangsgrunnen 20. oktober–20. mars.', 'Trawling is banned from Jennegga to Malangsgrunnen from 20 October to 20 March.', 'Høstingsforskriften § 56 a', RU_HF, true);
  if (len > B.over && trlIn('56b', B.ll, p)) add('no', 'trl56b', 'Fartøy over 35 m kan ikke tråle i dette området på Storegga, hele året.', 'Vessels over 35 m may not trawl in this area on Storegga, all year.', 'Høstingsforskriften § 56 b', RU_HF, true);
  if (sp === 'uer' || sp === 'breiflabb') add('no', 'trl15', (sp === 'uer' ? 'Vanlig uer' : 'Breiflabb') + ' kan ikke fiskes med trål, bare tas som bifangst.', (sp === 'uer' ? 'Golden redfish' : 'Anglerfish') + ' may not be fished with trawl, only taken as bycatch.', 'Høstingsforskriften ' + (sp === 'uer' ? '§§ 15 og 39' : '§§ 15 og 41'), RU_HF);
  if ((!sp || sp === 'snabeluer') && sea === 'no' && n62 && nm >= 12){ const dir = trlSna(p, H) === 'direkte', y = yearH(H), ref = y <= 2026 ? 'J-44-2026' : 'J-233-2026', url = RU_FD + ref.toLowerCase();
    if (dir) add('ok', 'trlsna', 'Snabeluer kan fiskes med bunntrål her nå. Fartøykvoten er ' + fmtC(havVesT('snabeluer', H)) + ' tonn.', 'Beaked redfish may be fished with bottom trawl here now. The vessel quota is ' + fmtC(havVesT('snabeluer', H)) + ' tonnes.', ref, url);
    else if (sp) add('no', 'trlsnab', 'Snabeluer er bare lov som bifangst her nå, høyst 20 % av hver fangst.', 'Beaked redfish is only allowed as bycatch here now, at most 20% of each catch.', ref, url); }
}

// ---- THE FISH ON THE GROUNDS ----
// Kilos an hour of towing by species, main area, month, depth and statistical location (src/data/tral.json), from 45 470 hauls of
// Norwegian trawlers of 28 m and over in 2024-2026, looked up on the game's own chart (tools/kalibrering/tral_tabell.py). The coast's
// density (denSp) is not used: it is set by the coastal boats' landings and does not know where the trawlers find fish (rank correlation with their
// hauls: cod 0.38, haddock -0.06, saithe 0.54). On top of the table come the game's own patches of fish (hotspot and school, so the
// sounder and the chart hold for the trawl too), the stock from year to year (stockF), what the players have fished down (stockDev), and the draws.
// What the grid lets out is in the numbers already: the hauls and the landing notes are what came aboard. sz is the size of the fish on the
// ground by area and quarter and sel the grid's hold on them (sedler_tral.py), so the share under the minimum size is worked out and not set.
let TRW_T = null; onCoast(D => { TRW_T = D.tral; });
const TRW_D = {d:undefined, sz:new Map()};
function trwTab(){ if (TRW_D.d !== undefined) return TRW_D.d; try { TRW_D.d = typeof TRW_T === 'string' ? JSON.parse(TRW_T) : false; } catch (e){ TRW_D.d = false; } return TRW_D.d; }
// The numbers of the tow. Measured in the electronic logbooks (steg 32a; the plan, chapter 2b): 55-65 m tow five hours at a time, 61 minutes pass
// from one tow ends to the next begins on the same ground, and 99 hauls of 100 are under 34 tonnes. How the hour is split between shooting, hauling and the bag is
// assumed: 2.5 m of warp for each metre of depth, out at 100 m a minute and in at 80
const TRW = {kn:3.8, hand:4.2, slow:1.5,   // the towing speed, the most she makes with the trawl out by hand, and where the trawl no longer stands open (knots)
  skyt:[12, 40], hal:[15, 32], sekk:[5, 3000],   // minutes: so many, and one more for each 40 or 32 m of depth, and for each 3 000 kg
  step:10, max:600, crew:4,   // the catch is reckoned every so many minutes; the longest tow, minutes; the fewest hands
  len:[1.5, 30], minD:50, deep:1000, steep:0.2, seg:0.5, rule:0.25, keep:0.2,   // the line: the least and the most to tow (nm), the depths (m), the steepest over 500 m, and how close the bottom and the rules are asked (km)
  full:34000,   // the bag's sensors: hauled when so much is in it, kg
  // litres an hour. The profitability survey 2024 (group 006) has 9.7 m³ a day at sea and the logbooks 14 hours of towing: 520 while she tows and the rest at the others' and steaming (assumed; the trip's fuel is set in H4b)
  lph:{skyt:400, slep:520, hal:450, sekk:250},
  // q scales the table to the catch a day (tools/kalibrering/tral_fangst.mjs), spot the mean of the patches where the real hauls lay. nt: day and night
  // against the mean (the saithe and the beaked redfish rise at night; no difference was found for the others). sd: the spread of the whole haul, of each species in
  // it, and of a species from day to day within 10 km; sz the spread of the middle fish from ground to ground (40 km) and month to month
  q:1.07, spot:0.74, nt:{sei:[1.07, 0.92], snabeluer:[1.25, 0.6]}, sd:[0.5, 0.5, 0.5], sz:0.35, skill:0.05,
  // the trawl catches the bottom: the chance in each step, on even ground and for each 0.1 of slope: 0.91 % of the real vessels' hauls along
  // the game's own chart, where the logbooks have a gear problem in 0.81 % (2024-2026). How it follows the slope, and dor, the share of
  // them where a door is bent, are assumed. Minutes to mend without and with a spare aboard (EQUIP reservetral, reservedorer): after a torn
  // trawl the logbooks have 109 minutes to the next haul in the middle and nine hours in the slowest tenth, 80 minutes after any other
  hekt:[0.0002, 0.004], dor:0.2, bot:{reservetral:[480, 90], reservedorer:[300, 45]},
  // corals over 30 kg and sponges over 400 kg (J-61-2019): the chance in a step within 1 km of a reef, within 5 km, and elsewhere. Hardly
  // ever: the Norwegian bottom trawlers logged sponges seven times and corals once in 2024-2026, 93 kg in all and none over the limits
  vme:[0.005, 0.0005, 0.00001], vmeNm:2,
  next:{skyt:'slep', slep:'hal', hal:'sekk'}};
const trwZ = s => { const n = hashStr(s); return gauss(hash(n), hash(n + 1)); }, trwE = (sd, z) => Math.exp(sd * (z - sd / 2));
// what the catch asks of a place: the water and the patches (denPlace), the main area, the location, and how much of it is night
function trwPlace(p, H){ const q = denPlace(p); if (!q) return {p, q:null}; const c = q.c; return {p, q, a:ruHom(p) || 'x', l:c.l >= 0 && RU.lok[c.l] ? RU.lok[c.l].c : null, nt:cellNight(c, H).nt, T:denTime(H)}; }
// kilos an hour of a species at a place, before the draws
function trwRate(sp, P, H){
  const D = trwTab(), R = D && D.sp[sp]; if (!R || !P.q) return 0;
  const g = D.d, x = clamp(P.q.d, g[0], g[g.length - 1]); let j = 0; while (j < g.length - 2 && g[j + 1] <= x) j++; const u = (x - g[j]) / (g[j + 1] - g[j]);
  let v = seasonal(R.b[P.a] || R.b.x, H) * (R.g[j] * (1 - u) + R.g[j + 1] * u) * (P.l != null && R.l[P.l] != null ? R.l[P.l] : D.lok0); if (!(v > 0)) return 0;
  const n = TRW.nt[sp]; if (n) v *= n[0] + (n[1] - n[0]) * P.nt;
  return v * TRW.q * stockF(sp, H) * hotspot(sp, P.p, H, feltLiftP(sp, P.q, H, P.T)) / feltWl(P.q.c, sp, P.T) * school(sp, P.p, H) / TRW.spot * stockDev(P.p, sp) * (P.q.h || 1);
}
// the species that are at least half of what a tow takes at p (as tiMain, 05-vessels.js, has it for the coast's gear)
function trwMain(p, H){ const P = trwPlace(p, H), D = trwTab(); if (!D) return []; const own = Object.keys(D.sp).map(sp => [sp, trwRate(sp, P, H)]), all = own.reduce((a, x) => a + x[1], 0); return own.filter(x => all > 0 && x[1] / all >= TI.share).map(x => x[0]); }
// the sizes of a species in a haul at p: w the weights and c the share of the fish up to each, u the share under the minimum size, m the mean weight
function trwSize(sp, p, H){
  const D = trwTab(), g = gDate(H), mo = g.getUTCMonth(), a = ruHom(p) || 'x', min = minKgAt(sp, p), key = [sp, a, Math.floor(p.x / 40), Math.floor(p.y / 40), g.getUTCFullYear(), mo, min.toFixed(3)].join('|'); let r = TRW_D.sz.get(key); if (r) return r;
  const Z = D && D.sz && D.sz[sp], [m0, s] = Z ? (Z[a] || Z.x)[Math.floor(mo / 3)] : SPECIES[sp].size, m = m0 * Math.exp(TRW.sz * trwZ('sz' + key)), sel = Z && D.sel[sp], N = 90, w = [], c = []; let sum = 0, kg = 0, un = 0;
  for (let i = 0; i < N; i++){ const z = -3.2 + 6.4 * i / (N - 1), x = m * Math.exp(s * z), n = Math.exp(-z * z / 2) * (sel ? 1 / (1 + Math.exp(-2 * Math.log(3) / sel[1] * (netLen(x) - sel[0]))) : 1); sum += n; kg += n * x; if (x < min) un += n; w.push(x); c.push(sum); }
  r = {w, c:c.map(x => x / sum), u:un / sum, m:kg / sum}; if (TRW_D.sz.size > 400) TRW_D.sz.clear(); TRW_D.sz.set(key, r); return r;
}
function trwFish(Z, r){ const {w, c} = Z; let i = 0; while (i < c.length - 1 && c[i] < r) i++; const c0 = i ? c[i - 1] : 0, w0 = i ? w[i - 1] : w[0]; return Math.max(0.01, Math.round((w0 + (w[i] - w0) * (c[i] > c0 ? (r - c0) / (c[i] - c0) : 1)) * 100) / 100); }

// ---- THE TOW ----
// S.boat.slep is a tow under way, a state of its own on the boat (b.tow is the rescue boat's), and an edition that does not know it opens a save with it and
// goes on. It holds what a minute needs and nothing that can be worked out again:
//   st  'skyt' the trawl going out, 'slep' towing, 'hal' the warps coming in, 'sekk' the bag emptied;  f  how far that part has come, 0-1
//   a, b  where she began and the place tapped, where she hauls;  t0  the minute she began;  d  the depth, m;  p  where she was last minute
//   s  where the trawl came to the bottom;  u  minutes towed, km the way over the ground, cm and cu the minutes and the fishing minutes since the catch was last reckoned
//   kg {species: kg} in the bag;  ti  the species on purpose over their quota;  why, r  why it was hauled and the rule's words;  hk  'net' or 'dor'
//   torn;  vme  corals or sponges in it;  hd  the wheel is the player's;  from 'sekk': tot the bag's sum, lot the fish each draw stands for, out what is out of it, rel fish let go
const trwDeck = b => !!(b && b.slep && b.slep.st !== 'slep');   // the hands are needed on deck: shooting, hauling and the bag, not while she tows
const trwHelm = b => !!(b && b.slep && b.slep.st === 'slep' && b.status === 'fishing');   // she tows by herself: the wheel may be taken (16-helm.js)
const trwCap = b => b && b.slep ? TRW.hand * KN_MS : Infinity;   // the most she makes through the water with the trawl out, m/s (16b-dyn.js dynHelm)
const trwName = sp => [SPECIES[sp].no.toLowerCase(), SPECIES[sp].en.toLowerCase()];
const trwNm = (a, b) => dist(a, b) / gridScale(a) / NM;
function trwMin(k, st){ const d = k.d || 0; return st === 'skyt' ? TRW.skyt[0] + d / TRW.skyt[1] : st === 'hal' ? TRW.hal[0] + d / TRW.hal[1] : TRW.sekk[0] + (k.tot != null ? k.tot : Object.values(k.kg || {}).reduce((a, x) => a + x, 0)) / TRW.sekk[1]; }
// minutes left at an even pace, by hand of the hauling alone
function trwLeft(k){
  let m = k.st === 'sekk' ? 0 : trwMin(k, 'sekk'); if (k.st !== 'slep') m += trwMin(k, k.st) * (1 - k.f); if (k.st === 'skyt' || k.st === 'slep'){ m += trwMin(k, 'hal'); if (!k.hd) m += Math.max(0, trwNm(k.p, k.b) / TRW.kn * 60 - (k.st === 'skyt' ? trwMin(k, 'skyt') * (1 - k.f) : 0)); }
  return m;
}
// the reasons a line from a to b cannot be towed, [{k, no, en, p, ref, url}], the first the one to say; [] when it can. q: {H, len, bt, hav} of the
// vessel (hers when not given); on: she is towing already, so the least length is not asked. The place is asked at the hour she will be there, and the
// end again when the trawl will be up
function trwCheck(a, b, q = {}){
  const H = q.H == null ? S.t / 60 : q.H, L = trwNm(a, b), out = [], add = (k, p, no, en, x) => { if (!out.some(o => o.k === k)) out.push(Object.assign({k, p:{x:p.x, y:p.y}, no, en}, x)); }, km = dist(a, b), at = u => ({x:a.x + (b.x - a.x) * u, y:a.y + (b.y - a.y) * u});
  const n = Math.max(1, Math.ceil(km / TRW.rule)), m = Math.max(1, Math.round(TRW.seg / TRW.rule)), nmT = x => ruF1(x);
  if (L > TRW.len[1] + 1.5) return [{k:'langt', p:{...b}, no:'For langt: ' + nmT(L) + ' nautiske mil. Et slep kan være høyst ' + TRW.len[1] + '.', en:'Too long: ' + L.toFixed(1) + ' nautical miles. A tow can be at most ' + TRW.len[1] + '.'}];
  let ok = true; for (let i = 0; i <= n; i += m) if (!mapReadyAt(at(i / n), 0.5)){ ok = false; mapNeed(at(i / n), 0.5).catch(() => {}); }
  if (!ok) return [{k:'kart', p:{...a}, no:'Kartet er ikke lastet langs slepet ennå. Prøv igjen om litt.', en:'The chart is not loaded along the tow yet. Try again in a moment.'}];
  // the bottom, every 500 m
  let d0 = null, dA = 0; const D = {min:1e9, max:0, st:0};
  for (let i = 0; i <= n; i += Math.min(m, Math.max(1, n - i))){ const p = at(i / n); if (isLand(p)){ add('land', p, 'Slepet går over land.', 'The tow goes over land.'); break; }
    const d = depthF(p); if (!i) dA = d; if (d < D.min){ D.min = d; D.minP = p; } if (d > D.max){ D.max = d; D.maxP = p; } if (d0 != null){ const s = Math.abs(d - d0[0]) / 1000 / Math.max(0.05, dist(p, d0[1])); if (s > D.st){ D.st = s; D.stP = p; } } d0 = [d, p]; }
  if (!out.length && !legClear(a, b)) add('land', at(0.5), 'Slepet går over land.', 'The tow goes over land.');
  if (!q.on){ const ut = (TRW.skyt[0] + dA / TRW.skyt[1]) * TRW.kn / 60, need = ut + TRW.len[0]; if (L < need) add('kort', b, 'For kort: ' + nmT(L) + ' nautiske mil. På ' + Math.round(dA) + ' m dybde må slepet være minst ' + nmT(need) + ', for trålen er ikke på bunnen før etter ' + nmT(ut) + '.', 'Too short: ' + L.toFixed(1) + ' nautical miles. At ' + Math.round(dA) + ' m the tow must be at least ' + need.toFixed(1) + ', for the trawl is not on the bottom until after ' + ut.toFixed(1) + '.'); }
  if (D.min < TRW.minD) add('grunt', D.minP, 'For grunt for trålen: ' + Math.round(D.min) + ' m på det grunneste. Det må være minst ' + TRW.minD + ' m.', 'Too shallow for the trawl: ' + Math.round(D.min) + ' m at the shallowest. It must be at least ' + TRW.minD + ' m.');
  // the rules, every 250 m, at the hour she comes there (dypere enn 1 000 m is theirs: J-61-2019, bk1000)
  const ask = {len:q.len || BOAT.len, bt:q.bt || (VESSELS[S.boat.type] || {}).bt, gear:'tral', sp:null, hav:q.hav || (S.lic && S.lic.hav ? S.lic.id : 'tral')}, rule = (p, h) => { for (const r of rulesAt({...ask, p, H:h}).items) if (r.block && r.v === 'no') add(r.k, p, r.no, r.en, {ref:r.ref, url:r.url}); };
  for (let i = 0; i <= n; i++) rule(at(i / n), H + L * i / n / TRW.kn);
  rule(b, H + L / TRW.kn + (TRW.hal[0] + D.max / TRW.hal[1]) / 60);
  if (D.max > TRW.deep) add('dypt', D.maxP, 'For dypt: ' + Math.round(D.max) + ' m. Dypere enn ' + fmtC(TRW.deep) + ' m krever fiske med bunnredskap en særskilt tillatelse.', 'Too deep: ' + Math.round(D.max) + ' m. Deeper than ' + fmtC(TRW.deep) + ' m, fishing with bottom gear needs a special permit.', {ref:'J-61-2019 § 4', url:TRL_J61});
  if (D.st > TRW.steep) add('bratt', D.stP, 'Bunnen er for bratt på linja: trålen setter seg fast.', 'The bottom is too steep on the line: the trawl gets stuck.');
  // the gear standing in the sea: ours, the other players' and the fleet's, 0.2 nm (no regulation names a distance; as the seine's)
  const kp = TRW.keep * NM * gridScale(a), bx = [Math.min(a.x, b.x) - kp, Math.min(a.y, b.y) - kp, Math.max(a.x, b.x) + kp, Math.max(a.y, b.y) + kp];
  for (const s of [...(S.sets || []).filter(s => !s.lost), ...PEERGEAR, ...NPCGEAR]){ if (!s.a || !s.b || Math.max(s.a.x, s.b.x) < bx[0] || Math.min(s.a.x, s.b.x) > bx[2] || Math.max(s.a.y, s.b.y) < bx[1] || Math.min(s.a.y, s.b.y) > bx[3]) continue;
    let hit = null; for (let i = 0; i <= n && !hit; i++) if (segDist(at(i / n), s.a, s.b) < kp) hit = at(i / n); if (hit){ add('redskap', hit, 'For nær redskap som står i sjøen. Slepet må ligge minst ' + nmT(TRW.keep) + ' nautiske mil unna.', 'Too near gear standing in the sea. The tow must lie at least ' + TRW.keep + ' nautical miles away.'); break; } }
  const V = S.boat.vme; if (V && segDist(V, a, b) < TRW.vmeNm * NM * gridScale(a)) add('vme', V, 'For nær stedet der trålen kom opp med ' + (V.k === 'korall' ? 'koraller' : 'svamp') + '. Du må flytte minst ' + TRW.vmeNm + ' nautiske mil.', 'Too near the place where the trawl came up with ' + (V.k === 'korall' ? 'corals' : 'sponges') + '. You must move at least ' + TRW.vmeNm + ' nautical miles.', {ref:'J-61-2019', url:TRL_J61});
  return out;
}
// what forbids towing where she is and just ahead of her, asked under way: the reason, or null
function trwBad(p, H, hd){
  const b = S.boat, u = 0.6, q = hd == null ? null : {x:p.x + Math.sin(hd) * u, y:p.y - Math.cos(hd) * u};
  for (const z of q ? [p, q] : [p]){ if (!mapReadyAt(z, 0)) continue; if (isLand(z)) return {k:'land', no:'Land forut.', en:'Land ahead.'}; const d = depthF(z);
    if (d < TRW.minD * 0.8) return {k:'grunt', no:'For grunt for trålen her: ' + Math.round(d) + ' m.', en:'Too shallow for the trawl here: ' + Math.round(d) + ' m.'};
    const r = rulesAt({p:z, H, len:BOAT.len, bt:(VESSELS[b.type] || {}).bt, gear:'tral', sp:null, hav:S.lic && S.lic.hav ? S.lic.id : 'tral'}).items.find(i => i.block && i.v === 'no'); if (r) return r; }
  return null;
}
// what keeps the trawl aboard wherever the tow is to go, {k, no, en}, or null when she can shoot: asked by the start and by the screen's button (ui/03i-trawl.js). any: whatever the weather
function trwReady(any){
  const b = S.boat, V = VESSELS[b.type] || {}, no = (k, a, c, x) => Object.assign({k, no:a, en:c}, x), H = S.t / 60;
  if (!V.tral) return no('ikketral', 'Båten kan ikke tråle.', 'The boat cannot trawl.');
  if (b.kast || b.gop || b.slep) return no('opptatt', 'Det er redskap i arbeid allerede.', 'Gear is being worked already.');
  if (!['idle', 'fishing'].includes(b.status) || b.anch || b.tow || b.hove) return no('ligg', 'Båten må ligge stille og fri på feltet.', 'The boat must lie still and free on the ground.');
  if (b.slepT > S.t) return no('bot', 'Trålen er i stykker. Mannskapet har den klar kl. ' + hm(b.slepT / 60) + '.', 'The trawl is damaged. The crew has it ready at ' + hm(b.slepT / 60) + '.');
  if (gearHands() < TRW.crew) return no('folk', 'Trålen krever minst ' + TRW.crew + ' om bord.', 'The trawl needs at least ' + TRW.crew + ' aboard.');
  if (holdLoad() >= capHold() - 1000) return no('full', 'Lasten er full.', 'The hold is full.');
  if (!(b.fuel > 0)) return no('drivstoff', 'Tanken er tom.', 'The tank is empty.');
  if (!any && (windAt(H) > windLim() || hsAt(b.pos, H) > seaLim())) return no('vaer', 'For mye vær til å sette ut trålen.', 'Too much weather to shoot the trawl.');
  return null;
}
// begins a tow from where she lies to the place to. null when it is under way, else the reason {k, no, en}
function trwStart(to, o = {}){
  const b = S.boat, H = S.t / 60, r = trwReady(o.any); if (r) return r;
  const bad = o.any ? [] : trwCheck(b.pos, to); if (bad.length) return bad[0];
  const p = {x:b.pos.x, y:b.pos.y}, k = b.slep = {st:'skyt', f:0, a:{...p}, b:{x:to.x, y:to.y}, p, t0:S.t, d:Math.round(depthF(p)), u:0, km:0, cm:0, cu:0, kg:{}};
  // (fishUntil: an edition that does not know the tow ends its fishing about when it would have been done)
  b.status = 'fishing'; b.deckStop = false; b.deckEnd = null; b.fishUntil = S.t + Math.round(trwLeft(k)); S.fsess = null;
  log('Setter ut trålen på ' + k.d + ' m. Slepet er ' + ruF1(trwNm(k.a, k.b)) + ' nautiske mil.', 'Shooting the trawl at ' + k.d + ' m. The tow is ' + trwNm(k.a, k.b).toFixed(1) + ' nautical miles.', 'nav');
  // the species taken on purpose over their quota, read halfway along the line as the trawl goes out (as the seine's cast)
  try { const m = {x:(p.x + to.x) / 2, y:(p.y + to.y) / 2}, ti = trwMain(m, H).filter(sp => tiFull(sp, 1, H, {p:m, gear:'tral'})); if (ti.length) k.ti = ti; } catch (e){}
  if (k.ti){ const w = tiWarn(k.ti); log(w[0], w[1]); if (typeof toast === 'function' && vSeen()) toast(S.lang === 'no' ? w[0] : w[1], 8000); }
  return null;
}
// a tow from the admins' console: trwDev(nm, deg) on a course, degrees in the grid (hers when not given)
function trwDev(nm = 12, deg){ if (typeof adminOk !== 'function' || !adminOk()) return null; const b = S.boat, h = deg == null ? b.heading || 0 : deg * Math.PI / 180, r = nm * NM * gridScale(b.pos); return trwStart({x:b.pos.x + Math.sin(h) * r, y:b.pos.y - Math.cos(h) * r}); }
// the crew's hand with the trawl: the crew aboard (lagOf), a twentieth of the catch for each step of skill over or under 3
const trwSkill = () => { const G = lagOf(); return 1 + TRW.skill * ((G ? G.sh[G.on].skill : 3) - 3); };
// the catch of min fishing minutes at p, taken from the sea there and put in the bag; and what else the trawl meets on the bottom
function trwTake(k, H, p, min){
  k.cm = 0; k.cu = 0; if (!(min > 0)) return; const P = trwPlace(p, H), D = trwTab(); if (!P.q || !D) return;
  const id = (S.cur || '') + '|' + k.t0, day = Math.floor(p.x / 10) + '|' + Math.floor(p.y / 10) + '|' + Math.floor(H / 24), all = trwE(TRW.sd[0], trwZ('h' + id)) * trwSkill() * min / 60; let sum = 0;
  for (const sp in D.sp){ const kg = trwRate(sp, P, H) * all * trwE(TRW.sd[1], trwZ(sp + id)) * trwE(TRW.sd[2], trwZ(sp + day)) * luck(sp); if (!(kg > 0.01)) continue;
    k.kg[sp] = Math.round(((k.kg[sp] || 0) + kg) * 100) / 100; if (SPECIES[sp].stk) takeStock(p, kg, sp); else if (!SPECIES[sp].nostk) sum += kg; }
  if (sum > 0) takeStock(p, sum);
  const r = Math.random(), r2 = Math.random(), sl = slopeAt(p) / 100, part = min / TRW.step;
  if (!k.hk && r < part * (TRW.hekt[0] + TRW.hekt[1] * clamp(sl / 0.1 - 0.5, 0, 3))) k.hk = r2 < TRW.dor ? 'dor' : 'net';
  else if (!k.vme){ const km = trlReefKm(p, 5), q = TRW.vme[km < 1 ? 0 : km < 5 ? 1 : 2]; if (r > 1 - part * q){ const kr = km < 5 || LL(p).lat < 70; k.vme = {x:+p.x.toFixed(3), y:+p.y.toFixed(3), k:kr ? 'korall' : 'svamp', kg:Math.round((kr ? 30 : 400) * (1 + 4 * r2 * r2))}; } }
}
// one minute of the tow (05-vessels.js: fish, and vesselStep while the wheel is the player's)
function trwMinute(H, W, hs){
  const b = S.boat, k = b.slep, hand = helmOn(); if (S.fsess) S.fsess = null;
  if (!(b.fuel > 0)){ trwAbort('fuel'); return; }
  if (trwDeck(b) && gearHands() < TRW.crew){ trwAbort('crew'); return; }
  const v0 = Math.min(TRW.kn, speedCap(hs)); fuelUse(b, Math.max(0, TRW.lph[k.st] - (hand ? fuelLph(b.v || 0, W) : 0)) / 60);   // (by hand the helm burns her own way's: 16b-dyn.js)
  let v = v0; delete k.mv;
  if (k.st === 'skyt' || k.st === 'slep'){
    // (by hand she is moved at her own time, slower than the clock near the ground, 16-helm.js PACE: the trawl fishes by her speed through the water, not by the way made)
    if (hand){ v = Math.abs(b.v || 0); k.km += trwNm(k.p, b.pos) * NM; k.hd = 1; }
    else { const d = dist(b.pos, k.b), go = Math.min(d, v0 * NM / 60 * gridScale(b.pos)), x = d > 1e-9 ? (k.b.x - b.pos.x) / d : 0, y = d > 1e-9 ? (k.b.y - b.pos.y) / d : 0; if (d > 1e-6) b.heading = Math.atan2(x, -y);
      k.mv = {x:x * go, y:y * go, t:S.t}; b.pos = {x:b.pos.x + x * go, y:b.pos.y + y * go}; b.v = v0; k.km += go / gridScale(b.pos); }
  } else b.v = 0.5;
  k.p = {x:b.pos.x, y:b.pos.y};
  if (k.st === 'slep'){
    k.u++; k.cm++; k.cu += clamp((v - TRW.slow) / (TRW.kn - TRW.slow), 0, 1.1);
    const step = k.cm >= TRW.step; if (step) trwTake(k, H, b.pos, k.cu);
    const bad = hand || step ? trwBad(b.pos, H, b.heading) : null;
    if (k.hk) trwHaul('hekt'); else if (bad) trwHaul('regel', bad);
    else if (step && trwBagKg(k) >= TRW.full) trwHaul('full'); else if (step && holdLoad() + trwRoom(k) >= capHold()) trwHaul('rom');
    else if (k.u >= TRW.max) trwHaul('tid'); else if (!hand && dist(b.pos, k.b) < 1e-6) trwHaul('slutt');
    if (b.slep === k && !hand) b.fishUntil = S.t + Math.max(1, Math.round(trwLeft(k)));
    return;
  }
  // the winches at their own pace, slower with tired or cold hands (as the seine and the autoline)
  const T = k.st === 'skyt' ? null : workTeam('haling', 'tral'), pace = T ? (T.n ? Math.min(1, T.eff) : 1) / (1 + coldPen(H, hs)) : 1;
  k.f += pace / trwMin(k, k.st); if (k.st === 'sekk') trwLand(k, H, k.f); b.fishUntil = S.t + Math.max(1, Math.round(trwLeft(k)));
  if (k.f < 1 - 1e-9) return;
  if (k.st === 'sekk'){ trwLand(k, H, 1); trwEnd(k, H); return; }
  const st = k.st; k.f = 0; k.st = TRW.next[st];
  if (st === 'skyt'){ k.s = {...k.p}; k.d = Math.round(depthF(k.p)); const m = trwNm(k.p, k.b) / TRW.kn; log('Trålen er på bunnen på ' + k.d + ' m. Sleper i ' + ruF1(TRW.kn) + ' knop, ' + ruF1(m) + ' timer til enden.', 'The trawl is on the bottom at ' + k.d + ' m. Towing at ' + TRW.kn + ' knots, ' + m.toFixed(1) + ' hours to the end.', 'nav'); }
  else trwBag(k, H);
}
const trwBagKg = k => Object.values(k.kg).reduce((a, x) => a + x, 0), trwRoom = k => { let r = 0; for (const sp in k.kg) r += k.kg[sp] * (roomPerKg(sp) || 1); return r; };
const TRW_WHY = {slutt:['Enden av slepet.', 'The end of the tow.'], hal:['', ''], full:['Fangstsensorene sier at sekken er full.', 'The catch sensors say the bag is full.'], rom:['Det er ikke plass til mer i lasten.', 'There is no room for more in the hold.'],
  vaer:['Været er over grensen for skipet.', 'The weather is over the ship\'s limit.'], tid:['Trålen har vært ute i ti timer.', 'The trawl has been out for ten hours.'], gaa:['Trålen må om bord før skipet kan gå.', 'The trawl must be aboard before the ship can go.'],
  hekt:['Trålen satte seg fast i bunnen.', 'The trawl caught the bottom.']};
// takes the trawl in from here: the player's «Hal», the end of the line, a full bag, a rule, the weather. True while it is still out
function trwHaul(why = 'hal', r){
  const b = S.boat, k = b.slep; if (!k) return false; if (k.st === 'hal' || k.st === 'sekk') return true;
  if (k.st === 'slep' && k.cm) trwTake(k, S.t / 60, k.p, k.cu);
  k.f = k.st === 'skyt' ? Math.min(0.999, Math.max(0, 1 - k.f)) : 0; k.st = 'hal'; k.why = why; if (r) k.r = [r.no, r.en]; k.d = Math.round(mapReadyAt(b.pos, 0) ? depthF(b.pos) : k.d); delete k.hd; delete k.mv;
  if (helmOn()){ helmOff(); HELM.pace = null; } b.status = 'fishing'; b.v = 0.5; b.fishUntil = S.t + Math.max(1, Math.round(trwLeft(k)));
  const w = r ? [r.no, r.en] : TRW_WHY[why] || ['', '']; log((w[0] + ' Haler trålen.').trim(), (w[1] + ' Hauling the trawl.').trim(), 'nav'); if ((r || ['full', 'rom', 'vaer', 'hekt'].includes(why)) && typeof toast === 'function' && vSeen()) toast((S.lang === 'no' ? w[0] + ' Haler trålen.' : w[1] + ' Hauling the trawl.').trim(), 8000);
  return true;
}
// the player lets go of the wheel (16-helm.js helmLeave, helmSlip): she goes on to the place tapped by herself, or hauls when the line from here is not allowed
function trwFree(){
  const b = S.boat, k = b.slep; if (!k) return; helmOff(); HELM.pace = null; b.status = 'fishing'; delete k.hd; if (k.st !== 'slep') return;
  const bad = trwCheck(b.pos, k.b, {on:true}).filter(x => x.k !== 'kart'); b.fishUntil = S.t + Math.max(1, Math.round(trwLeft(k)));
  if (trwNm(b.pos, k.b) < 0.2) trwHaul('slutt'); else if (bad.length) trwHaul('regel', bad[0]); else log('Autopiloten fortsetter slepet til enden.', 'The autopilot goes on with the tow to its end.', 'nav');
}
// the bag is up on the deck: what is in it, torn or whole
function trwBag(k, H){
  if (k.hk) for (const sp in k.kg) k.kg[sp] = Math.round(k.kg[sp] * (k.hk === 'net' ? 0.4 : 0.8) * 100) / 100;
  for (const sp in k.kg) if (k.kg[sp] < 0.5) delete k.kg[sp];
  k.tot = trwBagKg(k); k.rel = 0; const p = trwMid(k); let n = 0; for (const sp in k.kg) n += k.kg[sp] / trwSize(sp, p, H).m; k.lot = Math.max(1, Math.round(n / 240));
  if (k.tot > 0) (S.boat.tripGear = S.boat.tripGear || {}).tral = S.t;
}
const trwMid = k => k.s ? {x:(k.s.x + k.p.x) / 2, y:(k.s.y + k.p.y) / 2} : k.p;
// F the share of the bag that is out after this minute: some 240 draws of a size a haul, each standing for lot fish, so 30 tonnes is no more work for the
// machine than three. All dead fish is landed, the small ones too (§ 51); only the halibut is let go as with the other gear
function trwLand(k, H, F){
  const out = k.out || (k.out = {}), p = trwMid(k);
  for (const sp in k.kg){ const Z = trwSize(sp, p, H); let kg = k.kg[sp] * Math.min(1, F) - (out[sp] || 0);
    while (kg > 1e-6){ const w = trwFish(Z, Math.random()), n = clamp(Math.round(Math.min(k.lot, kg / w)), 1, k.lot); if (kg < w * n && F < 1) break; const q = Math.min(kg, w * n); kg -= q; out[sp] = Math.round(((out[sp] || 0) + q) * 1000) / 1000;
      if (sp === 'kveite' && letGo(sp, w, p, H)){ S.stats.released = (S.stats.released || 0) + n; k.rel += n; continue; }
      snvAboard(sp, w, q, n, !!k.ti && k.ti.includes(sp), 'tral'); } }
}
// the share of the haul's cod, haddock and saithe under the minimum size, in number (§ 49)
function trwUnder(k, H){ const p = trwMid(k); let n = 0, u = 0; for (const sp of ['torsk', 'hyse', 'sei']) if (k.kg[sp] > 0){ const Z = trwSize(sp, p, H), m = k.kg[sp] / Z.m; n += m; u += m * Z.u; } return n > 0 ? u / n : 0; }
// the haul is done, the trawl aboard: the deck log, what the rules say of the catch, the trip's line and the crew's word
function trwEnd(k, H){
  const b = S.boat, p = trwMid(k), kg = k.tot, m = S.t - k.t0, L = Object.entries(k.kg).filter(x => x[1] >= 0.5).sort((x, y) => y[1] - x[1]), mix = i => L.slice(0, 4).map(x => fmt(x[1], 0) + ' ' + trwName(x[0])[i]).join(', '), un = trwUnder(k, H), say = (no, en, ref) => { log(no, en); msg('Regler', no + (ref ? ' (' + ref + ')' : ''), en + (ref ? ' (' + ref + ')' : '')); };
  const h = x => Math.floor(x / 60) + ' t ' + (x % 60) + ' min', he = x => Math.floor(x / 60) + ' h ' + (x % 60) + ' min', T = tripOf(b), G = T.g || (T.g = {n:0, kg:0, fair:0, r:0, rL:0, r0:0, k:{}}), usual = 1680 * k.u / 60;
  G.n++; G.kg += kg; G.fair += usual; G.k.tral = 1;
  if (!k.u) log('Trålen er om bord igjen. Den kom aldri til bunnen.', 'The trawl is aboard again. It never came to the bottom.');
  else log('Halet er om bord etter ' + h(m) + ', slept i ' + h(k.u) + ': ' + fmt(kg, 0) + ' kg' + (L.length ? ' (' + mix(0) + ')' : '') + '.', 'The haul is aboard after ' + he(m) + ', towed for ' + he(k.u) + ': ' + fmt(kg, 0) + ' kg' + (L.length ? ' (' + mix(1) + ')' : '') + '.');
  if (un > 0.15 && kg > 100){ const pc = Math.round(un * 100); say(pc + ' % av torsken, hysa og seien i halet er under minstemålet, og grensen er 15 %. Skift felt.', pc + '% of the cod, haddock and saithe in the haul is under the minimum size, and the limit is 15%. Move to another ground.', 'høstingsforskriften § 49'); }
  // the beaked redfish where it may only be bycatch now (J-44-2026 § 8, J-233-2026)
  const sn = kg > 100 ? (k.kg.snabeluer || 0) / kg : 0; if (sn > trlSnaBy(p) && trlSna(p, H) !== 'direkte'){ const pc = Math.round(sn * 100), mx = Math.round(trlSnaBy(p) * 100); say('Snabeluer er bare lov som bifangst her nå, høyst ' + mx + ' % av halet, og det er ' + pc + ' %. Flytt til et felt med mindre snabeluer.', 'Beaked redfish is only allowed as bycatch here now, at most ' + mx + '% of the haul, and it is ' + pc + '%. Move to a ground with less of it.', yearH(H) <= 2026 ? 'J-44-2026' : 'J-233-2026'); }
  if (k.vme){ b.vme = {x:k.vme.x, y:k.vme.y, k:k.vme.k, t:S.t}; const c = k.vme.k === 'korall'; say(fmt(k.vme.kg, 0) + ' kg ' + (c ? 'koraller' : 'svamp') + ' i halet, og grensen er ' + (c ? 30 : 400) + '. Fisket stopper her, funnet er meldt til Fiskeridirektoratet, og neste slep må ligge minst ' + TRW.vmeNm + ' nautiske mil unna.', fmt(k.vme.kg, 0) + ' kg of ' + (c ? 'corals' : 'sponges') + ' in the haul, and the limit is ' + (c ? 30 : 400) + '. The fishing stops here, the find is reported to the Directorate of Fisheries, and the next tow must lie at least ' + TRW.vmeNm + ' nautical miles away.', 'J-61-2019'); }
  if (k.hk){ const it = k.hk === 'net' ? 'reservetral' : 'reservedorer', sp = !!(S.equip && S.equip[it]), min = TRW.bot[it][sp ? 1 : 0]; if (sp) S.equip[it] = false; b.slepT = S.t + min; const u = hm(b.slepT / 60), net = k.hk === 'net';
    log((net ? 'Trålen er revet.' : 'En tråldør er bøyd.') + (sp ? (net ? ' Reservetrålen settes på' : ' Reservedørene settes på') + ', klar kl. ' + u + '.' : (net ? ' Mannskapet bøter den' : ' Maskinfolkene retter den') + ', klar kl. ' + u + '. Med ' + (net ? 'en reservetrål' : 'reservedører') + ' om bord går det fortere.'),
      (net ? 'The trawl is torn.' : 'A trawl door is bent.') + (sp ? (net ? ' The spare trawl is rigged' : ' The spare doors are rigged') + ', ready at ' + u + '.' : (net ? ' The crew mends it' : ' The engineers straighten it') + ', ready at ' + u + '. With ' + (net ? 'a spare trawl' : 'spare doors') + ' aboard it goes faster.')); }
  if (k.u > 60) crewSay(null, kg > usual * 1.4 ? 'haulGood' : kg < usual * 0.35 ? 'haulBad' : null);
  // (the boat's last haul, for the screen)
  b.slepL = {t:S.t, x:+b.pos.x.toFixed(3), y:+b.pos.y.toFixed(3), min:m, u:k.u, nm:Math.round(k.km / NM * 10) / 10, kg:Math.round(kg), un:Math.round(un * 1000) / 10, why:k.why || null, hk:k.hk || null, sp:Object.fromEntries(L.slice(0, 5).map(x => [x[0], Math.round(x[1])]))};
  trwDone();
}
function trwDone(){ const b = S.boat; b.slep = null; if (b.status !== 'fishing') return; b.v = 0; b.gopQuiet = true; b.fishUntil = S.t; }
// the tow is broken off: the trawl comes aboard with nothing in it
function trwAbort(why){
  const b = S.boat, k = b.slep; if (!k) return; const no = Array.isArray(why) ? why[0] + ' ' : why === 'crew' ? 'For få om bord til å hale. ' : '', en = Array.isArray(why) ? why[1] + ' ' : why === 'crew' ? 'Too few aboard to haul. ' : '';
  if (helmOn() && why !== 'gone'){ helmOff(); HELM.pace = null; b.status = 'fishing'; }
  log(no + 'Tråleslepet er avbrutt. Trålen er om bord, uten fangst.', en + 'The trawl tow is broken off. The trawl is aboard, with no catch.'); trwDone();
  if (why === 'fuel'){ b.fuel = 0; b.status = 'adrift'; b.v = 0; b.fishUntil = null; b.gopQuiet = false; log('Tom for drivstoff. Båten driver.', 'Out of fuel. The boat is adrift.'); }
}
// each minute she has a tow, before the rest of the vessel's minute (05-vessels.js vesselStep). Whatever sends her off (a route cast off on,
// the way home, lying to), the trawl is hauled first and she goes when it is aboard; moved by others, in port, aground or at anchor she has none
function trwWatch(b = S.boat){
  const k = b.slep; if (!k || b.status === 'engine') return;
  if (b.anch || b.tow || b.port || !['fishing', 'sailing', 'idle'].includes(b.status) || !k.p || dist(b.pos, k.p) > 3 * gridScale(b.pos)){ trwAbort('gone'); return; }
  if (b.status === 'fishing' || helmOn()) return;
  if (b.status === 'idle' && !S.plan && !b.hove){ trwFree(); return; }
  b.status = 'fishing'; b.hove = null; trwHaul('gaa');
}
