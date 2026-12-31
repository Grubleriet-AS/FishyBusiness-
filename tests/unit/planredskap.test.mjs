// Gear in the sea that is on no place of the plan (Driftsplan 4 D4-1b no. 3, 31.12.2026): the place or the gear changed, or the plan made
// anew, while strings stood in the sea. Every place gets a new id then, and the day looked only for the strings of its own places, so the
// old ones stood for good, and «Hent redskapet» went out for nothing. Now they are hauled first (plan2Old, 06g-plan2.js), sailed to where
// they stand, and not set again there. Also: gear a radar found somewhere else, what the day says about gear adrift, lost or reported.
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, keep = {}, had = ['fmt', 'coordStr'].filter(n => !(n in globalThis));   // (the UI's, ui/02-format-state.js)
  if (had.includes('fmt')) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ','); if (had.includes('coordStr')) globalThis.coordStr = p => p.x.toFixed(2) + ', ' + p.y.toFixed(2);
  for (const n of ['isLand', 'depthF', 'ruBlockMsg', 'plan2TideMin', 'planJigRate', 'hsAt', 'hsWork', 'drLeg', 'drFetch', 'plan2RulesWhy', 'planFjord', 'startHaul', 'windAt', 'plan2WxAhead', 'depart', 'autoRestock', 'groundCheck']) keep[n] = K.get(n);
  try {
    S.lang = 'no'; S.tut = 0; S.cash = 1e6; S.t = 60 * 24 * 40 + 5 * 60;
    K.set('isLand', () => false); K.set('depthF', () => 80); K.set('ruBlockMsg', () => null); K.set('plan2TideMin', () => 0); K.set('planJigRate', () => 1); K.set('hsAt', () => 0.4); K.set('hsWork', () => 0.4); K.set('windAt', () => 3); K.set('groundCheck', () => null);
    K.set('plan2RulesWhy', () => null); K.set('drLeg', (o, a, ap, p) => ({w:[], h:K.kmTrue(a, p) / 13, d:K.kmTrue(a, p)}));
    const hands = [0, 1].map(i => Object.assign(K.genCrew(), {id:'h' + i, name:'A' + i + ' B', fatigue:5, bi:false, off:false, traits:[]}));
    const PL = K.PORTS.filter(p => p.mottak && !p.rorbu).sort((a, c) => a.p.y - c.p.y), pick = [PL[3], PL[PL.length >> 1], PL[PL.length - 4]];
    // the boat at the plant M with a plan on nets (or another gear) at its field 3 km out, searched
    const mk = (M, rig, type = 'sjark', crew = 2, xtra = {}) => { b.type = type; K.applyVessel(); S.crew = hands.slice(0, crew).map(c => ({...c})); if (crew){ K.setSkipper('h0'); if (crew > 1) K.setMate('h1'); } S.me = crew > 1 ? 'x' : S.cur; S.energy = 100; S.rest = null;
      b.status = 'port'; b.port = M.id; b.pos = {...M.p}; b.fuel = K.get('BOAT').fuelCap; b.gop = null; S.plan = null; S.hold = []; S.jobs = []; S.sets = []; S.gearLog = []; S.equip = {jukse:1}; S.pgear = K.newPGear(); S.pgear.kits.n = 8; b.rig = rig;
      const lk = rig === 'line' ? 'hyse' : null, pl = rig === 'juksa' ? {id:'ny', k:'juks', x:M.p.x + 3, y:M.p.y} : {id:'ny', k:'felt', x:M.p.x + 3, y:M.p.y, n:6, soak:rig === 'garn' ? 24 : 8, lk, sokT:S.t};
      const o = S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, rig, jig:rig === 'juksa', places:[pl], dep:5, rhythm:'day', wx:{wind:99, hs:99}, land:{mode:'port', port:M.id, when:'trip'}, ...xtra}); o.M = M.id; o.legs = {}; o.made = {key:K.plan2Key(o)}; o.on = true; o.run = {day:null, i:0, trip:null, wait:null}; return o; };
    const set = (M, id, fid, kind, hours, x = {}) => { const s = {id, vid:S.cur, kind, n:10, fid, a:{x:M.p.x + 5, y:M.p.y + 2}, b:{x:M.p.x + 5.4, y:M.p.y + 2}, tSet:S.t - hours * 60, acc:{}, dead:0, lost:null, cond:0.9, ...(kind === 'line' ? {lk:'hyse', hooks:1000} : {}), ...x}; S.sets.push(s); S.gearLog.push({id, vid:S.cur, kind, n:s.n, tSet:s.tSet, x:s.a.x, y:s.a.y, tHaul:null, lost:null}); return s; };
    const day = o => K.planDay(o, S.t / 60, K.plan2State(o)), hauls = d => d.steps.filter(s => s.k === 'trekk').map(s => s.old || s.pid), said = (d, id) => (d.skipped.find(x => x.id === id) || {}).no || '';
    for (const M of pick){
      // 1. the plan was made anew with nets in the sea: hauled first, not set again there; then the plan's own field
      let o = mk(M, 'garn'); set(M, 'g1', 'gammel', 'garn', 30); let d = day(o), k = hauls(d), st = d.steps.find(s => s.old === 'set:g1');
      t.ok(k[0] === 'set:g1' && st && !st.reset && st.n === 10, M.name + ': garnene fra planen før trekkes først, og settes ikke der igjen', d.steps.map(s => s.k + ':' + (s.pid || '')));
      t.ok(d.steps.some(s => s.k === 'sett' && s.pid === 'ny' && s.n === 6), M.name + ': og settes på den nye plassen samme dag');
      // 2. the trip goes to where they stand, and the act names the string
      const T = K.plan2Trip(o, d, 1), w = T && T.wps && T.wps.find(x => x.act && x.act.only === 'haul');
      t.ok(w && w.act.old === 'set:g1' && w.act.fid === 'gammel' && w.act.kind === 'garn' && w.act.final === true && Math.abs(w.x - S.sets[0].a.x) < 1e-9 && Math.abs(w.y - S.sets[0].a.y) < 1e-9, M.name + ': turen går dit de står', w && [w.x, w.y, w.act]);
      let hauled = null, reset = null; K.set('startHaul', (id, r) => { hauled = id; reset = r; return null; }); K.gearCycle(w || {x:0, y:0, act:{kind:'garn', only:'haul'}}, 0); t.ok(hauled === 'g1' && !reset, M.name + ': og det er den lenka som trekkes', [hauled, reset]);
      // 3. another gear on the new plan: the old is hauled all the same
      for (const [rig, kind, h] of [['line', 'garn', 30], ['garn', 'line', 12], ['juksa', 'garn', 30]]){ o = mk(M, rig); set(M, 'g2', 'gammel', kind, h); d = day(o); t.ok(hauls(d).includes('set:g2') && d.steps.find(s => s.old === 'set:g2').kind === kind, M.name + ': plan med ' + rig + ', ' + kind + ' i sjøen: trekkes', d.steps.map(s => s.k + ':' + (s.pid || ''))); }
    }
    const M = pick[1];
    // 4. the soak is kept; what the player set by hand is the player's until it has stood past the longest soak of its kind
    { let o = mk(M, 'garn'); set(M, 'g3', 'gammel', 'garn', 3); let d = day(o); t.ok(!hauls(d).includes('set:g3') && /ståtida/.test(said(d, 'set:g3')), 'satt for tre timer siden: står til ståtida er ute, og dagen sier det', said(d, 'set:g3'));
      o = mk(M, 'garn'); set(M, 'g4', null, 'garn', 30); d = day(o); const early = hauls(d).includes('set:g4'); o = mk(M, 'garn'); set(M, 'g4', null, 'garn', 70); d = day(o); t.ok(!early && hauls(d).includes('set:g4'), 'satt for hånd: planen rører det ikke før det har stått over lengste ståtid', [early, hauls(d)]); }
    // 5. what she cannot haul stays, with the reason; the wrasse pots are never touched
    { let o = mk(M, 'juksa', 'sjark', 0); set(M, 'g5', 'gammel', 'garn', 40); let d = day(o); t.ok(!hauls(d).length && /to om bord/.test(said(d, 'set:g5')), 'alene om bord: garnene blir stående, og dagen sier hvorfor', said(d, 'set:g5'));
      o = mk(M, 'garn'); set(M, 'p1', null, 'teine', 500, {pot:'lep'}); d = day(o); t.ok(!hauls(d).includes('set:p1') && !d.skipped.some(x => x.id === 'set:p1'), 'leppefiskteinene er spillerens egne');
      o = mk(M, 'garn'); set(M, 'p2', 'gammel', 'teine', 60, {pot:'big'}); d = day(o); const no = said(d, 'set:p2'); S.equip.teinehaler = true; d = day(o); t.ok(/teinehaler/.test(no) && hauls(d).includes('set:p2'), 'teiner uten teinehaler blir stående, med haleren trekkes de', no); }
    // 6. far off: too long for a day's trip
    { const o = mk(M, 'garn'); set(M, 'g6', 'gammel', 'garn', 30, {a:{x:M.p.x + 300, y:M.p.y}, b:{x:M.p.x + 300.4, y:M.p.y}}); const d = day(o); t.ok(!hauls(d).includes('set:g6') && /langt unna/.test(said(d, 'set:g6')), '300 km unna: planen går ikke dit, og sier det', said(d, 'set:g6')); }
    // 7. no way there: the plan does not wait for the way for good, the day goes on without it
    { const o = mk(M, 'garn'); S.pgear.nets = [{id:'n1', mesh:180, ty:'bunn', n:6, cond:1, max:0.95}]; const s = set(M, 'g7', 'gammel', 'garn', 30); K.set('drLeg', (o2, a, ap, p) => Math.hypot(a.x - s.a.x, a.y - s.a.y) < 1e-6 || Math.hypot(p.x - s.a.x, p.y - s.a.y) < 1e-6 ? null : {w:[], h:1, d:10});
      K.set('drFetch', (o2, need) => { for (const q of need) o2.legs[K.drLK(q.a, q.ap, q.b, q.bp)] = {none:true, t:S.t}; }); K.set('depart', () => { b.status = 'sailing'; b.port = null; return true; }); K.set('autoRestock', () => {});
      let n = 0, off = null; for (; n < 60 && !S.plan; n++){ K.plan2Step(S.t / 60); S.t++; } off = S.plan && S.plan.wps.filter(x => x.act).map(x => x.act.fid);
      t.ok(off && !off.includes('set:g7') && off.includes('ny'), 'ingen vei til det gamle redskapet: hun går til plassen sin innen timen', {n, off, wait:o.run && o.run.wait && o.run.wait.no}); K.set('drLeg', (o2, a, ap, p) => ({w:[], h:K.kmTrue(a, p) / 13, d:K.kmTrue(a, p)})); K.set('drFetch', keep.drFetch); }
    // 8. «Hent redskapet» after the place was changed: all of it, whatever the soak; off when only what she cannot haul is left
    { let o = mk(M, 'garn'); o.fetch = true; set(M, 'g8', 'gammel', 'garn', 3); set(M, 'g9', null, 'garn', 2, {a:{x:M.p.x + 6, y:M.p.y}, b:{x:M.p.x + 6.4, y:M.p.y}}); const d = day(o); t.eq(hauls(d).slice().sort(), ['set:g8', 'set:g9'], '«Hent redskapet» henter alt som står, også etter at stedet er endret');
      o = mk(M, 'garn'); o.fetch = true; set(M, 'p3', null, 'teine', 500, {pot:'lep'}); K.plan2Boundary(o, S.t / 60); t.ok(!o.on && !o.fetch, 'bare det planen ikke kan hente, står igjen: planen slås av i stedet for å gå ut om og om igjen', o.run && o.run.wait); }
    // 9. found adrift by a radar: fetched where it lies, and the field itself is free
    { const o = mk(M, 'garn'); set(M, 'g10', 'ny', 'garn', 40, {found:S.t - 60, a:{x:M.p.x + 9, y:M.p.y}, b:{x:M.p.x + 9.4, y:M.p.y}}); const d = day(o), T = K.plan2Trip(o, d, 1), w = T.wps.find(x => x.act && x.act.only === 'haul');
      t.ok(hauls(d)[0] === 'set:g10' && w && Math.abs(w.x - (M.p.x + 9)) < 1e-9, 'funnet på drift: hun går dit det ligger, ikke til feltet', [hauls(d), w && w.x - M.p.x]); t.ok(d.steps.some(s => s.k === 'sett' && s.pid === 'ny'), 'og setter garnene på feltet igjen'); }
    // 10. the ocean vessel's lenker: hauled when due, back to the magazines
    { const o = mk(M, 'line', 'autoliner', 0); o.rig = 'line'; o.places = [{id:'ny', k:'felt', x:M.p.x + 30, y:M.p.y, n:2, soak:6, lk:'auto', sokT:S.t}]; b.status = 'idle'; b.port = null; b.pos = {x:M.p.x + 28, y:M.p.y}; const pg = S.pgear; K.autoL(pg); K.careInit(pg); K.baitOf(pg).saury = 3000; pg.hooks = 30000;
      set(M, 'a1', 'gammel', 'line', 9, {lk:'auto', n:2, hooks:16000, a:{x:M.p.x + 25, y:M.p.y}, b:{x:M.p.x + 35, y:M.p.y}}); const st = Object.assign(K.plan2State(o), {lag:2}), d = K.planDay(o, S.t / 60, st), h = d.steps.find(s => s.old === 'set:a1');
      t.ok(h && h.k === 'trekk' && !h.reset && !d.steps.some(s => s.k === 'sett' && s.pid === 'set:a1'), 'autolinen fra et felt planen ikke har lenger: trekkes inn på magasinene', d.steps.map(s => s.k + ':' + (s.pid || '')).slice(0, 8));
      // (set an hour ago: she waits by it, and the wait too names a real place of the plan, for a build from before this reads the day in the save)
      S.sets = []; set(M, 'a2', 'gammel', 'line', 1, {lk:'auto', n:2, hooks:16000, a:{x:M.p.x + 25, y:M.p.y}, b:{x:M.p.x + 35, y:M.p.y}}); const d2 = K.planDay(o, S.t / 60, Object.assign(K.plan2State(o), {lag:2})), v = d2.steps.find(s => s.k === 'vent' && s.old === 'set:a2');
      t.ok(!!v && d2.steps.every(s => s.pid == null || o.places.some(q => q.id === s.pid)), M.name + ': ventingen ved ei autoline fra før peker også på en av planens egne plasser', d2.steps.map(s => s.k + ':' + (s.pid || '')).slice(0, 8));
      const T2 = K.plan2Trip(o, d2, 1), w2 = T2 && T2.wps && T2.wps.find(x => !x.act && x.fish > 0); t.ok(!!w2 && Math.abs(w2.x - S.sets[0].a.x) < 1e-9, M.name + ': og hun venter der lina står', w2);
      t.ok(!!v && /redskapet fra før/.test((K.planDayText(o, d2).find(x => /Venter ved/.test(x.no || x[0] || '')) || {}).no || JSON.stringify(K.planDayText(o, d2))), M.name + ': og det står i planen'); }
    // 10b. «Hent redskapet» on the snow crab vessel: her strings are q.id#k, never a place's own id, and the plan goes on until they are in
    { const sno = fid => { const o = mk(M, 'teiner', 'snokrabbe', 0); o.rig = 'teiner'; o.places = [{id:'ny', k:'felt', x:M.p.x + 30, y:M.p.y, n:2, soak:168, sokT:S.t}]; b.status = 'idle'; b.port = null; b.pos = {x:M.p.x + 28, y:M.p.y}; o.fetch = true; set(M, 's1', fid, 'teine', 200, {pot:'sno', n:200, a:{x:M.p.x + 30, y:M.p.y}, b:{x:M.p.x + 35, y:M.p.y}}); return o; };
      let o = sno('ny#0'); K.plan2Boundary(o, S.t / 60); const st = o.run && o.run.day ? o.run.day.steps : []; t.ok(o.on && o.fetch && K.p2Sno(o), M.name + ': snøkrabbebåten henter teinene: planen er på så lenge lenkene hennes står', {on:o.on, fetch:o.fetch}); t.ok(st.some(x => x.k === 'trekk' && x.fid === 'ny#0' && !x.reset), 'og dagen trekker dem uten å sette igjen', st.map(x => x.k));
      o = sno('gammel#3'); K.plan2Boundary(o, S.t / 60); t.ok(o.on && o.run && o.run.day && o.run.day.steps.some(x => x.k === 'trekk' && x.fid === 'gammel#3'), 'også ei lenke fra planen før', {on:o.on});
      S.sets = []; K.plan2Boundary(o, S.t / 60); t.ok(!o.on && !o.fetch, 'når alt er inne, er planen av'); }
    // 11. what the day says when a field has no gear: adrift, lost, reported, or none aboard
    { const o = mk(M, 'garn'); const why = () => said(day(o), 'ny'); t.ok(/ingen garn om bord/.test(why()), 'ingen garn i det hele tatt', why());
      const s = set(M, 'g11', 'ny', 'garn', 40, {a:{x:M.p.x + 5, y:M.p.y + 3}, b:{x:M.p.x + 5.4, y:M.p.y + 3}}); K.gearAdrift(s, 5000); S.t += 600; let w = why(); t.ok(/Meld det til Kystvakten/.test(w) && !/ingen garn om bord/.test(w), 'tapt 3 km fra feltet, uten radar i rederiet: tapt og skal meldes', w);
      S.equip.radar = true; K.storeVessel(K.curVessel()); w = why(); t.ok(/driver/.test(w) && /38 timer/.test(w) && !/Meld/.test(w), 'med radar i rederiet: på drift, og hvor lenge det kan finnes', w);
      S.t += 48 * 60; K.gearDriftHour(s, S.t / 60, () => false); w = why(); t.ok(/gikk tapt/.test(w) && /Meld/.test(w), 'etter fristen: tapt, skal meldes', w);
      K.reportLost('g11'); w = why(); t.ok(/gikk tapt/.test(w) && !/Meld/.test(w) && /utstyrsbutikken/.test(w), 'meldt: den ber ikke om det igjen, men sier hvor nytt kjøpes', w);
      S.t += 20 * 1440; t.ok(/ingen garn om bord/.test(why()), 'et tap for lenge siden er ikke grunnen lenger', why()); S.equip.radar = false; K.storeVessel(K.curVessel()); }
    // 11b. the day is kept in the save: a build from before looks a haul's place up by pid, so pid is a place of the plan for every step
    { const o = mk(M, 'garn'); set(M, 'g13', 'gammel', 'garn', 30); const d = day(o); t.ok(d.steps.some(s => s.old) && d.steps.every(s => s.pid == null || o.places.some(q => q.id === s.pid)), 'dagen i lagringen peker bare på planens egne plasser: forrige utgave leser den også', d.steps); }
    // 11c. so is the trip under way: the build from before finds a string by its own field id, or the nearest of the kind when it was set by hand
    { const prev = (a, w) => K.mySets().find(x => a.fid && x.fid === a.fid) || K.mySets().find(x => x.kind === a.kind && K.segDist(w, x.a, x.b) < 0.5 && (!a.fid || !x.fid));
      for (const [fid, kind, rig, h, x] of [['gammel', 'garn', 'garn', 30], [null, 'garn', 'garn', 70], ['gammel', 'garn', 'line', 30], ['ny', 'garn', 'garn', 40, {found:S.t - 60, a:{x:M.p.x + 9, y:M.p.y}, b:{x:M.p.x + 9.4, y:M.p.y}}]]){ const o = mk(M, rig); set(M, 'g14', fid, kind, h, x || {}); const w = (K.plan2Trip(o, day(o), 1).wps || []).find(z => z.act && z.act.only === 'haul');
        t.ok(w && (prev(w.act, w) || {}).id === 'g14' && !/^set:/.test(w.act.fid || ''), 'turen i lagringen: forrige utgave finner lenka (' + [fid, kind, rig] + ')', w && w.act); }
      // (and this build hauls the string itself, not another by it, and none when it is gone)
      const o = mk(M, 'garn'); set(M, 'g15', null, 'garn', 70); set(M, 'g16', null, 'garn', 80, {a:{x:M.p.x + 5.1, y:M.p.y + 2}, b:{x:M.p.x + 5.5, y:M.p.y + 2}}); const W = K.plan2Trip(o, day(o), 1).wps.filter(z => z.act && z.act.only === 'haul'), got = []; K.set('startHaul', id => { got.push(id); return null; }); for (const w of W) K.gearCycle(w, 0); S.sets = S.sets.filter(z => z.id !== 'g15'); const why = K.gearCycle(W.find(w => w.act.old === 'set:g15'), 0);
      t.ok(got.slice().sort().join() === 'g15,g16' && why && got.length === 2, 'to lenker tett ved hverandre: hver sin, og ingen når lenka er borte', [got, why]); K.set('startHaul', keep.startHaul); }
    // 11d. the pots hauled go out again on the plan's field only with bait for them: bought before she leaves, or they stay aboard
    { const pots = bait => { const o = mk(M, 'teiner'); o.rig = 'teiner'; o.places = [{id:'ny', k:'felt', x:M.p.x + 3, y:M.p.y, n:6, soak:24, sokT:S.t}]; S.equip.teinehaler = true; const pg = S.pgear; for (const k in pg.pots) pg.pots[k] = 0; for (const k of Object.keys(K.baitOf(pg))) K.baitOf(pg)[k] = 0; K.baitOf(pg).makrell = bait; set(M, 'p5', 'gammel', 'teine', 60, {pot:'big'}); return o; }, ks = d => d.steps.map(s => s.k), pb = K.get('GPRICE').potBait;
      let o = pots(0), d = day(o), k = ks(d); t.ok(k.includes('trekk') && k.includes('sett') && k.indexOf('agn') >= 0 && k.indexOf('agn') < k.indexOf('sett'), 'teinene fra før, uten agn: agnet kjøpes før de settes på den nye plassen', k);
      o = pots(0); o.M = null; o.land = {mode:'near', port:null, when:'trip'}; d = day(o); t.ok(ks(d).includes('trekk') && !ks(d).includes('sett'), 'ikke noe sted å kjøpe agn: de trekkes, men settes ikke', ks(d));
      o = pots(3 * pb); o.M = null; d = day(o); const st = d.steps.find(s => s.k === 'sett'); t.ok(st && st.n === 3, 'agn til tre: tre settes', d.steps.map(s => s.k + (s.n || '')));
      o = pots(40 * pb); d = day(o); k = ks(d); t.ok(d.steps.some(s => s.k === 'sett' && s.n === 6) && (k.indexOf('agn') < 0 || k.indexOf('agn') > k.indexOf('sett')), 'agn nok om bord: ut med en gang', k); }
    // 12. the plan's own strings: the day is laid as before
    { const o = mk(M, 'garn'); set(M, 'g12', 'ny', 'garn', 30, {a:{x:M.p.x + 3, y:M.p.y}, b:{x:M.p.x + 3.4, y:M.p.y}}); const d = day(o); t.eq(hauls(d), ['ny'], 'planens egen lenke er som før'); }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; S.ops = null; S.plan = null; S.sets = []; b.type = 'sjark'; K.applyVessel(); }
}
