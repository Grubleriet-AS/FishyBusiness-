// ===== the fish receivers along the whole coast as harbours (05.10.2026, M2 of the coast plan) =====
// Jonas 04.10.2026: «alle nye brukere skal få bestemme selv hvor i landet de ønsker å starte spillet ... salgslaget på telefonen må vise
// de 8-10 nærmeste fiskemottakene slik at spillet fungerer for folk uansett hvor de er». The register (src/data/mottak.json, made by
// tools/mottak/mottak.py from Fiskeridirektoratet's buyer register and landing notes, with Kartverket's postal towns) has every
// receiver; the ones a coastal fisher can sell to become harbours here: a fixed plant (ordinary or quay seller) at a quay, that takes in at
// least 10 t a year of the game's species, from small boats (5 % or more) or by conventional gear (30 % or more). Receivers within 1.2 km of
// each other are one harbour (the biggest names it); those within 2 km of a harbour of Senja's own are that harbour (it keeps its
// hand-made quay and unit, and takes the register's price index). Names are the postal town, with the side of the first (north, south,
// east, west) where two harbours would have the same name. No company names are kept anywhere (Jonas 07.10.2026: «vi må fjerne alle
// ekte firma-navn fra fiskemottakene ... Jeg orker ikke å bli saksøkt»): the register's file has none, and a receiver is its place.
// The quay is the register's face (q: the point, the normal's angle, the length; tools/mottak/mottak.py snap), as a QUAYS entry in
// 07-harbours.js, and a harbour unit stands on it (UNITS, 01-world.js; its berths are the unit's); the harbour point lies 15 m out from
// its middle and the shore point 30 m in. The price factor is the receiver's price
// index (what it paid against the month's average, by kilo over the game's species) halfway to 1, between 0.94 and 1.06. Every coast
// harbour has fuel, and every plant sells ice (Jonas 07.10.2026: «Fiskemottaket - kun levering av fisk, salg av is og agn»).
let MOTTAK = null; onCoast(D => { MOTTAK = D.mottak; });
const COAST_WF = ['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme', 'uer', 'kveite', 'kongekrabbe', 'krabbe'];
const HAV_SP = ['sild', 'makrell', 'snokrabbe'];   // the ocean species the register counts per receiver (tools/mottak/mottak.py hav)
// ---- the registration mark (Malerverkstedet, 07.10.2026): the county's letters, a serial number and the municipality's letters,
// painted on both sides of the hull near the stem (ervervstillatelsesforskriften §§ 22–23, FOR-2012-12-07-1144). The letters are those
// most vessels of the home harbour's municipality carry (tools/regmerke/regmerke.py, from Fiskeridirektoratet's landing notes); the
// number is one no real vessel there has, so no player's boat wears a real boat's mark. A boat keeps hers (b.reg); a number of one's own
// choosing (the paint shop's «ønskenummer») replaces it. Two players may wear the same number (Jonas 07.11.2026: «to ulike spillere skal
// kunne ha samme nummer om de ønsker, men når de tildeles tilfeldige nummer må vi etterstrebe å skape variasjon»), so the number the game
// gives is drawn at random (regDraw); it came from the boat's name, id and type, and everyone with the same home, boat and name wore one. ----
let REGM = null; onCoast(D => { REGM = D.regmerke; });
// the home harbour's municipality: a coast harbour is a plant's ('m' + its id, with its municipality), the old Senja harbours are named
// here (Sommarøy and Brensholmen are in Tromsø), anything else takes the nearest plant's
const PORTK = {finnsnes:'senja', botnhamn:'senja', husoy:'senja', senjahopen:'senja', gryllefjord:'senja', torsken:'senja', frovag:'senja', sommaroy:'tromsø', brensholmen:'tromsø'};
function regLetters(pt){
  if (!REGM || !REGM.k || !MOTTAK || !MOTTAK.m || !pt) return null;
  const own = PORTK[pt.id] || (/^m/.test(pt.id) && (MOTTAK.m.find(m => 'm' + m.id === pt.id) || {}).k); if (own && REGM.k[own]) return REGM.k[own];
  let best = null, bd = Infinity; for (const m of MOTTAK.m){ const e = REGM.k[m.k]; if (!e) continue; const d = Math.hypot(m.p[0] - pt.p.x, m.p[1] - pt.p.y); if (d < bd){ bd = d; best = e; } }
  return best;
}
function regUsed(f, k, n){ const e = REGM && Object.values(REGM.k).find(x => x[0] === f && x[1] === k); return !!(e && e[2].includes(n)); }
function regOf(b){
  if (b.reg && b.reg.f) return b.reg;
  const hp = portById(S.home || HOME0) || PORTS[0], e = regLetters(hp); if (!e) return null;
  return b.reg = {f:e[0], n:regDraw(e), k:e[1]};
}
// a number from 100 to 999 that no real vessel of the municipality has (REGM.k entry e), each as likely; at least 817 are free anywhere
function regDraw(e){
  const used = new Set(e[2]), free = []; for (let n = 100; n <= 999; n++) if (!used.has(n)) free.push(n);
  if (free.length) return free[Math.floor(Math.random() * free.length)];
  let n = 1000; while (used.has(n) && n < 9999) n++; return n;
}
const regText = r => r ? r.f + '-' + r.n + '-' + r.k : '';
// the call sign (kjenningssignal, FOR-2002-06-27-754, read on Lovdata 05.11.2026; Ø11.5): § 5 gives one to fishing vessels from 10.67 m
// (and the registered ships, which all ours from 15 m are), two letters and four digits under 15 m, as VH5150 (Store norske leksikon),
// and § 9 has it painted on the outside of the hull. Ours are from Norway's block as the fishing fleet's are (LF, LG, LH, LK, LM) and
// never one a real vessel carries: REGM.c is the call signs in Fiskeridirektoratet's landing notes 2024-2025 (tools/regmerke). It belongs
// to the vessel (b.call), not to the owner as the registration mark does, so a boat traded in leaves hers behind (switchVessel)
const CALLP = ['LF', 'LG', 'LH', 'LK', 'LM'];
const callNeeded = type => !!VESSELS[type] && VESSELS[type].len >= 10.67;
function callFree(p, n){ const u = REGM && REGM.c && REGM.c[p]; return !(u && u.includes(n)); }
function callOf(b){
  if (!b || !callNeeded(b.type)) return null;
  if (b.call && /^L[A-N]\d{4}$/.test(b.call) && callFree(b.call.slice(0, 2), +b.call.slice(2))) return b.call;
  let h = 7; for (const c of String(S.boatName || '') + (S.cur || '') + (b.type || '')) h = (h * 31 + c.charCodeAt(0)) >>> 0;
  const p = CALLP[h % CALLP.length]; let n = 1000 + Math.floor(h / CALLP.length) % 9000;
  for (let i = 0; i < 9000 && !callFree(p, n); i++) n = n >= 9999 ? 1000 : n + 1;
  return b.call = p + n;
}

