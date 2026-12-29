// The short trip (core/17f-kortvei.js; Autonav 2.0, steg 142, the waiting time): the way over the chart's depth cells from one ready way to the other, and what of it her hull need not be swept
// along (17e-hovedled.js hledDeep, hledClear, 17c-plan.js planShore). On a chart made up here: nothing of the real map
export default async function (t){
  const K = t.K, names = ['rcell', 'mapPackOf', 'depthF', 'mapPacksIn', 'fixBoats', 'planBane', 'farbNeed', 'farbPose', 'planLowWater', 'farbDepth', 'farbNearest'], was = names.map(n => [n, K.get(n)]), MAPD = K.get('MAPD'), L0 = MAPD.L, run = g => { let r = g.next(); while (!r.done) r = g.next(); return r.value; };
  // the chart: depth (m) at x, z (m), its cells of 50 m, and the coast's mask of 25 m; packs from 0 to 60 km each way, and 40 m of water outside them
  let depth = () => 40, land = () => false, asked = 0;
  try { MAPD.L = {depth:{name:'depth', c:0.05, n:200, ix0:0, iy0:0, nx:1200, ny:1200}, mask:{name:'mask', c:0.025, n:400, ix0:0, iy0:0, nx:2400, ny:2400}};
    K.set('mapPackOf', (L, bx, by) => bx >= 0 && by >= 0 && bx < 6 && by < 6 ? {} : null); K.set('depthF', () => 40); K.set('mapPacksIn', () => []); K.set('fixBoats', () => []); K.set('farbNeed', async () => true); K.set('planLowWater', () => ({Hmin:0, lv:0}));
    K.set('rcell', (L, i, j) => { const c = L.c * 1000, x = (i + 0.5) * c, z = (j + 0.5) * c; if (L.name === 'mask') return land(x, z) ? 1 : 2; asked++; return land(x, z) ? 0 : Math.round(depth(x, z) * 2); });

    // ---- where nothing is to be looked out for ----
    { land = (x, z) => x < 1000; depth = (x, z) => x < 2000 ? 5 : 12.5; const d = (x, z) => K.get('hledDeep')(Math.floor(x / 100), Math.floor(z / 100)); t.eq([d(5050, 5050), d(1950, 5050), d(2050, 5050), d(1550, 5050), d(1050, 5050), d(950, 5050), d(-5000, 5050)].join(), '25,10,10,10,0,0,80', 'det grunneste i ruta og en halv rute rundt, land er null, og havet utenfor kartpakkene spør modellen');
      land = (x, z) => x > 5080 && x < 5105 && z > 5000 && z < 5025; t.eq([d(5050, 5050), d(5150, 5050), d(5250, 5050)].join(), '0,0,25', 'en holme bare kystmasken har');
      const N = {hid:K.get('hledSeaRead')({x0:0, y0:0, c:100, w:100, h:60}, Uint8Array.from([...new Array(40).fill(0), 1, 30, 2, ...new Array(19).fill(0)]))}, c = (x, z, need) => K.get('hledClear')(N, x, z, need) ? 1 : 0; land = () => false;
      t.eq([c(2950, 4050, 8), c(3050, 4050, 8), c(3199, 4099, 8), c(3201, 4050, 8), c(3050, 4150, 8)].join(''), '10011', 'og det kartrutene ikke viser'); t.eq([c(5050, 5050, 25), c(5050, 5050, 26)].join(''), '10', 'nok vann for henne'); depth = () => 2.5; t.eq(c(5050, 5050, 2), 0, 'under 3 m sveipes alltid, også for den minste'); }

    // ---- the parts of a way that are swept ----
    { const FIX = K.get('FIX'), b0 = FIX.boats, B = K.baneBuild([[0, 0, 0, 0, 0, 0], [10000, 0, 0, 0, 0, 0]], K.baneBoat('skiff', 18)), of = (k, all = []) => { FIX.boats = {all}; return JSON.stringify(K.get('planShore')(B, k, 0, 0).map(p => p.map(v => Math.round(v / 25) * 25))); }; const w = K.HLED.swept, free = () => true;
      try { t.eq(of(null), '[[0,10000]]', 'ingenting kjent: hele veien'); t.eq(of({d:0, a:0, at:free}), '[]', 'alt kjent: ingenting'); t.eq(of({d:3000, a:2500, at:free}), `[[0,${w}],[${10000 - w},10000]]`, 'ferdige veier i begge ender: bare nær kaiene, for båter som ligger der i dag');
        t.eq(of({d:3000, a:0, at:x => x > 4000 && x < 9000}), `[[0,${w}],[2875,4025],[8975,10000]]`, 'og der det kan være noe, fra litt før hun forlater den ferdige veien');
        t.eq(of({d:0, a:0, at:free}, [{x:5000, z:60, l:10, w:3}, {x:7000, z:400, l:10, w:3}]), '[[4925,5075]]', 'en båt som ligger stille ved veien, sees også etter der vannet er åpent'); } finally { FIX.boats = b0; } }

    // ---- the cells ----
    { land = (x, z) => x < 1000; depth = (x, z) => x < 2000 ? 5 : 12.5; const C = K.get('kortCells')(0, 0, 9999, 9999, 100, 12, 9), at = (x, z) => C.cost(C.at(x, z)), k = K.get('KORT'); t.eq([at(950, 5000), at(1050, 5000), at(1950, 5000), at(2050, 5000), at(2150, 5000)].join(), [0, k.slow, k.slow, k.edge, 1].join(), 'stengt, sakte, kanten og fritt');
      C.shut(5000, 5000, 120); t.ok(!at(5010, 5010) && !at(4950, 5050) && at(5150, 5050) === k.edge && at(5450, 5000) === 1, 'det hun tok borti, stenger rutene rundt', [at(5010, 5010), at(5250, 5000), at(5450, 5000)]); t.eq(C.at(-10, 0), -1, 'utenfor boksen'); t.eq(K.get('kortCells')(0, 0, 999999, 999999, 50, 12, 9), null, 'en for stor boks sies nei til'); }

    // ---- the way over them ----
    { const at = (x, z, s = 0, W = null) => ({x, z, s, W}), way = (C, A, B) => run(K.get('kortWayG')(C, A, B, [B[0].x, B[0].z])), wet = R => { for (let i = 1; i < R.pts.length; i++){ const [a, b] = [R.pts[i - 1], R.pts[i]], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) / 10); for (let q = 0; q <= n; q++) if (land(a[0] + (b[0] - a[0]) * q / n, a[1] + (b[1] - a[1]) * q / n)) return false; } return true; };
      land = () => false; depth = () => 40; asked = 0; let C = K.get('kortCells')(0, 0, 40000, 40000, 100, 12, 9), R = way(C, [at(2000, 2000)], [at(22000, 17000)]); t.ok(R.pts.length === 2 && Math.abs(R.len - 25000) < 1, 'over åpent vann: én rett linje', [R.pts.length, R.len]); t.ok(asked < 20000, 'og bare rutene hun kommer til, leses', asked);
      // a headland 8 km long between them: round its point
      land = (x, z) => x > 9000 && x < 11000 && z < 10000; C = K.get('kortCells')(0, 0, 25000, 25000, 100, 12, 9); R = way(C, [at(5000, 2000)], [at(15000, 2000)]); const best = 2 * Math.hypot(4000, 8000) + 2000; t.ok(wet(R) && R.len > best && R.len < best * 1.03, 'rundt et nes, uten land på veien og nesten så kort som den kan bli', [R.len, best]);
      land = (x, z) => x > 9000 && x < 11000; C = K.get('kortCells')(0, 0, 25000, 25000, 100, 12, 9); t.eq(way(C, [at(5000, 2000)], [at(15000, 2000)]), null, 'er det stengt, er det ingen vei');
      // of several places to leave the ready way at, the one the whole trip is shortest by; and a place at sea whose own cell is too shallow for her starts from the nearest that is not
      land = () => false; C = K.get('kortCells')(0, 0, 25000, 25000, 100, 12, 9); const W = [[5000, 5000], [5000, 9000]]; R = way(C, [at(5000, 6000, 1000, W), at(5000, 7000, 2000, W), at(5000, 9000, 4000, W)], [at(15000, 9000)]); t.ok(R.a.z === 6000 && Math.abs(R.len - 1000 - Math.hypot(10000, 3000)) < 1, 'hun forlater den ferdige veien der turen blir kortest', [R.a, R.len]);
      depth = (x, z) => Math.hypot(x - 5050, z - 5050) < 200 ? 2 : 40; C = K.get('kortCells')(0, 0, 25000, 25000, 100, 12, 9); R = way(C, [at(5050, 5050)], [at(15050, 5050)]); t.ok(R && R.pts[0][0] === 5050 && Math.abs(R.len - 10000) < 30, 'et punkt på en grunne: fra nærmeste rute hun flyter i', R && [R.pts[0], R.len]); t.eq(way(C, [at(5050, 5050, 0, W)], [at(15050, 5050)]), null, 'men ikke fra en ferdig vei'); }

    // ---- the whole of it, with the planner's stand-in ----
    { depth = () => 40; land = (x, z) => x > 9000 && x < 11000 && z < 10000; const N = {hid:K.get('hledSeaRead')({x0:0, y0:0, c:100, w:10, h:1}, Uint8Array.from([0]))}, boat = {L:5.9, B:2.45, T:0.6}, go = (under, o = {}) => K.get('kortWay')({x:5, y:2}, {x:15, y:2}, 'skiff', Object.assign({hour:0}, o), N, boat, K.baneBoat('skiff', 18), 2, 0.2, null, null, under), ask = []; let hit = () => null;
      K.set('planBane', async (a, b, ty, o) => { ask.push(o); const h = hit(o.way, ask.length); if (h) return {why:['x'], hit:h}; const B = K.baneBuild(o.way.map(q => [q[0], q[1], q[2] || 0, q[3] || 0, 0, 0]), K.baneBoat('skiff', 18)); return {bane:B}; });
      let R = await go(1e9); t.ok(R && R.led.short && ask.length === 1 && ask[0].whole && ask[0].near && ask[0].known.at(5050, 5050) && !ask[0].known.at(9050, 5050), 'veien legges og kontrolleres, med det som er kjent', R && [R.bane.len, ask.length]); const len = R.bane.len;
      t.eq(await go(len * 1.01), null, 'er nettets vei nesten like kort, tas den'); ask.length = 0;
      hit = (W, n) => n < 3 ? {what:'grunn', x:W[1][0], z:W[1][1], px:W[1][0], pz:W[1][1]} : null; R = await go(1e9); t.ok(R && ask.length === 3 && ask[2].way.every(p => Math.hypot(p[0] - ask[0].way[1][0], p[1] - ask[0].way[1][1]) > 60), 'tar hun borti noe, går den neste utenom', [ask.length, R && R.bane.len]);
      ask.length = 0; hit = () => ({what:'ukjent'}); t.eq(await go(1e9), null, 'er kartet ikke inne, sies det nei'); t.eq(ask.length, 1, 'med én gang');
      // the net's way was shorter: no, and how long this one is, for the caller
      let said = 0; ask.length = 0; hit = () => null; const none = await K.get('kortWay')({x:5, y:2}, {x:15, y:2}, 'skiff', {hour:0}, N, boat, K.baneBoat('skiff', 18), 2, 0.2, null, null, len * 0.97, l => { said = l; }); t.ok(none === null && !ask.length && Math.abs(said - len) < 60, 'er nettets vei kortere: nei uten å kontrollere noe, og den sier hvor lang den selv var', [none, ask.length, said, len]);
      // three banks the chart's cells do not show, each across half the sound, and a post in the gap beside the second: seen from the middle of the way before her hull is swept along it
      land = (x, z) => z < 1000 || z > 3000; N.hid = K.get('hledSeaRead')({x0:0, y0:0, c:100, w:200, h:60}, Uint8Array.from(Array.from({length:60}, () => [1, 60, 60]).flat())); const bank = (x, z) => x > 7000 && x < 7200 && z > 1500 || x > 9000 && x < 9200 && z < 2500 || x > 11000 && x < 11200 && z > 1600; let deep = 0;
      K.set('farbDepth', (x, z) => { deep++; return bank(x, z) ? 0.3 : 40; }); K.set('farbNearest', (x, z, cap) => Math.hypot(x - 9100, z - 2700) < cap ? {what:'merke', d:0} : null); hit = W => { for (let i = 1; i < W.length; i++) for (let q = 0; q <= 400; q++){ const x = W[i - 1][0] + (W[i][0] - W[i - 1][0]) * q / 400, z = W[i - 1][1] + (W[i][1] - W[i - 1][1]) * q / 400; if (bank(x, z)) return {what:'grunn', x, z, px:x, pz:z}; } return null; };
      R = await go(1e9); t.ok(R && ask.length === 1 && deep > 100, 'grunner kartrutene ikke viser, ses midt i veien før hele skroget sveipes: én kontroll, ikke én for hver', [ask.length, deep, R && R.bane.len]); }
  } finally { for (const [n, f] of was) K.set(n, f); MAPD.L = L0; }
}
