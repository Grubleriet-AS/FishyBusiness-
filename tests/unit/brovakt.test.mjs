// The bridge watch alarm (core/15-energy.js, BNWAS): drowsy after an ACK, the skipper may doze off again, but only while actually tired
// (under ENERGY.half). Discord 08.12.2026: «Bro-vakts alarmen har begynt å bugge. Den piper hver gang jeg åpner spillet, selv om jeg har
// 50%+ energi»: drowsy stayed set after waking early (wakeEarly) with 50 %+, and a drowsy skipper dozed off at any energy, so the
// minutes played while the game was closed put him to sleep and armed the alarm again, every time.
export default function (t){
  const K = t.K; K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, EN = K.get('ENERGY'), v = K.curVessel();
  S.tut = null; S.equip = Object.assign(S.equip || {}, {brovakt:true}); b.status = 'sailing'; K.storeVessel(v);
  // drowsy at 70 %: no doze in ten hours at sea
  S.drowsy = true; S.energy = 70; S.sleep = null;
  let dozed = 0; for (let i = 0; i < 600 && S.energy >= EN.half; i++){ S.t++; K.energyMinute(); if (S.sleep){ dozed++; break; } }
  t.eq(dozed, 0, 'døsig med ' + Math.round(S.energy) + ' % og mer: sovner ikke, og brovaktsalarmen går ikke');
  // drowsy and tired: the doze is still there
  S.drowsy = true; S.energy = 30; S.sleep = null; dozed = 0;
  for (let i = 0; i < 600; i++){ S.t++; K.energyMinute(); if (S.sleep){ dozed++; break; } }
  t.ok(dozed === 1 && S.sleep.alarmAt != null, 'døsig og sliten (under ' + EN.half + ' %): kan duppe av, og alarmen er satt');
  // woken early (coming back to the game after a sleep): no longer drowsy, as after the whole sleep (wakeUp)
  S.sleep = {t0:S.t - 400, until:S.t + 80, v:S.me}; S.drowsy = true;
  t.ok(K.wakeEarly(true) && S.drowsy === false, 'vekket før tida: ikke døsig lenger');
}
