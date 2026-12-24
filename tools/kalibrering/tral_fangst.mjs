#!/usr/bin/env node
// The catch of the bottom trawl against what the vessels took (steg 32a, H4a of docs/planer/havsteget-h4-tral.md, «Måles»). For each haul of
// the Norwegian trawlers of 55-65 m that tools/kalibrering/ers_tral.py --hal wrote, the game's own trwTake (core/10f-trawl.js) every ten
// minutes along the same line, at the same date and hour and for as long as they towed, with a crew of skill 3 and nothing fished down: the
// kilos a haul and a day by month, for the country and for the main areas, the species, and the fish under the minimum size.
// The table the game reads was fitted to the same hauls (tral_tabell.py), so this says that the game gives back what they took, by the day
// and by the area, with its own patches of fish, nights and draws on top; it is not a test on hauls the table has not seen.
//
// Needs the whole coast: python3 tools/map/release.py && python3 tools/map/game.py
//   node tools/kalibrering/tral_fangst.mjs hal.json [--hver 2] [--del 1/4] --ut a.json       (a minute with four at a time)
//   node tools/kalibrering/tral_fangst.mjs --samle a.json b.json …                     (the tables)
//   node tools/kalibrering/tral_fangst.mjs --steder Nordkappbanken:72.3,26.5 …         (whole tows played minute by minute at each place)
import { readFileSync, writeFileSync } from 'node:fs';
import { core, localMs, tiles } from './kjerne.mjs';

const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1]; };
const MND = [2, 4, 6, 11], REP = 3, ART = {COD:'torsk', HAD:'hyse', POK:'sei', REB:'snabeluer', REG:'uer', RED:'uer', GHL:'blakveite', LIN:'lange', USK:'brosme', HAL:'kveite', MON:'breiflabb', ANF:'breiflabb'}, AR = ['torsk', 'hyse', 'sei', 'snabeluer', 'uer', 'blakveite'];
const OMR = [['12', 'Nordkappbanken'], ['04', 'Vest-Finnmark'], ['05', 'Røstbanken–Malangsgrunnen'], ['20', 'Bjørnøya'], ['06', 'Helgelandsbanken'], ['07', 'Storegga–Frøyabanken'], ['03', 'Øst-Finnmark'], ['13', 'Thor Iversens Bank']];
const sum = o => Object.values(o).reduce((a, b) => a + b, 0), qt = (a, p) => { const s = [...a].sort((x, y) => x - y); return s.length ? s[Math.min(s.length - 1, Math.floor(p * s.length))] : NaN; }, mean = a => a.reduce((x, y) => x + y, 0) / a.length;
const pct = (a, b) => (a / b >= 1 ? '+' : '') + Math.round((a / b - 1) * 100) + ' %', N0 = x => Math.round(x).toLocaleString('nb');

