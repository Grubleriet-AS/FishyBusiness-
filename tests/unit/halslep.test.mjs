// Tilbakemelding #1707: in the middle of hauling the nets a mission took the boat: a drifting boat of a tow mission came within 150 m, the
// tow was made fast (turMinute) and she sailed off with the haul still on her (b.gop). After that no gear could be hauled: «Redskapsarbeidet
// er allerede i gang». The tow waits for the gear, and a haul or a set she has left is stopped properly, with the rest standing in the sea.
export const scripts = ['js/ui/05f-turer.js'];   // («Kjør dit»: turGo, turSail)
export default async function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['windAt', 'hsAt', 'isLand', 'isLandFar', 'coastDistFar', 'groundCheck', 'sail', 'gopAbort']) keep[n] = K.get(n);
  try {
    K.set('windAt', () => 3); K.set('hsAt', () => 0.3); K.set('isLand', () => false); K.set('isLandFar', () => false); K.set('coastDistFar', () => 5); K.set('groundCheck', () => null); K.set('sail', () => {});   // (the way itself needs the map's tiles)
    b.type = 'sjark'; K.applyVessel(); S.lang = 'no'; S.tut = 0; S.me = S.cur; S.crew = [K.genCrew()]; S.crew[0].bi = null; S.t = 10 * 24 * 60 + 12 * 60; S.energy = 100;
    const pt = K.portById('finnsnes'), at = {x:pt.p.x + 2, y:pt.p.y + 1};
    const net = (id, dy) => ({id, vid:S.cur, kind:'garn', mesh:180, n:10, cond:1, tSet:S.t - 1440, depth:60, a:{x:at.x, y:at.y + dy}, b:{x:at.x + 0.3, y:at.y + dy}, acc:{sei:{kg:20, n:8, ts:20 * (S.t / 60 - 10)}}, dead:0, lost:null});
    const lie = () => { b.port = null; b.anch = null; b.fuel = 50; b.status = 'idle'; b.v = 0; b.pos = {...at}; b.gop = null; b.deckStop = false; S.plan = null; S.hold = []; S.sets = [net('g1', 0), net('g2', 0.05)]; };
    const tow = () => ({id:7, k:'slep', vid:S.cur, stage:'reach', to:'finnsnes', boat:'Prøve', owner:'Eier', p:{x:at.x + 0.05, y:at.y}, cap:0, t0:S.t, due:S.t + 5000, reach:1, h:1});

    // 1. the tow is not made fast while the gear is worked, and is when it is aboard
    lie(); let m = tow(); S.turer = {act:[m], board:[], done:[]};
    t.eq(K.startHaul('g1'), null, 'garna trekkes');
    S.t++; K.turMinute();
    t.ok(b.gop && b.status === 'fishing' && m.stage === 'reach', 'slepet venter mens garna trekkes', [b.status, m.stage]);
    b.gop.lead = 5; b.v = 0.3; S.t++; K.turMinute();
    t.ok(b.status === 'fishing' && m.stage === 'reach', 'også når hun ligger nesten stille med endetauene', [b.status, m.stage]);
    b.gop = null;
    b.status = 'idle'; b.v = 0; S.t++; K.turMinute();
    t.eq(m.stage, 'tow', 'når redskapet er om bord, festes slepet');
    lie(); m = tow(); S.turer = {act:[m], board:[], done:[]}; b.status = 'fishing'; b.fishUntil = S.t + 60; K.turMinute();
    t.eq(m.stage, 'tow', 'under juksing festes slepet som før');
    S.turer = {act:[], board:[], done:[]};

    // 2. she has left a haul under way (a planned departure taken by hand, or a save from before): the rest can be hauled
    for (const st of ['idle', 'sailing']){
      lie(); K.startHaul('g1'); b.gop.lead = 0; b.gop.done = 4; b.gop.prog = 0;
      b.status = st; S.plan = st === 'sailing' ? {wps:[{x:at.x + 5, y:at.y, port:null, fish:0}], idx:0, speed:6, returning:false} : null;
      S.t++; K.vesselStep(S.t / 60);
      const s = S.sets.find(x => x.id === 'g1');
      t.ok(!b.gop && s && s.n === 6 && !s.hauling, st + ': trekket er stoppet, og seks garn står igjen', [!!b.gop, s && s.n, s && s.hauling]);
      t.eq(b.status, st, st + ': båten fortsetter med det hun gjør');
      S.plan = null; b.status = 'idle'; b.v = 0; b.pos = {...s.a};
      t.eq(K.startHaul('g1'), null, st + ': resten av garna lar seg trekke');
      b.gop = null; b.status = 'idle'; b.pos = {...S.sets.find(x => x.id === 'g2').a};
      t.eq(K.startHaul('g2'), null, st + ': og den andre lenka');
    }
    // 3. a haul that is only held (an engine stop) goes on after it
    lie(); K.startHaul('g1'); b.prev = 'fishing'; b.status = 'engine'; b.engineUntil = S.t + 30; S.t++; K.vesselStep(S.t / 60);
    t.ok(b.gop && b.status === 'engine', 'motorstopp: trekket venter', [!!b.gop, b.status]);

    // 4. the seine and the trawl keep their own watch (snvStill, trwWatch): the tow is made fast as before with them out
    for (const [k, v] of [['kast', {}], ['slep', {st:'hal'}]]){ lie(); m = tow(); S.turer = {act:[m], board:[], done:[]}; b.status = 'fishing'; b[k] = v; K.turMinute(); b[k] = null;
      t.eq(m.stage, 'tow', k + ': uendret, slepet festes som før'); }

    // 5. the other missions: taking one, its minute and «Kjør dit» leave the haul alone
    let said = 0; globalThis.toast = () => { said++; }; globalThis.gearLogEntry = () => ({}); globalThis.coordStr = () => 'her'; globalThis.jobsHold = () => false; K.ensureFleet();   // (the runner takes it away again)
    const spot = {x:at.x + 0.05, y:at.y}, base = {vid:S.cur, cls:'kort', h:1, hTot:48, nm:5, base:1000, pay:1000, p:spot, owner:'Eier'};
    const kinds = {garn:{kind:'garn', n:4, kgFish:50}, prove:{kind:'stasjon', need:60, min:0}, ekko:{k:'prove', kind:'ekko', at:0, pts:[spot, {x:at.x + 1, y:at.y}, {x:at.x + 2, y:at.y}]}, foto:{fyr:{x:spot.x, y:spot.y, name:'Prøve'}},
      lete:{sp:'torsk', r:5, seen:[], min:0, stage:'fish'}, frakt:{from:'finnsnes', to:'finnsnes', kg:10, what:['post', 'mail']}, best:{to:'finnsnes', sp:'torsk', kg:100, q:0, cust:'Kunde'}, sesong:{to:'finnsnes', sp:'torsk', kg:100}};
    for (const k in kinds){
      lie(); K.startHaul('g1'); const g = b.gop, q = Object.assign({id:20, k}, base, kinds[k]); S.turer = {act:[], board:[q], done:[], seq:30, slots:4, v:4, at:S.t, tip:{t:0, n:0, k:0, said:0}};
      const why = K.turTake(20); S.t++; K.turMinute(); said = 0; await K.get('turGo')(20);
      t.eq([why, S.turer.act.length, said, b.gop === g, b.status, !!S.plan], [null, 1, 1, true, 'fishing', false], k + ': oppdraget tas, «Kjør dit» sier nei, og trekket går videre'); }
    S.turer = {act:[], board:[], done:[]};
    // (and tapped just before the haul began, while the way was looked for)
    { const lr = K.get('leiaRoute'); lie(); S.turer.act = [Object.assign({id:20, k:'foto'}, base, kinds.foto)]; let found; K.set('leiaRoute', () => new Promise(r => { found = () => r({wps:[at, spot]}); }));
      const p = K.get('turGo')(20); K.startHaul('g1'); found(); await p; K.set('leiaRoute', lr); t.ok(b.gop && b.status === 'fishing' && !S.plan, '«Kjør dit» rett før trekket: trekket går videre'); S.turer.act = []; }
    // but a route with a planned departure, to any mission: «Kast loss» in the middle of the haul (depart) left it under way
    lie(); S.plan = {wps:[{x:at.x + 5, y:at.y, port:null, fish:0}], idx:0, speed:6, returning:false, depAt:S.t + 300};
    K.startHaul('g1'); b.gop.lead = 0; b.gop.done = 4; K.depart(); t.eq(b.status, 'sailing', 'planlagt avgang: «Kast loss» midt i trekket');
    S.t++; K.vesselStep(S.t / 60); { const s = S.sets.find(x => x.id === 'g1'); S.plan = null; b.status = 'idle'; b.v = 0; b.pos = {...s.a}; t.eq([s.n, K.startHaul('g1')], [6, null], 'planlagt avgang: resten av garna lar seg trekke'); }

    // 6. every boat with every gear it is rigged for, set and hauled to the end: never stopped by the new line in vesselStep
    const V = K.get('VESSELS'), KIND = {garn:'garn', line:'line', teiner:'teine'}, abort = keep.gopAbort; let gone = 0, runs = 0; const bad = [];
    K.set('gopAbort', w => { gone++; return abort(w); });
    S.crew = [0, 1, 2, 3].map(() => Object.assign(K.genCrew(), {bi:null}));
    for (const type of Object.keys(V)) for (const r of V[type].rigs || []) if (KIND[r]) for (const op of ['set', 'haul']){
      const kind = KIND[r]; b.type = type; K.applyVessel(); lie(); gone = 0; runs++;
      const s = Object.assign(net('x', 0), {kind, n:3}, kind === 'line' ? {lk:'bank', hooks:900, baitW:{makrell:3}} : kind === 'teine' ? {pot:'big'} : {}, {acc:{}});
      b.status = 'fishing'; b.fishUntil = null; S.sets = op === 'haul' ? [s] : [];
      b.gop = {op, kind, sid:'x', s, n:3, done:0, prog:0, a:{...s.a}, b:{...s.b}, fishAfter:0, kg:0, rel:0, dead:0, hooksPer:kind === 'line' ? 300 : 0, soak:24, sub:0, sl:1, lead:0};
      let i = 0; for (; i < 900 && b.gop; i++){ S.energy = 100; for (const c of S.crew) c.fatigue = 0; S.t++; K.vesselStep(S.t / 60); }
      if (gone || b.gop || S.sets.length !== (op === 'set' ? 1 : 0)) bad.push([type, kind, op, gone, i, b.status, S.sets.length]); }
    t.ok(runs > 20, runs + ' løp: alle båter med garn, line og teiner'); t.eq(bad, [], 'alle settes og trekkes ferdig uten at vesselStep stopper dem');
  } finally { for (const n in keep) K.set(n, keep[n]); }
}
