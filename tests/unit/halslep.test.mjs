// Tilbakemelding #1707: in the middle of hauling the nets a mission took the boat: a drifting boat of a tow mission came within 150 m, the
// tow was made fast (turMinute) and she sailed off with the haul still on her (b.gop). After that no gear could be hauled: «Redskapsarbeidet
// er allerede i gang». The tow waits for the gear, and a haul or a set she has left is stopped properly, with the rest standing in the sea.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['windAt', 'hsAt', 'isLand', 'isLandFar', 'coastDistFar', 'groundCheck', 'sail']) keep[n] = K.get(n);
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
    b.gop = null; b.kast = {}; K.turMinute(); t.eq(m.stage, 'reach', 'og med snurrevaden ute'); b.kast = null;
    b.slep = {}; K.turMinute(); t.eq(m.stage, 'reach', 'og med trålen ute'); b.slep = null;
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
  } finally { for (const n in keep) K.set(n, keep[n]); }
}