function tables(L){
  const days = (L, f) => { const m = new Map(); for (const h of L) m.set(h.d, (m.get(h.d) || 0) + f(h)); return [...m.values()]; }, mix = (L, f) => { const t = {}; for (const h of L){ const o = f(h); for (const k in o) t[k] = (t[k] || 0) + o[k]; } const a = sum(t); return AR.map(k => Math.round(100 * (t[k] || 0) / a)).join('/'); };
  const g1 = h => sum(h.g[0]), rr = h => sum(h.r); let bad = 0;
  console.log(`${L.length} hal. Hele landet, kg per døgn med trålen ute, spillet mot fangstdagboka (snitt, median, 90 %), og artene (${AR.join('/')}, % av kiloene):`);
  for (let m = 1; m <= 12; m++){ const Q = L.filter(h => h.m === m), r = days(Q, rr), g = Array.from({length:REP}, (_, i) => days(Q, h => sum(h.g[i]))).flat(), off = Math.abs(mean(g) / mean(r) - 1) > 0.25; if (off && MND.includes(m)) bad++;
    console.log(`   måned ${String(m).padStart(2)}: ${N0(mean(g))} mot ${N0(mean(r))} (${pct(mean(g), mean(r))}), ${N0(qt(g, .5))} mot ${N0(qt(r, .5))}, ${N0(qt(g, .9))} mot ${N0(qt(r, .9))}   ${mix(Q, h => h.g[0])} mot ${mix(Q, h => h.r)}${off ? '  UTENFOR 25 %' : ''}`); }
  const G = L.flatMap(h => h.g.map(sum)), R = L.map(rr); console.log('per hal, 10/25/50/75/90/99 %: ' + [.1, .25, .5, .75, .9, .99].map(p => N0(qt(G, p))).join(' / ') + '  mot  ' + [.1, .25, .5, .75, .9, .99].map(p => N0(qt(R, p))).join(' / ') + `;  kg per slepetime ${N0(60 * sum(G) / REP / L.reduce((a, h) => a + h.min, 0))} mot ${N0(60 * sum(R) / L.reduce((a, h) => a + h.min, 0))}`);
  console.log('hovedområdene, kg per slepetime og artene:');
  for (const [a, n] of OMR) for (const m of MND){ const Q = L.filter(h => h.a === a && h.m === m), t = Q.reduce((x, h) => x + h.min, 0) / 60; if (Q.length < 20){ console.log(`   ${a} ${n}, måned ${m}: ${Q.length} hal, for få`); continue; } const g = Q.reduce((x, h) => x + mean(h.g.map(sum)), 0) / t, r = Q.reduce((x, h) => x + rr(h), 0) / t;
    console.log(`   ${a} ${n}, måned ${m}: ${N0(g)} mot ${N0(r)} (${pct(g, r)}), ${Q.length} hal   ${mix(Q, h => h.g[0])} mot ${mix(Q, h => h.r)}`); }
  console.log('under minstemålet i halet (§ 49, torsk, hyse og sei i antall): snitt, 90 % og andelen av halene over 15 %'); for (const [a, n] of OMR){ const u = L.filter(h => h.a === a).map(h => h.u); if (u.length > 40) console.log(`   ${n}: ${(100 * mean(u)).toFixed(0)} %, ${(100 * qt(u, .9)).toFixed(0)} %, ${(100 * u.filter(x => x > 0.15).length / u.length).toFixed(0)} % av halene`); }
  console.log(bad ? `${bad} av de fire månedene utenfor 25 %` : 'OK   fangsten per døgn i februar, april, juni og november er innenfor 25 %'); void g1;
}

