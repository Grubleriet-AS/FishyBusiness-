// The rules along the coast (R2 of the rules plan, 05.10.2026). rulesAt() takes a place, a time, the boat's length, the gear and the
// species, and answers ok, warn or no, with the reasons, the paragraph and the source. The map data are src/data/rules.json
// (tools/rules/regler.py, R1): the baseline and the sea inside it, the zones inside the closing lines (F the fjord lines for coastal
// cod, O the Oslo fjord, B inside the fjord lines but outside a hook line in Finnmark), Fiskeridirektoratet's regulation layers with their
// texts, and the statistics areas. The rules are written out here from the regulations:
//  - høstingsforskriften (FOR-2021-12-23-3910) § 31 (15 m and over inside the fjord lines, with its exceptions), § 33 (5 000 hooks;
//    in six Finnmark fjords inside their own lines 1.11-30.4), § 33a (80 cod nets), § 39 (halibut and redfish), § 40 (the halibut
//    area), § 47 (minimum sizes)
//  - J-187-2026 § 32 (coastal cod: 21-27.99 m inside the baseline, 28 m and over within 4 nm, the exceptions by statistics area and
//    date, Henningsvær, Borgundfjorden)
//  - the layers' own texts: closed fields (J-meldinger), the spawning areas south of 62° N, the Oslo fjord, Lopphavet, Lofoten
//  - FOR-2025-12-19-2805 (cod in the North Sea and the Skagerrak in 2026) §§ 1, 2, 4 and 5: no cod outside the baseline in the Skagerrak
//    east of Lindesnes, with the exception for jig from boats under 11 m (Ø10, 07.11.2026); the North Sea west of it and the caps of
//    3 tonnes (Ø10c, 11.11.2026; counted in 03d-quota.js SORQ)
//  - J-229-2025 and J-99-2026: the spawning and the nursery areas for cod in Norway's economic zone south of 62° N (Ø10c)
// Only what concerns the game's species and gear (Jonas 04.10.2026: no lobster, nothing for species the game does not have).
// Said plainly: the closed fields are a snapshot of the day the data were fetched and hold in the game whatever its date; the zones
// follow the game's 200 m land, so where the sea is narrow they can be 100-200 m off; a point is looked up in 100 m cells.
let RU = null; onCoast(K => { RU = (() => {
  const D = K.rules || {}, U = D.unit || 0.01;
  const dec = a => { const o = new Float64Array(a.length); let x = 0, y = 0; for (let i = 0; i + 1 < a.length; i += 2){ x += a[i]; y += a[i + 1]; o[i] = x * U; o[i + 1] = y * U; } return o; };
  const bbOf = rs => { const b = [1e9, 1e9, -1e9, -1e9]; for (const r of rs) for (let i = 0; i < r.length; i += 2){ const x = r[i], y = r[i + 1]; if (x < b[0]) b[0] = x; if (y < b[1]) b[1] = y; if (x > b[2]) b[2] = x; if (y > b[3]) b[3] = y; } return b; };
  const polys = r => (r || []).map(rr => { const rings = rr.map(dec); return {rings, bb:bbOf(rings)}; });
  const L = {};
  for (const id in D.L || {}){ const l = D.L[id]; L[id] = {id:+id, n:l.n, d:l.d, f:l.f.map(f => { const P = polys(f.r), ls = (f.l || []).map(dec), pts = (f.p || []).map(dec);
    return {a:f.a || {}, P, ls, pts, bb:bbOf(P.length ? P.map(p => p.rings[0]) : ls.length ? ls : pts)}; })}; }
  const zones = (D.zones || []).map(z => ({f:z.f || '', l:z.l || [], km2:z.km2, P:polys(z.r)}));
  return {D, ok:!!D.bl, made:D.made || '', bl:D.bl ? dec(D.bl) : new Float64Array(0), blin:polys(D.blin), zones, L,
    hom:(D.hom || []).map(h => ({c:h.c, P:polys(h.r)})), lok:(D.lok || []).map(h => ({c:h.c, P:polys(h.r)})), nm:D.nm || {}, dec,
    sea:(D.sea || []).map(z => ({c:z.c, P:polys(z.r)})), shelf:polys(D.shelf), skag:polys(D.skag), lokal:(D.lokal || []).map(z => ({id:z.id, n:z.n, f:z.f, p:z.p, a:z.a, t:z.t || null, P:polys(z.r)}))};
})(); });
function ruPip(rings, x, y){ let c = false; for (const r of rings){ const n = r.length; for (let i = 0, j = n - 2; i < n; j = i, i += 2){ const yi = r[i + 1], yj = r[j + 1]; if ((yi > y) !== (yj > y) && x < (r[j] - r[i]) * (y - yi) / (yj - yi) + r[i]) c = !c; } } return c; }
function ruIn(P, x, y){ for (const p of P){ const b = p.bb; if (x < b[0] || x > b[2] || y < b[1] || y > b[3]) continue; if (ruPip(p.rings, x, y)) return true; } return false; }
// the zones and the baseline in 100 m cells, a 10 km block at a time when first asked for (scanlines over the rings): bit 1 inside the
// baseline, 2 inside the fjord lines (F), 16 the Oslo fjord (O), 32 inside the fjord lines but outside a Finnmark hook line (B, free of
// the hook limit 1.11-30.4), 64 the Skagerrak of the cod regulation (skag, Ø10; widened over the land, so only its sea outside the
// baseline counts: ruSkag)
const RU_C = 0.1, RU_B = 10, RU_N = 100, RUB = new Map(), RU_BIT = {F:2, O:16, B:32};
function ruBlock(bx, by){
  const key = bx * 8192 + by; let A = RUB.get(key); if (A) return A;
  A = new Uint8Array(RU_N * RU_N); const x0 = bx * RU_B, y0 = by * RU_B, y1 = y0 + RU_B, xs = [], E = [];
  const scan = (rings, bit) => {
    // only the edges that cross the block's band of rows, then each row through them
    E.length = 0;
    for (const r of rings){ const n = r.length; for (let i = 0, k = n - 2; i < n; k = i, i += 2){ const yi = r[i + 1], yk = r[k + 1]; if ((yi < y0 && yk < y0) || (yi > y1 && yk > y1) || yi === yk) continue; E.push(r[i], yi, r[k], yk); } }
    if (!E.length) return;
    for (let j = 0; j < RU_N; j++){ const y = y0 + (j + 0.5) * RU_C; xs.length = 0;
      for (let e = 0; e < E.length; e += 4){ const yi = E[e + 1], yk = E[e + 3]; if ((yi > y) !== (yk > y)) xs.push(E[e] + (y - yi) * (E[e + 2] - E[e]) / (yk - yi)); }
      if (xs.length < 2) continue; xs.sort((a, b) => a - b);
      for (let q = 0; q + 1 < xs.length; q += 2){ const i0 = Math.max(0, Math.ceil((xs[q] - x0) / RU_C - 0.5)), i1 = Math.min(RU_N - 1, Math.floor((xs[q + 1] - x0) / RU_C - 0.5)); for (let i = i0; i <= i1; i++) A[j * RU_N + i] |= bit; } } };
  const fill = (P, bit) => { for (const p of P){ const b = p.bb; if (b[2] < x0 || b[0] > x0 + RU_B || b[3] < y0 || b[1] > y0 + RU_B) continue; scan(p.rings, bit); } };
  fill(RU.blin, 1); fill(RU.skag, 64);
  for (const z of RU.zones){ let bit = 0; for (const ch of z.f) bit |= RU_BIT[ch] || 0; if (bit) fill(z.P, bit); }
  if (RUB.size > 600) RUB.delete(RUB.keys().next().value);
  RUB.set(key, A); return A;
}
function ruBits(p){ if (!RU.ok) return 0; const bx = Math.floor(p.x / RU_B), by = Math.floor(p.y / RU_B), A = ruBlock(bx, by);
  return A[Math.min(RU_N - 1, Math.floor((p.y - by * RU_B) / RU_C)) * RU_N + Math.min(RU_N - 1, Math.floor((p.x - bx * RU_B) / RU_C))]; }
// H1b R4 (04.11.2026): the zone of the sea a point is in, beyond the mainland's own baseline zones (tools/rules/regler.py seas()):
// Norway's zones exactly as Kartverket draws them (NØS, the fisheries protection zone at Svalbard and the territorial waters there,
// the fishery zone at Jan Mayen and its territorial waters), the neighbours' zones and the international waters between them from
// the sea split by the 200 nm lines and the agreed lines (Fiskeridirektoratet's Sjøgrenser and Kartverket's). Looked up in the same
// 100 m cells as the zones, a 10 km block at a time, Norway's exact zones over the neighbours'. '' is the mainland's territorial sea
// and inner waters (and the land): the coast's rules hold there.
const RU_SEA = {
  no:['Norges økonomiske sone', 'Norway\'s economic zone'], sv:['Fiskevernsonen ved Svalbard', 'The fisheries protection zone at Svalbard'],
  svt:['Svalbards territorialfarvann', 'Svalbard\'s territorial waters'], jm:['Fiskerisonen ved Jan Mayen', 'The fishery zone at Jan Mayen'],
  jmt:['Jan Mayens territorialfarvann', 'Jan Mayen\'s territorial waters'], smh:['Smutthullet (internasjonalt farvann)', 'The Loophole (international waters)'],
  smt:['Smottet (internasjonalt farvann)', 'The Banana Hole (international waters)'], int:['Internasjonalt farvann', 'International waters'],
  ru:['Russlands økonomiske sone', 'Russia\'s economic zone'], is:['Islands økonomiske sone', 'Iceland\'s economic zone'],
  gl:['Grønlands økonomiske sone', 'Greenland\'s economic zone'], fo:['Færøyenes fiskerisone', 'The Faroese fishery zone'], gb:['Britisk sone', 'The British zone'],
  dk:['Danmarks økonomiske sone', 'Denmark\'s economic zone'], se:['Sveriges økonomiske sone', 'Sweden\'s economic zone'], xx:['Utenfor spillets farvann', 'Off the game\'s waters']};
const RU_SEAC = ['', ...Object.keys(RU_SEA)], RUZ = new Map();
function ruSeaBlock(bx, by){
  const key = bx * 8192 + by; let A = RUZ.get(key); if (A) return A;
  A = new Uint8Array(RU_N * RU_N); const x0 = bx * RU_B, y0 = by * RU_B, y1 = y0 + RU_B, xs = [], E = [];
  for (const z of RU.sea){ const v = RU_SEAC.indexOf(z.c); if (v < 0) continue;
    for (const p of z.P){ const b = p.bb; if (b[2] < x0 || b[0] > x0 + RU_B || b[3] < y0 || b[1] > y1) continue;
      E.length = 0;
      for (const r of p.rings){ const n = r.length; for (let i = 0, k = n - 2; i < n; k = i, i += 2){ const yi = r[i + 1], yk = r[k + 1]; if ((yi < y0 && yk < y0) || (yi > y1 && yk > y1) || yi === yk) continue; E.push(r[i], yi, r[k], yk); } }
      for (let j = 0; j < RU_N; j++){ const y = y0 + (j + 0.5) * RU_C; xs.length = 0;
        for (let e = 0; e < E.length; e += 4){ const yi = E[e + 1], yk = E[e + 3]; if ((yi > y) !== (yk > y)) xs.push(E[e] + (y - yi) * (E[e + 2] - E[e]) / (yk - yi)); }
        if (xs.length < 2) continue; xs.sort((a, b) => a - b);
        for (let q = 0; q + 1 < xs.length; q += 2){ const i0 = Math.max(0, Math.ceil((xs[q] - x0) / RU_C - 0.5)), i1 = Math.min(RU_N - 1, Math.floor((xs[q + 1] - x0) / RU_C - 0.5)); for (let i = i0; i <= i1; i++) A[j * RU_N + i] = v; } } } }
  if (RUZ.size > 600) RUZ.delete(RUZ.keys().next().value);
  RUZ.set(key, A); return A;
}
function ruSea(p){ if (!RU.ok || !RU.sea.length) return ''; const bx = Math.floor(p.x / RU_B), by = Math.floor(p.y / RU_B), A = ruSeaBlock(bx, by);
  return RU_SEAC[A[Math.min(RU_N - 1, Math.floor((p.y - by * RU_B) / RU_C)) * RU_N + Math.min(RU_N - 1, Math.floor((p.x - bx * RU_B) / RU_C))]]; }
const ruSeaName = c => c && RU_SEA[c] ? gL(...RU_SEA[c]) : '';
// on Norway's continental shelf (Kartverket), where snow crab may be taken outside the territorial sea (J-237-2025 § 1)
function ruShelf(p){ return ruIn(RU.shelf, p.x, p.y); }
// Ø10 (07.11.2026): in the Skagerrak where Norwegian vessels may not fish cod (FOR-2025-12-19-2805 § 1 b: «utenfor den norske grunnlinjen og
// videre avgrenset mot vest av en rett linje gjennom fra Hanstholmen fyr til Lindesnes fyr»): outside the baseline, inside ICES 3.a.20 as
// Fiskeridirektoratet draws it (tools/rules/regler.py skagerrak(): its edges are the regulation's lines), and in Norway's waters. The
// Danish and Swedish part of the Skagerrak is closed in the game anyway (dk0), with its own reason
function ruSkag(p, b = ruBits(p)){ if ((b & 65) !== 64) return false; const s = ruSea(p); return !s || s === 'no'; }
// the licence for a foreign zone (Fiskeridirektoratet: «Alle norske fartøy må søke om lisens for å kunne fiske i andre lands farvann»,
// skjema FD-54 for the Russian zone, where the permit is issued by the Russian authorities). No source gives the time it takes, so the
// game gives it at once when you apply in the Papirer app (none made up: CLAUDE.md, «Friction for Flow»); an ocean permit brings the
// Russian licence with it (the plan's proposal, havsteget-h1b-rammen.md R4)
// Ø10c (11.11.2026): the North Sea of the same regulation, § 1 a as J-160-2026 words it: «Norges territorialfarvann og økonomiske sone sør
// for 62° N avgrenset mot øst av en rett linje gjennom Hanstholmen fyr og Lindesnes fyr». The territorial waters are the territorial sea
// and the inner waters (lov om Norges territorialfarvann § 1), so the fjords count, unlike in the Skagerrak. The line is the one the
// Skagerrak area ends at (tools/rules/regler.py skagerrak(): straight in latitude and longitude between the two lights); north of
// Lindesnes fyr, in the inner waters and over the land, the light's own meridian is used (assumed: the regulation's line is drawn at sea)
const RU_LIND = [57.97993, 7.05134], RU_HANS = [57.11789, 8.58917];
function ruNsjo(p, ll = LL(p)){ if (!RU.ok || ll.lat >= 62) return false; const s = ruSea(p); if (s && s !== 'no') return false;
  const lon = ll.lat >= RU_LIND[0] ? RU_LIND[1] : RU_LIND[1] + (RU_LIND[0] - ll.lat) * (RU_HANS[1] - RU_LIND[1]) / (RU_LIND[0] - RU_HANS[0]);
  return ll.lon < lon && !ruSkag(p); }
// the spawning areas for cod in Norway's economic zone south of 62° N (layer 18), by the start of the name in the data (which carries the
// year the layer was drawn, «Egersundbanken 2025»), with the periods of J-229-2025 § 2 as month-day spans (ruIn2). Read word for word at
// fiskeridir.no 11.11.2026: «Det er forbudt å fiske i Norges økonomiske sone i følgende avgrensede områder tidsperioder»: Stanhope ground
// «1. januar – 30. april», Coral edge «1. desember – 28. februar», Egersundbanken «1. desember – 31. mars», Vestbanken «1. januar - 15.
// mars», Revet «1. januar-15. Mars»; § 3: «Forbudet i § 2 gjelder ikke fiske med ringnot og pelagisk trål» (neither is in the game).
// The regulation is the year's own (in force 1 January – 31 December 2026, a new one each year); the game holds it every year
// in Norway's waters for these areas: the economic zone, or no zone in the data ('' is the coast's own sea, and also the sea south of
// about 56.7° N where the zone data end: the areas' southern corners lie there, far from any coast, and are Norway's zone)
const ruSeaNo = p => { const s = ruSea(p); return !s || s === 'no'; };
const RU_GYTE = [
  {re:/^Stanhope/i, n:'Stanhope ground', per:[101, 430], no:'1. januar–30. april', en:'1 January–30 April'},
  {re:/^Coral/i, n:'Coral edge', per:[1201, 228], no:'1. desember–28. februar', en:'1 December–28 February'},
  {re:/^Egersund/i, n:'Egersundbanken', per:[1201, 331], no:'1. desember–31. mars', en:'1 December–31 March'},
  {re:/^Vestbanken/i, n:'Vestbanken', per:[101, 315], no:'1. januar–15. mars', en:'1 January–15 March'},
  {re:/^Revet/i, n:'Revet', per:[101, 315], no:'1. januar–15. mars', en:'1 January–15 March'}];
const ZLIC = ['ru', 'gb', 'fo', 'gl'], ruZlicKey = () => ZLIC.filter(zoneLic).join('');
function zoneLic(c){ return !!((S.zlic && S.zlic[c]) || (c === 'ru' && S.lic && S.lic.hav)); }
function zoneLicApply(c){ if (!ZLIC.includes(c) || zoneLic(c)) return false; (S.zlic || (S.zlic = {}))[c] = S.t || 1;
  if (typeof msg === 'function') msg('Fiskeridirektoratet', 'Lisensen for ' + RU_SEA[c][0].toLowerCase() + ' er gitt. Den gjelder for alle båtene dine.', 'The licence for ' + RU_SEA[c][1].replace(/^The /, 'the ') + ' is granted. It holds for all your boats.');
  return true; }
