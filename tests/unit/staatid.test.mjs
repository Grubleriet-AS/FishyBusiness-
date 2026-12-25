// How long the gear should stand (FG1, 29.11.2026; Jonas: «hvor lenge redskap må stå i sjøen … slik at spillere kan hente denne
// kunnskapen fra et sted»). The Fiskeguide reads the standing time from the same numbers the sea uses (SOAK in 10-gear.js: how the take
// fades, what the amphipods and the hagfish eat after the first day, when the crab dies in the pots, and how fresh the fish comes up), so
// it can never say anything else than the gear does. soakCurve is the gear's take hour by hour with a full sea and room in the gear.
export default function (t){
  const K = t.K, {SOAK, GM} = K;
  t.ok(SOAK && typeof K.soakCurve === 'function' && typeof K.soakBest === 'function' && typeof K.soakFresh === 'function', 'SOAK, soakCurve, soakBest og soakFresh finnes');
  if (!SOAK || typeof K.soakCurve !== 'function' || typeof K.soakBest !== 'function' || typeof K.soakFresh !== 'function') return;
  const {soakCurve, soakBest, soakFresh} = K, at = (k, h) => soakCurve(k, h).kg;
  // ST1 (steg 175, 30.11.2026; Jonas: «Line og garn»): the line fishes out in a few hours and the nets in a night (the haddock trial off
  // Vesterålen 2025: bait on 2-15 % of the hooks after 2.5-4.5 hours; «kortere ståtid enn ett døgn» for nets, Fiskeridirektoratet 2025),
  // where both took about a day (tau 10 and 30). What the gear holds at its most is what it held after 24 hours before, so the
  // calibrations against the landing notes stand; the pots and what is eaten after the first day are as they were
  t.eq([SOAK.line.tau, SOAK.line.eat, SOAK.garn.tau, SOAK.garn.eat, SOAK.eatH.join('-'), SOAK.pot.rise, SOAK.pot.tau, JSON.stringify(SOAK.pot.die)].join(' '), '3 0.07 14 0.03 20-28 6 40 [[48,0.02],[72,0.05]]', 'kurvene: line 3 t, garn 14 t; spist 7 og 3 % i timen fra 20–28 t og teinene som før');
  { const old = (tau, eat, h) => { let kg = 0; for (let a = 1; a <= h; a++){ kg += Math.exp(-a / tau); kg *= 1 - eat * K.sstep(20, 28, a); } return kg; };
    t.near(soakBest('line').kg / old(10, 0.07, 24), 1, 0.02, 'line: det lina holder på det meste, er det den holdt etter 24 timer før (' + soakBest('line').kg.toFixed(2) + ' mot ' + old(10, 0.07, 24).toFixed(2) + ')');
    t.near(soakBest('garn').kg / old(30, 0.03, 24), 1, 0.02, 'garn: det garna holder på det meste, er det de holdt etter 24 timer før (' + soakBest('garn').kg.toFixed(2) + ' mot ' + old(30, 0.03, 24).toFixed(2) + ')');
    t.near(at('line', 6) * 0.615 / old(10, 0.07, 6), 1, 0.02, 'autolina: havplanens seks timer gir det samme som før med AUTOQ × 0,615'); t.near(K.AUTOQ / (9.6 * 0.032 / K.GEAR.line.q), 0.615, 1e-9, 'AUTOQ har faktoren'); t.near(K.AUTOQ * K.GEAR.line.q, 9.6 * 0.032 * 0.615, 1e-12, 'og lenka tar det den er kalibrert til, uansett kystlinas q (#870)'); }
  // the line: nearly all of it within six to eight hours, and half gone at a day and a half
  { const b = soakBest('line');
    t.ok(at('line', 6) / b.kg >= 0.82 && at('line', 8) / b.kg >= 0.9 && at('line', 3) / b.kg < 0.7, 'line: seks timer gir over 80 % av det meste og åtte over 90 %, tre timer under 70 % (' + [3, 6, 8].map(h => Math.round(100 * at('line', h) / b.kg)).join(', ') + ' %)');
    t.ok(at('line', 36) / at('line', 24) < 0.5, 'line: etter 36 timer er under halvparten igjen av det som sto der etter 24'); }
  // the nets: most of it in a night, a good deal less after two days
  { const b = soakBest('garn');
    t.ok(at('garn', 12) / b.kg >= 0.7 && at('garn', 16) / b.kg >= 0.83 && at('garn', 6) / b.kg < 0.5, 'garn: tolv timer gir over 70 % av det meste og seksten over 83 %, seks timer under halvparten (' + [6, 12, 16].map(h => Math.round(100 * at('garn', h) / b.kg)).join(', ') + ' %)');
    t.ok(at('garn', 48) / at('garn', 24) < 0.7, 'garn: 48 timer gir klart mindre enn 24 (' + (at('garn', 48) / at('garn', 24)).toFixed(2) + ')'); }
  // the pots: best at two days, then the crab dies
  { const b = soakBest('teine'); t.ok(b.h >= 46 && b.h <= 50, 'teiner: mest levende krabbe etter ' + b.h + ' timer');
    t.ok(at('teine', 96) < 0.4 * b.kg && soakCurve('teine', 96).dead > 0.3, 'teiner: etter fire døgn er under 40 % av det beste igjen, resten er dødt'); }
  // the freshness as it comes up: the line's fish E at twelve hours and worthless at a day and a half; the nets' never E, and worse in warm water
  { const g = v => v >= 85 ? 'E' : v >= 65 ? 'A' : v >= 40 ? 'B' : v >= 15 ? 'X' : 'V';
    t.eq([6, 10, 24, 36].map(h => g(soakFresh('line', h, 4))).join(''), 'EEBV', 'line: E etter 6 og 10 timer, B etter 24, verdiløs (V) etter 36');
    t.eq(g(soakFresh('garn', 12, 3)), 'A', 'garn i kaldt vann: A etter en natt, aldri E'); t.ok(soakFresh('garn', 6, 3) < 85, 'heller ikke etter seks timer');
    t.ok(g(soakFresh('garn', 12, 7)) === 'A' && 'BX'.includes(g(soakFresh('garn', 24, 7))), 'garn i 7 grader: A etter en natt, dårligere etter et døgn (' + Math.round(soakFresh('garn', 12, 7)) + ' og ' + Math.round(soakFresh('garn', 24, 7)) + ')');
    t.ok(soakFresh('garn', 24, 11) < soakFresh('garn', 24, 3) - 20, 'garn i 11 grader er langt dårligere etter et døgn enn i 3 grader (' + Math.round(soakFresh('garn', 24, 11)) + ' mot ' + Math.round(soakFresh('garn', 24, 3)) + ')');
    t.eq(soakFresh('teine', 30, 5), 90, 'fisk i teiner kommer opp på 90'); t.ok(GM.V === 0, 'og V betales ikke'); }
  // the deep net's water (Discord 12.12.2026): below 300 m the cold bottom water, not the surface's; a shallow net and the line as before
  { const ok = typeof K.soakWater === 'function'; t.ok(ok, 'soakWater finnes'); if (ok){
    const H = (Date.UTC(2027, 7, 10, 12) - K.EPOCH) / 36e5, a = {x:500, y:300}, b2 = {x:500.4, y:300}, sea = K.seaTemp(H, {x:500.2, y:300});
    const deep = K.soakWater({kind:'garn', depth:600, a, b:b2}, H), shal = K.soakWater({kind:'garn', depth:80, a, b:b2}, H), line = K.soakWater({kind:'line', depth:600, a, b:b2}, H);
    t.ok(deep <= SOAK.fresh.cold && Math.abs(shal - sea) < 1e-9 && line === 0, 'garn på 600 m i august: ' + deep.toFixed(1) + ' °C (overflaten ' + sea.toFixed(1) + ' °C); garn på 80 m følger overflaten, lina regner ikke med vannet');
    const f = tC => K.soakFreshOf('garn', 12, 20, tC);
    t.ok(f(deep) >= 65 && f(sea) < 65, 'en blåkveitelenke som sto 20 timer i august er A i dypet (' + f(deep).toFixed(1) + '), ikke B som med overflatens temperatur (' + f(sea).toFixed(1) + ')'); } }
}
