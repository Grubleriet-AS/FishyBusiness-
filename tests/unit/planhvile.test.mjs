// Your rest on the plan, the two things that were left of «Hvile ute på driftsplanen» (Jonas 26.12.2026 and 31.12.2026): an open boat lying at
// sea when you must rest goes to the nearest bed, by the same rule as at a quay with none (plan2Bed, tests/unit/planseng.test.mjs), and not
// past it to the plan's home (from Mandal 34 km home with a rorbu 6 km off); and without the money for a rorbu you get the night on
// credit: the account goes below zero and the next landing covers it (before, 0 kg in two days). No new saved field.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, KM = K.get('DRP2').bedKm, NB = K.get('RORBU');
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'mapReadyAt', 'plan2JobsHold', 'mapNeed', 'hsAt', 'plan2NewDay', 'isLand', 'startLanding']) keep[n] = K.get(n);
  const RR = K.get('RORBUER'), site0 = RR.map(R => R.site), beds = on => RR.forEach(R => { R.site = on ? {o:[R.cand.x * 1000, R.cand.y * 1000], u:[1, 0]} : null; }), MD = K.get('MAPD'), man0 = MD.man;
  const sp = s => String(s || '').replace(/\s/g, ' ');
  try {
    S.lang = 'no'; S.me = S.cur; S.tut = 0; b.type = 'trebat'; K.applyVessel(); S.crew = [];
    let fetched = [], legs = true;
    K.set('mapReadyAt', () => true); MD.man = man0 || {tile:8, block:8}; beds(true); K.set('hsAt', () => 0.5); K.set('plan2NewDay', () => {}); K.set('isLand', () => false);
    K.set('drFetch', (o, pairs) => { fetched = fetched.concat(pairs); }); K.set('drLeg', (o, a, ap, p) => legs ? {w:[[(a.x + p.x) / 2, (a.y + p.y) / 2]], h:2, d:K.kmTrue(a, p)} : null);
    K.set('depart', () => { b.status = 'sailing'; b.port = null; return true; });
    const H = () => S.t / 60, end = () => S.plan && S.plan.wps[S.plan.wps.length - 1], no = o => o.run.wait && o.run.wait.no;
    const nearR = p => K.rorbuNear(p, KM).filter(e => K.siteFits(b.type, e.R.id));
    // she lies at sea at F, the plan's home (and your naust) at the port home; the day is to be made again
    const sea = (F, home, en, money, o2 = {}) => { S.home = o2.naust || home; S.rest = null; S.sleep = null; S.energy = en; S.cash = money; S.hold = []; fetched = []; legs = true;
      b.status = 'idle'; b.port = null; b.pos = {x:F.x, y:F.y}; b.anch = null; b.hove = null; b.gop = null; b.fuel = K.get('BOAT').fuelCap; S.plan = null;
      S.ops = K.plan2New({v:K.get('DRV3'), home, rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:F.x, y:F.y}], dep:5, wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'trip'}});
      const o = K.plan2Ops(); o.made = {key:K.plan2Key(o)}; o.on = true; o.held = null; o.hold = 0; o.run = {day:null, i:0, trip:null, wait:null, replan:true}; return o; };
    // south, middle and north: a place at sea 3 km off a rorbu, and a home 25 to 58 km away
    const PL = RR.filter(R => K.siteFits(b.type, R.id)).slice().sort((a, q) => a.cand.y - q.cand.y), pick = [];
    for (const f of [0.03, 0.5, 0.97]) for (let i = Math.floor(PL.length * f); i < PL.length; i++){ const R = PL[i], F = {x:R.cand.x, y:R.cand.y - 3}, near = nearR(F)[0], far = K.PORTS.filter(q => !q.rorbu && q.mottak && K.kmTrue(q.p, F) > 25 && K.kmTrue(q.p, F) < 58)[0]; if (near && far && !K.plan2RulesWhy(sea(F, far.id, 10, 5000), S.t / 60)){ pick.push({F, R:near.R, far}); break; } }   // (and open for fishing: at Risør the spawning ground is closed, and the plan stops)
    t.ok(pick.length === 3 && pick[2].F.y - pick[0].F.y > 800, 'tre steder på sjøen spredt langs kysten: ' + pick.map(q => q.R.name).join(', '));

    // ---- 1. at sea: the nearest bed
    for (const q of pick){
      let o = sea(q.F, q.far.id, 10, 5000); K.plan2Boundary(o, H());
      t.ok(end() && end().port === q.R.id && S.plan.returning && S.plan.opsK === 'ly' && b.status === 'sailing', q.R.name + ': du må hvile ute på sjøen, hjemmet er ' + K.kmTrue(q.far.p, q.F).toFixed(0) + ' km unna: hun går til nærmeste rorbu', {end:end() && end().port, no:no(o)});
      t.ok(o.run.wait && o.run.wait.k === 'mehome' && no(o).includes(q.R.name) && /150 kr/.test(sp(no(o))) && !/kreditt/.test(no(o)), q.R.name + ': planen sier hvor hun går og hva natta koster', no(o));
      // waiting at sea alone with little energy left (plan2MeIn): the same bed
      o = sea(q.F, q.far.id, 10, 5000); o.run.wait = {k:'wx', t:S.t, no:'', en:'', until:H() + 5}; o.hold = H() + 5; K.plan2Step(H());
      t.ok(end() && end().port === q.R.id && /for sliten/.test(no(o)), q.R.name + ': alene og sliten mens hun venter ute: samme seng', {end:end() && end().port, no:no(o)});
    }
    const q = pick[1];
    { const N = K.PORTS.filter(z => !z.rorbu && z.mottak).map(z => ({z, d:K.kmTrue(z.p, q.F)})).sort((a, c) => a.d - c.d)[0], F = {x:N.z.p.x, y:N.z.p.y + 1}, o = sea(F, q.far.id, 10, 5000, {naust:N.z.id}); K.plan2Boundary(o, H());
      t.ok(end() && end().port === N.z.id && /hviler der/.test(no(o)), 'naustet ditt nærmest: dit, gratis', {end:end() && end().port, no:no(o)}); }
    { const o = sea(q.F, q.far.id, 10, 5000); beds(false); K.plan2Boundary(o, H()); t.ok(end() && end().port === q.far.id && /Går hjem til/.test(no(o)), 'ingen rorbu tar båten: hjem, som før', no(o)); beds(true); }
    { const o = sea(q.F, q.far.id, 10, 5000); b.fuel = 0.01; K.plan2Boundary(o, H()); t.ok(end() && end().port === q.far.id, 'tanken holder ikke til noen seng: hjem, som før', no(o)); }
    { const o = sea(q.F, q.far.id, 60, 5000); K.plan2WxHome(o, H(), {ok:false, w:5, h:3, lim:2.4}); t.ok(end() && end().port === q.far.id && o.run.wait.k === 'wxhome', 'været, ikke hvilen: hjem til planens havn, som før', no(o)); }
    // the way there not known: fetched from where she lies, the point kept while she drifts; none found: the next nearest
    { const o = sea(q.F, q.far.id, 10, 5000); legs = false; K.plan2Boundary(o, H()); const f = fetched[0];
      t.ok(!S.plan && o.run.wait.k === 'route' && fetched.length === 1 && f.bp === q.R.id && f.ap === null && no(o).includes(q.R.name), 'veien dit hentes først', [f && f.bp, no(o)]);
      b.pos = {x:q.F.x + 0.1, y:q.F.y}; fetched = []; S.t += 11; K.plan2Step(H()); t.ok(fetched[0] && fetched[0].a.x === f.a.x && fetched[0].bp === q.R.id, 'hun driver 100 m imens: samme vei hentes, ikke en ny', fetched[0]);
      K.drLegPut(o, K.drLK(f.a, null, f.b, f.bp), null, f.a, f.b); legs = true; S.t += 11; K.plan2Step(H()); t.ok(end() && end().port && end().port !== q.R.id, 'ingen vei dit: nest nærmeste', end() && end().port); }
    { const o = sea(q.F, q.far.id, 10, 5000); K.set('mapReadyAt', () => false); let asked = 0; K.set('mapNeed', () => { asked++; return new Promise(() => {}); }); K.plan2Boundary(o, H());
      t.ok(!S.plan && o.run.wait.k === 'route' && asked === 1, 'kartet ved rorbua ikke lastet: det hentes først', no(o)); K.set('mapReadyAt', () => true); K.set('mapNeed', keep.mapNeed); K.get('DRBUSY').clear(); }
    { b.type = 'sjark'; K.applyVessel(); const o = sea(q.F, q.far.id, 10, 5000); K.plan2Boundary(o, H()); t.ok(!end() || end().port === q.far.id, 'båt med køyer: du hviler om bord ved kaia hjemme, som før', no(o)); b.type = 'trebat'; K.applyVessel(); }

    // on an islet, or shut in, and no way from there to any bed: not one rorbu after the other for good (ten minutes each, and the first is
    // tried again after an hour), but the plan's own way out of it, as when she is on her way home (plan2NoWay, D4-1b no. 5): pulled out to
    // deep water, and then to the nearest bed
    { const km = (x, y) => Math.hypot(x.x - y.x, x.y - y.y), more = {}, t0 = S.t; for (const n of ['depthF', 'coastDist', 'inHarbour', 'tideH', 'groundCheck']) more[n] = K.get(n);
      try { let isl = null; const off = p => !isl || km(p, isl) >= isl.r; K.set('drLeg', keep.drLeg); K.set('isLand', p => !off(p)); K.set('depthF', p => off(p) ? 80 : 0); K.set('coastDist', p => isl ? Math.max(0, km(p, isl) - isl.r) : 9); K.set('inHarbour', () => false); K.set('tideH', () => 0); K.set('groundCheck', () => null);
        for (const z of pick) for (const [what, r, shut] of [['på en holme', 0.03, 0.03], ['innestengt i en kile', 0, 0.29]]){ const o = sea(z.F, z.far.id, 10, 5000), n = nearR(z.F).length; o.places[0].x += 3; o.made = {key:K.plan2Key(o)}; o.legs = {};   // (her place 3 km off: within 300 m of it she counts as lying on it)
          isl = r ? {...z.F, r} : null; let i = 0; const asked = [];
          K.set('drFetch', (oo, need) => { for (const g of need){ const k = K.drLK(g.a, g.ap, g.b, g.bp), L = oo.legs[k]; if (L && (!L.none || S.t - (L.t || 0) < 60)) continue; asked.push(g.bp || 'plass'); const no = !g.ap && km(g.a, z.F) < shut; K.drLegPut(oo, k, no ? {why:['Fant ingen rute dit.', 'Found no route there.']} : {wps:[{x:(g.a.x + g.b.x) / 2, y:(g.a.y + g.b.y) / 2}, {x:g.b.x, y:g.b.y}]}, g.a, g.b); } });
          for (; i < 240 && !S.plan; i++){ K.plan2Step(S.t / 60); S.t++; }
          t.ok(S.plan && i <= 60 && km(b.pos, z.F) >= shut - 0.02 && end().port === z.R.id, z.R.name + ' (' + n + ' rorbuer i nærheten): ' + what + ' og sliten: ut på dypt vann og til nærmeste rorbu innen timen', {min:i, km:km(b.pos, z.F), end:end() && end().port, asked, no:no(o)}); }
      } finally { S.t = t0; for (const n in more) K.set(n, more[n]); K.set('isLand', () => false); K.set('drFetch', (o, pairs) => { fetched = fetched.concat(pairs); }); K.set('drLeg', (o, a, ap, p) => legs ? {w:[[(a.x + p.x) / 2, (a.y + p.y) / 2]], h:2, d:K.kmTrue(a, p)} : null); } }
    // no money, fish aboard, and no way to the plant found: the bed on credit, not the plant asked for hour after hour
    { const o = sea(q.F, q.far.id, 10, 0); o.M = K.PORTS.find(p => !p.rorbu && p.mottak && p.id !== q.far.id && K.kmTrue(p.p, q.F) < 60).id; S.hold = [{sp:'torsk', kg:80, t:S.t}]; o.legs = {}; const M = K.portById(o.M); K.drLegPut(o, K.drLK(q.F, null, M.p, M.id), {why:['Fant ingen rute dit.', 'Found no route there.']}, q.F, M.p); K.plan2Boundary(o, H());
      t.ok(end() && end().port === q.R.id && /kreditt/.test(no(o)), 'uten penger, med fisk, og ingen vei til mottaket: rorbua på kreditt', no(o)); S.hold = []; }

    // no money, fish aboard, and the way to the plant far longer than the straight line (round a headland): the tank is held against the way
    // when it is known, as for the beds, at sea and at a quay with no rest. Too long for it: the bed on credit; long enough: the plant first
    // (the cross-check of #1203, 31.12.2026: four tenths over the straight line was all it asked, and she would have run dry on the way)
    for (const z of pick) for (const quay of [false, true]) for (const [what, share, plant] of [['tanken holder ikke hele veien', 0.7, false], ['tanken holder', 1.5, true]]){
      const o = sea(z.F, z.far.id, 10, 0), Q = quay ? K.PORTS.filter(p => !p.rorbu && !p.fuel && !K.plantFor(p, b.type) && nearR(p.p)[0] && nearR(p.p)[0].d > 0.5).sort((c, d) => K.kmTrue(c.p, z.F) - K.kmTrue(d.p, z.F))[0] : null, at0 = Q ? Q.p : z.F, ap = Q ? Q.id : null, R = nearR(at0)[0].R;
      if (Q){ b.status = 'port'; b.port = Q.id; b.pos = {x:Q.p.x, y:Q.p.y}; o.home = Q.id; o.made = {key:K.plan2Key(o)}; }
      const M = K.PORTS.filter(p => !p.rorbu && p.mottak && p.id !== z.far.id && p.id !== ap && K.kmTrue(p.p, at0) > K.kmTrue(R.p, at0) + 1).sort((c, d) => K.kmTrue(c.p, at0) - K.kmTrue(d.p, at0))[0], line = K.kmTrue(M.p, at0), way = line * 6;
      o.M = M.id; S.hold = [{sp:'torsk', kg:80, t:S.t}]; o.legs = {[K.drLK(at0, ap, M.p, M.id)]:{w:[[+(at0.x + 1).toFixed(4), +at0.y.toFixed(4)]], d:way, t:S.t}}; b.fuel = K.get('BOAT').fuelCap; b.fuel *= way * 1.15 * share / K.plan2BedKm(0);
      const far = K.plan2BedKm(0); K.set('startLanding', () => false); K.plan2Boundary(o, H()); K.set('startLanding', keep.startLanding);
      t.ok(far > line * 1.4 && far > K.kmTrue(R.p, at0) * 1.4 && end() && end().port === (plant ? M.id : R.id) && (plant ? /leverer fisken først/ : /kreditt/).test(no(o)), z.R.name + (Q ? ', ved kai i ' + Q.name : ', ute') + ': ' + line.toFixed(1) + ' km til ' + M.name + ' i luftlinje, ' + way.toFixed(0) + ' km å seile, ' + what + ': ' + (plant ? 'mottaket først' : 'rorbua på kreditt'), {far, end:end() && end().port, no:no(o)}); S.hold = []; }

    // ---- 2. the night on credit
    const at = (pid, en, money) => { S.rest = null; S.restBack = null; S.sleep = null; S.energy = en; S.cash = money; S.plan = null; S.ops = null; const p = K.portById(pid); b.status = 'port'; b.port = pid; b.pos = {x:p.p.x, y:p.p.y}; b.anch = null; };
    at(q.R.id, 20, 0); let why = K.restStart(); t.ok(why === null && S.rest && S.rest.w === 'rorbu' && S.cash === -NB.kr, 'uten en krone på rorbua: du får natta, og kontoen går 150 kr i minus', [why, S.cash]);
    const last = () => sp((S.log[S.log.length - 1] || {}).no); t.ok(/på kreditt/.test(last()), 'loggen sier at natta er på kreditt', last());
    { const t0 = S.t; for (let i = 0; i < 8 * 60; i++){ S.t++; K.energyMinute(); } t.ok(S.energy > 99, 'etter natta: uthvilt', S.energy); for (; S.t < t0 + 3 * 1440; ){ S.t++; K.energyMinute(); } t.ok(S.cash === -NB.kr && !S.rest, 'tre døgn ved kaia: ingen flere netter på kreditt', [S.cash, S.rest]); }
    why = K.restStart(); t.ok(why && S.cash === -NB.kr && !S.rest, 'uthvilt og uten penger: ingen ny natt', [why && why[0], S.cash]);
    at(q.R.id, 20, 1000); K.restStart(); t.ok(S.cash === 850 && /Du tok inn/.test(last()) && !/kreditt/.test(last()), 'med penger: 150 kr som før', S.cash);
    at(q.R.id, 85, 0); t.ok(K.restStart() && S.cash === 0, '85 % energi og uten penger: nei takk, du trenger den ikke', S.cash);
    // the plan: poor at a small quay with no bed, nothing aboard: before, she lay there for good
    for (const z of pick){ const Q = K.PORTS.filter(p => !p.rorbu && nearR(p.p)[0] && nearR(p.p)[0].d > 0.5).sort((a, c) => K.kmTrue(a.p, z.F) - K.kmTrue(c.p, z.F))[0], R = nearR(Q.p)[0].R;
      const o = sea(z.F, z.far.id, 10, 100); b.status = 'port'; b.port = Q.id; b.pos = {x:Q.p.x, y:Q.p.y}; S.home = pick.find(y => y !== z).far.id; o.home = Q.id; o.made = {key:K.plan2Key(o)}; K.plan2Boundary(o, H());
      t.ok(end() && end().port === R.id && /kreditt/.test(no(o)), Q.name + ': 100 kr og ingen fisk: hun går til rorbua i ' + R.name + ', på kreditt', {end:end() && end().port, no:no(o)});
      // there: you go in, the departure waits for the rest and says when
      b.status = 'port'; b.port = R.id; b.pos = {x:R.p.x, y:R.p.y}; S.plan = null; b.fueling = null; b.shift = null; o.home = R.id; o.hold = 0; S.cash = 100; S.energy = 10; o.run = {day:{t0:H(), end:H() + 14, home:H() + 14, steps:[{k:'ut'}, {k:'juks', pid:'a', h:6}, {k:'hjem'}]}, i:1, trip:null, wait:null, t0:H()}; K.plan2Go(o, H(), 1);
      t.ok(o.run.wait && o.run.wait.k === 'energy' && /Du må hvile til kl/.test(no(o)), R.name + ': planen sier når dagen begynner, ikke at den venter på pengene', no(o)); K.plan2MeRest(o, H());
      t.ok(S.rest && S.rest.w === 'rorbu' && S.cash === 100 - NB.kr, R.name + ': du går inn og sover, 150 kr trukket', [S.rest && S.rest.w, S.cash]); }
    // a day that wants more than a full day's energy (a long trip): the departure waits for it, so the night is given then too
    { at(q.R.id, 85, 0); const o = sea(q.F, q.far.id, 85, 0); at(q.R.id, 85, 0); S.ops = o; o.run.wait = {k:'energy', t:S.t, no:'', en:'', until:H() + 1}; K.plan2MeRest(o, H()); t.ok(S.rest && S.cash === -NB.kr, 'dagen trenger mer enn du har: natta gis, så planen ikke blir stående', [S.rest, S.cash]); }
    // she went in for your rest (the wait it left, mehome): slept out to a full day's energy, not to the short day that what is left of it gives.
    // Out again on just that much, she was short of it at sea an hour later, turned in and paid another night (played off Frøya 31.12.2026)
    for (const en of [24, 40]){ const o = sea(q.F, q.far.id, en, 5000); let laid = 0; K.set('plan2NewDay', () => { laid++; }); const came = k => { b.status = 'port'; b.port = q.R.id; b.pos = {x:q.R.p.x, y:q.R.p.y}; S.plan = null; o.hold = 0; o.run = {day:null, i:0, trip:null, wait:{k, t:S.t, no:'', en:'', until:null}, replan:true}; laid = 0; K.plan2Boundary(o, H()); return laid; };
      const n1 = came('mehome'), w = o.run.wait, h = w.until - H(), full = (K.p2MeNeed() - en) / (NB.rate * 60); t.ok(n1 === 0 && w.k === 'dep' && Math.abs(h - full) < 0.6 && /^Du hviler\. Neste tur/.test(w.no), 'kom inn for å hvile med ' + en + ' %: hviler ut til en hel dag (' + full.toFixed(1) + ' t) før neste tur', [n1, w]);
      t.eq(came('wx'), 1, 'kom inn for været med ' + en + ' %: dagen legges med en gang, som før'); K.set('plan2NewDay', () => {}); }
    // at sea, a day that wants a little more than you have (the minutes the way took to find): she goes on; much more: in
    for (const [short, goes] of [[1.5, false], [6, true]]){ const need = K.get('DRP2').enMin + K.get('DRP2').enH * 6, o = sea(q.F, q.far.id, need - short, 5000); o.run = {day:{t0:H(), end:H() + 6, home:H() + 6, steps:[{k:'ut'}, {k:'juks', pid:'a', h:3}, {k:'hjem'}]}, i:1, trip:null, wait:null, t0:H()}; const tr = K.get('plan2Trip'); K.set('plan2Trip', () => ({wps:[], pts:[], h:6, need:[]})); K.plan2Go(o, H(), 1); K.set('plan2Trip', tr);
      t.ok(!!(S.plan && S.plan.returning) === goes, 'ute, og dagen krever ' + short + ' % mer enn du har: ' + (goes ? 'inn for å hvile' : 'hun fortsetter'), no(o)); }
    // poor at sea with nothing aboard: the rorbu on credit; with fish aboard: the plant first
    { let o = sea(q.F, q.far.id, 10, 0); K.plan2Boundary(o, H()); t.ok(end() && end().port === q.R.id && /kreditt/.test(no(o)), 'ute på sjøen uten penger: nærmeste rorbu, på kreditt', no(o));
      o = sea(q.F, q.far.id, 10, 0); o.M = q.far.id; S.hold = [{sp:'torsk', kg:80, t:S.t}]; K.plan2Boundary(o, H()); t.ok(end() && end().port === q.far.id && /leverer fisken først/.test(no(o)), 'ute på sjøen uten penger, med fisk om bord: mottaket først', no(o)); }
    // little money and a pump at the quay: all of it on fuel, for the night is on credit anyway; and nothing new in the save
    { const keys = () => [Object.keys(S).sort().join(), Object.keys(S.ops).filter(k => k !== 'M').sort().join(), Object.keys(b).sort().join()], o = sea(q.F, q.far.id, 10, 0), k0 = keys(); K.plan2Boundary(o, H()); const ex = keys().map((k, i) => k.split(',').filter(x => !k0[i].split(',').includes(x)));
      t.ok(ex[0].length === 0 && ex[1].every(k => k === 'seaFrom' || k === 'log') && ex[2].length === 0, 'ingen nye felt i lagringen', ex); }
  } finally { MD.man = man0; for (const n in keep) K.set(n, keep[n]); RR.forEach((R, i) => { R.site = site0[i]; }); b.type = 'sjark'; K.applyVessel(); S.ops = null; S.plan = null; S.hold = []; S.rest = null; S.cash = 5000; }
}
