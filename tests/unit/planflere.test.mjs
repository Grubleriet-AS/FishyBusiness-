// Gear bought after the plan was made (tilbakemelding #1125; Driftsplan 4 D4-1b, 31.12.2026): five tubs in the plan, thirteen more bought, and
// she set five of eighteen for good. The core says how many the plan works and how many it would share out now, and whether Start does it by
// itself (line and pots) or the player chooses (nets). In the game: tests/planflerestamper.py.
import { readFileSync } from 'node:fs';
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat; S.tut = 0; b.type = 'plastsjark'; K.applyVessel(); S.pgear = K.newPGear(); const pg = S.pgear;
  t.ok(typeof K.plan3Grown === 'function', 'kjernen sier om båten har mer redskap enn planen'); if (typeof K.plan3Grown !== 'function') return;
  const own = (kind, n) => { if (kind === 'line') Object.assign(pg.lines.hyse, {n, baited:n, bt:{makrell:n}}); else if (kind === 'garn') pg.nets = n ? [{id:'nx', mesh:180, ty:'bunn', n, cond:1, max:0.95}] : []; else pg.pots.big = n; };
  const plan = (kind, n, cand = 8) => { own('line', 0); own('garn', 0); own('teine', 0); own(kind, n); const o = K.plan3New({x:500, y:300}, kind === 'teine' ? 'teiner' : kind, kind === 'line' ? {lk:'hyse', bait:'makrell'} : {bait:'makrell'});
    o.home = 'x'; o.places = K.plan3Split(o).n.map((m, i) => ({id:'f' + i, k:'felt', n:m, x:500 + i, y:300})); o.sok = {cand:Array.from({length:cand}, (_, i) => ({x:500 + i, y:300}))}; S.ops = o; return o; };
  const sum = o => o.places.reduce((a, q) => a + q.n, 0);
  for (const [kind, n0, n1, share] of [['line', 5, 18, true], ['teine', 4, 12, true], ['garn', 12, 24, false]]){
    const o = plan(kind, n0); t.eq(sum(o), n0, kind + ': planen er laget for det båten hadde');
    t.eq(K.plan3Grown(o), null, kind + ': like mange som da den ble laget');
    own(kind, n1); const g = K.plan3Grown(o); t.ok(g && g.was === n0 && g.now === K.plan3Split(o).n.reduce((a, x) => a + x, 0) && g.now > n0, kind + ': kjøpt flere, planen sier fra', g);
    t.eq(g && g.share, share, kind + (share ? ': Start fordeler alt på nytt' : ': spilleren velger selv (målt dårligere på 15 og 21 meter)'));
    own(kind, Math.max(1, n0 - 1)); t.eq(K.plan3Grown(o), null, kind + ': færre enn før, ingen beskjed');
  }
  // room for one field only: the rest has no place in the ring, so nothing is said
  { const o = plan('line', 18); o.places = o.places.slice(0, 1); o.sok.cand = o.sok.cand.slice(0, 1); t.eq(K.plan3Grown(o), null, 'ringen har plass til bare én lenke: ingen beskjed hver gang'); }
  { const o = plan('line', 5); own('line', 18); o.fetch = true; t.eq(K.plan3Grown(o), null, 'en plan som bare henter redskapet: ingen beskjed'); }
  { const o = K.plan3New({x:500, y:300}, 'juksa', {}); o.places = [{id:'j', k:'juks', x:500, y:300}]; t.eq(K.plan3Grown(o), null, 'juksa: ingen beskjed'); }
  // the room for a string is asked where the plan lays it (f.st), not from the field's fixed point: with nets out at Dyrvik the page said
  // «får ikke plass der i den retningen» for strings that stood there, and to split «stampene»
  { const keep = {}; for (const [n, f] of Object.entries({isLand:q => q.x > 500.2 && q.x < 504, depthF:() => 80, legClear:() => true, ruBlockMsg:() => null})){ keep[n] = K.get(n); K.set(n, f); }
    const had = ['fmt', 'coordStr'].filter(n => !(n in globalThis)); if (had.includes('fmt')) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ','); if (had.includes('coordStr')) globalThis.coordStr = p => p.x + ', ' + p.y;
    try { const o = plan('garn', 12); o.places = o.places.slice(0, 1); const f = o.places[0]; f.hdg = Math.PI / 2; const room = () => K.plan2Check(o).warnings.map(String).filter(w => /får ikke plass/.test(w));
      f.st = {x:505, y:300}; t.eq(room(), [], 'lenka har plass der planen la den: ingen advarsel'); f.st = {x:499.9, y:300}; const w = room(); t.ok(w.length === 1 && /Velg et sted lenger ut/.test(w[0]) && !/stampene/.test(w[0]), 'uten plass sier siden hva du kan gjøre', w);
    } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; } }
  const src = readFileSync(new URL('../../src/js/ui/05d-plan2.js', import.meta.url), 'utf8');
  t.ok(/\(plan3Grown\(o\) \|\| \{\}\)\.share && !mySets\(\)\.length/.test(src), 'Start lager plassene på nytt bare når redskapet er om bord'); t.ok(/const g = plan3Grown\(o\), W/.test(src), 'og siden sier det før Start');
}
