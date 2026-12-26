// Mannskapsstyring S2 (docs/planer/mannskapsstyring.md, steg 214): the orders in the share-out of the work (core/13-work.js workAssign).
// Each in the crew is on Auto until given an order: a set job (c.post), a rest on order (c.ord), your own set job («Sløye selv»,
// S.myPost) and a crew job on pause (j.hold). Auto with no order is the share-out as it was, in every situation below; an order is
// the first choice where it has work, after the helm, the lines, the haul and the cook (V2), and with no work there the person helps
// where Auto puts them (V3). The same with the game closed: the orders are data on the person, with no dice.
// (MS2_FP=1 prints a fingerprint of the Auto share-out in all the situations, to compare with the code from before the orders:
// node tests/unit/run.mjs mannskapsordre with the old core and the new gives the same line)
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), W = K.get('window'), {applyVessel, workAssign} = K, b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3); const ORIG = {meAboard:K.meAboard, moorPhase:K.moorPhase, mealDue:K.mealDue};
  let hn = 0; const hand = (sk) => { const c = Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:10, morale:62, traits:[], st:'fiske', hab:{}}); c.id = 'kx' + (++hn);
    for (const k in c.attr) c.attr[k] = 3; for (const k in c.gear) c.gear[k] = sk && sk[hn] != null ? sk[hn] : 3; delete c.mate; delete c.sk; return c; };
  const lot = kg => ({sp:'torsk', cls:1, kg, n:Math.round(kg / 3), bled:true, iced:false, hr:0, fresh:100, gut:false, hook:true});
  // one situation: the boat, the hands, where she is and what she does
  const T0 = 20 * 1440 + 10 * 60, sit = o => { S.t = T0; S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = o.type || 'sjark'; applyVessel(); S.crew = []; hn = 0; for (let i = 0; i < (o.n || 0); i++) S.crew.push(hand(o.sk));
    K.set('meAboard', o.me === false ? () => false : ORIG.meAboard); K.set('moorPhase', o.mp ? () => o.mp : ORIG.moorPhase); K.set('mealDue', o.meal ? () => true : ORIG.mealDue);
    b.status = o.st || 'fishing'; b.port = b.status === 'port' ? 'husoy' : null; b.gop = o.gop || null; b.deckStop = !!o.stop; b.gear = true; b.anch = false; b.ice = 500; b.lieHelm = null;
    S.plan = null; S.jobs = o.jobs ? o.jobs.map(j => Object.assign({}, j)) : []; S.sleep = null; S.rest = null; S.energy = 90; S.mySt = o.mySt || 'fiske'; S.myPost = null; S.meal = null;
    S.equip = Object.assign({}, S.equip, {jukse:o.reels || 0, jukseLv:1}); applyVessel(); W.jigActive = false; S.settings.gut = true; S.settings.ice = true;
    S.hold = o.kg ? [lot(o.kg)] : []; };
  // each standing where the minute before put him, with the reason he had, as workMinute leaves them
  const mins = m => { const out = []; for (let i = 0; i < m; i++){ S.t++; const A = workAssign(); for (const p of A){ if (p.c){ p.c.st = p.st; p.c.why = p.why; } else S.mySt = p.st; }
    out.push(A.map(p => (p.c ? p.c.id : 'me') + ':' + p.st + ':' + p.why + ':' + (p.role || '') + ':' + (p.jw ? p.jw.kind : ''))); } return out; };
  const egn = {kind:'egn', n:2, h:1.5, until:null}, fr = {kind:'last', h:0.5, until:null};
  const SIT = {
    'juksa, alene': {n:0, reels:2, kg:40},
    'juksa, to hender, maskiner og fullt kar': {n:2, reels:4, kg:300, me:false},
    'juksa, fire hender og deg': {n:4, reels:4, kg:150},
    'line, trekk': {n:2, kg:60, gop:{kind:'line', op:'haul'}},
    'garn, trekk med fire': {n:4, kg:80, gop:{kind:'garn', op:'haul'}},
    'teiner, trekk': {n:2, gop:{kind:'teine', op:'haul'}},
    'line, setting': {n:2, gop:{kind:'line', op:'set'}},
    'havn, egning': {n:2, st:'port', jobs:[egn]},
    'havn, last på kaia, alene': {n:0, st:'port', jobs:[fr]},
    'kai, fortøyning': {n:2, st:'port', mp:'lines'},
    'fart, med to': {n:2, st:'sailing', kg:120},
    'stoppet for å sløye, fire': {n:4, reels:2, kg:200, stop:true},
    'fart, kokken': {n:2, st:'sailing', meal:true},
  };
  const run = (name, m, pre) => { sit(SIT[name]); if (pre) pre(); return mins(m); };

  // ---- Auto with no order is the share-out as it was: the fields absent, and the fields there with no order in them, give the same
  // minute for minute (and the fingerprint below is the same as with the code from before the orders)
  const fp = [];
  for (const name in SIT){ const A = run(name, 30), B = run(name, 30, () => { for (const c of S.crew){ c.post = null; c.ord = null; } S.myPost = null; for (const j of S.jobs) j.hold = false; });
    const i = A.findIndex((x, k) => JSON.stringify(x) !== JSON.stringify(B[k]));
    t.ok(i < 0, 'Auto uten ordre er lik byte for byte: ' + name, i < 0 ? null : {min:i, uten:A[i], med:B[i]}); fp.push(name + '=' + A.join('|')); }
  // the fingerprint of Auto in all these situations: the same with the code from before the orders (aa70219) and after. A change to
  // Auto on purpose (S3 sends the most tired to the bunk) changes it: then the new number is written here with the reason
  { let h = 0; const s = fp.join('#'); for (let i = 0; i < s.length; i++) h = (h * 31 + s.charCodeAt(i)) >>> 0;
    if (typeof process !== 'undefined' && process.env && process.env.MS2_FP) console.log('MS2_FP ' + h + ' ' + s.length);
    t.eq(h + ' ' + s.length, '1569331464 21747', 'Auto er den samme som før ordrene (fingeravtrykket av fordelingen i alle situasjonene)'); }
  // (and one order left on changes it: the same situation with one hand set to the reels)
  { const A = run('juksa, to hender, maskiner og fullt kar', 20), B = run('juksa, to hender, maskiner og fullt kar', 20, () => { S.crew[0].post = 'fiske'; });
    t.ok(JSON.stringify(A) !== JSON.stringify(B), 'en ordre som står på, gir en annen fordeling (testen over ser forskjellen)'); }

  // ---- a set job: #900, the havsjark with two hands, four reels and a full tub. Set to the reels, he stands at them every minute,
  // and says why; the other works the tub as Auto would
  { const M = run('juksa, to hender, maskiner og fullt kar', 20, () => { S.crew[0].post = 'fiske'; });
    t.ok(M.every(A => A.some(x => x.startsWith('kx1:fiske:order'))), 'fast jobb ved maskinene: han står der hvert minutt, med grunnen «fast jobb»', M[5]);
    t.ok(M.slice(5).every(A => A.some(x => /^kx2:(sloy|is):/.test(x))), 'og den andre tar karet (fra han har sett seg om)', M[5]);
    t.eq(K.workWhyText({why:'order'}), 'fast jobb', 'grunnen i klartekst'); }
  // set to the table with no fish: he helps where Auto puts him (V3), says so, and is back at the table the minute fish is there
  { sit({n:2, reels:4, kg:0, me:false}); S.crew[0].post = 'sloy'; const M0 = mins(5);
    t.ok(M0.every(A => A.some(x => x.startsWith('kx1:fiske:postIdle'))), 'fast jobb ved bordet uten fisk: hjelper til ved rekka, «ingenting på den faste jobben nå»', M0[4]);
    S.hold = [lot(50)]; const M1 = mins(1); t.ok(M1[0].some(x => x.startsWith('kx1:sloy:order')), 'fisk i karet: tilbake ved bordet samme minutt', M1[0]); }
  // what goes before a set job (V2): the helm under way, and the haul when it needs him
  { sit({n:1, st:'sailing', kg:50, me:false}); S.crew[0].post = 'sloy'; const M = mins(3);
    t.ok(M.every(A => A[0].startsWith('kx1:ror:postRor')), 'alene om bord med fast jobb ved bordet: han tar roret under fart, «fast jobb, men roret går foran»', M[2]); }
  { sit({n:2, kg:60, gop:{kind:'garn', op:'haul'}, me:false}); S.crew[0].post = 'sloy'; const M = mins(3);
    t.ok(M.every(A => A.some(x => x.startsWith('kx1:haling:postHal'))), 'garnet trekkes og trenger to: han med fast jobb ved bordet haler, «redskapet hales nå»', M[2]); }
  // two set to the one place for bleeding: the better at it gets it, the other goes on Auto
  { sit({n:3, kg:30, gop:{kind:'line', op:'haul'}, me:false, sk:{1:2, 2:5, 3:3}}); S.crew[0].post = 'blogg'; S.crew[1].post = 'blogg'; const M = mins(3);
    t.ok(M.every(A => A.some(x => x.startsWith('kx2:blogg:order')) && !A.some(x => x.startsWith('kx1:blogg'))), 'to med fast jobb på én plass: den flinkeste får den', M[2]); }
  // a cook set to the galley takes the meal when it is due
  { sit({n:2, st:'sailing', meal:true, me:false, sk:{}}); S.crew[0].attr.kokk = 1; S.crew[1].attr.kokk = 5; S.crew[0].post = 'kokk'; const M = mins(2);
    t.ok(M.every(A => A.some(x => x.startsWith('kx1:kokk:order'))), 'fast jobb som kokk: han lager maten, også når en annen er flinkere', M[1]); }
  // a crew job set: he goes to the baiting in port
  { sit({n:2, st:'port', jobs:[egn], me:false}); S.crew[1].post = 'egn'; const M = mins(2);
    t.ok(M.every(A => A.some(x => x.startsWith('kx2:egn:order:') && x.endsWith(':egn'))), 'fast jobb på egning: han egner', M[1]); }

  // the ice (the kontroll 09.12.2026): set to the ice with the tub full and the other set to the reels, he guts and ices it himself
  // instead of going to the rail; with a hand on Auto beside him, he ices and stays there, without running between the table and the ice
  { sit({n:2, reels:4, kg:200, me:false}); S.crew[0].post = 'fiske'; S.crew[1].post = 'is'; const M = mins(12);
    t.ok(M.every(A => A.some(x => x.startsWith('kx1:fiske:order')) && A.some(x => /^kx2:(sloy:postSloy|is:order)/.test(x))), 'fast jobb ved isen, den andre ved maskinene: han sløyer og iser selv, ingen fisk står og venter', M[11]);
    t.eq(K.workWhyText({why:'postSloy'}), 'fast jobb ved isen: sløyer og iser selv', 'grunnen i klartekst'); }
  { sit({n:2, reels:4, kg:200, me:false}); S.crew[0].post = 'is'; S.crew[0].st = 'pause'; let gut = 0; const M = []; for (let i = 0; i < 12; i++){ if (i % 5 === 0) S.hold.push(lot(20)); M.push(...mins(1)); K.deckMinute(); }
    const at = M.map(A => A.find(x => x.startsWith('kx1:')).split(':')[1]), k2 = M.findIndex(A => A.some(x => /^kx2:sloy:/.test(x)));
    // (the first minutes the other stands at the rail where he was, until he looks around: the one set to the ice guts or ices meanwhile)
    t.ok(k2 >= 0 && k2 <= 5 && at.slice(k2).every(x => x === 'is') && M.slice(k2).every(A => A.some(x => /^kx2:sloy:/.test(x))), 'fast jobb ved isen med en på Auto: fra den andre har tatt bordet, står han ved isen hvert minutt, uten veksling', at); }
  // ---- a rest on order: out of the work, also when she stops to gut and everyone else goes on deck; it ends at its time
  { sit({n:3, reels:2, kg:200, stop:true, me:false}); S.crew[0].ord = {k:'hvil', til:S.t + 10}; S.crew[0].fatigue = 60; const M = mins(5);
    t.ok(M.every(A => A.some(x => x.startsWith('kx1:pause:ordRest'))), 'hvil på ordre: han står utenfor arbeidet, også når alle tar i på dekk', M[4]);
    t.eq(K.workWhyText({why:'ordRest'}), 'hviler på ordre', 'grunnen i klartekst');
    for (let i = 0; i < 6; i++){ S.t++; K.workMinute(); }
    t.ok(!S.crew[0].ord && S.crew[0].st !== 'pause', 'tida er ute: ordren tas bort, og han er tilbake i arbeidet', [S.crew[0].ord, S.crew[0].st]); }
  { sit({n:2, kg:0, me:false}); S.crew[0].ord = {k:'hvil', til:null}; S.crew[0].fatigue = 15; S.t++; K.workMinute();
    t.ok(!S.crew[0].ord, 'hvil på ordre ender når han er under 20 sliten', S.crew[0].ord); }
  // (the helm: one resting on order takes it only when nobody else can)
  { sit({n:2, st:'sailing', me:false}); S.crew[0].mate = true; S.crew[0].ord = {k:'hvil', til:S.t + 100}; S.crew[0].fatigue = 60; const M = mins(2);
    t.ok(M.every(A => A.some(x => x.startsWith('kx2:ror:')) && A.some(x => x.startsWith('kx1:pause:ordRest'))), 'styrmannen hviler på ordre: den andre tar roret', M[1]); }

  // (lying still with the engine running her while you jig by hand, and the only other resting on order: he takes the helm, you stay at
  // the rail; the kontroll 09.12.2026)
  { sit({n:1, reels:0, kg:0}); b.lieHelm = S.t + 1; W.jigActive = true; S.crew[0].ord = {k:'hvil', til:S.t + 100}; S.crew[0].fatigue = 60; const M = mins(1); b.lieHelm = null; W.jigActive = false;
    t.ok(M[0][0] === 'me:fiske:jig::' && M[0].some(x => x.startsWith('kx1:ror:')), '«Jukse selv» mens motoren holder henne og den andre hviler på ordre: du blir ved rekka, han tar roret', M[0]); }
  // ---- «Sløye selv» (S.myPost): you stand at the table while there is fish, and leave the helm to the others when they can take it
  { sit({n:2, reels:2, kg:150}); S.myPost = 'sloy'; const M = mins(5);
    t.ok(M.every(A => A[0].startsWith('me:sloy:order')), '«Sløye selv»: du står ved bordet hvert minutt', M[4]); }
  { sit({n:1, st:'sailing', kg:150}); S.myPost = 'sloy'; const M = mins(3);
    t.ok(M.every(A => A.some(x => x.startsWith('kx1:ror:')) && A[0].startsWith('me:sloy:order')), '«Sløye selv» under fart med en til om bord: han tar roret, du sløyer', M[2]); }
  { sit({n:0, st:'sailing', kg:150}); S.myPost = 'sloy'; const M = mins(3);
    t.ok(M.every(A => A[0].startsWith('me:ror:postRor')), '«Sløye selv» alene under fart: du tar roret, for ingen andre kan', M[2]); }

  // ---- the job taken with your own eyes on deck (OWN_POST, steg 299): the same order, before «Sløye selv», and never in the save
  { sit({n:2, reels:2, kg:150}); S.myPost = 'sloy'; K.set('OWN_POST', 'fiske'); const M = mins(3), j = JSON.parse(JSON.stringify(S)); K.set('OWN_POST', null); const N = mins(2);
    t.ok(M.every(A => A[0].startsWith('me:fiske:order')) && j.myPost === 'sloy' && !JSON.stringify(j).includes('OWN_POST') && N[1][0].startsWith('me:sloy:order'), 'jobben fra egne øyne går foran «Sløye selv», er ikke i lagringen, og valget står etterpå', [M[2][0], j.myPost, N[1][0]]); }

  // ---- a crew job on pause: nobody takes it, its countdown stands, and it does not hold her at the quay
  { sit({n:2, st:'port', jobs:[egn], me:false}); const j = S.jobs[0]; j.hold = true; const A = workAssign(); K.jobW(j); const u0 = (j.until = S.t + 90), wd0 = j.wd;
    for (let i = 0; i < 5; i++){ S.t++; K.jobMinute(j, workAssign()); }
    t.ok(!A.some(p => p.jw === j) && j.wd === wd0 && j.until === u0 + 5, 'jobb på pause: ingen tar den, og nedtellingen står', {on:A.map(p => p.st), wd:[wd0, j.wd], until:[u0, j.until]});
    t.eq([K.jobsLive().length, K.jobsDone()], [0, null], 'og den holder ikke båten ved kaia');
    j.hold = false; const B = workAssign(); t.ok(B.some(p => p.jw === j), 'pausen tatt bort: de egner igjen', B.map(p => p.st)); }
  { sit({n:2, st:'port', jobs:[fr], me:false}); S.jobs[0].hold = true; t.eq(K.jobsLive().length, 1, 'lasta kan ikke settes på pause: den holder båten som før'); }
  // alone in port with the job on pause: it does not call you down from the rest, and the end moved from outside (overtime) leaves it standing
  { sit({n:0, st:'port', jobs:[egn]}); const j = S.jobs[0]; j.hold = true; t.eq([K.jobsOnlyMe(), K.jobsMineUntil()], [false, null], 'alene i havn med jobben på pause: den holder deg ikke ved båten');
    K.jobW(j); j.until = S.t + 60; j.uw = j.until; const wd0 = j.wd; j.until = S.t + 30; S.t++; K.jobMinute(j, []); t.ok(j.wd === wd0, 'overtid på en jobb på pause trekker ikke ned arbeidet', [wd0, j.wd]);
    S.jobs.push(Object.assign({}, fr)); t.eq([K.jobsFreight(), K.jobsCrewOnly()], [true, true], 'last og en jobb på pause: det er lasta som holder båten'); }

  // ---- the operations plan's watch below goes before a set job (Mannskapsstyring S5, V5 A): one asleep on the watch below is not in the
  // share-out whatever their order, and is back at the set job when the watch changes
  { sit({n:3, reels:4, kg:150, me:false}); S.crew[2].post = 'sloy'; S.crew[2].sleepW = true; const M = mins(2);
    t.ok(M.every(A => !A.some(x => x.startsWith('kx3:'))), 'frivakta i døgndriften går foran fast jobb: hun sover, og fordelingen tar henne ikke med', M[1]);
    delete S.crew[2].sleepW; const M2 = mins(1); t.ok(M2[0].some(x => x.startsWith('kx3:sloy:order')), 'vakta skifter: hun er tilbake ved bordet med en gang', M2[0]); }
  // ---- an order not known, and the move to another boat: the person is on Auto
  { const c = hand(); c.post = 'ror'; c.ord = {k:'sov'}; K.crewUpgrade(c); t.ok(!('post' in c) && !('ord' in c), 'en ukjent ordre i en lagring gir Auto', [c.post, c.ord]);
    const d = hand(); d.post = 'sloy'; d.ord = {k:'hvil', til:9}; K.crewUpgrade(d); t.eq([d.post, d.ord && d.ord.k], ['sloy', 'hvil'], 'en kjent ordre står'); }

  // ---- the same with the game closed: a day at sea with orders played as the open game plays it and as the time away is played (the
  // fleet loop binds the boat, LANDQ.away and FS_AWAY on: ui/08-actions.js playMinutes, catchUp), from the same start: the same
  // share-out every minute, the same fatigue and the same fish gutted and iced. (The catch itself needs the coast's data, which the
  // core here has not: the fishing minute is played in the browser tests.)
  // (the mistakes on deck, crewSlip, draw on the crew's seeded dice and write with fmt from ui/; both given here as the game has them)
  { const G = K.get('globalThis'); if (typeof G.fmt !== 'function') G.fmt = (x, n) => Number(x).toFixed(n).replace('.', ',');
    const day = away => { K.ensureFleet(); sit({n:3, reels:4, kg:0, me:false}); W.CREW_SEED = 11; S.crew[0].post = 'fiske'; S.crew[1].post = 'sloy'; S.crew[2].ord = {k:'hvil', til:S.t + 180}; S.crew[2].fatigue = 55;
      const v = K.curVessel(); K.storeVessel(v); const log = [];
      const one = () => { for (let i = 0; i < 24 * 60; i++){ if (S.t % 60 === 0){ for (const c of S.crew) c.fatigue = Math.min(100, c.fatigue + K.crewSeaFat(c, true, Object.values(c.wk || {}).reduce((a, m) => a + m, 0) / 60, false)); for (const c of S.crew) c.wk = {}; log.push(S.crew.map(c => c.fatigue.toFixed(3)).join('/')); }
          if (i % 30 === 0) S.hold.push(lot(25)); S.t++; const A = K.workMinute(); K.deckMinute(); log.push(A.map(p => p.st).join(',')); } };
      K.set('FS_AWAY', away); K.get('LANDQ').away = away; try { if (away) K.onVessel(v, one); else one(); } finally { K.set('FS_AWAY', false); K.get('LANDQ').away = false; }
      const gut = S.hold.reduce((a, x) => a + (x.gut ? x.kg : 0), 0), iced = S.hold.reduce((a, x) => a + (x.iced ? x.kg : 0), 0);
      return {log:log.join('|'), fat:S.crew.map(c => Math.round(c.fatigue * 1000) / 1000), gut:Math.round(gut * 1000) / 1000, iced:Math.round(iced * 1000) / 1000, ord:S.crew.map(c => !!c.ord)}; };
    const O = day(false), C = day(true);
    t.ok(O.log === C.log, 'et døgn med ordre: samme fordeling hvert minutt med spillet lukket som åpent', (() => { const a = O.log.split('|'), c = C.log.split('|'), i = a.findIndex((x, k) => x !== c[k]); return {min:i, aapent:a.slice(i, i + 3), lukket:c.slice(i, i + 3)}; })());
    t.eq([C.fat, C.gut, C.iced, C.ord], [O.fat, O.gut, O.iced, O.ord], 'og samme slitenhet, samme sløyde og isede kilo, og hvilen er over begge ganger');
    t.ok(O.gut > 100 && O.log.includes('fiske,sloy,pause') && /fiske,sloy,(sloy|is|fiske)/.test(O.log), 'døgnet er ikke tomt: fisk sløyd, hvilen og så arbeidet', [O.gut, O.log.slice(0, 120)]); }

  K.set('meAboard', ORIG.meAboard); K.set('moorPhase', ORIG.moorPhase); K.set('mealDue', ORIG.mealDue); S.myPost = null;
}
