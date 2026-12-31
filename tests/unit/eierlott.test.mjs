// The owner's share follows the trip, not where the owner stands when the unloading ends (discord:2): aboard when the boat cast off and
// ashore or aboard another boat before the sale, the crew got the owner's part too, and a lone apprentice all of the crew's part.
export default function (t){
  const K = t.K, had = 'kr' in globalThis, kr0 = globalThis.kr; if (!had) globalThis.kr = v => Math.round(v) + ' kr';
  try { for (const [lat, lon] of [[60.39, 5.32], [67.28, 14.4], [70.63, 29.72]]){ const c = K.P(lat, lon); play(K, t, K.PORTS.filter(p => p.mottak).sort((a, z) => K.kmTrue(a.p, c) - K.kmTrue(z.p, c))[0].id); }; every(K, t); } finally { if (had) globalThis.kr = kr0; else delete globalThis.kr; }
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

// lottParty is every boat's and every gear's: the same rule on each type in VESSELS (the ocean vessels with their teams, lagOf, too) and
// each gear a trip can be settled by. The numbers stand in the texts, so a run with and one without the fix can be laid side by side.
function every(K, t){
  const V = K.VESSELS, gears = ['juksa', 'line', 'garn', 'teine', 'snurrevad', 'tral'], pid = K.PORTS.find(p => p.mottak).id; let lag = 0, coast = 0; const fish = new Set();
  for (const type of Object.keys(V)){
    K.set('S', K.newState()); K.ensureFleet(); const S = K.get('S'), b = S.boat, home = S.cur;
    b.type = type; K.applyVessel(); b.status = 'port'; b.port = pid; b.pos = {...K.portById(pid).p};
    const other = K.newVesselObj('sjark', pid); S.fleet.push(other);
    // (the experience set, not drawn: who skippers with the owner ashore is the same in every run)
    const team = !!K.lagOf(), hand = (name, o) => { const c = Object.assign(K.genCrew(), {name, off:false, bi:false, yrs:0}, o); c.attr = {...c.attr, erf:o.share * 4, sjo:3}; delete c.laer; return c; };
    const crew = team ? [] : [hand('Per Berg', {share:0.4, lv:'lærling'}), hand('Ole Hansen', {share:1, lv:'erfaren'})].slice(0, V[type].crewMax);
    if (team) lag++; else if (crew.length) coast++; else continue;   // (a boat that takes no crew shares with nobody)
    S.crew = crew;
    const split = (gear, me, trip, full = true) => { S.me = me ? home : other.id; S.tripOwner = trip; S.hold = []; b.trip = null; for (const c of crew) delete c.trip;
      if (full) K.addCatch('torsk', 240, null, false, {how:'line', ti:false}); b.tripGear = {[gear]:S.t};
      const L = K.lottSplit(1e6); fish.add(L.f); return [L.f, L.own, Math.round(L.n * 10) / 10, Math.round(L.M * 1e4) / 100, L.per.map(p => [Math.round(p.lots * 100) / 100, p.kr, p.sk])]; };
    const row = (...a) => gears.map(g => split(g, ...a)), at = type + (team ? ' (' + K.lagN() + ' i skiftet)' : '') + ': ', all = JSON.stringify;
    const aboard = row(true, true), left = row(false, true), ashore = row(false, false);
    t.eq(left, aboard, at + 'eieren gikk av før salget, samme deling som om bord for alt redskap');
    t.ok(aboard.every(r => r[1] === 1 && r[4].length && r[4].every(p => !p[2])), at + 'med eieren om bord: én lott til eieren, ingen skippertillegg ' + all(aboard));
    t.eq(row(true, false), aboard, at + 'eieren om bord ved salget: likt enten eieren var med ut eller ikke');
    t.ok(ashore.every((r, i) => r[1] === 0 && r[2] === aboard[i][2] - 1 && r[4].filter(p => p[2]).length === 1), at + 'eieren ikke med: ingen lott til eieren, skippertillegg til én ' + all(ashore));
    t.eq(row(false, true, false), row(false, false, false), at + 'tomt lasterom: turens eier betyr ingenting');
  }
  t.ok(lag > 0 && coast > 0, 'både havbåter med skift (' + lag + ') og kystbåter (' + coast + ') er prøvd');
  t.eq([...fish].sort(), ['garn', 'hav', 'juksa', 'line', 'snokrabbe', 'teine'], 'alle tabellene i oppgjørsavtalen er prøvd');
}