// inside the fjord lines for coastal cod (høstingsforskriften vedlegg 4), along the whole coast
function insideFjord(p){ return !!(ruBits(p) & 2); }
function insideBaseline(p){ return !!(ruBits(p) & 1); }
// where a boat of this length may not fish, in words for the buyer (28.11.2026, Jonas: «Vi må heller fikse grunnen til at spillere kjøper
// feil båt»; Julian bought a 21 m boat not knowing she could not fish inside the fjord lines). The same lengths as rulesAt below:
// høstingsforskriften § 31 (15 m and over inside the fjord lines; 21 m and over north of Tysfjorden), J-187-2026 § 32 (21–27.99 m inside
// the baseline, 28 m and over within 4 nm of it, north of 62° N, with the exceptions rulesAt has by area and season). [] under 15 m.
// Each line {no, en, ref}; the card says «most places» where rulesAt has exceptions, and the map and Regler-appen say where
// the lengths both rulesAt and lenArea read (one place, so the card never says other than the check does)
const RU_LEN = {f31:15, f31b:21, j32:21, j32c:28, f50:15, uer:21};
function lenArea(len){
  const out = [], add = (no, en, ref) => out.push({no, en, ref});
  if (!(len >= RU_LEN.f31)) return out;
  if (len < RU_LEN.f31b) add('Kan ikke fiske torsk innenfor fjordlinjene. Andre arter går der, med høyst 5 % torsk som bifangst.', 'May not fish cod inside the fjord lines. Other species may be fished there, with at most 5% cod as bycatch.', 'Høstingsforskriften § 31');
  else add('Kan ikke fiske innenfor fjordlinjene nord for Tysfjorden, og ikke torsk innenfor dem lenger sør.', 'May not fish inside the fjord lines north of Tysfjorden, and not cod inside them further south.', 'Høstingsforskriften § 31');
  if (len >= RU_LEN.j32 && len < RU_LEN.j32c) add('Nord for 62° N kan hun de fleste steder ikke fiske torsk, hyse og sei innenfor grunnlinjen.', 'North of 62° N she may not fish cod, haddock and saithe inside the baseline in most places.', 'J-209-2026 § 32');
  else if (len >= RU_LEN.j32c) add('Nord for 62° N kan hun de fleste steder ikke fiske torsk, hyse og sei innenfor 4 nautiske mil av grunnlinjen.', 'North of 62° N she may not fish cod, haddock and saithe within 4 nautical miles of the baseline in most places.', 'J-209-2026 § 32');
  return out;
}
// km from the baseline (0 inside it); the zones of 1, 2, 4, 6, 12 nm are measured from it
function blDist(p){
  if (insideBaseline(p)) return 0; const b = RU.bl; let best = 1e9;
  for (let i = 0; i + 3 < b.length; i += 2){ const ax = b[i], ay = b[i + 1], dx = b[i + 2] - ax, dy = b[i + 3] - ay, l2 = dx * dx + dy * dy, t = l2 ? clamp(((p.x - ax) * dx + (p.y - ay) * dy) / l2, 0, 1) : 0, ex = ax + t * dx - p.x, ey = ay + t * dy - p.y, d = ex * ex + ey * ey; if (d < best) best = d; }
  return Math.sqrt(best);
}
const blNm = p => blDist(p) / 1.852;
function ruHom(p){ for (const h of RU.hom) if (ruIn(h.P, p.x, p.y)) return h.c; return null; }
// the four parts of the coast for the village contest (docs/planer/oppdrag-2.md F3, 31.10.2026): north of 62° N is Nord-Norge from
// 65° N (Nordland's southern end at Bindal) and Midt-Norge below it (Trøndelag and Møre, the 62° line being the rules' own); south of
// 62° N the west coast to 7° E (Rogaland and Vestland) and Sørlandet with the Skagerrak and the Oslo fjord east of it. A plain split
// for a weekly contest between the plants, not an administrative border
const LANDSDEL_NO = {nord:['Nord-Norge', 'Northern Norway'], midt:['Midt-Norge', 'Central Norway'], vest:['Vestlandet', 'Western Norway'], sor:['Sørlandet og Oslofjorden', 'Southern Norway and the Oslo fjord']};
let LANDSDEL = null;   // the country's own (rbVelg, 01f-land.js)
function landsdel(p){ return ORD.landsdel(p); }
function landsdelNo(p){ const ll = LL(p); if (ll.lat >= 65) return 'nord'; if (ll.lat >= 62) return 'midt'; return ll.lon < 7 ? 'vest' : 'sor'; }
// the six parts of the coast in Kystfareren (ui/10m-guestbook.js), south to north, and the one a place lies in
const DELER_NO = [['sor', 'Sør', 'South'], ['vest', 'Vest', 'West'], ['midt', 'Midt', 'Mid'], ['nordl', 'Nordland', 'Nordland'], ['troms', 'Troms', 'Troms'], ['finnm', 'Finnmark', 'Finnmark']];
function delNo(p){ const ll = natLL(p);
  if (ll.lat >= 69.6 && ll.lon >= 21.8 || ll.lon >= 23.5) return 'finnm';
  if (ll.lat >= 68.35) return 'troms'; if (ll.lat >= 65.0) return 'nordl'; if (ll.lat >= 62.3) return 'midt'; if (ll.lat >= 58.9 && ll.lon < 7.3) return 'vest'; return 'sor'; }
function ruLok(p){ for (const h of RU.lok) if (ruIn(h.P, p.x, p.y)) return h.c; return null; }
// the zone of the closing lines a point is in (for its lines' names), and the features of a layer that hold it
function ruZone(p){ for (const z of RU.zones) if (ruIn(z.P, p.x, p.y)) return z; return null; }
function ruAt(id, p){ const l = RU.L[id]; return l ? l.f.filter(f => f.P.length && p.x >= f.bb[0] && p.x <= f.bb[2] && p.y >= f.bb[1] && p.y <= f.bb[3] && ruIn(f.P, p.x, p.y)) : []; }
// the names of the fjord lines round a zone: «Fra – Til» from layer 2
function ruLineName(ref){ const k = ref[0], i = +ref.slice(1), id = {F:2, K:5, O:38}[k], f = RU.L[id] && RU.L[id].f[i]; if (!f) return ''; const a = f.a;
  return a.fra ? a.fra + ' – ' + a.til : (a.sted || a.fjord || a.navn || ''); }
