#!/usr/bin/env node
// The real Danish seine casts asked of the game (steg 278, SN1 of docs/planer/snurrevad.md, «Måles»): for each cast that
// tools/kalibrering/ers_snurrevad.py --kast wrote, the game's own rules (rulesAt) and chart (the ring of core/10g-snurrevad.js over the
// whole coast's packs) at the same place, date, hour and vessel length. Prints the share that is lawful, the reasons of the rest and
// where they lie. No vessel is named: the file has none.
//
// Needs the whole coast: python3 tools/map/release.py && python3 tools/map/game.py
//   node tools/kalibrering/snurrevad_lov.mjs casts.json [--del 1/4] [--ut result.json]
//   node tools/kalibrering/snurrevad_lov.mjs --selftest   (the openings of § 50 a in 2026, below)
//   node tools/kalibrering/snurrevad_lov.mjs --steder Myre:68.98,15.0 …   (the spot check of the ring, without the casts)
// With --del i/n it takes every n-th tile of the chart, so several run side by side; --ut writes the answers (one line a cast) and
// --samle a.json b.json … adds such files up and prints the tables.
import { readFileSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { fileURLToPath } from 'node:url';
import zlib from 'node:zlib';
import { utvid } from '../ci/byggmerke.mjs';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..', '..'), SRC = join(ROOT, 'src'), GAME = join(ROOT, 'tools', 'map', 'out', 'game');
const argv = process.argv.slice(2), opt = k => { const i = argv.indexOf(k); return i < 0 ? null : argv.splice(i, 2)[1]; };

// the core as tests/unit/run.mjs puts it together, with this step's file when the template does not have it yet, and a fetch that reads the packs
function core(){
  const files = [...readFileSync(join(SRC, 'index.html'), 'utf8').matchAll(/@include\((js\/core\/[^)]+)\)/g)].map(m => m[1]), own = 'js/core/10g-snurrevad.js';
  if (!files.includes(own)) files.push(own);
  const src = files.map(f => `// ---- ${f}\n` + utvid(SRC, f)).join('\n'), noop = () => {};
  const w = {Math:Object.create(Math), document:{getElementById:() => null, querySelector:() => null, querySelectorAll:() => [], createElement:() => ({style:{}, getContext:() => null}), addEventListener:noop, readyState:'complete', hidden:false, body:{}, documentElement:{}},
    localStorage:{getItem:() => null, setItem:noop, removeItem:noop}, navigator:{userAgent:'node', language:'nb'}, location:undefined, addEventListener:noop, matchMedia:() => ({matches:false, addEventListener:noop}),
    requestAnimationFrame:() => 0, setInterval:() => 0, Worker:undefined, Image:function (){}, Audio:function (){}, screen:{width:1280, height:800},
    fetch:async url => { const b = readFileSync(join(GAME, String(url).split('?')[0].replace(/^map\//, ''))); return {ok:true, status:200, json:async () => JSON.parse(b.toString('utf8')), arrayBuffer:async () => b.buffer.slice(b.byteOffset, b.byteOffset + b.byteLength)}; }};
  w.window = w.self = w; globalThis.fflate = {inflateSync:b => new Uint8Array(zlib.inflateRawSync(b))};
  const P = Object.keys(w), names = ['MAPD', 'mapStart', 'mapNeed', 'mapDrop', 'mapSimAt', 'VESSELS', 'P', 'LL', 'EPOCH', 'rulesAt', 'ruAt', 'isLand', 'depthF', 'newState', 'ruHom', 'ruLok', 'gridGamma', 'snvPlace', 'snvCheck', 'snvBottom'];
  return new Function(...P, src + `\nconst K = {set:(n, v) => { K.v = v; eval(n + ' = K.v'); }}; for (const n of ${JSON.stringify(names)}) { try { K[n] = eval(n); } catch (e) {} } K.S = () => S; return K;`)(...P.map(k => w[k]));
}
// Norwegian clock time of an instant in UTC, as the game's own hour (gDate reads its fields as UTC)
const OSLO = new Intl.DateTimeFormat('sv-SE', {timeZone:'Europe/Oslo', year:'numeric', month:'2-digit', day:'2-digit', hour:'2-digit', minute:'2-digit'});
const localMs = iso => Date.parse(OSLO.format(new Date(iso)).replace(' ', 'T') + 'Z');

// the ERS species codes of the catch as the game's own keys; another species is asked as «annet» (not cod, haddock or saithe)
const ART = {COD:'torsk', HAD:'hyse', POK:'sei', RED:'uer', REB:'uer', REG:'uer', HAL:'kveite', MON:'breiflabb', ANF:'breiflabb', LIN:'lange', USK:'brosme', GHL:'blakveite'};
// whether every closed field at p was still open on the day: the game has the fields as they were when the data were fetched
const st = (c, A) => A.length > 0 && A.every(f => { const d = f.a.stengt_dato || '', m = /^(\d\d)\.(\d\d)\.(\d{4})/.exec(d); return c.t.slice(0, 10) < (m ? `${m[3]}-${m[2]}-${m[1]}` : d.slice(0, 10)); });
// § 50 a on the day (read 22.12.2026): in 2025 it banned fishing for haddock only (FOR-2025-03-10-413; FOR-2025-12-22-2946 made it all fishing
// from 1 January 2026), and in 2026 the Directorate opened it in four steps, each in force the day it was made: J-56 on 10 April (2–4 nm west of
// Slettnes), J-60 on 23 April (2–4 nm on to Seibønes), J-64 on 30 April (Kongsfjorden, in to the baseline) and J-73 on 12 May (2–4 nm on to
// Sprengneset, and in to the baseline from there to Svartneset). The openings asked for a sorting panel; the logbook does not say who had one.
const SLET = la => 28.25 + Math.max(0, la - (71 + 5.1 / 60)) * (1.92 / 4.54);   // J-56's line out from Slettnes, 28°15.0' 71°05.1' to 28°16.92' 71°09.64' (J-60: the meridian)
const a50 = (c, art, ll, nm) => {
  if (c.t < '2026') return art !== 'hyse';
  const d = new Date(localMs(c.t)).toISOString().slice(0, 10), out = nm >= 2, {lat, lon} = ll, SEI = 29 + 47.5 / 60, SPR = 70 + 24.6 / 60;
  return (d >= '2026-04-10' && out && lon <= (d < '2026-04-23' ? SLET(lat) : 28.25)) || (d >= '2026-04-23' && out && lon >= 28.25 && lon <= SEI)
    || (d >= '2026-04-30' && !out && lon >= 29 + 23.3 / 60 && lon <= SEI) || (d >= '2026-05-12' && ((out && lon >= SEI && lat >= SPR) || lat <= SPR));
};
// --selftest: one cast on each side of every date and line of the four openings [local date, lat, lon, nm from the baseline, open]
if (argv.includes('--selftest')){
  const no = [['2026-04-01', 71, 28, 3, false], ['2026-04-09', 71, 28, 3, false], ['2026-04-10', 71, 28, 3, true], ['2026-04-10', 71, 28, 1.5, false], ['2026-04-10', 71.15, 28.26, 3, true], ['2026-04-10', 71.06, 28.5, 3, false],
    ['2026-04-22', 71, 29, 3, false], ['2026-04-23', 71, 29, 3, true], ['2026-04-29', 70.75, 29.5, 1, false], ['2026-04-30', 70.75, 29.5, 1, true], ['2026-04-30', 70.75, 29.2, 1, false],
    ['2026-05-11', 70.6, 30.2, 3, false], ['2026-05-12', 70.6, 30.2, 3, true], ['2026-05-12', 70.6, 30.2, 1, false], ['2026-05-11', 70.38, 31, 1, false], ['2026-05-12', 70.38, 31, 1, true]]
    .filter(([d, lat, lon, nm, w]) => a50({t:d + 'T10:00:00Z'}, 'torsk', {lat, lon}, nm) !== w), haddock = a50({t:'2025-04-05T10:00:00Z'}, 'hyse', {lat:71, lon:28}, 3) || !a50({t:'2025-04-05T10:00:00Z'}, 'torsk', {lat:71, lon:28}, 3);
  console.log(no.length || haddock ? 'FEIL ' + JSON.stringify(no) + (haddock ? ' 2025' : '') : 'OK   åpningene av § 50 a følger datoen og grensene'); process.exit(no.length || haddock ? 1 : 0);
}
const pct = (a, b) => (100 * a / Math.max(1, b)).toFixed(1) + ' %';
const HD = 8;   // the logbook has no course, so the ring is tried on this many

const qt = (a, p) => { if (!a.length) return NaN; const s = [...a].sort((x, y) => x - y); return s[Math.min(s.length - 1, Math.floor(p * s.length))]; };
function tables(R){
  const by = (rows, f) => { const m = new Map(); for (const r of rows) for (const k of [].concat(f(r))) m.set(k, (m.get(k) || 0) + 1); return [...m].sort((a, b) => b[1] - a[1]); };
  const list = (S, f, N) => by(S, f).map(([k, v]) => `${k} ${v} (${pct(v, N)})`).join(', ');
  // three counts: every cast; without those whose start lies on land in the chart (the logbook's place is a harbour or is rounded: nobody
  // casts there); and those again with § 50 a as it was on the day and without the fields closed later (a50 and st, above)
  const ok = r => !r.rule.length && !r.ring.length, sea = R.filter(r => !r.land), off = r => k => (k === 'snv50a' && r.a50) || (k === 'stengt' && r.st), day = r => !r.rule.some(k => !off(r)(k)) && !r.ring.some(k => !off(r)(k));
  for (const [lab, f] of [['alle under 28 m', () => true], ['15-21 m', r => r.len < 21], ['21-28 m', r => r.len >= 21], ['alle i 2025', r => r.t < '2026'], ['alle i 2026', r => r.t >= '2026']]){
    const A = R.filter(f), S = sea.filter(f), N = S.length;
    console.log(`${lab}: ${A.length} kast, lov ${pct(A.filter(ok).length, A.length)}; uten de ${A.length - N} som starter på land i kartet: ${N} kast, stedet lov ${pct(S.filter(r => !r.rule.length).length, N)}, hele ringen lov ${pct(S.filter(ok).length, N)}, og ${pct(S.filter(day).length, N)} med § 50 a og de stengte feltene slik de var den dagen`);
    console.log('   nei på stedet: ' + list(S.filter(r => r.rule.length), r => r.rule, N));
    console.log('   nei av ringen: ' + list(S.filter(r => !r.rule.length && r.ring.length), r => r.ring, N));
  }
  const nul = sea.filter(r => r.rule0.length); console.log('stedet lov når spørsmålet ikke sier arten: ' + pct(sea.length - nul.length, sea.length) + ', nei: ' + list(nul, r => r.rule0, sea.length));
  const bad = sea.filter(r => !ok(r));
  console.log('nei etter hovedområde: ' + by(sea, r => r.hom || 'uten').map(([k, v]) => `${k} ${bad.filter(r => (r.hom || 'uten') === k).length}/${v}`).join(', '));
  // the bottom under the rings: the best of the courses of each cast that has one free of land, on tiles with the detailed chart
  const B = R.filter(r => r.sim && r.b.some(b => b)), best = (f, g) => B.map(r => g(...r.b.filter(b => b).map(f)));
  console.log(`bunnen under ringen (${B.length} kast med detaljert kart og minst én ring uten land; ${R.filter(r => r.sim && !r.b.some(b => b)).length} har land i alle retninger, ${R.filter(r => r.land).length} starter på land i kartet)`);
  const row = (n, a, ps, d) => console.log('   ' + n + ': ' + ps.map(p => `${p * 100} % ${qt(a, p).toFixed(d)}`).join(', '));
  row('grunneste i ringen, beste kurs (m)', best(b => b[0], Math.max), [0.005, 0.01, 0.02, 0.05, 0.1, 0.5], 0);
  row('dypeste i ringen, beste kurs (m)', best(b => b[1], Math.min), [0.5, 0.9, 0.95, 0.98, 0.99, 0.995, 0.999], 0);
  row('bratteste 200 m, beste kurs', best(b => b[2], Math.min), [0.5, 0.75, 0.9, 0.95, 0.98, 0.99, 0.995], 3);
}

const steder = argv.indexOf('--steder') >= 0; if (steder) argv.splice(argv.indexOf('--steder'), 1);
const samle = argv.indexOf('--samle');
if (samle >= 0){ tables(argv.slice(samle + 1).flatMap(f => JSON.parse(readFileSync(f, 'utf8')))); process.exit(0); }
const del = (opt('--del') || '1/1').split('/').map(Number), ut = opt('--ut'), K = core(), {MAPD, P, EPOCH} = K;
K.set('S', K.newState()); K.S().zlic = {ru:1, gb:1, fo:1, gl:1}; await K.mapStart(); MAPD.budget = 400e6;
// --steder navn:lat,lon …: the spot check of the ring on the game's own chart (steg 278): every sea point of a 1 km grid within 12 km, the game's
// four boats on 15 October at noon, the best of the courses; how many can cast, and what stops the rest
if (steder){
  const H = (Date.UTC(2027, 9, 15, 12) - EPOCH) / 36e5, B = [['breisjark', 19], ['sjarkny', 12], ['kyst15', 40], ['kyst21', 90]];
  for (const a of argv){ const [n, ll] = a.split(':'), c = P(...ll.split(',').map(Number)), pts = [];
    await K.mapNeed(c, 16);
    for (let x = -12; x <= 12; x++) for (let y = -12; y <= 12; y++){ const p = {x:c.x + x, y:c.y + y}; if (x * x + y * y <= 144 && !K.isLand(p) && K.mapSimAt(p)) pts.push(p); }
    console.log(`${n}: ${pts.length} punkter i sjøen`);
    for (const [id, rom] of B){ const v = K.VESSELS[id], q = {H, len:v.len, wid:v.beam, rom, sp:'torsk', hav:null}, no = {}; let ok = 0, eks = null;
      for (const p of pts){ let best = null; for (let i = 0; i < HD; i++){ const w = K.snvCheck(K.snvPlace(p, i * 2 * Math.PI / HD, q), q); if (!best || w.length < best.length) best = w; if (!w.length) break; }
        if (!best.length) ok++; else { no[best[0].k] = (no[best[0].k] || 0) + 1; if (!eks || (/^(land|grunt|bratt|dypt)$/.test(best[0].k) && !/^(land|grunt|bratt|dypt)$/.test(eks.k))) eks = best[0]; } }
      console.log(`   ${id} (${v.len} m): kan kaste ${pct(ok, pts.length)}, ellers ${Object.entries(no).sort((a, b) => b[1] - a[1]).map(([k, m]) => k + ' ' + m).join(', ')}` + (eks ? `\n      «${eks.no}» / “${eks.en}”` : '')); }
  }
  process.exit(0);
}
const T = MAPD.man.tile, groups = new Map();
for (const c of JSON.parse(readFileSync(argv[0], 'utf8'))){ const [t, la, lo, lb, lp, len, beam, min, dep, sp] = c; if (la == null || lo == null) continue; const p = P(la, lo), k = Math.floor(p.x / T) + ':' + Math.floor(p.y / T); (groups.get(k) || groups.set(k, []).get(k)).push({t, p, q:lb == null ? null : P(lb, lp), len, beam, min, dep, sp}); }
const R = []; let i = 0;
for (const [k, L] of [...groups].sort()){
  if (i++ % del[1] !== del[0] - 1) continue;
  const ringT = 3; for (const c of L) await K.mapNeed(c.p, ringT);
  for (const c of L){
    const H = (localMs(c.t) - EPOCH) / 36e5, art = Object.keys(c.sp).sort((a, b) => c.sp[b] - c.sp[a])[0], q = {H, len:c.len, wid:c.beam, rom:null, sp:art ? ART[art] || 'annet' : null, hav:null};
    const no = r => [...new Set(r.items.filter(x => x.v === 'no' && x.block).map(x => x.k))], r = K.rulesAt({...q, gear:'snurrevad', p:c.p}), r0 = K.rulesAt({...q, sp:null, gear:'snurrevad', p:c.p});
    const o = {t:c.t, x:+c.p.x.toFixed(3), y:+c.p.y.toFixed(3), len:c.len, hom:K.ruHom(c.p), sim:K.mapSimAt(c.p), sp:q.sp, land:K.isLand(c.p), dep:Math.round(K.depthF(c.p)), a50:a50(c, q.sp, K.LL(c.p), r.nm), st:st(c, K.ruAt(0, c.p)), rule:no(r), rule0:no(r0), ring:null, b:[]};
    for (let i = 0; i < HD; i++){ const g = K.snvPlace(c.p, i * 2 * Math.PI / HD, q), b = K.snvBottom(g); o.b.push(b.land ? null : [+b.min.toFixed(1), Math.round(b.max), +b.steep.toFixed(3)]);
      if (o.ring && !o.ring.length) continue; const w = K.snvCheck(g, q).map(x => x.k); if (!o.ring || w.length < o.ring.length) o.ring = w; }
    R.push(o);
  }
  for (const pk of MAPD.packs) if (pk.kind !== 'core' && pk.buf){ pk.buf = null; pk.idx = null; pk.vec = null; pk.load = null; pk.coast = null; pk.coastQ = null; }
  for (const pk of MAPD.byTile.values()) if (pk.buf){ pk.buf = null; pk.idx = null; pk.vec = null; pk.load = null; pk.coast = null; pk.coastQ = null; }
  MAPD.blk.clear(); MAPD.bytes = 0; for (const n in MAPD.L){ const l = MAPD.L[n]; l.bx = l.by = l.ox = l.oy = NaN; l.b = null; }
}
if (ut) writeFileSync(ut, JSON.stringify(R));
tables(R);
