// Magnus 13.12.2026: «Show boat drift vector while laying still / fishing. Based on wind, current, upgrades, etc.» The charts draw
// driftVec (16b-dyn.js): the minute's drift from lieDrift (wind, waves, the tide's stream, less the drift anchor's share) carried on half
// an hour, and nothing while the engine runs her, at anchor, under way or when the minute is old.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, LIE = K.get('LIE'), DRIFTV = K.get('DRIFTV');
  const keep = {}; for (const n of ['dynDrift', 'windAt', 'isLand', 'groundCheck', 'coastDist', 'curBoat', 'crewAboard']) keep[n] = K.get(n);
  const W = K.get('window');
  try {
    K.set('dynDrift', () => ({e:0.3, n:0, v:0.3, a:Math.PI / 2})); K.set('windAt', () => 8); K.set('isLand', () => false); K.set('groundCheck', () => null);
    K.set('coastDist', () => 5); K.set('curBoat', () => ({tx:0, ty:0})); K.set('crewAboard', () => []);
    S.lang = 'no'; S.tut = 0; S.me = S.cur; S.plan = null; b.type = 'trebat'; K.applyVessel(); b.port = null; b.gop = null; b.anch = null; b.fuel = 50; W.jigActive = true;
    const lie = st => { b.status = st; b.pos = {x:500, y:500}; b.heading = 0; b.drv = null; b.driftHome = null; S.t++; K.lieDrift(S.t / 60); S.t++; K.lieDrift(S.t / 60); return K.driftVec(); };

    // 1. lying still jigging: half an hour of the minute's drift, east with the wind, at its knots over the ground
    let v = lie('fishing'); const kn = Math.hypot(b.drv.x, b.drv.y) / K.gridScale(b.pos) / K.NM * 60;
    t.ok(!!v, 'ligger og jukser i vind: driftvektoren vises');
    t.near(v && v.x, b.drv.x * DRIFTV.min, 1e-9, 'driftvektoren er en halvtimes drift (øst)');
    t.near(v && v.kn, kn, 1e-9, 'driftvektoren har farten over grunn (' + (v ? v.kn.toFixed(2) : '–') + ' kn)');
    t.near(v && v.cog, Math.PI / 2, 1e-6, 'driftvektoren peker med vinden (rutenettets øst)');
    t.ok(lie('idle') && lie('adrift'), 'ligger stille og tom for drivstoff: driftvektoren vises');

    // 2. the tide's stream is in it
    K.set('curBoat', () => ({tx:0, ty:0.3})); v = lie('fishing'); K.set('curBoat', () => ({tx:0, ty:0}));
    t.ok(v && v.y > 0 && v.x > 0, 'strømmen sørover og vinden østover: driftvektoren peker sørøst');

    // 3. the drift anchor (the upgrade) takes most of the wind off: the vector is that much shorter
    const free = lie('fishing').kn; S.equip.drivanker = true; const drg = lie('fishing').kn; S.equip.drivanker = false;
    t.near(drg / free, LIE.drogue, 1e-6, 'drivankeret: driftvektoren er ' + Math.round(drg / free * 100) + ' % av den uten');

    // 4. none when she is not drifting
    lie('fishing'); b.drv = Object.assign({}, b.drv, {up:true}); t.eq(K.driftVec(), null, 'motoren kjører henne opp igjen: ingen driftvektor');
    lie('fishing'); b.gop = {mv:null}; t.eq(K.driftVec(), null, 'redskapet settes eller dras: ingen driftvektor fra samme øyeblikk'); b.gop = null;
    lie('fishing'); S.t += 2; t.eq(K.driftVec(), null, 'driften er fra et gammelt minutt: ingen driftvektor');
    lie('fishing'); b.anch = {x:500, y:500}; t.eq(K.driftVec(), null, 'til ankers: ingen driftvektor'); b.anch = null;
    lie('fishing'); b.status = 'sailing'; t.eq(K.driftVec(), null, 'under seiling: ingen driftvektor');
    K.set('dynDrift', () => ({e:0, n:0, v:0, a:0})); t.eq(lie('fishing'), null, 'stille vær og ingen strøm: ingen driftvektor');
  } finally { for (const n in keep) K.set(n, keep[n]); S.crew = []; b.anch = null; if (S.equip) delete S.equip.drivanker; W.jigActive = false; }
}
