// The orders when gear stands in the sea (Driftsplan 4 D4-2, 02.01.2027): «Trekk og flytt» (p2MoveTo) and «Trekk, lever og stopp»
// (p2FetchAll), 06g-plan2.js, given while the plan runs. Nothing may be left in the sea but by «Pause nå», which says so: after a move the
// strings at the old place are hauled and not set again there, and after «Trekk, lever og stopp» the plan hauls, lands, goes home and is off.
// South, middle and north. The dialog itself, and the days after the order with the game closed, are in tests/driftsplan4/glemt.py
export default function (t){
  const K = t.K; t.ok(typeof K.p2MoveTo === 'function' && typeof K.p2FetchAll === 'function', 'ordrene kan gis mens planen går'); if (typeof K.p2MoveTo !== 'function') return;
  K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, keep = {}, had = ['fmt', 'coordStr'].filter(n => !(n in globalThis)); if (had.includes('fmt')) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ','); if (had.includes('coordStr')) globalThis.coordStr = p => p.x.toFixed(2);
  for (const n of ['isLand', 'depthF', 'ruBlockMsg', 'plan2TideMin', 'planJigRate', 'hsAt', 'hsWork', 'drLeg', 'plan2RulesWhy', 'windAt', 'groundCheck', 'anchorSpot']) keep[n] = K.get(n);
  try {
    S.lang = 'no'; S.tut = 0; S.cash = 1e6; S.t = 60 * 24 * 40 + 5 * 60;
    K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1); K.set('hsAt', () => 0.4); K.set('hsWork', () => 0.4); K.set('windAt', () => 3); K.set('groundCheck', () => null);
    K.set('plan2RulesWhy', () => null); K.set('drLeg', (o, a, ap, p) => ({w:[], h:K.kmTrue(a, p) / 13, d:K.kmTrue(a, p)})); K.set('anchorSpot', () => ({ok:false, why:'deep'}));
    const PL = K.PORTS.filter(p => p.mottak && !p.rorbu).sort((a, c) => a.p.y - c.p.y), pick = [PL[PL.length - 4], PL[PL.length >> 1], PL[3]];
    const day = o => K.planDay(o, S.t / 60, K.plan2State(o)), hauls = d => d.steps.filter(s => s.k === 'trekk').map(s => s.old || s.pid), sets = d => d.steps.filter(s => s.k === 'sett').map(s => s.pid);
    // at sea on a trip of the plan, one string (hours old) at the plan's place, and the rest of the gear aboard
    const mk = (M, rig, hours) => { const kind = rig === 'line' ? 'line' : rig === 'garn' ? 'garn' : 'teine', lk = kind === 'line' ? 'hyse' : null; b.type = 'sjark'; K.applyVessel(); S.crew = [0, 1].map(i => Object.assign(K.genCrew(), {id:'h' + i, name:'A' + i + ' B', fatigue:5, bi:false, off:false, traits:[]})); K.setSkipper('h0'); K.setMate('h1'); S.me = 'x'; S.energy = 100; S.rest = null;
      b.fuel = K.get('BOAT').fuelCap; b.gop = null; b.anch = null; S.hold = []; S.jobs = []; S.gearLog = []; S.equip = {jukse:1, garnhaler:true, linehaler:true}; S.pgear = K.newPGear(); S.pgear.kits.n = 8; b.rig = rig; b.status = 'sailing'; b.port = null; b.pos = {x:M.p.x + 2, y:M.p.y};
      if (kind === 'garn') S.pgear.nets = [{n:6, cond:1, ty:'torsk'}]; else { S.pgear.lines.hyse.n = 6; S.pgear.lines.hyse.baited = 6; S.pgear.lines.hyse.bt = {makrell:6}; }
      const o = S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, rig, jig:false, places:[{id:'gml', k:'felt', x:M.p.x + 3, y:M.p.y, n:6, soak:kind === 'garn' ? 24 : 8, lk, sokT:S.t}], dep:5, rhythm:'day', wx:{wind:99, hs:99}, land:{mode:'port', port:M.id, when:'trip'}}); o.M = M.id; o.legs = {}; o.ring = {x:M.p.x + 3, y:M.p.y, r:1.8}; o.ring2 = null; o.made = {key:K.plan2Key(o)}; o.on = true; o.log = [{t:1, kind:'start', no:'x', en:'x'}]; o.t0 = 1;
      o.run = {day:null, i:1, trip:{to:2}, wait:null, dayN:4}; S.plan = {ops:true, wps:[{x:M.p.x + 3, y:M.p.y}], idx:0}; S.sets = [{id:'g1', vid:S.cur, kind, n:6, fid:'gml', a:{x:M.p.x + 3, y:M.p.y}, b:{x:M.p.x + 3.4, y:M.p.y}, tSet:S.t - hours * 60, acc:{}, dead:0, lost:null, cond:0.9, ...(lk ? {lk, hooks:1000} : {})}]; return o; };
    // the copy of the plan at the new place, as plan3Make leaves it
    const copy = (o, M) => { const n = Object.assign({}, o, {on:false, ring:{x:M.p.x + 9, y:M.p.y + 2, r:1.8}, places:[{id:'nyp', k:'felt', x:M.p.x + 9, y:M.p.y + 2, n:6, soak:o.rig === 'garn' ? 24 : 8, lk:o.rig === 'line' ? 'hyse' : null, sokT:S.t}], run:null, log:[], held:{t:0}, stop:{t:0}, paused:{t:0}}); n.made = {key:K.plan2Key(n)}; return n; };
    for (const M of pick) for (const rig of ['garn', 'line']){ const nm = M.name + ', ' + rig + ': ';
      // 1. moved on a trip: on as before, the log and its days kept, and what stands is hauled when its soak is up and not set again there
      let o = mk(M, rig, 30), n = copy(o, M), before = JSON.stringify(S.sets); K.p2MoveTo(o, n); let d = day(o);
      t.ok(S.ops === o && o.on && o.places[0].id === 'nyp' && o.ring.x === M.p.x + 9 && !o.held && !o.stop && !o.paused && !S.plan && b.status === 'idle' && o.run.replan && o.run.dayN === 4, nm + 'planen er på, på det nye stedet', [o.on, o.places, o.held, o.stop, o.run]);
      t.ok(o.log.length === 2 && o.log[1].kind === 'order' && o.t0 === 1 && K.plan2Made(o), nm + 'loggen og tallene følger med, og planen er laget', o.log);
      t.eq(JSON.stringify(S.sets), before, nm + 'redskapet i sjøen er urørt av selve flyttingen');
      t.ok(hauls(d)[0] === 'set:g1' && !d.steps.find(s => s.old === 'set:g1').reset && sets(d).every(x => x === 'nyp') && sets(d).length === 1, nm + 'det gamle trekkes og settes ikke igjen der, og hun setter på det nye', d.steps.map(s => s.k + ':' + (s.old || s.pid || '')));
      // 2. the soak not up: it stands until then, the day says so, and the next day hauls it
      o = mk(M, rig, 2); K.p2MoveTo(o, copy(o, M)); d = day(o); const sk = d.skipped.find(x => x.id === 'set:g1'); const t1 = S.t; S.t += 1440; const d2 = day(o); S.t = t1;
      t.ok(!hauls(d).includes('set:g1') && sk && /ståtida/.test(sk.no) && hauls(d2).includes('set:g1'), nm + 'satt nå nettopp: står til ståtida er ute, så trekkes det', [sk, hauls(d2)]);
      // 3. held by you: the plan is moved and still waits for you; your own route is not touched
      o = mk(M, rig, 30); o.held = {t:S.t}; S.plan = {wps:[{x:0, y:0}], idx:0}; const mine = S.plan; K.p2MoveTo(o, copy(o, M)); t.ok(o.held && o.on && S.plan === mine && b.status === 'sailing' && o.places[0].id === 'nyp', nm + 'du har båten: ruta di står, og planen venter på det nye stedet', [o.held, b.status]);
      // 4. the plan stopped or was paused while the new place was made: moved, and still off
      o = mk(M, rig, 30); o.on = false; o.stop = {t:S.t, k:'fuel', no:'tom', en:'dry'}; const r0 = o.run; K.p2MoveTo(o, copy(o, M)); t.ok(!o.on && o.stop && o.stop.k === 'fuel' && o.run === r0 && o.places[0].id === 'nyp', nm + 'stoppet den imens, er den fortsatt av', [o.on, o.stop]);
      // 5. «Trekk, lever og stopp» on a trip: everything in whatever the soak, nothing set, landed, home; and then the plan is off
      o = mk(M, rig, 2); S.hold = [{sp:'torsk', kg:200, t:S.t, q:1, fresh:100}]; t.eq(K.p2FetchAll(o), true, nm + 'ordren vet at planen gikk'); d = day(o);
      t.ok(o.on && o.fetch && !S.plan && hauls(d).join() === 'gml' && !sets(d).length && d.steps.some(s => s.k === 'lever') && d.steps.some(s => s.k === 'hjem') && d.steps.findIndex(s => s.k === 'trekk') < d.steps.findIndex(s => s.k === 'lever'), nm + 'trekker alt nå, leverer og går hjem, og setter ingenting', d.steps.map(s => s.k));
      t.ok(o.log.some(e => e.kind === 'order' && /trekke redskapet, levere og stoppe/.test(e.no)), nm + 'og det står i loggen', o.log.map(e => e.no));
      S.sets = []; S.hold = []; b.status = 'port'; b.port = M.id; b.pos = {...M.p}; K.plan2Boundary(o, S.t / 60); t.ok(!o.on && !o.fetch, nm + 'når alt er inne og levert, er planen av', [o.on, o.fetch]);
      // 6. given while you have the boat: she is given back, and your route ends
      o = mk(M, rig, 2); o.held = {t:S.t}; S.plan = {wps:[{x:0, y:0}], idx:0}; K.p2FetchAll(o); t.ok(!o.held && !S.plan && o.fetch && b.status === 'idle', nm + 'har du båten, gis den tilbake', [o.held, S.plan, b.status]);
      // 7. «Hent redskapet» of a plan that is off: as before, and no order in the log
      o = mk(M, rig, 30); o.on = false; S.plan = null; b.status = 'port'; b.port = M.id; b.pos = {...M.p}; o.paused = {t:S.t}; t.ok(!K.p2FetchAll(o) && o.on && o.fetch && !o.paused && !o.log.some(e => e.kind === 'order'), nm + '«Hent redskapet» på en plan som er av, er som før');
      // 8. «Pause nå»: off, and the gear stands where the player chose to leave it
      o = mk(M, rig, 30); K.plan2Pause(o); t.ok(!o.on && o.paused && S.sets.length === 1, nm + '«Pause nå» lar redskapet stå'); }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; }
}
