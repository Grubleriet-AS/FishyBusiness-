// A way that begins at sea begins with her heading (core/17d-styr.js styrSwing, styrHead; steg 146, 02.01.2027). The trawler out from the yard at Finnøy had backed off the quay when a ferry
// lay down across her way; the way found again began the other way round, and 60 m of hull was turned on the spot through the quay.
export default async function (t){
  const K = t.K, FARB = K.get('FARB'), PLAN = K.get('PLAN'), STYR = K.get('STYR'); K.set('S', K.newState()); const S = K.get('S'), b = S.boat; b.type = 'bunntral';
  const far = {x:9e6, z:9e6}, km = (dx, dz) => ({x:(far.x + dx) / 1000, y:(far.z + dz) / 1000}), boat = K.farbBoat('bunntral'), west = 1.5 * Math.PI, calls = [];
  // the quay lies north of her, 1 m off her side as she lies along it; the rest is deep water
  let edge = far.z - boat.B / 2 - 1; const quay = (x, z) => z < edge && Math.abs(x - far.x) < 400 ? 2 : 0;
  const sea = land => ({land:land || (() => 0), coast:(x, z) => [land ? Math.max(0, z - edge) : 1e9, 0], segs:() => land ? [[far.x - 400, edge, far.x + 400, edge, 1]] : [], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true});
  const bb = K.baneBoat('bunntral', 8), turn = (p, q) => Math.abs(Math.atan2(Math.sin(p - q), Math.cos(p - q)));
  // the search: straight there, and asked with her heading, sideways off the quay and then astern (none: there is no such way today; shut: nor one that keeps the whole margin from where she lies)
  const find = (none, shut) => async (a, z, ty, o) => { calls.push(o); await null; if (o.from ? none : shut) return {why:['trangt'], cause:'trangt'};
    const A = [a.x * 1000, a.y * 1000, 0, 0, 0, 0], B = K.baneBuild(o.from ? [A, [A[0], A[1] + 40, 0, 0, 0, 2], [z.x * 1000, z.y * 1000, 0, 0, 0, 1]] : [A, [z.x * 1000, z.y * 1000, 0]], Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852}; };
  const plan = () => ({wps:[Object.assign(km(900, 0), {port:null, fish:1})], idx:0, speed:8}), at = () => { b.pos = km(0, 0); b.status = 'sailing'; b.port = null; b.heading = west; b.v = 0; };
  const first = pl => K.baneAt(K.baneOf(K.baneLeg(pl)).B, 0).psi, on = PLAN.on; PLAN.on = true;
  try {
    const east = K.baneBuild([[far.x, far.z, 0], [far.x + 900, far.z, 0]], bb), w0 = FARB.w;
    FARB.w = sea(quay); { const h = K.styrSwing('bunntral', far.x, far.z, west, east, 0); t.ok(h && (h.what === 'kai' || h.what === 'land'), 'halvt rundt ved kaia: hekken går i den', h); }
    t.eq(K.styrSwing('bunntral', far.x, far.z, Math.PI / 2, east, 0), null, 'ligger hun den veien hun skal, er det ingenting å snu');
    t.eq(K.styrSwing('bunntral', far.x, far.z + boat.L, west, east, 0), null, 'en båtlengde fra kaia kommer hun rundt');
    FARB.w = sea(); t.eq(K.styrSwing('bunntral', far.x, far.z, west, east, 0), null, 'og i åpent vann');
    // ---- found again under way ----
    for (const plot of [false, true]){ const what = plot ? ', plottet rute' : ', plan uten rute i plotteren';
      const lay = async none => { FARB.w = sea(); at(); const pl = S.plan = plan(); b.heading = Math.PI / 2; await K.styrPlan(pl, find()); if (plot) pl.b2.plot = {port:null, kind:'main'}; at(); FARB.w = sea(quay); calls.length = 0; return pl; };
      { const pl = await lay(), g = K.baneLeg(pl); t.eq(await K.styrLeg(pl, g, find()), true, 'veien søkes igjen ved kaia' + what); t.ok(K.baneLeg(pl) !== g && turn(first(pl), west) < 0.01, 'og den begynner med kursen hennes', first(pl));
        t.ok(calls.length === 2 && !calls[0].from && calls[1].from && Math.abs(calls[1].from.hd - west) < 1e-9 && calls[1].seaA, 'kursen er med i søket bare når hun ikke kommer rundt'); }
      { const pl = await lay(), g = K.baneLeg(pl); t.eq(await K.styrLeg(pl, g, find(true)), false, 'er det ingen vei ut med den kursen nå, tas ingen' + what); t.ok(S.plan === pl && K.baneLeg(pl) === g && !pl.b2w && pl.wps[pl.wps.length - 1].fish === 1, 'hun beholder den hun har, og venter'); }
      { const pl = await lay(), g = K.baneLeg(pl); t.eq(await K.styrLeg(pl, g, find(false, true)), true, 'for nær kaia for margen: veien med kursen hennes tas' + what); t.ok(calls.length === 2 && turn(first(pl), west) < 0.01, 'fra der hun ligger', calls.length); }
      { const pl = await lay(), g = K.baneLeg(pl); FARB.w = sea(); await K.styrLeg(pl, g, find(false, true)); t.eq(calls.length, 1, 'og i åpent vann søkes det ikke to ganger' + what); }
      { const pl = await lay(), g = K.baneLeg(pl); FARB.w = sea(); t.eq(await K.styrLeg(pl, g, find()), true, 'i åpent vann som før' + what); t.ok(calls.length === 1 && turn(first(pl), Math.PI / 2) < 0.01, 'ett søk, og rett dit hun skal'); } }
    // ---- a plan that gets its banes at sea ----
    { at(); FARB.w = sea(quay); calls.length = 0; const pl = S.plan = plan(); t.eq(await K.styrPlan(pl, find()), true, 'en plan til sjøs ved kaia'); t.ok(turn(first(pl), west) < 0.01, 'begynner også med kursen hennes'); }
    { at(); FARB.w = sea(quay); const pl = S.plan = plan(); t.eq(await K.styrPlan(pl, find(true)), false, 'og får ingen bane når det ikke er noen slik vei'); t.ok(!pl.b2 && !pl.b2w, 'hun går etter punktene som før'); }
    // ---- a route plotted from where she lies, and checked when she goes ----
    { at(); FARB.w = sea(quay); S.plan = null; const pl = await K.get('styrPlot')(plan().wps, 8, 12, find()); t.ok(pl && pl.b2 && turn(K.baneAt(K.baneOf(pl.b2.legs[0]).B, 0).psi, west) < 0.01, 'ruta spilleren legger derfra');
      t.ok(K.farbRun(K.get('styrClearG')(pl, b, 12)) === true, 'og den holder når hun går'); b.heading = Math.PI / 2; t.ok(K.farbRun(K.get('styrClearG')(pl, b, 12)) === false, 'men ikke når hun ligger en annen vei da');
      b.heading = west; const no = await K.get('styrPlot')(plan().wps, 8, 12, find(true)); t.ok(no && !no.b2 && no.cause === 'trangt' && no.why && no.why.length === 2, 'er det ingen, sies det hvorfor', no); }
    // ---- a place on the way, by the quay, that she comes to from the east and leaves the same way ----
    { edge = far.z - boat.B / 2 - 2.5; const W = () => [Object.assign(km(0, 0), {port:null, fish:1}), Object.assign(km(900, 0), {port:null, fish:1})], from = () => { at(); b.pos = km(600, 0); FARB.w = sea(quay); calls.length = 0; }, second = pl => K.baneAt(K.baneOf(pl.b2.legs.reduce((p, q) => q.i0 > p.i0 ? q : p)).B, 0).psi;
      from(); S.plan = null; const pl = await K.get('styrPlot')(W(), 8, 12, find()); t.ok(pl && pl.b2.legs.length === 2 && turn(second(pl), west) < 0.01, 'veien videre fra et punkt ved kaia begynner som hun kom dit'); t.ok(calls.length === 3 && !calls[1].from && !!calls[2].from, 'med kursen hun kom med i søket', calls.length);
      t.ok(K.farbRun(K.get('styrClearG')(pl, b, 12)) === true, 'og hele ruta holder når hun går');
      from(); const p2 = S.plan = {wps:W(), idx:0, speed:8}; t.eq(await K.styrPlan(p2, find()), true, 'en plan til sjøs'); t.ok(p2.b2.legs.length === 2 && turn(second(p2), west) < 0.01, 'det samme');
      from(); S.plan = null; const p3 = await K.get('styrPlot')(W(), 8, 12, find(true)); t.ok(p3 && p3.b2 && p3.b2.legs.length === 2 && turn(second(p3), Math.PI / 2) < 0.01, 'er det ingen slik vei, står den som er: hun er ikke der ennå'); }
    // ---- and when she goes on, she lies as the fishing left her ----
    { const gc = K.groundCheck, old = K.get('planBane'); K.set('groundCheck', () => null); const go = live => live ? K.styrTick(b, {X:b.pos.x * 1000, Y:b.pos.y * 1000, u:0, v:0, r:0}, 0.25) : K.baneSail(S.plan, b, Infinity);
      const lie = async hd => { at(); b.pos = km(-600, 0); b.heading = Math.PI / 2; FARB.w = sea(); const pl = S.plan = {wps:[Object.assign(km(0, 0), {port:null, fish:1}), Object.assign(km(900, 0), {port:null, fish:1})], idx:0, speed:8}; await K.styrPlan(pl, find()); pl.idx = pl.b2.legs.reduce((p, q) => q.i0 > p.i0 ? q : p).i0; b.pos = km(0, 0); b.heading = hd; FARB.w = sea(quay); calls.length = 0; return pl; };
      try { for (const live of [true, false]){ const how = live ? ', spillet åpent' : ', spillet lukket'; K.set('planBane', find());
          { const pl = await lie(west), g = K.baneLeg(pl); t.ok(go(live) && pl.b2w && Math.abs(b.pos.x - km(0, 0).x) < 1e-9, 'hun kommer ikke rundt: hun venter mens veien søkes' + how); await STYR.q; await null; await STYR.q; await new Promise(r => setTimeout(r, 0)); t.ok(!pl.b2w && K.baneLeg(pl) !== g && turn(first(pl), west) < 0.01, 'og går videre med kursen hun har' + how); }
          { const pl = await lie(Math.PI / 2), g = K.baneLeg(pl); t.ok(go(live) && !pl.b2w && K.baneLeg(pl) === g && !calls.length, 'ligger hun den veien hun skal, søkes ingenting' + how); }
          { K.set('planBane', find(true, true)); const pl = await lie(west), g = K.baneLeg(pl); go(live); await STYR.q; await null; await STYR.q; await new Promise(r => setTimeout(r, 0)); t.ok(!pl.b2w && K.baneLeg(pl) === g && S.plan === pl, 'finnes ingen, går hun den hun har' + how); const n = calls.length; go(live); t.ok(!pl.b2w && calls.length === n, 'og det spørres én gang' + how); } } }
      finally { K.set('planBane', old); K.set('groundCheck', gc); } }
    FARB.w = w0;
  } finally { PLAN.on = on; FARB.w = null; }
}
