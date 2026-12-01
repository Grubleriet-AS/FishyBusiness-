// The depth each species stands at (AR1, steg 172, 30.11.2026; Jonas: «Kjør på med alle»). Before, no species fell under 30 % of its best
// at the wrong depth (one floor for all, 0.3), so ling and tusk stood at 10 m and the cod at 400 m, and the cod was half of the fish
// nearly everywhere in March. The floor is now the species' own, one for each side of its depth (SPECIES.dep[2] and [3]; the sources by
// the table in 02-species-gear.js). depthFit is the curve without the floor, which the grounds weigh with (03j-felt.js feltDepth).
export default function (t){
  const K = t.K, f = K.depthFactor;
  t.ok(typeof K.depthFit === 'function' && typeof K.depthFloor === 'function', 'depthFit og depthFloor finnes');
  if (typeof K.depthFit !== 'function') return;
  // every species is at its best at its own depth, and never over it
  for (const sp of ['torsk', 'hyse', 'sei', 'lyr', 'lange', 'brosme', 'uer', 'kveite']){ const d0 = K.SPECIES[sp].dep[0];
    t.near(f(sp, d0), 1, 1e-9, sp + ': 1 på sitt eget dyp (' + d0 + ' m)');
    t.ok([5, 20, 60, 150, 400, 900].every(d => f(sp, d) <= 1 && f(sp, d) > 0), sp + ': aldri over 1 og aldri 0'); }
  // the deep species are next to gone in the shallows, and hold on below their depth
  for (const sp of ['lange', 'brosme', 'uer']){
    t.ok(f(sp, 15) < 0.06 && f(sp, 40) < 0.12, sp + ': nesten borte på 15 og 40 m (' + f(sp, 15).toFixed(3) + ', ' + f(sp, 40).toFixed(3) + ')');
    t.ok(f(sp, 900) >= 0.3, sp + ': holder seg dypt (900 m: ' + f(sp, 900).toFixed(2) + ')'); }
  // the cod: the shallow side as it was (the coastal cod in the kelp), little left in the deep
  t.near(f('torsk', 10), 0.3 + 0.7 * Math.exp(-(Math.log(10 / 70) ** 2)), 1e-9, 'torsk: grunt som før (10 m)');
  t.ok(f('torsk', 400) < 0.16 && f('torsk', 400) >= 0.1, 'torsk: lite igjen på 400 m (' + f('torsk', 400).toFixed(3) + ')');
  // the pollack: 40-100 m, little outside
  t.ok(f('lyr', 40) > 0.7 && f('lyr', 100) > 0.55 && f('lyr', 300) < 0.07, 'lyr: god på 40–100 m, nesten borte på 300 m');
  // haddock, saithe and halibut as they were (no depth found in the sources)
  for (const sp of ['hyse', 'sei', 'kveite']){ const q = K.SPECIES[sp].dep; t.ok(q.length === 2 && [10, 80, 300].every(d => Math.abs(f(sp, d) - (0.3 + 0.7 * Math.exp(-((Math.log(d / q[0]) / q[1]) ** 2)))) < 1e-9), sp + ': som før'); }
  // the curve without the floor is what the floor is laid on, and the warmth's shift (k) moves the depth and the side
  t.near(K.depthFit('lange', 300), 1, 1e-9, 'depthFit er 1 på artens dyp'); t.near(f('torsk', 140, 2), 1, 1e-9, 'k flytter dypet');
  t.ok(K.depthFloor('torsk', 100) === 0.1 && K.depthFloor('torsk', 100, 2) === 0.3, 'og siden gulvet leses på');
  // no jump where the floor changes side (the curve is 1 there), with and without the warmth's shift
  for (const sp of ['torsk', 'lyr', 'lange', 'brosme', 'uer']) for (const k of [1, 1.4]){ const d0 = K.SPECIES[sp].dep[0] * k; t.ok(Math.abs(f(sp, d0 * 0.999, k) - f(sp, d0 * 1.001, k)) < 1e-4, sp + ': ingen hopp der gulvet skifter side (k ' + k + ')'); }
  // the calibration: k moved for the four whose measure (the mean of 60 x density at 20-300 m round simday's four places) fell over 10 %
  t.eq([K.SPECIES.lyr.k, K.SPECIES.lange.k, K.SPECIES.brosme.k, K.SPECIES.uer.k, K.SPECIES.torsk.k].join(' '), '0.184 0.575 0.4 0.443 0.376', 'k: lyr, lange, brosme og uer justert, torsken som før');
}
