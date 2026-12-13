// #611 (tilbakemelding #943): «Kveite, bankline, 10 timers liggetid: 0 kg». A haul lands whole fish from what it has taken off the
// string (landFish, g.fa), and what was left below the next fish's weight when the last slice was aboard was dropped by finishHaul.
// A tub of bankline holds 4-12 kg of halibut, and the fish are about 12 kg (7.2 kg the least kept), so most single tubs came up
// with nothing though the line had fish on it. Now the last fish comes up by chance, the leftover over its weight, so a haul lands on
// average what the gear held.
// Seen red 13.12.2026 against the working branch before the fix: 0 kg of halibut landed in every one of the 600 hauls.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, P = K.P;
  S.lang = 'no'; S.tut = 0; b.type = 'sjark'; K.applyVessel(); b.port = null;
  S.t = Math.round((Date.UTC(2028, 8, 15, 6) - K.EPOCH) / 6e4);   // September: the halibut's season, no closed time
  const H = S.t / 60, q = P(69.4, 17.2), r = P(69.41, 17.2), N = 600, LEFT = 4, FISH = 12;
  const keep = {depthF:K.get('depthF'), hsAt:K.get('hsAt'), hsWork:K.get('hsWork'), relLive:K.get('relLive')}; K.set('relLive', () => false); K.set('depthF', () => 200); K.set('hsAt', () => 0.5); K.set('hsWork', () => 0.5);
  // (relLive, the quota's release of live fish, #341, is not what is tried here: the test's state has no fleet for it to ask)
  const UI = {gearLogEntry:s => ({id:s.id}), coordStr:() => '', fmt:(x, d) => (+x || 0).toFixed(d)}, ui = Object.keys(UI).filter(k => !(k in globalThis)); for (const k of ui) globalThis[k] = UI[k];
  let kg = 0, hauls = 0;
  try {
    for (let i = 0; i < N; i++){
      S.hold = []; S.marks = []; S.pgear = K.newPGear();
      const s = {id:'s' + i, vid:S.cur, kind:'line', lk:'bank', n:1, a:{...q}, b:{...r}, tSet:S.t - 600, depth:200, acc:{}, dead:0, lost:null, bait:'sei'};
      S.sets = [s];
      const g = {op:'haul', kind:'line', sid:s.id, n:1, done:1, prog:0, a:{...q}, b:{...r}, reset:false, fishAfter:0, kg:0, rel:0, dead:0, soak:10,
        fa:{kveite:LEFT}, fn:{kveite:FISH}, fq:{kveite:90}};
      b.gop = g; b.status = 'fishing';
      K.finishHaul(g, H); kg += g.kg; hauls++;
    }
  } finally { for (const k in keep) K.set(k, keep[k]); for (const k of ui) delete globalThis[k]; S.sets = []; S.hold = []; b.gop = null; }
  const mean = kg / hauls;
  // the binomial spread of 600 hauls: 12 kg × sqrt(p(1-p)/600) with p = 1/3 is 0.23 kg; four of those either side
  t.near(mean, LEFT, 0.95, `restene på ${LEFT} kg kveite under en fisk på ${FISH} kg gir i snitt ${LEFT} kg om bord (fikk ${mean.toFixed(2)} kg over ${hauls} trekk)`);
  t.ok(S.hold.length === 0 || S.hold.every(h => h.sp === 'kveite'), 'bare kveite kommer om bord av restene');
}
