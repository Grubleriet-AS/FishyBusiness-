// The same catch with the game open and shut (steg 267, docs/planer/fangst-lik.md; Driftsplan 4 D4-1b, 31.12.2026). V1: a string goes out on the
// heading the plan laid, not on the one the boat happens to have (the manoeuvring model and the minute step bring her in differently). In the
// game: tests/fangstlik.py sanntidf. (V2 and V3, the wait for a way, come with 06d-plan-felles.js and 11-boot.js)
export default async function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, keep = {}, had = ['fmt'].filter(n => !(n in globalThis)); if (had.length) globalThis.fmt = (x, d) => (+x).toFixed(d || 0);
  const put = (n, f) => { if (!(n in keep)) keep[n] = K.get(n); K.set(n, f); };
  try {
    S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); S.cash = 1e6; S.t = 60 * 24 * 40 + 300;
    // ---- V1
    t.ok(typeof K.plan2SetDir === 'function', 'V1: planen har en kurs for lina'); if (typeof K.plan2SetDir === 'function'){
      const A = {x:10, y:10}, deg = r => Math.round((r * 180 / Math.PI + 360) % 360);
      t.eq([K.plan2SetDir([], {x:10, y:12}, A), K.plan2SetDir([], {x:8, y:10}, A), K.plan2SetDir([{x:12, y:10}], {x:10, y:12}, A)].map(deg), [0, 90, 270], 'V1: samme vei som hun kommer inn, etter planens egne punkter');
      t.eq(deg(K.plan2SetDir([{x:12, y:10}, {x:10, y:10}], {x:0, y:0}, A)), 270, 'V1: et punkt på selve plassen sier ingenting'); t.eq(K.plan2SetDir([], {x:10, y:10}, A), 0, 'V1: ligger hun der alt, er det alltid det samme');
    }
    // the string itself: the boat comes in on two courses, and it lies the same
    put('isLand', () => false); put('depthF', () => 80); put('legClear', () => true); put('ruBlockMsg', () => null); put('fjordLimits', () => null); put('snvBoatNear', () => null);
    const set = (heading, act) => { S.pgear = K.newPGear(); Object.assign(S.pgear.lines.hyse, {n:4, baited:4, bt:{makrell:4}}); S.pgear.kits.n = 4; S.equip.linehaler = true; b.rig = 'line'; b.status = 'idle'; b.port = null; b.gop = null; b.pos = {x:500, y:300}; b.heading = heading; S.sets = []; S.crew = [0, 1].map(i => Object.assign(K.genCrew(), {id:'h' + i, fatigue:5, bi:false, off:false}));
      const why = K.gearCycle({x:500, y:300, act:Object.assign({op:'cycle', kind:'line', n:2, fid:'f1', final:true, only:'set', spec:{lk:'hyse'}, hdg:null}, act)}, 0), g = b.gop; return why ? why[0] : g && g.b ? [+g.b.x.toFixed(2), +g.b.y.toFixed(2)] : g && g.geo ? [+g.geo.b.x.toFixed(2), +g.geo.b.y.toFixed(2)] : JSON.stringify(g).slice(0, 300); };
    const s1 = set(0.3, {dir:Math.PI / 2}), s2 = set(2.1, {dir:Math.PI / 2}); t.eq(s1, s2, 'V1: båten kommer inn på to kurser, og lina ligger likt'); t.ok(Array.isArray(s1) && s1[0] > 500.5 && Math.abs(s1[1] - 300) < 0.02, 'V1: langs kursen planen la', s1);
    t.ok(JSON.stringify(set(0.3, {})) !== JSON.stringify(set(2.1, {})), 'V1: en tur fra før (uten kursen) går etter båten, som før');
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; }
}
