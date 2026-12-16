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
  const one = (lk, n, due, hauler) => { const {S, o} = setup(15), home = K.portById(HOME0).p, H = S.t / 60, near = {x:home.x + 1, y:home.y};
    S.equip = Object.assign({}, S.equip, {linehaler:hauler ? 1 : 0});
    S.sets = [{id:'s3', vid:S.cur, fid:'f3', kind:'line', lk, n, hooks:n * K.LINE_KINDS[lk].hooks, a:{...near}, b:{x:near.x, y:near.y + 1}, tSet:S.t - 600}];
    S.plan.wps = [{x:near.x, y:near.y, port:null, fish:0, act:{op:'cycle', kind:'line', n, fid:'f3', final:true, only:'haul', due:H + due}}, {x:home.x, y:home.y, port:HOME0, fish:0}];
    S.plan.unsafe = [false, false]; plan2Cut(o, 'energy'); return hauls(S); };
  { const h = one('bank', 4, 2, true);
    t.ok(h.includes('f3'), 'fire stamper bankline med linehaler nær hjem, forfaller om to timer: trekkingen tar under en time og går opp i energien, så den trekkes (' + JSON.stringify(h) + ')'); }
  { const h = one('hyse', 3, 1.5, false);
    t.ok(!h.includes('f3'), 'tre stamper hyseline for hånd nær hjem, forfaller om halvannen time: nesten en time per stamp i ditt tempo går ikke opp i energien (' + JSON.stringify(h) + ')'); }
}
