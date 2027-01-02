// A place at sea where a vessel lies still (core/17d-styr.js styrFree; steg 146, 02.01.2027): the way went straight on to her, and Autonav waited two lengths off for as long as she lay
// there. A person overboard from another boat was never reached, for there the mark is that boat (tests/mobtest.py 7h). She goes to the nearest clear place by it instead.
export default async function (t){
  const K = t.K, FARB = K.get('FARB'), PLAN = K.get('PLAN'), STYR = K.get('STYR'); K.set('S', K.newState()); const S = K.get('S'), b = S.boat; b.type = 'sjark';
  const far = {x:9e6, z:9e6}, km = (dx, dz) => ({x:(far.x + dx) / 1000, y:(far.z + dz) / 1000}), bb = K.baneBoat('sjark', 8), on = PLAN.on, w0 = FARB.w, pose = K.get('farbPose'), near = K.get('farbNearest'); let asked = 0, lies = [], shut = 0;
  const open = {land:() => 0, coast:() => [1e9, 0], segs:() => [], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true};
  const find = async (a, z, ty, o) => { await null; asked++; if (Math.hypot(z.x - a.x, z.y - a.y) < 0.0009) return {why:['ingen'], cause:'ukjent'};
    const B = K.baneBuild([[a.x * 1000, a.y * 1000, 0], [z.x * 1000, z.y * 1000, 0]], Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852}; };
  const off = w => lies.map(q => Math.hypot(w.x * 1000 - far.x - q[0], w.y * 1000 - far.z - q[1])).reduce((m, d) => Math.min(m, d), 1e9), m = w => [Math.round((w.x * 1000 - far.x) * 10) / 10, Math.round((w.y * 1000 - far.z) * 10) / 10];
  const at = () => { b.pos = km(0, 0); b.status = 'sailing'; b.port = null; b.heading = Math.PI / 2; b.v = 0; S.plan = null; asked = 0; STYR.q = null; }, goal = () => Object.assign(km(900, 0), {port:null, fish:1}), last = pl => pl.wps[pl.wps.length - 1];
  PLAN.on = true; FARB.w = open;
  // (the vessels: round, 9 m from her middle is a touch)
  K.set('farbPose', (X, Z, psi, boat, H, opt) => opt && opt.trafficOnly ? (off({x:X / 1000, y:Z / 1000}) < 9 ? {what:'båt', id:'b', d:0, x:X, z:Z, R:5, box:null} : null) : pose(X, Z, psi, boat, H, opt));
  K.set('farbNearest', (x, z, cap) => { const d = Math.max(0, off({x:x / 1000, y:z / 1000}) - 5); return shut || d < cap ? {d:shut ? 0 : d, what:'båt', x, z} : null; });
  try {
    { at(); const pl = await K.get('styrPlot')([goal()], 8, 12, find); t.ok(pl && Math.hypot(m(last(pl))[0] - 900, m(last(pl))[1]) < 0.02 && asked === 1, 'ligger det ingen der, går hun til stedet, med ett søk', pl && m(last(pl))); }
    lies = [[900, 0]];
    { at(); const pl = await K.get('styrPlot')([goal()], 8, 12, find); t.ok(pl && pl.b2 && off(last(pl)) >= 9 && off(last(pl)) < 30, 'ligger det et fartøy på stedet, legger hun seg like ved', pl && m(last(pl)));
      t.ok(m(last(pl))[0] < 900 && Math.abs(m(last(pl))[1]) < 1, 'på den siden hun kommer fra'); t.eq(last(pl).fish, 1, 'og stoppet er det samme'); }
    { at(); const had = new Map(), pl = await K.get('styrPlot')([goal()], 8, 12, find, {had, any:true}); t.ok(pl && had.size === 0, 'veien dit huskes ikke til neste tur: fartøyet kan være borte da', had.size); }
    { at(); const pl = S.plan = {wps:[goal(), Object.assign(km(900, 500), {port:null, fish:1})], idx:0, speed:8}; t.eq(await K.styrPlan(pl, find), true, 'en plan til sjøs'); const g = pl.b2.legs.find(q => q.i0 === 0), w = pl.wps[g.n - 1];
      t.ok(off(w) >= 9 && off(w) < 30 && pl.b2.legs.length === 2, 'det samme, og veien videre går derfra', m(w)); const q = K.baneAt(K.baneOf(pl.b2.legs.find(q => q.i0 > 0)).B, 0); t.ok(Math.hypot(q.X - w.x * 1000, q.Z - w.y * 1000) < 0.05, 'fra der hun ligger'); }
    { at(); lies = []; const pl = S.plan = {wps:[goal()], idx:0, speed:8}; await K.styrPlan(pl, find); const g = K.baneLeg(pl); lies = [[900, 0]]; b.pos = km(860, 0); t.eq(await K.styrLeg(pl, g, find), true, 'kom fartøyet dit mens hun var på vei, finner hun et sted ved siden av'); t.ok(off(last(pl)) >= 9 && off(last(pl)) < 30, 'like ved', m(last(pl))); }
    { at(); lies = [[900, 0]]; shut = 1; const pl = await K.get('styrPlot')([goal()], 8, 12, find); t.ok(pl && Math.hypot(m(last(pl))[0] - 900, m(last(pl))[1]) < 0.02, 'er det ikke plass noe sted, står stoppet der det er, og hun venter på at det blir ledig'); shut = 0; }
  } finally { PLAN.on = on; FARB.w = w0; K.set('farbPose', pose); K.set('farbNearest', near); }
}
