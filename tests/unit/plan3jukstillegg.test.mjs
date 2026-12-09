// Driftsplan 3: the jig besides the gear (core/06k-plan3.js plan3JigAddOk, plan3JigOn, plan3JigPlaces; core/06g-plan2.js planDay; 09.12.2026,
// a player on Discord: «Kan man fiske med line eller garn + juksa på driftsplan og er afk?», Jonas: «Ja, tenker det burde være et
// alternativ», «Kjør på»). Without a map: the sea, the depth and the rules are stubbed (open water everywhere).
export default function (t){
  const K = t.K, {newState, DRP3, PORTS, plan3New, plan3Spots, plan3Derive, plan3JigAddOk, plan3JigPlaces, planDay, plan2State, kmTrue} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.gear = true;
  let deep = 80;
  K.set('isLand', () => false); K.set('depthF', () => deep); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1);   // (the jig's rate reads the map, which a unit test has not)
  S.equip.linehaler = true; S.pgear.lines.hyse.n = 8; S.pgear.lines.hyse.baited = 8; S.pgear.lines.hyse.bt = {makrell:8};
  const M = PORTS.find(p => p.mottak), C = {x:M.p.x + 3, y:M.p.y};
  b.status = 'port'; b.port = M.id; b.pos = {x:M.p.x, y:M.p.y}; S.me = S.cur;
  const mk = jigAdd => { const o = plan3New(C, 'line', {lk:'hyse', bait:'makrell', jigAdd}); return o; };

  // who may: a line plan on a coastal boat with a jig aboard; not the jig plan itself, not without a jig, not an ocean vessel
  { t.ok(plan3JigAddOk(mk(true)), 'lineplan på havsjarken med juksa om bord: valget finnes');
    t.ok(!plan3JigAddOk(plan3New(C, 'juksa', {tackle:'mark'})), 'juksplanen har ikke valget (den jukser alltid)');
    const g0 = b.gear, j0 = S.equip.jukse; b.gear = false; S.equip.jukse = 0;
    t.ok(!plan3JigAddOk(mk(true)), 'uten juksa om bord: ikke valget'); b.gear = g0; S.equip.jukse = j0;
    b.type = 'autoliner'; K.applyVessel(); t.ok(!plan3JigAddOk(mk(true)), 'havbåten jukser ikke: ikke valget'); b.type = 'sjark'; K.applyVessel(); b.gear = true; }

  // off: the plan is as before, the fields only
  { const o = mk(false); t.eq(plan3Derive(o, plan3Spots(o)), null, 'uten juksa: planen lages');
    t.ok(!o.jig && o.places.length > 0 && o.places.every(q => q.k === 'felt'), 'uten juksa: bare felt, og planen jukser ikke', o.places.map(q => q.k)); }

  // on: the fields first, then the jig places, apart from each other and from the fields
  const o = mk(true);
  { t.eq(plan3Derive(o, plan3Spots(o)), null, 'med juksa: planen lages');
    const F = o.places.filter(q => q.k === 'felt'), J = o.places.filter(q => q.k === 'juks'), gap = Math.max(DRP3.spaceKm, o.ring.r / 3);
    t.ok(o.jig && J.length === DRP3.jigPlaces && o.places.indexOf(J[0]) > o.places.indexOf(F[F.length - 1]), 'med juksa: ' + J.length + ' juksplasser etter feltene', o.places.map(q => q.k));
    t.ok(J.every(j => F.every(f => kmTrue(f, j) >= gap - 1e-9)) && kmTrue(J[0], J[1]) >= gap - 1e-9, 'juksplassene ligger unna feltene og hverandre (minst ' + gap.toFixed(2) + ' km)');
    t.ok(J.every(j => kmTrue(j, o.ring) <= o.ring.r + 1e-6), 'juksplassene ligger i ringen'); }

  // no water for the jig in the ring (deeper than its band): no jig places, the plan is still made and jigs by the gear
  { deep = 300; const o2 = mk(true); t.eq(plan3Derive(o2, plan3Spots(o2)), null, 'for dypt for juksa i ringen: planen lages likevel');
    t.ok(o2.jig && !o2.places.some(q => q.k === 'juks') && plan3JigPlaces(o2, o2.places).length === 0, 'ingen juksplass i ringen: dagen jukser ved redskapet', o2.places.map(q => q.k)); deep = 80; }

  // the day: one field set an hour ago with a soak of six hours, the other set now; she jigs between, and is at the first field when it is due
  const had = 'fmt' in globalThis; if (!had) globalThis.fmt = (x, d2) => (+x).toFixed(d2).replace('.', ',');   // (fmt is the UI's, ui/02-format-state.js)
  const day = oo => { const F = oo.places.filter(q => q.k === 'felt'); for (const q of oo.places){ q.at = null; q.move = false; q.sokT = S.t; if (q.k === 'felt') q.soak = 6; }
    oo.home = M.id; oo.M = M.id; oo.legs = {}; S.ops = oo; const H = S.t / 60;
    S.sets = [{vid:S.cur, kind:'line', n:F[0].n, fid:F[0].id, id:'s1', a:{x:F[0].x, y:F[0].y}, b:{x:F[0].x + 0.5, y:F[0].y}, tSet:S.t - 60}];
    const d = planDay(oo, H, plan2State(oo)); S.sets = []; return {d, H, f1:F[0].id}; };
  { const {d, H, f1} = day(o), ks = d.steps.map(x => x.k), tr = d.steps.find(x => x.k === 'trekk' && x.pid === f1), i1 = d.steps.indexOf(tr);
    // (the jig before the first haul: between the set and it; after the hauls the rest of the day jigs too, as in Driftsplan 2)
    const J = d.steps.filter((x, i) => x.k === 'juks' && i < i1), due = H - 1 + 6, lastJ = J[J.length - 1];
    t.ok(J.length >= 1 && ks.indexOf('sett') < ks.indexOf('juks') && J.every(x => x.pid), 'dagen setter, jukser på juksplassene og trekker (' + ks.join(' ') + ')');
    t.ok(tr && Math.abs(tr.t - due) < 1 / 60, 'det første feltet trekkes når ståtida er ute, ikke senere (' + (tr ? ((tr.t - due) * 60).toFixed(1) : '–') + ' min etter)');
    t.ok(lastJ && lastJ.until <= due - 1 / 60 && !(tr && tr.wait > 0.25), 'juksingen slutter tidsnok til å seile tilbake, og båten venter ikke lenge ved feltet (' + (lastJ ? ((due - lastJ.until) * 60).toFixed(0) + ' min før' : '–') + ', venter ' + (tr ? Math.round((tr.wait || 0) * 60) : '–') + ' min)'); }
  { const o0 = mk(false); plan3Derive(o0, plan3Spots(o0)); const {d, H, f1} = day(o0), tr = d.steps.find(x => x.k === 'trekk' && x.pid === f1);
    t.ok(!d.steps.some(x => x.k === 'juks') && tr && Math.abs(tr.t - (H + 5)) < 1 / 60, 'uten juksa: ingen juksing, og feltet trekkes på samme tid', d.steps.map(x => x.k).join(' ')); }
  // ---- the independent check 09.12.2026
  const {plan2RulesWhy, plan3SokPrep, p2Jig} = K;
  // a jig place closed by the rules: the plan is not stopped for it, and the day passes it by
  { const J0 = o.places.find(q => q.k === 'juks'); K.set('ruBlockMsg', a => a.gear === 'juksa' && Math.abs(a.p.x - J0.x) < 1e-9 && Math.abs(a.p.y - J0.y) < 1e-9 ? 'stengt felt' : null);
    const why = plan2RulesWhy(o, S.t / 60), {d} = day(o); K.set('ruBlockMsg', () => null);
    t.ok(why === null && !d.steps.some(x => x.k === 'juks' && x.pid === J0.id) && d.skipped.some(x => x.id === J0.id), 'en juksplass stengt for juksa: planen stopper ikke, og dagen jukser ikke der', [why && why.no, d.steps.map(x => x.k + (x.pid === J0.id ? '*' : '')).join(' ')]); }
  // the search is the gear's: the jig places are no candidates and reach nothing
  { const K2 = plan3SokPrep(o, plan3Spots(o)), J = o.places.filter(q => q.k === 'juks');
    // (the jig places' own points are not added to the candidates; the grid's spots there may be, as for any water in the ring)
    t.ok(K2 && J.every(j => !K2.reach[j.id]) && Object.keys(K2.reach).length === o.places.filter(q => q.k === 'felt').length, 'søket er redskapets: juksplassene er ikke med i søket', K2 && Object.keys(K2.reach)); }
  // the jig lost after the plan was made: the day does not jig, and the gear is hauled when due
  { const g0 = b.gear, j0 = S.equip.jukse; b.gear = false; S.equip.jukse = 0; const jg = p2Jig(o), {d, H, f1} = day(o), tr = d.steps.find(x => x.k === 'trekk' && x.pid === f1); b.gear = g0; S.equip.jukse = j0;
    t.ok(!jg, 'juksa borte etter at planen ble laget: planen jukser ikke', jg);
    t.ok(!d.steps.some(x => x.k === 'juks') && tr && Math.abs(tr.t - (H + 5)) < 1 / 60, 'og dagen trekker når ståtida er ute', d.steps.map(x => x.k).join(' ')); }
  // the jig places' rates 9 to 1: the haul is still on time (the floor of half the least jig ran past it)
  { K.set('planJigRate', j => j.id === o.places.find(q => q.k === 'juks').id ? 9 : 1); const {d, H, f1} = day(o), tr = d.steps.find(x => x.k === 'trekk' && x.pid === f1); K.set('planJigRate', () => 1);
    t.ok(tr && Math.abs(tr.t - (H + 5)) < 1 / 60, 'juksplassene fanger 9 mot 1: feltet trekkes likevel når ståtida er ute (' + (tr ? ((tr.t - H - 5) * 60).toFixed(1) : '–') + ' min etter)'); }
  // no jig place in the ring: she jigs by the gear, and is at the field hauled first when it is due
  { deep = 300; const o3 = mk(true); plan3Derive(o3, plan3Spots(o3)); deep = 80; const {d, H, f1} = day(o3), tr = d.steps.find(x => x.k === 'trekk' && x.pid === f1);
    t.ok(d.steps.some(x => x.k === 'juks' && !x.pid) && tr && Math.abs(tr.t - (H + 5)) < 1 / 60, 'ingen juksplass: jukser ved redskapet, og feltet trekkes når ståtida er ute (' + (tr ? ((tr.t - H - 5) * 60).toFixed(1) : '–') + ' min etter)', d.steps.map(x => x.k).join(' ')); }
  // round the clock: a haul due after the day's end ends the jig in time; before, the day jigged to 24 hours on
  { const r0 = o.rhythm; o.rhythm = 'watch'; const F = o.places.filter(q => q.k === 'felt'); for (const q of o.places){ q.sokT = S.t; if (q.k === 'felt') q.soak = 18; } o.home = M.id; o.M = M.id; o.legs = {}; S.ops = o; const H = S.t / 60;
    S.sets = F.map((q, i) => ({vid:S.cur, kind:'line', n:q.n, fid:q.id, id:'w' + i, a:{x:q.x, y:q.y}, b:{x:q.x + 0.5, y:q.y}, tSet:S.t - 60})); const d = planDay(o, H, plan2State(o)); S.sets = []; o.rhythm = r0;
    const J = d.steps.filter(x => x.k === 'juks'), due = H - 1 + 18, last = J.length ? Math.max(...J.map(x => x.until)) : null;
    t.ok(J.length && last <= due + 1 / 60, 'døgndrift med trekkingen om 17 timer: juksingen slutter ved ståtida, ikke etter 24 timer (' + (last != null ? (last - H).toFixed(1) : '–') + ' t)', J.map(x => +(x.until - H).toFixed(1))); }
  // (older than the jig besides the gear, found by the same check) a plan with gear and no jigging waits by the gear also on a boat with no jig
  { const {fish} = K, g0 = b.gear, j0 = S.equip.jukse, d0 = b.deckStop; b.gear = false; S.equip.jukse = 0; b.status = 'fishing'; b.gop = null; b.deckStop = false; b.fishUntil = S.t + 120; S.hold = [];
    S.plan = {ops:true, noJig:true, wps:[], idx:0}; let why = null; const end0 = K.get('endFishing'); K.set('endFishing', w => { why = w; });
    try { fish(S.t / 60, 4, 0.5); } catch (e){ why = 'kastet: ' + e; } K.set('endFishing', end0);
    t.ok(why === null && b.status === 'fishing', 'en plan som venter ved redskapet, på en båt uten juksa: venter, avslutter ikke («ingen juksa»)', why);
    b.gear = g0; S.equip.jukse = j0; b.deckStop = d0; b.status = 'port'; b.fishUntil = null; S.plan = null; }
  // out on the trip (plan2Sea): jigging at the last jig place, with the route's points between it and the field to haul, the jig ends in time
  // to be there when the soak is up (before, the rule saw only the next point, a route point, and the jig ran its hours from when she came)
  { const {plan2Sea} = K, A = {x:C.x, y:C.y}, R = {x:C.x + 0.6, y:C.y}, F = {x:C.x + 1.2, y:C.y + 0.4}, H = S.t / 60, due = H + 2;
    o.on = true; S.ops = o; S.me = 'nobody'; b.status = 'fishing'; b.gop = null; b.deckStop = false; b.pos = {x:A.x, y:A.y}; b.fishUntil = S.t + 234;
    S.plan = {ops:true, opsK:'fish', p2:{from:0, to:3}, idx:2, wps:[{x:A.x - 1, y:A.y, port:null, fish:0}, {x:A.x, y:A.y, port:null, fish:3.9, jc:2, jn:2}, {x:R.x, y:R.y, port:null, fish:0, leia:true}, {x:F.x, y:F.y, port:null, fish:0, act:{op:'cycle', kind:'line', n:4, fid:'f1', final:true, only:'haul', due}}]};
    try { plan2Sea(o, H); } catch (e){ t.ok(false, 'plan2Sea kastet: ' + e); }
    const km = kmTrue(A, R) + kmTrue(R, F), want = Math.round(due * 60 - km / (Math.max(1, K.BOAT.vcruise || 7) * K.NM) * 60 + 6);
    t.ok(Math.abs(b.fishUntil - want) <= 2, 'ute på turen: juksingen ved siste juksplass slutter så hun er ved lina når ståtida er ute, også med rutepunkter imellom (' + Math.round(b.fishUntil - S.t) + ' min, ventet ' + Math.round(want - S.t) + ')');
    S.plan = null; b.status = 'port'; b.fishUntil = null; o.on = false; S.me = S.cur; }
  if (!had) delete globalThis.fmt;
}
