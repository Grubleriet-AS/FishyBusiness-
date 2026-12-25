// The tow of the bottom trawl (steg 32a, H4a of docs/planer/havsteget-h4-tral.md; core/10f-trawl.js): the line's check, shooting,
// towing, hauling and the bag, minute by minute the way the clock runs them (05-vessels.js step), «Hal», the wheel in the hand, the
// weather, a route cast off on with the trawl out, the catch and what it takes of the stock, the sizes and § 49, corals and sponges, the torn trawl,
// and the save in the middle of a tow. The unit tests have no chart, so the sea is flat here.
export default function (t){
  const K = t.K, {P, LL, EPOCH, VESSELS, newState, NM, BOAT, gridScale, dist, TRW, SPECIES} = K, G = n => K.get(n);
  if (!('fmt' in globalThis)) globalThis.fmt = (x, d) => (+x || 0).toFixed(d).replace('.', ',');   // (the UI's, ui/02-format-state.js)
  if (!('hm' in globalThis)) globalThis.hm = H => String(Math.round(H * 60));
  const at = (m, d, h = 12, y = 2027) => (Date.UTC(y, m - 1, d, h) - EPOCH) / 36e5;
  const NKB = P(72.3, 26.5), STO = P(63.25, 4.8), KG = s => s.hold.reduce((a, x) => a + x.kg, 0);
  let vind = 5, sjo = 1, dyp = () => 300;
  const nm = {isLand:() => false, depthF:p => dyp(p), depthNav:p => dyp(p), mapReadyAt:() => true, mapNeed:() => Promise.resolve(), legClear:() => true, groundCheck:() => null, coastSegHit:() => false, windAt:() => vind, hsAt:() => sjo, hsParts:() => ({w:0.4, tp:3, dir:270, sw:0.2, swTp:8, swDir:270}),
    hullMinute:() => {}, coastDist:() => 90, curBoat:() => ({tx:0, ty:0}), hourly:() => {}, achMinute:() => {}, mapSimAt:() => false}, keep = Object.keys(nm).map(k => [k, G(k)]);
  for (const k in nm) K.set(k, nm[k]);
  const M0 = Math.random; let rnd = 1; Math.random = () => { rnd = (rnd * 16807) % 2147483647; return rnd / 2147483647; };
  const bort = (p, nmi, deg = 90) => { const r = nmi * NM * gridScale(p), h = deg * Math.PI / 180; return {x:p.x + Math.sin(h) * r, y:p.y - Math.cos(h) * r}; };
  // your trawler on the ground at p, ready to shoot, with nothing going wrong on the bottom
  const uhell = [TRW.hekt, TRW.vme], rent = on => { TRW.hekt = on ? [0, 0] : uhell[0]; TRW.vme = on ? [0, 0, 0] : uhell[1]; };
  const klar = (H = at(3, 5), p = NKB, frø = 11) => { rnd = frø; vind = 5; sjo = 1; dyp = () => 300; K.set('S', newState()); const s = G('S'), b = s.boat; s.t = H * 60; s.lang = 'no'; s.tut = 0; s.energy = 100; b.type = 'bunntral'; K.applyVessel(); b.fuel = 300000; b.port = null; b.status = 'idle'; b.pos = {...p}; b.heading = 0; b.anch = null;
    s.lic = {id:'tral', hav:true, hl:'Torsketråltillatelse', kf:2, since:2026}; s.crew = []; s.hold = []; s.stock = {}; s.sets = []; s.plan = null; s.fleet = null; K.ensureFleet(); return s; };
  const gaa = (s, n, stop = () => false) => { let i = 0; for (; i < n && !stop(s); i++) K.step(); return i; };
  try {
  rent(true);
  // ---- the line before she shoots
  { klar(); const k = (a, b, q) => K.trwCheck(a, b, q).map(x => x.k), a = NKB, S = G('S');
    t.eq(k(a, bort(a, 14)), [], 'et slep på 14 mil på Nordkappbanken er lov');
    t.eq([k(a, bort(a, 2)), k(a, bort(a, 34))], [['kort'], ['langt']], 'for kort og for langt får hver sin grunn');
    const c = K.trwCheck(a, bort(a, 2))[0]; t.ok(/ikke på bunnen før/.test(c.no) && /300 m/.test(c.no), '… og den for korte sier hvor lang tid trålen bruker ned');
    dyp = p => p.x > a.x + 12 ? 30 : 300; t.eq(k(a, bort(a, 14)).sort(), ['bratt', 'grunt'], 'ei grunne på linja: for grunt og for bratt');
    dyp = p => 300 + Math.max(0, p.x - a.x) * 40; t.ok(k(a, bort(a, 14)).some(x => x === 'dypt' || x === 'bk1000'), 'dypere enn 1 000 m på enden'); dyp = () => 300;
    K.set('isLand', p => p.x > a.x + 12); t.eq(k(a, bort(a, 14)), ['land'], 'land på linja'); K.set('isLand', nm.isLand);
    const g = bort(a, 7); S.sets = [{id:'x', kind:'line', a:{x:g.x, y:g.y - 0.3}, b:{x:g.x, y:g.y - 4}}]; t.eq(k(a, bort(a, 14)), ['redskap'], 'en linelenke 300 m fra slepelinja stopper det'); S.sets[0].a.y = g.y - 0.6; t.eq(k(a, bort(a, 14)), [], '… og 600 m unna gjør den ikke det'); S.sets = [];
    K.set('mapReadyAt', () => false); t.eq(k(a, bort(a, 14)), ['kart'], 'uten kartet lastet svarer hun ikke ja'); K.set('mapReadyAt', nm.mapReadyAt);
    const st = K.trwCheck(STO, bort(STO, 14)); t.ok(st.some(x => x.k === 'trl56b' && /§ 56/.test(x.ref || '')), 'Storegga: § 56 b stopper henne, med paragrafen'); }
  // ---- who may shoot
  { const nei = f => { const s = klar(); f(s); const r = K.trwStart(bort(NKB, 14)); return r ? r.k : null; };
    t.eq([nei(() => {}), nei(s => { s.boat.type = 'autoliner'; K.applyVessel(); }), nei(s => { s.boat.anch = {x:0, y:0}; }), nei(s => { s.boat.slepT = s.t + 90; }), nei(s => { s.boat.fuel = 0; }), nei(() => { vind = 40; }), nei(s => { s.hold = [{sp:'sei', cls:2, kg:1400000, n:1, gut:true, iced:true, bled:true, frozen:true, hr:0, fresh:100}]; })],
      [null, 'ikketral', 'ligg', 'bot', 'drivstoff', 'vaer', 'full'], 'trålen skytes bare av en tråler som ligger stille og fri, med hel trål, diesel, plass og vær til det'); }
  // ---- a tow by the game's own clock, the player doing nothing: shooting, towing, hauling, the bag, and still on the ground after
  { const s = klar(), b = s.boat, mål = bort(NKB, 16), st = []; const r = K.trwStart(mål); t.eq(r, null, 'trålen settes ut');
    let deck = null, slep = null; const n = gaa(s, 900, x => { const k = x.boat.slep; if (!k) return true; if (st[st.length - 1] !== k.st) st.push(k.st); if (k.st === 'slep' && k.u === 60) slep = K.workCtx(); if (k.st === 'hal' && k.f > 0.5) deck = K.workCtx(); return false; });
    t.eq(st, ['skyt', 'slep', 'hal', 'sekk'], 'skyting, slep, haling og sekken, i den rekkefølgen'); const L = b.slepL || {};
    t.ok(n > 280 && n < 330 && L.min === n, `16 mil tar ${n} minutter i alt (4,2 timer i 3,8 knop, og halingen)`); t.ok(L.why === 'slutt' && Math.abs(L.nm - 16) < 0.3, `… hun haler ved enden av linja etter ${L.nm} mil`); t.ok(dist(b.pos, mål) < 0.05, '… og ligger der spilleren trykket');
    { const ut = s.stats.released || 0; t.ok(L.kg > 300 && KG(s) < L.kg + 1.5 && KG(s) > L.kg - 1.5 - 7.2 * ut, `fangsten er om bord: ${L.kg} kg, og bare den (${Math.round(KG(s) * 10) / 10} i lasten, ${ut} kveite under minstemålet sluppet)`); } K.step(); t.eq([b.status, !!b.slep, b.fishUntil], ['idle', false, null], 'minuttet etter ligger hun stille på feltet');
    t.ok(slep && slep.ror && !slep.haling && !slep.fiske, 'under slepet er det bare noen i styrhuset, og dekket er ledig'); t.ok(deck && deck.haling && deck.gk === 'tral' && deck.ror, '… og under halingen er folk på dekk'); t.ok(s.log.some(x => /Halet er om bord/.test(x.no)), 'dekksdagboka har halet');
    t.eq(K.lottFishery(b), 'hav', 'lotten for et fartøy over 28 m, til trålens egen tabell kommer (32b)');
    // (Codex, 23.12.2026: the biggest fish of the haul stood on the record wall as taken with the seine)
    { const R = Object.values(s.rec || {}); t.ok(R.length > 1 && R.every(r => r.how === 'tral') && K.REC_HOW.tral[0] === 'trål', `rekordfisken fra halet står som tatt med trål (${R.map(r => r.sp + ' ' + r.how).join(', ')})`); } }
  // ---- «Hal» at any time
  { const m = f => { const s = klar(); K.trwStart(bort(NKB, 16)); gaa(s, 900, f); const u = s.boat.slep.st, r = K.trwHaul(); gaa(s, 200, x => !x.boat.slep); return [u, r, s.boat.slepL.why, s.boat.slepL.u, s.boat.slepL.kg]; };
    const a = m(x => x.boat.slep.st === 'slep' && x.boat.slep.u === 90), b = m(x => x.boat.slep.f > 0.4 && x.boat.slep.st === 'skyt'); t.ok(a[0] === 'slep' && a[1] && a[2] === 'hal' && a[3] === 90 && a[4] > 50, `«Hal» etter halvannen time: ${a[4]} kg`); t.ok(b[0] === 'skyt' && b[3] === 0 && b[4] === 0, '«Hal» mens trålen er på vei ned: den kommer om bord igjen, uten fisk'); }
  // «Stopp fisket» takes the trawl in and loses nothing
  { const s = klar(); K.trwStart(bort(NKB, 16)); gaa(s, 200); s.boat.fishUntil = s.t; K.endFishing('done'); t.ok(s.boat.slep && s.boat.slep.st === 'hal' && s.boat.status === 'fishing', 'fisket stoppes midt i slepet: hun haler, fangsten går ikke tapt'); gaa(s, 200, x => !x.boat.slep); t.ok(KG(s) > 100, `… ${Math.round(KG(s))} kg om bord`); }
  // ---- the wheel in the hand (V6 A): the trawl follows, she cannot go faster than the trawl lets her, and let go of she goes on to the end
  { const s = klar(), b = s.boat; s.settings.manual = true; K.trwStart(bort(NKB, 16)); gaa(s, 10); t.ok(!K.helmCan(), 'mens trålen skytes, er rattet låst'); gaa(s, 60); t.ok(K.helmCan() && K.helmTake(), 'under slepet kan spilleren ta rattet'); t.ok(b.slep && s.helm.on && b.status === 'sailing' && s.helm.v > 3, '… og hun holder farten hun har');
    const DYN = G('DYN'); DYN.on = true; const u0 = b.slep.u, k0 = K.trwBagKg(b.slep); for (let i = 0; i < 60; i++){ b.v = 3.8; K.step(); } t.ok(b.slep && b.slep.u === u0 + 60 && K.trwBagKg(b.slep) > k0 && b.slep.hd, 'slepet går og fisker mens spilleren styrer');
    t.ok(K.trwCap(b) < 2.3 && K.trwCap({}) === Infinity, 'trålen holder igjen: høyst 4,2 knop med den ute'); const ror = K.workCtx(); t.ok(ror.ror && !ror.haling, '… og dekket er ledig');
    K.helmLeave(); t.eq([b.status, !!b.slep, s.helm.on], ['fishing', true, false], 'slipper spilleren rattet, går slepet videre av seg selv'); DYN.on = false; gaa(s, 600, x => !x.boat.slep); t.eq(b.slepL.why, 'slutt', '… til enden av linja'); }
  { const s = klar(), b = s.boat; s.settings.manual = true; K.trwStart(bort(NKB, 16)); gaa(s, 60); K.helmTake(); const DYN = G('DYN'); DYN.on = false; K.step(); K.step(); t.ok(b.slep && b.status === 'fishing', 'spillet lukkes med rattet i hånda: slepet går videre'); }
  // ---- the rules under way
  { const s = klar(), b = s.boat; K.trwStart(bort(NKB, 16)); gaa(s, 120); dyp = () => 30; gaa(s, 11, x => x.boat.slep.st === 'hal'); t.ok(b.slep.st === 'hal' && b.slep.why === 'regel' && /grunt/.test(b.slep.r[0]), 'blir det for grunt, haler hun og sier hvorfor'); }
  // ---- the weather: the trawl in first, then she lies to, and the catch is aboard
  { const s = klar(), b = s.boat; K.trwStart(bort(NKB, 16)); gaa(s, 150); vind = 35; K.step(); t.ok(b.slep && b.slep.st === 'hal' && b.slep.why === 'vaer' && !b.hove, 'over grensen for vinden haler hun først'); gaa(s, 200, x => x.boat.hove); t.ok(b.hove && !b.slep && KG(s) > 100, `… og legger seg bi når trålen er om bord, med ${Math.round(KG(s))} kg`); }
  // ---- a route cast off on with the trawl out
  { const s = klar(), b = s.boat, wp = bort(NKB, 60, 200); K.trwStart(bort(NKB, 16)); gaa(s, 150); s.plan = {wps:[{...wp, port:null, fish:0}], idx:0, speed:11}; b.status = 'sailing'; K.step(); t.ok(b.slep && b.slep.st === 'hal' && b.status === 'fishing' && s.plan, 'kaster hun loss på en rute med trålen ute, hales den først'); gaa(s, 200, x => !x.boat.slep); K.step(); K.step(); t.ok(b.status === 'sailing' && s.plan && KG(s) > 100, '… og så går hun ruta med fangsten om bord'); }
  // ---- moved by others, in port or at anchor there is no tow
  for (const [n, f] of [['slep', s => { s.boat.status = 'tow'; s.boat.tow = {}; }], ['motorstopp', null], ['anker', s => { s.boat.anch = {x:s.boat.pos.x, y:s.boat.pos.y}; }], ['flyttet', s => { s.boat.pos = bort(NKB, 40); }]]){ const s = klar(); K.trwStart(bort(NKB, 16)); gaa(s, 120); if (f){ f(s); K.trwWatch(s.boat); t.ok(!s.boat.slep && s.log.some(x => /Tråleslepet er avbrutt/.test(x.no)), `${n}: slepet er slutt, og dekksdagboka sier det`); }
    else { s.boat.prev = 'fishing'; s.boat.status = 'engine'; s.boat.engineUntil = s.t + 30; const u = s.boat.slep.u; gaa(s, 20); const v = s.boat.slep.u; gaa(s, 40); t.ok(v === u && s.boat.slep && s.boat.slep.u > u, 'motorstopp: slepet venter og går videre når motoren går'); } }
  t.ok((() => { const s = klar(); K.trwStart(bort(NKB, 16)); gaa(s, 120); K.mobHalt(); return !s.boat.slep; })(), 'mann over bord: slepet avbrytes');
  // ---- the catch: by the table, the same draws each time, and taken from the stock
  { const s = klar(), T = K.trwRate, H = at(4, 5), r = (sp, p, h = H, d = 300) => { dyp = () => d; const v = T(sp, K.trwPlace(p, h), h); dyp = () => 300; return v; };
    const snitt = (sp, p, h, d) => { let a = 0; for (let i = 0; i < 60; i++) a += r(sp, bort(p, 0.4 * i, i * 47), h + i * 5, d); return a / 60; };
    t.ok(snitt('hyse', NKB, H) > snitt('hyse', P(62.9, 3.5), H) * 5, 'hysa står på Nordkappbanken og ikke på Storegga i april'); t.ok(snitt('snabeluer', NKB, at(6, 5), 450) > 3 * snitt('snabeluer', NKB, at(6, 5), 175), 'snabelueren står dypt'); t.ok(snitt('sei', P(68.5, 12.5), at(2, 5)) > snitt('sei', NKB, at(2, 5)), 'seien i februar på Røstbanken');
    const kjør = () => { const x = klar(); K.trwStart(bort(NKB, 16)); gaa(x, 900, y => !y.boat.slep); return x; }, a = kjør(), b = kjør(); t.eq(a.boat.slepL, b.boat.slepL, 'samme slep to ganger gir samme fangst');
    const tatt = Object.values(a.stock).reduce((x, v) => x + (1 - v) * K.STK.K, 0), egen = SPECIES.blakveite.stk && a[SPECIES.blakveite.stk] ? Object.values(a[SPECIES.blakveite.stk]).reduce((x, v) => x + (1 - v), 0) : 0, felles = Object.entries(a.boat.slepL.sp).filter(x => !SPECIES[x[0]].stk).reduce((x, v) => x + v[1], 0);
    t.ok(tatt > 0.8 * felles && tatt < 1.15 * a.boat.slepL.kg, `fangsten er tatt av den felles bestanden: ${Math.round(tatt)} av ${felles} kg langs linja`); t.ok(Object.keys(a.stock).length >= 14, `… fordelt på ${Object.keys(a.stock).length} ruter, ikke ett sted`); void egen; }
  // ---- the sizes: what comes aboard has fish under the minimum size, landed and not thrown out, and the share is the grid's and the ground's
  { const s = klar(at(8, 10)), Z = K.trwSize('torsk', NKB, at(8, 10)); t.ok(Z.u > 0.01 && Z.u < 0.45 && Z.m > 1 && Z.m < 4, `torsken på Nordkappbanken i august: ${Z.m.toFixed(1)} kg i snitt, ${(100 * Z.u).toFixed(0)} % under minstemålet`);
    const us = []; for (let i = 0; i < 80; i++) us.push(K.trwSize('torsk', bort(NKB, 25 * (i % 9), i * 40), at(1 + i % 12, 10, 12, 2027 + i % 3)).u); us.sort((x, y) => x - y); t.ok(us[8] < 0.05 && us[72] > 0.12, `felt og måned gir fra ${(100 * us[8]).toFixed(0)} til ${(100 * us[72]).toFixed(0)} % (10. og 90. av 100)`);
    const S0 = TRW.sz; TRW.sz = 0; t.ok(K.trwSize('torsk', P(68.3, 12.1), at(2, 10, 12, 2031)).m > K.trwSize('torsk', P(74.3, 20), at(8, 10, 12, 2031)).m, 'skreien er større enn torsken ved Bjørnøya'); TRW.sz = S0;
    const k = {s:{...NKB}, p:{...NKB}, kg:{torsk:3000, hyse:1000}, u:200, km:20, t0:s.t, tot:4000, a:{...NKB}, b:{...NKB}}, x0 = K.trwUnder(k, at(8, 10)), TS = TRW.sz; TRW.sz = 0; const m0 = K.trwUnder({...k, p:bort(NKB, 60), s:bort(NKB, 60)}, at(8, 11)); TRW.sz = TS; t.ok(x0 >= 0 && m0 > 0.02 && m0 < 0.3, `§ 49 regnes i antall av torsk, hyse og sei: ${(100 * m0).toFixed(0)} %`); }
  { const s = klar(at(8, 10)), b = s.boat, un = G('trwUnder'); K.set('trwUnder', () => 0.22); try { K.trwStart(bort(NKB, 8)); gaa(s, 900, x => !x.boat.slep); } finally { K.set('trwUnder', un); } t.ok(b.slepL.un === 22 && s.log.some(x => /22 % .* under minstemålet.*Skift felt/.test(x.no)) && s.msgs.some(m => m.from === 'Regler' && /§ 49/.test(m.no)), 'over 15 % under minstemålet: rådet «Skift felt», i dagboka og på telefonen'); }
  // ---- corals and sponges (J-61-2019)
  { const s = klar(), b = s.boat; TRW.vme = [1, 1, 1]; K.trwStart(bort(NKB, 10)); gaa(s, 900, x => !x.boat.slep); rent(true); t.ok(b.vme && b.vme.k === 'svamp' && s.log.some(x => /svamp i halet, og grensen er 400/.test(x.no)), 'svamp i trålen i Barentshavet: hun stopper og melder'); const V = b.vme;
    t.ok(K.trwCheck(bort(V, 0.3), bort(V, 14)).some(x => x.k === 'vme') && !K.trwCheck(bort(V, 2.5), bort(V, 16)).some(x => x.k === 'vme'), '… og neste slep må ligge 2 nautiske mil unna'); }
  // ---- the trawl torn on the bottom, with and without the spare aboard
  { const revet = eq => { const s = klar(); s.equip = {...s.equip, ...eq}; TRW.hekt = [1, 0]; const d0 = TRW.dor; TRW.dor = 0; K.trwStart(bort(NKB, 16)); gaa(s, 900, x => !x.boat.slep); TRW.dor = d0; rent(true); return [s.boat.slepL.hk, s.boat.slepT - s.boat.slepL.t, !!s.equip.reservetral]; };
    t.eq([revet({}), revet({reservetral:true})], [['net', 480, false], ['net', 90, false]], 'trålen revner: åtte timer å bøte, halvannen med en reservetrål om bord, som da er brukt');
    t.ok(K.equipFits('reservetral', 'bunntral') && !K.equipFits('reservetral', 'autoliner') && !K.equipFits('reservedorer', 'sjarkny') && K.EQUIP.reservetral.price > 0, 'reservetrål og dører selges bare til et fartøy som kan tråle'); }
  // ---- a full bag, and a full hold
  { const s = klar(), q = TRW.q; TRW.q = 40; try { K.trwStart(bort(NKB, 20)); gaa(s, 900, x => !x.boat.slep); } finally { TRW.q = q; } t.ok(s.boat.slepL.why === 'full' && s.boat.slepL.kg >= 34000, `fangstsensorene: hun haler når sekken har ${s.boat.slepL.kg} kg`); const n = s.hold.reduce((a, x) => a + x.n, 0); t.ok(n > 5000 && s.hold.length < 80, `… ${n} fisk i ${s.hold.length} partier`); }
  // ---- saved in the middle and opened again: the same minutes and the same fish; the state small and whole
  { const ende = split => { let s = klar(); K.trwStart(bort(NKB, 16)); gaa(s, split); if (split){ const j = JSON.stringify(s); K.set('S', JSON.parse(j)); K.applyVessel(); s = G('S'); s.fleet = null; K.ensureFleet(); } gaa(s, 900, x => !x.boat.slep); return s.boat.slepL; };
    const a = ende(0); t.eq([12, 100, 265, 290].map(n => { const x = ende(n); return [x.min, x.kg]; }), [0, 0, 0, 0].map(() => [a.min, a.kg]), 'lagret midt i slepet og åpnet igjen: samme minutt og samme fangst');
    const s = klar(); K.trwStart(bort(NKB, 16)); let max = 0, hull = false; gaa(s, 900, x => { const k = x.boat.slep; if (!k) return true; const j = JSON.stringify(k); max = Math.max(max, j.length); if (/null/.test(j)) hull = true; return false; }); t.ok(max < 900 && !hull, `slepet er lite i lagringen (${max} tegn) og uten hull`); }
  // ---- what the others and the instruments see of her
  { const s = klar(), b = s.boat; K.trwStart(bort(NKB, 16)); gaa(s, 90); t.eq([K.colregOwnCls(b), K.dynSog(b).kn, K.driftVec(b)], ['fish', 3.8, null], 'under slepet er hun et fartøy som fisker, i 3,8 knop, og driver ikke');
    t.ok(!K.dropAnchor(true) && b.slep, 'ankeret kan ikke slippes med trålen ute'); t.ok(Array.isArray(K.startSet('line', {}, false, 0)), 'og annet redskap kan ikke settes'); }
  // ---- the admin's console only
  { klar(); t.ok(K.trwDev(14, 90) === null && !G('S').boat.slep, 'trwDev gjør ingenting for en spiller'); }
  } finally { Math.random = M0; rent(false); for (const [k, v] of keep) K.set(k, v); K.set('S', newState()); }
}
