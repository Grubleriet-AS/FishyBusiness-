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
