// How an ocean vessel's trip ends (Driftsplan 4 D4-1b no. 7, 31.12.2026): the fuel and the provisions must last the gear being hauled and
// the way in to the plan's own plant, not the straight way to the nearest one; a line worn down with no hooks left to change with goes in
// before it breaks, and stays in, with the hooks a trip takes said, until there are some. Before, a 45-metre autoliner fished on till all
// eight lenker had broken, or ended her trip with a day's fuel to spare and four lines in the sea, and drifted for weeks.
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, keep = {}, had = ['fmt'].filter(n => !(n in globalThis));
  if (had.length) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ',');
  for (const n of ['isLand', 'depthF', 'hsAt', 'hsWork', 'windAt', 'plan2RulesWhy', 'plan2AreaWhy', 'seaIceAt', 'plan2Note']) keep[n] = K.get(n);
  try {
    S.lang = 'no'; S.tut = 0; S.cash = 1e7; S.t = 60 * 24 * 40 + 300; K.set('isLand', () => false); K.set('depthF', () => 300); K.set('hsAt', () => 0.4); K.set('hsWork', () => 0.4); K.set('windAt', () => 3); K.set('plan2RulesWhy', () => null); K.set('plan2AreaWhy', () => null); K.set('seaIceAt', () => 0);
    const PL = K.PORTS.filter(p => p.mottak && !p.rorbu && !K.portGoWhy(p, 'autoliner')).sort((a, c) => a.p.y - c.p.y), pick = [PL[3], PL[PL.length >> 1], PL[PL.length - 4]], H = () => S.t / 60, D = K.get('DRP2'), day = o => K.planDay(o, H(), K.plan2StateOf(o));
    // the vessel at sea 60 km off the nearest plant, her own plant M `far` km the other way, `n` strings standing round her
    const mk = (type, M, far, n, x = {}) => { b.type = type; K.applyVessel(); S.crew = []; S.me = 'x'; S.sets = []; S.hold = []; S.jobs = []; S.gearLog = []; S.plan = null; S.pgear = K.newPGear(); const pg = S.pgear, A = {x:M.p.x - far, y:M.p.y}; K.careInit(pg);
      b.status = 'idle'; b.port = null; b.pos = {...A}; b.gop = null; b.land = null; b.fuel = K.get('BOAT').fuelCap; b.prov = null; b.trip = {t0:S.t - 10 * 1440, seaM:10 * 1440, fuelL:35000, iceKg:0, baitKr:0};
      const auto = type === 'autoliner'; if (auto){ const L = K.autoL(pg); L.n = 0; K.baitOf(pg).saury = 6000; pg.hooks = 50000; } else { pg.pots.sno = 800; K.baitOf(pg).blekksprut = 9000; }
      const F = auto ? [0, 1, 2, 3].map(i => ({id:'f' + i, k:'felt', x:A.x + 12 * (i % 2), y:A.y + 12 * (i >> 1), n:2, soak:6, lk:'auto', sokT:S.t})) : [{id:'f0', k:'felt', x:A.x, y:A.y, n:8, soak:168, sokT:S.t}];
      const o = S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, rig:auto ? 'line' : 'teiner', jig:false, places:F, dep:5, rhythm:'watch', wx:{wind:99, hs:99}, land:{mode:'port', port:M.id, when:auto ? 'full' : 'days', days:20}}); o.M = M.id; o.legs = {}; o.on = true;
      for (let i = 0; i < n; i++){ const q = auto ? F[i] : F[0], L = auto ? null : K.p2SnoLenke(q, i), a = auto ? {x:q.x, y:q.y} : L.a, e = auto ? {x:q.x + 10, y:q.y} : L.b; S.sets.push({id:'s' + i, vid:S.cur, kind:auto ? 'line' : 'teine', n:auto ? 2 : 200, ...(auto ? {lk:'auto', hooks:10000} : {pot:'sno'}), fid:auto ? q.id : L.fid, a, b:e, tSet:S.t - (x.age || 5) * 60, acc:{}, dead:0, lost:null, cond:x.cond == null ? 0.9 : x.cond, miss:0, bent:0}); }
      return o; };
    const st = o => K.plan2StateOf(o), over = o => { const d = day(o); return /turen er over/.test(d.why[0]) ? d.why[0] : null; };
    for (const M of pick){
      // 1. four lines out and the plan's plant 200 km off: she turns while the fuel lasts the hauling, the way in and a part to spare
      { const o = mk('autoliner', M, 200, 4), L = K.tripLeft(b), burn = L.burn, need = K.p2HavIn ? K.p2HavIn(o, st(o), st(o).sets, x => x.n * 2) : {work:16, sail:200 * 1.25 / (st(o).v * 1.852)}; if (!L.burn){ L.burn = 3500; L.nmL = 12; }
        t.ok(Math.abs(need.work - 16 * K.get('DRP2').hav.slow) < 1e-9 && need.work > 24 && need.sail > 200 / (13 * 1.852) * 0.9, M.name + ': åtte lenker ute er 16 timers trekking etter boka, 26 i kulde og sjø, og veien går til planens mottak', need); t.ok(!over(o), M.name + ': full tank: hun fisker videre', over(o));
        // the least fuel she goes on with, and what the ending then takes
        let lo = 0, hi = b.fuel; for (let i = 0; i < 30; i++){ const m = (lo + hi) / 2; b.fuel = m; if (over(o)) lo = m; else hi = m; } b.fuel = hi; const I = need, takes = I.work / 24 * burn + I.sail * st(o).v * L.nmL;
        t.ok(hi > takes + (24 + 16) / 24 * burn, M.name + ': når hun snur, har hun drivstoff til et døgn, å trekke alt og å gå inn', {igjen:Math.round(hi), trengs:Math.round(takes), 'i døgnet':Math.round(burn)}); b.fuel = hi - 200; t.ok(/drivstoffet trengs snart til å trekke redskapet og å gå inn til/.test(over(o) || ''), 'og det står hvorfor', over(o));
        const d = day(o), k = d.steps.filter(s => s.k === 'trekk'); t.ok(k.length === 4 && k.every(s => !s.reset) && d.steps[d.steps.length - 1].k === 'lever', M.name + ': alle linene trekkes, og så til mottaket', d.steps.map(s => s.k)); }
      // 2. the provisions likewise
      { const o = mk('autoliner', M, 200, 4); b.prov = K.provMen() * 3.2; t.ok(/provianten rekker 3,2 døgn til, og det tar om lag/.test(over(o) || ''), M.name + ': provianten skal også rekke til å hente redskapet', over(o)); b.prov = K.provMen() * 9; t.ok(!over(o), 'ni døgn igjen: videre'); }
      // 3. the snow crab vessel: the strings stand while she lands, so only the way in (and those that would stand too long)
      { const o = mk('snokrabbe', M, 700, 6, {age:40}), L = K.tripLeft(b), km = 700 * 1.25; const h = km / (st(o).v * 1.852); b.prov = K.provMen() * (h / 24 + 0.8); const w = over(o); t.ok(/provianten rekker/.test(w || '') && !/trekke redskapet/.test(w), M.name + ': snøkrabbebåten regner veien til mottaket i planen, 700 km, ikke det nærmeste', {w, h}); void L; }
    }
    const M = pick[1];
    // 4. the hooks: used up and the line worn, she comes in with the gear; in port she waits and says how many a trip takes; bought, she goes
    { let o = mk('autoliner', M, 60, 4, {cond:0.45}); S.pgear.hooks = 0; t.ok(/autolina er slitt \(45 %\)/.test(over(o) || ''), 'slitt line og ingen kroker: hun trekker alt og går inn før lenkene ryker', over(o)); const d = day(o); t.ok(d.steps.filter(s => s.k === 'trekk' && !s.reset).length === 4, 'alle fire med inn', d.steps.map(s => s.k));
      S.pgear.hooks = 5000; t.ok(!over(o), 'kroker igjen: hun fisker videre'); S.pgear.hooks = 0; for (const s of S.sets) s.cond = 0.8; t.ok(!over(o), 'ingen kroker, men god line: videre til den er slitt');
      o = mk('autoliner', M, 60, 0); const pg = S.pgear, L = K.autoL(pg); L.n = 8; L.cond = 0.45; pg.hooks = 0; b.status = 'port'; b.port = M.id; b.pos = {...M.p}; const d2 = day(o); t.ok(!d2.steps.some(s => ['sett', 'agn', 'avgang'].includes(s.k)) && /Kjøp kroker i utstyrsbutikken: en slik tur bruker rundt 84/.test(d2.why[0]), 'ved kai: hun går ikke ut igjen, og planen sier hvor mange kroker turen trenger', [d2.steps.map(s => s.k), d2.why[0]]);
      S.hold = [{sp:'torsk', kg:20000, hr:H(), q:1}]; const d3 = day(o); t.ok(d3.steps[0].k === 'lever' && !d3.steps.some(s => s.k === 'agn'), 'fisken leveres først, og det kjøpes ikke agn til en tur hun ikke går', d3.steps.map(s => s.k)); S.hold = [];
      pg.hooks = 20000; const d4 = day(o); t.ok(d4.steps.some(s => s.k === 'sett'), 'krokene er kjøpt: hun går ut av seg selv', d4.steps.map(s => s.k).slice(0, 5));
      pg.hooks = 30000; L.cond = 1; const C = K.plan2Check(o); t.ok(C.warnings.some(w => /30.?000 om bord, og en slik tur bruker rundt 84/.test(w)), 'og siden sier det før hun går', C.warnings); }
    // 5. the landing of an ocean trip: no word of a plan standing still while it goes as reckoned
    { const o = mk('autoliner', M, 60, 0), said = []; K.set('plan2Note', (o2, k, s, no) => said.push(no)); b.status = 'port'; b.port = M.id; b.land = {pid:M.id, t0:S.t, until:S.t + 11 * 60}; const t0 = S.t; for (; S.t < t0 + 11 * 60; S.t++) K.plan2Tick(o, H(), 'g:landing'); t.ok(!said.length, 'elleve timers lossing: ingen melding om at planen står', said); for (let i = 0; i < 200; i++, S.t++) K.plan2Tick(o, H(), 'g:landing'); t.ok(said.length === 1 && /lossingen blir ikke ferdig/.test(said[0]), 'blir den ikke ferdig, sies det', said);
      // (the coast's boats are told after three hours, as before: Codex' review of #1202)
      said.length = 0; o.blk = null; b.type = 'kyst21'; K.applyVessel(); b.land = {pid:M.id, t0:S.t, until:S.t + 5 * 60}; const t1 = S.t; for (; S.t < t1 + 5 * 60; S.t++) K.plan2Tick(o, H(), 'g:landing'); t.ok(said.length === 1, '21-metringen får beskjeden etter tre timer, som før', said); }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; S.ops = null; S.plan = null; S.sets = []; S.hold = []; b.land = null; b.type = 'sjark'; K.applyVessel(); }
}
