// The opening's funnel from the saves (Jonas 01.12.2026, «Tell fra lagringene»; core/05-vessels.js fraOf, openSum, newState; the server's
// admin_opening, supabase/migrations/20261201230000_apning.sql): a new game carries op:1 and the link it came by; the save's summary says
// how far it has come in the letter, the start and the first trip, and nothing for a game begun before.
// Seen red before the change: fraOf and openSum did not exist, and newState had neither op nor fra.
export default function (t){
  const K = t.K;
  t.eq([K.fraOf('?fra=TT-Fratil_v2'), K.fraOf('?a=1&fra=tt%20trailer&b=2'), K.fraOf('?fra=' + 'x'.repeat(40)), K.fraOf('?fra=%E0%A4%A'), K.fraOf(''), K.fraOf('?from=tt'), K.fraOf(null)],
    ['tt-fratilv2', 'tttrailer', 'x'.repeat(24), '', '', '', ''], 'lenka: små bokstaver, bare a-z, 0-9 og bindestrek, høyst 24 tegn; en ødelagt eller manglende lenke gir tom');
  const S0 = K.newState();
  t.eq([S0.op, S0.fra], [1, ''], 'et nytt spill er merket for trakten (op:1), med tom lenke uten adresse');
  const ids = ['n1', 'nout', 'intro', 'cast1', 'fish', 'land'];
  t.eq(K.openSum({cash:2000}, ids), null, 'et spill begynt før trakten (uten op) gir ikke noe til trakten');
  t.eq(K.openSum({op:1}, ids), {tk:0, pk:0, mp:0, ns:0, n3:0, st:[], f1:0, ln:0, dn:0}, 'et nytt spill som ikke har åpnet brevet: alt null');
  t.eq(K.openSum({op:1, fra:'tt-a', tutT:{take:5, pick:9}}, ids), {tk:1, pk:1, mp:0, ns:0, n3:0, st:[], f1:0, ln:0, dn:0, fra:'tt-a'}, '«Ta over» og «Start her» fra brevets klokke, og lenka');
  t.eq(K.openSum({op:1, tutT:{take:5}, tut:{v:2, T:{take:5, pick:9, map:12}, m:{loadEv:1, naustOpened:1, n1:3, nout:4, fish:8, fish1:8, goal:9}}, landN:1}, ids),
    {tk:1, pk:1, mp:1, ns:1, n3:0, st:['n1', 'nout', 'fish'], f1:1, ln:1, dn:0}, 'første tur underveis: naustet i 3D, trinnene som er gjort (bare de kjente), første fisk og leveringene');
  const g = K.openSum({op:1, tut:{v:2, T:{take:5}, m:{loadEv:1, naustGaveUp:1}}}, ids);
  t.eq([g.n3, g.ns], [1, 0], 'naustet gitt opp uten 3D er n3, ikke ns');
  t.eq([K.openSum({op:1, tutT:{take:5, pick:9, map:12}, tut:{v:2, T:{}, m:{}}}, ids).pk, K.openSum({op:0, tutT:{take:5}}, ids)], [1, null], 'en tom kopi av brevets klokke skjuler ikke «Start her», og et spill startet på nytt fra Innstillinger (op:0) er ikke med');
  t.eq(K.openSum({op:1, tut:0, tutDone:900, tutNo3d:1}, ids).n3, 1, 'uten 3D står igjen når første tur er ferdig');
  const done = K.openSum({op:1, tut:0, tutT:{take:5, pick:9, map:12}, tutDone:900, landN: 250, fra:'Bad Link!'}, ids);
  t.eq([done.dn, done.st, done.tk, done.ln, done.fra], [1, [], 1, 99, 'badlink'], 'første tur ferdig: dn står for trinnene (S.tut er 0), leveringene har et tak, og lenka gjøres trygg');
}
