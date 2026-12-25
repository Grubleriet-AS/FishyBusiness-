// Tilbakemelding #1471 (18.12.2026): «Bytt til nytt sett» on the jig could be tapped again and again while the first change was in the
// queue. Each tap queued one more job and took one more spare set off the shelf, though one new set is all the jig can wear: the
// extra sets were thrown away. jigJob (core/10b-gearcare.js) now says a set is already on its way, and takes nothing more.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  S.lang = 'no'; S.tut = 0; b.status = 'port'; b.gear = true; S.jobs = []; S.pgear = K.newPGear();
  const pg = K.careInit(S.pgear), J = pg.jig.mark; J.c = 0.4; J.n = 3;
  S.crew = []; S.me = S.cur; K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);   // alone aboard: the skipper's own hands (the health model stubbed, as in krokbytte)
  const first = K.jigJob('mark');
  t.ok(first === null, 'første trykk: et nytt sett går i køen', first);
  t.eq([S.jobs.filter(j => j.kind === 'jg').length, J.n], [1, 2], 'én jobb i køen, ett reservesett er tatt');
  const again = [K.jigJob('mark'), K.jigJob('mark')];
  t.ok(again.every(w => Array.isArray(w) && w[0]), 'trykk nummer to og tre: avvist med en grunn', again);
  t.eq([S.jobs.filter(j => j.kind === 'jg').length, J.n], [1, 2], 'fortsatt én jobb og to reservesett igjen');
  // the job called off gives the set back, and the button works again
  const j = S.jobs.find(x => x.kind === 'jg'); S.jobs.splice(S.jobs.indexOf(j), 1); K.gearJobCancel(j);
  t.eq(J.n, 3, 'avbestilt: settet er tilbake på lager');
  t.ok(K.jigJob('mark') === null && J.n === 2, 'og et nytt trykk virker igjen');
}
