// Driftsplan 3: the boat's own gear in the sea when the plan is made (tilbakemelding #1241: a sjark fishing with line in tubs; the line set
// by hand before the plan stood in the sea for good, since it was on none of the plan's fields, and with every tub in the sea the plan lay
// in port saying «lina er ikke egnet»). The plan takes it on as a field's (core/06k-plan3.js plan3Adopt, from plan3Derive), so the day
// hauls it when its soak is up and the string's start is the field's spot. Without a map: open water everywhere.
export default function (t){
  const K = t.K, {newState, PORTS, plan3New, plan3Spots, plan3Derive, planDay, plan2State, plan2NextDep, kmTrue} = K;
  K.set('S', newState()); const S = K.get('S'), b = S.boat; S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.gear = true;
  K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1);
  S.equip.linehaler = true; S.pgear.kits.n = 6;
  const M = PORTS.find(p => p.mottak), C = {x:M.p.x + 3, y:M.p.y};
  S.me = S.cur; b.status = 'idle'; b.port = null; b.pos = {x:C.x, y:C.y};
  // the line set by hand: n tubs of haddock line in the sea at the ring's middle, set six hours ago, on no field (no fid)
  const hand = n => { const L = S.pgear.lines.hyse; L.n = 4 - n; L.baited = 4 - n; L.bt = {makrell:4 - n};
    const s = {id:'s-hand', vid:S.cur, kind:'line', lk:'hyse', n, hooks:n * 600, a:{x:C.x - 0.4, y:C.y}, b:{x:C.x + 0.4, y:C.y}, tSet:S.t - 360, acc:{}, dead:0, lost:null};
    S.sets = [s]; return s; };
  const day = o => { const st = plan2State(o); return planDay(o, plan2NextDep(o, S.t / 60), st); };

  // every tub in the sea: the plan takes the string on as field 1's and hauls it, instead of lying in port for unbaited line
  { const s = hand(4), o = plan3New(C, 'line', {lk:'hyse', bait:'makrell'});
    t.eq(plan3Derive(o, plan3Spots(o)), null, 'alle fire stampene i sjøen: planen lages');
    const F = o.places.filter(q => q.k === 'felt'), q = F.find(x => x.id === s.fid);
    t.ok(!!q, 'lina som er satt for hånd, er tatt inn på et felt i planen', [s.fid, F.map(x => x.id)]);
    t.ok(q && q.st && kmTrue(q.st, s.a) < 1e-6, 'feltets plass er der lina begynner, så båten trekker den der den står', q && q.st);
    const D = day(o), ks = D.steps.map(x => x.k + (x.pid ? ':' + (x.pid === (q || {}).id ? 'f' : 'x') : ''));
    t.ok(ks.includes('trekk:f'), 'dagen trekker lina som sto i sjøen', ks);
    t.ok(!D.skipped.some(x => /ikke egnet/.test(x.no)), 'dagen sier ikke at lina ikke er egnet', D.skipped.map(x => x.no)); }

  // two tubs in the sea, two aboard: the string in the sea is hauled, and the plan never leaves it standing
  { const s = hand(2), o = plan3New(C, 'line', {lk:'hyse', bait:'makrell'});
    t.eq(plan3Derive(o, plan3Spots(o)), null, 'to stamper i sjøen og to om bord: planen lages');
    t.ok(o.places.some(q => q.k === 'felt' && q.id === s.fid), 'lina i sjøen er på et felt i planen', s.fid);
    t.ok(day(o).steps.some(x => x.k === 'trekk' && x.pid === s.fid), 'dagen trekker den'); }

  // bank line in the sea and a plan for haddock line: not taken on (the field's line is the plan's kind), as before
  { const s = hand(4); s.lk = 'bank'; Object.assign(S.pgear.lines.hyse, {n:4, baited:4, bt:{makrell:4}});
    const o = plan3New(C, 'line', {lk:'hyse', bait:'makrell'}); t.eq(plan3Derive(o, plan3Spots(o)), null, 'bankline i sjøen og hyseline om bord: planen lages');
    t.ok(o.places.some(q => q.k === 'felt') && !o.places.some(q => q.id === s.fid), 'bankline i sjøen på en plan med hyseline: står som før', s.fid); }
}
