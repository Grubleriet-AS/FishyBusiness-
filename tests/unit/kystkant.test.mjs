// One 80 m leg in a single 100 m cell. Its first half sees the edges in the index,
// but only the second half crosses the 1 m breakwater (Gamvik, step 268).
export default function (t){
  const K = t.K, C = K.get('COAST'), map = K.get('MAPD');
  // One class 2 ring, four vertices, zigzag deltas in metres: (60,20) to (61,40).
  const ring = Uint8Array.of(1, 2, 4, 120, 40, 2, 0, 0, 40, 1, 0);
  map.man = {tile:1};
  C.last = {tx:0, ty:0, ox:0, oy:0, I:K.coastBuild(ring, 1000, C.CC, C.COX, C.COY)};
  K.set('inHarbourPocket', () => false);
  const a = {x:0.01, y:0.03}, b = {x:0.09, y:0.03}, mid = {x:0.05, y:0.03};
  t.eq(K.coastSegHit(a, mid), false, 'fritt fram til midten');
  t.eq(K.coastSegHit(mid, b), true, 'andre halvdel krysser moloen');
  t.eq(K.coastSegHit(a, b), true, 'hele strekket ut oppdager moloen');
  t.eq(K.coastSegHit(b, a), true, 'samme strekk inn oppdager moloen');
  t.eq(K.coastSegHit(a, {x:b.x, y:0.06}), false, 'passering i fritt vann i samme celle');
  K.set('inHarbourPocket', () => true);
  t.eq(K.coastSegHit(b, a), false, 'unntaket i vannet foran kaia gjelder fortsatt');
}
