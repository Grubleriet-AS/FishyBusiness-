// The plan's day cut short by your energy (plan2Cut, core/06h-plan2-engine.js; tilbakemelding #1245, 16.12.2026): alone aboard at 15 %
// you have some 3.6 hours before you fall asleep where you are, and asleep alone she drifts with nobody hauling. Before, the cut kept every
// haul due within three hours (DRP2.cutH): a line of ten tubs due in two hours meant a two hours' wait and some four hours of hauling at
// your slower pace, and the skipper fell asleep by the gear on a plan played while the game was closed.
export default function (t){
  const K = t.K, {newState, plan2Cut, portById, HOME0, DRP2} = K;
  const setup = (energy, crew) => {
    K.set('S', newState()); const S = K.get('S'), b = S.boat, home = portById(HOME0).p, H = S.t / 60;
    b.status = 'sailing'; b.port = null; b.pos = {x:home.x + 6, y:home.y}; b.gop = null; S.energy = energy; S.crew = crew || []; S.sleep = null; S.skip = null;
    const far = {x:home.x + 8, y:home.y}, near = {x:home.x + 1, y:home.y};
    S.plan = {wps:[
      {x:far.x, y:far.y, port:null, fish:0, act:{op:'cycle', kind:'line', n:10, fid:'f1', final:true, only:'haul', due:H + 2}},
      {x:near.x, y:near.y, port:null, fish:0, act:{op:'cycle', kind:'line', n:2, fid:'f2', final:true, only:'haul', due:H + 2}},
      {x:home.x, y:home.y, port:HOME0, fish:0}], idx:0, speed:7, full:true, returning:false, ops:true, opsK:'fish', unsafe:[false, false, false], p2:{}};
    return {S, o:{home:HOME0, M:HOME0, places:[], legs:{}}};
  };
  const hauls = S => S.plan.wps.filter(w => w.act && w.act.only === 'haul').map(w => w.act.fid);
  { const {S, o} = setup(15); plan2Cut(o, 'energy'); const h = hauls(S);
    t.ok(!h.includes('f1'), 'alene om bord med 15 %: ti stamper som forfaller om to timer, trekkes ikke (to timers venting og trekkingen går ikke opp i energien) (' + JSON.stringify(h) + ')');
    t.ok(h.includes('f2'), 'to stamper nær hjem som går opp i energien, trekkes fortsatt (' + JSON.stringify(h) + ')');
    t.ok(S.plan.wps[S.plan.wps.length - 1].port === HOME0, 'turen ender hjemme'); }
  { const {S, o} = setup(15, [{name:'Ola Nordmann', attr:{sjo:3}}]); plan2Cut(o, 'energy'); const h = hauls(S);
    t.ok(h.includes('f1') && h.includes('f2'), 'med mannskap om bord (de tar roret og trekker om du sovner): som før, alt som forfaller innen tre timer (' + JSON.stringify(h) + ')'); }
  { const {S, o} = setup(15); S.energy = 60; plan2Cut(o, 'tired'); const h = hauls(S);
    t.ok(h.includes('f1') && h.includes('f2') && DRP2.cutH === 3, 'mannskapet er slitne (ikke energien din): som før (' + JSON.stringify(h) + ')'); }
  // the haul at the gear's own pace (gopUnitMin, core/10-gear.js), not the plan's constant (Codex on PR #778): the hooks a tub and the hauler
  K.set('hsAt', () => 0.4); K.set('hsWork', () => 0.4);   // (calm sea; the wave field needs the map's tiles, not loaded in Node)
  const v = () => Math.max(1, K.get('BOAT').vcruise || 7);
  const one = (spec, due, equip, crew) => { const {S, o} = setup(15, crew), home = K.portById(HOME0).p, H = S.t / 60, at = {x:home.x + 1, y:home.y};
    S.equip = Object.assign({}, S.equip, {linehaler:0, garnhaler:0, teinehaler:0}, equip || {});
    S.sets = [Object.assign({id:'s3', vid:S.cur, fid:'f3', a:{...at}, b:{x:at.x, y:at.y + 1}, tSet:S.t - 600}, spec)];
    S.plan.wps = [{x:at.x, y:at.y, port:null, fish:0, act:{op:'cycle', kind:spec.kind, n:spec.n, fid:'f3', final:true, only:'haul', due:H + due}}, {x:home.x, y:home.y, port:HOME0, fish:0}];
    S.plan.unsafe = [false, false];
    // what the haul takes, reckoned here on its own: the way out, the wait, the gear's own minutes a unit with the haul in hand (gopUnitMin),
    // and the way home; the energy you have lasts S.energy / 4.2 % an hour before you fall asleep where you are (15-energy.js ENERGY.sea)
    const b = S.boat, g = {op:'haul', kind:spec.kind, n:spec.n, hooksPer:spec.kind === 'line' ? spec.hooks / spec.n : 0, auto:false, sno:false, lep:false}, s0 = b.status;
    b.status = 'fishing'; b.gop = g; const m = K.gopUnitMin(g, H, 0.4); b.status = s0; b.gop = null;
    const need = Math.max(K.kmTrue(b.pos, at) / (v() * K.NM), due) + spec.n * m / 60 + K.plan2LegH(o, at, null, home, HOME0, v()), left = S.energy / (K.ENERGY.sea * 60);
    plan2Cut(o, 'energy'); return {h:hauls(S), m, need, left}; };
  const line = (lk, n) => ({kind:'line', lk, n, hooks:n * K.LINE_KINDS[lk].hooks});
  { const r = one(line('bank', 4), 2, {linehaler:1});
    t.ok(r.h.includes('f3'), 'fire stamper bankline med linehaler nær hjem, forfaller om to timer: trekkingen tar under en time og går opp i energien, så den trekkes (' + JSON.stringify(r.h) + ')'); }
  { const r = one(line('hyse', 3), 1.5);
    t.ok(!r.h.includes('f3'), 'tre stamper hyseline for hånd nær hjem, forfaller om halvannen time: nesten en time per stamp i ditt tempo går ikke opp i energien (' + JSON.stringify(r.h) + ')'); }
  // an energy rule, not a gear rule (the independent check on b1a039ab0): line, nets and pots, by hand and with the hauler, few and many,
  // soon and later. A haul is kept exactly when the way out, the wait, the haul and the way home are done before the energy runs out, so
  // what is kept never leaves you asleep by the gear; what would, stands
  { const G = [['line hyse', n => line('hyse', n), {}], ['line bank haler', n => line('bank', n), {linehaler:1}], ['garn', n => ({kind:'garn', n}), {}],
      ['garn haler', n => ({kind:'garn', n}), {garnhaler:1}], ['teiner', n => ({kind:'teine', pot:'big', n}), {}], ['teiner haler', n => ({kind:'teine', pot:'big', n}), {teinehaler:1}]];
    const bad = [], seen = {}; let n0 = 0;
    for (const [nm, mk, eq] of G) for (const n of [2, 6, 15, 40]) for (const due of [0.5, 2]){ const r = one(mk(n), due, eq), kept = r.h.includes('f3'); n0++;
      if (!isFinite(r.m) || kept !== (r.need <= r.left)) bad.push([nm, n, due, kept, Math.round(r.need * 100) / 100, Math.round(r.left * 100) / 100]);
      const k = nm.split(' ')[0]; seen[k] = seen[k] || [0, 0]; seen[k][kept ? 0 : 1]++; }
    t.ok(!bad.length, n0 + ' trekkinger med line, garn og teiner, for hånd og med haler: beholdt nøyaktig når vei ut, venting, trekking og vei hjem er ferdig før energien er brukt opp (avvik: ' + JSON.stringify(bad) + ')');
    t.ok(['line', 'garn', 'teiner'].every(k => seen[k] && seen[k][0] > 0 && seen[k][1] > 0), 'regelen virker på alt redskapet: for hver type både beholdt og stående (' + JSON.stringify(seen) + ')'); }
  // the watch below in the bunk is aboard: you falling asleep wakes one of them to the helm and the gear (fallAsleep → bunkWake), so you are
  // not alone and the hauls are kept as before (the independent check on b1a039ab0: crewAboard() without the bunks counted her alone)
  { const {S, o} = setup(15, [{name:'Ola Nordmann', attr:{sjo:3}, bunk:'auto'}]); plan2Cut(o, 'energy'); const h = hauls(S);
    t.ok(h.includes('f1') && h.includes('f2'), 'mannskap i køya er om bord: ikke alene, alt som forfaller innen tre timer trekkes som før (' + JSON.stringify(h) + ')'); }
}
