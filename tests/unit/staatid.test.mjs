// How long the gear should stand (FG1, 29.11.2026; Jonas: «hvor lenge redskap må stå i sjøen … slik at spillere kan hente denne
// kunnskapen fra et sted»). The Fiskeguide reads the standing time from the same numbers the sea uses (SOAK in 10-gear.js: how the take
// fades, what the amphipods and the hagfish eat after the first day, when the crab dies in the pots, and how fresh the fish comes up), so
// it can never say anything else than the gear does. soakCurve is the gear's take hour by hour with a full sea and room in the gear.
export default function (t){
  const K = t.K, {SOAK, GM} = K;
  t.ok(SOAK && typeof K.soakCurve === 'function' && typeof K.soakBest === 'function' && typeof K.soakFresh === 'function', 'SOAK, soakCurve, soakBest og soakFresh finnes');
  if (!SOAK || typeof K.soakCurve !== 'function' || typeof K.soakBest !== 'function' || typeof K.soakFresh !== 'function') return;
  const {soakCurve, soakBest, soakFresh} = K, at = (k, h) => soakCurve(k, h).kg;
  // the numbers the sea had before they were given names: nothing in the catch is changed by naming them
  t.eq([SOAK.line.tau, SOAK.line.eat, SOAK.garn.tau, SOAK.garn.eat, SOAK.eatH.join('-'), SOAK.pot.rise, SOAK.pot.tau, JSON.stringify(SOAK.pot.die)].join(' '), '10 0.07 30 0.03 20-28 6 40 [[48,0.02],[72,0.05]]', 'kurvene er de samme som før (line 10 t og 7 %, garn 30 t og 3 %, spist fra 20–28 t, teiner 6 og 40 t, krabben dør 2 % etter 48 t og 5 % etter 72 t)');
  // the line: best after about a day, half gone at a day and a half
  { const b = soakBest('line'); t.ok(b.h >= 20 && b.h <= 24, 'line: mest fisk på lina etter ' + b.h + ' timer');
    t.near(at('line', 36) / at('line', 24), 0.48, 0.04, 'line: etter 36 timer er under halvparten igjen av det som sto der etter 24');
    t.ok(at('line', 12) / b.kg > 0.7 && at('line', 6) / b.kg < 0.6, 'line: tolv timer gir over 70 % av det beste, seks timer under 60 %'); }
  // the nets: best a little over a day, a fifth less after two
  { const b = soakBest('garn'); t.ok(b.h >= 24 && b.h <= 28, 'garn: mest fisk i garna etter ' + b.h + ' timer');
    t.near(at('garn', 48) / at('garn', 24), 0.8, 0.05, 'garn: 48 timer gir en femtedel mindre enn 24'); }
  // the pots: best at two days, then the crab dies
  { const b = soakBest('teine'); t.ok(b.h >= 46 && b.h <= 50, 'teiner: mest levende krabbe etter ' + b.h + ' timer');
    t.ok(at('teine', 96) < 0.4 * b.kg && soakCurve('teine', 96).dead > 0.3, 'teiner: etter fire døgn er under 40 % av det beste igjen, resten er dødt'); }
  // the freshness as it comes up: the line's fish E at twelve hours and worthless at a day and a half; the nets' never E, and worse in warm water
  { const g = v => v >= 85 ? 'E' : v >= 65 ? 'A' : v >= 40 ? 'B' : v >= 15 ? 'X' : 'V';
    t.eq([12, 24, 36].map(h => g(soakFresh('line', h, 4))).join(''), 'EAV', 'line: E etter 12 timer, A etter 24, verdiløs (V) etter 36');
    t.eq(g(soakFresh('garn', 12, 3)) + g(soakFresh('garn', 24, 3)), 'AA', 'garn i kaldt vann: A etter 12 og 24 timer, aldri E');
    t.ok(soakFresh('garn', 24, 11) < soakFresh('garn', 24, 3) - 20, 'garn i 11 grader er langt dårligere etter et døgn enn i 3 grader (' + Math.round(soakFresh('garn', 24, 11)) + ' mot ' + Math.round(soakFresh('garn', 24, 3)) + ')');
    t.eq(soakFresh('teine', 30, 5), 90, 'fisk i teiner kommer opp på 90'); t.ok(GM.V === 0, 'og V betales ikke'); }
}
