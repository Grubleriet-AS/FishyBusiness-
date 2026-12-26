// The plan's Start with the named skipper or mate ashore for a while (tilbakemelding #1500, 25.12.2026): you are not aboard, both are
// named, and one has time off or comes along on some days only. The check said that a skipper and a mate must be appointed, and Start did
// nothing, though the Crew page showed them both. The engine only waits for them (plan2CrewWhy), so the check lets the plan start and says
// who is away. With a role that nobody has, it is refused as before.
export default async function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.status = 'port'; b.port = 'senjahopen'; b.gear = true; S.me = 'nobody';
  const man = name => Object.assign(K.genCrew(), {name, bi:false, off:false, fatigue:10});
  const o = K.plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); o.home = 'senjahopen'; o.rhythm = 'day'; o.places = [{id:'j1', k:'juks', x:500, y:300}]; o.jig = true; S.ops = o;
  S.lic = {};   // (a licence, so the open group is not asked about)
  K.set('drRulesWhy', () => null);   // (no map in the unit tests: the water's rules are not what is asked here)
  const crew = (set) => { S.crew = [man('Ole Hansen'), man('Per Berg')]; K.setSkipper(S.crew[0].id); K.setMate(S.crew[1].id); set(S.crew); return K.plan2Check(o); };
  const roles = C => C.errors.some(e => /utnevnt/.test(e)), says = (C, re) => C.warnings.some(w => re.test(w));
  let C = crew(() => {});
  t.eq([C.ok, C.errors, says(C, /har fri/)], [true, [], false], 'begge om bord: planen kan startes, uten advarsel om fri');
  C = crew(c => { c[1].off = true; c[1].offUntil = S.t + 2880; });
  t.eq([C.ok, roles(C), says(C, /^Per har fri, så båten venter\./)], [true, false, true], 'styrmannen har fri: planen kan startes, og siden sier hvem den venter på');
  C = crew(c => { c[0].off = true; c[0].offUntil = S.t + 2880; });
  t.eq([C.ok, roles(C), says(C, /^Ole har fri, så båten venter\./)], [true, false, true], 'skipperen har fri: det samme');
  C = crew(c => { const wd = (K.gDate(S.t / 60).getUTCDay() + 6) % 7; c[1].bi = true; c[1].biDays = [0, 1, 2, 3, 4, 5, 6].map(d => d !== wd); });
  t.eq([C.ok, roles(C), says(C, /^Per har fri.*Per Berg er bare med .*biyrke/)], [true, false, true], 'styrmannen har biyrke og er i land i dag: planen kan startes, og dagene om bord står der');
  C = crew(c => { delete c[1].mate; });
  t.eq([C.ok, roles(C), C.go.includes('mannskap')], [false, true, true], 'ingen styrmann utnevnt: planen avvises som før');
  C = crew(c => { c[1].off = true; delete c[1].mate; });
  t.eq([C.ok, roles(C)], [false, true], 'ingen styrmann utnevnt, og den andre har fri: avvises som før');
  S.crew = [];
  t.eq([roles(K.plan2Check(o))], [true], 'ingen mannskap: avvises som før');

  // ---- every boat and every gear with nobody named away: the answer is the one the check gave before. The change asks plan2CrewWhy only in
  // the branch where a role is missing aboard, so with that answer taken away (null) the check is the one from before; the two are compared
  const why = K.plan2CrewWhy, away = c => { c.off = true; c.offUntil = S.t + 2880; };
  const both = () => { const now = JSON.stringify(K.plan2Check(S.ops)); K.set('plan2CrewWhy', () => null); const was = JSON.stringify(K.plan2Check(S.ops)); K.set('plan2CrewWhy', why); return [now, was]; };
  const three = [man('Ole Hansen'), man('Per Berg'), man('Kari Nilsen')];
  const put = (n, set, me) => { S.crew = three.slice(0, n).map(c => Object.assign({}, c)); if (n) K.setSkipper(S.crew[0].id); if (n > 1) K.setMate(S.crew[1].id); set(S.crew); S.me = me ? S.cur : 'nobody'; };
  const setup = (type, rig) => { b.type = type; K.applyVessel(); S.pgear = K.newPGear(); S.pgear.kits.n = 6; S.pgear.lines.hyse.n = S.pgear.lines.hyse.baited = 8; S.pgear.nets = [{id:'nx', mesh:180, ty:'bunn', n:12, cond:1, max:0.95}]; S.pgear.pots.big = 40;
    Object.assign(S.equip, {linehaler:true, garnhaler:true, teinehaler:true});
    const p = K.plan3New({x:500, y:300}, rig, {tackle:'mark', lk:'hyse', bait:'sild'}); p.home = 'senjahopen'; p.sokSeed = 1; p.places = K.p2Kind(p) ? [{id:'f1', k:'felt', x:500, y:300, n:4, soak:K.p2SoakDef(p), hdg:null, lk:rig === 'line' ? 'hyse' : null}] : [{id:'j1', k:'juks', x:500, y:300}]; S.ops = p; return p; };
  const same = [['begge om bord', 3, () => {}], ['en uten rolle har fri', 3, c => away(c[2])], ['ingen styrmann utnevnt', 3, c => { delete c[1].mate; }], ['ingen skipper utnevnt', 3, c => { delete c[0].sk; }], ['én i mannskapet', 1, () => {}], ['ingen mannskap', 0, () => {}], ['du om bord', 2, () => {}, true], ['du om bord, styrmannen har fri', 2, c => away(c[1]), true]];
  const types = Object.keys(K.VESSELS), rigs = Object.keys(K.RIGS), diff = [], hit = [], wrong = []; let n = 0;
  for (const type of types) for (const rig of rigs) for (const rhythm of ['day', 'watch']){
    const p = setup(type, rig); p.rhythm = rhythm;
    for (const [nm, k, set, me] of same){ put(k, set, me); const [now, was] = both(); n++; if (now !== was) diff.push([type, rig, rhythm, nm]); }
    // the mate away: only a boat with room for two and no teams of her own gets another answer, and only the role's error goes, the wait comes
    put(2, c => away(c[1])); const [now, was] = both().map(x => JSON.parse(x)), only = (K.VESSELS[type].crewMax || 0) >= 2 && !K.p2Lag();
    if (JSON.stringify(now) !== JSON.stringify(was)) hit.push(type);
    const e2 = was.errors.filter(e => !/utnevnt/.test(e)), w2 = now.warnings.filter(w => !/^Per har fri/.test(w));
    const dropped = was.errors.length - e2.length, added = now.warnings.length - w2.length, ok = JSON.stringify(now.errors) === JSON.stringify(e2) && dropped === (only ? 1 : 0) && added === (only ? 1 : 0);
    if (!ok) wrong.push([type, rig, rhythm, dropped, added]);
  }
  t.ok(n === types.length * rigs.length * 2 * same.length && n > 100, types.length + ' båttyper, ' + rigs.length + ' redskaper, dag- og døgndrift, ' + same.length + ' mannskap uten at en utnevnt er borte: ' + n + ' svar sammenlignet');
  t.eq(diff, [], 'ingen utnevnt borte (eller du er om bord): svaret er det samme som før for alle båter og redskaper');
  t.eq(wrong, [], 'styrmannen borte: bare feilen om rollene går og ventingen kommer, og bare på båter med plass til to og uten egne lag');
  t.note('båttyper der svaret endres når styrmannen er borte: ' + [...new Set(hit)].join(', '));

  // (round the clock needs four aboard: with the mate away and only three left the check still says so, before and after)
  { const p = setup('kyst21', 'line'); p.rhythm = 'watch'; const four = m => { S.crew = ['Ole Hansen', 'Per Berg', 'Kari Nilsen', 'Jan Olsen', 'Rune Lie'].slice(0, m).map(man); K.setSkipper(S.crew[0].id); K.setMate(S.crew[1].id); away(S.crew[1]); S.me = 'nobody'; return K.plan2Check(p); };
    const c4 = four(4), c5 = four(5);
    t.eq([c4.ok, c4.errors.length, /^Døgndrift krever fire/.test(c4.errors[0]), c5.ok], [false, 1, true, true], 'døgndrift på kyst21, styrmannen borte: med tre igjen om bord avvises den fordi døgndrift krever fire, med fire igjen kan den startes'); }

  // ---- the engine after Start: she lies at the quay while the mate has time off, also when a running plan must be made again, and goes on
  // when the mate is back. (No map here: the ways are straight and the sea is calm; the crew, the check, the making and the waits are the game's)
  K.set('leiaRoute', async (from, to) => ({wps:[{x:to.x, y:to.y}], d:K.dist(from, to)})); K.set('mapNeed', async () => {}); K.set('plan2LegOk', () => true);
  K.set('hsAt', () => 0.4); K.set('hsOpen', () => 0.4); K.set('windAt', () => 4); K.set('ruBlockMsg', () => null); K.set('plan2RulesWhy', () => null);
  const wait = () => S.ops.run && S.ops.run.wait ? S.ops.run.wait.k : null, tick = async m => { const seen = new Set(); for (let i = 0; i < m; i++){ S.t++; K.plan2Step(S.t / 60); seen.add(b.status + (wait() ? ':' + wait() : '')); if (K.plan2Building(S.ops)) for (let j = 0; j < 400 && K.plan2Building(S.ops); j++) await new Promise(r => setTimeout(r, 1)); } return [...seen]; };
  for (const [type, rig] of [['sjark', 'juksa'], ['sjark', 'line'], ['kyst15', 'garn']]){
    const p = setup(type, rig), P = K.portById('senjahopen').p, tag = type + ', ' + rig + ': '; p.rhythm = 'day'; p.ring = null; p.places[0].x = P.x - 6; p.places[0].y = P.y - 4; p.sok = null;
    b.status = 'port'; b.port = 'senjahopen'; b.pos = {x:P.x, y:P.y}; b.fuel = K.get('BOAT').fuelCap; b.ice = K.get('BOAT').iceCap; S.plan = null; S.jobs = []; S.energy = 100; put(2, c => away(c[1])); S.crew[1].offUntil = S.t + 1e6;
    const err = await new Promise(r => K.get('plan2Make')(p, r)); if (!err) K.plan2Start(p);
    const s1 = await tick(1440);
    t.eq([err, p.on, p.stop, s1.every(x => /^port/.test(x)), s1.includes('port:off')], [null, true, null, true, true], tag + 'startet med styrmannen borte: ligger i kai et døgn og venter på styrmannen (off)');
    if (!p.on) K.plan2Start(p);   // (a plan that goes, whatever became of the start above)
    const m0 = p.made; p.made = {key:'gammel', t:0}; const s2 = await tick(1440);
    t.eq([p.on, p.stop, K.plan2Made(p) && p.made !== m0, s2.every(x => /^port/.test(x)), s2.includes('port:off')], [true, null, true, true, true], tag + 'planen som går, lages på nytt mens styrmannen er borte: ingen stopp, hun ligger i kai og venter');
    S.crew[1].off = false; delete S.crew[1].offUntil; const s3 = await tick(1500);
    t.ok(p.on && !p.stop && s3.some(x => !/^port/.test(x)), tag + 'styrmannen er tilbake: hun kaster loss');
  }
}
