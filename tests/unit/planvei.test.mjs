// «Finner veien …» for days (Driftsplan 4 D4-1b no. 5, 31.12.2026): players' boats stood so for up to seven days, and the plan said nothing.
// Found: jigging, she ran straight back up to where she began, also over an islet, and lay on it when the fishing ended; and the plan asked
// for a way that is not there every ten minutes for good. And in a company the way was looked for with the draught of the boat followed, not
// with that of the boat it was for. Here the map is stubbed (land where the case says), and the plan is played minute by minute.
export const stubs = {setTimeout:(f, ms) => setTimeout(f, ms), clearTimeout:h => clearTimeout(h)};   // (the plan's search waits its turn by it, drRoute)
export default async function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, keep = {}, had = ['fmt'].filter(n => !(n in globalThis));
  if (had.length) globalThis.fmt = (x, d) => (+x).toFixed(d || 0).replace('.', ',');
  const put = (n, f) => { if (!(n in keep)) keep[n] = K.get(n); K.set(n, f); }, km = (p, q) => Math.hypot(p.x - q.x, p.y - q.y);
  try {
    S.lang = 'no'; S.tut = 0; S.cash = 1e6; S.t = 60 * 24 * 40 + 5 * 60; let isl = null, shut = () => false, asked = [];   // (isl: an islet {x, y, r}; shut(a, b, ap, bp): no way between the two)
    put('isLand', p => !!isl && km(p, isl) < isl.r); put('depthF', p => isl && km(p, isl) < isl.r ? 0 : 80); put('coastDist', p => isl ? Math.max(0, km(p, isl) - isl.r) : 9); put('inHarbour', () => false); put('tideH', () => 0); put('approachPath', () => []);
    put('ruBlockMsg', () => null); put('plan2TideMin', () => 0); put('planJigRate', () => 1); put('hsAt', () => 0.4); put('hsWork', () => 0.4); put('windAt', () => 3); put('plan2WxAhead', () => ({ok:true, w:3, h:0.4, wind:99, hs:99, lim:99})); put('plan2RulesWhy', () => null); put('autoRestock', () => {});
    put('groundCheck', (a, c) => { if (shut(a, c, null, null)) return c; for (let i = 0; i <= 40; i++){ const q = {x:a.x + (c.x - a.x) * i / 40, y:a.y + (c.y - a.y) * i / 40}; if (isl && km(q, isl) < isl.r) return q; } return null; });
    put('depart', () => { b.status = 'sailing'; b.port = null; return true; });
    // (the search as the game stores it, answered at once: none from or to land, nor where the case shuts it)
    const fetch = (o, need) => { for (const q of need){ const k = K.drLK(q.a, q.ap, q.b, q.bp), L = o.legs[k]; if (L && (!L.none || S.t - (L.t || 0) < 60)) continue; asked.push(k); const no = (!q.ap && isl && km(q.a, isl) < isl.r) || (!q.bp && isl && km(q.b, isl) < isl.r) || shut(q.a, q.b, q.ap, q.bp);
      K.drLegPut(o, k, no ? {why:['Fant ingen rute dit.', 'Found no route there.']} : {wps:[{x:(q.a.x + q.b.x) / 2, y:(q.a.y + q.b.y) / 2}, {x:q.b.x, y:q.b.y}]}, q.a, q.b); } };
    put('drFetch', fetch);
    const hands = [0, 1].map(i => Object.assign(K.genCrew(), {id:'h' + i, name:'A' + i + ' B', fatigue:5, bi:false, off:false, traits:[]}));
    const PL = K.PORTS.filter(p => p.mottak && !p.rorbu).sort((a, c) => a.p.y - c.p.y), pick = [PL[3], PL[PL.length >> 1], PL[PL.length - 4]];
    // the boat with two jig places 3 km off, lying at sea at `at`, or at the plant
    const mk = (M, at) => { S.t = 60 * (24 * Math.ceil(S.t / 1440) + 5); b.type = 'sjark'; K.applyVessel(); S.crew = hands.map(c => ({...c})); K.setSkipper('h0'); K.setMate('h1'); S.me = 'x'; S.energy = 100; S.home = M.id; isl = null; shut = () => false; asked = [];
      b.status = at ? 'idle' : 'port'; b.port = at ? null : M.id; b.pos = at ? {...at} : {...M.p}; b.fuel = K.get('BOAT').fuelCap; b.gop = b.anch = b.hove = null; S.plan = null; S.hold = []; S.jobs = []; S.sets = []; S.equip = {jukse:1}; b.rig = 'juksa'; S.log = []; S.msgs = [];
      const o = S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:M.p.x + 3, y:M.p.y}, {id:'b', k:'juks', x:M.p.x, y:M.p.y + 3}], dep:5, rhythm:'day', wx:{wind:99, hs:99}, land:{mode:'port', port:M.id, when:'trip'}}); o.M = M.id; o.legs = {}; o.made = {key:K.plan2Key(o)}; o.on = true; K.storeVessel(K.curVessel()); return o; };
    const play = (o, n) => { let i = 0; for (; i < n && !S.plan; i++){ K.plan2Step(S.t / 60); S.t++; } return {i, wait:o.run && o.run.wait && o.run.wait.no, k:o.run && o.run.wait && o.run.wait.k, log:(o.log || []).map(e => e.kind + ':' + e.k + ':' + e.no)}; };
    const goes = () => S.plan ? S.plan.wps.filter(w => w.fish > 0).map(w => [+w.x.toFixed(2), +w.y.toFixed(2)]) : null;
    for (const M of pick){
      // 1. on an islet: pulled off it by herself, and out to fish within the half hour (before: for good)
      { const at = {x:M.p.x + 1.5, y:M.p.y + 1.5}, o = mk(M, at); isl = {...at, r:0.03}; const r = play(o, 180);
        t.ok(S.plan && r.i <= 40 && km(b.pos, at) >= 0.03 && km(b.pos, at) < 0.07, M.name + ': båten ligger på en holme: planen drar henne ut og går videre', {min:r.i, km:km(b.pos, at), wait:r.wait});
        t.ok(r.log.some(x => /^err:land:/.test(x)) && o.on, M.name + ': og det står i planens logg', r.log); }
      // 2. no way to one of the places: the other is fished the same day, and the day says why
      { const o = mk(M); shut = (a, c, ap, bp) => !bp && km(c, o.places[0]) < 0.01 || !ap && km(a, o.places[0]) < 0.01; const r = play(o, 180), g = goes();
        t.ok(g && g.length && g.every(q => q[0] === +o.places[1].x.toFixed(2)), M.name + ': ingen vei til den ene plassen: hun fisker på den andre', {min:r.i, g, wait:r.wait});
        t.ok(o.run.day.skipped.some(x => x.id === 'a' && /ingen vei/.test(x.no)), M.name + ': og dagen sier hvorfor den er utelatt', o.run.day.skipped); }
    }
    const M = pick[1];
    // 3. inland, farther than she can be pulled: out to safe water, as «Sitter båten fast?»
    { const at = {x:M.p.x + 1.5, y:M.p.y + 1.5}, o = mk(M, at); isl = {...at, r:0.2}; S.unstuckAt = 77; const r = play(o, 180); t.ok(S.plan && r.i <= 40 && km(b.pos, at) > 0.39, 'langt inne på land: ut på trygt vann', {min:r.i, km:km(b.pos, at), wait:r.wait}); t.eq(S.unstuckAt, 77, 'og «Sitter båten fast?» er ikke brukt opp'); }
    // 4. in the water, but shut in: no way to the place nor home
    { const at = {x:M.p.x + 1.5, y:M.p.y + 1.5}, o = mk(M, at); shut = (a, c, ap) => !ap && km(a, at) < 0.31; const r = play(o, 240); t.ok(S.plan && r.i <= 60 && km(b.pos, at) >= 0.29, 'innestengt i en kile: ut på trygt vann, og videre', {min:r.i, km:km(b.pos, at), wait:r.wait}); }
    // 5. at sea with a way home but none to the place: she is not moved
    { const at = {x:M.p.x + 1.5, y:M.p.y + 1.5}, o = mk(M, at); shut = (a, c, ap, bp) => !bp && km(c, o.places[0]) < 0.01 || !ap && km(a, o.places[0]) < 0.01; const r = play(o, 240); t.ok(S.plan && km(b.pos, at) < 0.01 && !goes().some(q => q[0] === +o.places[0].x.toFixed(2)), 'veien hjem finnes: båten flyttes ikke, plassen utelates', {min:r.i, g:goes(), wait:r.wait}); }
    // 6. round by the plan's other place, when only the straight way is missing
    { const o = mk(M); shut = (a, c, ap, bp) => ap === M.id && !bp && km(c, o.places[0]) < 0.01; const P = o.places; fetch(o, [{a:M.p, ap:M.id, b:P[1], bp:null}, {a:P[1], ap:null, b:P[0], bp:null}, {a:P[0], ap:null, b:P[1], bp:null}, {a:P[0], ap:null, b:M.p, bp:M.id}, {a:P[1], ap:null, b:M.p, bp:M.id}]);
      const r = play(o, 180), L = o.legs[K.drLK(M.p, M.id, P[0], null)]; t.ok(S.plan && goes().some(q => q[0] === +P[0].x.toFixed(2)) && L && !L.none && L.w.some(z => Math.abs(z[0] - P[1].x) < 0.001 && Math.abs(z[1] - P[1].y) < 0.001), 'veien går om den andre plassen', {min:r.i, L, g:goes()}); }
    // 6b. the same with nothing kept: the search in the ring begins at the first place, and the way to the others was never asked for (played
    // with the real chart, planveien.py: the plan found no way for as long as the first place had none, though the next lay a straight hop off)
    { const o = mk(M), P = o.places; o.sok = {cand:[[P[0].x, P[0].y], [P[1].x, P[1].y]], reach:{a:[0, 1], b:[0, 1]}, track:{basic:[[P[0].x + 0.5, P[0].y]]}, end:{basic:'a'}, seen:{basic:[0, 1]}, km:{basic:1}, lay:{}}; shut = (a, c, ap, bp) => ap === M.id && !bp && km(c, P[0]) < 0.01;
      const r = play(o, 180), L = o.legs[K.drLK(M.p, M.id, P[0], null)]; t.ok(S.plan && r.i <= 40 && L && !L.none && o.run.day.steps.some(x => x.k === 'sok') && !o.run.day.skipped.length, 'letingen begynner på plassen uten rett vei: hun går dit om den andre', {min:r.i, L, wait:r.wait});
      const o2 = mk(M), P2 = o2.places; o2.sok = {cand:[[P2[0].x, P2[0].y], [P2[1].x, P2[1].y]], reach:{a:[0, 1], b:[0, 1]}, track:{basic:[[P2[0].x + 0.5, P2[0].y]]}, end:{basic:'a'}, seen:{basic:[0, 1]}, km:{basic:1}, lay:{}}; shut = (a, c, ap, bp) => !bp && km(c, P2[0]) < 0.01 || !ap && km(a, P2[0]) < 0.01;
      const r2 = play(o2, 180), g = goes(); t.ok(g && g.length && g.every(q => q[0] === +P2[1].x.toFixed(2)) && !o2.run.day.steps.some(x => x.k === 'sok'), 'ingen vei dit i det hele tatt: den andre fiskes uten leting', {min:r2.i, g, wait:r2.wait}); }
    // 7. no way anywhere: said, the plan stays on, tried again every hour and not every ten minutes; and off she goes when the way opens
    { const o = mk(M, {x:M.p.x + 1.5, y:M.p.y + 1.5}); shut = () => true; const r = play(o, 1440); t.ok(o.on && !S.plan && /ingen vei/.test(r.wait || ''), 'ingen vei noe sted: planen sier det og er fortsatt på', r); t.ok(r.log.some(x => /ingen vei/.test(x)), 'og det står i loggen', r.log);
      const n = asked.length; play(o, 1440); t.ok(asked.length - n <= 80, 'den spør ikke hvert tiende minutt døgnet rundt', asked.length - n); shut = () => false; const r2 = play(o, 1500); t.ok(!!S.plan, 'når veien finnes igjen, går hun av seg selv', r2); }
    // 8. the search itself fails (the map is not in): the wait goes on, as before, and is said after three hours
    { const o = mk(M); K.set("drFetch", (o2, need) => { for (const q of need) o2.legs[K.drLK(q.a, q.ap, q.b, q.bp)] = {none:true, t:S.t}; }); const r = play(o, 5 * 60); t.ok(!S.plan && r.k === 'route' && !o.run.day.skipped.length, 'kartet er ikke hentet: ingen plass utelates', r); t.ok(r.log.some(x => /^stall:w:route:/.test(x)), 'og etter tre timer sier planen at den ikke finner veien', r.log); K.set('drFetch', fetch); }
    // 9. a save from before: the leg not found is there without the reason, she lies on the islet
    { const at = {x:M.p.x + 1.5, y:M.p.y + 1.5}, o = mk(M, at); isl = {...at, r:0.03}; o.seaFrom = {...at}; for (const p of o.places) o.legs[K.drLK(at, null, p, null)] = {none:true, t:S.t - 20}; const r = play(o, 300); t.ok(S.plan && r.i <= 90, 'en båt som alt sto fast i lagringen, kommer løs av seg selv', {min:r.i, wait:r.wait}); }
    // 10. jigging, she has drifted round an islet: never back over it
    { const o = mk(M, {x:M.p.x + 2, y:M.p.y}); void o; S.ops = null; const home = {...b.pos}; isl = {x:home.x + 0.25, y:home.y, r:0.04}; b.status = 'fishing'; b.pos = {x:home.x + 0.5, y:home.y}; b.driftHome = {...home, st:'fishing', said:false}; put('dynDrift', () => ({e:0.4, n:0, v:0.4, a:0})); put('curBoat', () => ({tx:0, ty:0})); put('helmOn', () => false);
      let on = false, far = 0; for (let i = 0; i < 30; i++){ S.t++; K.lieDrift(S.t / 60); on = on || km(b.pos, isl) < isl.r; far = Math.max(far, km(b.pos, home)); } t.ok(!on && km(b.pos, home) > 0.4, 'land imellom: hun kjører ikke over holmen', {on, km:km(b.pos, home)});
      isl = null; b.driftHome = {...home, st:'fishing', said:false}; b.pos = {x:home.x + 0.5, y:home.y}; b.drv = null; let min = 9; for (let i = 0; i < 12; i++){ S.t++; K.lieDrift(S.t / 60); min = Math.min(min, km(b.pos, home)); } t.ok(min < 0.3, 'åpent vann: opp igjen som før', min); }
    // 11. the search keeps the draught of the boat it is for, whichever boat is followed
    { mk(M); S.ops = null; const A = K.curVessel(), B = K.newVesselObj('kyst21', M.id, null), V = K.VESSELS, need = d => +(d + K.get('LEIA').minOver).toFixed(2); put('leiaIceSet', () => ({on:false})); put('leiaTideCredit', () => 0); let seen = []; const nap = () => new Promise(r => setTimeout(r, 1));
      put('leiaRoute0', async () => { const l = []; for (let i = 0; i < 3; i++){ l.push(+K.leiaLim().toFixed(2)); await nap(); } l.push(+K.leiaLim().toFixed(2)); seen.push(l); return {wps:[{x:1, y:1}], nm:1, st:{}}; });
      const p = K.onVessel(B, () => K.get('leiaRoute')({x:1, y:1}, {x:2, y:2}, null, null, {noTide:true})); t.eq(K.get('BOAT').draft, V.sjark.draft, 'spilleren følger sjarken mens det letes'); await p;
      t.eq(seen[0], [0, 0, 0, 0].map(() => need(V.kyst21.draft)), 'hele søket går med 21-metringens dypgang'); t.eq(+K.leiaLim().toFixed(2), need(V.sjark.draft), 'og utenfor søket gjelder båten som følges');
      // (another boat's search on top: the older one says it was mixed, and the plan's own is done again)
      seen = []; const r1 = K.get('drRoute')(B.id, {x:1, y:1}, {x:2, y:2}, null, null); await nap(); const r2 = K.get('leiaRoute')({x:3, y:3}, {x:4, y:4}, null, null, {noTide:true}); const [x1, x2] = await Promise.all([r1, r2]);
      t.ok(x1 && !x1.mixed && x2 && !x2.mixed && seen.length === 3 && seen[seen.length - 1].every(v => v === need(V.kyst21.draft)), 'to søk samtidig: det for den andre båten gjøres om igjen, med hennes dypgang', seen);
      // the ready-made net of sea ways is taken unchecked only for a boat no deeper than it was made for: the one the search is for
      put('LNET', {n:2, X:[0, 20], Y:[0, 0], soft:new Set(), baked:true, bakedSd:99, bakedDraft:V.sjark.draft + K.get('LEIA').minOver, min:0, near:12, tries:8, ahead:0, aheadN:0, exitKm:999}); put('lnetNear', q => [[q.x < 10 ? 0 : 1, 0]]); put('lnetAhead', () => []); put('lnetAccess', async (q, i) => ({pts:[q, {x:i * 20, y:0}], L:1})); put('lnetPath', () => ({nodes:[0, 1], cost:20}));
      let checked = 0; put('lnetLoad', async () => { checked++; }); put('leiaRoute0', async (p, q) => { await nap(); const r = await K.get('lnetRoute')(p, q, 2, {}); return {wps:[{x:1, y:1}], nm:1, st:{}, r}; });
      await K.onVessel(B, () => K.get('leiaRoute')({x:0, y:0}, {x:20, y:0}, null, null, {noTide:true})); t.eq([K.get('BOAT').draft, checked], [V.sjark.draft, 1], 'det ferdige leinettet: leia for 21-metringen sjekkes, også når spilleren følger sjarken');
      await K.get('leiaRoute')({x:0, y:0}, {x:20, y:0}, null, null, {noTide:true}); t.eq(checked, 1, 'og for sjarken brukes nettet som det er'); void A; }
  } finally { for (const n in keep) K.set(n, keep[n]); for (const n of had) delete globalThis[n]; S.ops = null; S.plan = null; S.sets = []; b.type = 'sjark'; K.applyVessel(); }
}
