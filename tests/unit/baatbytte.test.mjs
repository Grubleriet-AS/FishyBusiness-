// What it costs to go aboard another boat of yours (Driftsplan 4 D4-2, 02.01.2027): «Ta roret» in Rederi says it before you go (boardCost,
// core/06g-plan2.js). Each thing it says is held here against what the game then does: the plan waits or stops (plan2Go), goes over to day
// trips (p2Watch), the cod is confiscated at the landing (landConf). And it says nothing when the change costs nothing. South, middle and north
export const data = true;
export default function (t){
  const K = t.K; t.ok(typeof K.boardCost === 'function', 'spillet kan si hva et båtbytte koster'); if (typeof K.boardCost !== 'function') return;
  K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'); S.tut = 0; S.lang = 'no'; S.cash = 1e6; S.energy = 100;
  const had = ['fmt', 'kr', 'hm'].filter(n => !(n in globalThis)); for (const n of had) globalThis[n] = String;
  const keep = {}; for (const n of ['depart', 'drLeg', 'drFetch', 'mapReadyAt', 'hsAt', 'windAt', 'plan2RulesWhy']) keep[n] = K.get(n);
  let went = 0; K.set('depart', () => { went++; S.boat.status = 'sailing'; S.boat.port = null; return true; }); K.set('mapReadyAt', () => true); K.set('hsAt', () => 0.3); K.set('windAt', () => 3); K.set('plan2RulesWhy', () => null);
  K.set('drFetch', () => {}); K.set('drLeg', (o, a, ap, p) => ({w:[[(a.x + p.x) / 2, (a.y + p.y) / 2]], h:1, d:K.kmTrue(a, p)}));
  try {
    const A = S.fleet[0], B = K.newVesselObj('sjark', K.get('HOME0'), null); if (!S.fleet.includes(B)) S.fleet.push(B);
    const folk = n => Array.from({length:n}, (_, i) => Object.assign(K.genCrew(), {id:'bb' + S.cur + i, off:false, sleepW:false, fatigue:0, morale:70, traits:[], bi:null}));
    // a boat in port with a crew, and a plan that is on
    const put = (v, type, n, pid, {on = true, rhythm = 'day', rig = 'juksa', lic = null, tackle = 'mark'} = {}) => K.withVessel(v, () => { const p = K.portById(pid), b = S.boat; b.type = type; K.applyVessel(); S.lic = lic; b.kgear = false;
      Object.assign(b, {status:'port', port:pid, pos:{x:p.p.x, y:p.p.y}, anch:null, gop:null, land:null, landWait:null, shift:null, byc:null}); S.crew = folk(n); S.plan = null; S.hold = []; S.sets = []; S.jobs = []; S.sleep = null; S.rest = null;
      S.ops = K.plan2New({v:K.get('DRV3'), home:pid, M:pid, rig, jig:rig === 'juksa', tackle, dep:5, rhythm:'day', wx:{wind:99, hs:2.5}, land:{mode:'near', port:null, when:'trip'}, places:[{id:'a', k:rig === 'juksa' ? 'juks' : 'felt', x:p.p.x + 4, y:p.p.y, n:10, soak:24}]});
      const o = K.plan2Ops(); o.rhythm = rhythm; o.on = on; o.made = {key:K.plan2Key(o)}; o.run = null; return o; });
    const say = (v = B) => { const C = K.boardCost(v); return {from:C.from.map(l => l[0]), to:C.to.map(l => l[0]), en:C.from.concat(C.to).every(l => l[1] && l[1] !== l[0]), n:C.n}; };
    // what her plan does the minute she is to go, with you on another boat: gone, or what she waits or stops for
    const goes = v => K.withVessel(v, () => { const o = S.ops, H = S.t / 60; went = 0; o.run = {day:{t0:H, end:H + 8, home:H + 7, steps:[{k:'ut'}, {k:'juks', pid:'a', h:5}, {k:'hjem'}]}, i:1, trip:null, wait:null, t0:H}; K.plan2Go(o, H, 1); return {on:o.on, went, wait:o.run && o.run.wait && o.run.wait.k, stop:o.stop && o.stop.k}; });
    const byLat = K.PORTS.filter(p => p.mottak && !p.rorbu).sort((a, b) => b.p.y - a.p.y), pick = [byLat.find(p => p.p.y < 2080), byLat[byLat.length >> 1], byLat[byLat.length - 4]];
    t.ok(pick[0].p.y - pick[2].p.y > 1000, 'tre havner spredt langs kysten: ' + pick.map(p => p.name).join(', '));
    for (const {id, name} of pick){
      const lic = {hl:9, cod:20000, hyse:5000, sei:5000};
      // 1. nothing to say: a boat with a right of her own, a skipper and a mate to choose from, and day trips
      S.me = A.id; S.energy = 100; put(A, 'plastsjark', 3, id, {lic}); put(B, 'plastsjark', 3, id, {lic});
      let R = say(); const southCod = R.from.filter(l => /Nordsjøen/.test(l)); t.eq([R.from.length - southCod.length, R.to.length], [0, 0], name + ': koster byttet ingenting, sies ingenting', R);
      { const me = S.me; S.me = B.id; const g = goes(A); S.me = me; t.ok(g.on && g.went && !g.wait, name + ': og planen går videre uten deg', g); }
      // 2. one in the crew on a boat with room for more: the plan stops without you
      put(A, 'plastsjark', 1, id, {lic}); R = say(); t.ok(R.from.length === 1 && /skipper og en styrmann/.test(R.from[0]) && /Planen stopper\.$/.test(R.from[0]), name + ': én i mannskapet, planen stopper uten deg', R);
      { S.me = B.id; const g = goes(A); S.me = A.id; t.ok(!g.on && g.stop === 'roles', name + ': og det gjør den', g); }
      // 3. a boat with room for one: it waits, and the gear in the sea stands
      put(A, 'trebat', 1, id, {lic}); K.withVessel(A, () => { S.sets = [{id:'s1', vid:S.cur, kind:'line', n:4, tSet:S.t, a:{...S.boat.pos}, b:{...S.boat.pos}}]; }); R = say();
      t.ok(R.from.length === 1 && /venter til du er om bord igjen/.test(R.from[0]) && /4 .*blir stående i sjøen/.test(R.from[0]), name + ': plass til bare én: planen venter, og redskapet blir stående', R);
      { S.me = B.id; const g = goes(A); S.me = A.id; t.ok(g.on && !g.went && g.wait === 'one', name + ': og det gjør den', g); }
      // (a plan that is off waits for nobody)
      put(A, 'trebat', 1, id, {lic, on:false}); t.eq(say().from.filter(l => /lanen/.test(l)).length, 0, name + ': en plan som er av, nevnes ikke');
      // 4. round the clock: three are left
      put(A, 'breisjark', 3, id, {lic, rhythm:'watch'}); R = say(); t.ok(R.from.some(l => l === 'Uten deg er det tre om bord. Døgndrift krever fire, så skipperen går over til dagturer.'), name + ': døgndrift med tre igjen blir dagturer', R);
      t.eq(K.withVessel(A, () => { const o = S.ops, w = K.p2Watch(o); S.me = B.id; const x = K.p2Watch(o); S.me = A.id; return [w, x]; }), [true, false], name + ': og det gjør den');
      put(A, 'breisjark', 4, id, {lic, rhythm:'watch'}); t.eq(say().from.filter(l => /øgndrift/.test(l)).length, 0, name + ': med fire igjen sies ingenting om døgndrift');
      K.withVessel(A, () => { S.crew[0].off = true; S.crew[1].off = true; }); R = say(); t.ok(R.from.some(l => /det to om bord nå, og døgndrift krever minst tre/.test(l)), name + ': to av fire i land: dagturer til de er tilbake', R);
      // 5. the open group: the owner must be along. The landing takes what is over the bycatch
      put(A, 'plastsjark', 2, id); put(B, 'plastsjark', 2, id); R = say(); t.ok(R.from.filter(l => /bare levere torsk, hyse og sei som bifangst/.test(l)).length === 1, name + ': åpen gruppe uten eieren: bifangst', R);
      const conf = me => K.withVessel(A, () => { S.tripOwner = me; S.hold = [{sp:'torsk', kg:1000, t:S.t, q:1, fresh:100}]; const C = K.landConf(S.t / 60, K.quotaState(), K.access()); S.hold = []; S.tripOwner = true; return Math.round(C.codConf); });
      t.ok(conf(true) === 0 && conf(false) > 800, name + ': og torsken inndras på mottaket når eieren ikke var med', [conf(true), conf(false)]);
      put(A, 'plastsjark', 0, id, {on:false}); t.eq(say().n, 0, name + ': uten mannskap og med planen av går hun ingen steder: ingenting å si');
      // (the boat that is not the open group's: she never had it, so leaving her costs nothing)
      put(A, 'plastsjark', 2, id); S.me = B.id; t.eq(say(A).from.filter(l => /torsk, hyse og sei/.test(l)).length, 0, name + ': båten uten kvoterett mister ingenting når du går'); S.me = A.id;
      put(A, 'plastsjark', 2, id, {rig:'teiner'}); t.eq(say().from.filter(l => /torsk/.test(l)).length, 0, name + ': med teiner gjelder det ikke');
      // 6. the boat you come to: a bunk each round the clock, and your own rest
      put(A, 'plastsjark', 3, id, {lic}); put(B, 'breisjark', 4, id, {lic, rhythm:'watch'}); R = say(); t.ok(R.to.length === 1 && /har 4 køyer, og med deg blir dere 5/.test(R.to[0]), name + ': breisjarken med fire leide har ikke køye til deg', R);
      t.eq(K.withVessel(B, () => { const o = S.ops, me = S.me; S.me = B.id; const r = [K.p2Watch(o), K.plan3Rhythm(o)]; S.me = me; return r; }), [true, 'day'], name + ': døgndriften går videre, og en ny start gir dagturer');
      put(B, 'plastsjark', 3, id, {lic}); S.energy = 20; R = say(); t.ok(R.to.length === 1 && /20 % energi/.test(R.to[0]), name + ': du er sliten: planen venter på deg', R);
      { S.me = B.id; const g = goes(B); S.me = A.id; const g2 = goes(B); t.ok(!g.went && g.on && g2.went, name + ': hun venter med deg om bord, og går uten deg', [g, g2]); } S.energy = 100;
      // (round the clock she asks less of you than a day trip does, your watch and no more: between the two nothing is said, and she goes)
      { const P = K.get('DRP2'), nW = P.enMin + P.enH * P.watch, nD = K.p2MeNeed(), mid = (nW + nD) / 2, rund = e => K.withVessel(B, () => { const o = S.ops, H = S.t / 60, me = S.me; S.me = B.id; S.energy = e; went = 0; o.run = {day:{t0:H, end:H + 24, home:null, steps:[{k:'avgang'}, {k:'juks', pid:'a', h:5}]}, i:1, trip:null, wait:null, t0:H}; K.plan2Go(o, H, 1); S.me = me; return !!went; });
        t.ok(nD - nW > 2, 'døgndrift krever mindre av deg enn en dagtur', [nW, nD]);
        for (const [e, sier] of [[mid, 0], [nW - 2, 1]]) for (const laid of [false, true]){ put(B, 'breisjark', 3, id, {lic, rhythm:'watch'}); S.energy = e; if (laid) K.withVessel(B, () => { const H = S.t / 60; S.ops.run = {day:{t0:H, end:H + 24, home:null, steps:[{k:'avgang'}]}, i:0, trip:null, wait:null}; });
          const T = say().to.filter(l => /energi/.test(l)); t.ok(T.length === sier && T.every(l => /venter planen til du har hvilt\.$/.test(l)), name + ': døgndrift, ' + Math.round(e) + ' % energi, dagen ' + (laid ? 'lagt' : 'ikke lagt') + ': ' + (sier ? 'sagt' : 'ingenting sagt'), T); t.eq(rund(e), !sier, name + ': og det gjør hun'); }
        put(B, 'plastsjark', 3, id, {lic}); S.energy = mid; t.eq(say().to.filter(l => /kortere tur/.test(l)).length, 1, name + ': med dagturer sies det ved samme energi'); S.energy = 100; }
      t.ok(R.en, name + ': alt står på engelsk også');
    }
    // the North Sea's own cap, for a boat with a right north of 62° N: the owner must be along there too
    { const id = pick[0].id, lic = {hl:9, cod:20000, hyse:5000, sei:5000}; put(B, 'plastsjark', 2, id, {lic}); put(A, 'plastsjark', 2, id, {lic}); const P = {x:K.portById(id).p.x - 40, y:K.portById(id).p.y}; K.withVessel(A, () => { S.ops.places[0].x = P.x; S.ops.places[0].y = P.y; }); const z = K.ruByc({p:P, H:S.t / 60, len:10, gear:'juksa'});
      const R = say(); t.eq([z, R.from.filter(l => /torsk fra Nordsjøen som bifangst/.test(l)).length], ['nsjo', 1], 'Nordsjøen: eieren må være med for torsken der, også med kvoterett i nord', R); }
    // mackerel with the harp
    { const id = pick[1].id, lic = {hl:9, cod:20000, hyse:5000, sei:5000}; put(A, 'plastsjark', 2, id, {lic, tackle:'makrell'}); put(B, 'plastsjark', 2, id, {lic}); const R = say(), T = me => K.withVessel(A, () => { const m = S.me; S.me = me ? A.id : B.id; S.tripOwner = me; const x = K.plan3Tackle(S.ops); S.me = m; S.tripOwner = true; return x; });
      t.eq([R.from.filter(l => /makrell/.test(l)).length, T(true), T(false)], [1, 'makrell', 'mark'], 'harpa: uten eieren går hun over til annen fisk', R); }
    // it only asks: nothing of the game is changed by it, and nothing is said with one boat
    { const s0 = JSON.stringify([S.me, S.cur, S.tripOwner, S.fleet.map(v => K.withVessel(v, () => [S.ops, S.crew, S.boat, S.tripOwner]))]); say(); t.eq(JSON.stringify([S.me, S.cur, S.tripOwner, S.fleet.map(v => K.withVessel(v, () => [S.ops, S.crew, S.boat, S.tripOwner]))]) === s0, true, 'spørsmålet endrer ingenting'); }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; }
}
