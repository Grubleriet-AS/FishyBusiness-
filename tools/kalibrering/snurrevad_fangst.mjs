#!/usr/bin/env node
// The catch of the Danish seine against what the vessels took (steg 279, SN2 of docs/planer/snurrevad.md, «Målingen i S2»). For each
// cast that tools/kalibrering/ers_snurrevad.py --kast wrote, the game's own snvCatch (core/10g-snurrevad.js) at the same place, date, hour
// and vessel length, with a crew that knows the seine: the kilos a cast and a day by month, the species by month and main area. The boat
// under 11 m writes no logbook, so hers is asked at the locations of the landing notes of boats of 10-11 m
// (tools/kalibrering/sedler_snurrevad.py --dager): a spot in the location that is as good for the game's fish as the spots the logbooks'
// vessels chose are in theirs, and cast after cast through a day as long as the 18-21 m vessels', with their time between the casts
// (assumed: no source has hers; snurrevad11, steg 285b, before her the game's breisjark). The kilos are of the species the game has. The
// same is done for the Danish seiner of 14.99 m (snurrevad15, steg 285a; before her the game's 15-metre boat) with the notes of 14-15 m.
// Those are a landing, often of more than a day, so they are divided by what a landing of the 18-21 m vessels is against a day in
// their logbooks the same month; hers is therefore only shown and not counted.
// Also the size of the fish aboard against the grades on the notes.
//
// Needs the whole coast: python3 tools/map/release.py && python3 tools/map/game.py
//   node tools/kalibrering/snurrevad_fangst.mjs casts.json days.json [--del 1/4] --ut a.json      then   (a minute with four at a time)
//   node tools/kalibrering/snurrevad_fangst.mjs --samle a.json b.json …      (the tables; ALLE=1 for all twelve months)
//   node tools/kalibrering/snurrevad_fangst.mjs --steder Myre:68.98,15.0 …   (a whole cast played minute by minute at each place)
import { readFileSync, writeFileSync } from 'node:fs';
import { core, localMs, tiles } from './kjerne.mjs';

const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1]; };
const MND = [3, 6, 9, 12], REP = 4, ART = {COD:'torsk', HAD:'hyse', POK:'sei'}, AR3 = ['torsk', 'hyse', 'sei'];
const qt = (a, p) => { if (!a.length) return NaN; const s = Float64Array.from(a).sort(); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; }, sum = o => Object.values(o).reduce((a, b) => a + b, 0);
const pct = (a, b) => (b ? (a / b - 1 >= 0 ? '+' : '') + Math.round((a / b - 1) * 100) + ' %' : '');

