// Round the clock on a boat whose crew places are all taken (tilbakemelding #1710, 26.12.2026): with you on another boat a sjark with room
// for three in the crew has three aboard and nowhere to put a fourth, but the plan said «ansett 1 til». It now says what can be done: you
// go aboard, those ashore come back, or hire as many as there are places for. With a place free the words are the ones from before.
import { readFileSync } from 'node:fs';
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

  // ---- every boat, crew, time off and gear against the rule and the words from before #1710, written out here by hand (not taken from the
  // game): who may work round the clock, and the reason (k), are the same everywhere; the words are the same to the letter wherever there
  // are places enough, and only the reason «crew» with too few places left has new ones
  const was = (V, aboard, short, en) => { const cap = V.crewMax + 1, B = V.berths, m = 4 - aboard, a = (k, no, eng, sno, seng) => ({k, txt:short ? (en ? seng : sno) : en ? eng : no});
    if (!V.watch) return a('boat', 'Døgndrift krever styrhus og køyer om bord, og båten har verken styrhus eller køyer.', 'Round the clock needs a wheelhouse and bunks aboard, and the boat has neither.', 'Båten har verken styrhus eller køyer', 'The boat has neither a wheelhouse nor bunks');
    if (!B) return a('boat', 'Døgndrift krever styrhus og køyer om bord, og båten har ingen køyer.', 'Round the clock needs a wheelhouse and bunks aboard, and the boat has no bunks.', 'Båten har ingen køyer', 'The boat has no bunks');
    if (cap < 4) return a('boat', `Døgndrift krever fire om bord, og båten har plass til bare ${cap}, deg medregnet.`, `Round the clock needs four aboard, and the boat has room for only ${cap}, you included.`, `Båten har plass til bare ${cap} om bord`, `The boat has room for only ${cap} aboard`);
    if (B < 4) return a('boat', `Døgndrift krever fire om bord med hver sin køye, og båten har bare ${B}.`, `Round the clock needs four aboard with a bunk each, and the boat has only ${B}.`, `Båten har bare ${B} køyer`, `The boat has only ${B} bunks`);
    if (aboard < 4) return a('crew', `Døgndrift krever fire om bord, deg medregnet: skipper, styrmann og to på dekk. Dere er ${aboard}; ansett ${m} til på Mannskap-siden.`, `Round the clock needs four aboard, you included: a skipper, a mate and two on deck. You are ${aboard}; hire ${m} more on the Crew page.`, `Krever fire om bord, deg medregnet (dere er ${aboard}): ansett ${m} til`, `Needs four aboard, you included (you are ${aboard}): hire ${m} more`);
    if (B < aboard) return a('boat', `Døgndrift krever køyer til alle om bord: båten har ${B}, dere er ${aboard}.`, `Round the clock needs bunks for everyone aboard: the boat has ${B}, you are ${aboard}.`, `Krever køyer til alle om bord (${B} av ${aboard})`, `Needs bunks for everyone aboard (${B} of ${aboard})`);
    return null; };
  // (the page's own call, ui/05d-plan2.js «Ikke døgndrift: …»: the page is not in the unit tests' core, so its source must hold this very
  // call, and the same call is made here on the same state)
  const src = readFileSync(new URL('../../src/js/ui/05d-plan2.js', import.meta.url), 'utf8');
  t.eq(src.split('plan2WatchWhy({').length - 1, 1, 'siden spør planen ett sted');
  t.ok(src.includes('plan2WatchWhy({house:!!V.watch, bunks:V.berths || 0, crewMax:V.crewMax || 0, signed:S.crew.length, me:{aboard:meAboard()}}, crewAboard(null, true).length + (meAboard() ? 1 : 0), true)'), 'siden sender mannskapslista og om du er om bord');
  const page = V => K.plan2WatchWhy({house:!!V.watch, bunks:V.berths || 0, crewMax:V.crewMax || 0, signed:S.crew.length, me:{aboard:K.meAboard()}}, K.crewAboard(null, true).length + (K.meAboard() ? 1 : 0), true);
  const N = {svar:0, ord:0, nye:0, sjekk:0}, gate = [], words = [], fresh = [], rest = [], seen = new Set(), game = K.plan2WatchWhy;
  const hand = names.concat(['Eva Moe', 'Nils Lund']).map(name => Object.assign(K.genCrew(), {name, bi:false, fatigue:10}));
  for (const type of Object.keys(K.VESSELS)){ const V = K.VESSELS[type]; b.type = type; K.applyVessel();
    for (let c = 0; c <= Math.min(V.crewMax, hand.length); c++) for (let off = 0; off <= c; off++) for (const me of [true, false]){
      S.me = me ? S.cur : 'nobody'; S.crew = hand.slice(0, c).map((h, i) => Object.assign({}, h, {off:i >= c - off, offUntil:S.t + 2880, sk:i === 0, mate:i === 1}));
      const at = [type, c, off, me], on = c - off + (me ? 1 : 0), full = 4 - on > V.crewMax - c;   // (full: more are missing than there are places left)
      for (const lang of ['no', 'en']){ S.lang = lang; const st = K.plan2State({v:4, rig:'juksa', places:[]});
        for (const [form, r, short] of [['lang', game(st, on), false], ['kort', game(st, on, true), true], ['siden', page(V), true]]){
          const w = was(V, on, short, lang === 'en'), k = r ? r.k : null; N.svar++;
          if (k !== (w ? w.k : null)) gate.push([...at, form, k, w && w.k]);
          else if (w && w.k === 'crew' && full){ N.nye++; seen.add(type); if (String(r) === w.txt || /undefined|NaN/.test(r)) fresh.push([...at, form, String(r)]); if (form === 'siden' && String(r) !== String(game(st, on, true))) fresh.push([...at, 'siden er ikke planens ord', String(r)]); }
          else if (w){ N.ord++; if (String(r) !== w.txt) words.push([...at, form, String(r), w.txt]); } } }
      S.lang = 'no';
      // the rhythm the plan chooses, and the whole check with every gear, with the rule from before put in its place: only those words may differ
      const old = (st, aboard, short) => { const w = was({watch:st.house, berths:st.bunks, crewMax:st.crewMax}, aboard, short, false); return w && Object.assign(new String(w.txt), {k:w.k}); };
      const both = f => { const now = f(); K.set('plan2WatchWhy', old); try { return [now, f()]; } finally { K.set('plan2WatchWhy', game); } };
      for (const rig of Object.keys(K.RIGS)){ const o = K.plan3New({x:500, y:300}, rig, {tackle:'mark', lk:'hyse', bait:'sild'}); o.home = 'senjahopen'; o.rhythm = 'watch'; o.places = [K.p2Kind(o) ? {id:'f1', k:'felt', x:500, y:300, n:1, soak:24, hdg:null, lk:'hyse'} : {id:'j1', k:'juks', x:500, y:300}]; S.ops = o;
        const [now, before] = both(() => { const C = K.plan2Check(o); return {ok:C.ok, go:C.go, warnings:C.warnings, errors:C.errors, rhythm:K.plan3Rhythm(o)}; }); N.sjekk++;
        const diff = now.errors.filter((e, i) => e !== before.errors[i]).length; now.errors = now.errors.length; before.errors = before.errors.length;
        if (JSON.stringify(now) !== JSON.stringify(before) || diff !== (full && !K.p2Lag() && (was(V, on) || {}).k === 'crew' ? 1 : 0)) rest.push([...at, rig, diff, now, before]); } } }
  const none = (bad, msg) => t.eq([bad.length, bad[0] || null], [0, null], msg);
  t.ok(N.ord > 500 && N.nye > 200 && N.sjekk > 500, `${Object.keys(K.VESSELS).length} båttyper: ${N.svar} svar, ${N.ord} med ordene fra før, ${N.nye} med nye ord, ${N.sjekk} hele sjekker med ${Object.keys(K.RIGS).length} redskaper`);
  none(gate, 'hvem som får døgndrift, og grunnen (k), er som før for alle båter og bemanninger');
  none(words, 'nok ledige plasser: ordrett som før, langt, kort og på siden, norsk og engelsk');
  none(fresh, 'for få ledige plasser: nye ord, også på siden');
  none(rest, 'hele sjekken og rytmen planen velger er som før med alle redskaper; bare den ene setningen skiller');
  t.note('båttyper der ordene er nye når plassene ikke rekker: ' + [...seen].join(', '));
}
