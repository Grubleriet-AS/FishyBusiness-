// discord:90: a tow mission where the boat went to the casualty, stopped, had to be given a new route again and again, and no line went
// over. «Kjør dit» led to where she lay when it was tapped, and she drifts with the wind (3 % of it) all the way there: at 10 knots over
// eight nautical miles your boat stopped 200 m to 1.2 km from her, and the line goes over within 150 m. And a mission taken with one boat
// of the company was never made fast by another one sent to her. The real minutes run here (turMinute, vesselStep, sail and the autopilot
// dynAuto) on open water; only the map, the wind, the sea and the way found are given.
export const scripts = ['js/ui/05f-turer.js'];   // («Kjør dit»: turGo, turSail)
export default async function (t){
  const K = t.K, none = () => {}; let ground = null;
  for (const [k, v] of Object.entries({hsAt:() => 0.5, isLand:() => false, isLandFar:() => false, coastDistFar:() => 5, coastDist:() => 5, coastSegHit:() => false, groundCheck:(a, b) => ground ? ground(a, b) : null, gridScale:() => 1, gridGamma:() => 0,
    curBoat:() => ({x:0, y:0, m:0, tx:0, ty:0}), seaDirF:() => 1, seaPartsNear:() => ({w:0.5, tp:4.5, dir:135, sw:0, swTp:0, swDir:0}), sjvSail:() => false, sjvAuto:() => null, obsSail:none, dynBank:none, dynContact:none, dynObsNear:() => ({boxes:[], units:[]}),
    dynAvoid:() => null, dynGroundAhead:() => null, dynTight:() => false, dynLineHarb:() => ({out:null}), dynShallowF:() => 1, depthNav:() => 200, leiaRoute:async (a, b) => ({wps:[a, b]})})) K.set(k, v);
  globalThis.toast = none; globalThis.jobsHold = () => false; globalThis.save = none; globalThis.coordStr = () => 'her';   // (the runner takes them away again)
  function start(type, W, from, nm, by){
    const S = K.newState(); K.set('S', S); const b = S.boat; b.type = type; K.applyVessel(); S.lang = 'no'; S.tut = 0; S.me = S.cur; S.t = 10 * 1440 + 720; S.energy = 100; K.ensureFleet(); K.DYN.on = false; K.DYN.line = null;
    K.set('windAt', () => W); K.set('windDir', () => from); ground = null;
    b.port = null; b.anch = null; b.fuel = K.BOAT.fuelCap; b.status = 'idle'; b.v = 0; b.dyn = null; b.pos = {x:900, y:200}; S.draftSpeed = K.BOAT.vcruise;
    const m = {id:7, k:'slep', cls:'mid', vid:by || S.cur, stage:'reach', to:'finnsnes', boat:'Prøve', owner:'Eier', p:{x:900, y:200 - nm * K.NM}, t0:S.t, due:S.t + 9000, reach:nm / K.turV(), h:1, L:6};
    S.turer = {act:[m], board:[], done:[]}; return {S, b, m};
  }
  // «Kjør dit» tapped once, then the minutes until the line is over or she has lain still for three
  async function once(type, W, from, o = {}){
    const {S, b, m} = start(type, W, from, o.nm || 8, o.by); if (o.lop) m.cls = 'lop'; if (o.ground) ground = o.ground;
    await K.get('turGo')(7); let pl = S.plan; const n0 = pl.wps.length; if (o.own) S.plan = Object.assign({}, pl, {wps:pl.wps.map(w => ({...w}))}); if (o.shut) S.plan = JSON.parse(JSON.stringify(pl)); pl = S.plan; const tap = JSON.parse(JSON.stringify(pl)); if (o.live) K.DYN.on = true;
    let still = 0; const d = o.live ? K.dynState(b) : null;
    for (let i = 0; i < 900 && m.stage === 'reach' && still < 3; i++){ S.t++; K.turMinute();
      if (o.live && b.status === 'sailing'){ for (let T = 0; T < 60 && b.status === 'sailing'; T += 0.2) K.dynAuto(d, 0.2); } else if (!o.live) K.vesselStep(S.t / 60);
      if (b.status === 'idle') still++; }
    return {st:m.stage, km:K.dist(b.pos, m.p), more:pl.wps.length - n0, vid:m.vid, cur:S.cur, tap, end:JSON.parse(JSON.stringify(pl))};
  }
  // 1. every boat type, calm to a gale, the wind from all sides: one tap, and the line goes over
  const ALL = Object.keys(K.VESSELS), bad = []; let most = 0;
  for (const ty of ALL) for (const W of [0, 3, 8, 14, 20]) for (const from of [0, 90, 180, 270]){ const r = await once(ty, W, from); most = Math.max(most, r.more); if (r.st !== 'tow') bad.push(ty + ' ' + W + ' m/s fra ' + from + ': ' + Math.round(r.km * 1000) + ' m'); }
  t.eq([bad.length, bad.slice(0, 6)], [0, []], 'ett trykk på «Kjør dit», og slepet festes (' + ALL.length + ' båttyper, 0 til 20 m/s fra fire kanter)');
  t.ok(most <= 12, 'ruta får bare noen få punkter til (' + most + ')');
  // 2. the same on the manoeuvring model, as when the game is looked at
  { const b2 = []; for (const ty of ['trebat', 'snekke', 'sjark', 'kyst15']) for (const from of [90, 180, 270]){ const r = await once(ty, 10, from, {live:true, nm:4}); if (r.st !== 'tow') b2.push(ty + ' fra ' + from + ': ' + Math.round(r.km * 1000) + ' m'); }
    t.eq(b2, [], 'også med båtmodellen som styrer når spillet er åpent'); }
  // 3. a route that is not «Kjør dit» to her is the player's own, and one over a shallow is not made longer
  { const r = await once('sjark', 8, 90, {own:true}); t.eq([r.st, r.more], ['reach', 0], 'en rute spilleren har lagt selv, røres ikke'); }
  { const r = await once('sjark', 8, 90, {ground:(a, q) => a.fish === 0 && q.fish === 0 ? {x:q.x, y:q.y} : null}); t.eq([r.st, r.more], ['reach', 0], 'ligger det grunt vann mellom, blir ruta som før'); }
  // the save: the plan is stored with the vessel (VKEYS), so a tow's route has the very fields of a route to any other mission, also when
  // it has been made longer; the link to her lives in the page alone (TUR.til), by the plan: a way found anew that puts in points of its own (17c-plan.js planInto) keeps it. (Codex on b3ab40ae: a field «slep» on the route's point)
  { const keys = pl => [Object.keys(pl).sort().join(), [...new Set(pl.wps.flatMap(w => Object.keys(w)))].sort().join()], r = await once('sjark', 8, 90), {S} = start('sjark', 8, 90, 8); S.turer.act[0].k = 'lete'; await K.get('turGo')(7); const as = keys(JSON.parse(JSON.stringify(S.plan)));
    t.ok(r.more > 0, 'ruta er forlenget (' + r.more + ' punkter)'); t.eq([keys(r.tap), keys(r.end)], [as, as], 'den lagrede planen har de samme feltene som ruta til et leteoppdrag, ingen nye');
    K.storeVessel(S.fleet[0]); t.ok(!/til|slep/.test(JSON.stringify(S.fleet[0].plan)), 'og flåtens kopi har ingen kobling til oppdraget'); }
  // the page closed on the way: the route read back from the save is as any other (she stops at its end), and one more tap takes her there
  { const r = await once('sjark', 8, 90, {shut:true}); t.eq([r.st, r.more], ['reach', 0], 'åpnet igjen underveis: ruta er som lagret, og går til der hun lå');
    const S = K.get('S'); await K.get('turGo')(7); for (let i = 0; i < 60 && S.turer.act[0].stage === 'reach'; i++){ S.t++; K.turMinute(); K.vesselStep(S.t / 60); } t.eq(S.turer.act[0].stage, 'tow', 'og ett trykk til fester slepet'); }
  // 4. the boat sent to her takes the tow, also when another of the company's took the mission; in the race only the race's boat
  { const r = await once('trebat', 0, 0, {by:'annen'}); t.eq([r.st, r.vid === r.cur], ['tow', true], 'båten som sendes, tar slepet, også når en annen båt tok oppdraget'); }
  { const r = await once('trebat', 0, 0, {by:'annen', lop:true}); t.eq([r.st, r.vid], ['reach', 'annen'], 'i kappløpet er det løpsbåten, som før'); }
  { const {b, m} = start('trebat', 0, 0, 8, 'annen'); b.status = 'fishing'; await K.get('turGo')(7); t.eq(m.vid, 'annen', 'sier «Kjør dit» nei, er oppdraget fortsatt den andre båtens'); }
  // from the quay, with the game's own depart(): the mission is hers when she casts off, and not when depart() says no (the control of
  // 30fd740c: a boat for sale lay where she was and took the mission from the one on her way) nor while the departure waits for the freight
  const quay = async (o = {}) => { const {S, b, m} = start('sjark', 3, 0, 8, 'annen'); b.status = 'port'; b.port = 'finnsnes'; const p = K.portById('finnsnes').p; b.pos = {...p}; m.p = {x:p.x + 9, y:p.y}; S.crew = [Object.assign(K.genCrew(), {bi:null})]; if (o.sale) b.sale = o.sale;
    if (o.lent) S.lic = Object.assign({}, S.lic, {lent:{y:K.yearH(S.t / 60)}}); if (o.load) S.jobs = [{kind:'last', until:S.t + 30}];
    await K.get('turGo')(7); S.t++; K.turMinute(); return {S, b, m, r:[b.status, !!S.plan, m.vid === S.cur ? 'hennes' : m.vid]}; };
  t.eq((await quay()).r, ['unmooring', true, 'hennes'], 'fra kaia: båten som kaster loss, får oppdraget');
  t.eq((await quay({sale:{t:0}})).r, ['port', false, 'annen'], 'ligger båten til salgs, sier depart() nei, og oppdraget er fortsatt den andre båtens');
  t.eq((await quay({sale:{km:'right'}})).r, ['port', false, 'annen'], 'også når hjemmelen er til salgs');
  t.eq((await quay({lent:true})).r, ['port', false, 'annen'], 'og når kvoten er i kvotesamarbeid');
  { const q = await quay({load:true}); t.eq([q.r, q.S.plan.depAt > q.S.t], [['port', true, 'annen'], true], 'venter avgangen på lasta, er oppdraget den andres så lenge');
    q.S.jobs = []; K.depart(); q.S.t++; K.turMinute(); t.eq([q.b.status, q.m.vid === q.S.cur], ['unmooring', true], 'og hennes når hun kaster loss'); }
}
