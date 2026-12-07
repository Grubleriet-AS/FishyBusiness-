// Feedback #753 (07.12.2026): with nets, pots or a line in the sea, a speed sjark that stopped well away from them to jig was run back
// to the nearest of her buoys by the engine. lieDrift (16b-dyn.js) held her within half a mile of her gear (GEARLIE, spilltest 3, V2 B)
// wherever she lay, with no limit on how far off she had stopped. Lying by her gear means she started lying within GEARLIE.r of a buoy;
// a boat stopped further off lies and drifts as anywhere else.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, G = K.get('GEARLIE'), NM = K.get('NM');
  const keep = {}; for (const n of ['dynDrift', 'windAt', 'isLand', 'groundCheck', 'coastDist', 'curBoat', 'crewAboard']) keep[n] = K.get(n);
  try {
    // the wind blows her east (grid), 0.3 m/s (18 m a minute); open water everywhere; you alone aboard and awake
    K.set('dynDrift', () => ({e:0.3, n:0, v:0.3, a:Math.PI / 2})); K.set('windAt', () => 8); K.set('isLand', () => false); K.set('groundCheck', () => null);
    K.set('coastDist', () => 5); K.set('curBoat', () => ({tx:0, ty:0})); K.set('crewAboard', () => []);
    S.lang = 'no'; S.tut = 0; S.me = S.cur; S.plan = null; S.crew = []; b.type = 'hurtigsjark'; K.applyVessel(); b.port = null; b.gop = null; b.anch = null;
    const buoy = {x:500, y:500};
    S.sets = [{id:'g1', vid:S.cur, kind:'garn', n:10, a:{...buoy}, b:{x:500, y:500.3}}];
    const at = (st, dx) => { b.status = st; b.pos = {x:buoy.x + dx, y:buoy.y}; b.heading = 0; b.drv = null; b.driftHome = null; b.lieHelm = null; b.lieHd = null; b.lieRun = false; b.fuel = 400; S.log = []; };
    const run = n => { let ups = 0, near = 1e9, far = 0; for (let i = 0; i < n; i++){ S.t++; K.lieDrift(S.t / 60); if (b.drv && b.drv.up) ups++; const d = K.dist(buoy, b.pos); near = Math.min(near, d); far = Math.max(far, d); } return {ups, near, far}; };
    const said = re => S.log.some(l => re.test(l.no || ''));

    // 1. stopped two nautical miles from the nets to jig: she lies and drifts, the engine never runs her back to the buoy
    at('idle', 2 * NM); let r = run(30);
    t.eq(r.ups, 0, 'stoppet 2 nm fra garna: motoren kjører henne aldri tilbake til blåsa (' + r.ups + ' minutter med motor)');
    t.ok(r.near > 2 * NM - 0.01 && b.lieHelm == null, 'stoppet 2 nm fra garna: hun driver med vinden der hun ligger (nærmest ' + (r.near / NM).toFixed(2) + ' nm)');
    t.ok(!said(/Ligger på været ved blåsa/), 'stoppet 2 nm fra garna: loggen sier ikke at hun ligger på været ved blåsa');
    // and jigging there: she runs back up over her own ground, never toward the buoy
    b.status = 'fishing'; b.fishUntil = S.t + 600; b.driftHome = null; r = run(60);
    t.ok(r.near > 2 * NM - 0.01, 'jukser 2 nm fra garna: hun kommer aldri nærmere blåsa (nærmest ' + (r.near / NM).toFixed(2) + ' nm)');
    // 1b. stopped just beyond the half mile (0.6 nm): she is not lying by her gear either
    at('idle', 0.6 * NM); r = run(20);
    t.eq(r.ups, 0, 'stoppet 0,6 nm fra garna: motoren kjører henne ikke opp til blåsa');

    // 2. lying by her gear (stopped 0.3 nm off): drifted beyond half a mile, the engine runs her back up within it, as before (V2 B)
    at('idle', 0.3 * NM); r = run(90);
    t.ok(r.ups > 0 && r.far < G.r + 0.1, 'ligger ved garna: motoren holder henne innen en halv mil (' + r.ups + ' minutter, lengst ' + (r.far / NM).toFixed(2) + ' nm)');
    t.ok(said(/Ligger på været ved blåsa/), 'ligger ved garna: loggen sier at hun ligger på været ved blåsa');
    // 2b. drifted off her gear while nobody could take the helm (1.5 nm off now), then you are back: she runs back to the buoy
    at('idle', 0.3 * NM); b.driftHome = {x:b.pos.x, y:b.pos.y, st:'idle', said:false}; b.pos = {x:buoy.x + 1.5 * NM, y:buoy.y}; b.lieRun = true; r = run(5);
    t.ok(r.ups > 0, 'drev fra garna i søvne: når du er våken, kjøres hun tilbake til blåsa (' + r.ups + ' minutter)');
  } finally { for (const n in keep) K.set(n, keep[n]); S.sets = []; }
}