function tables(P){
  const C = P.flatMap(p => p.casts).sort((a, b) => a.i - b.i), SP = P.flatMap(p => p.spots).sort((a, b) => a.la - b.la || a.lo - b.lo || a.m - b.m || (a.b < b.b ? -1 : 1)), W = P.flatMap(p => p.sizes); let bad = 0;
  const line = (lab, game, real, tell = true, f = [1, 1]) => { const r = [.5, .9].map((p, i) => [qt(game, p), qt(real, p) / f[i]]), off = r.some(([a, b]) => Math.abs(a / b - 1) > 0.25); if (off && tell) bad++;
    console.log(`   ${lab}: ${real.length} i kilden, median ${Math.round(r[0][0])} mot ${Math.round(r[0][1])} kg (${pct(...r[0])}), 90 % ${Math.round(r[1][0])} mot ${Math.round(r[1][1])} kg (${pct(...r[1])})${off ? '  UTENFOR 25 %' : ''}`); };
  const days = (L, f) => { const m = new Map(); for (const c of L) m.set(c.day, (m.get(c.day) || 0) + f(c)); return [...m.values()]; };
  for (const [lab, lo, hi] of [['18-21 m', 18, 21], ['21-28 m', 21, 28]]){ console.log(lab + ', per kast og per døgn, spillet mot fangstdagboka:');
    for (const m of process.env.ALLE ? [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] : MND){ const L = C.filter(c => c.len >= lo && c.len < hi && c.m === m);
      line(`måned ${m}, kast`, L.flatMap(c => c.g.map(sum)), L.map(c => sum(c.r))); line(`måned ${m}, døgn`, Array.from({length:REP}, (_, i) => days(L, c => sum(c.g[i]))).flat(), days(L, c => sum(c.r))); } }
  // how good the logbook's spots are for the game's fish among the spots of the same location: the rank of each, 0-1
  const rk = C.filter(c => c.rank != null).map(c => c.rank).sort((a, b) => a - b), dg = {}; { const m = new Map(); for (const c of C) if (c.len < 21 && c.min) (m.get(c.day) || m.set(c.day, []).get(c.day)).push([Date.parse(c.t) / 6e4, c.min, c.m]);
    // (a day of theirs: its length from the first cast to the last one aboard, the casts and the mean time between them)
    for (const L of m.values()){ L.sort((a, b) => a[0] - b[0]); const l = L[L.length - 1], v = l[0] - L[0][0] + l[1], g = L.length > 1 ? (v - L.reduce((a, x) => a + x[1], 0)) / (L.length - 1) : 0; if (v < 1440 && g >= 0) (dg[L[0][2]] = dg[L[0][2]] || []).push({v, g, n:L.length}); } }
  console.log(`dagbokas steder blant plassene i samme lokasjon, etter spillets fisk: ${rk.length} kast, kvartilene ${[.25, .5, .75].map(p => qt(rk, p).toFixed(2)).join(' / ')}`);
  // how much more a landing of the 18-21 m vessels is than a day of theirs, that month
  const LA = P.flatMap(p => p.landing || []), landing = m => { const d = days(C.filter(c => c.len < 21 && c.m === m), c => sum(c.r)), n = LA.filter(x => x[0] === m).map(x => x[1]); return [.5, .9].map(p => Math.max(1, qt(n, p) / qt(d, p))); };
  let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647, gs = () => Math.sqrt(-2 * Math.log(rnd() || 1e-9)) * Math.cos(2 * Math.PI * rnd()), of = L => L[Math.floor(rnd() * L.length)];
  for (const [b, lab] of [['snurrevad11', 'snurrevadbåten på 10,99 m (sedlene 10-11 m)'], ['snurrevad15', 'snurrevadbåten på 14,99 m (sedlene 14-15 m, en landing gjort om til et døgn; telles ikke med)']]){ console.log(lab + ', per døgn, spillet mot sluttsedlene:'); let kast = [];
    for (const m of process.env.ALLE ? [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12] : MND){ const L = SP.filter(x => x.b === b && x.m === m && x.e.length > 3), f = b === 'snurrevad15' ? landing(m) : [1, 1], real = L.flatMap(x => x.days), game = [], sp = [0, 0, 0, 0];
      // (the rank was read among 30 places, so here it says which thirty-first of the places she is in, not that she has the very best of them)
      for (const x of L){ const E = [...x.e].sort((a, c) => sum(a) - sum(c)); for (let i = 0; i < x.days.length * 20; i++){ const e = E[Math.min(E.length - 1, Math.floor((of(rk) * 30 + rnd()) / 31 * E.length))].map(v => v * Math.exp(x.sd[1] * (gs() - x.sd[1] / 2))), one = sum(e), day = of(dg[m]); let kg = 0;
        // as many casts as go into the day at the boat's own pace, with that day's time between them; a day of one cast stays one
        const n = day.n < 2 ? 1 : Math.max(1, Math.floor((day.v + day.g) / (x.min + one / x.lift + day.g) + rnd())); for (let j = 0; j < n; j++) kg += rnd() < x.bom ? 0 : one * Math.exp(x.sd[0] * (gs() - x.sd[0] / 2)); game.push(kg); kast.push(n); e.forEach((v, j) => { sp[j] += v / one * kg; }); } }
      line(`måned ${m} (torsk/hyse/sei ${sp.slice(0, 3).map(v => Math.round(100 * v / sum(sp))).join('/')})`, game, real, b === 'snurrevad11', f); }
    console.log(`   kast i døgnet ${[.25, .5, .75].map(p => qt(kast, p)).join(' / ')}`); }
  const mix = (L, f) => { const t = {}; for (const c of L) for (const [k, v] of Object.entries(f(c))) t[k] = (t[k] || 0) + v; const a = sum(t) || 1; return AR3.map(k => Math.round(100 * (t[k] || 0) / a)).join('/'); }, mean = c => { const o = {}; for (const g of c.g) for (const k in g) o[k] = (o[k] || 0) + g[k] / REP; return o; };
  console.log('artene (torsk/hyse/sei i prosent av kiloene), spillet mot fangstdagboka:'); for (const m of MND) console.log(`   måned ${m}: ${mix(C.filter(c => c.m === m), mean)} mot ${mix(C.filter(c => c.m === m), c => c.r)}`);
  for (const h of [...new Set(C.map(c => c.hom))].sort()){ const L = C.filter(c => c.hom === h); if (L.length > 150) console.log(`   hovedområde ${h}: ${mix(L, mean)} mot ${mix(L, c => c.r)}, ${L.length} kast, kg per kast i snitt ${Math.round(L.reduce((a, c) => a + sum(mean(c)), 0) / L.length)} mot ${Math.round(L.reduce((a, c) => a + sum(c.r), 0) / L.length)}`); }
  // the sizes: the round weight of each fish aboard, weighed by its kilos, as the notes' grades of gutted and headless fish (1.5, 1.4, 1.35)
  console.log('størrelsene, sløyd og hodekappet, andelen av kiloene under grensa:'); for (const [sp, v, F, L] of [['torsk', 1, 1.5, [1, 2.5, 6]], ['torsk', 0, 1.5, [1, 1.5, 3.7]], ['hyse', 1, 1.4, [0.8, 1.1]], ['hyse', 0, 1.4, [0.8, 1.1]], ['sei', 0, 1.35, [1.3, 2.6]]]){ const A = W.filter(w => w.sp === sp && w.v === v).flatMap(w => w.w), t = A.reduce((a, b) => a + b, 0) || 1;
    console.log(`   ${sp}, ${v ? 'februar-april' : 'resten av året'}: ` + L.map(g => `${g} kg ${Math.round(100 * A.reduce((a, w) => a + (w / F < g ? w : 0), 0) / t)} %`).join(', ')); }
  console.log(bad ? `${bad} linjer utenfor 25 %` : 'OK   alle innenfor 25 %');
}

