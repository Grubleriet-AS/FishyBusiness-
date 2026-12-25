// Gamvik: before the departure minute there is a leg, but baneSail has not started it yet.
// Observe the real bench, including its hull samples, over a wait, a move and arrival.
import {readFileSync} from 'node:fs';

export default async function(t){
  const src = readFileSync(new URL('../../tools/autonav/benk.js', import.meta.url), 'utf8');
  const pl = {idx:0, b2:{at:-1, i:-1, s:0}}, g = {i0:0}, S = {plan:pl, boat:{}}, window = {};
  let request, exact;
  const world = {S, window, rorbuIn:t.K.rorbuIn, sitePockE:t.K.sitePockE, BOAT:{vmax:10}, FARB:{F:{n:{slice:0}}},
    planInto:route => { route.b2 = {}; },
    planEnd:(id, type, kind = 'main') => ({x:kind === 'naust' ? 3 : 1, y:2, hd:0, kind}),
    planBane:(a, z, type, o) => { exact = o.exact; request = [a.x, z.x, o.from?.kind, o.to?.kind]; return {why:['probe']}; }, HIND:{C:1}, tideH:() => 0, dynTick:() => {}, KN_MS:0.51444,
    dynCalOf:() => ({P:{}}), dynSquat:() => 0, baneLeg:() => g, baneOf:() => ({B:{len:20}}),
    baneV:() => 1, baneAt:(B, s) => ({X:s, Z:0, psi:0})};
  new Function(...Object.keys(world), '(' + src + ')()')(...Object.values(world));
  const {BK} = window, c = {m:0, st:{}}, seen = [];
  BK.sweep = (c, p) => seen.push(p.X);
  const step = fn => { const before = BK.banePre(S.plan); fn(); BK.watchBane(c, before); };
  step(() => {});
  t.eq(c.m, 0, 'venter ved kai uten å seile');
  t.eq(seen.length, 0, 'ingen treffprøver foran en båt som venter');
  step(() => { Object.assign(pl.b2, {at:0, i:0, s:8}); });
  t.eq(c.m, 8, 'første åtte meter');
  step(() => {});
  t.eq(c.m, 8, 'stopp på banen');
  step(() => { S.plan = null; });
  t.eq(c.m, 8, 'avbrutt tur teller ikke resten av banen');
  S.plan = pl;
  step(() => { pl.b2.s = 20; S.plan = null; });
  t.eq(c.m, 20, 'siste del telles én gang ved ankomst');
  t.eq(seen.join(','), '2,4,6,8,10,12,14,16,18,20', 'hele skrogsjekken én gang');

  // Catch-up yields until the new leg is in. The bench must not spend the minutes
  // on the old leg while its search is still pending.
  {
    const sim = {boat:{pos:{x:0,y:0}}, t:0}, ui = {}, events = [];
    const env = {...world, window:ui, S:sim, DYN:{}, LANDQ:{}, BOAT:{vcruise:8},
      depart:() => true, simAreaReady:() => true, sailWaiting:() => false,
      styrWaiting:() => { events.push('check'); return events.length === 1; },
      step:() => { events.push('step'); sim.t++; sim.boat.status = 'port'; sim.boat.port = 'home'; }};
    new Function(...Object.keys(env), '(' + src + ')()')(...Object.values(env));
    Object.assign(ui.BK, {begin:() => {}, finish:x => x, banePre:() => null, watchBg:() => {}});
    const result = await ui.BK.sailBg({nm:1}, {id:'home'}, {});
    t.ok(result.at && result.min === 1 && events.join(',') === 'check,check,step',
      'bakgrunnsbenken venter på ny bane før neste minutt', events);
  }
  // Vallersund: the game asks for a manoeuvre at the naust's berth too (styrPlan).
  const yard = {id:'yard', kind:'port', p:{x:4, y:0}}, house = {id:'home', kind:'naust', p:{x:5, y:0}};
  BK.A = yard;
  await BK.route2(house, yard.p, {x:6, y:0});
  t.ok(exact, 'benken krever samme kaiplass som kartplotteren');
  t.eq(request, [1,3,'main','naust'], 'manøver helt inn til naustkaia');
  BK.A = house;
  await BK.route2(yard, house.p, null);
  t.eq(request, [3,1,'naust','main'], 'manøver fra naustkaia');
  const checked = {wps:[yard.p], bane:{bane:{Q:[[3000, 2000]]}, havn:{dep:true}}};
  BK.plan(checked, yard, null, true);
  t.eq(S.plan.b2.plot, {port:house.id,kind:'naust'}, 'bakgrunnsbenken kjører vakta fra den faktiske kaiplassen');
  BK.A = {kind:'ll',p:house.p};
  BK.plan({...checked,bane:{...checked.bane,havn:{dep:false}}}, yard, null, true);
  t.eq(S.plan.b2.plot, {port:null,kind:'main'}, 'sjøstart i benken har ingen kaiplass');
  BK.A = house;
  BK.berthEnds = false;
  await BK.route2(yard, house.p, null);
  t.eq(request, [5,4,null,null], 'sammenligningen uten kaimanøver beholdes');

  // Havøysund. The candidate in the spatial index is about 180 m from the quay.
  // The observer must find the pocket, without making the entire bay navigable.
  const K = t.K, R = K.get('RBID').get('rb13'), x = 1098376.6, z = 145468.2;
  R.site = {o:[x,z], u:[0.34,0.9404]};
  K.set('siteOut', () => 0);
  for (const [name, pit] of [['benk', BK.pit], ['kart', K.farbSitePit]]){
    t.ok(pit(x - 4, z + 1), name + ' finner den mudrede gropa ved den faktiske rorbukaia');
    t.ok(!pit(x + 4, z - 1) && !pit(x - 24, z + 6), name + ' gir ikke fritak bak kaia eller utenfor gropa');
    t.ok(!pit(x - 0.4, z), name + ' beholder den første meteren ved fronten');
  }
  // Optional Hopp measurement in the background bench. The price comes from the game,
  // and an incomplete trip must never be confused with a short one.
  {
    const b = {status:'sailing', v:9}, sim = {boat:b, plan:{wps:[{}, {}]}}, ui = {};
    let stop = 1;
    const env = {...world, window:ui, S:sim, GAME_RATE:6, hopPrice:t.K.hopPrice,
      hopHoldOn:() => { b.v = 0; return b.hopHold = {}; },
      hopRun:() => ({min:57, realMin:10, kr:t.K.hopPrice(10), stop})};
    new Function(...Object.keys(env), '(' + src + ')()')(...Object.values(env));
    const bench = ui.BK;
    t.ok(typeof bench.hopSample === 'function', 'benken kan måle hva Hopp anslår før seilasen er ferdig');
    if (bench.hopSample){
      const rows = [];
      bench.hopSample(rows, 22);
      t.ok(b.v === 9 && !('hopHold' in b), 'målingen lar båten seile videre med samme fart');
      t.eq(bench.hopTimes(rows, {at:false, min:26})[0].krSailed, undefined, 'ingen sammenligning ved brutt tur');
      const priced = bench.hopTimes(rows, {at:true, min:78})[0];
      t.eq([priced.kr, priced.krSailed, priced.min, priced.minSailed], [8, 7, 57, 56], 'ett spillminutt kan vippe Hopp én krone');
      stop = 0;
      bench.hopSample(rows, 23);
      t.ok(rows[1].why && !bench.hopTimes(rows, {at:true, min:78})[1].krSailed, 'et tidligere stopp sammenlignes ikke med hele turen');
    }
  }
}