const COASTQ = {};
// the sizes of plant (plantLooks below): tonnes a year from which a place has a middling one, and from which it has a factory; and the colours of each
const PLANT_MID = 250, PLANT_BIG = 3500, PLANT_COLS = 4;
// (a quay with no depth in the register or the map counts as 3 m, a guess; also the fleet's berths, 07-harbours.js quayFit)
const QUAY_DEPTH_UNKNOWN = 3;
let STEDER_D = null; onCoast(D => { STEDER_D = D.steder; });   // the shops and yards (06c-steder.js), here so the plants below can keep 1.5 km to them
// the plants that buy Greenland halibut, once the rulebook is in (called by 09j-kystvakt.js, after Norway's): in Norway every plant north of
// 62° N (Jonas 07.10.2026: «Alle mottak skal kunne ta i mot blåkveite»), with what the register says it took in (kg, and in which
// months; else all year, the direct fishery's period decides)
const BKREG = [];
function bkMerk(){ for (const [p, mk, r] of BKREG.splice(0)) if (RB.kvote.blakveite(p, r.length > 0)) mk.sp.blakveite = {kg:r.reduce((a, v) => a + (v[0] || 0), 0), months:r.length ? r.reduce((a, v) => a | (v[3] || 0), 0) || 4095 : 4095}; }
onCoast(() => {
  if (!MOTTAK || !MOTTAK.m) return;
  const wf = x => COAST_WF.reduce((a, s) => a + ((x.sp[s] || [0])[0] || 0), 0);
  const conv = x => Object.entries(x.gear || {}).reduce((a, [k, v]) => a + (/Konv|Garn|Line|Jukse|Teine|Snurre/.test(k) ? v : 0), 0);
  const ok = MOTTAK.m.filter(x => (x.t === 'Ordinært anlegg' || x.t === 'Kaiselger') && x.q && wf(x) >= 10000 && (x.small >= 0.05 || conv(x) >= 0.3))
    .sort((a, b) => wf(b) - wf(a));
  const km = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1]);
  const groups = [];
  for (const x of ok){
    const g = groups.find(g => km(g.lead.p, x.p) < 1.2);
    if (g) g.rest.push(x); else groups.push({lead:x, rest:[], hav:[]});
  }
  // the ocean fleet's plants (H0 of docs/planer/havsteget.md, 03.11.2026): a fixed plant at a quay that takes in 500 t a year or more of
  // the game's and the ocean species, a fifth of it or more from vessels of 28 m and over. One within 1.2 km of a harbour above is part of
  // it (its gear, share and quay count for the ocean vessels there); the rest are harbours of their own for the ocean vessels only
  // (havOnly: not a plant for the coast's boats, which see a harbour with fuel)
  const hkg = x => wf(x) + HAV_SP.reduce((a, s) => a + ((x.sp[s] || [0])[0] || 0), 0) + ((x.sp.blakveite || [0])[0] || 0);
  for (const x of MOTTAK.m.filter(x => (x.t === 'Ordinært anlegg' || x.t === 'Kaiselger') && x.q && !ok.includes(x) && (x.big || 0) >= 0.2 && hkg(x) >= 500000).sort((a, b) => hkg(b) - hkg(a))){
    // (within 1.5 km of a harbour it is part of it; a harbour of its own keeps 1.5 km to the shops, yards and rorbuer as every plant does,
    // docs/handelssteder.md; tools/steder/havflytt.py moved the shop in Rypefjord and the yard by Fiskarstrand øst for that, 03.11.2026)
    const g = groups.find(g => Math.min(km(g.lead.p, x.p), km(g.lead.q, x.q)) < 1.5);
    if (g){ g.hav.push(x); continue; }
    if (STEDER_D && STEDER_D.r && STEDER_D.r.some(r => Math.hypot(r[0] - x.p[0], r[1] - x.p[1]) < 1.5)) continue;
    groups.push({lead:x, rest:[], hav:[], havOnly:true});
  }
  const own = PORTS.slice(), used = {};
  for (const g of groups){
    const x = g.lead, all = [x, ...g.rest], kg = all.reduce((a, r) => a + wf(r), 0), withHav = all.concat(g.hav), qx = withHav.reduce((a, r) => r.q[3] > a.q[3] ? r : a, x);
    // the price index by kilo over the game's species
    let ws = 0, wi = 0; for (const r of all) for (const s of COAST_WF){ const v = r.sp[s]; if (v && v[2]){ ws += v[0]; wi += v[0] * v[2]; } }
    const idx = ws ? wi / ws : 1, pf = Math.round(clamp(1 + (idx - 1) * 0.5, 0.94, 1.06) * 1000) / 1000;
    // (the ocean step, H0 of docs/planer/havsteget.md, 03.11.2026: the gear groups it takes in, by kilo over the receivers; the share
    // landed from vessels of 28 m and over; the ocean species it takes; and its quay, the register's face, length and depth in m)
    const allKg = withHav.reduce((a, r) => a + (r.kg || 0), 0) || 1, gear = {};
    for (const r of withHav) for (const [gg, v] of Object.entries(r.gear || {})) gear[gg] = Math.round(((gear[gg] || 0) + v * (r.kg || 0) / allKg) * 1000) / 1000;
    const big = Math.round(withHav.reduce((a, r) => a + (r.big || 0) * (r.kg || 0), 0) / allKg * 1000) / 1000;
    const hsp = {}; for (const r of withHav) for (const s of HAV_SP){ const v = r.sp[s]; if (v) hsp[s] = (hsp[s] || 0) + (v[0] || 0); }
    const mk = {ids:all.map(r => r.id), hav:g.hav.map(r => r.id), k:x.k, kg:Math.round(kg), small:x.small, gear, big, hsp, q:[qx.q[3], qx.q[4]], tot:Math.round(withHav.reduce((a, r) => a + (r.kg || 0), 0)), boats:all.reduce((a, r) => a + (r.boats || 0), 0),
      sp:Object.fromEntries(COAST_WF.filter(s => all.some(r => r.sp[s])).map(s => [s, {kg:all.reduce((a, r) => a + ((r.sp[s] || [0])[0] || 0), 0), months:all.reduce((a, r) => a | ((r.sp[s] || [0, 0, 0, 0])[3] || 0), 0)}])), idx:Math.round(idx * 100) / 100};
    // what the register says it took in of Greenland halibut; whether it buys it is the coast's rulebook's (bkMerk below, for the orders)
    BKREG.push([{x:x.p[0], y:x.p[1]}, mk, all.map(z => z.sp.blakveite).filter(Boolean)]);
    // one of Senja's own harbours: it keeps its quay and unit and takes what the register knows
    const near = own.find(pt => dist(pt.p, {x:x.p[0], y:x.p[1]}) < 2);
    if (near){ if (!near.mk) near.mk = mk; if (UNITS[near.id] && !UNITS[near.id].l && longShips(near)) unitLong(UNITS[near.id]); continue; }
    const q = x.q, nx = Math.cos(q[2]), nz = Math.sin(q[2]), cx = q[0] * 1000, cz = q[1] * 1000, hl = Math.max(8, q[3] / 2), ux = -nz, uz = nx;
    let name = x.v || (x.k ? x.k.replace(/^./, c => c.toUpperCase()) : 'Mottak ' + x.id);
    // a second harbour in one town is named by the side of the first it lies on (the grid's x is east, y south); the register holds
    // no company names (Jonas 07.10.2026), so a harbour is only ever its place
    if (used[name]){ const f = used[name], dx = x.p[0] - f[0], dy = x.p[1] - f[1]; name += Math.abs(dx) > Math.abs(dy) ? (dx > 0 ? ' øst' : ' vest') : (dy > 0 ? ' sør' : ' nord'); for (let n = 2; used[name]; n++) name = name.replace(/ \d+$/, '') + ' ' + n; }
    used[name] = x.p;
    const id = 'm' + x.id;
    COASTQ[id] = {main:{a:[cx - ux * hl, cz - uz * hl], b:[cx + ux * hl, cz + uz * hl], n:[nx, nz]}};
    // the harbour unit from Blender on the register's face (Jonas 05.10.2026: «3 modeller av ulike typer fiskemottak ... plasseres
    // tilfeldig på stedene der fiskemottakene er på ekte»): its block behind the face, the basin in front; which plant stands there is
    // decided for the whole coast below (plantLooks; at random until steg 323, 29.12.2026)
    const U = {id, o:[cx, cz], u:[nz, -nx], n:[nx, nz], f:[27.4, -24.4, 27.4, -28.4, -27.4, -28.4, -27.4, -24.4], coastal:true};
    UNITS[id] = U; UNITA.push(U);
    PORTS.push({id, name, xy:[q[0], q[1]], shore:[q[0], q[1]], pier:true, fuel:true, ice:!g.havOnly, mottak:!g.havOnly, havOnly:!!g.havOnly, havMottak:true, pf, coast:{x:(cx - nx * 30) / 1000, y:(cz - nz * 30) / 1000},
      p:{x:Math.round(cx + nx * 15) / 1000, y:Math.round(cz + nz * 15) / 1000}, i:PORTS.length, mk, coastal:true});
    if (longShips(PORTS[PORTS.length - 1])) unitLong(U);
    // the plant posts orders too (03-simulation.js ordersTick, near where you fish): for what it takes in most of
    const csp = Object.entries(mk.sp).filter(([s]) => SPECIES[s] && !SPECIES[s].shell && !SPECIES[s].npc && s !== 'blakveite')   // its orders: 03-simulation.js bkPlant
      .sort((a, b) => b[1].kg - a[1].kg).map(e => e[0]).slice(0, 3);
    if (!g.havOnly) CUSTOMERS.push({id:'c' + id, no:'Mottaket i ' + name, port:id, sp:csp.length ? csp : ['torsk', 'sei', 'hyse'], big:true, q:'A', coastal:true});
  }
  // what stands at each plant, Senja's own too, and in which colours
  const L = plantLooks(UNITA.map(U => { const pt = PORTS.find(p => p.id === U.id), ll = natLL({x:U.o[0] / 1000, y:U.o[1] / 1000}); return {id:U.id, t:pt && pt.mk ? pt.mk.tot / 1000 : 0, k:pt && pt.mk ? pt.mk.kg / 1000 : 0, lat:ll.lat, lon:ll.lon, x:U.o[0] / 1000, y:U.o[1] / 1000}; }));
  for (const U of UNITA) if (L[U.id]){ U.v = L[U.id].v; U.c = L[U.id].c; }
});
// ===== which plant stands where (steg 323, 29.12.2026, docs/planer/bygg-2.md) =====
// Six plants (tools/harbour/mottak.py), two of a size: under PLANT_MID tonnes a year the small ones, d (old: a white gabled house, sheds, a
// quay on piles) and e (new: a steel hall and containers); up to PLANT_BIG b (old: a row of wharf houses) and a (new: a hall of panels);
// from there f (a factory of the 1960s) and c (new, with the cold store): all it takes in, the ocean vessels' herring and mackerel too. The place that
// takes in the most of what the coast's boats land has c, the biggest.
// Of the two, the old one more often where the old wharves still stand (Lofoten and Helgeland, the west and the south), the new one in
// Finnmark and north Troms, burnt down in 1944 and built again; but never the one its nearest neighbour has. Colours by the id, never the same
// house in the same colours as the nearest of its kind.
// L: [{id, t (tonnes a year), k (of it the coast's species), lat, lon, x, y (km)}]; gives {id: {v: the plant, c: its colours, 0–3}}, the same every time
function plantLooks(L){
  const out = {}, h = s => { let q = 2166136261; for (const ch of s) q = Math.imul(q ^ ch.charCodeAt(0), 16777619); q ^= q >>> 13; q = Math.imul(q, 0x5bd1e995); return ((q ^ (q >>> 15)) >>> 0) / 4294967296; };
  const pair = p => p.t >= PLANT_BIG ? 'fc' : p.t >= PLANT_MID ? 'ba' : 'de', old = p => p.lat > 69.6 && p.lon > 20 ? 0.25 : p.lat > 69.3 ? 0.45 : 0.62;
  const S0 = L.slice().sort((a, b) => b.t - a.t || (a.id < b.id ? -1 : 1)), next = {}, to = {}; for (const p of S0) to[p.id] = [];
  // each plant and its nearest: a chain with no odd rings, so two looks are enough to tell all neighbours apart when it is walked outwards
  // from the biggest in it
  for (const p of S0){ let b = null, d = Infinity; for (const q of S0) if (q !== p){ const e = Math.hypot(q.x - p.x, q.y - p.y) + (q.id < p.id ? 1e-6 : 0); if (e < d){ d = e; b = q; } } if (b){ next[p.id] = b; to[p.id].push(b); to[b.id].push(p); } }
  const kk = p => p.k == null ? p.t : p.k, top = S0.reduce((a, p) => !a || kk(p) > kk(a) ? p : a, null);
  for (const r of [top, ...S0]){
    if (!r || out[r.id]) continue; const Q = [[r, null]];
    while (Q.length){
      const [p, from] = Q.shift(); if (out[p.id]) continue; const w = pair(p); let v = p === top ? 'c' : h(p.id) < old(p) ? w[0] : w[1]; if (from && v === out[from.id].v) v = v === w[0] ? w[1] : w[0];
      out[p.id] = {v, c:0}; for (const q of to[p.id]) if (!out[q.id]) Q.push([q, p]);
    }
  }
  for (const [i, p] of S0.entries()){
    let b = null, d = Infinity; for (const q of S0.slice(0, i)) if (out[q.id].v === out[p.id].v){ const e = Math.hypot(q.x - p.x, q.y - p.y); if (e < d){ d = e; b = q; } }
    let c = Math.floor(h(p.id + 'farge') * PLANT_COLS); if (b && out[b.id].c === c) c = (c + 1 + Math.floor(h(p.id + 'f2') * (PLANT_COLS - 1))) % PLANT_COLS; out[p.id].c = c;
  }
  return out;
}
// the plants nearest to p (km), n of them: [{pt, d (km)}], nearest first (the Salgslaget app, the prices and the talk on the quay)
const PLANT_CACHE = {key:'', v:null};
function plantsNear(p, n = 10){
  const key = Math.round(p.x * 2) + ',' + Math.round(p.y * 2) + ',' + n;
  if (PLANT_CACHE.key === key) return PLANT_CACHE.v;
  const v = PORTS.filter(q => q.mottak).map(pt => ({pt, d:dist(pt.p, p)})).sort((a, b) => a.d - b.d).slice(0, n);
  PLANT_CACHE.key = key; PLANT_CACHE.v = v; return v;
}
// ===== the ocean vessels at the plants (H0 of docs/planer/havsteget.md, 03.11.2026) =====
// A plant takes an ocean vessel (cls 'hav') when its quay is long and deep enough for her, by the same rule as the fleet's berths
// (07-harbours.js quayFit: 90 % of the face at least her length and 2 m, and her draught and 0.5 m, an unknown depth taken as
// QUAY_DEPTH_UNKNOWN), and it takes in her catch: one of
// her gear groups (VESSELS mottak: Trål, Not, Konvensjonelle) is 5 % or more of what it takes in, or a fifth or more comes from vessels of
// 28 m and over. Every plant takes the coast's boats as before. A harbour with no register plant (mk) takes no ocean vessel.
// portWhy gives the reason in both languages, or null when she may moor and land there.
function portWhy(pt, type){
  const V = VESSELS[type]; if (!pt || !(pt.mottak || pt.havOnly)) return null;
  if (!V || V.cls !== 'hav') return pt.havOnly ? ['Mottaket her tar bare imot fra havfiskefartøy.', 'The plant here takes only ocean vessels.'] : null;
  const mk = pt.mk; if (!mk || !mk.q) return ['Kaia her er ikke registrert for havfiskefartøy.', 'The quay here is not registered for ocean vessels.'];
  const nf = v => String(Math.round(v * 10) / 10).replace('.', ','), len = mk.q[0], known = mk.q[1] > 0, dep = known ? mk.q[1] : QUAY_DEPTH_UNKNOWN;   // (0 in the register: not known, as quayFit takes it)
  if (!(len * 0.9 >= V.len + 2)) return ['Kaia her er ' + Math.round(len) + ' m, for kort for en båt på ' + Math.round(V.len) + ' m.', 'The quay here is ' + Math.round(len) + ' m, too short for a ' + Math.round(V.len) + ' m vessel.'];
  if (!(dep >= V.draft + 0.5)) return known ? ['Kaia her har ' + nf(dep) + ' m dybde, for grunt for en dypgang på ' + nf(V.draft) + ' m.', 'The quay here has ' + Math.round(dep * 10) / 10 + ' m of water, too shallow for a draught of ' + Math.round(V.draft * 10) / 10 + ' m.']
    : ['Dybden ved kaia her er ikke kjent, så den er ikke trygg for en dypgang på ' + nf(V.draft) + ' m.', 'The depth at the quay here is not known, so it is not safe for a draught of ' + Math.round(V.draft * 10) / 10 + ' m.'];
  if (!((V.mottak || []).some(g => (mk.gear[g] || 0) >= 0.05) || (mk.big || 0) >= 0.2)) return ['Mottaket her tar ikke imot fangst fra havfiskefartøy med ' + (V.mottak || []).join(' eller ').toLowerCase() + '.', 'The plant here takes no catch from ocean vessels of this kind.'];
  return null;
}
// (a place she can lie at: to moor at, for the crew's errand, where a boat is moved to. With the chart's own depths on, one it shuts to her is none, steg 146)
const portFits = (pt, type) => !portGoWhy(pt, type);
// the same for a plant she is to be sent to (the plan, the dock's «nearest plant», the way home), which also asks the way in and the berth
// where the chart's own depths are on (innWhy below; without them as portWhy alone)
const portGoWhy = (pt, type) => portWhy(pt, type) || (SJO.on ? innWhy(pt, type) : null);
// any trade place for an ocean vessel (Jonas 18.11.2026, A: «Samme kairegel som mottak»: «det er jo sykt å skulle kjøre en stor
// ringnotbåt inn i en kjempetrang bukt»): a plant by portWhy, and a yard or a shop by the quay face she would lie at (07-harbours.js
// quayFace; quayFit: 90 % of it her length and 2 m, and her draught and half a metre; a harbour unit's basin is dredged to its dredge,
// a face whose depth the map does not know counts as QUAY_DEPTH_UNKNOWN). A standard unit's berth is 24 m, so the ocean vessels go to
// the yards with the big unit (90 m) and the quays long enough. The coast's boats go everywhere as before. Reason in both languages, or null
// The way in (Autonav 2.0, steg 142; Jonas 28.11.2026: «Når en spiller bruker en båt fra havflåten kan disse stedene skjules fra
// kartplotteren»). The quay rule asks the quay and the room off it; whether a hull of her size gets in to it at all is measured
// by the planner, which sweeps her whole hull along the way from open water (17c-plan.js; tools/autonav/benk.py --alle), and
// src/data/innseiling.json has, per place, the ocean vessels the quay rule takes that have no way in, and why (tools/autonav/
// grenser.py; by type, not by length: the crab vessel of 50 m draws more than the trawler of 60 m). Such a vessel is not sent there: the chart plotter says
// why and shows the place toned down (ui/03b-route.js, ui/03-map.js). Only where she is sent: a vessel that lies at such a place
// already lands and bunkers there as before (portWhy is not changed), and leaves as before. The coast's boats go everywhere.
let INNSEILING = null; onCoast(D => { INNSEILING = D.innseiling; });
// With the chart's own depths on (steg 289; Jonas 22.12.2026: «Vi må forholde oss til ekte dybdedata», no dredging) a place can be too
// shallow for a coast boat as well: the file's «dybde» has, per place, every boat type the chart keeps out, and why: kai (the berth), else
// as above. A place measured there is judged by that alone; without the depths the coast's boats go everywhere, as before.
function innWhy(pt, type){ const V = VESSELS[type], I = INNSEILING; if (!I || !pt || !V) return null;
  const d = SJO.on && I.dybde ? I.dybde[pt.id] : null, hav = V.cls === 'hav', m = I.steder ? I.steder[pt.id] : null, old = hav && m ? m[type] : null;
  const w = SJO.on && I.dybde ? (d && d[type]) || (old === 'grunt' ? null : old) : old; return w ? innText(w, V, !!(d && I.ligger && I.ligger[pt.id] && I.ligger[pt.id][type])) : null; }