// month and day as a number (MMDD) and the span test, both inclusive and across new year
const ruMD = H => { const g = gDate(H); return (g.getUTCMonth() + 1) * 100 + g.getUTCDate(); };
const ruIn2 = (md, a, b) => a <= b ? md >= a && md <= b : md >= a || md <= b;
const RU_HF = 'https://lovdata.no/forskrift/2021-12-23-3910', RU_J187 = 'https://www.fiskeridir.no/Yrkesfiske/Regelverk-og-reguleringer/J-meldinger/Gjeldende-J-meldinger/j-209-2026';   // (J-209-2026 replaces J-187-2026 from 27.11.2026; the name of the constant is from before)
const RU_SK = 'https://lovdata.no/forskrift/2025-12-19-2805', RU_SKF = 'Forskrift om regulering av fisket etter torsk i Nordsjøen og Skagerrak i 2026 (FOR-2025-12-19-2805)';
// the line in Vestfjorden (J-187-2026 § 32 tredje ledd): 28 m and over may fish haddock and saithe in area 00 on the outer side of it
const RU_VF = [P(67 + 49.61 / 60, 12 + 49.25 / 60), P(67 + 15.20 / 60, 14 + 18.90 / 60)], RU_SVV = P(68.234, 14.568);
const ruVfIn = p => { const [a, b] = RU_VF, s = q => Math.sign((b.x - a.x) * (q.y - a.y) - (b.y - a.y) * (q.x - a.x)); return s(p) === s(RU_SVV); };
const RU_COD = ['torsk', 'hyse', 'sei'], RU_CONV = ['juksa', 'line', 'garn', 'teiner', 'snurrevad'];
// Danish seine (snurrevad; steg 278, SN1 of docs/planer/snurrevad.md), read on Lovdata and fiskeridir.no 22.12.2026. No boat has it yet.
//  - høstingsforskriften § 32: «Det er forbudt å bruke snurrevad innenfor fjordlinjene», but not (d) «Fartøy under 11 meter største lengde og
//    4,5 meter største bredde, som i tillegg har lasteromstørrelse under 20 m3, og hvor dette er dokumentert», with a net of at most 90 m
//    ground rope and circumference and 880 m of rope (4 coils of 220 m). Its other exceptions, for flatfish with 170 mm mesh (1.6–31.12) and
//    haddock with a species separator (1.7–30.9), need a net of their own, which the game does not have: said in the reason, not opened
//  - § 50 a: 15 m and over, 1.4–15.6, within 4 nm from Kinnarodden (Ø 27° 39,42′) to Svartnes (N 70° 21,70′). The Directorate opened parts
//    of it in 2026 (J-56-, J-60- and J-64-2026, with a separator panel); those are decisions of the day, so the game keeps the main rule
//  - forskrift om lofotfisket (1.3–14.4, the year's own as RU_GYTE is): § 1 its area by the locations, § 7 the common grounds 10–17,
//    §§ 2 and 3 the line fields, §§ 4–6 the seine fields, § 9 no fishing for cod 20–06. § 1 also names «§ 9, § 10 og § 11 om rapportering,
//    merking og røkting av faststående redskap» for the outer side (05–08 and so on): those words are about fixed gear, so § 9's rule for
//    the seine holds in § 1's own area only. § 8 (the distance to gear) and § 9's five coils are the ring's: 10g-snurrevad.js
const RU_SNV = {len:11, wid:4.5, rom:20}, RU_LF = 'https://lovdata.no/dokument/LTII/forskrift/2025-12-19-2914', RU_LFF = 'Forskrift om lofotfisket 2026 (FOR-2025-12-19-2914)';
const RU_LFLOK = ['00-03', '00-04', '00-10', '00-46', '00-47', '00-48', '00-49', '05-09'];
// inside § 1's area in the season (md: ruMD)
const ruLofot = (p, md) => ruIn2(md, 301, 414) && RU_LFLOK.includes(ruLok(p));
// whether a line stands in a field of the layer: ours (any of our boats), the other players' or the coast's boats' (what this game knows of)
const ruLineIn = f => [...(S.sets || []).filter(s => !s.lost), ...PEERGEAR, ...NPCGEAR].some(s => (s.kind || s.k) === 'line' && s.a && s.b && [0, 0.25, 0.5, 0.75, 1].some(u => ruIn(f.P, s.a.x + (s.b.x - s.a.x) * u, s.a.y + (s.b.y - s.a.y) * u)));
// the local regulations that ban the seine in a fjord (RU.lokal, made by tools/rules/lokal.py from the lines in them, each read at Lovdata
// 22.12.2026): § 32 d holds only «med mindre det gjelder forbud mot fiske med snurrevad i medhold av lokal reguleringsforskrift», and south of
// 62° N, where there are no fjord lines, they are the only bans. a: 'alt' every seine, 'np' all but sild, brisling and makrell, 'torsk' the seine
// for cod, 'tid' only by day (cod's own hours in Sør-Trøndelag), 'natt' Nordland's 18–08 (FOR-1989-10-04-999 § 1), asked inside the baseline, the
// county's own waters for certain; in the Lofoten fishery the year's own regulation has its own hours (§ 9) and holds instead. The logbooks of
// 2025 and 2026 show casts in Nordland at night all the same (docs/planer/snurrevad.md); the game keeps the regulation as it stands
const RU_MND = [['januar', 'January'], ['februar', 'February'], ['mars', 'March'], ['april', 'April'], ['mai', 'May'], ['juni', 'June'], ['juli', 'July'], ['august', 'August'], ['september', 'September'], ['oktober', 'October'], ['november', 'November'], ['desember', 'December']];
function ruSnvLokal(p, md, H, sp){
  const out = [], h = gDate(H).getUTCHours(), dag = (d, en) => d % 100 + (en ? ' ' : '. ') + RU_MND[Math.floor(d / 100) - 1][en ? 1 : 0];
  const engelsk = n => n.replace(/^Indre /, 'inner ').replace(' innenfor straumen', ' inside the narrows').replace(' og utenfor ', ' and outside ').replace(' øst for ', ' east of ').replace(/ og /g, ' and ').replace(' på ', ' on ').replace(' i ', ' in ');
  for (const z of RU.lokal){ if (z.t && !ruIn2(md, z.t[0], z.t[1])) continue; if (!ruIn(z.P, p.x, p.y)) continue;
    const no = z.n.replace(/^Indre /, 'indre '), en = engelsk(z.n), url = 'https://lovdata.no/dokument/LF/forskrift/' + z.f.slice(4), ref = z.f + (z.p === 'I' ? '' : ' ' + z.p);
    const naar = z.t ? ' fra ' + dag(z.t[0]) + ' til ' + dag(z.t[1]) : ' hele året', when = z.t ? ' from ' + dag(z.t[0], 1) + ' to ' + dag(z.t[1], 1) : ' all year';
    let a = null;
    if (z.a === 'natt'){ if ((h >= 18 || h < 8) && ruBits(p) & 1 && !ruLofot(p, md)) out.push({k:'snvnl', no:'I Nordland er det forbudt å fiske med snurrevad fra kl. 18 til 08' + naar + '.', en:'In Nordland fishing with Danish seine is banned from 18:00 to 08:00' + when + '.', ref, url}); continue; }
    if (z.a === 'tid'){ const [f, t] = md < 315 ? [10, 16] : [11, 17]; if (h < f || h >= t) a = ['I ' + no + ' er snurrevad bare lov fra kl. 10 til 16 (15. februar–14. mars) og fra kl. 11 til 17 (15. mars–30. april).', 'In ' + en + ' Danish seine is only allowed from 10:00 to 16:00 (15 February–14 March) and from 11:00 to 17:00 (15 March–30 April).']; }
    else if (z.a === 'np'){ if (!['sild', 'brisling', 'makrell'].includes(sp)) a = ['I ' + no + ' er snurrevad forbudt' + naar + ', unntatt etter sild, brisling og makrell.', 'In ' + en + ' Danish seine is banned' + when + ', except for herring, sprat and mackerel.']; }
    else if (z.a === 'torsk'){ if (!sp || sp === 'torsk') a = ['I ' + no + ' er det forbudt å fiske torsk med snurrevad' + naar + '.', 'In ' + en + ' fishing for cod with Danish seine is banned' + when + '.']; }
    else a = ['I ' + no + ' er snurrevad forbudt' + naar + ', også for små båter.', 'In ' + en + ' Danish seine is banned' + when + ', for small boats too.'];
    if (a) out.push({k:'snvl', no:a[0] + ' Det er en lokal forskrift.', en:a[1] + ' It is a local regulation.', ref, url});
  }
  return out;
}
const RU_KC1 = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-136-2026', RU_KC2 = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/J-138-2026';
const RU_BK = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-241-2025', RU_BUNN = 'https://lovdata.no/dokument/LTI/forskrift/2019-03-29-416';
// the king crab's quota area (J-136-2026 § 2), by an approximation of its lines in lat/lon: east of 26° E up to 71°30′ N, and west of
// it the sea south of Magerøya (Porsangerfjorden, and Kamøyfjorden and Magerøysundet east of 25°32′ E)
function kcQuota(ll){ const {lat, lon} = ll; return (lon >= 26 && lat <= 71.5) || (lon >= 25.53 && lon < 26 && lat < 71.02) || (lon >= 24.85 && lon < 26 && lat < 70.93); }
// H1b R4: the rules in the zones off the coast, read in the sources 04.11.2026 (docs/systemer/kvoter-og-regler.md 5.28b). What could
// not be confirmed is closed rather than guessed: a species the zone's regulation does not give Norwegian vessels is stopped there.
// Norway's quota in a foreign zone (ZQ) is a ceiling for the whole group, shared by the players and the NPC fleet, like the group quotas.
const RU_FD = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/', RU_FD54 = 'https://www.fiskeridir.no/skjema/russisk-sone', RU_FD55 = 'https://www.fiskeridir.no/skjema/internasjonal-sone';
const RU_BOTTOM = ['line', 'garn', 'teiner', 'tral', 'snurrevad'];
// the quotas in the foreign zones in 2026 (tonnes): the group's ceiling and the vessel quota, by the ocean permit
const ZQ = {
  gl:{ref:'J-94-2026 §§ 2–4', url:RU_FD + 'j-94-2026', q:{konv:{torsk:[720, 360], blakveite:[430, 215]}, tral:{blakveite:[470, 235], uer:[1300, 650]}}},
  fo:{ref:'J-133-2026 § 2', url:RU_FD + 'j-133-2026', q:{konv:{lange:[2100, null], brosme:[1800, null]}}},
  gb:{ref:'J-177-2026 §§ 2–4', url:RU_FD + 'j-177-2026'},
  jm:{ref:'J-61-2026 § 2', url:RU_FD + 'j-61-2026', q:{konv:{torsk:[181, null]}}}
};
// the part of the British zone by ICES area (J-177-2026): 2.a north of 62° N, 5.b and 6.a west of 4° W, the North Sea (4) otherwise
const ruF1 = v => typeof fmt === 'function' ? fmt(v, 1) : (Math.round(v * 10) / 10).toFixed(1);   // fmt is the UI's; the unit tests run the core alone
const ruT = n => String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ' ');
const ruGbArea = ll => ll.lat >= 62 ? '2a' : ll.lon < -4 ? '6a' : '4';
function ruSeaRules(c, q, ll, md, add){
  const sp = q.sp || null, gear = q.gear || null, hav = q.hav || null, nm = ruSeaName(c), spN = s => SPECIES[s] ? SPECIES[s].no.toLowerCase() : s, spE = s => SPECIES[s] ? SPECIES[s].en.toLowerCase() : s;
  const notRead = (k, ref, url) => add('no', k, 'Reglene for ' + spN(sp) + ' i ' + nm[0].toLowerCase() + nm.slice(1) + ' er ikke funnet i kildene ennå, så spillet stenger det her.', 'The rules for ' + spE(sp) + ' in ' + RU_SEA[c][1].replace(/^The /, 'the ') + ' are not found in the sources yet, so the game closes it here.', ref, url, true);
  const lic = (k, src) => { if (zoneLic(c)) return true;
    add('no', k, 'Fiske i ' + RU_SEA[c][0].toLowerCase().replace(/^britisk/, 'britisk') + ' krever lisens. Den søkes gjennom Fiskeridirektoratet' + (c === 'ru' ? ' og utstedes av russiske myndigheter' : '') + '. Søk i Papirer-appen (Kvote → Papirer).', 'Fishing in ' + RU_SEA[c][1].replace(/^The /, 'the ') + ' needs a licence, applied for through the Directorate of Fisheries' + (c === 'ru' ? ' and issued by the Russian authorities' : '') + '. Apply under Papers in the Quota app.', src || 'Fiskeridirektoratet, lisens for fiske i andre lands farvann', RU_FD54, true); return false; };
  if (sp === 'snokrabbe') return;   // the snow crab's own rules (below) hold in every zone
  switch (c){
    case 'sv': case 'svt': {
      const svt = c === 'svt';
      if (sp === 'torsk' || sp === 'hyse') add('ok', 'sv1', 'I ' + (svt ? 'territorialfarvannet ved Svalbard' : 'fiskevernsonen ved Svalbard') + ' fisker norske fartøy torsk og hyse på kvotene sine, og fangsten trekkes fra dem.', 'In ' + (svt ? 'the territorial waters at Svalbard' : 'the fisheries protection zone at Svalbard') + ' Norwegian vessels fish cod and haddock on their quotas, and the catch counts against them.', 'J-248-2025 §§ 3–4, J-247-2025 § 3', RU_FD + (sp === 'torsk' ? 'j-248-2025' : 'j-247-2025'));
      else if (sp === 'sei') add('no', 'sv2', 'Seikvoten gjelder i Norges territorialfarvann og økonomiske sone (J-209-2026 § 2). Om den gjelder ved Svalbard, er ikke bekreftet, så spillet stenger sei her.', 'The saithe quota holds in Norway\'s territorial waters and economic zone (J-209-2026 § 2). Whether it holds at Svalbard is not confirmed, so the game closes saithe here.', 'J-209-2026 § 2', RU_J187, true);
      else if (sp) notRead('sv3', 'Forskrift om fiskevernsone ved Svalbard', 'https://lovdata.no/dokument/SF/forskrift/1977-06-03-6');
      else add('warn', 'sv0', nm + ': torsk og hyse på kvotene dine (J-248-2025, J-247-2025). Sei og andre arter er stengt i spillet til reglene er funnet.', RU_SEA[c][1] + ': cod and haddock on your quotas (J-248-2025, J-247-2025). Saithe and other species are closed in the game until the rules are found.', 'J-248-2025, J-247-2025', RU_FD + 'j-248-2025');
      break; }
    case 'jm': case 'jmt': {
      const line = hav === 'konv' && (!gear || gear === 'line');
      if ((!sp || sp === 'torsk') && line) add('warn', 'jm1', 'Kartleggingsfiske etter torsk: 181 tonn i alt for konvensjonelle havfiskefartøy, bare med line, ett fartøy om gangen (det som kom først inn i sonen). Meld fra til Fiskeridirektoratet før du starter.', 'Survey fishery for cod: 181 tonnes in all for ocean-going conventional vessels, by line only, one vessel at a time (the first one into the zone). Tell the Directorate of Fisheries before you start.', 'J-61-2026 §§ 2–5', RU_FD + 'j-61-2026');
      else if (!sp || sp === 'torsk' || sp === 'hyse') add('no', 'jm0', 'Torsk og hyse er forbudt i fiskerisonen ved Jan Mayen. Unntaket er kartleggingsfisket etter torsk med line for konvensjonelle havfiskefartøy.', 'Cod and haddock are banned in the fishery zone at Jan Mayen. The exception is the survey fishery for cod by line for ocean-going conventional vessels.', 'J-209-2026 § 1, J-61-2026', RU_FD + 'j-61-2026', true);
      else if (sp === 'sei') add('no', 'jm3', 'Seikvoten gjelder bare i Norges territorialfarvann og økonomiske sone, ikke ved Jan Mayen.', 'The saithe quota holds only in Norway\'s territorial waters and economic zone, not at Jan Mayen.', 'J-209-2026 § 2', RU_J187, true);
      else notRead('jm4', 'J-209-2026', RU_J187);
      break; }
    case 'smh': case 'smt': case 'int': {
      if (ll.lat >= 62 && (!sp || sp === 'torsk' || sp === 'hyse')) add('warn', 'int1', nm + ': torsk og hyse på kvoten din nord for 62° N (forbudet og kvotene i J-209-2026 §§ 1–2 gjelder hele området nord for 62° N; farvannet er ikke nevnt særskilt). Fartøyet skal være meldt til Fiskeridirektoratet for fiske i internasjonalt farvann (NEAFC, før 1. januar).', RU_SEA[c][1] + ': cod and haddock on your quota north of 62° N (the ban and the quotas of J-209-2026 §§ 1–2 hold in the whole area north of 62° N; these waters are not named). The vessel must be registered with the Directorate of Fisheries for fishing in international waters (NEAFC, before 1 January).', 'J-209-2026 §§ 1–2, NEAFC (FD-55)', RU_FD55);
      else notRead('int2', 'J-209-2026', RU_J187);
      break; }
    case 'ru': {
      if (!lic('ru0', 'Fiskeridirektoratet, skjema FD-54')) break;
      if (!sp || sp === 'torsk' || sp === 'hyse') add('warn', 'ru1', 'Russisk sone med lisens: torsk og hyse på kvoten din nord for 62° N.', 'The Russian zone with a licence: cod and haddock on your quota north of 62° N.', 'J-209-2026 § 2, FD-54', RU_FD54);
      else if (sp === 'sei') add('no', 'ru2', 'Seikvoten gjelder bare i Norges territorialfarvann og økonomiske sone.', 'The saithe quota holds only in Norway\'s territorial waters and economic zone.', 'J-209-2026 § 2', RU_J187, true);
      else notRead('ru3', 'J-209-2026', RU_J187);
      break; }
    case 'is':
      add('no', 'is0', 'Ingen adgang for norske fartøy til å fiske i islandsk sone i 2026 er funnet i Fiskeridirektoratets J-meldinger. Sist var det 500 tonn brosme, lange og blålange for konvensjonelle havfiskefartøy i 2023.', 'No access for Norwegian vessels to fish in the Icelandic zone in 2026 is found in the Directorate of Fisheries\' regulations. The last was 500 tonnes of tusk, ling and blue ling for ocean-going conventional vessels in 2023.', 'FOR-2023-01-12-35 (opphevet)', 'https://lovdata.no/dokument/SFO/forskrift/2023-01-12-35', true);
      break;
    case 'gl': {
      if (!lic('gl0', 'J-94-2026 § 6')) break;
      const Q = (ZQ.gl.q[hav] || {}), list = Object.keys(Q).map(s => spN(s) + ' ' + ruT(Q[s][1]) + ' t').join(', '), listE = Object.keys(Q).map(s => spE(s) + ' ' + ruT(Q[s][1]) + ' t').join(', ');
      if (sp ? Q[sp] : list) add('warn', 'gl1', 'Grønlandsk sone: fartøykvote ' + (sp ? spN(sp) + ' ' + ruT(Q[sp][1]) + ' t' : list) + ' (gruppas kvote i sonen er et felles tak). Andre arter bare som bifangst, høyst 10 % av hver.', 'The Greenland zone: vessel quota ' + (sp ? spE(sp) + ' ' + ruT(Q[sp][1]) + ' t' : listE) + ' (the group\'s quota in the zone is a shared ceiling). Other species only as bycatch, at most 10% each.', ZQ.gl.ref, ZQ.gl.url);
      else add('no', 'gl2', 'I grønlandsk sone har bare konvensjonelle havfiskefartøy (torsk og blåkveite) og torsketrålere (blåkveite og uer) kvoter' + (sp ? ', og ' + spN(sp) + ' er bare bifangst' : '') + '.', 'In the Greenland zone only ocean-going conventional vessels (cod and Greenland halibut) and cod trawlers (Greenland halibut and redfish) have quotas' + (sp ? ', and ' + spE(sp) + ' is only bycatch' : '') + '.', ZQ.gl.ref, ZQ.gl.url, true);
      break; }
    case 'fo': {
      if (!lic('fo0', 'J-133-2026')) break;
      if (hav !== 'konv') add('no', 'fo1', 'I færøysk sone kan bare konvensjonelle havfiskefartøy (og kystfartøy i lukket gruppe for lange og brosme, som spillet ikke har) fiske, og bare lange og brosme.', 'In the Faroese zone only ocean-going conventional vessels (and coastal vessels in the closed group for ling and tusk, which the game does not have) may fish, and only ling and tusk.', ZQ.fo.ref, ZQ.fo.url, true);
      else if (sp === 'lange' && ruIn2(md, 825, 1231)) add('no', 'fo2', 'Fisket etter lange i færøysk sone er stoppet fra 25. august.', 'The ling fishery in the Faroese zone is stopped from 25 August.', 'J-133-2026', ZQ.fo.url, true);
      else if (!sp || sp === 'lange' || sp === 'brosme') add('warn', 'fo3', 'Færøysk sone: lange (2 100 t) og brosme (1 800 t) i alt for gruppa, høyst 12 fartøy samtidig. Bifangst av andre arter høyst 25 % av fangsten om bord.', 'The Faroese zone: ling (2,100 t) and tusk (1,800 t) in all for the group, at most 12 vessels at once. Bycatch of other species at most 25% of the catch aboard.', 'J-133-2026 §§ 2–4', ZQ.fo.url);
      else add('no', 'fo4', SPECIES[sp].no + ' er bare bifangst i færøysk sone.', SPECIES[sp].en + ' is only bycatch in the Faroese zone.', 'J-133-2026 § 3', ZQ.fo.url, true);
      break; }
    case 'gb': {
      if (!lic('gb0', 'J-177-2026')) break;
      const a = ruGbArea(ll), bunn = ['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme', 'uer', 'blakveite', 'kveite'];
      if (a === '2a'){
        if ((!sp || sp === 'blakveite') && !ruIn2(md, 701, 1231)) add('warn', 'gb2', 'Britisk sone i område 2.a: blåkveite, 400 tonn i alt (stoppes 1. juli). Andre arter bare som bifangst.', 'The British zone in area 2.a: Greenland halibut, 400 tonnes in all (stopped on 1 July). Other species only as bycatch.', 'J-177-2026 § 4', ZQ.gb.url);
        else add('no', 'gb2x', 'I britisk sone i område 2.a er bare blåkveite lov (stoppet fra 1. juli), andre arter bare som bifangst.', 'In the British zone in area 2.a only Greenland halibut is allowed (stopped from 1 July), other species only as bycatch.', 'J-177-2026 § 4', ZQ.gb.url, true);
      } else if (a === '6a'){
        const ok = (gear === 'line' || !gear) && (!sp || sp === 'lange' || (sp === 'brosme' && !ruIn2(md, 1009, 1231)));
        if (ok) add('warn', 'gb6', 'Britisk sone vest for 4° V (område 6.a og 5.b): lange og brosme, 250 tonn hver i alt, bare med line (brosme stoppes 8. oktober). Torsk bare som bifangst.', 'The British zone west of 4° W (areas 6.a and 5.b): ling and tusk, 250 tonnes each in all, by line only (tusk stopped on 8 October). Cod only as bycatch.', 'J-177-2026 § 4', ZQ.gb.url);
        else add('no', 'gb6x', 'I britisk sone vest for 4° V er bare lange og brosme med line lov (brosme stoppet fra 8. oktober), andre arter bare som bifangst.', 'In the British zone west of 4° W only ling and tusk by line are allowed (tusk stopped from 8 October), other species only as bycatch.', 'J-177-2026 § 4', ZQ.gb.url, true);
      } else {
        if (!sp || bunn.includes(sp)) add('warn', 'gb4', 'Britisk sone i Nordsjøen: norske fartøy kan fiske inntil 30 000 tonn av Norges bunnfiskkvoter her (lange 5 000, brosme 1 500, blåkveite 600 t), torsk, hyse og sei på vilkårene i reguleringene for Nordsjøen.', 'The British zone in the North Sea: Norwegian vessels may fish up to 30,000 tonnes of Norway\'s groundfish quotas here (ling 5,000, tusk 1,500, Greenland halibut 600 t), cod, haddock and saithe on the terms of the North Sea regulations.', 'J-177-2026 §§ 2–3', ZQ.gb.url);
        else notRead('gb4x', 'J-177-2026', ZQ.gb.url);
      }
      break; }
    case 'dk': case 'se':
      add('no', 'dk0', nm + ': reglene for norske fartøy her er ikke funnet i kildene ennå, så spillet stenger det.', RU_SEA[c][1] + ': the rules for Norwegian vessels here are not found in the sources yet, so the game closes it.', 'Ikke sjekket', null, true);
      break;
    case 'xx':
      add('no', 'xx0', 'Dette havet er utenfor farvannene spillet har regler for.', 'This sea is off the waters the game has rules for.', 'Ikke sjekket', null, true);
      break;
  }
}
// The rules at a place. q: {p, H, len (m), gear ('juksa' | 'line' | 'garn' | 'teiner' | 'snurrevad' | null), sp (a species key or null for any),
// hand (a hand jig, which counts as a hand line), wid (m) and rom (m³): the boat's beam and hold, which the seine's exception inside the
// fjord lines asks for (not given: your boat's own when len is hers, else the answer there is no)}. Each reason: {v:'no' | 'warn' | 'ok' | 'info', k, no, en, ref, url, block}, where
// block marks what the game stops you doing today; the answer is the worst of them.
// what is allowed at a place: the coast's own rulebook answers (01f-land.js); rulesAtNo is Norway's
function rulesAt(q){ return RB.at(q); }
function rulesAtNo(q){
  if (q.hav === undefined) q = {...q, hav:S.lic && S.lic.hav ? S.lic.id : null};   // the boat's ocean permit when the caller does not say
  if (q.egn === undefined) q = {...q, egn:!!(typeof BOAT !== 'undefined' && BOAT && BOAT.autoHooks > 0)};   // a baiting machine aboard (§ 26)
  if (q.gear === 'snurrevad' && q.wid === undefined && q.rom === undefined && typeof BOAT !== 'undefined' && q.len === BOAT.len){ const v = snvBoat(); q = {...q, wid:v.wid, rom:v.rom}; }   // your boat's own beam and hold (§ 32 d), so no caller has to remember them
  const p = q.p, H = q.H == null ? S.t / 60 : q.H, len = q.len || 0, gear = q.gear || null, sp = q.sp || null, out = [], md = ruMD(H);
  const mesh = q.mesh != null ? q.mesh : gear === 'garn' ? ruMeshNow() : null;   // the nets' mesh (mm): the string's, or the smallest aboard
  const ll = LL(p), n62 = ll.lat >= 62, bits = ruBits(p), F = !!(bits & 2), inBL = !!(bits & 1), nm = blNm(p), hom = n62 ? ruHom(p) : null;
  const add = (v, k, no, en, ref, url, block) => out.push({v, k, no, en, ref, url, block:!!block});
  const isSp = s => !sp || sp === s, cod3 = !sp || RU_COD.includes(sp), conv = !gear || RU_CONV.includes(gear);
  const sv = gear === 'snurrevad', trl = gear === 'tral';
  if (trl) trwRules(q, {p, H, md, nm, inBL, n62, ll, len, sp, sea:ruSea(p)}, add);   // (the bottom trawl, steg 32a: 10f-trawl.js)
  // høstingsforskriften § 32: the seine inside the fjord lines. The outer edge of the Henningsvær box is a fjord line all year (J-209-2026
  // § 32). § 31 stops 15 m and over there too, and its exceptions leave the seine out (h: «andre konvensjonelle redskaper enn snurrevad»),
  // so § 32 answers alone for the seine
  const lokal = sv ? ruSnvLokal(p, md, H, sp) : [], lok = lokal.some(l => l.k === 'snvl'); for (const l of lokal) add('no', l.k, l.no, l.en, l.ref, l.url, true);
  if (sv && (F || ruAt(6, p).length)){
    if (len > 0 && len < RU_SNV.len && q.wid > 0 && q.wid < RU_SNV.wid && q.rom > 0 && q.rom < RU_SNV.rom){ if (!lok) add('ok', 'snvfd', 'Båten er under 11 m lang og 4,5 m bred og har lasterom under 20 m³. Da er snurrevad lov innenfor fjordlinjene, med liten not (høyst 90 m telne og omkrets) og høyst 880 m tau på hver side.', 'The boat is under 11 m long and 4.5 m wide with a hold under 20 m³. Danish seine is then allowed inside the fjord lines, with a small net (at most 90 m of ground rope and circumference) and at most 880 m of rope on each side.', 'Høstingsforskriften § 32 d', RU_HF); }
    else add('no', 'snvf', 'Snurrevad er forbudt innenfor fjordlinjene. Unntaket er fartøy under 11 m lengde og 4,5 m bredde med lasterom under 20 m³.' + (len > 0 && len < RU_SNV.len ? ' Andre fartøy under 11 m kan bare fiske flyndre (1. juni–31. desember) og hyse (1. juli–30. september) der, med egen not.' : ''), 'Danish seine is banned inside the fjord lines. The exception is vessels under 11 m long and 4.5 m wide with a hold under 20 m³.' + (len > 0 && len < RU_SNV.len ? ' Other vessels under 11 m may only fish flatfish (1 June–31 December) and haddock (1 July–30 September) there, with a net made for it.' : ''), 'Høstingsforskriften § 32', RU_HF, true);
  }
  // § 50 a, against the small fish off East Finnmark
  if (sv && len >= RU_LEN.f50 && ruIn2(md, 401, 615) && nm < 4 && ll.lon > 27 + 39.42 / 60 && ll.lat > 70 + 21.70 / 60 && ll.lat < 72) add('no', 'snv50a', 'Fra 1. april til 15. juni kan ikke fartøy på 15 m eller mer fiske med snurrevad innenfor 4 nm av grunnlinjen fra Kinnarodden til Svartnes.', 'From 1 April to 15 June vessels of 15 m or more may not fish with Danish seine within 4 nm of the baseline from Kinnarodden to Svartnes.', 'Høstingsforskriften § 50 a', RU_HF, true);
  // §§ 15 and 49 within 4 nm: the size of the gear (the game's own net and ropes keep it) and the share of small fish
  if (sv && nm < 4 && !F) add('ok', 'snvg', 'Snurrevad innenfor 4 nm av grunnlinjen: høyst 123 m telne, 156 m omkrets og 1 980 m tau på hver side (ni kveiler). Høyst 15 % av torsken, hysa og seien kan være under minstemålet.', 'Danish seine within 4 nm of the baseline: at most 123 m of ground rope, 156 m of circumference and 1,980 m of rope on each side (nine coils). At most 15% of the cod, haddock and saithe may be under the minimum size.', 'Høstingsforskriften §§ 15 og 49', RU_HF);
  if (sv && sp === 'breiflabb') add('no', 'snvb', 'Det er forbudt å fiske breiflabb med snurrevad.', 'Fishing anglerfish with Danish seine is banned.', 'Høstingsforskriften § 15', RU_HF, true);
  // høstingsforskriften § 31: 15 m and over inside the fjord lines
  if (F && len >= RU_LEN.f31 && !sv){
    if (isSp('torsk')) add('no', 'f31', 'Fartøy på 15 m eller mer kan ikke fiske torsk innenfor fjordlinjene.', 'Vessels of 15 m or more may not fish cod inside the fjord lines.', 'Høstingsforskriften § 31', RU_HF, true);
    if (sp && sp !== 'torsk'){
      if (len < RU_LEN.f31b) add('ok', 'f31h', 'Under 21 m kan du fiske andre arter enn torsk med konvensjonelle redskap innenfor fjordlinjene, med høyst 5 % torsk som bifangst.', 'Under 21 m you may fish species other than cod with conventional gear inside the fjord lines, with at most 5% cod as bycatch.', 'Høstingsforskriften § 31 h, J-209-2026 § 32', RU_HF);
      else if (ll.lat < 68.26) add('ok', 'f31a', 'Sør for Tysfjorden (68° 15,6′ N) kan fartøy på 15 m eller mer fiske andre arter enn torsk innenfor fjordlinjene.', 'South of Tysfjorden (68° 15.6′ N) vessels of 15 m or more may fish species other than cod inside the fjord lines.', 'Høstingsforskriften § 31 a', RU_HF);
      else add('no', 'f31', 'Fartøy på 21 m eller mer kan ikke fiske innenfor fjordlinjene her.', 'Vessels of 21 m or more may not fish inside the fjord lines here.', 'Høstingsforskriften § 31', RU_HF, true);
    }
  }
  // § 33 and § 33a: hooks and nets inside the fjord lines (in six Finnmark fjords inside their own lines from 1 November to 30 April)
  const winter = ruIn2(md, 1101, 430), hookZ = F && !(winter && (bits & 32));
  if (hookZ && (!gear || gear === 'line')) add('warn', 'f33', 'Høyst 5 000 kroker per døgn på bunnline innenfor fjordlinjene.', 'At most 5,000 hooks a day on bottom line inside the fjord lines.', 'Høstingsforskriften § 33', RU_HF);
  else if (F && winter && (!gear || gear === 'line')) add('ok', 'f33b', 'Her, utenfor krokgrensa i Finnmark, er det ingen grense på kroker fra 1. november til 30. april.', 'Here, outside the Finnmark hook line, there is no limit on hooks from 1 November to 30 April.', 'Høstingsforskriften § 33 andre ledd', RU_HF);
  if (F && (!gear || gear === 'garn') && isSp('torsk')) add('warn', 'f33a', 'Høyst 80 garn i fisket etter torsk innenfor fjordlinjene.', 'At most 80 nets when fishing cod inside the fjord lines.', 'Høstingsforskriften § 33a', RU_HF);
  // J-187-2026 § 32: cod, haddock and saithe with conventional gear north of 62° N, by length
  if (n62 && cod3 && conv && len >= RU_LEN.j32){
    const a00 = hom === '00', a67 = hom === '06' || hom === '07', a05r = ['03', '04', '05'].includes(hom);
    const forSp = s => {
      if (len < RU_LEN.j32c){
        if (!inBL) return null;
        if ((a00 || a67) && s !== 'torsk') return null;
        if (s === 'torsk' && !F && ((a00 && ruIn2(md, 101, 501)) || (a67 && ruIn2(md, 101, 410)))) return null;
        return 'b21';
      }
      if (nm >= 4) return null;
      if (a67 && s !== 'torsk') return null;
      if (a00 && !F && !ruVfIn(p) && (s !== 'torsk' || ruIn2(md, 301, 414))) return null;
      if (a05r && ruIn2(md, 101, 630) && !inBL) return null;
      if (a05r && ruIn2(md, 701, 1231) && ll.lon >= 21 + 58.78 / 60 && nm >= 2) return null;
      return 'b28';
    };
    const bad = (sp ? [sp] : RU_COD).filter(s => forSp(s));
    if (bad.length){
      const names = bad.map(s => SPECIES[s].no.toLowerCase()).join(', '), en = bad.map(s => SPECIES[s].en.toLowerCase()).join(', ');
      if (len < RU_LEN.j32c) add('no', 'j32b', 'Fartøy på 21–27,99 m kan ikke fiske ' + names + ' innenfor grunnlinjen her.', 'Vessels of 21–27.99 m may not fish ' + en + ' inside the baseline here.', 'J-209-2026 § 32 andre ledd', RU_J187, true);
      else add('no', 'j32c', 'Fartøy på 28 m eller mer kan ikke fiske ' + names + ' innenfor 4 nm av grunnlinjen her.', 'Vessels of 28 m or more may not fish ' + en + ' within 4 nm of the baseline here.', 'J-209-2026 § 32 tredje ledd', RU_J187, true);
    }
  } else if (n62 && sp && !RU_COD.includes(sp) && len >= RU_LEN.j32 && (len < RU_LEN.j32c ? inBL : nm < 4))
    add('warn', 'j32by', 'Du fisker andre arter der fartøyet ikke kan fiske torsk, hyse og sei: høyst 20 % av dem som bifangst.', 'You fish other species where the vessel may not fish cod, haddock and saithe: at most 20% of them as bycatch.', 'J-209-2026 § 32 ellevte ledd', RU_J187);
  // høstingsforskriften § 26 (the ocean longliners, H2a of docs/planer/havsteget-h2-autoline.md): a vessel over 21.35 m fishing with line and
  // with a baiting machine aboard may not set line within 4 nm of the baselines along the mainland coast (Sweden to Russia), and within
  // 10 nm in the three areas off Finnmark/Troms, Troms and Nordland in their periods. The exception for floating line for haddock is not in
  // the game (no floating line)
  if (gear === 'line' && q.egn && len > 21.35 && ll.lat < 72 && ll.lon > 4){
    if (nm < 4) add('no', 'f26', 'Fartøy over 21,35 m med egnemaskin om bord kan ikke sette line innenfor 4 nm av grunnlinjen langs norskekysten.', 'Vessels over 21.35 m with a baiting machine aboard may not set line within 4 nm of the baseline along the Norwegian coast.', 'Høstingsforskriften § 26', RU_HF, true);
    else if (nm < 10){ const A = F26.find(f => ruIn2(md, f.per[0], f.per[1]) && f26In(f, ll)); if (A) add('no', 'f26b', 'Utenfor ' + A.no + ' kan fartøy over 21,35 m med egnemaskin ikke sette line innenfor 10 nm av grunnlinjen ' + A.when + '.', 'Off ' + A.en + ' vessels over 21.35 m with a baiting machine may not set line within 10 nm of the baseline ' + A.whenEn + '.', 'Høstingsforskriften § 26', RU_HF, true); }
  }
  // ling and tusk north of 62° N for 28 m and over (J-128-2026 and the proposal for 2027; 03d-quota.js lbShare)
  if (n62 && len >= 28 && (!sp || sp === 'lange' || sp === 'brosme') && typeof lbShare === 'function'){
    const bs = lbShare('brosme', H) < 1;
    add('warn', 'lb28', 'Fartøy på 28 m og over: lange bare som bifangst, inntil 35 % av hver fangst og landing. Brosme ' + (bs ? 'er stoppet for i år: inntil 15 % som bifangst.' : 'er fritt til gruppekvoten er tatt, så inntil 15 %.'), 'Vessels of 28 m and over: ling only as bycatch, up to 35 % of each catch and landing. Tusk ' + (bs ? 'is stopped for this year: up to 15 % as bycatch.' : 'is free until the group quota is taken, then up to 15 %.'), 'J-128-2026 §§ 6 og 9', 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-128-2026');
  }
  // the areas: Henningsvær, Borgundfjorden, Lofoten's common grounds, the closed fields, the spawning areas in the south, the Oslo fjord, Lopphavet
  if (ruIn2(md, 101, 630) && len > 11 && ruAt(6, p).length) add('no', 'henn', 'Henningsværboksen er stengt for alt fiske 1.1–30.6 for fartøy over 11 m.', 'The Henningsvær box is closed to all fishing 1.1–30.6 for vessels over 11 m.', 'J-209-2026 § 32 fjerde ledd', RU_J187, true);
  if (ruIn2(md, 301, 531) && ruAt(24, p).length && !(gear === 'juksa' && q.hand)) add('no', 'borg', 'Alt fiske er forbudt i Borgundfjorden 1.3–31.5, unntatt med håndsnøre og fiskestang.', 'All fishing is banned in Borgundfjorden 1.3–31.5, except with hand line and rod.', 'J-209-2026 § 32 sjuende ledd', RU_J187, true);
  // Lofotfisket: the layer has the five common grounds (§ 7), two line fields (§§ 2 and 3) and three seine fields (§§ 4–6), each with its own
  // rule (steg 278, 22.12.2026; before, all ten said the common grounds' hours). A line field is closed to nets and seine «unntatt når feltet
  // ikke benyttes av fartøy som fisker med line»: the seine is stopped when a line stands there (ruLineIn) and told so otherwise; in the
  // real logbooks 30 casts lie in the field off Røst in the seasons of 2025 and 2026. The nets are told, as before not stopped. A common ground
  // is counted as used the whole season (§ 7 fourth paragraph opens one that is not), so its hours always hold for the seine
  if (ruIn2(md, 301, 414) && (!gear || gear === 'garn' || gear === 'line' || sv)) for (const f of ruAt(1, p)){
    const n0 = f.a.navn || '', n = n0.replace(/^§\s*\d+\s*/, ''), R = f.a.jmelding || 'J-236-2025', U = f.a.url;
    if (/linefelt/i.test(n0)){ if (gear === 'line') continue; const on = sv && ruLineIn(f);
      add(on ? 'no' : 'warn', 'lofotl', n + ': garn og snurrevad er forbudt her når feltet brukes av båter som fisker med line (1. mars–14. april).' + (on ? ' Det står line i feltet nå.' : ''), n + ': nets and Danish seine are banned here while the field is used by boats fishing with line (1 March–14 April).' + (on ? ' There is a line in the field now.' : ''), R, U, on); }
    else if (/snurrevadfelt/i.test(n0)) add(sv ? 'ok' : 'warn', 'lofots', n + ': garn og line er forbudt her når feltet brukes av båter som fisker med snurrevad (1. mars–14. april).', n + ': nets and lines are banned here while the field is used by boats fishing with Danish seine (1 March–14 April).', R, U);
    else if (sv){ const h = gDate(H).getUTCHours(), val = /valberg/i.test(n0) && !(len > 0 && len < 11), shut = h < 10 || h >= 17;
      add(val || shut ? 'no' : 'ok', 'lofotv', n + ': snurrevad er bare lov fra kl. 10 til 17' + (/valberg/i.test(n0) ? ', og bare for fartøy under 11 m' : '') + ' (1. mars–14. april).', n + ': Danish seine is only allowed from 10:00 to 17:00' + (/valberg/i.test(n0) ? ', and only for vessels under 11 m' : '') + ' (1 March–14 April).', R, U, val || shut); }
    else add('warn', 'lofot', (f.a.navn || 'Fleksibelt felleshav') + ': faststående redskap skal være om bord fra kl. 10 til 17.', (f.a.navn || 'Flexible common ground') + ': fixed gear must be aboard from 10:00 to 17:00.', R, U);
  }
  if (sv && isSp('torsk') && ruLofot(p, md)){ const h = gDate(H).getUTCHours(); if (h >= 20 || h < 6) add('no', 'snvn', 'I Lofotfisket (1. mars–14. april) er det forbudt å fiske etter torsk med snurrevad fra kl. 20 til 06.', 'In the Lofoten fishery (1 March–14 April) fishing for cod with Danish seine is banned from 20:00 to 06:00.', RU_LFF + ' § 9', RU_LF, true); }
  for (const f of ruAt(0, p)){ const t = (f.a.type_text || '').toLowerCase(); if (!sv && !trl && /snurrevad/.test(t) && !/line|garn|konvensjonell|alle/.test(t)) continue;   // (shut for cod trawl and seine only: nothing to the others)
    const hit = gear && ((gear === 'line' && /line/.test(t)) || (gear === 'garn' && /garn/.test(t)) || (sv && /snurrevad/.test(t)) || (trl && /tors?ketrål|bunntrål/.test(t)) || (!trl && /konvensjonell/.test(t)) || /alle redskap/.test(t));
    const tr = (sv || trl) && /^torsketrål\/snurrevad$/.test(t);
    add(hit ? 'no' : 'info', 'stengt', (f.a.navn || 'Stengt felt') + ': stengt for ' + (tr ? 'torsketrål og snurrevad' : f.a.type_text || 'fiske') + (f.a.jmelding_navn ? ' (' + f.a.jmelding_navn + ')' : '') + '.', (f.a.navn || 'Closed field') + ': closed to ' + (tr ? 'cod trawl and Danish seine' : f.a.type_text || 'fishing') + (f.a.jmelding_navn ? ' (' + f.a.jmelding_navn + ')' : '') + '.', f.a.jmelding_navn || 'J-melding', f.a.url, hit); }
  if (ruIn2(md, 101, 430)) for (const f of ruAt(16, p)) add('no', 'gyte', (f.a.navn || 'Gytefelt') + ': alt fiske er forbudt 1.1–30.4 (gytefelt for kysttorsk).', (f.a.navn || 'Spawning area') + ': all fishing is banned 1.1–30.4 (coastal cod spawning area).', 'Forskrift om fredningsområder for kysttorsk', f.a.forskrift || f.a.url, true);
  if (ruAt(37, p).length) add('no', 'null', 'Nullfiskeområde i indre Oslofjord: alt fiske er forbudt.', 'No-fishing area in the inner Oslo fjord: all fishing is banned.', 'Oslofjordforskriften', null, true);
  else if (ruAt(8, p).length){
    if (isSp('torsk')) add('no', 'oslo', 'Det er forbudt å fiske torsk i Oslofjorden hele året.', 'Fishing cod in the Oslo fjord is banned all year.', 'Oslofjordforskriften', null, true);
    if (gear === 'garn' || gear === 'line' || sv || (gear === 'juksa' && !q.hand)) add('no', 'oslog', 'I Oslofjorden er bare håndsnøre, stang og lignende håndholdte redskap lov for fisk.', 'In the Oslo fjord only hand lines, rods and similar hand-held gear are allowed for fish.', 'Oslofjordforskriften', null, true);
    if (gear === 'teiner') add('warn', 'oslot', 'I Oslofjorden kan du ha høyst 10 teiner for skalldyr.', 'In the Oslo fjord you may have at most 10 pots for shellfish.', 'Oslofjordforskriften', null);
  }
  for (const f of ruAt(39, p)) add('no', 'lopp', (f.a.navn || 'Lopphavet') + ': det er forbudt å fiske i dette området (Lopphavet marine verneområde).', (f.a.navn || 'Lopphavet') + ': fishing is banned in this area (Lopphavet marine protected area).', 'Verneforskriften for Lopphavet', f.a.forskrift, true);
  for (const f of ruAt(31, p)) add('warn', 'raet', 'Raet nasjonalpark, sone ' + (f.a.sone || '') + ': egne regler for fiske i verneforskriften.', 'Raet national park, zone ' + (f.a.sone || '') + ': own fishing rules in the protection regulation.', 'Verneforskriften for Raet', f.a.forskrift);
  // Ø10c (11.11.2026; docs/systemer/kvoter-og-regler.md 5.28e): the spawning areas (layer 18, RU_GYTE: J-229-2025 § 2, all fishing in the
  // period, for Norwegian and foreign vessels alike) and the nursery areas (layer 19: J-99-2026 § 2, «Det er forbudt å fiske i følgende
  // områder i Norges økonomiske sone sør for 62°N i perioden 1. juli – 31. desember 2026», and § 3: not purse seine for herring,
  // mackerel and horse mackerel or pelagic trawl for herring and mackerel, «Forbudet i § 2 gjelder ikke fiske med juksa» and «… ikke
  // fiske med garn med maskestørrelse ikke mindre enn 160 mm»). Only the part of an area that lies in Norway's economic zone (the
  // regulations say so; the neighbours' zones have their own rules, ruSeaRules). The nets carry their mesh (10-gear.js NETOPT: cod and
  // floating nets of 156, 180 and 200 mm, the Greenland halibut net 360 mm): a string under 160 mm is stopped, and with no string asked
  // about, the smallest mesh aboard decides (ruMeshNow); with no nets aboard the rule is said. Høstingsforskriften § 19 (J-163-2026)
  // sets 126 mm for bottom nets south of 62° N and 148 mm outside 4 nm in the economic zone west of the line; all the game's nets are wider
  for (const f of ruAt(18, p)){ const g = RU_GYTE.find(g => g.re.test(f.a.navn || '')); if (!g || !ruIn2(md, g.per[0], g.per[1]) || !ruSeaNo(p)) continue;
    add('no', 'gyte18', g.n + ': alt fiske er forbudt ' + g.no + ' (gyteområde for torsk i Norges økonomiske sone sør for 62° N).', g.n + ': all fishing is banned ' + g.en + ' (a spawning area for cod in Norway\'s economic zone south of 62° N).', 'J-229-2025 § 2 (forskrift om forbud mot fiske i gyteområder for torsk i Norges økonomiske sone sør for 62° i 2026)', RU_FD + 'j-229-2025', true); }
  // (S4, steg 191, 03.12.2026; Jonas: «Alle redskap») the lobster's protected areas (Fiskeridirektoratet's layer 9, forskrift om
  // fredningsområder for hummer, FOR-2006-07-06-883 with J-132-2026, read 02.12.2026): §§ 1 and 3 nothing but hand line, rod, jig, troll
  // or purse seine; § 2 no pots or fyke nets along the shore down to 50 m; § 4 no lobster pots along the shore down to 50 m, and all
  // lobster caught there put back. The kind is read from the layer's text (merknader); the depth is the game's chart depth at the point
  // (14 of the § 1/§ 3 areas say «langs hele sjølinjen ned til 50 meters dyp»: those only to 50 m; the independent check)
  for (const f of ruAt(9, p)){ const t = f.a.merknader || f.a.info || '', n = f.a.navn || f.a.omraade || 'Fredningsområde for hummer', U = RU_FD + 'j-132-2026', R = 'Forskrift om fredningsområder for hummer (J-132-2026)';
    let d = null; try { d = depthF(p); } catch (e){} const shore = d == null || d <= 50;
    if (/andre redskaper enn/i.test(t)){ if ((!/50 meters dyp/i.test(t) || shore) && (!gear || gear !== 'juksa')) add(gear ? 'no' : 'warn', 'hf1', n + ': fredningsområde for hummer. Bare håndsnøre, fiskestang, juksa og dorg er lov' + (/50 meters dyp/i.test(t) ? ' langs sjølinja ned til 50 m.' : '.'), n + ': a protected area for lobster. Only hand line, rod, jig and troll are allowed' + (/50 meters dyp/i.test(t) ? ' along the shore down to 50 m.' : '.'), R + ' § 1 og § 3', U, !!gear); }
    else if (/hummerteiner/i.test(t)){ if (shore && (!gear || gear === 'teiner') && (!sp || sp === 'hummer')) add(sp === 'hummer' ? 'no' : 'warn', 'hf4', n + ': fredningsområde for hummer. Ingen hummerteiner ned til 50 m, og all hummer settes tilbake.', n + ': a protected area for lobster. No lobster pots down to 50 m, and all lobster is put back.', R + ' § 4', U, sp === 'hummer'); }
    else if (/teiner og ruser/i.test(t)){ if (shore && (!gear || gear === 'teiner')) add(gear === 'teiner' ? 'no' : 'warn', 'hf2', n + ': fredningsområde for hummer. Ingen teiner eller ruser ned til 50 m.', n + ': a protected area for lobster. No pots or fyke nets down to 50 m.', R + ' § 2', U, gear === 'teiner'); } }
  if (ruIn2(md, 701, 1231)) for (const f of ruAt(19, p)){ if (!ruSeaNo(p)) continue; const n = f.a.navn || 'Oppvekstområde', R = 'J-99-2026 § 2 og § 3 (forskrift om forbud mot fiske i oppvekstområder for torsk i Norges økonomiske sone sør for 62° N i 2026)', U = RU_FD + 'j-99-2026';
    if (gear === 'garn' && mesh != null && mesh < 160) add('no', 'opp19', n + ': oppvekstområde for torsk. Fra 1. juli til 31. desember er garn bare lov med maskevidde på minst 160 mm; garna dine er ' + mesh + ' mm.', n + ': a nursery area for cod. From 1 July to 31 December nets are only allowed with a mesh of at least 160 mm; your nets are ' + mesh + ' mm.', R, U, true);
    else if (gear === 'garn' && mesh != null) add('ok', 'opp19g', n + ': oppvekstområde for torsk 1. juli–31. desember. Garn med maskevidde på minst 160 mm er lov (dine: ' + mesh + ' mm); line og teiner er forbudt.', n + ': a nursery area for cod 1 July–31 December. Nets with a mesh of at least 160 mm are allowed (yours: ' + mesh + ' mm); line and pots are banned.', R, U);
    else if (gear && gear !== 'juksa' && gear !== 'garn') add('no', 'opp19', n + ': oppvekstområde for torsk. Alt fiske er forbudt 1. juli–31. desember, unntatt med juksa og med garn med maskevidde på minst 160 mm.', n + ': a nursery area for cod. All fishing is banned 1 July–31 December, except with jig and with nets of a mesh of at least 160 mm.', R, U, true);
    else if (gear === 'garn') add('warn', 'opp19g', n + ': oppvekstområde for torsk 1. juli–31. desember. Garn må ha maskevidde på minst 160 mm; line og teiner er forbudt.', n + ': a nursery area for cod 1 July–31 December. Nets must have a mesh of at least 160 mm; line and pots are banned.', R, U);
    else add('ok', 'opp19j', n + ': oppvekstområde for torsk 1. juli–31. desember. Juksa er lov; line og teiner er forbudt.', n + ': a nursery area for cod 1 July–31 December. Jig is allowed; line and pots are banned.', R, U); }
  // the Skagerrak (Ø10, 07.11.2026; docs/systemer/kvoter-og-regler.md 5.28c): FOR-2025-12-19-2805, read on Lovdata 07.11.2026 as amended
  // up to FOR-2026-10-01-1976 (J-160-2026), the same words in the 2023 one (FOR-2022-12-16-2281). § 1: «Det er forbudt for norske fartøy å
  // fiske og lande torsk» in the Skagerrak outside the baseline (ruSkag). § 2: «inntil 52 tonn torsk i Skagerrak utenfor grunnlinjene» for
  // Norway. § 4: «Andre fartøy med største lengde under 11 meter, kan i perioden fra og med 1. april til og med 30. juni maksimalt fiske og
  // lande 3 tonn torsk med juksa i Skagerrak utenfor grunnlinjene dersom eier/høvedsmann er registrert på blad B i fiskermanntallet og
  // fartøyet ikke har adgang til å delta i lukket gruppe i fisket etter torsk med konvensjonelle redskap i Nordsjøen» (the game has no
  // closed group south of 62° N, so that holds; the 3 tonnes are said, not counted: 03d-quota.js has the quotas north of 62° N only). The
  // vessels with the 2004 dispensation (3 tonnes; three or four named boats) are not the player's. § 5: other conventional gear than seine
  // «kan ha inntil 5 % bifangst av torsk i de enkelte fangster og ved landing». Without a species the jig's catch has cod in it, so it
  // stops as the Oslo fjord's cod ban does (the catch cannot leave the cod out by place yet: BACKLOG). Pots and shellfish are not asked:
  // the game's pots take crab, not cod. With no gear given the exception counts, as everywhere here no gear means «is there a lawful way»
  // Ø10b (11.11.2026, Jonas on valg 12: «fangsten kan ikke holde torsken ute, det er urealistisk. Bifangst av uønskede eller fredede arter er
  // et ekte problem og spillet må reflektere dette»): only fishing for cod is stopped (sp 'torsk'). With no species the boat fishes what
  // is there, the cod comes with it, and § 5 makes it a bycatch: at most 5 % in each catch and at the landing (ruByc, below; fish() says
  // so over 5 %, landConf takes the rest, kvCheck remarks on it)
  // Ø10c: the 3 tonnes of the exception are counted (03d-quota.js SORQ.skag4, sorLeft: what is landed on it this year and the cod
  // aboard from there); when they are taken the exception is over, and the cod is a bycatch again
  const shell = gear === 'teiner' || !!(sp && SPECIES[sp] && SPECIES[sp].shell);
  if (!n62 && !inBL && !shell && (bits & 64) && ruSkag(p, bits)){
    const left4 = isSp('torsk') && (!gear || gear === 'juksa') && len > 0 && len < 11 && ruIn2(md, 401, 630) && bladB() ? sorLeft('skag4') : 0;
    if (left4 > 0)
        add('warn', 'skag4', 'Unntaket i Skagerrak: fartøy under 11 m med eier på blad B kan fiske og lande høyst 3 tonn torsk med juksa utenfor grunnlinjen fra 1. april til 30. juni. Du har ' + ruF1(left4 / 1000) + ' tonn igjen. Ellers er torsk forbudt her. Hele den norske kvoten i Skagerrak er 52 tonn i 2026.', 'The Skagerrak exception: vessels under 11 m whose owner is on blad B may fish and land at most 3 tonnes of cod with jig outside the baseline from 1 April to 30 June. You have ' + ruF1(left4 / 1000) + ' tonnes left. Otherwise cod is banned here. Norway\'s whole quota in the Skagerrak is 52 tonnes in 2026.', RU_SKF + ' §§ 1, 2 og 4', RU_SK);
      else if (sp === 'torsk') add('no', 'skag', 'Norske fartøy kan ikke fiske torsk i Skagerrak utenfor grunnlinjen (øst for linja Lindesnes–Hanstholmen). Unntaket er juksa fra fartøy under 11 m med eier på blad B, 1. april–30. juni, høyst 3 tonn.', 'Norwegian vessels may not fish cod in the Skagerrak outside the baseline (east of the line Lindesnes–Hanstholm). The exception is jig from vessels under 11 m whose owner is on blad B, 1 April–30 June, at most 3 tonnes.', RU_SKF + ' § 1 og § 4', RU_SK, true);
    else add('warn', 'skag5', 'I Skagerrak utenfor grunnlinjen kan du ha høyst ' + (sv ? '2,5' : '5') + ' % torsk som bifangst når du fisker andre arter. Fiske etter torsk er forbudt. Er det mer torsk enn det i fangsten, flytter du, og det som er over ved levering, blir inndratt.', 'In the Skagerrak outside the baseline you may have at most ' + (sv ? '2.5' : '5') + '% cod as bycatch when fishing other species. Fishing for cod is banned. With more cod than that in the catch you move, and what is over at the landing is confiscated.', RU_SKF + ' § 5', RU_SK);
  }
  // Ø10c: the North Sea (§ 1 a, ruNsjo), the fjords too. The open group's maximum quota is 3 tonnes of cod a year (§ 4, 2 guaranteed),
  // and after it, or for a vessel without access, cod is a bycatch of at most 15 % (§ 5). Nothing is stopped: while there is room it is
  // said and no more (ok, so the Regler app lists it and nothing turns yellow), and when the cap is taken the answer is yellow. The count is the landing's (03d-quota.js sorConf)
  if (!n62 && !shell && isSp('torsk') && (!gear || gear === 'juksa' || gear === 'line' || gear === 'garn' || sv) && ruNsjo(p, ll)){
    const by = sv ? '8,5' : '15', byE = sv ? '8.5' : '15';   // (§ 5: the seine's share is its own, here and in the Skagerrak above)
    const left = sorLeft('nsjo'); let acc = 'open'; try { acc = sorAcc(); } catch (e){}
    if (left > 0) add('ok', 'nsjo', 'Nordsjøen (sør for 62° N, vest for linja Lindesnes–Hanstholmen): i åpen gruppe kan fartøyet fiske og lande høyst 3 tonn torsk i året (2 tonn er garantert). Du har ' + ruF1(left / 1000) + ' tonn igjen. Etter det kan torsk bare være bifangst, høyst ' + by + ' % i hver fangst og ved landing.', 'The North Sea (south of 62° N, west of the line Lindesnes–Hanstholm): in the open group the vessel may fish and land at most 3 tonnes of cod a year (2 tonnes are guaranteed). You have ' + ruF1(left / 1000) + ' tonnes left. After that cod may only be a bycatch, at most ' + byE + '% in each catch and at the landing.', RU_SKF + ' §§ 1, 4 og 5', RU_SK);
    else add('warn', 'nsjoby', sorWhy(acc)[0] + ': torsk kan bare være bifangst, høyst ' + by + ' % i hver fangst og ved landing. Det som er over ved levering, blir inndratt.', sorWhy(acc)[1] + ': cod may only be a bycatch, at most ' + byE + '% in each catch and at the landing. What is over at the landing is confiscated.', RU_SKF + ' §§ 1, 4 og 5', RU_SK);
  }
  // the species and the seasons (§ 39, § 40)
  if (sp === 'kveite'){
    if (!n62) add('no', 'kv39', 'Det er forbudt å fiske kveite sør for 62° N hele året.', 'Fishing halibut south of 62° N is banned all year.', 'Høstingsforskriften § 39', RU_HF);
    else if (ruIn2(md, 1220, 420)) add('no', 'kv39', 'Kveita er fredet nord for 62° N fra 20. desember til 20. april.', 'Halibut is protected north of 62° N from 20 December to 20 April.', 'Høstingsforskriften § 39', RU_HF);
    if (ruAt(7, p).some(f => /kveite/i.test(f.a.navn || ''))) add('no', 'kv40', 'Forbudsområde for kveite.', 'No-fishing area for halibut.', 'Høstingsforskriften § 40', RU_HF, true);
  }
  // Greenland halibut (J-241-2025, 07.10.2026): line and nets on its grounds (400 m and deeper north of 62° N, or when you fish for it).
  // In the direct fishery up to the maximum quota, otherwise only bycatch (at most 7 % a week); nothing deeper than 1000 m with bottom
  // gear: «nye fiskeområder» need a permit of their own (the bottom gear regulation), shut in the game. Depth from the map where it
  // is in (a reader far from the boats may not have it)
  // the coral reefs (J-78-2023, steg 32a; 10f-trawl.js TRL_REV): § 3 the gear that is towed, § 4 nets, lines and pots too, § 5 all hooks.
  // Asked about no gear, the ground says itself
  { const R = trlReef(p, gear || 'tral'), low = !R || R[0] <= 3 ? 0 : R[0]; if (R) add(gear ? 'no' : 'warn', 'korall', 'Korallrevet ' + R[1] + ' er vernet: ' + (low === 5 ? 'alt redskap som kan komme nær bunnen, er forbudt, også juksa.' : low === 4 ? 'trål, snurrevad, garn, line og teiner er forbudt.' : 'trål og snurrevad er forbudt.'), 'The coral reef ' + R[1] + ' is protected: ' + (low === 5 ? 'all gear that may come near the bottom is banned, the jig too.' : low === 4 ? 'trawl, Danish seine, nets, lines and pots are banned.' : 'trawl and Danish seine are banned.'), 'J-78-2023', TRL_J78, !!gear); }
  if (gear === 'line' || gear === 'garn' || sv || trl || sp === 'blakveite'){
    let dep = null; try { dep = depthF(p); } catch (e){}
    if (dep != null && dep > 1000 && gear !== 'juksa') add('no', 'bk1000', 'Dypere enn 1000 m er nye fiskeområder: bunnredskap, også garn og line, krever egen tillatelse.', 'Deeper than 1000 m is new fishing ground: bottom gear, nets and line too, needs a permit of its own.', 'Forskrift om bunnredskap', RU_BUNN, true);
    // (the ocean permits' vessel quota, trawlers and conventional ocean vessels: § 8, all year; steg 32a, before it they had the 28 m line below)
    else if (n62 && (sp === 'blakveite' || (!sv && dep != null && dep >= 400)) && havVes({id:q.hav}, 'blakveite', H) != null) add('ok', 'bk8', 'Blåkveite på havtillatelsen: fartøykvoten er ' + fmtC(havVesT('blakveite', H)) + ' tonn i året, og den dekker også bifangsten.', 'Greenland halibut on the ocean permit: the vessel quota is ' + fmtC(havVesT('blakveite', H)) + ' tonnes a year, and it covers the bycatch too.', (yearH(H) <= 2026 ? 'J-241-2025' : 'J-224-2026') + ' § 8', yearH(H) <= 2026 ? RU_BK : RU_FD + 'j-224-2026');
    else if (n62 && (sp === 'blakveite' || (!sv && dep != null && dep >= 400))){
      const ss = bkSeason(yearH(H)), open = H >= ss.open && H < ss.stop;
      if (len >= 28) add('warn', 'bk7', 'Fartøy på 28 m og over kan bare ta blåkveite som bifangst, høyst ' + ruF1(bkMax(len, yearH(H)) / 1000) + ' tonn i året.', 'Vessels of 28 m and over may only take Greenland halibut as bycatch, at most ' + ruF1(bkMax(len, yearH(H)) / 1000) + ' tonnes a year.', 'J-241-2025 § 7', RU_BK);
      else if (!open) add('warn', 'bk5c', 'Direktefisket etter blåkveite er stengt (det åpner 25. mai). Blåkveite er bare lov som bifangst, høyst 7 % av ukas landinger.', 'The direct fishery for Greenland halibut is closed (it opens on 25 May). It is only allowed as bycatch, at most 7% of the week\'s landings.', 'J-241-2025 §§ 5, 7', RU_BK);
      else if (!bladB()) add('warn', 'bkB', 'Direktefisket etter blåkveite er åpent, men du må stå på blad B. Uten det er blåkveite bare bifangst (høyst 7 %).', 'The direct fishery for Greenland halibut is open, but you must be on blad B. Without it, it is only bycatch (at most 7%).', 'J-241-2025, deltakerforskriften', RU_BK);
      else add('ok', 'bk5o', 'Direktefisket etter blåkveite er åpent til ' + dayStr(ss.stop) + '. Maksimalkvoten for båten er ' + ruF1(bkMax(len, yearH(H)) / 1000) + ' tonn. Minstemål 45 cm, og redskapen røktes annenhver dag.', 'The direct fishery for Greenland halibut is open until ' + dayStr(ss.stop) + '. The boat\'s maximum quota is ' + ruF1(bkMax(len, yearH(H)) / 1000) + ' tonnes. Minimum size 45 cm, and the gear is tended every other day.', 'J-241-2025 §§ 5, 6', RU_BK);
    }
  }
  if (sp === 'uer' && n62 && !trl && !(len < 15 && gear === 'juksa' && ruIn2(md, 601, 831))) add('no', 'uer39', 'Uer kan bare fiskes med juksa fra båt under 15 m, 1. juni–31. august, nord for 62° N.', 'Redfish may only be fished by jig from a boat under 15 m, 1 June–31 August, north of 62° N.', 'Høstingsforskriften § 39', RU_HF);
  // § 41: what the seine may have of it all the same
  if (sv && sp === 'uer'){ const pc = len < RU_LEN.uer && ruIn2(md, 801, 1231) ? 30 : 10; add('warn', 'snvu', 'Med snurrevad kan høyst ' + pc + ' % av fangsten være uer' + (pc === 30 ? ' (fartøy under 21 m, 1. august–31. desember).' : '.'), 'With Danish seine at most ' + pc + '% of the catch may be redfish' + (pc === 30 ? ' (vessels under 21 m, 1 August–31 December).' : '.'), 'Høstingsforskriften § 41', RU_HF); }
  // king crab (J-136-2026 and J-138-2026, § 2 the same in both): east of the line at 26° E, with all of Porsangerfjorden and
  // Kamøyfjorden and Magerøysundet south-east of its line, is the quota area, for vessels registered in Finnmark whose owner lives there;
  // west of it the fishing is free: no quota and no minimum size, but all king crab caught must be landed (§ 5: it is forbidden to put
  // it back) and the pots must be without escape vents. Closed 1-9 November 2026 in the box 71°09′-71°14′ N, 25°20′-26° E (§ 10).
  // (S6, steg 190, 02.12.2026) the Norway lobster in the crab pots set for it (KR in 10-gear.js), read on Lovdata 02.12.2026 (FOR-2021-12-23-3910):
  // no quota (HI; not in the participation regulation for 2026) and no limit on pots; § 47 nr. 22: 13 cm, measured from the tip of the
  // rostrum to the back of the middle tail fan (§ 46); § 29: the pots set for it need the release opening of vedlegg 3c (read 02.12.2026:
  // held shut by untreated cotton thread of at most 4 mm, opening to let a 10 cm cylinder through when it breaks), and the escape
  // vents are asked only of pots set for crab; § 18: tended at least every seventh day. § 27 (vessels over 21.5 m) speaks of king crab
  // «eller annen krabbe», not of the lobster. § 49 lets 15 % under the minimum size stay in a catch south of 62° N; the game lets all of them go
  // (S4, steg 191, 03.12.2026) the lobster in the crab pots set for it (HU in 10-gear.js), read on Lovdata 02.12.2026 (forskrift om høsting
  // av hummer, FOR-2021-12-23-3890, with J-140-2026): § 2 signed up for the season (the game does it the first time, hummerReg); § 3 the
  // participant number and the registration mark on the buoys; § 4 escape vents of at least 60 mm on each side; § 5 the release opening;
  // § 6 up to 100 pots for the commercial fisher; § 7 tended at least once a week; § 8 pots for lobster only from 1 October 08:00 to
  // 30 November from Sweden to and with Vestland, to 31 December north of it; § 10 at least 90 mm carapace, under 115 mm from Sweden to
  // and with Agder; § 11 no lobster with roe. Shown where the notes have lobster (hummerAv over the year: hummerHere)
  if (sp === 'hummer' && (!gear || gear === 'teiner')){
    const R = 'Forskrift om høsting av hummer', U = 'https://lovdata.no/forskrift/2021-12-23-3890', south = hummerSouth(p), ag = hummerAgder(p);
    if (!hummerOpen(p, H)) add('no', 'hu8', 'Fredningstid for hummer: teiner for hummer kan bare settes fra 1. oktober kl. 08 til ' + (south ? '30. november' : '31. desember') + ' her.', 'The lobster\'s closed season: pots for lobster may only be set from 1 October 08:00 to ' + (south ? '30 November' : '31 December') + ' here.', R + ' § 8', U, true);
    else if (hummerHere(p)){ const reg = S.humReg && S.humReg.y === gDate(H).getUTCFullYear() ? S.humReg.nr : null;
      add('ok', 'hu10', 'Hummer: sesongen er åpen til ' + (south ? '30. november' : '31. desember') + '. Minstemål 90 mm ryggskjold' + (ag ? ', og under 115 mm fra svenskegrensa til og med Agder' : '') + '; rognhummer og mindre' + (ag ? ' eller større' : '') + ' hummer slippes ut. Teinene skal ha fluktåpninger på minst 60 mm og rømmingshull, høyst 100 teiner, og røktes minst en gang i uka. ' + (reg ? 'Påmeldt: deltakernummer ' + reg + '.' : 'Påmelding: båten meldes på første gang teinene settes for hummer.'),
        'Lobster: the season is open to ' + (south ? '30 November' : '31 December') + '. Minimum size 90 mm carapace' + (ag ? ', and under 115 mm from the Swedish border to and with Agder' : '') + '; lobsters with roe and smaller' + (ag ? ' or larger' : '') + ' ones are let go. The pots must have escape vents of at least 60 mm and a release opening, at most 100 pots, tended at least once a week. ' + (reg ? 'Signed up: participant number ' + reg + '.' : 'Sign-up: the boat is signed up the first time its pots are set for lobster.'), R + ' §§ 2–11', U); }
  }
  // (S5, steg 193, 03.12.2026) the wrasse in the wrasse pots (POTS.lep, 10-gear.js), read on fiskeridir.no 03.12.2026: J-246-2025 for 2026
  // and J-201-2026 for 2027 (forskrift om regulering av fisket etter leppefisk). § 3 the open group's maximum quota 10 000 a vessel and
  // the delivery agreement (lepAgree); § 4 the season; § 8 the sizes; § 9 no bycatch kept; § 16 at most 100 pots to and with Agder, 400
  // from Rogaland north; § 18 tended every day but Sundays and holidays; § 19 escape openings of 12 × 70 mm. Shown where the notes have it
  if (sp === 'leppefisk' && (!gear || gear === 'teiner')){
    const w = lepWhen(p, H), R = 'Forskrift om regulering av fisket etter leppefisk (' + w[2] + ')', U = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/' + w[2].toLowerCase(), mx = LEP.n[hummerAgder(p) ? 0 : 1];
    if (!lepOpen(p, H)) add('no', 'lp4', 'Leppefisket er stengt. Det åpner ' + w[0] + ' og stenger 20. oktober kl. 20.', 'The wrasse fishery is closed. It opens on ' + w[1] + ' and closes on 20 October at 20:00.', R + ' § 4', U, true);
    else if (lepHere(p)){ const left = typeof lepLeft === 'function' ? lepLeft() : LEP.q;
      add('ok', 'lp3', 'Leppefisk: åpen gruppe, høyst ' + fmtC(LEP.q) + ' stk. i året (' + fmtC(left) + ' igjen), med leveringsavtale. Minstemål 11 cm, grønngylt 12 cm, berggylt 22–28 cm; annen fangst i teinene slippes ut. Høyst ' + mx + ' teiner her, røktes hver dag unntatt søndager og helligdager. Stenger 20. oktober kl. 20.',
        'Wrasse: the open group, at most ' + fmtC(LEP.q) + ' a year (' + fmtC(left) + ' left), with a delivery agreement. Minimum size 11 cm, corkwing 12 cm, ballan 22–28 cm; anything else in the pots is let go. At most ' + mx + ' pots here, tended every day but Sundays and holidays. Closes on 20 October at 20:00.', R + ' §§ 3, 8, 9, 16 og 18', U); }
  }
  if (sp === 'sjokreps' && (!gear || gear === 'teiner')){
    if (krepsAv(lokOfCell(p), H) > 0) add('ok', 'kr47', 'Sjøkreps: ingen kvote og ingen grense for antall teiner. Minstemål 13 cm fra pannehornet til halen; mindre kreps slippes ut. Teiner satt for sjøkreps skal ha rømmingshull lukket med bomullstråd (vedlegg 3c) og røktes minst hver sjuende dag.', 'Norway lobster: no quota and no limit on pots. Minimum size 13 cm from the rostrum to the tail; smaller ones are let go. Pots set for Norway lobster must have a release opening closed with cotton thread (annex 3c) and be tended at least every seventh day.', 'Høstingsforskriften §§ 18, 29 og 47', RU_HF);
  }
  // (steg 192, 03.12.2026) the anglerfish in nets, read on Lovdata 03.12.2026 (høstingsforskriften, FOR-2021-12-23-3910): § 19 b, nets for
  // anglerfish at least 360 mm mesh (the monkfish net, NETTY.breiflabb); § 18, tended at least every fourth day; § 22, at most 150 nets
  // north of 62° N for anglerfish and halibut together, 500 in a direct fishery (over half anglerfish in each catch and landing), also
  // south of 62° N; § 39, no nets for anglerfish north of 62° N from 20 December to 20 May (the monkfish net is stopped in gearRules), and
  // § 44 lets 5 % of a net catch be anglerfish then; § 47 nr. 2, 60 cm with nets. No quota and no participation rule was found (no
  // J-melding about anglerfish). Shown where the notes have it in nets (breiflabbAv over the year), for nets or with no gear asked
  if ((!gear || gear === 'garn') && (!sp || sp === 'breiflabb') && teineHere(BREIF_AV, p)){
    if (brfClosed(p, H)) add('warn', 'bf39', 'Fredningstid for breiflabb: breiflabbgarn kan ikke settes nord for 62° N fra 20. desember til og med 20. mai. I andre garn kan inntil 5 % av fangsten være breiflabb.', 'The anglerfish\'s closed season: monkfish nets may not be set north of 62° N from 20 December to 20 May. In other nets up to 5 % of the catch may be anglerfish.', 'Høstingsforskriften §§ 39 og 44', RU_HF);
    else add('ok', 'bf19', 'Breiflabb: ingen kvote. Garn for breiflabb skal ha minst 360 mm maskevidde og røktes minst hver fjerde dag; høyst 150 garn nord for 62° N, eller 500 når over halvparten av fangsten er breiflabb. Minstemål 60 cm med garn; mindre breiflabb slippes ut.', 'Anglerfish: no quota. Nets for anglerfish must have a mesh of at least 360 mm and be tended at least every fourth day; at most 150 nets north of 62° N, or 500 when over half the catch is anglerfish. Minimum size 60 cm with nets; smaller ones are let go.', 'Høstingsforskriften §§ 18, 19, 22, 39 og 47', RU_HF);
  }
  if ((sp === 'krabbe' || sp === 'taskekrabbe') && (!gear || gear === 'teiner')){
    // høstingsforskriften § 27 (H3a, read 06.11.2026): no vessel over 21.5 m with pots for king crab «eller annen krabbe» within 4 nm of the
    // baselines along the coast from Sweden to Russia, and none over 21.35 m within 6 nm in Finnmark from 1 November to 31 March (no
    // boat of the game is that big yet: kyst21 is 21 m; the snow crab vessel cannot rig for king crab)
    const kyst = !ruSea(p) || ruSea(p) === 'no', fm = hom === '03' || hom === '04';
    if (kyst && len > 21.5 && (inBL || nm < 4)) add('no', 'f27', 'Fartøy over 21,5 m kan ikke fangste krabbe med teiner innenfor 4 nm av grunnlinjene.', 'Vessels over 21.5 m may not take crab with pots within 4 nm of the baselines.', 'Høstingsforskriften § 27', RU_HF, true);
    else if (kyst && fm && len > 21.35 && (inBL || nm < 6) && ruIn2(md, 1101, 331)) add('no', 'f27b', 'Fra 1. november til 31. mars kan fartøy over 21,35 m ikke fangste krabbe med teiner innenfor 6 nm av grunnlinjene i Finnmark.', 'From 1 November to 31 March vessels over 21.35 m may not take crab with pots within 6 nm of the baselines in Finnmark.', 'Høstingsforskriften § 27', RU_HF, true);
    // (MK2, steg 179) where there is no king crab, the crab in the pots is the brown crab: no quota and no limit on pots for the commercial
    // fisher, the minimum size by the carapace (høstingsforskriften § 47 nr. 28-29), escape vents (§ 29: 80 mm; 70 mm for the commercial
    // fisher from Rogaland to Sweden; Trøndelag and Nordland's commercial fishers exempt) and the release opening with cotton thread
    // (the commercial fisher in Trøndelag and Nordland is exempt from the vents, § 29, except in statistical area 00-38, not drawn here; the
    // line between Møre og Romsdal and Trøndelag at 63.2° N on the coast is the game's). Shown where the notes have brown crab (taskeAv)
    const tkHere = kingArea(p) < 0.01 && taskeAv(lokOfCell(p), H) > 0, tkVent = ll.lat < 63.2 ? (taskeSouth(p) ? ['fluktåpninger på minst 70 mm', 'escape vents of at least 70 mm'] : ['fluktåpninger på minst 80 mm', 'escape vents of at least 80 mm']) : null;
    if (tkHere) add('ok', 'tk47', 'Taskekrabbe: ingen kvote. Minstemål ' + (taskeSouth(p) ? '11 cm' : '13 cm') + ' over skallet' + (taskeSouth(p) ? ' fra Rogaland til svenskegrensa' : '') + '; mindre krabbe slippes ut. Teinene skal ha ' + (tkVent ? tkVent[0] + ' og ' : '') + 'rømmingshull med bomullstråd' + (tkVent ? '' : ' (yrkesfiskere i Trøndelag og Nordland trenger ikke fluktåpninger)') + '.', 'Brown crab: no quota. Minimum size ' + (taskeSouth(p) ? '11 cm' : '13 cm') + ' across the carapace' + (taskeSouth(p) ? ' from Rogaland to the Swedish border' : '') + '; smaller crab is let go. The pots must have ' + (tkVent ? tkVent[1] + ' and ' : '') + 'a release opening with cotton thread' + (tkVent ? '' : ' (commercial fishers in Trøndelag and Nordland need no escape vents)') + '.', 'Høstingsforskriften §§ 29 og 47', RU_HF);
    else if (sp === 'taskekrabbe'){}   // (brown crab asked for where there is none: nothing of the king crab's)
    else if (kcQuota(ll)) add('no', 'kc2', 'Kvoteregulert område for kongekrabbe: bare båter registrert i Finnmark, med eier bosatt der i minst to år.', 'The quota area for king crab: only vessels registered in Finnmark, with an owner who has lived there for at least two years.', 'J-136-2026 § 2', RU_KC1, true);
    else {
      if (ruIn2(md, 1101, 1109) && ll.lat > 71.15 && ll.lat < 71.2334 && ll.lon > 25.3333 && ll.lon < 26) add('no', 'kc10', 'Stengt for kongekrabbe 1.–9. november (71°09′–71°14′ N, 25°20′–26° Ø).', 'Closed to king crab 1–9 November (71°09′–71°14′ N, 25°20′–26° E).', 'J-138-2026 § 10', RU_KC2, true);
      add('ok', 'kc5', 'Fritt fiske etter kongekrabbe vest for 26° Ø: ingen kvote og intet minstemål, men all kongekrabbe skal landes, og teinene skal være uten fluktåpning.', 'Free king crab fishing west of 26° E: no quota and no minimum size, but all king crab must be landed, and the pots must be without escape vents.', 'J-138-2026 § 5', RU_KC2);
    }
  }
  // H1b R4: the zones off the coast, Svalbard's closed areas (høstingsforskriften § 58, the vulnerable ecosystems) and the snow crab
  const sea = ruSea(p);
  if (sea && sea !== 'no') ruSeaRules(sea, q, ll, md, add);
  if (ruAt(26, p).length) add('no', 'sv58', 'Her er all høsting forbudt, unntatt reketrål og skjellskraping (20 nm rundt Bjørnøya, 15 og 20 nm på vestsiden av Spitsbergen).', 'All harvesting is banned here, except shrimp trawling and scallop dredging (20 nm round Bjørnøya, 15 and 20 nm on the west side of Spitsbergen).', 'Høstingsforskriften § 58', RU_HF, true);
  if (!gear || RU_BOTTOM.includes(gear)) for (const f of ruAt(25, p)){ const nyt = /nytt/i.test(f.a.omraadetyp || '');
    add('no', nyt ? 'vmen' : 'vme', (nyt ? 'Nytt fiskeområde ved Svalbard: bunnredskap, også line, garn og teiner, krever egen tillatelse.' : 'Stengt område ved Svalbard for å verne sårbare økosystemer: ikke bunnredskap, også line, garn og teiner.'), (nyt ? 'New fishing area at Svalbard: bottom gear, line, nets and pots too, needs a permit of its own.' : 'A closed area at Svalbard to protect vulnerable ecosystems: no bottom gear, line, nets and pots too.'), 'Forskrift om sårbare marine økosystemer', RU_BUNN, !!gear); }
  if (sp === 'snokrabbe'){
    const terr = sea === 'svt' || sea === 'jmt' || ((sea === '' || sea === 'no') && (inBL || nm < 12)), U = 'https://www.fiskeridir.no/yrkesfiske/j-meldinger/j-237-2025';
    if (q.hav !== 'krab') add('no', 'sk0', 'Snøkrabbe kan bare fangstes med snøkrabbetillatelse.', 'Snow crab may only be taken with a snow crab permit.', 'J-237-2025 § 2', U, true);
    if (terr) add('no', 'sk1', 'Snøkrabbe er forbudt i norsk sjøterritorium og indre farvann (innenfor 12 nm).', 'Snow crab is banned in Norway\'s territorial sea and inner waters (within 12 nm).', 'J-237-2025 § 1', U, true);
    else if (!ruShelf(p)) add('no', 'sk2', 'Norske fartøy kan ikke fangste snøkrabbe på andre lands kontinentalsokkel.', 'Norwegian vessels may not take snow crab on another country\'s continental shelf.', 'J-237-2025 § 1', U, true);
    if (ruIn2(md, 701, 1130)) add('no', 'sk3', 'Snøkrabbefangsten er stengt fra 1. juli til 30. november, og teinene skal være på land.', 'The snow crab fishery is closed from 1 July to 30 November, and the pots must be ashore.', 'J-237-2025 § 5', U, true);
    else if (q.hav === 'krab' && !terr && ruShelf(p)){ const Y = snoYear(yearH(H)), ref = Y.y <= 2026 ? 'J-237-2025 §§ 3–5' : Y.known ? Y.src : 'Spillets bestand etter ' + Math.max(...Object.keys(SNOREG).map(Number));
      add('ok', 'sk4', 'Snøkrabbe på norsk kontinentalsokkel: fartøykvote ' + fmtC(Y.vq) + ' tonn (pluss ' + fmtC(Y.tq) + ' tonn til levende levering), høyst 20 % bløtkrabbe.', 'Snow crab on Norway\'s continental shelf: vessel quota ' + fmtC(Y.vq) + ' tonnes (plus ' + fmtC(Y.tq) + ' tonnes for live delivery), at most 20% soft crab.', ref, U); }
    // høstingsforskriften § 28 tredje ledd: «Snøkrabbe kan kun fangstes med teiner» and «Hvert fartøy kan fangste med maksimalt 8 000 teiner»
    // (the count is checked when a string is set, gearRules); §§ 18 and 25: tended and the position reported at least every third week
    if (gear && gear !== 'teiner') add('no', 'sk7', 'Snøkrabbe kan bare fangstes med teiner.', 'Snow crab may only be taken with pots.', 'Høstingsforskriften § 28', RU_HF, true);
    else if (q.hav === 'krab') add('info', 'sk6', 'Høyst 8 000 teiner per fartøy. Teinene røktes og posisjonen rapporteres minst hver tredje uke. Alt over 9,5 cm og død krabbe skal i land.', 'At most 8,000 pots a vessel. The pots are tended and their position reported at least every third week. All over 9.5 cm and dead crab must be landed.', 'Høstingsforskriften §§ 18, 25, 28, 46, 47 og 51', RU_HF);
    // J-237-2025 § 5: over 20 % soft crab in a haul the vessel changes field (10d-snokrabbe.js snoHaulDone)
    { const sf = snoSoftAt(p); if (sf) add('warn', 'sk5', 'Her var det ' + sf.pct + ' % bløtkrabbe i siste trekk. Over 20 % skal fartøyet skifte felt.', 'The last haul here had ' + sf.pct + '% soft crab. Over 20% the vessel changes field.', 'J-237-2025 § 5', U); }
  }
  const rank = {no:3, warn:2, ok:1, info:0}, v = out.reduce((a, r) => rank[r.v] > rank[a] ? r.v : a, 'ok');
  return {v:v === 'info' ? 'ok' : v, items:out, bits, inBL, F, nm, hom, lat:ll.lat, n62, sea};
}
// what the game stops you doing (the reasons with block): null when you may, else the first reason's text
// § 26's three areas within 10 nm (lat, lon in degrees from the regulation's points): each lies between two lines across the coast (its points
// 1-2 and 3-4, the other sides running along 4 and 10 nm), and is in force in its period (month-day, from-to as ruIn2 takes it)
const f26dm = (d, m) => d + m / 60;
const F26 = [
  {no:'Finnmark og Troms', en:'Finnmark and Troms', when:'fra 1. september til 31. desember', whenEn:'from 1 September to 31 December', per:[901, 1231], l1:[[f26dm(70, 41.16), 21.5], [f26dm(70, 47.52), 21.5]], l2:[[f26dm(70, 36.32), 20], [f26dm(70, 29.90), 20]]},
  {no:'Troms', en:'Troms', when:'fra 1. september til 31. desember', whenEn:'from 1 September to 31 December', per:[901, 1231], l1:[[f26dm(70, 5.47), f26dm(18, 7.43)], [f26dm(70, 8.98), f26dm(17, 52.98)]], l2:[[f26dm(69, 35.50), f26dm(16, 27.45)], [f26dm(69, 29.99), f26dm(16, 34.76)]]},
  {no:'Nordland', en:'Nordland', when:'fra 1. september til 30. april', whenEn:'from 1 September to 30 April', per:[901, 430], l1:[[f26dm(69, 20), f26dm(15, 44.71)], [f26dm(69, 20), f26dm(15, 16.59)]], l2:[[f26dm(67, 30), f26dm(11, 25.33)], [f26dm(67, 30), f26dm(11, 41.75)]]}];
// whether a point (lat, lon) lies between an area's two end lines, on the same side of each as the area's middle (lon scaled by cos lat)
function f26In(f, ll){
  const c = Math.cos(ll.lat * Math.PI / 180), mid = [0, 1].map(k => (f.l1[0][k] + f.l1[1][k] + f.l2[0][k] + f.l2[1][k]) / 4);
  const side = (L, P) => Math.sign((L[1][1] - L[0][1]) * c * (P[0] - L[0][0]) - (L[1][0] - L[0][0]) * (P[1] - L[0][1]) * c);
  const P = [ll.lat, ll.lon]; return side(f.l1, P) === side(f.l1, mid) && side(f.l2, P) === side(f.l2, mid);
}
// Ø10b: where cod is banned for the boat but may be a bycatch of the fishing for other species, and the share. Now the Skagerrak outside
// the baseline (FOR-2025-12-19-2805 § 5: «inntil 5 % bifangst av torsk i de enkelte fangster og ved landing» with conventional gear other
// than seine); not under the § 4 exception (the jig under 11 m on blad B, 1 April – 30 June), whose cod is lawful. q: {p, H, len, gear}.
// The catch counts itself by it (05-vessels.js bycAdd), the landing takes the cod over the share (landConf), and the coast guard asks
// Ø10c: the zones where the cod goes on a cap are counted the same way (S.boat.byc.nsjo and .skag4), but are no bycatch zones while
// there is room: their share here is 1, so the catch is not warned about and bycConf takes nothing; the landing counts them against the
// cap (03d-quota.js sorConf). 'nsjo' is the North Sea (ruNsjo, the fjords too), 'skag4' the Skagerrak under the § 4 exception while its
// 3 tonnes last; with them taken the answer is 'skag' again
// The seine has shares of its own (§ 5: 8.5 % in the North Sea and 2.5 % in the Skagerrak), so its catch is counted apart from the other
// gears' ('nsjosv', on the same cap of 3 tonnes, and 'skagsv')
const RU_BYC = {skag:{share:0.05, ref:RU_SKF + ' § 5', url:RU_SK, kv:'skagby'}, skagsv:{share:0.025, ref:RU_SKF + ' § 5', url:RU_SK, kv:'skagby'}, nsjosv:{share:1, ref:RU_SKF + ' §§ 4 og 5', url:RU_SK}, nsjo:{share:1, ref:RU_SKF + ' §§ 4 og 5', url:RU_SK}, skag4:{share:1, ref:RU_SKF + ' § 4', url:RU_SK}, sorfri:{share:1}};
// why a vessel has the bycatch only in the North Sea: outside the open group (the owner ashore, or another of the owner's vessels has
// it this year: deltakerforskriften § 16 d and § 6), or the 3 tonnes are fished
const sorWhy = acc => acc === 'none' ? (S.tripOwner === false ? ['I åpen gruppe i Nordsjøen må eieren selv stå om bord som høvedsmann, så denne turen har båten ikke adgang til å fiske torsk der', 'In the open group in the North Sea the owner must be aboard as skipper, so on this trip the vessel has no access to fish cod there']
    : ['En annen av båtene dine har åpen gruppes kvote i Nordsjøen i år, så denne båten har ikke adgang til å fiske torsk der', 'Another of your vessels has the open group\'s quota in the North Sea this year, so this vessel has no access to fish cod there'])
  : ['Maksimalkvoten på 3 tonn torsk i Nordsjøen er fisket', 'The maximum quota of 3 tonnes of cod in the North Sea is fished'];
// the smallest mesh among the nets aboard (mm), or null with none
function ruMeshNow(){ const ns = (S.pgear && S.pgear.nets) || []; let m = null; for (const l of ns) if (l.n > 0 && l.mesh && (m == null || l.mesh < m)) m = l.mesh; return m; }
// the word in the catch (05-vessels.js fish()): where the cod is a bycatch only now, the share and the word to say when the catch on the
// place has pc % cod. The Skagerrak outside the baseline (5 %), and the North Sea once the 3 tonnes are fished or for a vessel outside
// the open group (15 %); null where the cod goes on a cap or is free
const ruPc = x => String(Math.round(x * 1000) / 10);
function ruBycWarn(k, pc){
  if (k === 'skag' || k === 'skagsv'){ const sh = RU_BYC[k].share, a = ruPc(sh).replace('.', ','), e = ruPc(sh); return {share:sh, ref:RU_BYC.skag.ref,
    no:'Så langt på denne plassen er ' + pc + ' % av fangsten torsk. I Skagerrak utenfor grunnlinjen kan torsk bare være bifangst, høyst ' + a + ' % i hver fangst og ved levering. Flytt til et sted med mindre torsk. All fangst skal landes, og torsken over ' + a + ' % blir inndratt ved levering.',
    en:'So far on this spot ' + pc + '% of the catch is cod. In the Skagerrak outside the baseline cod may only be a bycatch, at most ' + e + '% in each catch and at the landing. Move to a place with less cod. All catch must be landed, and the cod over ' + e + '% is confiscated at the landing.',
    tNo:pc + ' % torsk så langt her: over bifangstgrensen på ' + a + ' %. Flytt.', tEn:pc + '% cod so far here: over the ' + e + '% bycatch limit. Move.'}; }
  if ((k === 'nsjo' || k === 'nsjosv') && sorLeft('nsjo') <= 0){ const w = sorWhy(sorAcc()), sh = SORQ[k].by, a = ruPc(sh).replace('.', ','), e = ruPc(sh); return {share:sh, ref:RU_SKF + ' § 5',
    no:'Så langt på denne plassen er ' + pc + ' % av fangsten torsk. ' + w[0] + ', og da kan torsk i Nordsjøen bare være bifangst, høyst ' + a + ' % i hver fangst og ved levering. Flytt til et sted med mindre torsk. All fangst skal landes, og torsken over ' + a + ' % blir inndratt ved levering.',
    en:'So far on this spot ' + pc + '% of the catch is cod. ' + w[1] + ', and then cod in the North Sea may only be a bycatch, at most ' + e + '% in each catch and at the landing. Move to a place with less cod. All catch must be landed, and the cod over ' + e + '% is confiscated at the landing.',
    tNo:pc + ' % torsk så langt her: over bifangstgrensen på ' + a + ' %. Flytt.', tEn:pc + '% cod so far here: over the ' + e + '% bycatch limit. Move.'}; }
  return null;
}
function ruByc(q){ return RB.byc(q); }   // (this and the two below: the coast's own, 01f-land.js; Norway's: ruBycNo, ruMinSizeNo, fjordLimitsNo)
function ruMinSize(sp, p){ return RB.minMaal(sp, p); }
function fjordLimits(p, H){ return RB.fjord(p, H); }
function ruBycNo(q){
  if (!RU.ok || !q || !q.p) return null; const gear = q.gear || 'juksa'; if (!['juksa', 'line', 'garn', 'snurrevad'].includes(gear)) return null;
  const p = q.p, ll = LL(p); if (ll.lat >= 62) return null;
  const sv = gear === 'snurrevad'; if (ruNsjo(p, ll)) return sv ? 'nsjosv' : 'nsjo';
  const bits = ruBits(p); if ((bits & 16) || ruAt(8, p).length || ruAt(37, p).length) return null;   // (the Oslo fjord and its no-fishing areas: cod is banned there, 5.28; nothing is free)
  if ((bits & 1) && ruSeaNo(p)) return 'sorfri';   // inside the baseline east of the line: no quota (03d-quota.js)
  if ((bits & 1) || !(bits & 64) || !ruSkag(p, bits)) return null;
  const len = q.len || 0; if (gear === 'juksa' && len > 0 && len < 11 && ruIn2(ruMD(q.H == null ? S.t / 60 : q.H), 401, 630) && bladB() && sorLeft('skag4') > 0) return 'skag4';
  return sv ? 'skagsv' : 'skag';
}
// where the cod is a bycatch only (not on a cap): the first trip keeps its field out of it (ui/08c-start.js)
const ruBycOnly = q => { const k = ruByc(q); return k && RU_BYC[k].share < 1 ? k : null; };
// whether the caps south of 62° N are taken, for the keys of what is kept (the answer changes the day one fills)
const ruCapKey = () => (sorLeft('nsjo') > 0 ? 'n' : '') + (sorLeft('skag4') > 0 ? 's' : '');
// the cod over the share in a catch counted by ruByc: c = {kg (all the fish taken there), cod}
const bycOver = (k, c) => c && RU_BYC[k] ? Math.max(0, (c.cod || 0) - RU_BYC[k].share * (c.kg || 0)) : 0;
function ruBlockMsg(q){ const r = rulesAt(q), b = r.items.find(x => x.block && x.v === 'no'); return b ? gL(b.no, b.en) : null; }
// § 47 minimum sizes (cm) where you are, for the species the game has
function ruMinSizeNo(sp, p){
  if (sp === 'snokrabbe') return 9.5;   // (§ 47: 9.5 cm, measured over the widest part of the shell, § 46)
  return MIN47[sp] ? min47Cm(sp, p) : null;   // § 47 for the fish: the fishing's own table (02-species-gear.js, steg 59)
}
// the limits on gear in the sea inside the fjord lines where p is (§ 33, § 33a), or null outside them
function fjordLimitsNo(p, H){ const b = ruBits(p); if (!(b & 2)) return null; const winter = ruIn2(ruMD(H == null ? S.t / 60 : H), 1101, 430);
  return {nets:80, hooks:winter && (b & 32) ? null : 5000}; }
// R3: what the HUD, the Regler app and the chart's rule layer show. The short label of each reason, and the question asked for your
// boat where she is: her length, the gear she is rigged with, and halibut when you fish for it (otherwise any species)
const RU_SHORT = {trl12:['Ikke trål innenfor 12 nm', 'No trawl within 12 nm'], trl62:['Trål lov fra 6 nm', 'Trawl allowed from 6 nm'], trl62s:['Trålkvotene gjelder nord for 62°', 'Trawl quotas hold north of 62°'], trl56a:['Trålforbud til 20. mars', 'No trawl until 20 March'], trl56b:['Storegga: ikke trål over 35 m', 'Storegga: no trawl over 35 m'], trl15:['Bare bifangst i trål', 'Bycatch only in the trawl'], trlsna:['Snabeluer er åpent', 'Beaked redfish is open'], trlsnab:['Snabeluer: bare bifangst', 'Beaked redfish: bycatch only'], korall:['Vernet korallrev', 'Protected coral reef'], bk8:['Blåkveite på fartøykvoten', 'Greenland halibut: vessel quota'],
  lb28:['Lange og brosme over 28 m', 'Ling and tusk over 28 m'], f26:['Ikke autoline innenfor 4 nm', 'No autoline within 4 nm'], f26b:['Ikke autoline innenfor 10 nm nå', 'No autoline within 10 nm now'], f31:['Ikke torsk her', 'No cod here'], j32b:['Ikke innenfor grunnlinja', 'Not inside the baseline'], j32c:['Ikke innenfor 4 nm', 'Not within 4 nm'],
  henn:['Henningsværboksen er stengt', 'The Henningsvær box is closed'], borg:['Borgundfjorden er stengt', 'Borgundfjorden is closed'], stengt:['Stengt felt', 'Closed field'],
  gyte:['Gytefeltet er stengt', 'The spawning area is closed'], gyte18:['Gyteområdet er stengt', 'The spawning area is closed'], opp19:['Oppvekstområde: bare juksa og garn', 'Nursery area: jig and nets only'], opp19g:['Oppvekstområde: garn minst 160 mm', 'Nursery area: nets 160 mm and up'],
  nsjoby:['Nordsjøen: torsk bare bifangst', 'North Sea: cod as bycatch only'], null:['Nullfiskeområde', 'No-fishing area'], oslo:['Ikke torsk i Oslofjorden', 'No cod in the Oslo fjord'],
  oslog:['Bare håndredskap her', 'Hand gear only here'], lopp:['Verneområde', 'Protected area'], kv39:['Kveita er fredet', 'Halibut is protected'], kv40:['Forbudsområde for kveite', 'No-fishing area for halibut'],
  uer39:['Uer er ikke lov', 'Redfish not allowed'], f33:['Høyst 5 000 kroker', 'At most 5,000 hooks'], f33a:['Høyst 80 torskegarn', 'At most 80 cod nets'], j32by:['Bifangst høyst 20 %', 'Bycatch at most 20%'],
  lofot:['Felleshav: om bord 10–17', 'Common ground: aboard 10–17'], lofotl:['Linefelt i Lofotfisket', 'Line field in the Lofoten fishery'], lofots:['Snurrevadfelt i Lofotfisket', 'Seine field in the Lofoten fishery'], lofotv:['Felleshav: snurrevad 10–17', 'Common ground: seine 10–17'],
  snvf:['Ikke snurrevad i fjordene', 'No seine in the fjords'], snvfd:['Snurrevad: liten not', 'Seine: small net'], snv50a:['Ikke snurrevad til 15. juni', 'No seine until 15 June'], snvg:['Snurrevad innenfor 4 nm', 'Seine within 4 nm'], snvb:['Ikke breiflabb med snurrevad', 'No anglerfish with seine'], snvn:['Ikke torsk kl. 20–06', 'No cod 20–06'], snvl:['Lokalt forbud mot snurrevad', 'Local ban on seine'], snvnl:['Ikke snurrevad kl. 18–08', 'No seine 18–08'], snvu:['Uer er bare bifangst', 'Redfish as bycatch only'], raet:['Raet: egne regler', 'Raet: own rules'], oslot:['Høyst 10 teiner', 'At most 10 pots'],
  kr47:['Sjøkreps', 'Norway lobster'], lp4:['Leppefisket er stengt', 'The wrasse fishery is closed'], lp3:['Leppefisk', 'Wrasse'], hu8:['Fredningstid for hummer', 'Lobster closed season'], hu10:['Hummer', 'Lobster'], hf1:['Fredningsområde for hummer: bare juksa', 'Lobster reserve: jig only'], hf2:['Fredningsområde for hummer: ingen teiner', 'Lobster reserve: no pots'], hf4:['Fredningsområde for hummer: ingen hummerteiner', 'Lobster reserve: no lobster pots'], kc2:['Kvoteområde for kongekrabbe', 'King crab quota area'], kc10:['Stengt for kongekrabbe', 'Closed to king crab'], kc5:['Fritt fiske: alt landes', 'Free fishing: land all'], tk47:['Taskekrabbe: minstemål', 'Brown crab: minimum size'],
  bk1000:['Over 1000 m: egen tillatelse', 'Over 1000 m: permit needed'], bk5o:['Blåkveite: direktefiske åpent', 'Greenland halibut: open'], bk5c:['Blåkveite: bare bifangst', 'Greenland halibut: bycatch only'],
  bkB:['Blåkveite: krever blad B', 'Greenland halibut: needs blad B'], bk7:['Blåkveite: bare bifangst over 28 m', 'Greenland halibut: bycatch only over 28 m'],
  f31h:['Andre arter enn torsk er lov', 'Species other than cod allowed'], f31a:['Andre arter enn torsk er lov', 'Species other than cod allowed'], f33b:['Ingen krokgrense nå', 'No hook limit now'],
  sv0:['Svalbard: torsk og hyse', 'Svalbard: cod and haddock'], sv1:['Svalbard: på kvoten', 'Svalbard: on your quota'], sv2:['Ikke sei ved Svalbard', 'No saithe at Svalbard'], sv3:['Ikke denne arten her', 'Not this species here'],
  sv58:['Forbudt område ved Svalbard', 'Closed area at Svalbard'], vme:['Stengt for bunnredskap', 'Closed to bottom gear'], vmen:['Nytt fiskeområde: tillatelse', 'New fishing area: permit'],
  jm0:['Jan Mayen: torsk og hyse forbudt', 'Jan Mayen: cod and haddock banned'], jm1:['Jan Mayen: kartleggingsfiske', 'Jan Mayen: survey fishery'], jm3:['Ikke sei her', 'No saithe here'], jm4:['Ikke denne arten her', 'Not this species here'],
  int1:['Internasjonalt farvann', 'International waters'], int2:['Ikke denne arten her', 'Not this species here'], ru0:['Russisk sone: krever lisens', 'Russian zone: licence needed'],
  ru1:['Russisk sone: på kvoten', 'Russian zone: on your quota'], ru2:['Ikke sei her', 'No saithe here'], ru3:['Ikke denne arten her', 'Not this species here'], is0:['Islandsk sone er stengt', 'The Icelandic zone is closed'],
  gl0:['Grønlandsk sone: krever lisens', 'Greenland zone: licence needed'], gl1:['Grønlandsk sone: fartøykvote', 'Greenland zone: vessel quota'], gl2:['Grønlandsk sone: ingen kvote', 'Greenland zone: no quota'],
  fo0:['Færøysk sone: krever lisens', 'Faroese zone: licence needed'], fo1:['Færøysk sone: ikke for deg', 'Faroese zone: not for you'], fo2:['Lange stoppet', 'Ling stopped'], fo3:['Færøysk sone: lange og brosme', 'Faroese zone: ling and tusk'], fo4:['Bare bifangst her', 'Bycatch only here'],
  gb0:['Britisk sone: krever lisens', 'British zone: licence needed'], gb2:['Britisk sone: blåkveite', 'British zone: Greenland halibut'], gb2x:['Bare bifangst her', 'Bycatch only here'], gb6:['Britisk sone: lange og brosme', 'British zone: ling and tusk'],
  gb6x:['Bare bifangst her', 'Bycatch only here'], gb4:['Britisk sone: Nordsjøen', 'British zone: North Sea'], gb4x:['Ikke denne arten her', 'Not this species here'], dk0:['Ikke sjekket: stengt', 'Not checked: closed'], xx0:['Utenfor spillets farvann', 'Off the game\'s waters'],
  sk0:['Krever snøkrabbetillatelse', 'Snow crab permit needed'], sk1:['Ikke snøkrabbe innenfor 12 nm', 'No snow crab within 12 nm'], sk2:['Annet lands sokkel', 'Another country\'s shelf'], sk3:['Snøkrabbe stengt', 'Snow crab closed'], sk4:['Snøkrabbe: lov', 'Snow crab: allowed'],
  sk5:['Bløtkrabbe: skift felt', 'Soft crab: change field'], sk6:['Høyst 8 000 teiner', 'At most 8,000 pots'], sk7:['Bare teiner', 'Pots only'],
  f27:['Ikke krabbeteiner innenfor 4 nm', 'No crab pots within 4 nm'], f27b:['Ikke krabbeteiner innenfor 6 nm nå', 'No crab pots within 6 nm now'],
  skag:['Ikke torsk i Skagerrak her', 'No cod in the Skagerrak here'], skag4:['Skagerrak: juksa, høyst 3 t torsk', 'Skagerrak: jig, at most 3 t cod'], skag5:['Høyst 5 % torsk som bifangst', 'At most 5% cod as bycatch'], skagby:['Over 5 % torsk: flytt', 'Over 5% cod: move']};
// (the seine is banned by the hour some places, 03e: 20-06, 18-08 and 10-17, so what is kept of its answers is kept for the hour)
const ruHr = gear => gear === 'snurrevad' ? Math.floor(S.t / 60) : '';
function ruCtx(){ const b = S.boat; return {p:b.status === 'port' && typeof portById === 'function' && b.port ? portById(b.port).p : b.pos, len:BOAT.len, gear:b.kast ? 'snurrevad' : BOAT.tral ? 'tral' : b.rig || 'juksa', hav:S.lic && S.lic.hav ? S.lic.id : null,
  sp:b.rig === 'teiner' ? potSp(undefined, undefined, b.pos) : S.target === 'kveite' ? 'kveite' : null, hand:!(S.equip && S.equip.jukse > 0)}; }
// the answer for your boat now, kept for 10 game minutes and 50 m
let RU_NOW = null;
function ruNow(){ const q = ruCtx(), k = [q.len, q.gear, q.sp, q.hand, q.hav, ruZlicKey(), bladB(), ruCapKey(), ruHr(q.gear), q.sp === 'hummer' && S.humReg ? S.humReg.nr + S.humReg.y : ''].join('|');   // (S4: the lobster's participant number once signed up)
  if (RU_NOW && RU_NOW.k === k && Math.abs(RU_NOW.t - S.t) < 10 && Math.hypot(RU_NOW.p.x - q.p.x, RU_NOW.p.y - q.p.y) < 0.05) return RU_NOW.r;
  const r = rulesAt(q); RU_NOW = {k, t:S.t, p:{x:q.p.x, y:q.p.y}, r}; return r; }
const ruShort = it => it ? gL(...(RB.kort[it.k] || [it.no, it.en])) : '';
// the chart's rule layer: the answer for your boat on a 250 m grid, a 10 km block at a time (40 x 40), 0 ok, 1 warn, 2 no; only at sea
// (Ø3c, 09.11.2026: the key's tail, what the answer hangs on besides the block, is made once a paint by the chart, ruLayerTail, and
// the blocks are kept by number under it; «hele landet» asks for 55 567 blocks a paint, and the tail made for each, with the zone
// licences and the date, was most of the chart's first picture there. A new tail starts the store afresh. budget: performance.now()
// at which the paint stops working blocks out, or an object {end} that is marked over once it is passed, so the rest are not timed)
const RU_LAYER = new Map(); let RU_LTAIL = '';
const ruLayerTail = q => [q.len, q.gear, q.sp, q.hand, q.hav, ruZlicKey(), bladB(), ruCapKey(), ruMD(S.t / 60), ruHr(q.gear)].join('|');
function ruLayerBlock(bx, by, q, budget, tail){
  if (tail == null) tail = ruLayerTail(q);
  if (tail !== RU_LTAIL){ RU_LAYER.clear(); RU_LTAIL = tail; }
  const key = (bx + 32768) * 65536 + by + 32768; let A = RU_LAYER.get(key); if (A) return A;
  if (budget){ if (typeof budget === 'object'){ if (budget.over || (performance.now() > budget.end && (budget.over = true))) return null; } else if (performance.now() > budget) return null; }
  A = new Uint8Array(1600); const rank = {no:2, warn:1, ok:0};
  for (let j = 0; j < 40; j++) for (let i = 0; i < 40; i++){ const p = {x:bx * 10 + (i + 0.5) * 0.25, y:by * 10 + (j + 0.5) * 0.25};
    if (isLandFar(p)){ A[j * 40 + i] = 3; continue; }
    const r = rulesAt({p, H:S.t / 60, len:q.len, gear:q.gear, sp:q.sp, hand:q.hand, hav:q.hav}); A[j * 40 + i] = rank[r.v] || 0; }
  if (RU_LAYER.size > 400) RU_LAYER.delete(RU_LAYER.keys().next().value);
  RU_LAYER.set(key, A); return A;
}
// R4 (05.10.2026, Jonas: «Ja, kjør på»): a warning before the mistake, not after it. The question for a planned stop: a fishing point
// asks for the jig (the boat jigs on its fishing hours), a point that sets gear asks for that gear
function ruWpQ(w){ const c = ruCtx(), p = {x:w.x, y:w.y};
  if (w.act && (w.act.op === 'set' || w.act.op === 'cycle') && w.act.kind){ const k = w.act.kind; return {p, len:c.len, gear:k === 'teine' ? 'teiner' : k, sp:k === 'teine' ? potSp(undefined, undefined, p) : null, hand:c.hand, hav:c.hav}; }
  return {p, len:c.len, gear:'juksa', sp:S.target === 'kveite' ? 'kveite' : null, hand:c.hand, hav:c.hav}; }
// what stops the boat at a planned stop (null when it may fish or set there), kept per point, boat and day
const RU_WP = new Map();
function ruWpMsg(w){
  if (!RU.ok || !w || w.port || !((w.fish || 0) > 0 || (w.act && (w.act.op === 'set' || w.act.op === 'cycle')))) return null;
  const q = ruWpQ(w), k = [q.p.x.toFixed(3), q.p.y.toFixed(3), q.len, q.gear, q.sp, q.hand, q.hav, ruZlicKey(), bladB(), ruCapKey(), S.lang, ruMD(S.t / 60), ruHr(q.gear)].join('|');
  if (RU_WP.has(k)) return RU_WP.get(k);
  const m = ruBlockMsg(q); if (RU_WP.size > 300) RU_WP.delete(RU_WP.keys().next().value); RU_WP.set(k, m); return m;
}
// the nearest place within maxKm where the question q is not stopped, at sea: rings out from p, sixteen ways round (null if none)
function ruOpenNear(p, q, maxKm){
  for (const r of [0.15, 0.3, 0.5, 0.75, 1, 1.5, 2, 3, 4, 5]){ if (r > maxKm) break; let best = null;
    for (let i = 0; i < 16; i++){ const a = i * Math.PI / 8, c = {x:p.x + Math.sin(a) * r, y:p.y - Math.cos(a) * r};
      if (isLandUI(c) || ruBlockMsg({...q, p:c})) continue; best = c; break; }
    if (best) return best; }
  return null;
}
// the first time a rule concerns your boat at sea, a tip about it: a message in the phone with the whole text and where it comes from,
// and a short word on the screen (S.ruSeen keeps the ones told; not in «Første tur», which has enough to say)
function ruTips(){
  if (!RU.ok || (typeof tutOn === 'function' && tutOn())) return;
  const b = S.boat; if (!['sailing', 'fishing', 'idle'].includes(b.status) || b.port) return;
  const seen = S.ruSeen || (S.ruSeen = {}), r = ruNow(), it = r.items.find(i => (i.v === 'no' || i.v === 'warn') && seen[i.k] == null); if (!it) return;
  seen[it.k] = S.t || 1;
  msg('Regler', it.no + ' (' + it.ref + ') Regler-appen viser hva som gjelder der du er, og regellaget i kartplotteren viser det på kartet.',
    it.en + ' (' + it.ref + ') The Regler app shows what applies where you are, and the rule layer in the chart plotter shows it on the chart.');
  if (typeof toast === 'function') toast(gL('Ny regel her: ', 'A new rule here: ') + ruShort(it) + gL('. Se meldingen i telefonen.', '. See the message in the phone.'));
}
// the rules told plainly, each with its source: the cards of the Rules app's «Lær mer» (RB.laer, 01f-land.js), and the handbook's search
// finds each (PHONE.laer): [heading no, en, text no, en, source, url, true when it stands first; the rest is under «Mer» until stage 4]
const LAER_NO = [
  ['Fjordlinjene', 'The fjord lines', 'Fra Stad til Russland går det rette linjer over fjordmunningene. Innenfor dem gyter og vokser kysttorsken opp. Der kan båter på 15 m eller mer ikke fiske torsk, du kan ha høyst 80 torskegarn og fiske med høyst 5 000 kroker i døgnet, og snurrevad er forbudt.', 'From Stad to Russia straight lines cross the fjord mouths. Inside them the coastal cod spawns and grows up. There boats of 15 m or more may not fish cod, you may have at most 80 cod nets and fish at most 5,000 hooks a day, and Danish seine is banned.', 'Høstingsforskriften kap. VI og vedlegg 4', 'https://lovdata.no/forskrift/2021-12-23-3910', true],
  ['Grunnlinja og nautiske mil', 'The baseline and nautical miles', 'Grunnlinja er rette linjer mellom de ytterste skjærene. Avstander til havs måles fra den, i nautiske mil (1 nm = 1 852 m). Innenfor grunnlinja er indre farvann, og territorialgrensa går 12 nm ut.', 'The baseline is straight lines between the outermost skerries. Distances at sea are measured from it, in nautical miles (1 nm = 1,852 m). Inside it are inner waters, and the territorial limit is 12 nm out.', 'Kartverket, Norges maritime grenser', 'https://kartkatalog.geonorge.no/metadata/e106adf4-c9d8-4fce-a9b5-7886a4126d23'],
  ['Båtlengde og kysttorsk', 'Boat length and coastal cod', 'Jo større båt, jo lenger ut: 21–27,99 m kan ikke fiske torsk, hyse og sei innenfor grunnlinja, og 28 m og over ikke innenfor 4 nm, nord for 62° N. I Vestfjorden og sør for den, og i Finnmark deler av året, er det unntak.', 'The bigger the boat, the further out: 21–27.99 m may not fish cod, haddock and saithe inside the baseline, and 28 m and over not within 4 nm, north of 62° N. In and south of Vestfjorden, and in Finnmark part of the year, there are exceptions.', 'J-209-2026 § 32', 'https://www.fiskeridir.no/Yrkesfiske/Regelverk-og-reguleringer/J-meldinger/Gjeldende-J-meldinger/j-209-2026'],
  ['Minstemål', 'Minimum sizes', 'Fisk under minstemålet skal ikke fiskes, og velger du feltet godt, får du lite av den; den som kommer opp, slippes ut igjen. Torsk nord for 62° N: 44 cm, men 55 cm innenfor 4 nm av grunnlinjene; sør for 62° N 40 cm. Hyse 40 cm (sør 32), sei 45 cm (sør 40), uer 30 cm (32 innenfor 12 nm), blåkveite 45 cm, kveite 84 cm og 7,2 kg. Lyr, lange og brosme har intet minstemål. Kongekrabbe vest for 26° Ø har intet minstemål, og all skal landes.', 'Fish under the minimum size must not be caught, and choosing your ground well keeps it few; what comes up is let go. Cod north of 62° N: 44 cm, but 55 cm within 4 nm of the baselines; south of 62° N 40 cm. Haddock 40 cm (south 32), saithe 45 cm (south 40), redfish 30 cm (32 within 12 nm), Greenland halibut 45 cm, halibut 84 cm and 7.2 kg. Pollack, ling and tusk have no minimum size. King crab west of 26° E has no minimum size, and all of it must be landed.', 'Høstingsforskriften § 47', 'https://lovdata.no/forskrift/2021-12-23-3910', true],
  ['Fredningstider', 'Closed seasons', 'Kveita er fredet nord for 62° N fra 20. desember til 20. april, og sør for 62° N hele året. Uer kan nord for 62° N bare fiskes med juksa fra båt under 15 m, fra 1. juni til 31. august.', 'Halibut is protected north of 62° N from 20 December to 20 April, and south of 62° N all year. North of 62° N redfish may only be fished by jig from a boat under 15 m, 1 June to 31 August.', 'Høstingsforskriften § 39', 'https://lovdata.no/forskrift/2021-12-23-3910', true],
  ['Stengte felt', 'Closed fields', 'Fiskeridirektoratet stenger felt der det er mye småfisk, ofte for ett redskap om gangen. Det kunngjøres i J-meldinger. Sjekk før du setter redskap.', 'The Directorate of Fisheries closes grounds with much small fish, often for one gear at a time. It is announced in J-messages. Check before you set gear.', 'J-meldinger', 'https://www.fiskeridir.no/yrkesfiske/j-meldinger', true],
  ['Lofoten og Henningsvær', 'Lofoten and Henningsvær', 'Henningsværboksen er stengt 1.1–30.6 for båter over 11 m. I de fleksible felleshavene i Lofotfisket skal faste redskap være om bord fra kl. 10 til 17, så alle får plass.', 'The Henningsvær box is closed 1.1–30.6 for boats over 11 m. In the flexible common grounds of the Lofoten fishery fixed gear must be aboard from 10:00 to 17:00, so everyone has room.', 'J-209-2026 § 32 og J-236-2025', 'https://www.fiskeridir.no/Yrkesfiske/Regelverk-og-reguleringer/J-meldinger/Gjeldende-J-meldinger/j-209-2026'],
  ['Havet utenfor kysten', 'The sea off the coast', 'Ved Svalbard fisker norske fartøy torsk og hyse på kvotene sine, men innenfor 20 nm rundt Bjørnøya og 15–20 nm på vestsiden av Spitsbergen er alt fiske forbudt. Ved Jan Mayen er torsk og hyse forbudt, unntatt et kartleggingsfiske med line. I Smutthullet og annet internasjonalt farvann gjelder kvoten nord for 62° N. I russisk, grønlandsk, færøysk og britisk sone trenger du lisens (Kvote → Papirer), og bare de artene og fartøygruppene avtalen gir, med Norges kvote i sonen som et felles tak. Islandsk sone er stengt.', 'At Svalbard Norwegian vessels fish cod and haddock on their quotas, but within 20 nm round Bjørnøya and 15–20 nm on the west side of Spitsbergen all fishing is banned. At Jan Mayen cod and haddock are banned, except a survey fishery by line. In the Loophole and other international waters the quota north of 62° N holds. In the Russian, Greenland, Faroese and British zones you need a licence (Kvote → Papers), and only the species and vessel groups the agreement gives, with Norway\'s quota in the zone as a shared ceiling. The Icelandic zone is closed.', 'Høstingsforskriften § 58, J-248-2025, J-61-2026, J-94-2026, J-133-2026, J-177-2026', 'https://www.fiskeridir.no/yrkesfiske/j-meldinger'],
  ['Sør for 62° N', 'South of 62° N', 'I gytefeltene for kysttorsk i sør er alt fiske forbudt 1.1–30.4. I Oslofjorden er det forbudt å fiske torsk hele året, og bare håndsnøre og stang er lov for fisk.', 'In the coastal cod spawning areas in the south all fishing is banned 1.1–30.4. In the Oslo fjord fishing cod is banned all year, and only hand line and rod are allowed for fish.', 'Forskrift om fredningsområder for kysttorsk og Oslofjordforskriften', 'https://www.fiskeridir.no/fritidsfiske/artar/vern-av-kysttorsk-i-soer'],
  // (#341) live fish over the quota goes back to the sea (core/02-species-gear.js relLive, REL_RULE), and (steg 162, V2 of
  // docs/planer/vederlag-tilsiktet.md) the compensation for catch over the quota, every boat's (core/05-vessels.js TI_RULE): laerNo
];
const laerNo = () => LAER_NO.concat([
  ['Levende fisk over kvoten', 'Live fish over the quota', REL_RULE.long[0], REL_RULE.long[1], 'Høstingsforskriften § 51 a', 'https://lovdata.no/forskrift/2021-12-23-3910', true],
  ['Fangst over kvoten', 'Catch over the quota', TI_RULE[0], TI_RULE[1], 'Forskrift om inndraging av fangst, ' + TI_REF, TI_URL, true]
]);
laerNo.mer = ['Mer: større båter, Lofoten, havet og sør for 62° N', 'More: bigger boats, Lofoten, the ocean and south of 62° N'];
// «Hvor du er» in the Rules app (RB.sted): the zone, the fjord lines, the baseline, the statistics area and the minimum sizes at p, as rows
// [[heading no, en], [text no, en], [small text no, en] or nothing]
function stedNo(p){ const z = insideFjord(p) ? ruZone(p) : null, nm = blNm(p), hom = ruHom(p), lok = ruLok(p), ln = z && z.l.filter(x => x[0] === 'F').slice(0, 2).map(ruLineName).filter(Boolean);
  const sea = ruSea(p), stat = [['Statistikkområde', 'Statistics area'], ['', ''].map((x, i) => (hom || '–') + (lok ? ' · ' + ['lokasjon ', 'location '][i] + lok : ''))], sted = c => RU_SEA[c] || ['', ''];
  if (sea && sea !== 'no') return [[['Sone', 'Zone'], sted(sea)], stat];
  return [[['Sone', 'Zone'], sea === 'no' ? sted('no') : ['Norsk sjøterritorium (innenfor 12 nm)', 'Norway\'s territorial sea (within 12 nm)']],
    [['Fjordlinjene', 'Fjord lines'], insideFjord(p) ? ['innenfor', 'inside'] : ['utenfor', 'outside'], insideFjord(p) && ln && ln.length ? [' · ' + ln.join(', '), ' · ' + ln.join(', ')] : null],
    [['Grunnlinja', 'Baseline'], insideBaseline(p) ? ['innenfor', 'inside'] : [fmt(nm, 1) + ' nm utenfor', fmt(nm, 1) + ' nm outside']], stat,
    [['Minstemål her', 'Minimum sizes here'], ['', ''].map((x, i) => [['torsk', 'torsk', 'cod'], ['hyse', 'hyse', 'haddock'], ['sei', 'sei', 'saithe']].map(q => q[i + 1] + ' ' + ruMinSize(q[0], p) + ' cm').join(', ') + [', blåkveite 45 cm, kongekrabbe vest for 26° Ø ingen', ', Greenland halibut 45 cm, king crab west of 26° E none'][i])]]; }