if (argv.includes('--samle')) tables(argv.filter(a => a !== '--samle').flatMap(f => JSON.parse(readFileSync(f, 'utf8'))));
else {
  const K = core(['VESSELS', 'applyVessel', 'ensureFleet', 'ruHom', 'isLand', 'depthF', 'trwTake', 'trwUnder', 'trwCheck', 'trwStart', 'trwMinute', 'trwLeft', 'TRW', 'LL', 'dist', 'gridScale', 'NM', 'trwMain', 'step', 'windAt', 'mapReadyAt']);
  globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ','); globalThis.hm = H => new Date(K.EPOCH + H * 36e5).toISOString().slice(11, 16);
  K.set('S', K.newState()); await K.mapStart(); K.MAPD.budget = 400e6;
  const ny = (p, H) => { const s = K.newState(); K.set('S', s); s.tut = 0; s.lang = 'no'; s.t = Math.round(H * 60); const b = s.boat; b.type = 'bunntral'; K.applyVessel(); b.port = null; b.status = 'idle'; b.pos = {...p}; b.fuel = 5e5; s.crew = []; s.hold = []; s.stock = {}; s.sets = []; s.plan = null; s.lic = {id:'tral', hav:true, kf:2, since:2026}; return s; };
  const bort = (p, nm, deg) => { const r = nm * K.NM * K.gridScale(p), h = deg * Math.PI / 180; return {x:p.x + Math.sin(h) * r, y:p.y - Math.cos(h) * r}; };
  const steder = argv.indexOf('--steder');
  if (steder >= 0){
    for (const a of argv.slice(steder + 1)){ const [n, ll] = a.split(':'), [la, lo] = ll.split(',').map(Number), p = K.P(la, lo); await K.mapNeed(p, 45);
      for (const m of MND){ const H = (Date.UTC(2027, m - 1, 10, 7) - K.EPOCH) / 36e5, s = ny(p, H); let r = null, deg = 0; for (; deg < 360; deg += 15){ const c = K.trwCheck(p, bort(p, 18, deg)); if (!c.length){ r = null; break; } r = r || c; }
        if (deg >= 360){ console.log(`${n}, måned ${m}: nei i alle retninger. ${r.map(x => x.no + ' (' + (x.ref || x.k) + ')').join(' ')}`); continue; }
        K.trwStart(bort(p, 18, deg), {any:true}); const k0 = s.boat.slep; let i = 0; const t0 = process.hrtime.bigint(); while (s.boat.slep && i < 1500){ s.t++; i++; K.trwMinute(s.t / 60, 5, 1); } const ms = Number(process.hrtime.bigint() - t0) / 1e6 / i;
        const L = s.boat.slepL; console.log(`${n}, måned ${m}: retning ${deg}°, ${k0.d} m, ${i} minutter, slept i ${L.u}, ${N0(L.kg)} kg (${Object.entries(L.sp).map(([k, v]) => k + ' ' + N0(v)).join(', ')}), ${L.un} % under minstemålet, ${L.why}; ${s.hold.length} partier, ${ms.toFixed(2)} ms i minuttet`); } }
    process.exit(0);
  }
  const del = (opt('--del') || '1/1').split('/').map(Number), ut = opt('--ut'), hver = +(opt('--hver') || 1), out = [], jobs = [];
  JSON.parse(readFileSync(argv[0], 'utf8')).forEach((h, i) => { const [t, la, lo, lb, lp, len, , min, , , , sp, , day] = h; if (!(len >= 55 && len < 65) || la == null || lb == null || !(min > 0) || day % hver) return; const r = {}; for (const c in sp){ const a = ART[c] || 'annet'; r[a] = (r[a] || 0) + sp[c]; } jobs.push({i, t, p:K.P(la, lo), q:K.P(lb, lp), min, r, d:day}); });
  K.TRW.hekt = [0, 0]; K.TRW.vme = [0, 0, 0];
  for await (const L of tiles(K, jobs, 30, del)) for (const h of L){ const H = (localMs(h.t) - K.EPOCH) / 36e5, n = Math.max(1, Math.round(h.min / K.TRW.step)), o = {i:h.i, d:h.d, m:+new Date(localMs(h.t)).toISOString().slice(5, 7), a:K.ruHom(h.p), min:h.min, r:h.r, g:[]}, s = ny(h.p, H); let ok = true;
    for (let r = 0; r < REP && ok; r++){ const k = {t0:Math.round(H * 60) + r * 1e6 + h.i * 7, kg:{}, cm:0, cu:0}; for (let j = 0; j < n; j++){ const f = (j + 0.5) / n, p = {x:h.p.x + (h.q.x - h.p.x) * f, y:h.p.y + (h.q.y - h.p.y) * f}; if (!K.mapReadyAt(p, 1)) await K.mapNeed(p, 6); if (K.isLand(p)){ ok = false; break; } K.trwTake(k, H + h.min * f / 60, p, h.min / n); if (sum(k.kg) >= K.TRW.full) j = n; s.stock = {}; for (const x of ['bstk', 'cstk']) if (s[x]) s[x] = {}; }
      const g = {}; for (const a in k.kg) g[a] = Math.round(k.kg[a]); o.g.push(g); if (!r) o.u = +K.trwUnder({kg:k.kg, s:h.p, p:h.q}, H).toFixed(3); }
    if (ok) out.push(o); }
  if (ut) writeFileSync(ut, JSON.stringify(out)); else tables(out); console.log(out.length + ' hal');
}
