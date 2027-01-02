// Styringen (core/17d-styr.js; Autonav 2.0 F3, steg 143): the plan onto checked banes at «Kast loss» (styrPlan), the wait while they
// are found (styrWait), one way found again (styrLeg), and the watch's word on a vessel she must keep clear of (styrWatch).
export default async function (t){
  const K = t.K, FARB = K.get('FARB'), PLAN = K.get('PLAN'), STYR = K.get('STYR'); K.set('S', K.newState()); const S = K.get('S');
  const far = {x:9e6, z:9e6}, km = (dx, dz) => ({x:(far.x + dx) / 1000, y:(far.z + dz) / 1000});
  const sea = o => Object.assign({land:() => 0, coast:() => [1e9, 0], depth:() => 50, tide:() => 0, zc:() => 0, pocket:() => false, known:() => true}, o || {});
  // the search the tests give: a straight bane between the two ends (built as planBane's is), or none where `no` says so
  const bb = K.baneBoat('sjark', 8), calls = [];
  const find = no => async (a, z, ty, o) => { calls.push({a, z, o}); await null; if (no && no(a, z)) return {why:['ingen']};
    const B = K.baneBuild([[a.x * 1000, a.y * 1000, 0], [z.x * 1000, z.y * 1000, 0]], Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852}; };
  const plan = () => ({wps:[Object.assign(km(300, 0), {port:null, fish:0, leia:true}), Object.assign(km(600, 0), {port:null, fish:0}), Object.assign(km(900, 300), {port:null, fish:0, leia:true}), Object.assign(km(1200, 300), {port:null, fish:1})], idx:0, speed:8});
  const boatAt = () => { S.boat.pos = km(0, 0); S.boat.status = 'sailing'; S.boat.port = null; };
  FARB.w = sea();
  try {
    // ---- without the flag nothing is done ----
    PLAN.on = false; { const pl = plan(); S.plan = pl; boatAt(); t.eq(await K.styrPlan(pl, find()), false, 'uten flagget legges ingen bane i planen'); t.ok(!pl.b2 && !pl.b2w && pl.wps.length === 4, 'og planen står som den var'); }
    PLAN.on = true;
    // ---- the plan onto banes: one way to the point the player drew, one to the stop ----
    { const pl = plan(); S.plan = pl; boatAt(); calls.length = 0; const pr = K.styrPlan(pl, find());
      t.ok(pl.b2w && K.styrWait(pl), 'mens banene søkes, venter hun');
      t.eq(await pr, true, 'planen får baner'); t.ok(!pl.b2w && !K.styrWait(pl), 'og ventingen er over');
      t.eq(calls.length, 2, 'to veier søkes: til punktet spilleren tegnet, og til stoppet (rutas egne punkter er ikke mål)');
      t.ok(calls[0].o.end === false && calls[1].o.end === true, 'hun stopper ikke i et tegnet punkt, men i stoppet', calls.map(c => c.o.end));
      t.near(calls[0].a.x, km(0, 0).x, 1e-9, 'første vei går fra der hun er'); t.near(calls[1].a.x, km(600, 0).x, 1e-9, 'neste fra der den første endte');
      t.eq(pl.b2.legs.length, 2, 'planen har to baner'); const last = pl.wps[pl.wps.length - 1]; t.ok(last.fish === 1 && Math.abs(last.x - km(1200, 300).x) < 1e-6, 'stoppet står sist, som det var', last);
      t.ok(K.styrOn(pl) && K.baneLeg(pl) && K.baneOf(K.baneLeg(pl)), 'og banen der hun er, bygges igjen fra planen');
      t.ok(pl.wps.filter(w => !w.leia).length === 2 && pl.wps.filter(w => w.leia).every(w => w.bane), 'rutas egne punkter er byttet med banenes; punktet spilleren tegnet og stoppet står', pl.wps.length);
      // sailed by the minute step to the stop
      let min = 0; while (S.plan === pl && pl.idx < pl.wps.length && min < 200){ if (!K.baneSail(pl, S.boat, Infinity)) break; min++; }
      t.ok(min > 1 && min < 60, 'minuttsteget følger banene fram', min); }
    // ---- a way with no bane keeps the route it had ----
    { const pl = plan(); S.plan = pl; boatAt(); const ok = await K.styrPlan(pl, find((a, z) => Math.abs(z.x - km(600, 0).x) < 1e-9));
      t.eq(ok, true, 'én vei uten bane: planen får den andre'); t.eq(pl.b2.legs.length, 1, 'én bane');
      t.ok(pl.wps[0].leia && !pl.wps[0].bane && Math.abs(pl.wps[0].x - km(300, 0).x) < 1e-9 && !pl.wps[1].leia, 'veien uten bane har rutas punkter som før', pl.wps.slice(0, 2));
      t.eq(K.baneLeg(pl), null, 'og der seiler hun som før (ingen bane der hun er)'); }
    // ---- none at all ----
    { const pl = plan(); S.plan = pl; boatAt(); t.eq(await K.styrPlan(pl, find(() => true)), false, 'ingen vei har bane: planen står som den var'); t.ok(!pl.b2 && !pl.b2w && pl.wps.length === 4, 'uten bane og uten venting'); }
    // A shoal on the way is not evidence against the destination. Only the hull at the requested sea point counts.
    { const boat = K.planBoat('sjark', far.x, far.z), B = K.baneBuild([[far.x, far.z, 0], [far.x + 600, far.z, 0]], bb);
      const shallow = (hit = 'grunn', o = {}) => K.planShallowEnd(B, far.x + 600, far.z, boat, 0, {what:hit}, o);
      FARB.w = sea({depth:x => x < far.x + 599 ? 0 : 50});
      t.ok(shallow(), 'dypt i midten, men for grunt under hekken i siste kurs');
      t.ok(!shallow('grunn', {to:{}}) && !shallow('ukjent'), 'ingen avvisning av sjøpunkt ved havn eller ukjent kart');
      FARB.w = sea({depth:x => x < far.x + 500 ? 0 : 50});
      t.ok(!shallow(), 'grunne hundre meter tidligere er ikke grunn ved punktet');
      FARB.w = sea({known:() => false, depth:() => 0});
      t.ok(!shallow(), 'manglende kart ved målet gir ikke beskjed om grunt vann'); FARB.w = sea(); }
    const shallowEnd = async () => ({cause:'grunt', shallowEnd:true});
    { const pl = plan(); S.plan = pl; boatAt(); pl.full = true; S.draft = []; const before = S.log.length;
      await K.styrPlan(pl, (a, z, ty, o) => o.end ? shallowEnd() : find()(a, z, ty, o));
      t.ok(!S.plan && !pl.b2w && !pl.b2 && S.boat.status === 'idle' && S.boat.v === 0, 'siste sjøpunkt er utrygt, også første bane blir liggende');
      t.ok(S.draft.length === 4 && S.draft[3].fish === 1 && S.draftSpeed === 8 && S.draftFull, 'hele ruta med fiske og fart kan redigeres igjen');
      t.ok(S.log.slice(before).some(e => /grunt ved WP4/.test(e.no) && /shallow at WP4/.test(e.en)), 'dagboka forklarer stoppen på begge språk'); }
    { const pl = plan(); S.plan = pl; boatAt(); S.boat.status = 'unmooring'; S.boat.port = 'husoy'; S.boat.castUntil = S.t + 1;
      await K.styrPlan(pl, shallowEnd);
      t.ok(!S.plan && !S.boat.castUntil && S.boat.status === 'port' && S.boat.port === 'husoy', 'med fortøyningene på blir hun liggende i havna'); }
    { const pl = plan(); S.plan = pl; boatAt(); S.draft = []; await K.styrPlan(pl, find());
      await K.styrLeg(pl, K.baneLeg(pl), shallowEnd);
      t.ok(!S.plan && !pl.b2w && S.draft.length === 2 && S.draft[1].fish === 1 && S.draft.every(w => !w.bane), 'nytt søk gir de gjenværende målene tilbake uten banens hjelpepunkter'); }
    for (const why of ['grunt', 'ukjent', 'bru']){
      const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, async () => ({cause:why}));
      t.ok(S.plan === pl && !pl.b2w && !pl.b2, 'avvisningsgrunn alene endrer ikke styringen, ' + why); }
    { const pl = plan(); S.plan = pl; boatAt(); const p = K.styrPlan(pl, shallowEnd); pl.wps[1].x++;
      await p; t.ok(S.plan === pl && !pl.b2w, 'punkt flyttet under søket, uendret antall punkter, gammelt svar forkastes'); }
    { const pl = plan(); S.plan = pl; boatAt(); const p = K.styrPlan(pl, shallowEnd); S.t += STYR.hold + 1; K.styrWait(pl);
      await p; t.ok(S.plan === pl && !pl.b2w, 'gammelt svar etter ventefristen stopper ikke en båt i fart'); }
    { const pl = plan(); S.plan = pl; boatAt(); pl.ops = true; await K.styrPlan(pl, shallowEnd);
      t.ok(S.plan === pl, 'driftsplanen beholder sin egen rute'); }
    { const pl = plan(); S.plan = pl; boatAt(); pl.ops = true;
      await K.styrPlan(pl, (a, z, ty, o) => o.end ? shallowEnd() : find()(a, z, ty, o));
      t.ok(pl.b2 && pl.b2.legs.length === 1, 'en avvisning i driftsplanen beholder den andre banen'); }
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const g = K.baneLeg(pl);
      const p = K.styrLeg(pl, g, shallowEnd); pl.wps[g.i0 + g.n - 1].y++;
      await p; t.ok(S.plan === pl && !pl.b2w, 'endret mål under fornyet søk gir ingen stopp'); }
    { const pl = plan(); S.plan = pl; boatAt(); pl.wps[1].port = 'missing'; pl.wps[3].port = 'missing';
      await K.styrPlan(pl, shallowEnd); t.ok(S.plan === pl, 'havn uten kjent kaiplass regnes heller ikke som sjøpunkt'); }
    // A plotted route is all or nothing. A delay may invalidate an otherwise unchanged route.
    { const type = S.boat.type, plot = K.get('styrPlot'), check = K.get('styrClearG');
      boatAt(); S.boat.type = 'sjark'; S.plan = null;
      const verify = pl => K.get('farbRunA')(check(pl, S.boat, 12));
      const goals = [plan().wps[1], plan().wps[3]];
      calls.length = 0;
      const pl = await plot(goals, 8, 12, find());
      t.ok(pl && pl.b2.legs.length === 2 && pl.wps.at(-1).fish === 1 && !S.plan, 'begge veier klare i kartet før avgang, fisket beholdt');
      t.ok(calls.every(c => c.o.exact), 'samtlige etapper låses til de valgte punktene');
      const shifted = (a, z, ty, o) => find()(a, {...z, x:z.x + 0.012}, ty, o);
      t.ok(!await plot(goals, 8, 12, shifted), 'ingen tegning når slutten er forskjøvet med tolv meter');
      t.ok(calls[1].o.hour > calls[0].o.hour, 'andre etappe bruker senere tidevann');
      t.ok(await verify(pl), 'hele den viste ruta kan gå som planlagt');
      const saved = JSON.parse(JSON.stringify(pl));
      t.ok(await verify(saved), 'planlagt avgang kan kontrolleres etter lagring og lasting');
      saved.wps[0].x += 0.1;
      t.ok(!await verify(saved), 'et flyttet punkt med samme antall punkter avvises');
      S.boat.pos = km(100, 0);
      t.ok(!await verify(pl), 'ingen avgang fra ny posisjon etter drift');
      boatAt();
      FARB.w = sea({depth:x => x > far.x + 800 ? 0 : 50});
      t.ok(!await verify(pl), 'ny grunne på den siste etappen hindrer hele avgangen');
      const trips = S.stats.trips; pl.depAt = S.t + 60; S.plan = pl;
      t.ok(!K.depart() && !S.plan && S.draft.length === pl.wps.length && S.stats.trips === trips, 'avvist utsatt avgang returnerer ruta uten å telle turen');
      FARB.w = sea(); S.boat.type = type; S.draft = [];
      t.ok(!await plot(goals, 8, 12, find((a, z) => z.y === goals[1].y)), 'ingen delrute når andre etappe er stengt'); }
    // ---- the plot in two rounds (steg 142): what is found at once, and the search for a shorter one asked for afterwards; the ways plotted before are not searched for again ----
    { const type = S.boat.type, plot = K.get('styrPlot'), at = n => Object.assign(km(n, 0), {port:null, fish:1}), len = pl => Math.round(pl.b2.legs.reduce((s, g) => s + (O => (O.B || O).len)(K.baneOf(g)), 0));
      boatAt(); S.boat.type = 'sjark'; S.plan = null; FARB.w = sea(); let asked = [], shorter = 0, seen = [], stop = false;
      // (the first way goes round by a point 400 m to the side; the search left for later goes straight)
      const lay = (a, z, o, by) => { const B = K.baneBuild([[a.x * 1000, a.y * 1000, 0]].concat(by ? [[(a.x + z.x) * 500, (a.y + z.y) * 500 + by, 0]] : [], [[z.x * 1000, z.y * 1000, 0]]), Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852, Hmin:o.hour}; };
      const two = async (a, z, ty, o) => { asked.push(o.later); await null; if (!o.later) return lay(a, z, o, 0); return Object.assign(lay(a, z, o, 400), {more:async off => { shorter++; seen.push(off); if (stop) stop = 'nå'; return stop ? {why:['ingen']} : lay(a, z, o, 0); }}); };
      const had = new Map(), goals = [at(2000), at(4000)], how = {quick:true, had}; let pl = await plot(goals, 8, 12, two, how);
      t.ok(pl && len(pl) > 4100 && how.more && asked.join() === 'true,true' && shorter === 0, 'første runde: rutene som finnes med en gang, og at det er mer å lete etter', [pl && len(pl), how.more, asked, shorter]);
      const off = () => stop === 'nå', then = {had, off}; stop = true; t.eq(await plot(goals, 8, 12, two, then), null, 'et søk som ble stanset, gir ingen rute'); t.ok(seen[0] === off && shorter === 1 && [...had.values()].every(h => h.R.more), 'og det huskes ikke som svaret', [shorter]);
      { const H = new Map(), one = [at(2000)]; await plot(one, 8, 12, two, {quick:true, had:H}); stop = true; t.ok(await plot(one, 8, 12, two, {had:H, off}) === null && [...H.values()][0].R.more, 'heller ikke når det var det siste stoppet'); }
      stop = false; asked = []; shorter = 0; pl = await plot(goals, 8, 12, two, {had}); t.ok(pl && Math.abs(len(pl) - 4000) < 2 && shorter === 2 && !asked.length, 'andre runde: bare det som var igjen, for hvert av stoppene', [pl && len(pl), shorter, asked]);
      // a stop more: its own way alone, and nothing left of the others
      const again = {quick:true, had}; shorter = 0; pl = await plot([...goals, at(6000)], 8, 12, two, again); t.ok(pl && pl.b2.legs.length === 3 && asked.join() === 'true' && shorter === 0 && again.more, 'ett stopp til: bare det søkes', [asked, shorter]);
      asked = []; await plot(goals, 8, 12 + STYR.had[1] + 0.1, two, {quick:true, had}); t.eq(asked.length, 2, 'er tiden gått, søkes alle på nytt'); asked = []; { const v0 = K.get('BOAT').vmax; K.get('BOAT').vmax = v0 + 1; try { await plot(goals, 8, 12 + STYR.had[1] + 0.1, two, {quick:true, had}); } finally { K.get('BOAT').vmax = v0; } } t.eq(asked.length, 2, 'og med en annen fart');
      for (let n = 0; n < STYR.had[0] + 3; n++) await plot([at(1000 + n * 50)], 8, 12, two, {quick:true, had}); t.eq(had.size, STYR.had[0], 'og bare de siste huskes');
      // a way whose search finds none shorter is not searched for again; and asked for whole, as at «Kast loss» and under way, it is one round
      { const H = new Map(); let n = 0; const same = async (a, z, ty, o) => { const R = lay(a, z, o, 0); R.more = async () => { n++; return R; }; return R; }, h1 = {had:H}, h2 = {quick:true, had:H}; await plot([at(2000)], 8, 12, same, h1); await plot([at(2000)], 8, 12, same, h2); t.ok(n === 1 && !h2.more, 'finnes ingen kortere, letes det bare én gang', [n, h2.more]); }
      // ---- the first look at a plot does not sweep again what was just swept; the whole of it does, and at a lower tide it does as well ----
      { const clearG = K.get('styrClearG'), T = K.VESSELS.sjark.draft, go = (p, fresh, h = 12) => K.get('farbRunA')(clearG(p, S.boat, h, fresh)), shoal = (d, tide = 0) => sea({depth:x => x > far.x + 900 && x < far.x + 1100 ? d : 50, tide:() => tide}); boatAt(); FARB.w = sea();
        pl = await plot([at(2000)], 8, 12, find(), {}); const none = await plot([at(2000)], 8, 12, async (a, z, ty, o) => { const R = lay(a, z, o, 0); delete R.Hmin; return R; }, {}), known = await plot([at(2000)], 8, 12, async (a, z, ty, o) => lay(a, z, o, 0), {});
        t.ok(await go(known, true) && await go(known, false), 'åpent vann: begge sier ja'); FARB.w = shoal(0); t.ok(await go(known, true) && !await go(known, false), 'bare hele kontrollen, den ved «Kast loss», sveiper det som nettopp er sveipt'); t.ok(!await go(none, true) && !await go(JSON.parse(JSON.stringify(known)), true), 'er det ikke kjent hva den ble sveipt med, eller er den lest fra lagringen, sveipes alt');
        FARB.w = shoal(0, -0.2); t.ok(!await go(known, true), 'står vannet lavere enn da, sveipes den igjen'); FARB.w = shoal(0, -0.05); t.ok(await go(known, true), 'men ikke for noen centimeter');
        // (a centimetre less than was asked for when it was laid: the sweep's own rounding, not a new shoal. Knarrlagsund, 29.12.2026: shown and then refused at the quay)
        const e0 = STYR.eps; let lo = T, hi = T + 3; STYR.eps = 0; try { for (let n = 0; n < 12; n++){ const m = (lo + hi) / 2; FARB.w = shoal(m); if (await go(known, false)) hi = m; else lo = m; } } finally { STYR.eps = e0; }
        t.ok(hi > T + K.get('FARB').keel - 0.05 && hi < T + 1.5, 'det vannet hun trenger med marginen', [hi, T]); FARB.w = shoal(hi - 0.01); t.ok(await go(known, false), 'mangler det en centimeter, går hun'); FARB.w = shoal(hi - 0.05); t.ok(!await go(known, false), 'mangler det fem, går hun ikke'); }
      // ---- a departure set for later: nobody fetches the map then. What is in is swept, and her own surroundings always; what is not was checked when the way was plotted ----
      { const go = (p, due) => K.get('farbRunA')(K.get('styrClearG')(p, S.boat, 12, false, due)), shoal = x0 => x => x > far.x + x0 && x < far.x + x0 + 200 ? 0 : 50, near = K.HLED.swept; boatAt(); FARB.w = sea(); const p = await plot([at(8000)], 8, 12, find(), {});
        FARB.w = sea({known:x => x < far.x + 5000}); t.ok(await go(p, true), 'utsatt avgang der kartet lenger ute ikke er inne: hun går'); t.ok(!await go(p, false), 'spilleren som kaster loss nå, får kartet hentet først (styrNeed): uten det er svaret nei'); FARB.w = sea(); t.ok(await go(p, false), 'og med det går hun');
        FARB.w = sea({depth:shoal(3000), known:x => x < far.x + 5000}); t.ok(!await go(p, true), 'men en ny grunne der kartet er inne, stanser henne'); FARB.w = sea({depth:shoal(near / 2), known:() => false}); t.ok(!await go(p, true), 'og en rett utenfor kaia, om kartet er inne eller ikke');
        // the same bane asked twice with a memory, the first time without its middle: what was left out is not remembered as swept
        const B = K.baneOf(p.b2.legs[0]), bn = B.B || B, boat = K.get('planBoat')('sjark', bn.P[0].ax, bn.P[0].az), opt = K.get('planSweepOpt')(boat, 0, 0, null, null), memo = new Map(), sw = part => K.get('farbRunA')(K.get('baneFriG')(bn, boat, 12, Object.assign({}, opt, {part}), memo)); FARB.w = sea({depth:shoal(3000)});
        t.ok(!await sw([[0, 500]]) && (await sw([[0, bn.len]]) || {}).what === 'grunn', 'det som ble hoppet over i ett sveip, er ikke husket som sett'); FARB.w = sea(); await sw([[0, bn.len]]); FARB.w = sea({depth:shoal(3000)}); t.ok(!await sw([[0, bn.len]]), 'det som er sveipt, er det');
        // a boat that planes: nothing at 10 m/s, 40 cm at 6, so slowed down for something farther on she sits deeper over the shallow before it. The same bane, built again with a slow place at 460 m, and the same memory
        { const fast = K.baneBoat('juksebat', 30), Bt = K.get('planBoat')('juksebat', far.x, far.z), sits = v => v > 8 ? 0 : v > 1.6 ? 0.4 : 0, need = Bt.T + K.get('FARB').keel, free = (P, memo, at = 0) => K.get('farbRunA')(K.get('baneFriG')(P, Bt, 12, {m:2, keel:K.get('planKeel')(), sqV:sits, squat:0, part:at ? [[at - 1, at + 1]] : null}, memo)), lay = slow => K.baneBuild([[far.x, far.z, 0, 0], [far.x + 400, far.z, 0, 0], [far.x + 460, far.z, 0, 0], [far.x + 520, far.z, 0, slow], [far.x + 1200, far.z, 0, 0]], fast), V = K.get('baneV');
          FARB.w = sea({depth:x => x > far.x + 435 && x < far.x + 445 ? need + 0.2 : 50}); const B1 = lay(0), B2 = lay(1.5), kept = new Map(); t.ok(V(B1, 440) > 8 && V(B2, 440) < 8 && V(B2, 440) > 1.6, 'hun planer over grunna, og gjør det ikke når hun skal sakne etter den', [V(B1, 440), V(B2, 440)]);
          t.ok(!await free(B1, kept) && (await free(B2, kept) || {}).what === 'grunn', 'grunna som var fri i full fart, sees på igjen når hun går saktere over den'); t.ok(!await free(B1, kept), 'og i full fart er den fri fortsatt');
          // (the most she sits at the speeds she has on the part, not at the highest of them; and for one to be joined to others, at those a step of the speed's places from hers as well)
          const J = K.get('planJoined')(v => { asks.push(v); return sits(v); }, fast), asks = []; const j = J(8.2); t.ok(j === 0.4 && asks.some(v => v < 8.2) && asks.some(v => v > 8.2) && J(1.5) === 0 && J(12) === 0, 'en del som skal skjøtes inn, holder også ett fartssteg til hver side', [j, asks]); } }
      FARB.w = sea(); S.boat.type = type; S.draft = []; boatAt(); }
    // ---- a way over the net of fairways (steg 144): kept in the save with what the cast-off needs, and swept at its two ends only ----
    { const type = S.boat.type, plot = K.get('styrPlot'), clearG = K.get('styrClearG'), ver = K.get('hledVer')(), verify = (pl, h = 12) => K.get('farbRunA')(clearG(pl, S.boat, h)), over = v => async (a, z, ty, o) => { const R = await find()(a, z, ty, o); R.bane.net = {s0:400, s1:2600, v}; return R; };
      boatAt(); S.boat.type = 'sjark'; S.plan = null; FARB.w = sea();
      const goal = [Object.assign(km(3000, 0), {port:null, fish:1})], pl = await plot(goal, 8, 12, over(ver)), T = K.VESSELS.sjark.draft;
      t.eq(JSON.stringify(pl && pl.b2.legs[0].net), JSON.stringify({s0:400, s1:2600, v:ver}), 'ruta over nettet har med hvor nettets del går, og hvilken utgave');
      // (the whole save, as the game writes and reads it: S.plan is in it)
      S.plan = pl; const back = JSON.parse(JSON.stringify(S)).plan; S.plan = null; t.eq(JSON.stringify(back), JSON.stringify(pl), 'lagret og lest tilbake er planen den samme');
      t.ok(await verify(back), 'og hun kan kaste loss på den');
      { S.plan = back; { const g = K.baneLeg(back), O = g && K.baneOf(g), B = O && (O.B || O); t.near(B ? B.len : 0, 3000, 1, 'styringen bygger banen av den'); } let min = 0; while (S.plan === back && back.idx < back.wps.length && min < 200){ if (!K.baneSail(back, S.boat, Infinity)) break; min++; } t.ok(min > 5 && min < 60, 'og seiler den fram', min); S.plan = null; boatAt(); }
      { const old = await plot(goal, 8, 12, over('en eldre utgave')); t.ok(old && !await verify(JSON.parse(JSON.stringify(old))), 'lagt på en annen utgave av nettet: hun kaster ikke loss, ruta må søkes på nytt'); }
      { const none = JSON.parse(JSON.stringify(pl)); delete none.b2.legs[0].net; t.ok(await verify(none), 'en plan lagret før steg 144, uten feltet, sveipes hel som før'); FARB.w = sea({depth:x => x > far.x + 1400 && x < far.x + 1500 ? 0 : 50}); t.ok(!await verify(none), 'og stanses av en grunne midt på'); t.ok(await verify(pl), 'mens nettets del er sveipt da nettet ble laget, og ikke igjen'); }
      FARB.w = sea({depth:x => x > far.x + 150 && x < far.x + 250 ? 0 : 50}); t.ok(!await verify(pl), 'en grunne på vei ut til nettet hindrer avgangen');
      FARB.w = sea({depth:x => x > far.x + 2800 ? 0 : 50}); t.ok(!await verify(pl), 'og en på vei inn fra det, ved den fjerne enden');
      // (the same centimetre there as where she starts: Granvin to Bergen was shown and taken away again for want of a tenth of a millimetre, 29.12.2026)
      { const e0 = STYR.eps, bar = d => sea({depth:x => x > far.x + 2750 && x < far.x + 2800 ? d : 50}); let lo = T, hi = T + 3; STYR.eps = 0; try { for (let n = 0; n < 12; n++){ const m = (lo + hi) / 2; FARB.w = bar(m); if (await verify(pl)) hi = m; else lo = m; } } finally { STYR.eps = e0; }
        FARB.w = bar(hi - 0.01); t.ok(await verify(pl), 'mangler det en centimeter i den fjerne enden, går hun'); FARB.w = bar(hi - 0.05); t.ok(!await verify(pl), 'mangler det fem der, går hun ikke', [hi, T]); }
      FARB.w = sea({land:x => x > far.x + 2900 ? 1 : 0, coast:x => [Math.max(0, far.x + 2900 - x), 0]}); t.ok(!await verify(pl), 'land der også');
      // the tide at the far end is that of the hour she comes there, not of the hour she leaves: a sill she has water over at high tide alone. The tide
      // turns once in 24 h here; low from 20 to 32
      const sill = {depth:x => x > far.x + 2800 ? T + 0.8 : 50, tide:h => { const u = ((h % 24) + 24) % 24; return u >= 8 && u < 20 ? 2 : -1; }};
      FARB.w = sea(sill); t.ok(await verify(pl, 12), 'en terskel ved målet med flo når hun kommer: hun går'); t.ok(!await verify(pl, 21), 'den samme avgangen utsatt til det er fjære: hun blir liggende');
      FARB.w = sea({...sill, known:x => x < far.x + 2000}); t.ok(await verify(pl, 21), 'er kartet der ikke lastet, avgjøres det ikke ved kaia: vakta ser på det underveis');
      FARB.w = sea(); S.boat.type = type; S.draft = []; }
    // ---- the plan changed while the search was at it ----
    { const pl = plan(); S.plan = pl; boatAt(); const pr = K.styrPlan(pl, find()); pl.wps.push(Object.assign(km(1500, 300), {port:null, fish:0})); t.eq(await pr, false, 'en plan som ble endret mens søket gikk, røres ikke'); t.ok(!pl.b2 && !pl.b2w && pl.wps.length === 5, 'den er som spilleren gjorde den'); }
    { const pl = plan(); S.plan = pl; boatAt(); const pr = K.styrPlan(pl, find()); S.plan = null; t.eq(await pr, false, 'og en plan som ble forkastet, heller ikke'); t.ok(!pl.b2, 'ingen bane lagt i den'); }
    // ---- the wait ends by itself ----
    { const pl = plan(), PEND = K.get('STYR_PENDING'); S.plan = pl; pl.b2w = {id:STYR.job, t:S.t}; PEND.set(pl.b2w, {pl, ms:Date.now()}); t.ok(K.styrWait(pl), 'hun venter på søket denne siden startet');
      S.t += STYR.hold + 1; t.ok(!K.styrWait(pl) && !pl.b2w, 'men ikke lenger enn ' + STYR.hold + ' spillminutter: da seiler hun som før');
      pl.b2w = {id:STYR.job, t:S.t}; t.ok(!K.styrWait(pl) && !pl.b2w, 'og en plan lagret mens den ventet (ingen søker for den etter lasting), venter ikke'); }
    // ---- one way found again from where she is ----
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const g = K.baneLeg(pl), n1 = pl.b2.legs.find(q => q !== g).n; S.boat.pos = km(40, 80);
      t.eq(await K.styrLeg(pl, g, find()), true, 'veien hun er på, søkes igjen fra der hun er'); const g2 = K.baneLeg(pl);
      t.ok(g2 && g2 !== g && Math.abs(g2.q[0][0] - (far.x + 40)) < 0.01 && Math.abs(g2.q[0][1] - (far.z + 80)) < 0.01, 'den nye banen starter der hun er', g2 && g2.q[0]);
      t.ok(pl.b2.legs.length === 2 && pl.b2.legs.some(q => q !== g2 && q.n === n1) && K.baneOf(pl.b2.legs.find(q => q !== g2)), 'og den andre veien står', pl.b2.legs.map(q => [q.i0, q.n])); }
    // A plotted leg must be checked from the boat's position after fishing, even inside the old snap radius.
    { const b = S.boat, ty = b.type, old = K.get('planBane'), gc = K.groundCheck;
      const field = async delta => {
        boatAt(); b.type = 'sjark'; S.plan = null;
        const pl = S.plan = await K.get('styrPlot')([{...km(600, 0), fish:1}, {...km(1200, 0), fish:2}, km(1400, 0)], 8, 12, find());
        pl.idx = pl.b2.legs[1].i0; b.pos = km(600, delta); b.v = 0;
        return pl;
      };
      const advance = (pl, live) => live ? K.styrTick(b, {X:b.pos.x*1000, Y:b.pos.y*1000, u:0, v:0, r:0}, 0.25) : K.baneSail(pl, b, Infinity);
      try {
        K.set('groundCheck', () => null);
        for (const live of [false,true]) for (const delta of [12,80]){
          const pl = await field(delta), g = K.baneLeg(pl), tail = pl.b2.legs.at(-1), p = {...b.pos};
          K.set('planBane', find());
          const desc = (live ? 'sanntid' : 'bakgrunn') + ', ' + delta + ' m';
          t.ok(advance(pl, live) && pl.b2w && b.pos.x === p.x && b.pos.y === p.y && !b.v, 'venter der fisket sluttet, ' + desc);
          t.ok(K.styrWaiting?.(), 'innhenting gir søket tid til å svare, ' + desc);
          await STYR.q; await null;
          const next = K.baneLeg(pl);
          t.ok(next && next !== g && Math.abs(next.q[0][1] - p.y*1000) < 0.02 && !pl.b2w, 'ny bane fra faktisk posisjon, ' + desc);
          t.ok(next && pl.wps[next.i0 + next.n - 1].fish === 2 && pl.b2.legs.includes(tail) && tail.i0 === next.i0 + next.n,
            'neste fiske og siste etappe beholdes, ' + desc);
        }
        const pl = await field(80), g = K.baneLeg(pl), pos = {...b.pos};
        K.set('planBane', find(() => true));
        for (let i = 0; i < 2; i++){ advance(pl, true); await STYR.q; await null; }
        t.ok(advance(pl, true) && !S.plan && b.status === 'idle' && !b.v && b.pos.y === pos.y && pl.b2.legs.includes(g),
          'to avslag etter avdrift stopper båten uten å seile ukontrollerte punkt');
        t.ok(S.draft.length === 2 && S.draft[0].fish === 2 && !S.draft.some(w => w.bane), 'bare gjenværende mål i plotteren');
        const other = await field(12), original = K.baneLeg(other);
        const pending = K.styrLeg(other, original, find()); b.pos = km(600, 100);
        t.ok(!await pending && K.baneLeg(other) === original, 'et søk fra gammel posisjon kan ikke sette båten tilbake');
        const still = await field(0);
        t.ok(advance(still, false) && !still.b2w && still.b2.s > 0, 'ingen ny beregning uten avdrift');
      } finally { b.type = ty; S.plan = null; K.set('planBane', old); K.set('groundCheck', gc); }
    }
    // The offline minute may cover the whole obstruction in one step. Use the real hull geometry with a
    // stationary vessel that was absent at plot time, then clear it without editing the route.
    { const type = S.boat.type, old = K.get('farbBoats'), gc = K.groundCheck, world = FARB.w;
      try {
        S.boat.type = 'sjark'; FARB.w = null; K.set('groundCheck', () => null);
        let traffic = []; K.set('farbBoats', () => traffic);
        const start = async metres => {
          boatAt(); S.plan = null;
          return S.plan = await K.get('styrPlot')([{...km(metres, 0), port:null, fish:0}], 8, 12, find());
        };
        const next = pl => { S.t++; K.baneSail(pl, S.boat, Infinity); };
        const ship = x => ({t:1, x:far.x+x, z:far.z, l:5, w:2, ux:0, uz:1});
        const pl = await start(600), g = K.baneLeg(pl), log0 = S.log.length;
        // (one that has come to lie in the way in, within a length and a half of the berth but clear of it, stops her there; one right beside the berth does not, steg 146)
        { const B = K.baneOf(g).B, boat = K.farbBoat('sjark'), pq = {b2:{plot:null}, wps:[{port:'x'}]}, gq = {q:g.q, i0:0, n:1}, see = (dx, dz) => { traffic = [{t:1, x:far.x + 600 + dx, z:far.z + dz, l:3, w:1, ux:1, uz:0}]; return K.styrTraffic(pq, gq, B, boat, 500, B.len); };
          const inn = see(-11, 0), ved = see(0, boat.B / 2 + 1.2); traffic = []; t.ok(inn && inn.s < B.len - 11 && !ved, 'et fartøy i veien like utenfor kaiplassen stopper henne, og ikke et som ligger ved siden av den', [inn && inn.s, ved && ved.s, B.len]); }
        traffic = [ship(70)]; next(pl);
        const s = pl.b2.s, idx = pl.idx;
        t.ok(s > 0 && s < 60 && S.boat.v === 0, 'minuttsteget stopper før fartøyet midt i steget', s);
        next(pl); next(pl);
        t.ok(S.plan === pl && K.baneLeg(pl) === g && pl.idx === idx && pl.b2.s === s && S.boat.v === 0,
          'båten venter på samme sted uten å passere rutepunkter');
        t.eq(S.log.slice(log0).filter(e => /fartøy ligger i veien/.test(e.no)).length, 1, 'én beskjed mens båten venter');
        traffic = []; next(pl);
        t.ok(K.baneLeg(pl) === g && pl.b2.s > s && S.boat.v > 0, 'bakgrunnsseilas fortsetter når fartøyet er borte');
        const end = await start(35);
        traffic = [ship(35)]; next(end);
        t.ok(S.plan === end && end.b2.s < 35 && S.boat.v === 0, 'et sperret sjøpunkt kan ikke nås i ett minutt');
        traffic = []; next(end);
        t.ok(Math.abs(S.boat.pos.x - km(35, 0).x) < 1e-6, 'kommer frem når sjøpunktet er ledig');
        const buoy = await start(600);
        traffic = [{t:0, x:far.x+10, z:far.z, r:4}]; next(buoy);
        t.ok(buoy.b2.s === 0 && S.boat.v === 0, 'venter også ved svingområdet til en bøyefortøyd båt');
        traffic = [{...ship(80), z:far.z+30}]; next(buoy);
        t.ok(buoy.b2.s > 90 && S.boat.v > 0, 'går forbi et fartøy godt utenfor banen', buoy.b2.s);
        // A ferry of 64 m that has come to her quay beside the player's berth, over the way in: her middle is 40 m from the berth, more than the 1.3 lengths
        // the planner lets a vessel at the berth be by (planSkip), so the watch must not let her by for how far she reaches either (Dønna utstyrsbutikk
        // with the 21 m boat, 31.12.2026: sailed through the ferry). One whose middle is within it is the berth's own, for both of them.
        { S.boat.type = 'kyst21'; const boat = K.farbBoat('kyst21'), q = [[far.x, far.z], [far.x + 300, far.z]], leg = {i0:0, n:1, sea:true, q}, B = {len:300}, at0 = K.get('baneAt'), p2 = {b2:{plot:{}}, wps:[{port:'donna'}]}, own = K.get('BANE').own * boat.L;
          const ferry = (x, z) => ({t:1, x:far.x + x, z:far.z + z, l:32, w:6, ux:1, uz:0}), look = () => K.styrTraffic(p2, leg, B, boat, 100, 300), skip = o => K.planSkip({what:'båt', id:'f', x:o.x, z:o.z, R:Math.hypot(o.l, o.w), box:[1, 0, o.l, o.w]}, o.x, o.z, q[0], q[1], own, boat.L, null);
          K.set('baneAt', (b, u) => ({X:far.x + u, Z:far.z, psi:Math.PI / 2}));
          try { traffic = [ferry(260, 0)]; t.ok(!skip(traffic[0]) && !!look(), 'en ferje som ligger over veien inn til kaia, 40 m fra plassen hennes, stopper henne', [own, look()]);
            traffic = [ferry(290, 3)]; t.ok(skip(traffic[0]) && !look(), 'og en som ligger i selve plassen, regnes likt av planleggeren og vakta'); }
          finally { K.set('baneAt', at0); S.boat.type = 'sjark'; } }
        // A persistent obstruction mid-leg calls for a checked alternative. A failed search
        // must not hold the catch-up clock indefinitely or issue a search every minute.
        const orig = K.get('planBane'), blocked = await start(600), leg = K.baneLeg(blocked);
        let searches = 0;
        try {
          K.set('planBane', async () => { searches++; return null; });
          traffic = [ship(100)];
          for (let i = 0; i < 15; i++){ next(blocked); await STYR.q; await null; }
          t.eq(searches, 1, 'ett søk etter omvei ved vedvarende sperring i bakgrunnen');
          t.ok(K.baneLeg(blocked) === leg && S.boat.v === 0 && !blocked.b2w, 'venter trygt etter avvist omvei');
          traffic = []; next(blocked);
          t.ok(blocked.b2.s > 100, 'fortsetter når den langvarige sperringen er borte');
        } finally { K.set('planBane', orig); }
      } finally { K.set('farbBoats', old); K.set('groundCheck', gc); FARB.w = world; S.boat.type = type; S.plan = null; }
    }
    // ---- the watch: she gives way on the bane, by where it takes the two of them, the same in the tick and in the minute step (22.12.2026) ----
    // (east along the bane, 600 m at 8 knots; starboard is south, z growing. Till now the look-out's verdict alone gave 40 %, in the tick only)
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const SJV = K.get('SJV'), G = K.styrMem(pl), d = {u:3, v:0, r:0, psi:0, X:far.x, Y:far.z}, own0 = SJV.own, np0 = K.npcStates, ih0 = K.inHarbour;
      K.set('sjvFresh', () => {}); K.set('sjvCapV', () => 1e9); K.set('sjvFogCapV', () => 1e9); K.set('inHarbour', () => false); const gs0 = K.gridScale; K.set('gridScale', () => 1);   // (the test's sea lies far outside the grid, where its scale is 1.97)
      let list = []; K.set('npcStates', () => list); SJV.own = null;
      const g = K.baneLeg(pl), B = K.baneOf(g).B, vc = K.baneCap(pl, B, 0), ship = (dx, dz, hd, v, o = {}) => ({id:'x' + dx, name:'Prøve', p:{x:(far.x + dx) / 1000, y:(far.z + dz) / 1000}, hd, cog:hd, v, cls:'pow', L:12, B:4, ...o});
      const look = (...n) => { list = n; G.t = -1; return K.styrWatch(pl, S.boat, d); }, near = (n, f) => K.styrPass(B, 0, f, vc, n, 1).d, lim = K.colregLim(S.boat.L || 10, 12);
      let o = look(); t.ok(!o.hold && o.v > 1e8 && o.f === 1, 'ingen å vike for: banens egen fart', o);
      const cross = ship(265, 300, 0, 8); o = look(cross);
      t.ok(near(cross, 1) < 40 && !o.hold && o.f < 1 && near(cross, o.f) >= 0.9 * lim, 'et fartøy kryssende fra styrbord: hun slakker nok til å gå klar, og blir på banen', [o.f, near(cross, 1), near(cross, o.f), lim]);
      SJV.own = {t1:null, harb:false}; o = look(); t.ok(!o.hold && o.v > 1e8 && o.f === 1, 'utkikkens dom alene tar ikke farten av henne: det gjelder bare med spillet åpent', o); SJV.own = null;
      const port = ship(300, -420, Math.PI, 8); o = look(port); t.ok(near(port, 1) < 0.9 * lim && o.f === 1, 'fra babord holder hun farten: den andre viker (regel 15 og 17)', [o.f, near(port, 1)]);
      const run = ship(265, -300, Math.PI, 8); o = look(run); t.ok(near(run, 1) < 25 && o.f < 1 && near(run, o.f) > near(run, 1) + 20, 'men går den andre rett i henne, tar hun av farten likevel (regel 17 b)', [o.f, near(run, 1), near(run, o.f)]);
      const still = ship(300, 60, 0, 0.6); o = look(still); t.ok(near(still, 1) < 0.9 * lim && o.f === 1, 'et fartøy som ligger og fisker ved banen: lavere fart gir ikke mer avstand, så hun holder den', [o.f, near(still, 1)]);
      const past = ship(900, 0, -Math.PI / 2, 2), R = K.colregSit({p:S.boat.pos, hd:Math.PI / 2, cog:Math.PI / 2, v:8, L:10, cls:'pow'}, past, {});
      o = look(past); t.ok(R.risk && o.f === 1, 'en møtende forbi enden av banen: på rett kurs er det fare, langs banen kommer hun aldri dit', [o.f, R.cpa]);
      // a ferry on her way in to her quay, 60 m to the side of the bane, slows down for it: she is there in three minutes, and never crosses
      const inn = ship(60, 150, 0, 8, {L:40, dock:{x:(far.x + 60) / 1000, y:(far.z + 60) / 1000, t:180 / 3600}}); o = look(inn);
      t.ok(near(inn, 1) > 55 && o.f === 1, 'ei ferje som legger til ved siden av banen, regnes fram til kaia si, ikke forbi den: hun holder farten', [o.f, near(inn, 1)]);
      const gone = ship(300, 300, 0, 8, {dock:{x:(far.x + 300) / 1000, y:(far.z - 9000) / 1000, t:2}}); t.ok(look(gone).f < 1, 'men en som skal til en kai langt unna, krysser som før', near(gone, 1));
      // a long ferry crossing slowly right ahead, from starboard: neither 70 nor 40 % takes her clear of it, lying still does
      const slow = ship(100, 60, 0, 2.5, {L:64}); o = look(slow); t.ok([1, 0.7, 0.4].every(f => near(slow, f) < 37 + 15) && near(slow, 0) > Math.max(near(slow, 1), near(slow, 0.7), near(slow, 0.4)) + 5 && o.hold, 'hjelper ikke lavere fart mot ei stor, sakte ferje tett foran, stopper hun (regel 8 e)', [o, [1, 0.7, 0.4, 0].map(f => near(slow, f))]);
      // the same minute in both engines
      const y = pl.b2; list = [cross]; G.t = -1; y.s = 0; const da = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z}; for (let k = 0; k < 240; k++) K.baneTick(pl, S.boat, da, 0.25, {f:K.styrGive(pl, g, B, S.boat, y.s)}); const sT = y.s;
      const pl2 = plan(); S.plan = pl2; boatAt(); await K.styrPlan(pl2, find()); const gc0 = K.groundCheck; K.set('groundCheck', () => null); G.t = -1; K.baneSail(pl2, S.boat, Infinity); const sB = pl2.b2.s; list = []; G.t = -1;
      const pl3 = plan(); S.plan = pl3; boatAt(); await K.styrPlan(pl3, find()); K.baneSail(pl3, S.boat, Infinity); K.set('groundCheck', gc0);
      t.ok(Math.abs(sT - sB) < 3 && sB < 0.8 * pl3.b2.s, 'samme vikeplikt i sanntid og når spillet er lukket', [sT, sB, pl3.b2.s]);
      // and by the same clock: the minute step carries the minute that has gone (step counts S.t up first), so it must see the traffic as it
      // was when that minute began, as the tick did (22.12.2026: a minute late, and the skiff to Botnhamn gave way in one engine only)
      { const gc = K.groundCheck, T0 = S.t; K.set('groundCheck', () => null); const move = x0 => H => { const t = (H * 60 - T0) * 60; return [{...ship(x0, 420, 0, 5), p:{x:(far.x + x0) / 1000, y:(far.z + 420 - 5 * 0.514444 * t) / 1000}}]; };
        const run = async (eng, x0) => { S.t = T0; const p = plan(); S.plan = p; boatAt(); await K.styrPlan(p, find()); K.set('npcStates', move(x0)); const at = [], g = K.baneLeg(p), BB = K.baneOf(g).B, d = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z};
          for (let m = 0; m < 4; m++){ if (eng === 'tick'){ for (let k = 0; k < 240; k++) K.baneTick(p, S.boat, d, 0.25, {f:K.styrGive(p, g, BB, S.boat, p.b2.s)}); S.t++; } else { S.t++; K.baneSail(p, S.boat, Infinity); } at.push(Math.round(p.b2.s)); } return at; };
        const A = [], M = []; for (const x0 of [330, 420, 520]){ A.push(await run('tick', x0)); M.push(await run('minutt', x0)); }
        t.ok(A.every((q, i) => q.every((v, k) => Math.abs(v - M[i][k]) <= 10)) && A[2][1] < A[0][1] - 200, 'samme minutt ser begge samme trafikk, og hun er på samme sted minutt for minutt, også over et punkt på ruta', [A, M]);
        K.set('npcStates', () => list); K.set('groundCheck', gc); S.t = T0; S.plan = pl; }
      // in a harbour she may stop, and never longer than a manoeuvre lasts
      S.plan = pl; boatAt(); y.s = 0; y.i = pl.idx; K.set('inHarbour', () => true); const ferry = ship(110, 90, 0, 3, {L:20, id:'ferje'}); o = look(ferry);
      t.ok(near(ferry, 0.4) < near(ferry, 0) && o.hold, 'i havn ligger hun stille til ferja har gått forbi foran henne', [o, near(ferry, 1), near(ferry, 0.4), near(ferry, 0)]);
      G.on.set('ferje', {t0:S.t - 16, t:S.t - 1, give:'a'}); list = [ferry]; G.t = -1; o = K.styrWatch(pl, S.boat, d); t.ok(!o.hold && o.f === 1, 'men ikke lenger enn et kvarter for den samme', o); G.on.clear();
      // a ferry lying at her quay beside the bane, who by the timetable leaves it in two minutes, right across the bane: she gives way
      // before the ferry moves, and not to one who stays, or to one who goes the other way
      { const T0 = S.t, quay = (x, z, dep, vz, id = 'j1.0') => H => { const k = H * 60 - T0, u = Math.max(0, k - dep) * 60; return [{id, name:'MF Prøve', type:'ferry', cls:k >= dep ? 'pow' : 'moor', p:{x:(far.x + x) / 1000, y:(far.z + z + vz * u) / 1000}, hd:vz < 0 ? 0 : Math.PI, v:k >= dep ? Math.abs(vz) / 0.514444 : 0, L:64, B:13}]; };
        const go = fn => { K.set('npcStates', (H, only) => fn(H).filter(n => !only || n.id === only)); G.t = -1; G.on.clear(); G.lv.clear(); const f = []; for (let k = 0; k < 8; k++){ S.t = T0 + k; f.push(K.styrGive(pl, g, B, S.boat, 0)); } S.t = T0; return f; };
        const a = go(quay(490, -75, 2, 3.5)), b = go(quay(490, -75, 1e9, 3.5)), c = go(quay(490, -75, 2, -3.5));
        t.ok(a[0] < 1 && a[7] === 1, 'ei ferje ved kai som om to minutter går rett i veien hennes: hun viker alt før ferja går, og tar opp farten når den er borte', a);
        t.ok(b.every(f => f === 1) && c.every(f => f === 1), 'men ikke for ei som blir liggende, eller som går en annen vei', [b, c]);
        // one who leaves her quay across the bane and then goes along it past where she waits (Gutvik, the bench 02.01.2027): between the middles there are metres as few where she lies still as where
        // the two meet, but the hulls touch only there. Played minute by minute as she is told, the water between the hulls
        { const way = W => H => { const V = W.v || 3.5; let u = Math.max(0, H * 60 - T0 - W.dep) * 60 * V, k = 0; const P = W.P; while (k < P.length - 2 && u > Math.hypot(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1])){ u -= Math.hypot(P[k + 1][0] - P[k][0], P[k + 1][1] - P[k][1]); k++; } const dx = P[k + 1][0] - P[k][0], dz = P[k + 1][1] - P[k][1], l = Math.hypot(dx, dz), on = H * 60 - T0 >= W.dep; return [{id:'j2.0', name:'MF Prøve', type:'ferry', cls:on ? 'pow' : 'moor', p:{x:(far.x + P[k][0] + dx / l * u) / 1000, y:(far.z + P[k][1] + dz / l * u) / 1000}, hd:Math.atan2(dx, -dz), cog:Math.atan2(dx, -dz), v:on ? V / 0.514444 : 0, L:W.L || 64, B:W.B || 13}]; };
          const sail = W => { const fn = way(W), me = K.farbBoat(S.boat.type); K.set('npcStates', (H, only) => fn(H).filter(n => !only || n.id === only)); G.t = -1; G.on.clear(); G.lv.clear(); let s = 0, gap = 1e9; const f = []; for (let k = 0; k < 14; k++){ S.t = T0 + k; const q = K.styrGive(pl, g, B, S.boat, s); f.push(q); for (let i = 0; i < 60; i++){ const v = q * Math.min(K.baneCap(pl, B, s, S.t), K.baneV(B, s)); const p = K.baneAt(B, s), n = fn((T0 + k + i / 60) / 60)[0]; if (s < B.len) gap = Math.min(gap, K.styrGap({x:p.X, z:p.Z, hd:p.psi, L:me.L, B:me.B}, {x:n.p.x * 1000, z:n.p.y * 1000, hd:n.hd, L:n.L, B:n.B})); s = Math.min(B.len, s + v); } } S.t = T0; return {gap, f, s}; };
          const lv0 = K.sjvLive, nw0 = K.styrNow, bad = []; let n = 0, held = 0; K.set('sjvLive', () => true); K.set('styrNow', () => S.t / 60);
          for (const x of [350, 400, 450, 500, 550, 600]) for (const z of [-60, -90, -120]) for (const dep of [1, 2, 3]) for (const o of [20, 28, 36]){ const r = sail({dep, P:[[x, z], [x, o], [-3000, o]]}); n++; if (r.f.some(f => f < 1)) held++; if (!(r.gap > 5) || r.s < B.len - 1) bad.push([x, z, dep, o, +r.gap.toFixed(1), Math.round(r.s)]); }
          K.set('sjvLive', lv0); K.set('styrNow', nw0); t.ok(!bad.length && held > 10 && held < n, 'ei ferje som legger fra og svinger inn på linja hennes: ' + n + ' avganger, aldri nærmere enn 5 m mellom skrogene, og hun kommer fram etter alle (' + held + ' ganger slakket hun av)', bad.slice(0, 6));
          // one coming up from astern across her line, where she has to slow down for a speed limit on the way in (Oslo storbåtverft, the bench 02.01.2027): reckoned at the speed she had till then she was
          // through before the other came, and it ran into her at the 5 knots she really had
          { const fk0 = K.fartAt, slow = [], lim = (kn, from) => { K.set('fartAt', p => p.x * 1000 >= far.x + from ? {kn} : null); B.lim = null; pl.b2.cap = null; }; let n3 = 0, held3 = 0; K.set('sjvLive', () => true); K.set('styrNow', () => S.t / 60);
            for (const from of [120, 160, 200, 240]) for (const c of [200, 240, 280, 320, 360, 400]) for (const a of [30, 60]) for (let at = 60; at <= 180; at += 5){ lim(5, from); const k = Math.sin(a * Math.PI / 180), m = Math.cos(a * Math.PI / 180), R = at * 4.4, r = sail({dep:0, v:4.4, L:20, B:6.5, P:[[c - R * m, -R * k], [c + 4000 * m, 4000 * k]]}); n3++; if (r.f.some(f => f < 1)) held3++; if (!(r.gap > 5) || r.s < B.len - 1) slow.push([from, c, a, at, +r.gap.toFixed(1), Math.round(r.s)]); }
            K.set('fartAt', fk0); B.lim = null; pl.b2.cap = null; K.set('sjvLive', lv0); K.set('styrNow', nw0);
            t.ok(!slow.length && held3 > 10 && held3 < n3, 'et fartøy bakfra over linja hennes mens hun saktner for en fartsgrense: ' + n3 + ' møter, aldri nærmere enn 5 m, og hun kommer fram (' + held3 + ' ganger slakket hun av)', [slow.length, slow.slice(0, 8)]); }
          // a fast ferry at 15 m/s, who turns a hundred degrees in the middle of the 20 s between two looks at her way (Bodø, the bench 02.01.2027: a trawler was told to go on, into the bend)
          const fast = []; let n2 = 0, held2 = 0; K.set('sjvLive', () => true); K.set('styrNow', () => S.t / 60);
          for (let c = 120; c <= 560; c += 20) for (const z of [-330, -430]) for (const dep of [1, 2]) for (const o of [-30, -5, 20]) for (const g1 of [-70, 30]){ const x = c + 90, r = sail({dep, v:15, L:35, B:10.5, P:[[x, z], [c, o], [c + 3000 * Math.sin(g1 * Math.PI / 180), o - 3000 * Math.cos(g1 * Math.PI / 180)]]}); n2++; if (r.f.some(f => f < 1)) held2++; if (!(r.gap > 5) || r.s < B.len - 1) fast.push([x, z, dep, o, g1, +r.gap.toFixed(1), Math.round(r.s)]); }
          K.set('sjvLive', lv0); K.set('styrNow', nw0); t.ok(!fast.length && held2 > 10 && held2 < n2, 'en hurtigbåt som svinger brått rett etter kaia: ' + n2 + ' avganger, aldri nærmere enn 5 m, og hun kommer fram (' + held2 + ' ganger slakket hun av)', [fast.length, fast.slice(0, 8)]); }
        K.set('npcStates', () => list); G.on.clear(); G.lv.clear(); G.t = -1; }
      // two boats of the fleet on banes, played in turn minute by minute: each keeps her own count and her own fog
      { const plB = plan(); boatAt(); S.plan = plB; await K.styrPlan(plB, find()); const gB = K.baneLeg(plB), BB = K.baneOf(gB).B, t0 = S.t, vis0 = K.sjvVisAt, f = []; list = [ferry];
        for (let k = 0; k < 20; k++){ S.t = t0 + 1000 + k; f.push(K.styrGive(pl, g, B, S.boat, 0)); K.styrGive(plB, gB, BB, S.boat, 0); }
        t.ok(f[0] < 1 && f[14] < 1 && f[16] === 1, 'to båter på hver sin bane: kvarteret telles for hver av dem', f);
        S.t = t0 + 2000; K.set('inHarbour', () => false); K.set('sjvVisAt', () => 0.02); const a = K.styrFogV(pl, S.boat.pos, S.t); K.set('sjvVisAt', () => 20); const b = K.styrFogV(plB, S.boat.pos, S.t);
        t.ok(a < 1e8 && b > 1e8, 'og tåka der den ene er, tar ikke farten av den andre', [a, b]); K.set('sjvVisAt', vis0); S.t = t0; }
      K.set('npcStates', np0); K.set('inHarbour', ih0); K.set('gridScale', gs0); list = []; G.t = -1;
      // the tick obeys: held she stays, slowed she is no faster than told
      const d2 = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z}; K.baneTick(pl, S.boat, d2, 10, {hold:true}); t.ok(Math.hypot(d2.X - far.x, d2.Y - far.z) < 0.01 && pl.b2.s === 0, 'holdt ligger hun der hun var');
      for (let k = 0; k < 60; k++) K.baneTick(pl, S.boat, d2, 1, {hold:false, v:1}); t.ok(pl.b2.s > 30 && pl.b2.s <= 60.01, 'med 1 m/s som tak har hun gått høyst 60 m på ett minutt', pl.b2.s);
      SJV.own = own0; }
    // ---- met head on by ships that follow the same line as she does (the fairway at Tromsdalen, the bench 31.12.2026): slowing down opens
    // nothing, so she goes beside the bane to starboard while they pass, only where her hull is swept free there, and back on it. East
    // 1500 m, then 28 degrees to port; the ships come the other way along the very same line and turn at the same bend ----
    { const w0 = FARB.w, np0 = K.npcStates, ih0 = K.inHarbour, gs0 = K.gridScale, gc0 = K.groundCheck, lv0 = K.sjvLive, nw0 = K.styrNow, T0 = S.t, BM = K.get('BOAT'), SJV = K.get('SJV'), own0 = SJV.own, A = 28 * Math.PI / 180, L1 = 1500, kn = 0.514444;
      const way = [[far.x, far.z, 0], [far.x + L1, far.z, 0], [far.x + L1 + 6000 * Math.cos(A), far.z - 6000 * Math.sin(A), 0]], E = way[2];
      const seek = async (a, z, ty, o) => { const B = K.baneBuild(way.map(q => q.slice()), Object.assign({}, bb, {end:o.end !== false})); return {bane:B, pts:K.banePts(B), nm:B.len / 1852}; };
      const line = m => m > L1 ? {x:far.x + L1 + (m - L1) * Math.cos(A), z:far.z - (m - L1) * Math.sin(A), hd:Math.PI * 1.5 - A} : {x:far.x + m, z:far.z, hd:Math.PI * 1.5};
      const ship = (id, m0, v, L) => H => { const q = line(m0 - v * kn * (H * 60 - T0) * 60); return {id, name:'Prøve ' + id, p:{x:q.x / 1000, y:q.z / 1000}, hd:q.hd, cog:q.hd, v, cls:'pow', L, B:L / 4}; };
      K.set('sjvFresh', () => {}); K.set('sjvCapV', () => 1e9); K.set('sjvFogCapV', () => 1e9); K.set('inHarbour', () => false); K.set('gridScale', () => 1); K.set('groundCheck', () => null); K.set('sjvLive', () => true); SJV.own = null;
      const go = async (eng, ships, w, most = 9) => { FARB.w = w || sea(); S.t = T0; const pl = {wps:[{x:E[0] / 1000, y:E[1] / 1000, port:null, fish:1}], idx:0, speed:8}; S.plan = pl; boatAt(); K.set('npcStates', (H, only) => ships.map(f => f(H)).filter(n => !only || n.id === only)); await K.styrPlan(pl, seek);
        const g = K.baneLeg(pl), B = K.baneOf(g).B, on = B.P.map(p => p), d = {u:0, v:0, r:0, psi:0, X:far.x, Y:far.z}, R = {near:ships.map(() => 1e9), gap:1e9, off:0, side:0, turn:0, jump:0, at:[], log:S.log.length}; let was = null;
        const see = H => { ships.forEach((f, i) => { const n = f(H); R.near[i] = Math.min(R.near[i], Math.hypot(n.p.x - S.boat.pos.x, n.p.y - S.boat.pos.y) * 1000); R.gap = Math.min(R.gap, K.styrGap({x:S.boat.pos.x * 1000, z:S.boat.pos.y * 1000, hd:S.boat.heading, L:BM.len, B:BM.beam || 3}, {x:n.p.x * 1000, z:n.p.y * 1000, hd:n.hd, L:n.L, B:n.B})); });
          const W = B.vik, q = K.baneAt(B, pl.b2.s); B.vik = null; const q0 = K.baneAt(B, pl.b2.s); B.vik = W; const o = Math.hypot(q.X - q0.X, q.Z - q0.Z); if (o > R.off){ R.off = o; R.side = (q.X - q0.X) * Math.cos(q0.psi) + (q.Z - q0.Z) * Math.sin(q0.psi); } R.last = o; };
        for (let m = 0; m < most && pl.idx < pl.wps.length; m++){
          if (eng === 'tick') for (let k = 0; k < 240; k++){ K.set('styrNow', () => (S.t + (k + 1) / 240) / 60); const o = K.styrWatch(pl, S.boat, d); K.baneTick(pl, S.boat, d, 0.25, o); see((S.t + (k + 1) / 240) / 60); if (was){ R.jump = Math.max(R.jump, Math.hypot(d.X - was[0], d.Y - was[1])); R.turn = Math.max(R.turn, Math.abs(K.sjvWrap(d.psi - was[2]))); } was = [d.X, d.Y, d.psi]; if (k === 239) S.t++; }
          else { S.t++; K.baneSail(pl, S.boat, Infinity); see(S.t / 60); } R.at.push(Math.round(pl.b2.s)); }
        R.said = S.log.slice(R.log).filter(e => /gir til styrbord/.test(e.no)).length; return R; };
      const hull = L => (S.boat.L || BM.len || 10) / 2 + L / 2, one = [ship('a', 2600, 11, 45)], two = [ship('a', 2600, 11, 45), ship('b', 3100, 11.5, 60)], R1 = await go('tick', one);
      t.ok(R1.near[0] >= hull(45) + 5 && R1.side > 0.95 * R1.off && R1.off > 40, 'to som går mot hverandre på samme linje: hun går til styrbord for banen, og de går klar av hverandre (regel 14)', R1);
      t.ok(R1.last < 0.01 && R1.said === 1, 'og er tilbake på banen når de har passert; dagboka sier det én gang', [R1.last, R1.said]);
      t.ok(R1.jump < 0.25 * 8 * kn * 1.3 && R1.turn < 0.25 * 8 * kn / bb.R * 1.6, 'jevnt hele veien: ingen hopp, og ingen svingere krappere enn hun klarer', [R1.jump, R1.turn]);
      // the picture never stands still for it: the way beside is worked out a step a frame (the hull swept 20 m at a time), and not the whole of it in the frame the minute turns
      { const V = K.get('VIK'), ms0 = V.ms, l0 = V.lead, sw0 = K.farbSweep, gv0 = K.styrGive; let c = 0, most = 0, sum = 0; V.ms = 0; V.lead = 20; K.set('farbSweep', (...q) => { sum++; most = Math.max(most, ++c); return sw0(...q); }); K.set('styrGive', (...q) => { c = 0; return gv0(...q); });   // (styrGive: the first thing in every frame)
        const Rl = await go('tick', one); V.ms = ms0; V.lead = l0; K.set('farbSweep', sw0); K.set('styrGive', gv0);
        t.ok(most > 0 && most <= 2 && sum > 20 && Rl.near[0] >= hull(45) + 5 && Rl.off > 40 && Rl.last < 0.01, 'sidesteget regnes ut i små biter over bildene, og hun går klar som før', [most, sum, Rl.near[0], Rl.off]); }
      const R0 = await go('tick', []); t.ok(R1.at.every((v, i) => Math.abs(v - R0.at[i]) <= 3), 'det koster ingen tid: hun er like langt langs banen minutt for minutt', [R1.at, R0.at]);
      const R2 = await go('tick', two); t.ok(R2.near[0] >= hull(45) + 5 && R2.near[1] >= hull(60) + 5 && R2.last < 0.01, 'kommer det én til bak den første, blir hun ved siden av banen til begge er forbi', R2);
      const Rm = await go('minutt', two); t.ok(Rm.at.every((v, i) => Math.abs(v - R2.at[i]) <= 10) && Rm.off > 40, 'og minuttsteget gjør det samme', [Rm.at, R2.at, Rm.off]);
      { const near = []; for (let m = 1700; m <= 2900; m += 200) near.push((await go('tick', [ship('a', 2600, 11, 45), ship('b', m, 4, 60)])).near[1]);
        t.ok(near.every(v => v >= hull(60) + 5), 'går den bak så sakte at den er langt unna i tid, regnes den med mens hun er ute for den første', near.map(Math.round)); }
      // one that slackens off to a third once she has gone over for it (its own giving way, which nobody can know before it does) meets her
      // later than was reckoned: she stays beside the bane till it is past
      { const f = ship('s', 2300, 11, 45), at = H => { const h0 = (T0 + 1) / 60; return S.t < T0 + 1 ? f(H) : {...f(Math.min(H, h0) + Math.max(0, H - h0) * 0.3), v:3.3}; }, Rs = await go('tick', [at]);
        t.ok(Rs.near[0] >= hull(45) + 5 && Rs.off > 40 && Rs.last < 0.01, 'slakker den andre av etter at hun er gått til siden, blir hun der til den er forbi', Rs); }
      // (land: how far off the line it lies, to starboard and to port of her)
      const land = (st, bb) => sea({land:(x, z) => { const u = x - far.x, v = z - far.z, d = u <= L1 ? v : (u - L1) * Math.sin(A) + v * Math.cos(A); return d > st || d < -bb ? 1 : 0; }}), rm0 = K.sjvRoom;
      K.set('sjvRoom', () => true); const R3 = await go('tick', one, land(15, 1e9)); t.ok(R3.off < 0.01 && R3.at.join() === R0.at.join(), 'er det land 15 m til styrbord og den andre har plass til å svinge, blir hun på banen som er kontrollert fri', [R3.off, R3.at]);
      K.set('sjvRoom', () => false); const R4 = await go('tick', one, land(15, 1e9)); t.ok(R4.side < -0.95 * R4.off && R4.off > 20 && R4.near[0] > 25 && R4.last < 0.01, 'har den andre ikke plass til å svinge, går hun til babord', R4);
      const R5 = await go('tick', one, land(32, 15)); t.ok(R5.side > 20 && R5.near[0] >= 22, 'er det smalt, legger hun seg nærmere: skrogene går klar langs hverandre', R5);
      const R6 = await go('tick', one, land(15, 15)); t.ok(R6.off < 0.01, 'og er det ikke plass på noen av sidene, blir hun på banen', R6.off); K.set('sjvRoom', rm0);
      // come up with from astern in a harbour, where the other does not turn: beside, and not a stop right ahead of it
      { const up = H => { const m = -900 + 15 * kn * (H * 60 - T0) * 60, q = line(m); return {id:'f', name:'MF Prøve', type:'ferry', p:{x:q.x / 1000, y:q.z / 1000}, hd:q.hd - Math.PI, cog:q.hd - Math.PI, v:15, cls:'pow', L:60, B:12}; };
        K.set('inHarbour', () => true); const R7 = await go('tick', [up]); K.set('inHarbour', () => false); t.ok(R7.near[0] >= 22 && R7.off > 20 && R7.at.every((v, i) => !i || v > R7.at[i - 1] + 60), 'kommer ei ferje opp bakfra i samme lei, går hun til siden for den og stopper ikke foran den', R7); }
      // one she comes up with herself, a little slower on the very same line (Skjervøy: 12.9 knots behind 11.8): past it to port, with no stop. And where
      // there is no room beside, she keeps behind it however long that takes: a quarter of an hour's giving way, and she sailed through
      { const slow = v => H => { const q = line(200 + v * kn * (H * 60 - T0) * 60); return {id:'s', name:'Treg', p:{x:q.x / 1000, y:q.z / 1000}, hd:q.hd - Math.PI, cog:q.hd - Math.PI, v, cls:'pow', L:30, B:8}; };
        const P = await go('tick', [slow(5)], null, 12); t.ok(P.gap >= 14 && P.side < -20 && P.last < 0.01 && P.at.every((v, i) => !i || i > 9 || v > P.at[i - 1] + 200), 'tar hun igjen en tregere på samme linje, går hun forbi på babord side uten å stoppe, og tilbake', P);
        const F = await go('tick', [slow(6.5)], land(15, 15), 30); t.ok(F.gap >= 5 && F.off < 0.01 && F.at[F.at.length - 1] > 5800, 'er det ikke plass til å gå forbi, holder hun seg bak, også etter et kvarter', F); }
      // the others are looked at once a game minute, 770 m at 25 knots: one who begins to give way in the middle of it is looked at again there (off Tromsø a boat at her gear took the line she had
      // for the one she would keep, and went to starboard right across the bend of it, 400 m ahead: a player's own route, 02.01.2027). And one at under a knot is no more lying still than one at two
      { const SJV = K.get('SJV'), at = (x, z, v, hd) => ({id:'c', name:'Prøve', type:'sjark', p:{x:(far.x + x) / 1000, y:(far.z + z) / 1000}, hd, cog:hd, v, cls:'pow', L:11, B:4}), turn = [], creep = [], t0 = 2.2;
        for (let x = 600; x <= 700; x += 10){ SJV.E.clear(); const f = H => { const m = H * 60 - T0, now = K.get('styrNow')() * 60 - T0, on = now >= t0 && now < 20, x1 = x - Math.min(m, t0) * 60 * 1.2 * kn; if (on && !SJV.E.has('c')) SJV.E.set('c', {id:'c', side:1, nx:0, ny:0, tgt:0, rate:0, t0:(T0 + t0) / 60, t1:null, slow:false, ease:false, f:1, why:'17'});
            return on && m > t0 ? at(x1, 45 - (m - t0) * 60 * 3.3 * kn, 3.3, 0) : at(x - m * 60 * 1.2 * kn, 45, 1.2, -Math.PI / 2); }; turn.push(Math.round((await go('tick', [f], null, 6)).gap)); }
        SJV.E.clear(); for (const v of [0.5, 0.7, 0.9]) for (const off of [-10, 0, 10]) creep.push(Math.round((await go('tick', [H => at(660, off + (660 / (8 * kn) - (H * 60 - T0) * 60) * v * kn, v, 0)], null, 9)).gap));
        t.ok(turn.every(v => v > 5), 'en som begynner å vike midt i et minutt, rett foran baugen hennes, blir sett på nytt med en gang', turn); t.ok(creep.every(v => v > 5), 'og en som siger over linja hennes i under en knop, blir sett', creep); }
      // a long ferry up from astern, faster, that turns across her line between two whole minutes (Bodø): where it will be is asked for every
      // twenty seconds, and the two are kept apart hull from hull, not middle from middle
      { const Lf = 112, e = Math.PI / 2, a1 = e - 5 * Math.PI / 180, a2 = e + 33 * Math.PI / 180, gaps = [];
        const bend = (x0, z0, mb) => H => { const m = 15.5 * kn * (H * 60 - T0) * 60, b = 15.5 * kn * mb * 60, m1 = Math.min(m, b), m2 = Math.max(0, m - b), hd = m > b ? a2 : a1; return {id:'j', name:'MF Prøve', type:'ferry', p:{x:(far.x + x0 + Math.sin(a1) * m1 + Math.sin(a2) * m2) / 1000, y:(far.z + z0 - Math.cos(a1) * m1 - Math.cos(a2) * m2) / 1000}, hd, cog:hd, v:15.5, cls:'pow', L:Lf, B:17}; };
        for (const mb of [1.25, 1.5, 2.25]) for (const dz of [-100, -70, -40, -10, 20, 50, 80]){ const f = bend((8 - 15.5) * kn * mb * 60 - 60, dz - 60 + Math.cos(a1) * 15.5 * kn * mb * 60, mb); gaps.push(Math.round((await go('tick', [f])).gap)); }
        t.ok(gaps.every(v => v > 5), 'ei lang ferje som svinger over linja hennes midt i et minutt, går klar av skroget hennes', gaps); }
      // two at once, out of 1 400 meetings drawn at random (31.12.2026), neither of them giving way. [against her, knots, length, minutes to where they meet, to the side there (m), course off the line,
      // minutes to a bend, how much]. The first two: she slackened off for one and lay in the way of the other, up from astern. The rest: out beside the bane she was reckoned to lie there, went
      // back as soon as the first was past, and had not looked at the other since the minute began
      { const by = (id, [opp, v, Lx, tm, lat, dh, tb, da]) => { const h1 = (opp ? -1 : 1) * Math.PI / 2 + dh, h2 = h1 + da, mb = v * kn * tb * 60, fwd = m => { const a = Math.min(m, mb), b = Math.max(0, m - mb); return [Math.sin(h1) * a + Math.sin(h2) * b, -Math.cos(h1) * a - Math.cos(h2) * b]; }, e = fwd(v * kn * tm * 60), x0 = 8 * kn * tm * 60 - e[0], z0 = lat - e[1];
          return H => { const m = Math.max(0, v * kn * (H * 60 - T0) * 60), q = fwd(m), hd = m > mb ? h2 : h1; return {id, name:'MF Prøve', type:opp ? 'kyst' : 'ferry', p:{x:(far.x + x0 + q[0]) / 1000, y:(far.z + z0 + q[1]) / 1000}, hd, cog:hd, v, cls:'pow', L:Lx, B:Lx / 6}; }; }, gaps = [];
        for (const [a, b] of [[[1, 14.6784, 44.8784, 3.0633, -54.6607, 0.1627, 99, 0], [0, 13.381, 90.6121, 4.0486, 50.7001, 0.1426, 3.7776, -0.668]], [[0, 12.5695, 99.8322, 3.3443, 10.8424, 0.0872, 99, 0], [0, 16.5102, 81.7825, 4.2623, 74.4563, 0.0351, 4.5992, -0.4854]], [[0, 4.1325, 80.8562, 4.5524, 52.1399, 0.1677, 99, 0], [1, 13.6582, 110.8233, 4.7609, 16.4506, -0.0957, 99, 0]]]) gaps.push(Math.round((await go('tick', [by('a', a), by('b', b)])).gap));
        t.ok(gaps.every(v => v > 10), 'to på en gang: hun slakker ikke av inn i den som kommer bakfra, og går ikke tilbake på banen foran den andre', gaps); }
      K.set('npcStates', np0); K.set('inHarbour', ih0); K.set('gridScale', gs0); K.set('groundCheck', gc0); K.set('sjvLive', lv0); K.set('styrNow', nw0); SJV.own = own0; FARB.w = w0; S.t = T0; S.plan = null; }
    // ---- the watch: a vessel lying still in the bane ahead (it came after the plan was laid; steg 143 punkt 3, 10.12.2026): she waits,
    // and after two game minutes the way is searched again round it; one lying at the end she started from (her own berth) is not counted
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const SJV = K.get('SJV'), own0 = SJV.own, fp0 = K.farbPose, gc0 = K.groundCheck, sl0 = K.styrLeg, log0 = S.log.length;
      SJV.own = null; K.set('sjvFresh', () => {}); K.set('sjvCapV', () => 1e9); K.set('groundCheck', () => null);
      let at = null; const legs = []; K.set('styrLeg', (p, g) => { legs.push(g); });
      K.set('farbPose', (X, Z, psi, boat, H, o) => { if (!at) return null; const h = {what:'båt', x:at.x, z:at.z, R:4}; return Math.hypot(X - h.x, Z - h.z) < 12 && !(o && o.skip && o.skip(h)) ? h : null; });
      const d = {u:3, v:0, r:0, psi:0, X:far.x, Y:far.z}, STW = K.get('STYR').look; STW.pl = null;
      at = {x:far.x + 35, z:far.z}; let o = K.styrWatch(pl, S.boat, d);
      t.ok(o.hold && S.log.slice(log0).some(e => /fartøy ligger i veien/.test(e.no)), 'et fartøy ligger stille i banen 35 m foran: hun venter, og dagboka sier hvorfor', o);
      o = K.styrWatch(pl, S.boat, d); t.ok(o.hold && legs.length === 0, 'første spillminutt: hun venter, veien søkes ikke ennå', legs.length);
      S.t += 2; o = K.styrWatch(pl, S.boat, d); t.ok(o.hold && legs.length === 1 && legs[0] === K.baneLeg(pl), 'etter to spillminutter søkes veien hun er på igjen, rundt fartøyet', legs.length);
      S.t += 1; K.styrWatch(pl, S.boat, d); t.eq(legs.length, 1, 'og ikke på nytt hvert minutt (høyst hvert femte)');
      at = null; S.t += 1; o = K.styrWatch(pl, S.boat, d); t.ok(!o.hold, 'fartøyet er borte: hun går videre', o);
      STW.pl = null; at = {x:far.x + 2, z:far.z}; S.t += 1; o = K.styrWatch(pl, S.boat, d); t.ok(!o.hold, 'et fartøy ved enden hun startet fra (egen kaiplass), regnes ikke', o);
      // Under way at full speed: she slows down for it, lies still short of it once and has the way searched again after the two minutes. (She looked as far as she
      // needed to stop at the speed she had, so once stopped she no longer saw it, went on, saw it and stopped: 20 minutes and 23 notes in the log at Ålesund, 31.12.2026)
      { const g = K.baneLeg(pl), B = K.baneOf(g).B, d0 = {...d}, at0 = at, n0 = legs.length, l1 = S.log.length, sb = pl.b2.s, X = 0.6 * B.len, q1 = K.baneAt(B, X); STW.pl = null; at = {x:q1.X, z:q1.Z}; S.t += 6; pl.b2.s = 0;
        let min = 0, stops = 0, held = false, jump = 0, v0 = null; for (; min < 12 && legs.length === n0; min++){ for (let k = 0; k < 240; k++){ const w = K.styrWatch(pl, S.boat, d); if (w.hold && !held) stops++; held = w.hold; K.baneTick(pl, S.boat, d, 0.25, w); const v = Math.hypot(d.u, d.v); if (v0 != null) jump = Math.max(jump, v0 - v); v0 = v; } S.t++; }
        const seen = {lengde:Math.round(B.len), min, stops, igjen:Math.round(X - pl.b2.s), rykk:+jump.toFixed(2), linjer:S.log.slice(l1).filter(e => /fartøy ligger i veien/.test(e.no)).length};
        t.ok(X > 200 && legs.length === n0 + 1 && stops === 1 && seen.linjer === 1 && seen.igjen >= 12 && jump < 2, 'i full fart mot et fartøy som ligger i banen: hun slakker, stopper én gang foran det, og veien søkes igjen', seen);
        pl.b2.s = sb; at = at0; boatAt(); Object.assign(d, d0); STW.pl = null; }
      // (beside the bane: she waits for one nearer than the planner lets her begin a way from, so there is one round it to be found, and never for one the planner itself went by at its own margin)
      { const fp1 = K.get('farbPose'), by = gap => { STW.pl = null; S.t += 1; K.set('farbPose', (X, Z, psi, boat, H, o) => { const h = {what:'båt', x:far.x + 35, z:far.z + 12, R:4, d:gap}; return Math.abs(X - h.x) < 12 && gap < o.m && !(o.skip && o.skip(h)) ? h : null; }); return K.styrWatch(pl, S.boat, d).hold; }, side = K.get('FARB').side;
        t.eq([by(0.8), by(1.6), by(side - 0.1), by(side - 0.01), by(side)].join(), 'true,true,true,false,false', 'et fartøy ved siden av banen: hun venter mens hun ennå er langt nok unna til å legge en ny vei'); K.set('farbPose', fp1); STW.pl = null; }
      // A fishing stop in the plotter has no berth exemption at either end.
      const plotted = await K.get('styrPlot')([plan().wps[1]], 8, 12, find());
      S.plan = plotted;
      const g = K.baneLeg(plotted), end = g.q.at(-1), y = plotted.b2;
      STW.pl = null; S.t++;
      t.ok(K.styrWatch(plotted, S.boat, d).hold, 'et fartøy ved starten ute på sjøen teller også');
      at = {x:end[0], z:end[1]}; S.t++;
      y.at = g.i0; y.s = K.baneOf(g).B.len - 12;
      const here = y.s;
      S.boat.pos = {x:(end[0] - 12) / 1000, y:end[1] / 1000};
      t.ok(K.styrWatch(plotted, S.boat, d).hold, 'et fartøy ved sjøpunktet stenger innseilingen');
      let exact;
      await sl0(plotted, g, async (a, z, ty, opt) => { exact = opt.exact; return {why:['ingen vei']}; });
      t.ok(exact && K.baneLeg(plotted) === g && y.at === g.i0 && y.s === here && !plotted.b2w,
        'mislykket søk etter omvei beholder banen og framdriften');
      S.t++;
      t.ok(K.styrWatch(plotted, S.boat, d).hold, 'fremdeles sperret etter søket');
      at = null; S.t++;
      t.ok(!K.styrWatch(plotted, S.boat, d).hold && K.styrOn(plotted), 'fortsetter på samme bane når veien er fri');
      await sl0(plotted, g, find());
      at = {x:end[0], z:end[1]};
      t.ok(K.baneLeg(plotted) !== g && K.styrWatch(plotted, S.boat, d).hold, 'vakta følger også den nye banen');
      K.set('farbPose', fp0); K.set('groundCheck', gc0); K.set('styrLeg', sl0); SJV.own = own0; }
    // ---- what the independent control found (28.11.2026) ----
    // the marks beside the points (pl.unsafe) are kept as long as the points
    { const pl = plan(); pl.unsafe = [false, true, false, true]; S.plan = pl; boatAt(); await K.styrPlan(pl, find()); t.ok(pl.unsafe.length === pl.wps.length && pl.unsafe.every(u => u === false), 'merkene ved siden av punktene (pl.unsafe) følger punktene, og en bane er aldri merket utrygg', [pl.unsafe.length, pl.wps.length]); }
    // a plan whose rest is changed for as many points as it had is not followed along the old bane
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const n = pl.wps.length; t.ok(K.baneLeg(pl), 'banen er planens'); const e = pl.wps[K.baneLeg(pl).i0 + K.baneLeg(pl).n - 1]; e.x += 0.4;
      t.ok(pl.wps.length === n && K.baneLeg(pl) === null && !K.styrOn(pl), 'flyttes punktet banen ender i (like mange punkter som før), er banen ikke planens lenger'); }
    // she has drifted from where a way at sea starts, with nobody looking: the way is searched from where she lies and she waits for it, neither set back on its start nor sent
    // over the points of a bane that starts elsewhere (steg 145; till then she sailed those)
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const g1 = pl.b2.legs.find(q => q.i0 > 0); g1.sea = true; pl.idx = g1.i0; S.boat.pos = km(600, 400);
      const end = pl.wps[g1.i0 + g1.n - 1], pb = K.get('planBane'), asked = []; K.set('planBane', (a, z, ty, o) => { asked.push([a.x, a.y, z.x, z.y]); return find()(a, z, ty, o); });
      const r = K.baneSail(pl, S.boat, Infinity); t.ok(r === true && K.styrWait(pl) && Math.hypot(S.boat.pos.x - km(600, 400).x, S.boat.pos.y - km(600, 400).y) < 1e-9, 'drevet 400 m fra der veien starter, i minuttsteget: hun settes ikke tilbake på starten, hun venter på en ny vei', [r, !!pl.b2w]);
      for (let i = 0; i < 50 && pl.b2w; i++) await new Promise(q => setTimeout(q, 1)); K.set('planBane', pb);
      t.ok(asked.length === 1 && Math.hypot(asked[0][0] - km(600, 400).x, asked[0][1] - km(600, 400).y) < 1e-9 && Math.hypot(asked[0][2] - end.x, asked[0][3] - end.y) < 1e-9 && !pl.b2.legs.includes(g1) && K.styrOn(pl), 'søkt fra der hun ligger til samme mål, og hun er på den', asked); }
    // looked at, the way is searched again, twice at most
    { const pl = plan(); S.plan = pl; boatAt(); await K.styrPlan(pl, find()); const g1 = pl.b2.legs.find(q => q.i0 > 0); g1.sea = true; pl.idx = g1.i0; S.boat.pos = km(600, 400); const d = {u:0, v:0, r:0, psi:0, X:far.x + 600, Y:far.z + 400}; let never = () => new Promise(() => {});
      K.set('planBane', never); t.eq(K.styrTick(S.boat, d, 0.1), true, 'sett på: veien søkes igjen fra der hun er, og hun ligger stille'); t.ok(pl.b2w && g1.tries === 1, 'ett forsøk');
      delete pl.b2w; K.styrTick(S.boat, d, 0.1); delete pl.b2w; const r3 = K.styrTick(S.boat, d, 0.1); t.ok(r3 === false && !pl.b2w && !pl.b2.legs.includes(g1), 'etter to forsøk som ikke ble ferdige, seiles veien som før i stedet for et tredje', [g1.tries, r3]); }
    // one search at a time, and a bane that does not go where it was asked is not taken
    { STYR.q = null; const order = []; const slow = tag => async (a, z) => { order.push(tag + '>'); await new Promise(r => setTimeout(r, tag === 'A' ? 30 : 1)); order.push(tag + '<'); return null; };
      const pA = K.styrFind(slow('A'), km(0, 0), km(100, 0), 'sjark', {}), pB = K.styrFind(slow('B'), km(0, 0), km(100, 0), 'sjark', {}); await pA; await pB;
      t.eq(order.join(' '), 'A> A< B> B<', 'to søk går etter hverandre, ikke samtidig (arbeideren har én jobb)');
      const wrong = async () => { const B = K.baneBuild([[far.x + 5000, far.z, 0], [far.x + 5300, far.z, 0]], Object.assign({}, bb, {end:true})); return {bane:B, pts:K.banePts(B)}; };
      t.eq(await K.styrFind(wrong, km(0, 0), km(300, 0), 'sjark', {}), null, 'en bane som ikke starter og ender der den ble bedt om, tas ikke'); }
  } finally { FARB.w = null; PLAN.on = null; }
}
