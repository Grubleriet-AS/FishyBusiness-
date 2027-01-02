// Two stops in the same place (core/17d-styr.js styrStay; steg 146, 02.01.2027): the standing plan waits on the field for the soak and hauls there, one point after the other. A way with
// no length is none (17c-plan.js planBane), and the whole trip was refused: she lay at the quay half an hour at a time till the wait was over (Bergen, tests/driftsplan2kyst.py).
export default async function (t){
  const K = t.K, FARB = K.get('FARB'), PLAN = K.get('PLAN'), STYR = K.get('STYR'); K.set('S', K.newState()); const S = K.get('S'), b = S.boat; b.type = 'sjark';
  const far = {x:9e6, z:9e6}, km = (dx, dz) => ({x:(far.x + dx) / 1000, y:(far.z + dz) / 1000}), bb = K.baneBoat('sjark', 8), on = PLAN.on, w0 = FARB.w; let asked = [];
  const open = {land:() => 0, coast:() => [1e9, 0], segs:() => [], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true};
  // the search as the real one: none under a metre, and none ahead where shut says so
  const find = shut => async (a, z, ty, o) => { await null; const m = Math.hypot(z.x - a.x, z.y - a.y) * 1000; asked.push(m); if (m < 0.9 || shut && shut(a, z, m)) return {why:['ingen'], cause:'ukjent'};
    const B = K.baneBuild([[a.x * 1000, a.y * 1000, 0], [z.x * 1000, z.y * 1000, 0]], Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852}; };
  const act = {op:'cycle', kind:'garn', n:12, fid:'f1', only:'haul'}, goals = () => [Object.assign(km(900, 0), {port:null, fish:0.8}), Object.assign(km(900, 0), {port:null, fish:0, act}), Object.assign(km(900, 0), {port:null, fish:0, act}), Object.assign(km(0, 0), {port:null, fish:1})];
  const at = () => { b.pos = km(0, 0); b.status = 'idle'; b.port = null; b.heading = Math.PI / 2; b.v = 0; S.plan = null; asked = []; STYR.q = null; };
  PLAN.on = true; FARB.w = open;
  try {
    for (const keep of [true, false]){ at(); const pl = await K.get('styrPlot')(goals(), 8, 12, find(), {keep}), nm = keep ? 'driftsplanens tur' : 'spillerens rute';
      t.ok(pl && pl.b2 && pl.b2.legs.length === 4, nm + ' med tre stopp på samme sted får vei hele veien', pl && pl.why);
      const ends = pl.b2.legs.map(g => pl.wps[g.i0 + g.n - 1]), off = ends.slice(0, 3).map(w => Math.hypot(w.x - km(900, 0).x, w.y - km(900, 0).y) * 1000);
      t.near(off[1], STYR.stay, 0.02, 'det neste stoppet ligger ' + STYR.stay + ' m lenger fram'); t.ok(off[0] < 0.02 && off[2] <= 2 * STYR.stay + 0.02, 'og det tredje like ved', off);
      t.ok(ends[1].act === act && ends[2].act === act && ends[0].fish === 0.8, 'ventingen og trekkingen står som planen har dem');
      t.ok(K.farbRun(K.get('styrClearG')(pl, b, 12)) === true, 'og ruta holder når hun går'); }
    { at(); const pl = await K.get('styrPlot')(goals(), 8, 12, find((a, z, m) => m < 10 && z.x > a.x + 1e-4), {keep:true}); t.ok(pl && pl.b2 && pl.b2.legs.length === 4, 'er det stengt rett fram, tar hun en annen vei'); }
    { at(); const pl = await K.get('styrPlot')(goals(), 8, 12, find((a, z, m) => m < 10), {keep:true}); t.ok(!pl || !pl.b2, 'er det stengt rundt henne, er det ingen vei'); }
    { at(); const had = new Map(), how = () => ({keep:true, had, any:true}); await K.get('styrPlot')(goals(), 8, 12, find(), how()); at(); const pl = await K.get('styrPlot')(goals(), 8, 12, find(), how()); t.ok(pl && pl.b2 && K.farbRun(K.get('styrClearG')(pl, b, 12)) === true, 'dagen etter, med veiene hun kjenner: også da'); }
  } finally { PLAN.on = on; FARB.w = w0; }
}
