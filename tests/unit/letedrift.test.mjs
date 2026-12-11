// Feedback #190 (11.12.2026): the search (leteoppdrag, turLeteMinute in core/09g-turer.js) counted only one of five places fished for
// over an hour each. A place was where the counting began, and a minute more than TUR_LETE.apart (0.8 km) from there started the place
// over from nothing. A boat jigging with nobody at the helm drifts on with the wind (lieDrift, 16b-dyn.js; 2-6 % of the wind, about a
// kilometre an hour in a fresh breeze), so she left the 0.8 km before the hour was up and never had a place counted. The drift is part of
// fishing a place: the place follows her as she drifts, and a new one begins only when she comes back to fish somewhere else.
export default function (t){
  const K = t.K; K.set('S', K.newState()); const S = K.get('S'), b = S.boat, TL = K.get('TUR_LETE');
  const keep = {}; for (const n of ['dynDrift', 'windAt', 'isLand', 'groundCheck', 'coastDist', 'curBoat', 'crewAboard', 'lieHelmCan']) keep[n] = K.get(n);
  try {
    // the wind blows her east (grid), 0.3 m/s (18 m a minute, 1.1 km an hour); open water; alone at the rail, nobody at the helm
    K.set('dynDrift', () => ({e:0.3, n:0, v:0.3, a:Math.PI / 2})); K.set('windAt', () => 8); K.set('isLand', () => false); K.set('groundCheck', () => null);
    K.set('coastDist', () => 5); K.set('curBoat', () => ({tx:0, ty:0})); K.set('crewAboard', () => []); K.set('lieHelmCan', () => false);
    S.lang = 'no'; S.tut = 0; S.plan = null; S.crew = []; S.sets = []; b.port = null; b.gop = null; b.anch = null; b.fuel = 400;
    const c = {x:500, y:500}, mis = () => ({k:'lete', p:{...c}, r:TL.R, sp:'torsk', qs:[], seen:[], spot:null, min:0, stage:'fish'});
    const at = (dx, dy) => { b.status = 'fishing'; b.pos = {x:c.x + dx, y:c.y + dy}; b.heading = 0; b.drv = null; b.driftHome = null; b.lieHelm = null; b.lieHd = null; };
    const fish = (m, n) => { for (let i = 0; i < n; i++){ S.t++; K.lieDrift(S.t / 60); K.turLeteMinute(m, b); } };

    // 1. drifting while she fishes: an hour at the first place counts it, although she drifted more than 0.8 km in that hour
    let m = mis(); at(0, 0); const p0 = {...b.pos}; fish(m, TL.need + 2);
    const drift = K.dist(p0, b.pos);
    t.ok(drift > TL.apart, 'hun driver mer enn ' + TL.apart + ' km på timen (' + drift.toFixed(2) + ' km)');
    t.eq(m.seen.length, 1, 'en time fisket på plassen mens hun driver: plassen teller (' + m.seen.length + ' av ' + TL.spots + ')');

    // 2. she sails off and fishes somewhere else in the area, two km away: a new place, counted after its hour, drift and all
    at(-3, 2); fish(m, TL.need + 2);
    t.eq(m.seen.length, 2, 'ny plass to km unna, en time med drift: plass 2 teller');
    at(-3, -2.5); fish(m, TL.need + 2);
    t.eq(m.seen.length, 3, 'tredje plass: teller');
    t.eq(m.stage, 'answer', 'tre plasser fisket: spørsmålene står klare');

    // 3. back where a place was fished: no new place there
    m = mis(); at(0, 0); fish(m, TL.need); const seen0 = m.seen[0];
    t.eq(m.seen.length, 1, 'første plass fisket');
    b.status = 'fishing'; b.pos = {x:seen0.x + 0.2, y:seen0.y}; b.drv = null; b.driftHome = null; K.set('dynDrift', () => ({e:0, n:0, v:0, a:0}));
    fish(m, TL.need + 5);
    t.eq(m.seen.length, 1, 'tilbake 200 m fra en plass som er fisket: ingen ny plass der');

    // 4. lying still: an hour is an hour, no more and no less
    m = mis(); at(1, 1); fish(m, TL.need - 1);
    t.eq(m.seen.length, 0, 'ligger stille: 59 minutter er ikke en plass'); fish(m, 1);
    t.eq(m.seen.length, 1, 'ligger stille: det 60. minuttet gjør plassen');

    // 5. outside the area nothing counts
    m = mis(); at(TL.R * K.get('NM') + 1, 0); fish(m, TL.need + 5);
    t.ok(m.seen.length === 0 && !m.spot, 'utenfor området teller ingenting');
  } finally { for (const n in keep) K.set(n, keep[n]); }
}
