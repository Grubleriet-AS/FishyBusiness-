// Round the clock on a boat whose crew places are all taken (tilbakemelding #1710, 26.12.2026): with you on another boat a sjark with room
// for three in the crew has three aboard and nowhere to put a fourth, but the plan said «ansett 1 til». It now says what can be done: you
// go aboard, those ashore come back, or hire as many as there are places for. With a place free the words are the ones from before.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat; S.tut = 0; b.status = 'port'; b.port = 'senjahopen'; b.gear = true; S.lic = {};
  K.set('drRulesWhy', () => null);   // (no map in the unit tests)
  const names = ['Ole Hansen', 'Per Berg', 'Kari Nilsen', 'Jan Olsen', 'Rune Lie', 'Siv Dahl'];
  // the plan's own check on a boat with n in the crew, `off` of them ashore, and you aboard or on another boat: its word on the watches
  const say = (type, n, off, me, lang = 'no') => { S.lang = lang; b.type = type; K.applyVessel(); S.me = me ? S.cur : 'nobody';
    S.crew = names.slice(0, n).map((name, i) => Object.assign(K.genCrew(), {name, bi:false, off:i >= n - off, offUntil:S.t + 2880, fatigue:10}));
    if (n) K.setSkipper(S.crew[0].id); if (n > 1) K.setMate(S.crew[1].id);
    const o = K.plan3New({x:500, y:300}, 'juksa', {tackle:'mark'}); o.home = 'senjahopen'; o.rhythm = 'watch'; o.places = [{id:'j1', k:'juks', x:500, y:300}]; S.ops = o;
    const C = K.plan2Check(o), i = C.errors.findIndex(e => /^Døgndrift|^Round the clock/.test(e)); return i < 0 ? null : {e:C.errors[i], go:C.go[i]}; };
  const types = Object.keys(K.VESSELS).filter(k => { const V = K.VESSELS[k]; return V.cls !== 'hav' && V.watch && V.berths >= 4 && V.crewMax === 3; });
  t.ok(types.length > 0, 'båter med plass til tre i mannskapet og døgndrift: ' + types.join(', '));
  for (const type of types){
    let r = say(type, 3, 0, false);
    t.ok(r && !/ansett/i.test(r.e) && /gå om bord selv/i.test(r.e) && /plass til 3 i mannskapet/.test(r.e) && r.go === 'mannskap', type + ', full og du på en annen båt: gå om bord selv, ikke «ansett» (' + (r && r.e) + ')');
    r = say(type, 2, 0, false);
    t.ok(r && /ansett 1 til/i.test(r.e) && /gå om bord selv/i.test(r.e), type + ', to av tre og du på en annen båt: ansett 1 og gå om bord selv (' + (r && r.e) + ')');
    r = say(type, 3, 1, true);
    t.ok(r && !/ansett|gå om bord/i.test(r.e) && /vent til 1 som er i land, er tilbake/i.test(r.e), type + ', full, du om bord og én har fri: vent (' + (r && r.e) + ')');
    r = say(type, 3, 1, false);
    t.ok(r && !/ansett/i.test(r.e) && /gå om bord selv/i.test(r.e) && /vent til 1 /i.test(r.e), type + ', full, du på en annen båt og én har fri: begge deler (' + (r && r.e) + ')');
    r = say(type, 2, 0, true);
    t.ok(r && /Dere er 3; ansett 1 til på Mannskap-siden\.$/.test(r.e), type + ', ledig plass og du om bord: som før');
    t.eq(say(type, 3, 0, true), null, type + ', full og du om bord: døgndriften går');
    r = say(type, 3, 0, false, 'en');
    t.ok(r && !/hire/i.test(r.e) && /go aboard yourself/i.test(r.e), type + ', engelsk (' + (r && r.e) + ')');
  }
  t.ok(/ansett 1 til på/.test((say('kyst21', 3, 0, false) || {}).e), 'kyst21 (plass til fem), tre om bord uten deg: ansett 1 til, som før');
  S.lang = 'no';
  // the page's short words, under «Dagdrift»
  const w = K.plan2WatchWhy({house:true, bunks:4, crewMax:3, signed:3, me:{aboard:false}}, 3, true);
  t.ok(w.k === 'crew' && !/ansett/i.test(w) && /gå om bord selv$/.test(w), 'kort: ' + w);
  // every coastal boat, crew and time off: never told to hire more than there are places for, and what is asked for adds up to four aboard
  const bad = []; let n = 0;
  for (const type of Object.keys(K.VESSELS)){ const V = K.VESSELS[type]; if (V.cls === 'hav') continue;
    for (let c = 0; c <= Math.min(V.crewMax, names.length); c++) for (let off = 0; off <= c; off++) for (const me of [true, false]){
      const r = say(type, c, off, me); if (!r || r.go !== 'mannskap') continue; n++;
      const hire = +(/ansett (\d+)/i.exec(r.e) || [0, 0])[1], wait = +(/vent til (\d+)/i.exec(r.e) || [0, 0])[1], self = /gå om bord selv/i.test(r.e) ? 1 : 0;
      if (hire > V.crewMax - c || wait > off || (self && me) || c - off + (me ? 1 : 0) + hire + wait + self !== 4) bad.push([type, c, off, me, r.e]); } }
  t.ok(n > 30, n + ' mannskap prøvd'); t.eq([bad.length, bad[0] || null], [0, null], 'rådet går alltid an å følge og gir fire om bord');
}
