// A trip of the plan begun with the new Autonav, the share taken back under way, and the day then cut short (steg 146, «Ferdig når» 4; Codex on #1245, 02.01.2027): the stops that
// are struck out of the plan (core/06h-plan2-engine.js plan2MeIn, plan2Cut) took the points its ways ended at with them. She lost every way she had, and the berths kept free for
// her (07-harbours.js berthKeep) were asked of a point that was gone, which stopped the harbours' boats from being laid. And the wait for a haul that is due soon, which the cut puts on
// the point before the gear, was never kept where that point is a bane's own (17b-bane.js banePass goes by them): she hauled at once
export default function (t){
  const K = t.fresh(), PLAN = K.get('PLAN'); K.set('S', K.newState()); const S = K.get('S'); K.ensureFleet(); const b = S.boat, was = PLAN.on, home = K.portById('husoy');
  S.lang = 'no'; S.me = S.cur; S.tut = 0; b.type = 'sjark'; K.applyVessel(); S.crew = [];
  K.set('isLand', () => false); K.set('drFetch', () => {}); K.set('drLeg', () => ({w:[], d:1})); K.set('depart', () => true);
  const X = home.p.x * 1000 + 9000, Z = home.p.y * 1000 - 6000, P = [[X, Z], [X - 1500, Z - 1200], [X - 3500, Z + 800], [home.p.x * 1000, home.p.y * 1000]], km = q => ({x:q[0] / 1000, y:q[1] / 1000});
  const act = (only, due) => ({op:'cycle', kind:'line', n:2, fid:only, final:true, only, due});
  const lay = (A, B) => { const H = S.t / 60, pl = {ops:true, opsK:'fish', returning:false, speed:8, unsafe:[], p2:{from:0, to:1, start:{x:home.p.x, y:home.p.y, port:'husoy'}}, idx:0, wps:[Object.assign(km(P[1]), {port:null, fish:0, act:A(H)}), Object.assign(km(P[2]), {port:null, fish:0, act:B(H)}), Object.assign(km(P[3]), {port:'husoy', fish:0})]};
    for (let i = 2; i >= 0; i--){ const m = [(P[i][0] + P[i + 1][0]) / 2, P[i][1] - 300 * (i + 1)], B2 = K.baneBuild([P[i], m, P[i + 1]].map(q => [...q, 60]), Object.assign({}, K.baneBoat('sjark', 8), {end:true})); K.planInto(pl, {pts:K.banePts(B2), bane:B2}, i, i + 1); }
    S.plan = pl; b.pos = km(P[0]); b.status = 'sailing'; b.port = null; b.gop = null; b.anch = null; b.hove = null; b.fishUntil = null; S.sleep = null; S.rest = null; o.held = null; o.hold = 0; o.run = {day:{steps:[{k:'trekk'}, {k:'hjem'}]}, i:0, trip:null, wait:null}; return pl; };
  S.ops = K.plan2New({v:K.get('DRV3'), home:'husoy', rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:P[1][0] / 1000, y:P[1][1] / 1000}], dep:5, wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'trip'}}); const o = K.plan2Ops(); o.on = true;
  // the ways that still hold at each point from her to the end, and what she is sent to
  const held = pl => { const i0 = pl.idx, got = new Set(); let out = 0; for (pl.idx = i0; pl.idx < pl.wps.length; pl.idx++){ const g = K.baneLeg(pl); if (g) got.add(g); else out++; } pl.idx = i0; return [got.size, out]; }, stops = pl => pl.wps.slice(pl.idx).filter(w => w.act || w.fish > 0 || w.port).map(w => w.act ? w.act.only : w.port || 'vent ' + w.fish);
  const keep = () => { try { return K.berthKeep() > 0; } catch (e){ return String(e.message); } };
  try {
    // worn out alone, on the way to the first string: both are struck out
    { PLAN.on = false; const pl = lay(H => act('haul', H + 2), () => act('set')); S.energy = 8; t.eq([held(pl), keep()], [[3, 0], true], 'andelen satt ned på vei til lina: hun har veiene sine'); K.plan2Step(S.t / 60);
      t.eq([stops(pl), held(pl), keep()], [['husoy'], [3, 0], true], 'for sliten til å fortsette: arbeidet er strøket, og hun følger veiene hun har helt til kai'); t.eq(S.plan, pl, 'på den samme turen'); }
    // with the new one still on she is sent straight home: the struck stops leave no points, and the way is searched from where she is
    { PLAN.on = true; const pl = lay(H => act('haul', H + 2), () => act('set')); S.energy = 8; K.plan2Step(S.t / 60); t.eq([stops(pl), K.baneLeg(pl), K.styrWants(pl, b)], [['husoy'], null, true], 'med den nye på: en ny vei søkes der hun er'); }
    // the crew tired: the haul due in two hours is done, the setting is not
    for (const on of [false, true]){ PLAN.on = on; const f = on ? ' (med den nye på)' : ' (andelen satt ned)', pl = lay(H => act('haul', H + 2), () => act('set')); S.energy = 80; K.plan2Cut(o, 'tired');
      t.eq(stops(pl), ['vent 2', 'haul', 'husoy'], 'hun venter ved lina til den skal trekkes' + f); const i = pl.wps.findIndex(w => w.fish > 0), w = pl.wps[i]; t.ok(w && !w.bane && Math.hypot(w.x * 1000 - P[1][0], w.y * 1000 - P[1][1]) < 1 && pl.noJig, 'på et punkt der hun stopper' + f, w);
      if (!on) t.eq([held(pl)[0], keep()], [3, true], 'og har veiene sine etterpå' + f); else { K.styrBare(pl); t.eq(stops(pl), ['vent 2', 'haul', 'husoy'], 'også når veien søkes på nytt' + f); } }
    // nothing of the new one's: as before
    { PLAN.on = false; const pl = lay(H => act('haul', H + 2), () => act('set')); delete pl.b2; for (const w of pl.wps) delete w.bane; K.plan2Cut(o, 'tired'); const i = pl.wps.findIndex(w => w.act); t.eq([stops(pl), pl.wps[i - 1].fish], [['vent 2', 'haul', 'husoy'], 2], 'dagens Autonav: ventingen står på punktet før lina, som før'); }
  } finally { PLAN.on = was; }
}