if (argv.includes('--samle')) tables(argv.filter(a => a !== '--samle').map(f => JSON.parse(readFileSync(f, 'utf8'))));
else {
  const K = core(['VESSELS', 'BOAT', 'applyVessel', 'ruHom', 'isLand', 'depthF', 'snvPlace', 'snvBottom', 'snvCatch', 'snvSample', 'snvDay', 'snvLeft', 'SNV', 'SNK', 'lokOfCell', 'snvStart', 'snvMinute', 'snvBoat', 'genCrew', 'LL', 'dist']);
  K.set('S', K.newState()); await K.mapStart(); K.MAPD.budget = 400e6;
  const good = (p, h, q) => { if (K.isLand(p)) return null; const g = K.snvPlace(p, h, q), b = K.snvBottom(g); return b.land || b.min < K.SNV.minD || b.max > g.rope * 1000 / K.SNV.scope || b.steep > K.SNV.steep ? null : g; };
  // the kilos expected in a ring, by species: cod, haddock, saithe and the rest. No draw of the day's or the cast's
  const vent = (g, H, len) => { const sd = K.SNK.sd[0] * (len < 11 ? K.SNK.liten.sd : 1), k = K.snvCatch(g, H, {len, skill:1, z:sd / 2, day:false}).kg, o = AR3.map(a => k[a] || 0); return [...o, sum(k) - sum(o)].map(x => +x.toPrecision(4)); };
  const steder = argv.indexOf('--steder');
  if (steder >= 0){
    globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');
    for (const a of argv.slice(steder + 1)){ const [n, ll] = a.split(':'), [la, lo] = ll.split(',').map(Number), p0 = K.P(la, lo); await K.mapNeed(p0, 14);
      for (const type of ['snurrevad11', 'snurrevad15', 'kyst21']){ const s = K.newState(); K.set('S', s); s.tut = 0; s.lang = 'no'; const b = s.boat; b.type = type; K.applyVessel(); b.status = 'idle'; b.port = null; s.t = Math.round((Date.UTC(2027, 9, 5, 9) - K.EPOCH) / 6e4); s.hold = []; s.sets = [];
        s.crew = Array.from({length:3}, () => { const c = K.genCrew(); Object.assign(c, {off:false, bi:false, morale:60, fatigue:0, traits:[]}); c.gear.snurrevad = 3; return c; });
        let r = {no:'fant ikke en plass'}; for (let i = 0; i < 400 && r; i++){ const u = i * 2.4, d = 0.6 * Math.sqrt(i); b.pos = {x:p0.x + Math.cos(u) * d, y:p0.y + Math.sin(u) * d}; if (K.isLand(b.pos)) continue; for (let h = 0; h < 4 && r; h++) r = K.snvStart(h * Math.PI / 2); }
        if (r){ console.log(`${n}, ${type}: nei. ${r.no}`); continue; }
        const k0 = b.kast, z = k0.d, at = K.LL(b.pos), st0 = s.stock ? {...s.stock} : null; let m = 0; while (b.kast && m < 600){ s.t++; m++; K.snvMinute(s.t / 60, 5, 0.5); }
        const L = b.kastL, tatt = Object.keys(s.stock).reduce((x, k) => x + ((st0[k] == null ? 1 : st0[k]) - s.stock[k]) * 2600, 0);
        console.log(`${n}, ${type}: ${at.lat.toFixed(2)}, ${at.lon.toFixed(2)}, ${z} m, ${Math.round(k0.rope * 1000)} m tau, ${m} minutter, ${L.kg} kg om bord (${Object.entries(L.sp).map(([k, v]) => k + ' ' + v).join(', ')}), ${L.left} kg tilbake, ${Math.round(tatt)} kg tatt av bestanden${L.why ? ', ' + L.why : ''}`); } }
    process.exit(0);
  }
  const del = (opt('--del') || '1/1').split('/').map(Number), ut = opt('--ut'), [fc, fd] = argv, casts = [], sizes = [], spots = [], landing = [], jobs = [];
  JSON.parse(readFileSync(fc, 'utf8')).forEach((c, i) => { const [t, la, lo, lb, lp, len, beam, min, , sp, day] = c; if (la != null && lo != null) jobs.push({i, t, p:K.P(la, lo), q:lb == null ? null : K.P(lb, lp), len, beam, min, sp, day}); });
  const cells = new Map(); for (const d of JSON.parse(readFileSync(fd, 'utf8'))){ const b = d.len >= 10 && d.len < 11 ? 'snurrevad11' : d.len >= 14 && d.len < 15 ? 'snurrevad15' : 0; if (d.len >= 18 && d.len < 21 && del[0] === 1) landing.push([d.m, Math.round(d.kg)]); if (!b || !d.la) continue; const k = d.la + ',' + d.lo, c = cells.get(k) || cells.set(k, {p:K.P(d.la, d.lo), cell:true, la:d.la, lo:d.lo, D:{}}).get(k); ((c.D[b] = c.D[b] || {})[d.m] = c.D[b][d.m] || []).push(Math.round(d.inn)); }
  // (every place and every cast has draws of its own, by where or which it is: the same numbers each time, however the work is split)
  let s = 11; const frø = n => { s = 1 + Math.abs(Math.imul(Math.round(n), 2654435761 | 0)) % 2147483645; }; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647; K.set('Math', Object.assign(Object.create(Math), {random:rnd}));
  // (the day's draw is the game's own, by the date; here each round of the casts gets days of its own, so the few days of a month do not decide)
  const dag = K.snvDay; let runde = 0; K.set('snvDay', (sp, p, H) => dag(sp, p, H + runde * 24 * 9973));
  // spots for the ring in the location round p (half a degree by one), all in the same of the game's locations
  const plasser = async (p, q, n) => { const c = K.lokOfCell(p).l, l = K.LL(p), o = []; for (let i = 0; i < n * 12 && o.length < n; i++){ const z = K.P(l.lat + (rnd() - .5) * .5, l.lon + (rnd() - .5)); if (K.lokOfCell(z).l !== c) continue; await K.mapNeed(z, 3); const g = good(z, rnd() * 7, q); if (g) o.push(g); } return o; };
  for await (const L of tiles(K, [...jobs, ...cells.values()], 3, del)) { const kept = new Map(); for (const c of L){
    if (c.cell){ for (const b of Object.keys(c.D).sort()){ frø(c.la * 1e4 + c.lo * 1e2 + (b === 'snurrevad15' ? 1 : 0)); const v = K.VESSELS[b], P = await plasser(c.p, {H:0, len:v.len, wid:v.beam, rom:v.hold.m3}, 120);
        for (const m in c.D[b]){ const H = (Date.UTC(2027, m - 1, 15, 10) - K.EPOCH) / 36e5; spots.push({b, la:c.la, lo:c.lo, m:+m, days:c.D[b][m], e:P.map(g => vent(g, H, v.len)), sd:K.SNK.sd.map(x => x * (b === 'snurrevad11' ? K.SNK.liten.sd : 1)), bom:K.SNK.bom, lift:K.SNK.lift, min:P.length ? Math.round(P.reduce((a, g) => a + K.snvLeft({st:'tau', f:0, rope:g.rope, d:K.snvBottom(g).max}), 0) / P.length) : 0}); } } continue; }
    frø(c.i + 7e6); if (K.isLand(c.p)) continue; const H = (localMs(c.t) - K.EPOCH) / 36e5, q = {H, len:c.len, wid:c.beam, rom:99}, h0 = c.q ? Math.atan2(c.q.y - c.p.y, c.q.x - c.p.x) : 0; let g = null;
    for (let i = 0; i < 8 && !g; i++){ const r = K.snvPlace(c.p, h0 + i * Math.PI / 4, q); if (!K.snvBottom(r).land) g = r; } if (!g) continue;
    const r = {}; for (const k in c.sp){ const a = ART[k] || 'annet'; r[a] = (r[a] || 0) + c.sp[k]; }
    const o = {i:c.i, t:c.t, m:+new Date(localMs(c.t)).toISOString().slice(5, 7), len:c.len, min:c.min, day:c.day, hom:K.ruHom(c.p), r, g:[]};
    for (let i = 0; i < REP; i++){ runde = i; if (rnd() < K.SNK.bom){ o.g.push({}); continue; } const x = K.snvCatch(g, H, {len:c.len, skill:1}).kg, y = {}; for (const k in x) if (x[k] >= 0.5){ const a = AR3.includes(k) ? k : 'annet'; y[a] = Math.round((y[a] || 0) + x[k]); } o.g.push(y); }
    if (c.i % 25 === 0){ const key = K.lokOfCell(c.p).l, P = kept.get(key) || kept.set(key, await plasser(c.p, q, 30)).get(key); if (P.length >= 15){ const e = sum(vent(g, H, c.len)); o.rank = +(P.filter(z => sum(vent(z, H, c.len)) < e).length / P.length).toFixed(3); } }
    if (c.i % 40 === 0) for (const sp of AR3) if (r[sp] > 100) sizes.push({sp, v:o.m >= 2 && o.m <= 4 ? 1 : 0, w:Array.from({length:30}, () => +K.snvSample(sp, c.p, H).toFixed(2))});
    casts.push(o); } }
  const R = {casts, spots, sizes, landing}; if (ut) writeFileSync(ut, JSON.stringify(R)); else tables([R]); console.log(casts.length + ' kast, ' + spots.length + ' steder og måneder');
}
