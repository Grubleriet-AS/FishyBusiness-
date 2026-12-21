// Mannskapsstyring S3 (docs/planer/mannskapsstyring.md, steg 215): rest at sea. One in a bunk at sea (c.bunk, core/04-crew.js bunkTick)
// is off the deck and rests as the watch below does, on a boat with bunks only; Auto sends the most tired there when the others hold the
// work (V4 A), a rest on order is taken there, never more than the boat's berths, and never so many that nobody is awake aboard when you
// are not up. #849: two apprentices on the plastsjark came down from red only at the quay. #801: what pulls the effort down, with advice.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel} = K, b = S.boat;
  K.ensureFleet();   // (one vessel, the one you follow: fallAsleep works through the fleet)
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3); const ORIG = {meAboard:K.meAboard};
  const G = K.get('globalThis'); if (typeof G.fmt !== 'function') G.fmt = (x, n) => Number(x).toFixed(n).replace('.', ',');
  let hn = 0; const hand = f => { const c = Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:f, morale:62, traits:[], known:[true, true], st:'fiske', hab:{}, hiredT:0}); c.id = 'hv' + (++hn);   // (known: crewTick names a trait after twelve hours at sea)
    // (the fixed id was lost inside the comment above till 21.12.2026, so every run drew its own: the day's whim and the minute of the natural
    // break go by the id, 13-work.js pWhim and pBreak, and in 3 runs of 100 the hand at 80 stood at his break in «jukser videre»)
    for (const k in c.attr) c.attr[k] = 3; for (const k in c.gear) c.gear[k] = 3; delete c.mate; delete c.sk; delete c.opp; return c; };
  // a boat at sea fishing at noon (no night), the hands with the given fatigue; me: true (you aboard and up), false (ashore), 'bunk'
  const sea = (type, F, me) => { S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = type; applyVessel(); hn = 0; S.crew = F.map(hand); W.CREW_SEED = 5;
    K.set('meAboard', me === false ? () => false : ORIG.meAboard);
    b.status = 'fishing'; b.port = null; b.gop = null; b.deckStop = false; b.anch = false; S.plan = null; S.ops = null; S.jobs = []; S.cevt = null; S.hold = []; S.meal = null;    S.t = 30 * 1440 + 12 * 60; S.rest = null; S.sleep = me === 'bunk' ? {until:S.t + 100000} : null; };   // ('bunk': you asleep, core/15-energy.js asleep)
  const hour = () => { S.t += 60; K.crewTick(S.t / 60); };
  const night = () => { const h = K.gDate(S.t / 60).getUTCHours(); return h >= 22 || h < 6; };   // (crewTick's night, by the game's clock)
  const coldOff = K.coldPen; K.set('coldPen', () => 0);   // (the cold is measured elsewhere; here it would be one of the two things in #801)
  const st = () => S.crew.map(c => (c.bunk || '-') + ':' + Math.round(c.fatigue));

  // ---- Auto: the most tired over 70 goes to the bunk when the others hold the work (under way: a break for the rest), rests there (8 an
  // hour by day, 12 at night), and the one on deck wears as before; up again under 25
  sea('sjark', [80, 40], true); b.status = 'sailing'; hour();
  { const a = S.crew[0], f0 = a.fatigue; t.eq([a.bunk, S.crew[1].bunk], ['auto', undefined], 'havsjark, deg og to: den slitneste over 70 går til køya', st());
    t.ok(!K.crewAboard().includes(a) && K.crewAboard(null, true).includes(a), 'han er ikke på dekk, men om bord', st());
    const g0 = S.crew[1].fatigue; hour(); t.near(a.fatigue, f0 - (night() ? 12 : 8), 0.01, 'i køya til sjøs: 8 mindre sliten i timen om dagen, 12 om natta'); t.ok(S.crew[1].fatigue > g0, 'den på dekk blir slitnere som før', st());
    let up = null; for (let i = 0; i < 10 && up == null; i++){ hour(); if (!a.bunk) up = a.fatigue; } t.ok(up != null && up < 25, 'opp igjen under 25', up); }
  // at night 12 an hour
  sea('sjark', [80, 40], true); b.status = 'sailing'; while (![1, 2].every(k => { const h = K.gDate((S.t + 60 * k) / 60).getUTCHours(); return h >= 22 || h < 6; })) S.t += 60;   // (the next two hours at night)
  hour(); { const a = S.crew[0], f0 = a.fatigue; hour(); t.near(a.fatigue, f0 - 12, 0.01, 'om natta: 12 i timen', st()); }
  // while the reels run and every hand is at work, Auto lets him work on at 80 (measured: sent then, the plastsjark and the havsjark took
  // 6-8 % less in twelve hours), and sends him at once when worn out (90: «Har lite å gi»)
  sea('sjark', [80, 40], true); S.equip = Object.assign({}, S.equip, {jukse:4, jukseLv:1}); applyVessel(); { const A = K.workAssign(); hour();
    t.ok(!S.crew[0].bunk && !A.some(p => p.c && p.st === 'pause'), 'juksa med alle i arbeid: han på 80 jukser videre', [st(), A.map(p => p.st)]); }
  sea('sjark', [92, 40], true); S.equip = Object.assign({}, S.equip, {jukse:4, jukseLv:1}); applyVessel(); hour(); t.eq(S.crew[0].bunk, 'auto', 'utslitt (over 90): til køya med en gang', st());
  // ---- a rest on order is taken in the bunk, and ends under 20 (the order is taken away, and he is back on deck)
  sea('sjark', [50, 40], true); S.crew[1].ord = {k:'hvil', til:null}; hour();
  { const c = S.crew[1]; t.eq(c.bunk, 'ord', 'hvil på ordre: i køya', st()); let back = null; for (let i = 0; i < 8 && back == null; i++){ hour(); K.workMinute(); if (!c.bunk && !c.ord) back = c.fatigue; } t.ok(back != null && back < 20, 'uthvilt under 20: ordren tas bort og han er tilbake på dekk', [back, st()]); }
  // ---- nobody awake aboard: never. With you ashore, the one hand stays up, worn out or not; with two, one goes
  sea('sjark', [95], false); hour(); t.eq(S.crew[0].bunk, undefined, 'du i land og én om bord, utslitt: han legger seg ikke', st());
  sea('sjark', [92, 91], false); hour(); t.eq(S.crew.filter(c => c.bunk).length, 1, 'du i land og to utslitte om bord: bare én legger seg', st());
  sea('sjark', [92, 91], 'bunk'); hour(); t.eq(S.crew.filter(c => c.bunk).length, 1, 'du i køya: én av dem holder vakta', st());
  // (you go to sleep with the last one awake already in the bunk: he gets up in the minute, bunkMinute)
  sea('plastsjark', [91], true); hour(); { const a = S.crew[0]; t.eq(a.bunk, 'auto', 'plastsjark, deg og én, han utslitt: han legger seg mens du er oppe');
    S.sleep = {until:S.t + 600}; K.workMinute(); t.eq(a.bunk, undefined, 'du legger deg: han står opp, for noen må være våken', st()); }
  // ---- the berths: never more in the bunks than the boat has (you in yours counts)
  sea('plastsjark', [50, 50, 50], true); S.crew.forEach(c => c.ord = {k:'hvil', til:null}); hour(); t.eq(S.crew.filter(c => c.bunk).length, 2, 'plastsjarken har to køyer: to på ordre i køya, den tredje hviler på dekk', st());
  sea('plastsjark', [50, 50, 50], 'bunk'); S.crew.forEach(c => c.ord = {k:'hvil', til:null}); hour(); t.eq(S.crew.filter(c => c.bunk).length, 1, 'du i den ene køya: én til', st());
  sea('kyst15', [80, 80, 80, 80, 80, 80, 80], true); S.crew.forEach(c => c.ord = {k:'hvil', til:null}); hour(); t.eq(S.crew.filter(c => c.bunk).length, 6, 'kyst15 har seks køyer', st());
  // ---- the open boats give no rest at sea; on the skiff and the trebåt a rest on order is taking it easy, and it says so
  for (const ty of ['skiff', 'trebat']){ sea(ty, [90], true); S.crew[0].ord = {k:'hvil', til:null}; const f0 = S.crew[0].fatigue; hour();
    t.ok(!S.crew[0].bunk && S.crew[0].fatigue >= f0, ty + ': ingen køye og ingen hvile til sjøs', st()); }
  { sea('trebat', [90], true); S.crew[0].ord = {k:'hvil', til:null}; const A = K.workAssign(); t.eq(K.workWhyText(A.find(p => p.c)), 'tar det med ro: ingen køyer om bord, uthvilt først i land', 'og grunnen sier det ærlig'); }
  // ---- out of the bunk: Auto's when the gear is worked, and everyone in port
  sea('sjark', [80, 40], true); b.status = 'sailing'; hour(); b.status = 'fishing'; b.gop = {kind:'line', op:'haul'}; K.workMinute(); t.eq(S.crew[0].bunk, undefined, 'redskapet trekkes: han står opp', st()); b.gop = null;
  sea('sjark', [80, 40], true); S.crew[1].ord = {k:'hvil', til:null}; hour(); b.status = 'port'; b.port = 'husoy'; K.workMinute(); t.ok(S.crew.every(c => !c.bunk), 'i havn: ingen i køya til sjøs', st());
  // ---- the plan's watch below goes before: nobody to the bunk by Auto while it runs
  sea('sjark', [80, 40, 40, 40], true); b.status = 'sailing'; S.crew[2].sleepW = true; K.set('plan2WatchTick', () => {}); hour(); t.eq(S.crew[0].bunk, undefined, 'døgndriftens frivakt går foran: ingen til køya av Auto', st());
  // ---- #849: the plastsjark with two apprentices worn out, you aboard: Auto takes them down from red at sea, one at a time
  sea('plastsjark', [92, 90], true); S.crew.forEach(c => { c.lv = 'lærling'; }); const F = [st()]; for (let i = 0; i < 12; i++){ hour(); F.push(st()); }
  t.ok(S.crew.every(c => c.fatigue < 60), '#849: to slitne lærlinger på plastsjarken kommer ned fra rødt til sjøs med Auto', F);

  // ---- the kontroll 09.12.2026: one in a bunk counts for the gear and gets up for it (the nets need two aboard), an order too; a rest
  // on order goes to the bunk the minute it is given; one with no bunk free says so; you never fall asleep with everyone in the bunks;
  // the plan's rest at anchor waits for those in the bunk; the one in the water after a fall overboard is not awake
  sea('plastsjark', [92], true); hour(); { const a = S.crew[0]; t.eq([a.bunk, K.handsAboard(), typeof K.gearHands === 'function' ? K.gearHands() : K.handsAboard()], ['auto', 1, 2], 'plastsjark, han i køya: garnet ser to om bord (han står opp til det)');
    b.gop = {kind:'garn', op:'haul'}; K.workMinute(); t.eq([a.bunk, K.handsAboard()], [undefined, 2], 'garnet trekkes: han står opp samme minutt', st()); b.gop = null; }
  sea('sjark', [50, 40], true); b.gop = {kind:'line', op:'haul'}; S.crew[1].ord = {k:'hvil', til:null}; K.workMinute(); t.eq(S.crew[1].bunk, undefined, 'hvil på ordre mens lina trekkes: trekket går foran, ingen til køya', st()); b.gop = null;
  K.workMinute(); t.eq(S.crew[1].bunk, 'ord', 'trekket ferdig: til køya samme minutt, ikke ved neste hele time', st());
  sea('plastsjark', [50, 50, 50], true); S.crew.forEach(c => c.ord = {k:'hvil', til:null}); K.workMinute(); { const A = K.workAssign(), p = A.find(x => x.c && !x.c.bunk);
    t.eq(p && K.workWhyText(p), 'tar det med ro på dekk: ingen ledig køye nå', 'køyene fulle: den tredje sier det ærlig', st()); }
  sea('plastsjark', [91], true); hour(); { const a = S.crew[0]; t.eq(a.bunk, 'auto', 'han i køya, du ved roret');
    K.fallAsleep(K.curVessel()); t.ok(!S.sleep.alone && !a.bunk, 'du sovner av utmattelse: han står opp og tar roret, båten driver ikke', [S.sleep && S.sleep.alone, st()]); S.sleep = null; }
  sea('sjark', [92, 40], true); b.status = 'sailing'; hour(); t.eq([S.crew[0].bunk, K.drFat()], ['auto', S.crew[0].fatigue], 'driftsplanens hvil venter på den i køya også (drFat)');
  sea('sjark', [92, 91], false); S.mob = {vid:S.cur, cid:S.crew[1].id}; hour(); t.eq(S.crew[0].bunk, undefined, 'du i land, den andre i sjøen: den siste om bord legger seg ikke', st()); S.mob = null;
  // ---- #801: what pulls the effort down most, two things, each with advice
  sea('sjark', [85, 10], true); S.meal = {due:S.t - 90, hist:[]}; S.crew[0].cpen = 10;
  { const D = K.crewDrag(S.crew[0]); t.eq(D.map(d => d.k), ['tired', 'quarrel'], 'de to som trekker mest ned, den sterkeste først', D);
    t.eq(D[0].tip, 'Sliten: hvile i køya, eller i land', 'med et råd'); t.eq(K.crewDrag(S.crew[1]).map(d => d.k), ['hungry'], 'den uthvilte: bare sulten', K.crewDrag(S.crew[1])); }
  sea('trebat', [85], true); t.eq(K.crewDrag(S.crew[0])[0].tip, 'Sliten: uthvilt først i land, for det er ingen køyer om bord', 'uten køyer sier rådet det');
  K.set('coldPen', () => 0.2); sea('sjark', [10], true); S.clothes = {olje:0, varme:0}; t.eq(K.crewDrag(S.crew[0])[0].tip, 'Kald: varmedress hos utstyrsbutikken', 'kald uten dress: kjøp en');
  S.clothes = {olje:2, varme:2}; t.eq(K.crewDrag(S.crew[0])[0].k + ':' + K.crewDrag(S.crew[0])[0].tip.slice(0, 22), 'cold:Kald: alle har klærne,', 'kald med dress til alle: rådet er ikke å kjøpe en'); K.set('coldPen', () => 0);

  K.set('meAboard', ORIG.meAboard); K.set('coldPen', coldOff); S.sleep = null; S.crew = [];
}
