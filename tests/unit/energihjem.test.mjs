// You alone aboard on the plan, with no more energy than the way home, or asleep (tilbakemelding #1364 and #1367, 16.12.2026: a sjark on
// the plan overnight, «Line har stått langt over tid selv med plan på», drifting south of the ring, and the rescue boat called). Asleep
// alone the boat only drifts (core/05-vessels.js, sleepAlone): no haul comes, nothing turns her from the weather, and the distress roll
// goes on. The plan's cut at 15 % kept the hauls due within three hours and then the way home, which from far out is more than the
// 3.6 hours that 15 % lasts; a wait at sea had no cut at all. Now the plan takes her in from any stage at sea (plan2MeIn, plan2WxHome).
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  const keep = {}; for (const n of ['drLeg', 'drFetch', 'depart', 'isLand', 'crewAboard']) keep[n] = K.get(n);
  try {
    S.lang = 'no'; S.me = S.cur; S.tut = 0; b.type = 'sjark'; K.applyVessel(); S.plan = null; S.crew = [];
    const home = K.portById('husoy'), F = {x:home.p.x + 30, y:home.p.y};   // (the field 30 km out: about 2.3 hours home)
    K.set('isLand', () => false); K.set('drFetch', () => {});
    K.set('drLeg', (o, a) => ({w:[[(a.x + home.p.x) / 2, home.p.y]], d:kmOf(a)}));
    const kmOf = a => K.kmTrue(a, home.p);
    let departed = 0; K.set('depart', () => { departed++; b.status = 'sailing'; return true; });
    S.ops = K.plan2New({v:K.get('DRV3'), home:'husoy', rig:'juksa', jig:true, places:[{id:'a', k:'juks', x:F.x, y:F.y}], dep:5, wx:{wind:99, hs:2.4}, land:{mode:'near', port:null, when:'trip'}});
    const o = K.plan2Ops(); o.on = true;
    // at the line, the haul due in two hours, the way home after it
    const atLine = energy => { const H = S.t / 60; S.energy = energy; S.sleep = null; S.rest = null; departed = 0;
      b.status = 'fishing'; b.port = null; b.gop = null; b.deckStop = false; b.anch = null; b.hove = null; b.pos = {x:F.x, y:F.y}; b.fishUntil = S.t + 114;
      o.held = null; o.hold = 0; o.run = {day:{steps:[{k:'trekk'}, {k:'hjem'}]}, i:0, trip:null, wait:null};
      S.plan = {ops:true, opsK:'fish', noJig:true, returning:false, p2:{from:0, to:1, start:{x:home.p.x, y:home.p.y, port:'husoy'}}, idx:1,
        wps:[{x:home.p.x, y:home.p.y, port:'husoy', fish:0}, {x:F.x, y:F.y, port:null, fish:0, act:{op:'cycle', kind:'line', n:4, fid:'f1', final:true, only:'haul', due:H + 2}}, {x:home.p.x, y:home.p.y, port:'husoy', fish:0}]}; };
    const haulLeft = () => !!(S.plan && S.plan.wps.slice(S.plan.idx).some(w => w.act));
    const endsAt = () => S.plan && S.plan.wps.length ? (S.plan.wps[S.plan.wps.length - 1].port || (S.plan.wps[S.plan.wps.length - 1].anchor ? 'anker' : 'sjø')) : null;
    const goingHome = () => !!(S.plan && S.plan.returning && !haulLeft() && endsAt() === 'husoy');
    const note = () => ((o.log || []).slice(-1)[0] || {});
    const step = () => { try { K.plan2Step(S.t / 60); } catch (e){ t.ok(false, 'plan2Step kastet: ' + (e && e.stack || e)); } };
    const atSea = energy => { atLine(energy); S.plan = null; b.status = 'idle'; b.fishUntil = null; o.hold = S.t / 60 + 5; o.run.wait = {k:'wx', t:S.t, no:'Venter på været.', en:'Waiting for the weather.', until:o.hold}; };

    // 1. alone, 12 % left 30 km out: 2.9 hours of energy, the haul in 2 and the way home 1.9 after it. The work is dropped and she goes on
    // to where the day laid the trip to end, the line standing; the day itself is left as it was laid
    atLine(12); step();
    t.ok(!haulLeft() && endsAt() === 'husoy' && b.status === 'sailing' && o.run.day && departed === 0, 'alene med 12 % ved lina 30 km ute: trekket droppes, hun går dit turen ender, lina står, og dagen står (før: trekket om 2 t og så veien hjem, og du sovnet)', {wps:S.plan && S.plan.wps.map(w => w.act ? 'trekk' : w.port || 'p'), st:b.status});
    t.ok(note().k === 'mehome' && /for sliten/.test(note().no) && /Husøy/.test(note().no), 'planen sier hvorfor, i loggen', note().no);
    // 2. asleep alone at the line: the same, and she sails (05-vessels.js lets a boat with a route sail on with you asleep)
    atLine(0); S.sleep = {t0:S.t, until:S.t + 480, alone:true}; step();
    t.ok(!haulLeft() && endsAt() === 'husoy' && b.status === 'sailing', 'du sovnet alene ved lina: båten går inn på autopiloten (før: den lå og drev, uten trekk og uten å snu for været)', {st:b.status, end:endsAt()});
    // 3. a trip that lands at the plant (not home, no rest there for a boat with no bunks): the plant stays on the route, and so does the
    // day, so after the landing she goes home as laid (the independent check 16.12.2026: sent to rest at the plant, she never left it)
    { const M = K.PORTS.find(q => q.mottak && q.id !== 'husoy'); atLine(10); S.plan.wps[2] = {x:M.p.x, y:M.p.y, port:M.id, fish:0}; b.pos = {x:M.p.x + 25, y:M.p.y}; S.plan.wps[1] = {x:b.pos.x, y:b.pos.y, port:null, fish:0, act:S.plan.wps[1].act}; step();
      t.ok(!haulLeft() && endsAt() === M.id && o.run.day && o.run.day.steps.length === 2, 'tur som leverer på mottaket: mottaket står på ruta og dagen står, så hun går hjem etter leveringen', {end:endsAt(), day:!!o.run.day}); }
    // 4. a wait at sea (the weather, here five hours) had no cut at all: with 12 % she goes home from it, to the home quay
    atSea(12); step();
    t.ok(goingHome() && departed === 1 && o.run.wait.k === 'mehome' && /Husøy og hviler der/.test(o.run.wait.no), 'venter ute på været med 12 %: hjem til kaia nå (før: den ventet til du sovnet)', o.run.wait && o.run.wait.no);
    // 5. what stays as it was: enough energy, a crew aboard (you asleep is no freeze then), or already on her way in
    atLine(40); step(); t.ok(haulLeft() && departed === 0, 'nok energi (40 %): trekket står i planen som før');
    K.set('crewAboard', () => [{id:'h1'}]); atLine(12); step(); t.ok(haulLeft() && departed === 0, 'mannskap om bord: planens vanlige kutt ved 15 %, trekket innen tre timer gjøres');
    K.set('crewAboard', keep.crewAboard);
    atLine(8); S.plan.returning = true; S.plan.idx = 2; step(); t.ok(departed === 0, 'allerede på vei inn: ingenting gjøres om');
    // the game's own turn to shelter (startReturn): a route that is not the plan's, returning; she goes on to the shelter, not home
    atLine(8); b.status = 'sailing'; S.plan = {wps:[{x:F.x - 5, y:F.y, port:'senjahopen', fish:0}], idx:0, returning:true}; step();
    t.ok(departed === 0 && S.plan.wps[0].port === 'senjahopen', 'spillets egen tur i ly (ikke planens rute): hun går dit, ikke hjem');
    // 6. a trip of days that ends at the rest anchorage near the field (restA, 06g-plan2.js planDay), 60 km from home (the independent check
    // 16.12.2026: the floor was to home, so the last hours of every such day sailed home instead of anchoring 3 km off)
    const A = {x:F.x + 30, y:F.y + 3}, G = {x:A.x, y:A.y - 3}, toA = (energy, work) => { atLine(energy); b.pos = {x:G.x, y:G.y}; b.status = 'sailing'; b.fishUntil = null;
      S.plan.idx = 0; S.plan.wps = (work ? [{x:G.x, y:G.y, port:null, fish:0, act:{op:'cycle', kind:'line', n:4, fid:'f1', final:true, only:'haul', due:S.t / 60 + 0.5}}] : []).concat([{x:A.x, y:A.y, port:null, fish:0, anchor:true}]); };
    toA(10, false); step(); t.ok(departed === 0 && endsAt() === 'anker', 'på vei til hvileplassen (anker) uten mer arbeid: står, ikke hjem');
    toA(22, true); step(); t.ok(departed === 0 && haulLeft(), 'trekk igjen og hvileplassen 3 km unna med 22 %: trekket gjøres, gulvet regnes langs ruta dit, ikke hjem');
    toA(22, true); S.sleep = {t0:S.t, until:S.t + 480, alone:true}; step();
    t.ok(departed === 0 && !haulLeft() && endsAt() === 'anker' && /ankerplassen/.test(note().no), 'sovnet med trekk igjen: til hvileplassen, ikke hjem', note().no);
    // 7. a haul in hand, awake: finished first (asleep alone it stands still, so then she goes)
    atLine(10); b.gop = {op:'haul', kind:'line'}; step(); t.ok(haulLeft(), 'våken midt i et trekk: trekket gjøres ferdig først'); b.gop = null;
    // 8. what the sleep screen and the log promise (plan2TakesIn): only where the plan will take her in
    atLine(10); t.ok(K.plan2TakesIn() === true, 'alene på planen ute: «Driftsplanen tar båten inn»');
    b.hove = {since:S.t}; t.ok(K.plan2TakesIn() === false, 'ligger bi: ikke lovet'); b.hove = null;
    b.status = 'adrift'; t.ok(K.plan2TakesIn() === false, 'tom for drivstoff: ikke lovet'); b.status = 'fishing';
    o.held = {t:S.t}; t.ok(K.plan2TakesIn() === false, 'du har tatt over båten: ikke lovet'); o.held = null;
    // 10. your own jigging by hand, awake, with the plan on (plan2HandJig, not a takeover): the plan waits for you as before (the third
    // check 16.12.2026: the jigging was stopped and she sailed home)
    atSea(8); o.hold = 0; o.run.wait = null; b.status = 'fishing'; b.fishUntil = S.t + 60; step();
    t.ok(departed === 0 && b.status === 'fishing', 'du jukser selv, våken: planen venter på deg som før', {st:b.status, departed});
    // 11. a route point with a wait (plan2Cut gives the point before a haul its minutes): the bend stays, the wait goes
    atLine(10); S.plan.idx = 0; b.status = 'sailing'; b.fishUntil = null; const orig = {x:F.x - 1, y:F.y + 1, port:null, fish:1.5, leia:true}; S.plan.wps.splice(1, 0, orig); step();
    { const bend = S.plan.wps.find(w => w.leia); t.ok(!haulLeft() && bend && bend.fish === 0 && orig.fish === 1.5 && endsAt() === 'husoy', 'rutepunkt med venting: svingen står, ventingen går', S.plan.wps.map(w => w.leia ? 'leia:' + w.fish : w.act ? 'trekk' : w.port || 'p')); }
    // 9. she could not leave (depart false): the plan's half hour wait holds, not a new try and two log lines every minute
    atSea(8); K.set('depart', () => false); step(); const n0 = (o.log || []).length; S.t += 1; step(); S.t += 1; step();
    t.ok(o.run.wait.k === 'cant' && (o.log || []).length === n0, 'kom seg ikke av sted: venter en halv time som før, uten nye linjer i loggen hvert minutt', [o.run.wait.k, n0, (o.log || []).length]);
  } finally { for (const n in keep) K.set(n, keep[n]); S.ops = null; S.plan = null; S.sleep = null; }
}
