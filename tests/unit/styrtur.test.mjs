// A trip that begins by itself (the standing plan's, a way home or to shelter), with the game shut or open, sails banes that were searched
// before she moved, or waits till they are (steg 145, «Ferdig når» 2; core/17d-styr.js styrFirst and styrAsk, 06-services.js depart). Before
// it the plan's trip sailed the old points whenever nobody looked, and depart had booked the trip before the search with the game open began.
export default async function (t){
  const K = t.K, FARB = K.get('FARB'), PLAN = K.get('PLAN'), LANDQ = K.get('LANDQ'); K.set('S', K.newState()); const S = K.get('S');
  const sea = o => Object.assign({land:() => 0, coast:() => [1e9, 0], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true}, o || {});
  const keep = {}; for (const n of ['planBane', 'planEnd', 'planHarbour', 'leiaRoute', 'portBusy', 'mapNeed']) try { keep[n] = K.get(n); } catch (e){}
  S.lang = 'no'; S.tut = 0; S.boat.type = 'sjark'; K.applyVessel(); K.ensureFleet(); const b = S.boat, home = K.PORTS[0], HP = {x:home.p.x, y:home.p.y};
  const at = (dx, dy) => ({x:HP.x + dx / 1000, y:HP.y + dy / 1000}), bb = K.baneBoat('sjark', 8);
  // the search the test gives: held at the gate, a straight bane between the two ends, or none
  let gate = Promise.resolve(), open = null, asked = 0, old = 0, none = false; const shut = () => { gate = new Promise(r => { open = r; }); };
  K.set('mapNeed', async () => {});
  K.set('leiaRoute', async (a, z) => { old++; return {wps:[{x:z.x, y:z.y}], nm:1}; });
  K.set('planEnd', pid => pid ? {...at(0, 0), hd:0, px:HP.x, py:HP.y, id:pid} : null);
  K.set('planBane', async (a, z, ty, o) => { asked++; await gate; if (none) return {why:['Fant ingen bane: for trangt', 'Found no way: too narrow'], cause:'trangt'};
    const B = K.baneBuild([[a.x * 1000, a.y * 1000, 0], [z.x * 1000, z.y * 1000, 0]], Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852, Hmin:0}; });
  const turns = async n => { for (let i = 0; i < n; i++) await new Promise(r => setTimeout(r, 1)); };
  const until = async f => { for (let i = 0; i < 400 && !f(); i++) await turns(1); return f(); };
  const quay = () => { S.plan = null; S.draft = []; S.jobs = []; b.status = 'port'; b.port = home.id; b.berth = null; b.pos = {...HP}; b.v = 0; b.castUntil = null; b.fuel = 300; b.anch = null; S.rest = null; };
  // the standing plan's trip: a point on the way, a stop to fish and home again
  const trip = () => ({wps:[{...at(400, 0), port:null, fish:0, leia:true}, {...at(900, 200), port:null, fish:0.1}, {...at(500, 300), port:null, fish:0, leia:true}, {...HP, port:home.id, fish:0}], idx:0, speed:8, full:true, returning:false, depAt:null, ops:true, opsK:'fish', unsafe:[], p2:{from:0, to:1, start:{...HP, port:home.id}}});
  // one of the vessel's minutes: the planned departure and the sailing (05-vessels.js vesselStep), the weather and the plan's own engine held out of it
  const min = () => { S.t += 1; K.vesselStep(S.t / 60); };
  const off = pl => pl.wps.filter(w => w.leia && !w.bane).length;
  const wx = {}; for (const [n, f] of [['windAt', () => 3], ['hsAt', () => 0.2], ['stabTick', () => {}], ['lieDrift', () => {}], ['risk', () => {}], ['groundCheck', () => null], ['plan2Step', () => {}], ['seaDirF', () => 1], ['obsSail', () => {}], ['sjvSail', () => false]]){ wx[n] = K.get(n); K.set(n, f); }
  FARB.w = sea(); const was = PLAN.on;
  try {
    // ---- shut: nothing is different for the players ----
    PLAN.on = false; quay(); { const pl = S.plan = trip(), n = S.stats.trips; t.ok(K.depart() === true && b.status === 'unmooring' && S.stats.trips === n + 1 && S.plan === pl && !pl.b2 && !pl.b2w && asked === 0, 'uten flagget: hun kaster loss med en gang, som før, og ingenting søkes', [b.status, asked]); }
    PLAN.on = true;
    // saved while she lies at the quay for her way, and opened without the flag: the weather is asked as for any departure (Codex on #1188, 31.12.2026)
    quay(); shut(); { let pl = S.plan = trip(), hs = 0.2; K.set('hsAt', () => hs); K.depart(); hs = 9; min();
      t.ok(b.status === 'port' && !pl.delays && pl.depAt === S.t + 1, 'med flagget: holdt ved kai for veien, og avgangen utsettes ikke for været mens det søkes', [b.status, pl.delays, pl.depAt - S.t]);
      pl = S.plan = JSON.parse(JSON.stringify(pl)); PLAN.on = false; const n = S.stats.trips; min(); min();
      t.ok(b.status === 'port' && pl.delays === 1 && S.stats.trips === n && S.plan === pl, 'lagret imens og åpnet uten flagget i 9 m sjø: avgangen utsettes en time, som ellers', [b.status, pl.delays, S.stats.trips - n]);
      PLAN.on = true; K.set('hsAt', () => 0.2); S.plan = null; open(); await turns(10); asked = 0; gate = Promise.resolve(); }
    // ---- the game is shut (the minutes are played on): the plan's trip ----
    quay(); shut(); LANDQ.away = true; { const pl = S.plan = trip(), n = S.stats.trips, r = K.depart();
      t.ok(!r && b.status === 'port' && S.stats.trips === n && S.plan === pl, 'spillet lukket: driftsplanens tur begynner ikke før veiene er søkt, og ingenting er bokført', [r, b.status, S.stats.trips - n]);
      await turns(5); t.ok(asked > 0 && K.styrWaiting(), 'søket går, og tida du var borte, venter på det', asked);
      for (let i = 0; i < 3; i++) min();
      t.ok(b.status === 'port' && S.plan === pl && pl.depAt >= S.t && S.stats.trips === n, 'går minuttene likevel, ligger hun ved kaia og venter', [b.status, pl.depAt - S.t]);
      open(); await until(() => pl.b2); t.ok(pl.b2 && pl.b2.legs.length === 2 && !off(pl), 'søkt: planen har én bane til fisket og én hjem, og ingen av de gamle punktene står igjen', pl.b2 && [pl.b2.legs.length, off(pl)]);
      t.ok(!K.styrWaiting(), 'og minuttene går igjen');
      min(); t.ok(b.status === 'unmooring' && S.stats.trips === n + 1, 'så kaster hun loss', [b.status, S.stats.trips - n]);
      for (let i = 0; i < 4 && b.status === 'unmooring'; i++) min(); t.eq(S.stats.trips, n + 1, 'avgangen er bokført én gang');
      let on = true, k = 0; while (S.plan === pl && b.status === 'sailing' && pl.idx < pl.b2.legs[0].n && k++ < 60){ on = on && K.styrOn(pl); min(); }
      t.ok(on && k > 1 && old === 0, 'og hun følger banen til fisket; den gamle Autonav er ikke spurt', [on, k, old]);
      const F = pl.wps.find(w => w.fish > 0); t.ok(F && !F.leia, 'stoppet der hun fisker, er planens eget (driftsplanen kutter turen etter det)', F); }
    // ---- the search took longer than she drifted: after the fishing she has moved, and the way home is found from where she lies ----
    { const pl = S.plan, g = pl && pl.b2 && pl.b2.legs[1]; if (g){ b.status = 'sailing'; b.fishUntil = null; pl.idx = g.i0; b.pos = {x:b.pos.x + 0.06, y:b.pos.y}; const n0 = asked, p0 = {...b.pos}; shut(); min();
        await turns(5); t.ok(asked === n0 + 1 && K.styrWaiting() && Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y) < 1e-9, 'drevet 60 m under fisket, spillet lukket: veien hjem søkes fra der hun ligger, og hun venter på den', [asked - n0, K.styrWaiting()]);
        open(); await until(() => !pl.b2w); min(); t.ok(S.plan === pl && K.styrOn(pl) && Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y) < 0.4, 'og så går hun på en bane derfra', K.styrOn(pl)); } else t.ok(false, 'drevet under fisket: planen har ingen bane å gå hjem på'); }
    // ---- a way that is not there: the plan waits at the quay and tries again ----
    quay(); none = true; gate = Promise.resolve(); { const pl = S.plan = trip(), n = S.stats.trips; K.depart(); await until(() => S.plan !== pl || !pl.b2w); for (let i = 0; i < 3; i++) min();
      t.ok(b.status === 'port' && S.stats.trips === n && old === 0, 'ingen trygg vei nå: hun blir liggende, turen er ikke bokført, og den gamle Autonav får den ikke', [b.status, S.stats.trips - n, old]); }
    none = false; S.log.length = 0;
    // ---- the game open, you aboard: the same ----
    LANDQ.away = false; quay(); shut(); { const pl = S.plan = trip(), n = S.stats.trips; K.depart(); t.ok(b.status === 'port' && S.stats.trips === n, 'spillet åpent, du om bord: avgangen bokføres heller ikke der før veien er klar', [b.status, S.stats.trips - n]);
      open(); await until(() => pl.b2); min(); t.ok(b.status === 'unmooring' && S.stats.trips === n + 1, 'og så én gang', [b.status, S.stats.trips - n]); }
    // ---- a way home that begins at sea with the game shut (in the weather, «hjem samme vei») ----
    LANDQ.away = true; quay(); S.settings.autoTo = 'home'; b.status = 'idle'; b.port = null; b.pos = at(900, 200); S.trail = [{...HP, port:home.id}, {...at(300, 100), port:null}, {...at(600, 150), port:null}]; shut(); asked = 0;
    { K.startReturn(true, 20, true, 0, false); const pl = S.plan, p0 = {...b.pos}; t.ok(pl && pl.returning, '(hun er på vei hjem)'); min(); await turns(5);
      t.ok(asked === 1 && K.styrWaiting() && Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y) < 1e-9, 'returen søkes før hun går: én vei, helt hjem, og hun ligger stille mens den finnes', [asked, K.styrWaiting(), Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y)]);
      open(); await until(() => pl.b2 || !pl.b2w); t.ok(pl.b2 && pl.b2.legs.length === 1 && pl.wps[pl.wps.length - 1].port === home.id, 'returen har én bane til kaia', pl.b2 && pl.b2.legs.length);
      min(); t.ok(K.styrOn(pl) && b.v > 0, 'og hun går på den', b.v); }
    // ---- to the nearest quay in the weather ----
    old = 0; quay(); b.status = 'idle'; b.port = null; b.pos = at(900, 200); gate = Promise.resolve(); asked = 0; K.shelterReturn(20, 0); await until(() => S.plan); { const pl = S.plan;
      t.ok(pl && pl.returning && old === 0 && asked > 0, 'veien til nærmeste kai spørres hos den nye Autonav', [asked, old]); min(); await until(() => pl.b2 && !pl.b2w); min(); t.ok(pl.b2 && K.styrOn(pl), 'og hun går dit på en bane'); }
    // ---- nothing found at sea in a gale: she cannot stay, and goes the way she came as before ----
    quay(); b.status = 'idle'; b.port = null; b.pos = at(900, 200); S.trail = [{...HP, port:home.id}, {...at(300, 100), port:null}, {...at(600, 150), port:null}]; none = true; { K.startReturn(true, 20, true, 0, false); const pl = S.plan; min(); await until(() => !pl.b2w); const p0 = {...b.pos}; min();
      t.ok(S.plan === pl && !pl.b2w && pl.wps.length === 3 && Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y) > 0.01, 'finnes ingen bane, går hun hjem over vannet hun kom over', [pl.wps.length, Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y)]); }
    // ---- how often she has asked, and when a way was found, are the game's own and not the player's: nothing of it is in the save, and a game opened again asks anew
    // (Codex' review of #1188: the count lay on S.plan, so a boat that had been told no three times never asked again, map or no map) ----
    { const ask = K.get('styrAsk'), B2 = ['legs', 'len', 'at', 's', 'i', 'cap', 'plot'], more = pl => pl.b2 ? Object.keys(pl.b2).filter(k => !B2.includes(k)).join() : 'ingen baner'; none = true; quay(); b.status = 'idle'; b.port = null; b.pos = at(900, 200); S.trail = [{...HP, port:home.id}];
      K.startReturn(true, 20, true, 0, false); const pl = S.plan, had = Object.keys(pl).join(); asked = 0; for (let i = 0; i < 6; i++){ S.t += 21; ask(pl, b); await until(() => !pl.b2w); } const n = asked, raw = JSON.stringify(pl);
      t.ok(n === K.STYR.ask[0] && Object.keys(pl).join() === had, 'uten noen vei: hun spør ' + K.STYR.ask[0] + ' ganger og gir seg, og planen som lagres, har ingen nye felt', [n, had, Object.keys(pl).join()]);
      none = false; const again = S.plan = JSON.parse(raw); asked = 0; ask(again, b); await until(() => !again.b2w); t.ok(asked > 0 && !!again.b2, 'spillet lukket og åpnet igjen: hun spør på nytt, og får banen når det nå er en vei', [asked, !!again.b2]);
      t.eq(more(again), '', 'og banene i planen har bare feltene de hadde før');
      quay(); const q = S.plan = trip(), h2 = Object.keys(q).concat('b2', 'delays').sort().join(); K.depart(); await until(() => q.b2 && !q.b2w); min(); t.ok(q.b2 && more(q) === '' && Object.keys(q).every(k => h2.includes(k)), 'fra kai også: ingen nye felt i det som lagres', [more(q), Object.keys(q).join()]); }
    // ---- a route turned to another place than it was laid to (pl.alt, 06c-steder.js shallowOut; steg 146): its points do not lead there, so she is never sailed along them ----
    { const go = () => { quay(); b.status = 'sailing'; b.port = null; b.pos = at(900, 200); const pl = S.plan = {wps:[{...at(600, 150), leia:true}, {...HP, port:home.id}], idx:0, speed:6, alt:true}; STYR_ASKS.delete(pl); return pl; }, STYR_ASKS = K.STYR.asks, mv = p0 => Math.hypot(b.pos.x - p0.x, b.pos.y - p0.y) * 1000;
      none = true; asked = 0; let pl = go(), p0 = {...b.pos}; S.log = []; for (let i = 0; i < 100 && S.plan; i++){ min(); await until(() => !pl.b2w); }
      t.ok(asked === K.STYR.ask[0] && !S.plan && b.status === 'idle' && mv(p0) < 0.01 && S.log.some(l => /ingen trygg vei/.test(l.no)), 'en rute lagt om til et annet sted, uten noen vei dit: hun ligger stille, spør ' + K.STYR.ask[0] + ' ganger, og stopper med grunnen', [asked, !!S.plan, b.status, mv(p0), S.log.map(l => l.no)]);
      none = false; pl = go(); p0 = {...b.pos}; shut(); min(); for (let i = 0; i < K.STYR.hold + 5; i++) min(); t.ok(mv(p0) < 0.01 && !!pl.b2w, 'mens det søkes, ligger hun stille, også lenger enn hun ellers venter', [mv(p0), !!pl.b2w]); open(); await until(() => pl.b2); min(); min();
      t.ok(pl.b2 && K.styrOn(pl) && !pl.alt && mv(p0) > 1, 'og så går hun dit på banen', [!!pl.b2, pl.alt, mv(p0)]);
      pl = S.plan = Object.assign(go(), {b2w:{id:999, t:S.t}}); min(); min(); await until(() => pl.b2); t.ok(!!pl.b2, 'lukket midt i søket og åpnet igjen: det søkes på nytt'); PLAN.on = false; pl = go(); p0 = {...b.pos}; min(); t.ok(!S.plan && b.status === 'idle' && mv(p0) < 0.01, 'og er den nye tatt ut imens, stopper hun', [!!S.plan, b.status, mv(p0)]); PLAN.on = true; S.plan = null; }
    // ---- the net of the main ways not there (the file did not come): a short way is searched without it, a long one is told no and never guessed ----
    { const HL = K.HLED, was = [HL.net, HL.q], A = at(0, 0), far = {x:A.x + HL.direct + 10, y:A.y}, near = {x:A.x + 1, y:A.y}; HL.net = null; HL.q = Promise.resolve(null);
      const R = await K.get('hledBane')(A, far, 'sjark', {from:A, hour:0}), N = await K.get('hledBane')(A, near, 'sjark', {from:A, hour:0}), F = await K.get('hledFast')(A, near, 'sjark', {from:A, hour:0});
      t.ok(R && R.cause === 'led' && Array.isArray(R.why) && R.why.length === 2 && !R.bane, 'uten nettet av hovedleder: en lang vei får et nei med grunn, ikke en gjettet vei', R && [R.cause, R.why]); t.ok(N === null && F === null, 'og en kort søkes uten det', [N, F]);
      quay(); LANDQ.away = true; const pb = K.get('planBane'); K.set('planBane', async () => R); const pl = S.plan = trip(), n = S.stats.trips; pl.ops = false; K.depart(); await until(() => !pl.b2w);
      t.ok(b.status === 'port' && S.stats.trips === n && !pl.b2 && old === 0, 'turen som begynner da, blir liggende ved kaia og er ikke bokført', [b.status, S.stats.trips - n, old]); K.set('planBane', pb); LANDQ.away = false; [HL.net, HL.q] = was; }
    // ---- the one place the rest of the game asks for a way (autoVei) ----
    { const A = at(900, 200), Z = {...HP}, opt = {quick:true}, lv = K.get('leiaRoute'); let got = null; K.set('leiaRoute', (...a) => { got = a; return lv(...a); }); quay(); b.status = 'idle'; b.port = null; b.pos = {...A}; asked = old = 0;
      PLAN.on = false; let r = await K.autoVei(A, Z, null, home.id, opt); t.ok(old === 1 && asked === 0 && got.length === 5 && got[0] === A && got[1] === Z && got[3] === home.id && r.nm === 1, 'uten flagget går spørsmålet urørt til den gamle Autonav', [old, asked]);
      PLAN.on = true; r = await K.autoVei(A, Z, null, home.id, opt); const e = r.wps[r.wps.length - 1]; t.ok(old === 1 && asked === 1 && r.R.bane && Math.hypot(e.x - HP.x, e.y - HP.y) < 1e-4 && Math.abs(r.nm * 1852 - Math.hypot(900, 200)) < 5, 'med det svarer den nye: banens lengde, og punkter helt fram', [old, asked, r.nm]);
      none = true; r = await K.autoVei(A, Z, null, home.id); t.ok(r.why && old === 1, 'finner den ingen vei, sies det, og den gamle spørres ikke', [r.why, old]);
      r = await K.autoVei(A, Z, null, home.id, {last:true}); t.ok(r.nm === 1 && old === 2, 'bare den som må fram (redningsskøyta), får den gamle da', [r.nm, old]);
      t.ok(!K.styrWaiting(), 'og ingenting henger igjen i det tida borte venter på');
      // the day plan pulls a boat out that finds no way (06h-plan2-engine.js plan2NoWay): only where the search says there is none, not where it could not tell
      const pb = K.get('planBane'), DR = K.get('DR_NOWAY'), says = async R => { K.set('planBane', async () => R); const o = {legs:{}}; K.drLegPut(o, 'x', await K.drRoute(S.cur, A, Z, null, home.id), A, Z); return o.legs.x.none && DR.has(o.legs.x); };
      t.ok(await says({why:['a', 'b'], cause:'land'}) && await says({why:['a', 'b'], cause:'grunt'}), 'land eller grunt i veien: planen får vite at det ikke finnes noen vei');
      const un = []; for (const R of [null, {why:['a', 'b'], cause:'ukjent'}, {why:['a', 'b'], cause:'feil'}, {why:['a', 'b'], cause:'båt'}, {why:['a', 'b'], cause:'led'}, {why:['a', 'b'], cause:'trangt', far:true}]) un.push(await says(R));
      t.ok(un.every(v => v === false), 'kunne ikke søket svare (kartet, størrelsen, et fartøy i veien), er det ikke det samme', un); K.set('planBane', pb); none = false; K.set('leiaRoute', lv); }
    // ---- a boat of the fleet whose answer comes while another is bound ----
    quay(); LANDQ.away = false; K.storeVessel(K.curVessel()); const v1 = K.curVessel(), v2 = JSON.parse(JSON.stringify(v1)); v2.id = 'v2'; v2.crew = [{id:'c1', name:'Kari', role:'skipper'}]; S.fleet.push(v2); S.me = v1.id;
    shut(); let pl2, n2; K.onVessel(v2, () => { K.set('crewAboard', K.get('crewAboard')); S.crew = v2.crew; pl2 = S.plan = trip(); n2 = S.stats.trips; const ca = K.get('crewAboard'); K.set('crewAboard', () => [1]); try { K.depart(); } finally { K.set('crewAboard', ca); } });
    open(); await until(() => pl2.b2); t.ok(S.cur === v1.id && pl2.b2 && pl2.b2.legs.length === 2 && !S.plan, 'en annen båt i flåten får banene sine mens du er på din', pl2.b2 && pl2.b2.legs.length);
    S.fleet.length = 1; S.me = null;
  } finally { PLAN.on = was; FARB.w = null; LANDQ.away = false; for (const n in keep) K.set(n, keep[n]); for (const n in wx) K.set(n, wx[n]); S.plan = null; }
}
