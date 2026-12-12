// Tilbakemelding #469 (27.11.2026): «nytt sett» (fly hooks and pilk) with a crew aboard, lying still at sea: a minute after the order the
// countdown jumped back up. 10b-gearcare.js jigJob reckoned the hours for all the hands aboard (0.3 h shared, at least 0.2 h), and
// 13-work.js jobW sized the work for all of them, but one fits a set (jobPlaces): 12 minutes at the order, then 21 to 46.
// The same in port with a crew; alone (#447) it was 12 minutes against the one aboard's own pace.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat;
  K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  S.lang = 'no'; S.tut = 0; S.me = S.cur; b.type = 'sjark'; K.applyVessel();
  const pt = K.portById('finnsnes'); b.pos = {x:pt.p.x + 2, y:pt.p.y + 1};
  const bad = [];
  for (let i = 0; i < 60; i++){ const n = i % 3 + 1, sea = i % 2 === 1;
    S.crew = [...Array(n).keys()].map(() => Object.assign(K.genCrew(), {bi:false, off:false, sleepW:false, fatigue:20, morale:62, traits:[]}));
    S.t = Math.floor(S.t / 1440) * 1440 + 1440 + 12 * 60; b.status = sea ? 'idle' : 'port'; b.port = sea ? null : 'finnsnes'; b.berth = sea ? null : 'main';
    b.gop = null; b.tow = null; b.land = null; S.jobs = []; S.energy = 80; S.mySt = 'pause'; S.rest = null; S.sleep = null;
    const pg = K.careG(); pg.jig.mark.n = 2; pg.jig.mark.c = 0.2;
    if (sea && !K.seaWork()){ bad.push([n, 'seaWork']); continue; }
    const e = K.jigJob('mark'), j = S.jobs[0]; if (e || !j){ bad.push([n, sea, 'queue', e]); continue; }
    const q = j.until - S.t; let prev = q, up = 0, done = null;
    for (let m = 1; m <= 300; m++){ S.t++; const A = K.workAssign(); if (K.jobMinute(j, A)){ done = m; break; } const l = j.until - S.t; up = Math.max(up, l - (prev - 1)); prev = l; }
    // the countdown never goes back up by more than a minute or two (the one on the job is not quite the crew's average), and the set is
    // fitted within a few minutes of the time shown at the order
    if (!(done != null && up <= 3 && done <= q + 3)) bad.push({hands:n + 1, sea, shown:q, done, up}); }
  t.eq(bad, [], 'nytt sett med mannskap, i havn og på sjøen: nedtellingen hopper ikke tilbake, og settet er på plass til tida som ble vist');
}