// Where a boat of up to 15 m has no way in to or out from a rorbu, or Father's naust by the plant with this id, by the chart's own depths (steg 146, 02.01.2027: «hjem», benk.py --hjem and grenser.py
// --hjem-data). Asked by siteFits and siteWhy (07-harbours.js), so she is not offered it, and is moved from it as one of over 15 m is
function homeWhy(id, type){ const V = VESSELS[type], I = INNSEILING, w = SJO.on && I && V && I.hjem && I.hjem[id] ? I.hjem[id][type] : null; return w ? innText(w, V) : null; }
function innText(w, V, lie){
  const L = Math.round(V.len), nf = v => String(Math.round(v * 10) / 10).replace('.', ','), en = v => Math.round(v * 10) / 10;
  return w === 'bru' ? ['Brua på vei inn hit er for lav for båten.', 'The bridge on the way in here is too low for the vessel.']
    : w === 'kai' ? ['Det er for grunt ved kaia her for en dypgang på ' + nf(V.draft) + ' m.', 'It is too shallow at the quay here for a draught of ' + en(V.draft) + ' m.']
    : w === 'grunt' ? ['Innseilingen hit er for grunn for en dypgang på ' + nf(V.draft) + ' m.', 'The way in here is too shallow for a draught of ' + en(V.draft) + ' m.']
    : lie ? ['Fartøyene som ligger ved kaia her, gir ikke plass til en båt på ' + L + ' m.', 'The vessels lying at the quay here leave no room for a ' + L + ' m vessel.']   // (steg 146: day and night, grenser.py --ligger)
    : ['Innseilingen hit er for trang for en båt på ' + L + ' m.', 'The way in here is too narrow for a ' + L + ' m vessel.']; }
