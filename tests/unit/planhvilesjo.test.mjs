// tilbakemelding #1653: a sjark on the plan at sea, the day's line standing, and your energy under what the day needs. Out there, not at
// anchor, there is no rest to be had for you (p2MeRate is 0, and the plan gives you the bunk only at anchor or in the watches), yet the
// departure (plan2Go) waited for your energy hour after hour («Hvil i naustet, på en rorbu eller i køya først»), and a day made again
// at sea (plan2Spent) waited half an hour at a time for a rest that never came («Mannskapet hviler»). Your energy only fell, to 0 over the
// night, and the line was not hauled. The 20.12.2026 fix let the watches with the bunk go on; the day rhythm and you alone did not.
export const scripts = ['js/ui/02-format-state.js'];
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['drFetch']) keep[n] = K.get(n);
  try {
    K.ensureFleet();
    let ways = 0; K.set('drFetch', () => { ways++; });   // (the way is asked for and not found here: no route job is left running)
    globalThis.fmt = globalThis.fmt || String; globalThis.kr = globalThis.kr || String; globalThis.hm = globalThis.hm || String;
    S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; b.type = 'sjark'; K.applyVessel();
    const M = K.portById('botnhamn'), F = {x:M.p.x + 4, y:M.p.y};
    // she lies still at sea by her line (the soak is up), with the plan on in the given rhythm and the given crew
    const atSea = (rhythm, crew, anch) => {
      b.status = 'idle'; b.port = null; b.pos = {...F}; b.anch = anch ? {x:F.x, y:F.y} : null; b.gop = null; b.land = null; b.landWait = null; b.shift = null;
      S.plan = null; S.hold = []; S.jobs = []; S.rest = null; S.sleep = null; S.energy = 100; ways = 0;
      S.crew = [{name:'A B', fatigue:0}, {name:'C D', fatigue:0}].slice(0, crew);
      S.pgear = K.newPGear(); S.pgear.baitPref = 'sild'; S.equip.linehaler = true; S.pgear.bait = {sild:60};
      S.ops = K.plan2New({v:K.get('DRV3'), home:M.id, M:M.id, rig:'line', jig:false, dep:5, rhythm:'day', land:{mode:'near', port:null, when:'full'},
        places:[{id:'f1', k:'felt', x:F.x, y:F.y, n:8, soak:4, lk:'hyse'}]});
      S.sets = [{vid:S.cur, kind:'line', lk:'hyse', n:8, hooks:2400, fid:'f1', id:'w1', a:{x:F.x, y:F.y}, b:{x:F.x + 0.3, y:F.y}, tSet:S.t - 6 * 60}];
      const o = K.plan2Ops(); o.rhythm = rhythm; o.on = true; return o;
    };
    const step = (o, H) => { o.hold = 0; if (o.run) o.run.wait = null; K.set('P2_DEPTH', 0); K.plan2Decide(o, H); return o.run && o.run.wait; };
    const goes = (o, w) => !!S.plan || (ways > 0 && !!w && w.k === 'route');
    const H = S.t / 60;
    // 1. the day rhythm, one hand aboard: the day is laid at sea, then your energy falls under what it needs while she waits (the way)
    { const o = atSea('day', 1, false); K.plan2NewDay(o, H); const n0 = ways;
      t.ok(n0 > 0 || !!S.plan, 'dagdrift på sjøen med full energi: dagen går', o.run.wait);
      S.energy = 17; ways = 0; const w = step(o, H + 1);
      t.ok(!(w && w.k === 'energy'), 'dagdrift, på sjøen uten anker, 17 % energi: planen venter ikke på en hvile du ikke får der', w);
      t.ok(goes(o, w), 'hun går videre med dagen (trekker lina og går hjem)', w); }
    // 2. a day made again at sea (after a stop or the search) with your energy low and the crew rested: no wait for a rest that never
    // comes (before: «Mannskapet hviler. Neste tur går …» every half hour, with your energy falling)
    { const o = atSea('day', 1, false); S.energy = 20;
      o.run = {day:null, i:0, t0:H, dayN:1, cost0:S.stats.costs, trip:null, wait:null, closed:null, replan:true};
      t.eq(K.plan2Spent(o, H), 0, 'dagdrift på sjøen, 20 % energi, mannskapet uthvilt: ingen hvile å vente på der hun ligger');
      // at anchor with bunks the rest is real: the wait stays (plan2MeRest takes you to the bunk)
      const oa = atSea('day', 1, true); S.energy = 20;
      t.ok(K.plan2Spent(oa, H) > 1, 'til ankers med køyer: dagen venter på hvilen din som før', K.plan2Spent(oa, H)); }
    // 3. round the clock alone (no one on watch, so no bunk under way): the same, she goes on
    { const o = atSea('watch', 0, false); S.energy = 30; K.plan2NewDay(o, H); const w = o.run.wait;
      t.ok(!(w && w.k === 'energy'), 'døgndrift alene på sjøen, 30 % energi: planen venter ikke på energi', w);
      t.ok(goes(o, w), 'hun går videre med dagen', w); }
    // 4. in port the day still waits for your rest, as before
    { const o = atSea('day', 1, false); b.status = 'port'; b.port = M.id; b.pos = {...M.p}; S.energy = 17; K.plan2NewDay(o, H);
      t.ok(o.run.wait && o.run.wait.k === 'energy', 'ved kaia venter dagen på hvilen din som før', o.run.wait); }
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; S.sets = []; }
}
