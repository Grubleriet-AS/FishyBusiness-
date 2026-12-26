// On the plan, turned back by the sea on the way out, moored in shelter, and out again at once (measured 21.12.2026, the ocean sjark at
// Rørvik in March: out 07:32, turned 08:25, out 09:25, turned 10:19, out 11:20, turned 12:13, out 13:13). The departure looked at the
// forecast where the trip works and ends, not on the way, so the quay let her go while the stretch that turned her was still over her
// limit. Now the engine keeps the point where she turned (plan2Turn, set by plan2Shelter; in the page, not in the save), and the departure reads the forecast there too while
// the trip passes it (plan2Go): she waits at the quay until the hour the forecast allows, and the point is let go when she leaves.
// And back in shelter the day is made again from there (plan2Landed, 'ly'): by the day, with the shelter the quay the trip was to end
// at, the day went on as if the haul was made, and the gear stood till the next morning.
export const scripts = ['js/ui/02-format-state.js'];
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'isLand', 'hsAt', 'hsOpen', 'windAt']) keep[n] = K.get(n);
  try {
    globalThis.fmt = globalThis.fmt || String; globalThis.kr = globalThis.kr || String; globalThis.hm = globalThis.hm || String;
    S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; b.type = 'sjark'; K.applyVessel(); K.ensureFleet();
    const nm = p => typeof p.name === 'string' ? p.name : p.name.no;
    // (Rørvik, where it was measured, and the plants farthest north, in the middle and farthest south: the rule asks for no place)
    const M = K.PORTS.filter(p => p.mottak).sort((p, q) => p.p.y - q.p.y), rorvik = M.find(p => /^Rørvik/.test(nm(p)));
    t.ok(!!rorvik, 'Rørvik er blant mottakene');
    for (const id of [rorvik.id, M[0].id, M[M.length >> 1].id, M[M.length - 1].id]){
      const home = K.portById(id), F = {x:home.p.x + 30, y:home.p.y}, W1 = {x:home.p.x + 15, y:home.p.y}, Q = {x:home.p.x, y:home.p.y + 40};
      // the sea: over her limit on the open stretch half way out (and at Q, off every route) until the hour `calm`, fine at the quay and
      // on the grounds all the time, as at Rørvik
      let calm = Infinity;
      const sea = (p, H) => H < calm && (K.dist(p, W1) < 5 || K.dist(p, Q) < 5) ? 5 : 0.5;
      K.set('hsAt', sea); K.set('hsOpen', (H, p) => p ? sea(p, H) : 0.5); K.set('windAt', () => 4);
      K.set('isLand', () => false); K.set('drFetch', () => {});
      K.set('drLeg', (o, a, ap, z) => ({w:[[(a.x + z.x) / 2, (a.y + z.y) / 2]], d:K.kmTrue(a, z), h:2}));
      let departed = 0; K.set('depart', () => { departed++; b.status = 'sailing'; return true; });
      const turnPt = () => K.get('plan2Turn')[S.cur] || null;
      const atQuay = rhythm => { const M = K.get('plan2Turn'); for (const k of Object.keys(M)) delete M[k];
        S.crew = [{name:'A B', fatigue:0, attr:{sjo:5}}, {name:'C D', fatigue:0, attr:{sjo:5}}]; S.energy = 95; S.sleep = null; S.rest = null; S.plan = null; departed = 0;
        S.hold = []; S.jobs = []; S.pgear = K.newPGear(); b.fuel = 1e4; S.stats.costs = 1000;   // (bunkered: no shift to the fuel quay)
        S.ops = K.plan2New({v:K.get('DRV3'), home:id, M:id, rig:'line', jig:false, places:[{id:'f1', k:'felt', x:F.x, y:F.y, n:4, soak:12, lk:'bank'}], dep:5, rhythm:'day', wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'full'}});
        S.sets = [{vid:S.cur, kind:'line', lk:'bank', n:4, hooks:1200, fid:'f1', id:'w1', a:{x:F.x, y:F.y}, b:{x:F.x + 0.3, y:F.y}, tSet:S.t - 14 * 60}];
        const o = K.plan2Ops(); o.rhythm = rhythm; o.on = true; o.made = {key:K.plan2Key(o)}; o.run = {day:null, i:0, trip:null, wait:null, replan:true};
        for (const n of ['shift', 'fueling', 'after', 'anch', 'gop', 'hove', 'fishUntil', 'land', 'landQ', 'landWait']) b[n] = null;
        b.status = 'port'; b.port = id; b.pos = {...home.p}; return o; };
      // the plan's minutes until she leaves, at most `min` of them; true when she left (the crew and you kept rested: the weather is what is asked)
      const play = min => { const n0 = departed; for (let i = 0; i < min && departed === n0; i++){ S.energy = 95; for (const c of S.crew) c.fatigue = 0; K.plan2Step(S.t / 60); S.t++; } return departed > n0; };
      // she is on the open stretch on her way out, the sea turns her (05-vessels.js: startReturn(true, W, false, hs)), and she is back at the
      // quay she left (05-vessels.js arrive: plan2Landed(pid, 'ly'))
      const turned = () => { const pl = S.plan; S.stats.costs += 500;   // (the diesel of the trip that is cut short)
        pl.idx = Math.max(1, pl.wps.findIndex(w => w.x > W1.x + 0.01)); b.pos = {...W1}; b.status = 'sailing';
        K.startReturn(true, 4, false, 5); const back = !!(S.plan && S.plan.returning && S.plan.opsK === 'ly' && S.plan.wps[S.plan.wps.length - 1].port === id), k = S.plan && S.plan.opsK;
        b.status = 'port'; b.port = id; b.pos = {...home.p}; b.shift = null; S.plan = null; K.plan2Landed(id, k); return back; };

      // round the clock (as the boat at Rørvik) and by the day
      for (const rh of ['watch', 'day']){ const tag = id + ' ' + (rh === 'watch' ? 'døgndrift' : 'dagdrift') + ': ';
        // 1. the loop itself: the open stretch is over her limit for the next 20 hours
        calm = Infinity; let o = atQuay(rh); const lim = K.plan2WxAhead(o, S.t / 60, 1, [W1]);
        t.ok(!lim.ok && lim.h > lim.lim && K.plan2WxAhead(o, S.t / 60, 5, [home.p, F]).ok, tag + 'sjøen er over grensen på det åpne stykket, og fin ved kaia og på feltet', lim);
        t.ok(play(1500) && departed === 1, tag + 'uten å ha snudd går hun ut som før (varselet for turens plasser holder)', o.run.wait);
        calm = S.t / 60 + 20;
        const cost0 = Number.isFinite(o.stats.sum.cost) ? o.stats.sum.cost : 0, day0 = o.run.cost0;   // (day0: the costs when the day was laid; the first day buys bait too)
        t.ok(turned(), tag + 'sjøen snur henne på det åpne stykket, og hun går i ly samme vei tilbake');
        t.ok(S.stats.costs - day0 >= 500 && (o.stats.sum.cost || 0) - cost0 === S.stats.costs - day0, tag + 'det den avbrutte turen kostet, står i planens statistikk når dagen legges på nytt', [(o.stats.sum.cost || 0) - cost0, S.stats.costs - day0]);
        t.ok(!!turnPt() && K.dist(turnPt(), W1) < 0.01, tag + 'planen husker hvor hun snudde', turnPt());
        const out = play(360), w = o.run.wait;
        t.ok(!out, tag + 'hun går ikke ut igjen mens varselet der hun snudde er over grensen (før: ut igjen med en gang, og snudd på nytt)', {departed, wait:w});
        t.ok(!!w && w.k === 'wx' && /sjøen på veien blir/.test(w.no) && /the sea on the way gets to/.test(w.en), tag + '«Nå» sier at det er sjøen på veien som holder henne', w);
        t.ok(!!w && /^Dagen går ut: sjøen på veien blir .* Neste tur går kl\. /.test(w.no), tag + 'over grensen i mer enn åtte timer: dagen går ut, som for været ellers', w && w.no);
        // 2. the forecast lets her go in three hours: she waits at the quay till then, and goes
        calm = Infinity; o = atQuay(rh); play(1500); calm = S.t / 60 + 3; turned(); const t0 = S.t, out3 = play(360), mins = S.t - t0;
        t.ok(out3 && mins > 120 && mins <= 300, tag + 'varselet der hun snudde tillater avgang om tre timer: hun venter ved kaia til da, og går', {mins, wait:o.run.wait});
        t.ok(out3 && S.plan && S.plan.wps.some(q => q.act && q.act.fid === 'f1'), tag + 'og turen er den som ble avbrutt: ut til lina som står', S.plan && S.plan.wps.map(q => q.act && q.act.k));
        t.ok(!turnPt(), tag + 'snupunktet slippes når hun går', turnPt());
        // 3. a point the coming trip does not pass holds no one
        calm = Infinity; o = atQuay(rh); K.get('plan2Turn')[S.cur] = {x:Q.x, y:Q.y};
        t.ok(play(1500) && departed === 1, tag + 'et snupunkt turen ikke går forbi, holder henne ikke', o.run.wait);
      }
      // 4. no way to shelter is known (she did not leave from a quay, and has passed no place): the search for a quay takes over
      // (06-services.js shelterReturn), and the point is kept all the same
      { calm = Infinity; const o = atQuay('watch'); play(1500); const pl = S.plan; pl.idx = Math.max(1, pl.wps.findIndex(w => w.x > W1.x + 0.01)); pl.p2.start = {x:home.p.x, y:home.p.y, port:null}; b.pos = {...W1}; b.status = 'sailing';
        t.ok(K.plan2Shelter(4, 5) === false && !!turnPt() && K.dist(turnPt(), W1) < 0.01, id + ': uten kjent vei til ly husker planen snupunktet likevel', turnPt()); }
      // 5. the point is kept in the page, not in the save, and is the boat's own
      calm = Infinity; const o = atQuay('watch'); play(1500); calm = S.t / 60 + 20; const keys0 = Object.keys(S.ops).sort().join(','); turned();
      t.ok(!!turnPt() && Object.keys(S.ops).sort().join(',') === keys0 && !/wxTurn|plan2Turn/.test(JSON.stringify(S)), id + ': snupunktet ligger ikke i lagringen (ingen nye lagrede felt)', [keys0, Object.keys(S.ops).sort().join(',')]);
      { const other = S.cur; S.cur = other + '-x'; t.ok(!turnPt(), id + ': snupunktet gjelder båten som snudde, ikke en annen'); S.cur = other; }
      // 6. another boat of the fleet is turned too, somewhere else, before this one has left again (the fleet is stepped boat by boat,
      // 03-simulation.js eachVessel): each keeps her own point, and this one still waits for hers
      { calm = Infinity; const o = atQuay('watch'); play(1500); const under = JSON.parse(JSON.stringify(S.plan)); calm = S.t / 60 + 20; turned();
        const me = S.cur, sister = me + '-b'; S.cur = sister; S.plan = under; S.plan.p2.start = {x:home.p.x, y:home.p.y, port:null}; S.plan.idx = 1; b.pos = {...Q}; b.status = 'sailing';
        K.plan2Shelter(4, 5); const hers = turnPt();
        S.cur = me; S.plan = null; b.status = 'port'; b.port = id; b.pos = {...home.p};
        t.ok(!!hers && K.dist(hers, Q) < 0.01 && !!turnPt() && K.dist(turnPt(), W1) < 0.01, id + ': to båter som har snudd, har hvert sitt snupunkt', [hers, turnPt()]);
        t.ok(!play(360) && o.run.wait && o.run.wait.k === 'wx', id + ': og den første venter fortsatt på sjøen der hun selv snudde', {departed, wait:o.run.wait});
        calm = S.t / 60 - 1; t.ok(play(1500) && !turnPt(),   // (the day had gone out on the weather: she goes with the next day)
           id + ': når hun går, slippes bare hennes eget punkt', turnPt());
        S.cur = sister; t.ok(!!turnPt() && K.dist(turnPt(), Q) < 0.01, id + ': og den andre båtens punkt står', turnPt()); S.cur = me; }
    }
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; S.sleep = null; S.rest = null; S.crew = []; S.sets = []; }
}
