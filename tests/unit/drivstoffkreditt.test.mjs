// Fuel on credit (Jonas 31.12.2026: yes to «Skal drivstoff også kunne tas på kreditt når både kassa og tanken er tomme?»). Before, a player
// without a krone and with a litre in the tank got nothing at the pump, and the plan went out on it and lay adrift for good (six places of
// six, tests/driftsplan4/plantank.py). Now the pump gives what the trip takes and no more; the money goes first and the rest below zero, the
// next landing covers it, and a tank that lasts gets none, so the debt never grows while she lies there. No new saved field: the running pump
// asks the rule each minute (fuelOnTab), and a build from before that opens such a save stops its pump, as it did.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, NM = K.get('NM');
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'mapReadyAt', 'plan2JobsHold', 'hsAt', 'plan2NewDay', 'plan2RulesWhy']) keep[n] = K.get(n);
  const sp = s => String(s || '').replace(/\s/g, ' '), ice0 = new Map(), fuel0 = new Map();
  try {
    S.lang = 'no'; S.me = S.cur; S.tut = 0; S.crew = [];
    let sea = 0.5, legs = true, fetched = [];
    K.set('mapReadyAt', () => true); K.set('hsAt', () => sea); K.set('plan2NewDay', () => {}); K.set('plan2RulesWhy', () => null);
    K.set('drFetch', (o, pairs) => { fetched = fetched.concat(pairs); }); K.set('drLeg', (o, a, ap, p) => legs ? {w:[[(a.x + p.x) / 2, (a.y + p.y) / 2]], h:2, d:K.kmTrue(a, p)} : null);
    K.set('depart', () => { if (K.portBusy(b)){ if (S.plan) S.plan.depAt = S.t + 1; return false; } b.status = 'sailing'; b.port = null; return true; });
    const said = () => (S.log || []).concat(S.msgs || []).map(x => sp(x.no || x.text || '')).join(' | '), H = () => S.t / 60;
    const boat = ty => { b.type = ty; K.applyVessel(); }, cap = () => K.get('BOAT').fuelCap, price = () => K.fuelPrice();
    const lie = (q, money, fuel) => { if (!ice0.has(q)){ ice0.set(q, q.ice); fuel0.set(q, q.fuel); } q.ice = false; S.log = []; if (S.msgs) S.msgs = []; S.plan = null; S.ops = null; S.rest = null; S.hold = []; S.energy = 100; S.cash = money; sea = 0.5; legs = true; fetched = [];
      b.status = 'port'; b.port = q.id; b.berth = 'main'; b.pos = {x:q.p.x, y:q.p.y}; b.gear = true; b.fuel = fuel; b.fueling = b.shift = b.after = b.land = b.landQ = b.anch = b.gop = b.sale = null; };
    const quay = (n = 600) => { let k = 0; for (; k < n && (b.shift || b.fueling); k++){ S.t++; K.quayMinute(); } return k; };
    const need = nm => { const v = K.get('BOAT').vmax; return Math.min(cap(), nm / v * K.fuelLph(v, 6)); };   // the litres of so many miles at full speed
    const P = K.PORTS.filter(q => !q.rorbu && q.fuel && q.mottak && !q.havOnly).sort((x, y) => x.p.y - y.p.y), pick = [P[4], P[P.length >> 1], P[P.length - 5]];
    t.ok(pick[2].p.y - pick[0].p.y > 800, 'tre havner med pumpe, spredt langs kysten: ' + pick.map(q => q.name).join(', '));

    // ---- 1. the player's own button at the pump: a trip out and in (30 nautical miles), the money first, the rest on credit
    for (const [i, q] of pick.entries()){
      const ty = ['trebat', 'skiff', 'sjark'][i]; boat(ty); lie(q, 0, 1); const L = need(30), at = q.name + ' (' + ty + '): ';
      K.startFueling(false); quay();
      t.ok(Math.abs(b.fuel - L) < 0.2 && Math.abs(-S.cash - (L - 1) * price()) < 2, at + '0 kr og 1 L på tanken: ' + L.toFixed(0) + ' L til en tur, og kontoen i minus for dem', {fuel:b.fuel, L, cash:S.cash});
      t.ok(/på kreditt/.test(said()) && /[Nn]este levering dekker det/.test(said()), at + 'loggen sier at det er på kreditt', said().slice(0, 200));
      const c1 = S.cash, f1 = b.fuel; for (let k = 0; k < 6; k++){ K.startFueling(false); quay(); S.t += 1440; b.foul = (b.foul || 0) + 0.05; } b.foul = 0; t.ok(S.cash === c1 && b.fuel === f1, at + 'trykker en gang til, og blir liggende i seks døgn mens skroget gror: gjelden vokser ikke', [c1, S.cash, f1, b.fuel]);
      b.fuel -= L / 2; const L2 = need(30), f2 = b.fuel; K.startFueling(false); quay(); t.ok(Math.abs(b.fuel - L2) < 0.2 && Math.abs(L2 - L) < L * 0.05 && Math.abs((c1 - S.cash) - (L2 - f2) * price()) < 2, at + 'halve turen brukt: bare det igjen', [b.fuel, c1 - S.cash]);
      // some money, not enough: it goes first
      const part = Math.round((L - 1) * price() / 2); lie(q, part, 1); K.startFueling(false); quay(); t.ok(Math.abs(b.fuel - L) < 0.2 && S.cash < 0 && Math.abs(part - S.cash - (L - 1) * price()) < 3, at + part + ' kr rekker halvveis: de går med, og bare resten er på kreditt', [b.fuel, S.cash]);
      // enough for the trip, not for a full tank: as before, for the money and no more
      const enough = Math.round((L + 2) * price()); lie(q, enough, 1); K.startFueling(false); quay(); t.ok(S.cash >= 0 && b.fuel > L && !/kreditt/.test(said()), at + 'penger nok til turen: ingen kreditt', [b.fuel, S.cash]);
      lie(q, 1e6, 1); K.startFueling(false); quay(); t.ok(b.fuel > cap() - 0.6 && !/kreditt/.test(said()), at + 'penger nok: full tank som før', b.fuel);
    }
    // the ocean vessels take tonnes, and have the overdraft: none here
    { const ty = Object.keys(K.get('VESSELS')).find(v => K.get('VESSELS')[v].cls === 'hav'); boat(ty); lie(pick[1], 0, 10); t.ok(K.startFueling(false) === false || !b.fueling || !K.fuelOnTab(), 'havfartøyet: ingen kreditt ved pumpa', b.fueling); b.fueling = b.shift = null; }

    // nothing of it is in what is saved (Codex, #1222): the running pump has the fields it always had, and a game saved while it runs and opened
    // again fills the rest on credit all the same, for the pump asks the rule each minute
    for (const [i, q] of pick.entries()){
      const ty = ['trebat', 'skiff', 'sjark'][i], at = q.name + ' (' + ty + '), lagret mens pumpa går: '; boat(ty); lie(q, 0, 1); const L = need(30); K.startFueling(false); for (let k = 0; k < 60 && !b.fueling; k++){ S.t++; K.quayMinute(); }
      const keys = Object.keys(b.fueling || {}).sort().join(), txt = JSON.stringify(S); K.set('S', JSON.parse(txt)); const S2 = K.get('S'), b2 = S2.boat; for (let k = 0; k < 60 && b2.fueling; k++){ S2.t++; K.quayMinute(); }
      t.ok(keys === 'done,liters,lpm,ops,pumpAt,t0,until', at + 'ingen nye felt i lagringen', keys);
      t.ok(Math.abs(b2.fuel - L) < 0.2 && S2.cash < 0 && !b2.fueling, at + 'åpnet igjen fyller hun ferdig på kreditt', {fuel:b2.fuel, L, cash:S2.cash});
      K.set('S', S); b.fueling = b.shift = null; }
    // the pump at it for money that is spent on something else meanwhile: on to what a trip takes, and no further
    { const q = pick[0]; boat('trebat'); lie(q, 1e5, 1); const L = need(30); K.startFueling(false); for (let k = 0; k < 60 && !b.fueling; k++){ S.t++; K.quayMinute(); } S.cash = 0; quay(); t.ok(b.fuel < L + 0.2 && b.fuel > L * 0.85 && S.cash < 0, 'pengene brukt på noe annet mens pumpa går: til en tur, og ikke full tank på kreditt', {fuel:b.fuel, L, cash:S.cash}); }

    // ---- 2. the plan casts off with what the trip takes
    const setup = (q, money, fuel, km, kr = {}) => { lie(q, money, fuel); S.home = q.id; const F = {x:q.p.x + km, y:q.p.y};
      S.ops = K.plan2New({v:K.get('DRV3'), home:q.id, rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:F.x, y:F.y}], dep:5, wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'trip'}});
      const o = K.plan2Ops(); o.M = q.id; o.made = {key:K.plan2Key(o)}; o.on = true; o.held = null; o.hold = 0; b.rig = 'juksa';
      o.run = {day:{t0:H(), end:H() + 8, home:H() + 8, steps:[{k:'ut'}, {k:'juks', pid:'a', h:3}, {k:'lever'}]}, i:1, trip:null, wait:null, t0:H()}; return o; };
    const go = (o, n = 600) => { K.plan2Go(o, H(), 1); let k = 0; for (; k < n && b.status === 'port' && (b.shift || b.fueling); k++){ S.t++; K.quayMinute(); } const w = o.run && o.run.wait; return {plan:!!S.plan, end:S.plan && S.plan.wps[S.plan.wps.length - 1].port, fuel:b.fuel, cash:S.cash, k:w && w.k, no:sp(w && w.no), on:o.on, stop:o.stop && o.stop.no}; };
    for (const [i, q] of pick.entries()){
      const ty = ['trebat', 'skiff', 'sjark'][i], km = 15; boat(ty); const at = q.name + ' (' + ty + '): ';
      let o = setup(q, 0, 1, km); const way = need(2 * km / NM), at0 = price(); let r = go(o);
      t.ok(r.plan && r.fuel >= way * 1.2 && r.fuel < Math.min(cap() - 0.5, way * 1.25 + need(5) + 0.5) && Math.abs(-r.cash - (r.fuel - 1) * at0) < 3, at + 'planen med 0 kr og 1 L: drivstoff til turen på ' + (2 * km) + ' km på kreditt, ikke full tank', {way, ...r});
      t.ok(/på kreditt/.test(said()) && /dekker det/.test(said()), at + 'og planen sier det', said().slice(0, 240));
      o = setup(q, 0, cap(), km); r = go(o); t.ok(r.plan && r.cash === 0 && !/kreditt/.test(said()), at + 'full tank og 0 kr: rett ut, ingen gjeld', r);
      o = setup(q, 1e6, 1, km); r = go(o); t.ok(r.plan && r.fuel > cap() - 0.6 && !/kreditt/.test(said()), at + 'penger nok: full tank som før', r);
    }

    // (the pump at it already for the last kroner after a landing, when she is to go: it goes on to what the trip takes)
    for (const ops of [true, false]){ boat('trebat'); const q = pick[1], km = ops ? 15 : 45, o = setup(q, 40, 1, km), way = need(2 * km / NM); K.startFueling(ops); for (let k = 0; k < 30 && !b.fueling; k++){ S.t++; K.quayMinute(); } const had = b.fueling && b.fueling.liters, r = go(o);
      t.ok(had > 0 && had < way && r.plan && r.fuel >= way * 1.2 && r.cash < 0 && /på kreditt/.test(said()), q.name + ': pumpa går alt for de siste 40 kronene (' + (ops ? 'planen' : 'knappen') + '): den fyller videre til det turen trenger', {had, way, ...r}); }

    // ---- 3. a quay with no pump: never out on a tank that does not last the trip. To the nearest pump first, when she reaches it
    boat('trebat');
    for (const q of pick){
      const at = q.name + ': ', near = K.PORTS.filter(z => z.fuel && !z.rorbu && z.id !== q.id && !K.portWhy(z, b.type)).map(z => ({z, d:K.kmTrue(z.p, q.p)})).sort((x, y) => x.d - y.d)[0];
      let o = setup(q, 0, need(near.d * 1.3 / NM), near.d * 3 + 20); q.fuel = false; let r = go(o);
      t.ok(r.plan && r.end === near.z.id && r.k === 'fuel' && r.no.includes(near.z.name) && r.cash === 0, at + 'ingen pumpe her, og tanken holder ikke til turen: til ' + near.z.name + ' (' + near.d.toFixed(0) + ' km) først', r);
      // (the tank lasts the trip, but then not to a pump: filled first, or she would lie there afterwards with a dry one)
      o = setup(q, 0, need(2 * 40 / NM) + need(near.d * 0.7 / NM), 40); q.fuel = false; r = go(o); t.ok(r.plan && r.end === near.z.id && r.k === 'fuel' && /pumpe etterpå/.test(r.no), at + 'tanken holder til turen, men ikke til en pumpe etterpå: dit først', r);
      o = setup(q, 1e6, 0, 30); q.fuel = false; r = go(o); t.ok(!r.plan && b.status === 'port' && r.on && r.k === 'fuel' && /ingen pumpe/.test(r.no) && /slep/.test(r.no), at + 'når hun ingen pumpe: hun blir liggende, og planen sier hva du kan gjøre', r);
      o = setup(q, 0, cap(), 15); q.fuel = false; r = go(o); t.ok(r.plan && r.end === q.id && r.k !== 'fuel', at + 'tanken holder: rett ut som før', r);
      q.fuel = fuel0.get(q);
    }
    // (out at sea between trips: the same tank, the same pump first; none within reach, or a tank that lasts: on with the day as before)
    for (const q of pick){
      const at = q.name + ', på sjøen: ', sea1 = (fuel, km = 60) => { const o = setup(q, 0, fuel, km); b.status = 'idle'; b.port = null; b.pos = {x:q.p.x + 8, y:q.p.y}; return o; }, near = K.PORTS.filter(z => z.fuel && !z.rorbu && !K.portWhy(z, b.type)).map(z => ({z, d:K.kmTrue(z.p, {x:q.p.x + 8, y:q.p.y})})).sort((x, y) => x.d - y.d)[0];
      let r = go(sea1(need(near.d * 1.3 / NM))); t.ok(r.plan && r.end === near.z.id && S.plan.returning && r.k === 'fuel' && r.no.includes(near.z.name), at + 'tanken holder ikke til turen: til pumpa i ' + near.z.name + ' (' + near.d.toFixed(0) + ' km) først', r);
      r = go(sea1(need(near.d * 0.3 / NM))); t.ok(r.plan && r.end === q.id && r.k !== 'fuel', at + 'når hun ingen pumpe: videre som før, hun blir ikke liggende der ute', r);
      r = go(sea1(cap(), 20)); t.ok(r.plan && r.end === q.id && r.k !== 'fuel', at + 'tanken holder: videre som før', r);
    }
    // (at the naust in a harbour with a pump, and no other within reach: over to the quay first, said)
    { const q = pick[1], qf = K.get('quayFace'), o = setup(q, 0, 0, 30); K.set('quayFace', () => ({})); b.berth = 'naust'; const r = go(o); K.set('quayFace', qf); b.berth = 'main'; t.ok(!r.plan && r.k === 'fuel' && /ved naustet/.test(r.no) && !/ingen pumpe/.test(r.no), 'ved naustet: planen sier at du må bort til kaia og fylle', r); }
    // the way to the pump not known yet, and the sea over the limit on it: she waits, and says it is the fuel
    { const q = pick[1]; let o = setup(q, 0, 8, 60); q.fuel = false; const T0 = K.get('plan2Trip'); const T = K.plan2Trip(o, o.run.day, 1); K.set('plan2Trip', () => T); legs = false; let r = go(o); t.ok(!r.plan && r.k === 'route' && /pumpa i/.test(r.no) && fetched.length === 1, 'veien til pumpa hentes først', r);
      legs = true; const wa = K.get('plan2WxAhead'); let n = 0; K.set('plan2WxAhead', (...a) => ++n === 1 ? {ok:true} : {ok:false, w:5, h:3, lim:2.4, wind:99}); r = go(o); K.set('plan2WxAhead', wa); K.set('plan2Trip', T0); t.ok(!r.plan && r.k === 'wx' && /pumpe er i/.test(r.no), 'for høy sjø på veien dit: hun venter på været', r); q.fuel = fuel0.get(q); }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const [q, v] of ice0) q.ice = v; for (const [q, v] of fuel0) q.fuel = v; b.type = 'sjark'; K.applyVessel(); S.ops = null; S.plan = null; S.hold = []; }
}
