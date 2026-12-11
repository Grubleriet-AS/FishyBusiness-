// Tilbakemelding #1083 (11.12.2026): a jig plan put both jig places out by the ring's edge where the chart showed little fish, not in the
// middle where it showed most. The search (plan3SokPrep) kept only the DRP3.sok.cand spots whose depth was nearest the band's middle
// (47 m for the jig) as its candidates, so a ring whose middle is deeper or shallower than that (a hole or a bank) lost the whole middle,
// and the sounder could never put the jig there however thick the fish stood. Checked here with the map reads stubbed: a ring of water
// 50 m deep at the edge and 120 m (then 25 m) in the middle, the cod thick in the middle.
export default function (t){
  const K = t.K, {newState, plan3New, plan3Spots, plan3Places, plan3SokPrep, plan3Search, kmTrue} = K;
  K.set('S', newState()); const S = K.get('S');
  S.ops = null; S.plan = null; S.sets = []; S.marks = []; S.boat.type = 'sjark'; K.applyVessel(); S.me = S.cur;
  const keep = ['isLand', 'depthF', 'legClear', 'ruBlockMsg', 'plan2TideMin'].map(k => [k, K.get(k)]);
  K.set('isLand', () => false); K.set('legClear', () => true); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0);
  const C = {x:500, y:300}, H = S.t / 60, den = (sp, p) => sp === 'torsk' ? 0.05 + 2 * Math.exp(-(kmTrue(p, C) ** 2) / 0.16) : 0.005;
  for (const mid of [120, 25]){
    K.set('depthF', p => 50 + (mid - 50) * Math.exp(-(kmTrue(p, C) ** 2) / 0.25));
    const o = plan3New(C, 'juksa', {tackle:'mark'}), spots = plan3Spots(o); o.places = plan3Places(o, spots); o.sok = plan3SokPrep(o, spots);
    const near = Math.min(...o.sok.cand.map(c => kmTrue({x:c[0], y:c[1]}, C)));
    t.ok(near < 0.01, 'midten av ringen (' + mid + ' m) er med blant plassene søket ser på, ikke bare de med dybde nærmest 47 m (nærmeste ' + near.toFixed(2) + ' km fra midten, ' + o.sok.cand.length + ' av ' + spots.length + ')');
    // an experienced skipper with the CHIRP: the first jig place where the fish are thickest, the other a third of the ring off
    for (const q of o.places){ q.at = null; q.move = false; } o.sokN = 0;
    plan3Search(o, o.places.map(q => q.id), H, {lay:false, den, tier:'chirp', erf:5, seed:1});
    const d = o.places.map(q => kmTrue(q.at || q, C));
    t.ok(Math.min(...d) < 0.01, 'en erfaren skipper med CHIRP legger en juksplass midt i fisken (' + d.map(x => x.toFixed(2)).join(' og ') + ' km fra midten)');
    // the simple sounder and a middling reader: on average over the seeds the jig places stand nearer the middle than the edge
    let sum = 0; const n = 100;
    for (let k = 1; k <= n; k++){ for (const q of o.places){ q.at = null; q.move = false; } o.sokN = 0; plan3Search(o, o.places.map(q => q.id), H, {lay:false, den, tier:'basic', erf:3, seed:k}); sum += Math.min(...o.places.map(q => kmTrue(q.at || q, C))); }
    t.ok(sum / n < o.ring.r / 3, 'det enkle ekkoloddet, erfaring 3: den nærmeste juksplassen står i snitt ' + (sum / n).toFixed(2) + ' km fra midten over ' + n + ' frø (ringens radius ' + o.ring.r.toFixed(2) + ' km)');
  }
  for (const [k, v] of keep) K.set(k, v);
}
