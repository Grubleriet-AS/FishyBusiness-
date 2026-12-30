// The owner's share follows the trip, not where the owner stands when the unloading ends (discord:2): aboard when the boat cast off and
// ashore or aboard another boat before the sale, the crew got the owner's part too, and a lone apprentice all of the crew's part.
export default function (t){
  const K = t.K, had = 'kr' in globalThis, kr0 = globalThis.kr; if (!had) globalThis.kr = v => Math.round(v) + ' kr';
  try { for (const [lat, lon] of [[60.39, 5.32], [67.28, 14.4], [70.63, 29.72]]){ const c = K.P(lat, lon); play(K, t, K.PORTS.filter(p => p.mottak).sort((a, z) => K.kmTrue(a.p, c) - K.kmTrue(z.p, c))[0].id); }; } finally { if (had) globalThis.kr = kr0; else delete globalThis.kr; }
}
function play(K, t, pid){
  K.set('S', K.newState()); K.set('loreNewBoat', () => null); K.ensureFleet();
  const S = K.get('S'), b = S.boat, q = K.portById(pid), at = s => pid + ': ' + s;
  b.type = 'sjark'; K.applyVessel(); b.status = 'port'; b.port = pid; b.pos = {...q.p}; S.me = S.cur;
  const v = K.newVesselObj('sjark', pid); v.boat.status = 'port'; S.fleet.push(v);
  const appr = Object.assign(K.genCrew(), {name:'Per Berg', off:false, bi:false, share:0.4, yrs:0, lv:'lærling'}); delete appr.laer; S.crew = [appr];
  const load = () => { S.hold = []; b.trip = null; K.addCatch('torsk', 240, null, false, {how:'line', ti:false}); };
  const nums = L => [L.own, L.n, L.tot, L.crew, L.per.map(p => [p.kr, p.sk])];

  S.tripOwner = true; load(); const aboard = K.lottSplit(10000);
  t.ok(aboard.own === 1 && aboard.crew > 0 && !aboard.per[0].sk, at('eieren om bord har én lott'), nums(aboard));
  S.me = v.id; const off = K.lottSplit(10000);
  t.eq(nums(off), nums(aboard), at('eieren byttet båt før lossingen var ferdig: samme deling som om bord'));
  t.eq(K.lottParty().own, 0, at('uten fangsten i regnestykket teller bare den som er om bord'));

  // a hand let go after the owner has left is paid as with the owner there
  const due = K.lottSplit(K.holdNet() - K.tripCost().sum).crew; S.me = S.cur; const same = K.lottSplit(K.holdNet() - K.tripCost().sum).crew; S.me = v.id;
  t.eq([K.crewSettle(appr), due], [same, same], at('oppgjøret i land er det samme'));

  // the crew's own trip: no share for the owner ashore, and the skipper's extra as before
  S.tripOwner = false; load(); const alone = K.lottSplit(10000);
  t.ok(alone.own === 0 && alone.per[0].sk && alone.crew > aboard.crew, at('var eieren ikke med da båten dro, får eieren ingen lott'), nums(alone));
  S.tripOwner = true; S.hold = []; b.trip = null; t.eq(K.lottSplit(10000).own, 0, at('tomt lasterom: ingen lott til en eier i land'));
}
