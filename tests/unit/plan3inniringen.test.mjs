// The strings of a Driftsplan 3 plan lie inside the ring the player chose when they are short enough to (discord:123, 01.01.2027): two strings
// of 15 pots are 375 m each and the pots' ring is 2.8 km across, but only the middle was kept in the ring, so at a spot on its edge half the
// string stood outside, for both fields on the same trip (plan3Search, core/06k-plan3.js). A line nearly as long as the ring is wide still
// lies with its middle where the fish stood and its ends out, as decided 16.11.2026 (docs/systemer/driftsplan.md, DP3-2).
export default function (t){
  const K = t.K, {newState, applyVessel, plan3New, plan3Spots, plan3Places, plan3SokPrep, plan3Search, plan3StrKm, plan3Split, dist} = K;
  K.set('S', newState()); const S = K.get('S');
  S.boat.type = 'sjark'; applyVessel(); S.me = S.cur; S.sets = [];
  for (const [k, f] of [['isLand', () => false], ['depthF', () => 30], ['legClear', () => true], ['ruBlockMsg', () => null], ['plan2TideMin', () => 0]]) K.set(k, f);
  const C = {x:500, y:300}, H = S.t / 60, out = (q, r) => Math.max(dist(q.st, C), dist({x:2 * q.at.x - q.st.x, y:2 * q.at.y - q.st.y}, C)) - r;
  // (the fish thickest at the ring's edge, so the spots there read best)
  const edge = r => (sp, p) => 0.01 + Math.pow(Math.min(1, dist(p, C) / r), 8);
  const made = (rig, pick) => { const o = plan3New(C, rig, pick), sp = plan3Spots(o); o.places = plan3Places(o, sp); o.sok = plan3SokPrep(o, sp); return o; };
  const run = (o, den, seed) => { for (const q of o.places){ q.at = q.st = q.hdg = null; q.move = false; } o.sokN = 0; plan3Search(o, o.places.map(q => q.id), H, {den, tier:'sonar', erf:5, seed}); return o.places; };
  for (const k in S.pgear.pots) S.pgear.pots[k] = 0;
  S.pgear.pots[K.potK()] = 30;
  const o = made('teiner', {bait:'makrell'}), r = o.ring.r;
  t.ok(o.places.length === 2 && o.places.every(q => q.n === 15), '30 teiner: to lenker på 15 (' + JSON.stringify(plan3Split(o).n) + ')');
  let n = 0, worst = -Infinity, laid = true, near = Infinity; for (let s = 1; s <= 40; s++){ const P = run(o, edge(r), s); if (!P.every(q => q.st && q.at)){ laid = false; continue; } const u = P.map(q => out(q, r)); worst = Math.max(worst, ...u); if (u.some(x => x > 1e-6)) n++; near = Math.min(near, dist(P[0].at, P[1].at)); }
  t.ok(laid && n === 0, 'begge teinelenkene ligger hele inne i ringen, også når det står mest fisk i kanten (' + n + ' av 40 søk utenfor, lengst ' + Math.round(worst * 1000) + ' m)');
  t.ok(near >= K.DRP3.spaceKm - 1e-9, 'og lenkene ligger fortsatt fra hverandre (' + near.toFixed(2) + ' km)');
  // no candidate where the string lies inside: it is laid as before, rather than not at all
  { const keep = o.sok; const on = keep.cand.map((c, i) => i).filter(i => dist({x:keep.cand[i][0], y:keep.cand[i][1]}, C) > r - 0.01), reach = {}; for (const q of o.places) reach[q.id] = on;
    o.sok = Object.assign({}, keep, {reach}); const P = run(o, edge(r), 1); t.ok(on.length > 1 && P.every(q => q.st && q.at), 'bare plasser i kanten av ringen (' + on.length + '): lenkene settes likevel, med midten i ringen'); o.sok = keep; }
  // the long line is as it was: the best spot by the reading, its ends may go out
  S.pgear.lines.hyse.n = 8; S.pgear.lines.hyse.baited = 8; S.pgear.lines.hyse.bt = {makrell:8};
  const l = made('line', {lk:'hyse', bait:'makrell'}), P = run(l, edge(l.ring.r), 1);
  t.ok(plan3StrKm(l, l.places[0]) > l.ring.r && P.every(q => q.st && dist(q.at, C) <= l.ring.r + 1e-3) && P.some(q => dist(q.at, C) > l.ring.r / 2), 'line nesten like lang som ringen er bred: midten der fisken sto, som før');
}
