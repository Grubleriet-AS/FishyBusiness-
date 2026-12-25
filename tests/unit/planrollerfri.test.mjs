// The plan's Start with the named skipper or mate ashore for a while (tilbakemelding #1500, 25.12.2026): you are not aboard, both are
// named, and one has time off or comes along on some days only. The check said that a skipper and a mate must be appointed, and Start did
// nothing, though the Crew page showed them both. The engine only waits for them (plan2CrewWhy), so the check lets the plan start and says
// who is away. With a role that nobody has, it is refused as before.
export default function (t){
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
  t.eq([C.ok, roles(C), says(C, /^Per har fri.*Per Berg er bare med .*biyrke/)], [true, false, true], 'styrmannen har biyrke og er i land i dag: planen kan startes, og dagene hans står der');
  C = crew(c => { delete c[1].mate; });
  t.eq([C.ok, roles(C), C.go.includes('mannskap')], [false, true, true], 'ingen styrmann utnevnt: planen avvises som før');
  C = crew(c => { c[1].off = true; delete c[1].mate; });
  t.eq([C.ok, roles(C)], [false, true], 'ingen styrmann utnevnt, og den andre har fri: avvises som før');
  S.crew = [];
  t.eq([roles(K.plan2Check(o))], [true], 'ingen mannskap: avvises som før');
}
