// The quays are long enough for the boats that lie at them (steg 325, core/01-world.js UNIT_L, unitAlong; core/06b-coastports.js longShips):
// no boat sticks out more than half a metre past the end of the quay at any plant, yard or shop that takes her, at the plant's berth or the fuel berth; the places that take the trawler
// of 60 m or the seiner of 75 m have the longer quay, the others the common one; and the coast's boats lie where they lay.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K, {UNITS, PORTS, VESSELS, ugeo, unitL} = K, ut = [], flytt = []; let n = 0;
  for (const p of PORTS){ const U = UNITS[p.id]; if (!U) continue; const g = ugeo(U);
    for (const k in VESSELS){ const V = VESSELS[k]; if (V.cls !== 'hav' ? p.havOnly : p.sted ? !(K.quayFace(p.id, 'main').hl * 2 * 0.9 >= V.len + 2) : K.portWhy(p, k)) continue;   // (a yard or a shop: placeWhy's rule for the length; its room to turn needs the map)
      for (const kind of ['main', 'bunker']){ const b = K.berthPose(p.id, k, kind); if (!b) continue; const [lx, lz] = unitL(U, b.x * 1000, b.y * 1000), o = Math.abs(lx) + V.len / 2 - g.E; n++;
        if (!(o <= 0.5)) ut.push(p.name + ' ' + k + ' ' + kind + ' ' + o.toFixed(1) + ' m'); if (!(lz > 0)) ut.push(p.name + ' ' + k + ' står på kaia');
        if (V.cls !== 'hav' && Math.abs(lx - g.berth[kind][0]) > 0.001) flytt.push(p.name + ' ' + k); } } }
  t.ok(n > 5000 && !ut.length, 'ingen båt stikker ut forbi kaia hun ligger ved (' + n + ' plasser prøvd)' + (ut.length ? ': ' + ut.length + ', ' + ut.slice(0, 6).join(', ') : ''));
  t.ok(!flytt.length, 'kystbåtene ligger der de lå' + (flytt.length ? ': ' + flytt.slice(0, 5).join(', ') : ''));
  const lang = PORTS.filter(p => UNITS[p.id] && UNITS[p.id].l), skal = PORTS.filter(p => UNITS[p.id] && !UNITS[p.id].y && !p.sted && ['bunntral', 'pelagisk'].some(k => !K.portWhy(p, k)));
  t.ok(lang.length >= 10 && lang.map(p => p.id).sort().join() === skal.map(p => p.id).sort().join(), 'den lange kaia står der de største båtene tas imot, og bare der: ' + lang.map(p => p.name).join(', '));
  const py = [...readFileSync(new URL('../../tools/steder/fotavtrykk.py', import.meta.url), 'utf8').match(/^LANG = \{(.*)\}/m)[1].matchAll(/'(\w+)'/g)].map(m => m[1]);
  t.ok(py.sort().join() === lang.map(p => p.id).sort().join(), 'verktøyet som setter ned stedene (fotavtrykk.py), har den samme lista');
  t.ok(lang.every(p => p.mk.q[0] >= 70), 'der er kaia på ekte også over 70 m');
  t.ok(lang.every(p => { const U = UNITS[p.id]; return U.f[0] === K.UNIT_L.E && Math.min(...U.f.filter((v, i) => !(i % 2))) === -K.UNIT_L.E; }), 'fyllingen bak følger kaia ut');
  // by the chart's own depths she lies where there is water along the face, innseiling.json's «plass» (07-harbours.js berthSlide, steg 146): only with them on, her whole hull within the face, the
  // same side to and the same way out from it, and the fuel berth where it was
  { const SJO = K.get('SJO'), INN = K.get('INNSEILING'), on = SJO.on, p0 = INN.plass, fresh = () => { for (const k in K.BERTHPOSE) delete K.BERTHPOSE[k]; }; try {
      const y = PORTS.find(p => UNITS[p.id] && UNITS[p.id].vs), U = UNITS[y.id], at = (kind = 'main') => { fresh(); const b = K.berthPose(y.id, 'kyst15', kind); return [...unitL(U, b.x * 1000, b.y * 1000).map(v => +v.toFixed(2)), +b.hd.toFixed(3), +b.a.toFixed(2)]; };
      INN.plass = {[y.id]:{kyst15:-12}}; SJO.on = false; const a = at(); SJO.on = true; const b = at(), f = at('bunker'); INN.plass = {}; const c = at(), g = at('bunker');
      t.ok(Math.abs(b[0] - a[0] + 12) < 0.05 && Math.abs(b[1] - a[1]) < 0.05 && b[2] === a[2] && Math.abs(b[3] - a[3] + 12) < 0.05, 'med sjøkartets dybder ligger hun 12 m lenger vest langs den samme kaia', [a, b]);
      t.eq(c.join(), a.join(), 'et sted uten en slik plass: der hun lå'); t.eq(f.join(), g.join(), 'og drivstoffkaia er den samme');
      const bad = []; let m = 0; for (const [id, o] of Object.entries(p0 || {})) for (const [ty, h] of Object.entries(o)){ m++; const u = UNITS[id], V = VESSELS[ty]; if (!u || !V || !Number.isFinite(h) || !h || (INN.dybde[id] || {})[ty] === 'kai'){ bad.push([id, ty, h]); continue; } const q = ugeo(u), lx = q.berth.main[0] + K.unitAlong(u, 'main', V.len) + h; if (Math.abs(lx) + V.len / 2 > q.E) bad.push([id, ty, h, lx]); }
      t.ok(m > 0 && !bad.length, 'innseiling.json «plass»: ' + m + ' båter ved ' + Object.keys(p0 || {}).length + ' steder, alle innenfor kaia og på et sted som ikke er stengt for dem', bad.slice(0, 5));
  } finally { SJO.on = on; INN.plass = p0; fresh(); } }
}
