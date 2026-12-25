// The real trawl hauls looked up on the game's own chart (steg 32a, H4a of docs/planer/havsteget-h4-tral.md): for each haul of
// ers_tral.py --hal the mean depth along the tow, the statistical location and main area of its middle, and how good the spot was in the
// game just then (the pattern of 10f-trawl.js trwSpot, if the core has it), and the game's stock factor for that date. tral_tabell.py makes the trawl's table from them.
//   node tools/kalibrering/tral_punkt.mjs hal.json --del 1/4 --ut punkt1.json     (four at once: 1/4 … 4/4, under a minute)
import { readFileSync, writeFileSync } from 'node:fs';
import { core, localMs, tiles } from './kjerne.mjs';
const A = process.argv.slice(2), opt = k => { const i = A.indexOf(k); return i >= 0 ? A[i + 1] : null; }, D = (opt('--del') || '1/1').split('/').map(Number);
const K = core(['ruHom', 'isLand', 'depthF', 'lokOfCell', 'dist', 'RU', 'trwSpot', 'stockF', 'SPECIES']); K.set('S', K.newState()); await K.mapStart(); K.MAPD.budget = 400e6;
const H = JSON.parse(readFileSync(A[0], 'utf8')), jobs = [], out = [], t0 = Date.now();
H.forEach((h, i) => { if (h[3] == null || !(h[7] >= 45 && h[7] <= 600)) return; jobs.push({i, h, p:K.P(h[1], h[2]), q:K.P(h[3], h[4])}); });
for await (const L of tiles(K, jobs, 2, D)) for (const c of L){
  const d = K.dist(c.p, c.q); if (d > 75 || d < 1) continue; const Hh = (localMs(c.h[0]) - K.EPOCH) / 36e5; let n = 0, dep = 0, sp = null;
  for (let j = 0; j < 5; j++){ const u = j / 4, p = {x:c.p.x + (c.q.x - c.p.x) * u, y:c.p.y + (c.q.y - c.p.y) * u};
    try { await K.mapNeed(p, 1); if (K.isLand(p)) continue; dep += K.depthF(p); n++; if (K.trwSpot){ const s = K.trwSpot(p, Hh + c.h[7] / 60 * u); if (!sp) sp = {...s}; else for (const k in s) sp[k] += s[k]; } } catch (e){} }
  if (!n) continue; const m = {x:(c.p.x + c.q.x) / 2, y:(c.p.y + c.q.y) / 2}, l = K.lokOfCell(m).l; if (sp) for (const k in sp) sp[k] = +(sp[k] / n).toFixed(3);
  out.push([c.i, Math.round(dep / n), K.ruHom(m), l >= 0 ? K.RU.lok[l].c : '', sp, ['torsk', 'hyse', 'sei', 'blakveite'].map(s => +K.stockF(s, Hh).toFixed(3))]);
}
writeFileSync(opt('--ut'), JSON.stringify(out)); console.log(D.join('/'), out.length, 'av', jobs.length, 'hal,', Math.round((Date.now() - t0) / 1000) + ' s');