function placeWhy(pt, type){
  const V = VESSELS[type]; if (!pt || !V) return null; if (pt.rorbu && SJO.on) return siteWhy(type, pt.id);
  // (a small yard, steg 326: boats of up to 21 m; the answer names the nearest big one)
  if (yardSmall(pt, type)){ const y = nearestYard(pt.p, type), nm = y ? Math.round(dist(y.p, pt.p) / NM) : 0;
    return ['Småbåtverftet her tar båter opp til ' + YARD_SMALL + ' m.' + (y ? ' Nærmeste verft for båten din er ' + y.name + ', ' + nm + ' nm unna.' : ''), 'The small yard here takes boats up to ' + YARD_SMALL + ' m.' + (y ? ' The nearest yard for your boat is ' + y.name + ', ' + nm + ' nm away.' : '')]; }
  if (V.cls !== 'hav') return innWhy(pt, type);
  if (pt.mottak || pt.havOnly) return portWhy(pt, type) || innWhy(pt, type);
  if (!pt.sted) return innWhy(pt, type);   // (a home harbour with no trade, Vangshamn)
  let f = null; try { f = quayFace(pt.id, 'main'); } catch (e){}
  if (!f) return ['Kaia her er ikke for havfiskefartøy.', 'The quay here is not for ocean vessels.'];
  const U = UNITS[pt.id], len = f.hl * 2, dep = U ? ugeo(U).dredge : f.depth, known = dep != null, d = known ? dep : QUAY_DEPTH_UNKNOWN, nf = v => String(Math.round(v * 10) / 10).replace('.', ',');
  if (!(len * 0.9 >= V.len + 2)) return ['Kaia her er ' + Math.round(len) + ' m, for kort for en båt på ' + Math.round(V.len) + ' m.', 'The quay here is ' + Math.round(len) + ' m, too short for a ' + Math.round(V.len) + ' m vessel.'];
  if (!(d >= V.draft + 0.5)) return known ? ['Kaia her har ' + nf(d) + ' m dybde, for grunt for en dypgang på ' + nf(V.draft) + ' m.', 'The quay here has ' + Math.round(d * 10) / 10 + ' m of water, too shallow for a draught of ' + Math.round(V.draft * 10) / 10 + ' m.']
    : ['Dybden ved kaia her er ikke kjent, så den er ikke trygg for en dypgang på ' + nf(V.draft) + ' m.', 'The depth at the quay here is not known, so it is not safe for a draught of ' + Math.round(V.draft * 10) / 10 + ' m.'];
  // (and room to turn off the quay: open water within her length all round the harbour point, sixteen ways out at half and all of it;
  // every yard has the big unit's 90 m quay, also those in a narrow bay, as Bokn verft: there the quay passed and the bay did not)
  if (!placeRoom(pt, V.len)) return ['Det er ikke plass til å snu en båt på ' + Math.round(V.len) + ' m her.', 'There is no room to turn a ' + Math.round(V.len) + ' m vessel here.'];
  return innWhy(pt, type);
}
// whether a plant takes a vessel too long for the common unit's quay, by the quay rule alone (unitLong, 01-world.js)
function longShips(pt){ return Object.keys(VESSELS).some(k => VESSELS[k].cls === 'hav' && VESSELS[k].len / 2 + UNIT_END > UNIT.E && !portWhy(pt, k)); }
// open water within r metres all round a point r metres out from the harbour point, away from the quay (a unit's normal, else from the
// shore point through the harbour point): a circle of her length that reaches back to the harbour point (sixteen ways, at half r and r);
// true where the map round it is not in yet (the chart plotter asks it where she is looking, so the map is in there), cached per place and length
const PLACEROOM = new Map();
function placeRoom(pt, r){
  const k = pt.id + '|' + Math.round(r); if (PLACEROOM.has(k)) return PLACEROOM.get(k);
  if (typeof mapReadyAt === 'function' && !mapReadyAt(pt.p, 0)) return true;
  const U = UNITS[pt.id]; let nx = 0, ny = 0;
  if (U){ nx = U.n[0]; ny = U.n[1]; } else if (pt.coast){ const dx = pt.p.x - pt.coast.x, dy = pt.p.y - pt.coast.y, L = Math.hypot(dx, dy) || 1; nx = dx / L; ny = dy / L; }
  const c = {x:pt.p.x + nx * r / 1000, y:pt.p.y + ny * r / 1000};
  let ok = true; try { for (let i = 0; i < 16 && ok; i++){ const a = i * Math.PI / 8; for (const f of [0.5, 0.95]) if (isLand({x:c.x + Math.cos(a) * r * f / 1000, y:c.y + Math.sin(a) * r * f / 1000})){ ok = false; break; } } } catch (e){ return true; }
  PLACEROOM.set(k, ok); return ok;
}
// a plant for this vessel: every plant, and an ocean fleet's plant (havOnly) for an ocean vessel. The landing and the landing page asked
// for pt.mottak alone, so an ocean vessel could not land at an ocean plant such as Avaldsnes (found by tests/havtur.py from Bergen, H2e
// 06.11.2026); the sale, the services (06c-steder.js portServices) and Driftsplan 2 (p2PlantOk) already took it
const plantFor = (pt, type) => !!pt && (!!pt.mottak || (!!pt.havOnly && (VESSELS[type] || {}).cls === 'hav'));
