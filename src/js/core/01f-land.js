// ===== THE COAST'S LAW (VK3, steg 343, 31.12.2026, docs/planer/verden.md) =====
// What is allowed where and when, the minimum sizes, the closed seasons and what the coast guard looks for are a country's law, so they
// belong to the coast that is in (COAST_IN, 01-world.js) and not to the game. A coast has a country (KYST_LAND), a country a rulebook
// (REGELVERK, made with regelverk() last in the files that write it out: Norway's in 02-species-gear.js, 03e-rules.js and
// 09j-kystvakt.js), and the game asks the one in force through the functions it has always asked: rulesAt, ruByc, fjordLimits, ruMinSize,
// ruShort (03e-rules.js), min47Cm, minKgAt, letGo, hummerOpen, lepOpen, lepWhen (02-species-gear.js), kveiteClosed, uerOpen
// (03-simulation.js), snvRopeMax (10g-snurrevad.js) and kvCheck (09j-kystvakt.js).
// A coast without a country, a country without a rulebook and a rulebook that lacks an answer each stop the start: a player on a new
// coast is never judged by Norway's rules without anyone having said so. tests/unit/land.test.mjs holds it with a coast made for the test.
//   at(q) the rules at a place for a boat, gear and species · byc(q) the bycatch rule a haul comes under · fjord(p, H) the limits on gear
//   minMaal(sp, p), minCm(sp, p), minKg(sp, p) the minimum size · minArter the species it is set for · slipp(sp, w, p, H) must it go back
//   sesong(sp, p, H) may the species be fished for now (p null: anywhere on the coast) · sesongNar(sp, p, H) when it opens
//   tau(p, q) the most rope a Danish seine may have out on each side (nm) · begrens(p) must the seine have a catch limiter there
//   kontroll(b) the coast guard's findings · kort the reasons' short labels
const KYST_LAND = {norge:'no'}, REGELVERK = {};
const RB_SVAR = ['at', 'byc', 'fjord', 'minMaal', 'minCm', 'minKg', 'minArter', 'slipp', 'sesong', 'sesongNar', 'tau', 'begrens', 'kontroll', 'kort'];
let RB = null;   // the rulebook in force
function regelverk(land, bok){
  const m = RB_SVAR.filter(k => bok[k] == null); if (m.length) throw new Error('regelverk: ' + land + ' mangler ' + m.join(', '));
  if (REGELVERK[land]) throw new Error('regelverk: ' + land + ' er skrevet to ganger');
  REGELVERK[land] = bok; if (COAST_IN.d && KYST_LAND[COAST_IN.id] === land) rbVelg();   // (a coast that was in before the files were read)
}
// the coast's rulebook comes in force, and the species get its minimum weights (SPECIES.minKg, without a place)
function rbVelg(){
  const land = KYST_LAND[COAST_IN.id], bok = land && Object.hasOwn(REGELVERK, land) ? REGELVERK[land] : null;
  if (!bok) throw new Error('regelverk: kysten ' + COAST_IN.id + ' har ikke noe eget');
  RB = bok; for (const sp of RB.minArter) SPECIES[sp].minKg = RB.minKg(sp);
}
onCoast(() => { if (Object.keys(REGELVERK).length) rbVelg(); });
