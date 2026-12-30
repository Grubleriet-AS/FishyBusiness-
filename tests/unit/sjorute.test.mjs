// The sea at a place near the edge of its map tile (30.12.2026): the fetch's rays (fetchFine, core/03b-sea.js) go 1.5 km out on the 25 m
// map, into the tile beside, and the reader asked only whether the place's own tile was in. «map: dc block 91,24 is not loaded» stopped the
// status box (the coast-wide Autonav check, 28., 29. and 30.12.2026: a boat put down before the map beside her had come). Now the field
// stands in until what the rays reach is in, and the simulation waits for that much round a set too (simAreaReady: 1 km before).
export default function (t){
  const K = t.K, MAPD = K.get('MAPD'), FETCH = K.get('FETCH'), S0 = K.get('S'), man0 = MAPD.man, L0 = {...MAPD.L}, by0 = new Map(MAPD.byTile), core0 = MAPD.core;
  const keep = {}; for (const f of ['mapBlock', 'mapNeed', 'isLand', 'mapPackOf']) keep[f] = K.get(f);
  try {
    K.set('S', K.newState()); MAPD.man = {tile:50, block:10}; MAPD.core = {file:'core', buf:new Uint8Array(1)};
    const [TX, TY] = [8, 19], EDGE = (TX + 1) * 50, y = TY * 50 + 25, T = {};
    for (const x of [TX, TX + 1]) MAPD.byTile.set('sim:' + x + ':' + TY, T[x] = {file:'sim-' + x, kind:'sim', tile:[x, TY], buf:x === TX ? new Uint8Array(1) : null});
    // open water with the coast 0.4 km off everywhere: every ray's first 1.5 km is on the fine map, and the core says the same
    let read = 0; const lay = (name, kind, c, v) => { MAPD.L[name] = {name, kind, c, n:Math.round(10 / c), ix0:0, iy0:0, nx:1e6, ny:1e6, bx:NaN, by:NaN, ox:NaN, oy:NaN, b:null, k:1, v}; };
    for (const k in MAPD.L) delete MAPD.L[k]; lay('dc', 'sim', 0.025, 0.4); lay('dc200', 'core', 0.2, 4); lay('land200', 'core', 0.2, 0);
    K.set('mapPackOf', (L, bx) => L.kind === 'core' ? MAPD.core : T[Math.floor(bx * 10 / 50)]);
    K.set('mapBlock', (L, bx, by) => { const pk = K.get('mapPackOf')(L, bx, by); if (!pk || !pk.buf) throw new Error('map: ' + L.name + ' block ' + bx + ',' + by + ' is not loaded'); if (L.kind === 'sim' && bx * 10 >= EDGE) read++; return new Float32Array(L.n * L.n).fill(L.v); });
    K.set('isLand', () => false);
    const sea = d => { try { return K.fetchHere({x:EDGE - d, y}, 90); } catch (e){ return e.message; } }, field = d => K.fetchField({x:EDGE - d, y}, 90);
    t.ok(K.coastDistFar({x:EDGE - 1, y}) < FETCH.near && K.mapReadyAt({x:EDGE - 1, y}, 0), 'prøvestedet er nær land, og kartruta det ligger i, er lastet');
    for (const d of [0.05, 0.6, 1.2, 1.5]) t.eq(sea(d), field(d), 'naboruta er ikke lastet, ' + d * 1000 + ' m fra kanten: feltets tall står inne, ingen feil');
    read = 0; t.ok(typeof sea(2) === 'number' && read === 0, '2 km fra kanten leses det fine kartet, og ingen stråle når naboruta');
    // the simulation's barrier: a set 1.2 km from the edge has the tile beside asked for before a minute is played
    const S = K.get('S'), asked = []; K.set('mapNeed', (p, r) => { asked.push(r); return Promise.resolve(); });
    S.fleet = []; S.boat.pos = {x:TX * 50 + 25, y}; S.boat.gop = null; S.ops = null; const set = d => { S.sets = [{a:{x:EDGE - d, y:y - 0.2}, b:{x:EDGE - d, y:y + 0.2}}]; asked.length = 0; return K.simAreaReady(); };
    t.ok(!set(1.2) && asked.length === 1, 'et garn 1,2 km fra kanten: spillet venter på naboruta og ber om den'); t.ok(set(2), 'et garn 2 km fra kanten: ingenting å vente på');
    T[TX + 1].buf = new Uint8Array(1); read = 0; t.ok(typeof sea(0.6) === 'number' && read > 0 && set(1.2), 'når naboruta er kommet, leser strålene den, og spillet går');
  } finally { K.set('S', S0); MAPD.man = man0; MAPD.core = core0; for (const k in MAPD.L) delete MAPD.L[k]; Object.assign(MAPD.L, L0); MAPD.byTile.clear(); for (const [k, v] of by0) MAPD.byTile.set(k, v); for (const f in keep) K.set(f, keep[f]); }
}
