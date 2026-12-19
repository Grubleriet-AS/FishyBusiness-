// Flatanger: the edge of the channel footprint reaches a dry bank. The chart uses depth zero
// there. Neither the instruments nor the planner may turn the bank into navigable water.
export default function(t){
  const K = t.K, p = {x:543.194, y:892.916};
  K.farbDig('bank', [{ax:543180, az:892914, bx:543210, bz:892914, r:8, d:4.2}]);
  K.set('inHarbour', () => false);
  const depths = d => {
    K.set('depthF', () => d);
    return [K.depthNav(p), K.farbDepth(p.x * 1000, p.y * 1000, true)];
  };
  t.eq(depths(0), [0, 0], 'land i kanten av renna forblir land');
  t.eq(depths(1.1), [4.2, 4.2], 'renna er gravd på sjøsiden');
  t.eq(depths(6), [6, 6], 'dypere vann beholdes');
  t.ok(depths(NaN).every(Number.isNaN), 'ukjent dybde forblir ukjent');
}
