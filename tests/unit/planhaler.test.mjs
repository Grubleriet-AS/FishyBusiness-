// The plan's no for a missing hauler (OV5, steg 244, 14.12.2026): the reason's button goes to the tackle shop, where the haulers are sold
// (docs/handelssteder.md: «garnhaler, linehaler» under Utstyrsbutikken; the plan's own words say «Butikk › Elektronikk og haler»).
// Before, it went to the yard (go 'verft' in core/06g-plan2.js plan2Check). Seen red against that: go was 'verft'.
export default function (t){
  const K = t.K, {newState, plan3New, plan2Check, hasHauler} = K;
  K.set('S', newState()); const S = K.get('S'); K.ensureFleet();
  if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js; the plan's warnings use it)
  const o = plan3New({x:500, y:300}, 'line', {}); S.ops = o;
  t.ok(!hasHauler('line'), 'båten i et nytt spill har ingen linehaler');
  const C = plan2Check(o), i = C.errors.findIndex(e => /haleren/.test(String(e)));
  t.ok(i >= 0, 'planen sier at haleren mangler', C.errors);
  t.eq(C.go[i], 'butikk', 'knappen går til utstyrsbutikken, der halerne selges');
  void S;
}
