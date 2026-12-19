// A line plan with the tubs unbaited did nothing after Start (tilbakemelding #1419, 19.12.2026: a sjark with line in the north, «gjør
// ingenting etter Start, båten setter ikke lina»). The day (planDay, core/06g-plan2.js) holds the baiting at home, but a day with nothing
// to sail was taken as a day with nothing to do (plan2NewDay, core/06h-plan2-engine.js), so the baiting step never ran and the plan said
// «Ikke noe å gjøre i dag: lina er ikke egnet» every day. And with the bait aboard split over two kinds (enough in all, not of one kind,
// which the baiting needs: 10-gear.js egnSelf, baitPick), the day did not go for bait either.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  // (the baiting itself, 10-gear.js egnSelf and egnOrder, is the gear's and has its own tests: here it is recorded, the tubs off the deck as it does)
  const keep = {}; for (const n of ['egnSelf', 'egnOrder']) keep[n] = K.get(n);
  const egn = (lk, n) => { S.pgear.lines[lk].n -= n; S.pgear.shore.push({kind:'egnself', lk, n}); return null; };
  try {
    K.set('egnSelf', egn); K.set('egnOrder', egn);
    S.lang = 'no'; S.me = S.cur; S.tut = 0; S.cash = 1e6; S.crew = []; S.energy = 100; b.type = 'sjark'; K.applyVessel(); S.plan = null;
    const home = K.portById('husoy'), M = K.PORTS.filter(q => q.mottak && q.id !== 'husoy').sort((a, c) => K.dist(a.p, home.p) - K.dist(c.p, home.p))[0];
    const F = [{x:home.p.x + 4, y:home.p.y}, {x:home.p.x + 5, y:home.p.y + 1}];
    const fresh = bait => {
      b.status = 'port'; b.port = 'husoy'; b.pos = {...home.p}; b.anch = null; b.gop = null; b.land = null; b.landWait = null; b.shift = null; S.plan = null; S.sets = []; S.hold = []; S.jobs = [];
      S.pgear = K.newPGear(); S.pgear.lines.hyse.n = 8; S.pgear.lines.hyse.baited = 0; S.pgear.baitPref = 'sild'; S.pgear.bait = bait; S.equip.linehaler = true;
      S.ops = K.plan2New({v:K.get('DRV3'), home:'husoy', M:M.id, rig:'line', jig:false, dep:5, rhythm:'day', land:{mode:'near', port:null, when:'trip'},
        places:[{id:'f1', k:'felt', x:F[0].x, y:F[0].y, n:4, soak:4, lk:'hyse'}, {id:'f2', k:'felt', x:F[1].x, y:F[1].y, n:4, soak:4, lk:'hyse'}]});
      return K.plan2Ops();
    };
    const H = S.t / 60;
    // 1. enough herring aboard for the eight tubs: the day bakes the baiting in at home, and the plan does it
    { const o = fresh({sild:60}), day = K.planDay(o, H, K.plan2State(o)), ks = day.steps.map(s => s.k);
      t.ok(ks.includes('egning') && !ks.includes('sett'), 'uegnet line og nok sild om bord: dagen egner lina hjemme, og setter ingenting før den er egnet', ks);
      o.on = true; K.plan2NewDay(o, H);
      const busy = S.pgear.shore.some(j => j.kind === 'egnself' || j.kind === 'egn') || S.pgear.lines.hyse.n < 8;
      t.ok(busy, 'planen egner lina (før: den ventet på at lina var egnet, og egnet den aldri)', {n:S.pgear.lines.hyse.n, shore:S.pgear.shore});
      const no = (o.run.wait && o.run.wait.no) || ''; t.ok(!/Ikke noe å gjøre/.test(no) && /egnes nå/.test(no), 'og «Nå» sier at lina egnes, ikke «Ikke noe å gjøre i dag»', no); }
    // 2. 20 kg herring and 20 kg mackerel: 40 kg in all, but eight tubs take 40 kg of one kind. The day goes to the plant for bait
    { const o = fresh({sild:20, makrell:20}), ks = K.planDay(o, H, K.plan2State(o)).steps.map(s => s.k);
      t.ok(ks.includes('agn'), 'agnet fordelt på to slag (20 + 20 kg, lina trenger 40 kg av ett slag): dagen henter agn på mottaket', ks); }
    // 2b. four haddock tubs and four bank tubs, 20 kg herring and 20 kg mackerel: each kind is baited by itself (plan2Egn), the haddock
    // with 20 kg herring and the bank line with 12 kg mackerel, so no trip for bait (Codex on PR #851: the first fix asked 40 kg of one kind)
    { const o = fresh({sild:20, makrell:20}); S.pgear.lines.hyse.n = 4; S.pgear.lines.bank.n = 4; S.pgear.lines.bank.baited = 0; const ks = K.planDay(o, H, K.plan2State(o)).steps.map(s => s.k);
      t.ok(!ks.includes('agn') && ks.includes('egning'), 'hyseline og bankline uegnet, 20 kg sild og 20 kg makrell: hver linetype egnes med sitt slag, ingen tur etter agn', ks); }
    // 3. what stays as it was: the tubs baited, the day sets them first (and bakes the hauled tubs again at home after)
    { const o = fresh({}); S.pgear.lines.hyse.baited = 8; S.pgear.lines.hyse.bt = {sild:8}; const ks = K.planDay(o, H, K.plan2State(o)).steps.map(s => s.k);
      t.ok(ks.includes('sett') && ks.indexOf('sett') < ks.indexOf('hjem') && !ks.includes('agn'), 'egnet line: dagen setter den, uten agn', ks); }
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; }
}
