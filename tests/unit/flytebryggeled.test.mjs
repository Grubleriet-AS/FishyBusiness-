// A dock laid across a harbour mouth (Urangsvåg). The pontoons alone fit, but the last boat can
// stand two metres beyond them. Leave the same navigable strip past her bow as past a mooring buoy.
export default function (t){
  const K = t.K, D = K.get('FDOCK'), M = K.get('MOOR');
  const d = {o:[1000, 2000], n:[1, 0], u:[0, -1], s0:D.GH - 0.6, np:2};
  const end = d.s0 + 2 * D.PL, width = M.FORE + M.LED;
  let opposite = end + 2 + width - 1;
  K.set('isLand', p => p.x * 1000 >= d.o[0] + opposite);
  K.set('coastDistM', (p, cap) => Math.min(cap, p.x * 1000 - d.o[0], Math.abs(opposite - (p.x * 1000 - d.o[0]))));
  K.set('obsSegHit', () => null);
  K.set('depthF', () => 6);
  K.set('moorBlocked', () => false);
  t.eq(K.dockFree(d, [], []), false, 'for lite led utenfor baugen selv om brygga får plass');
  t.eq(K.dockFree({...d, np:1}, [], []), true, 'én pongtong gir fri led på samme sted');
  opposite += 1.01;
  t.eq(K.dockFree(d, [], []), true, 'to pongtonger med nok led');
  opposite = end + 4;
  t.eq(K.dockFree(d, [], []), false, 'brygga får ikke stenge sundet');
  opposite = 200;
  t.eq(K.dockFree(d, [], []), true, 'åpent basseng beholder brygga');
  K.set('depthF', () => 0.5);
  t.eq(K.dockFree(d, [], []), false, 'grunt vann under brygga avvises fortsatt');

  // Sørburøy: shortening the dock leaves one boat to swing on a buoy. The only free patch
  // lies between two of the usual 16 bearings. Keep the two places alongside and try it.
  const h = {x:1, y:2, grounds:[], boats:[1, 2, 3].map(i => ({id:String(i), L:9.6, B:3, T:1, hd:0, p:{x:1, y:2}}))};
  K.set('vecTilesIn', () => []);
  K.set('shoreSpot', () => ({o:d.o, u:d.u}));
  K.set('hash', () => 0);
  K.set('moorFree', () => true);
  K.set('coastIndexAt', () => null);
  K.set('mapReadyAt', () => true);
  K.set('mapSimAt', p => Math.abs(Math.atan2(p.x - h.x, h.y - p.y) - Math.PI / 16) < 0.01);
  K.set('depthF', () => 6);
  K.set('isLand', () => false);
  K.set('coastDistM', (p, cap) => Math.min(cap, 55 - (p.x - h.x) * 1000));
  K.moorHarbour(h);
  t.eq(h.docks?.[0]?.np, 1, 'forkortet brygge med plass til to båter');
  t.eq(h.boats.filter(b => b.moored.dock).length, 2, 'beholder begge plassene');
  t.eq(!!h.boats[2].moored.buoy, true, 'finner ledig bøyeplass mellom de vanlige retningene');
}
