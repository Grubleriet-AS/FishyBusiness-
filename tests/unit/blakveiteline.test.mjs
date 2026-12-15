// Tilbakemelding #1170 (15.12.2026): a line plan on the shelf edge, where the Greenland halibut is (eggaArea, 300-1100 m), was refused
// «too deep» (plan3RingWhy: the ring had no room for the line), though a line set by hand on the same spot fishes. The plan picked the
// line's places in its band of 30-400 m only. Now a ring with no water in that band takes the slope's band instead; a ring with water
// in the line's own band keeps it, as before.
// Seen red 15.12.2026 against the working branch before the fix: the ring at 700 m refused, no spots.
export default function (t){
  const K = t.K, {DRP3, plan3New, plan3Spots, plan3RingWhy} = K;
  K.set('S', K.newState()); const S = K.get('S');
  const keep = {depthF:K.get('depthF'), isLand:K.get('isLand'), ruBlockMsg:K.get('ruBlockMsg')};
  let deep = () => 700;
  K.set('depthF', q => deep(q)); K.set('isLand', () => false); K.set('ruBlockMsg', () => null);
  try {
    for (const lk of ['bank', 'hyse']){
      S.pgear.lines.bank.n = S.pgear.lines.bank.baited = lk === 'bank' ? 8 : 0; S.pgear.lines.hyse.n = S.pgear.lines.hyse.baited = lk === 'hyse' ? 8 : 0;
      deep = () => 700;
      const o = plan3New({x:500, y:300}, 'line', {lk, bait:'sild'}), sp = plan3Spots(o), why = plan3RingWhy(o, sp);
      t.ok(sp.length > 0 && why === null, (lk === 'bank' ? 'bankline' : 'hyseline') + ' på 700 m i eggakanten: planen tar ringen (' + sp.length + ' plasser' + (why ? ', «' + why + '»' : '') + ')');
      // (half the ring in the line's own band, half on the edge: the line's band as before, the deep half left out)
      deep = q => q.x < 500 ? 150 : 700;
      const sp2 = plan3Spots(o);
      t.ok(sp2.length > 0 && sp2.every(q => q.d >= DRP3.depth.line[0] && q.d <= DRP3.depth.line[1]), 'en ring med vann i linas eget bånd: plassene i båndet som før (' + [...new Set(sp2.map(q => q.d))].join(', ') + ' m)');
    }
    deep = () => 1500;
    const o = plan3New({x:500, y:300}, 'line', {lk:'hyse', bait:'sild'});
    t.ok(/ingen plass/.test(plan3RingWhy(o, plan3Spots(o)) || ''), 'dypere enn eggakanten (1500 m): ringen avvises som før');
  } finally { for (const k in keep) K.set(k, keep[k]); }
}
