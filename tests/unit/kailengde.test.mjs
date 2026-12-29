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
}
