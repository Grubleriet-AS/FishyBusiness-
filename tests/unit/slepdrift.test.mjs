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
    await K.get('turGo')(7); const pl = S.plan, n0 = pl.wps.length; if (o.halt) pl.halt = true; if (o.end) delete pl.wps[pl.wps.length - 1].slep; if (o.live) K.DYN.on = true;
    let still = 0; const d = o.live ? K.dynState(b) : null;
    for (let i = 0; i < 900 && m.stage === 'reach' && still < 3; i++){ S.t++; K.turMinute();
      if (o.live && b.status === 'sailing'){ for (let T = 0; T < 60 && b.status === 'sailing'; T += 0.2) K.dynAuto(d, 0.2); } else if (!o.live) K.vesselStep(S.t / 60);
      if (b.status === 'idle') still++; }
    return {st:m.stage, km:K.dist(b.pos, m.p), more:pl.wps.length - n0, vid:m.vid, cur:S.cur};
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
  { const r = await once('sjark', 8, 90, {end:true}); t.eq([r.st, r.more], ['reach', 0], 'en rute spilleren har lagt selv, røres ikke'); }
  { const r = await once('sjark', 8, 90, {ground:(a, q) => q.slep != null && a.slep != null ? {x:q.x, y:q.y} : null}); t.eq([r.st, r.more], ['reach', 0], 'ligger det grunt vann mellom, blir ruta som før'); }
  // 4. the boat sent to her takes the tow, also when another of the company's took the mission; in the race only the race's boat
  { const r = await once('trebat', 0, 0, {by:'annen'}); t.eq([r.st, r.vid === r.cur], ['tow', true], 'båten som sendes, tar slepet, også når en annen båt tok oppdraget'); }
  { const r = await once('trebat', 0, 0, {by:'annen', lop:true}); t.eq([r.st, r.vid], ['reach', 'annen'], 'i kappløpet er det løpsbåten, som før'); }
  { const {b, m} = start('trebat', 0, 0, 8, 'annen'); b.status = 'fishing'; await K.get('turGo')(7); t.eq(m.vid, 'annen', 'sier «Kjør dit» nei, er oppdraget fortsatt den andre båtens'); }
}
