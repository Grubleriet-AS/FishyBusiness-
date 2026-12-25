// tilbakemelding #1835: the crew that had been inside under way never came out on deck again on a boat whose door is on another part of
// the deck than the work (the wide sjark: her door is up by the house, no way over the deck down to the working deck). Coming out, one
// stands in the door, and the way on goes through the house from that very cell (deckcrew.js hopVia); the errand's time was only counted
// from a walk to its cell, so with no walk it never ended, and he stayed inside until the clock jumped. And the hands who jig choose
// their place again every second, which dropped the errand before he was through.
// Seen red 25.12.2026 against the code before the fix: breisjark, nobody on deck 60 s after she began to fish, alone and with hands.
export const scripts = ['js/figpose.js', 'js/vessel3d.js', 'js/deckcrew.js'];
export const data = true;
export default function (t){
  const K = t.K, {VESSELS, CREW3D, applyVessel, genCrew, GROUNDS, LEMMER, newPGear} = K; K.set('hsWork', () => 0.3); K.set('hsAt', () => 0.3);
  const run = s => { for (let i = 0; i < s * 10; i++) CREW3D.tick(0.1); };
  LEMMER.on = true; for (const nc of [0, 2]){ const bad = [], seen = [];
    for (const type of Object.keys(VESSELS)){
      K.set('S', K.newState()); const S = K.get('S'), b = S.boat; S.tut = 0; S.me = S.cur; b.type = type; applyVessel(); S.pgear = newPGear(); S.jobs = []; S.sets = []; S.hold = []; S.equip = {jukse:1};
      S.crew = Array.from({length:nc}, () => Object.assign(genCrew(), {bi:false, off:false, fatigue:5, morale:70}));
      b.port = null; b.pos = {...GROUNDS[2].p}; b.rig = 'juksa'; b.gop = null; b.status = 'sailing'; CREW3D.reset(); if (!CREW3D.on()) continue;
      run(5); const inne = CREW3D.agents().every(a => a.mode === 'in' || a.mode === 'helm');
      b.status = 'fishing'; b.fishUntil = S.t + 9999; S.t += 1; run(60);
      // (those whose work is on deck and who are not there; who the game has inside is no fault)
      const due = CREW3D.agents().filter(a => a.goal && !a.goal.inside), stuck = due.filter(a => a.mode === 'in' || a.mode === 'helm');
      if (inne && due.length) seen.push(type); if (stuck.length) bad.push(type + ' ' + stuck.length + ' av ' + due.length); }
    t.ok(seen.includes('breisjark') && !bad.length, nc + ' mannskap: de som var inne under seilas, er ute på dekk når hun fisker (' + (bad.length ? 'igjen inne: ' + bad.join(', ') : seen.length + ' båttyper') + ')', {seen}); }
}
