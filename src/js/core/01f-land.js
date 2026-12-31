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
//   kontroll(b) the coast guard's findings {items, and what was looked at: gear, nets, hooks, sets, tot} · kort the reasons' short labels
//   setNei(x, p) why this gear may not go out at p beyond the closed places, or null · rokting(s, a, mid) what is said of gear left standing for a hours
//   paamelding(s) the sign-up a fishery asks for, made as the gear goes out (10-gear.js)
// (del b) The quotas, the levies, the VAT and the tax are the country's too:
//   kvote.adgang() may the bound boat fish for sale: 'none', or by which right (Norway: 'open', 'lukket'; a country with quotas of its own: 'egen')
//   kvote.inndras(H, q, acc) what is confiscated if the hold is landed now, at least {confBy:{species: share}} (landConf fills in the rest)
//   kvote.maalere(H) the quota meters' rows (rmMeters, 03l-room.js) · kvote.plass(sp, H) the kilos she may still land of a species
//   kvote.blakveite(p, had) whether a plant at p buys Greenland halibut (had: the landing notes show it did) · kvote.leppefisk(p) {q, n, min, max}: the
//   wrasse a year, the pots in the sea, the kinds' sizes · kvote.vederlag(sp) the share of a confiscation's value paid back · kvote.norsk true: Norway's quota system (03d-quota.js, 03i, 03l) holds
//   trekk, mva, skatt the numbers in force as TREKK, MVA and TAX (03-simulation.js); skatt.av(P, form, days, skj, carry) reckons the tax
// Norway's own schemes (the open and the closed group, the fishermen's register, the quota market, structure quotas, quota cooperation, the
// fresh-fish scheme, the ocean permits) ask kvNorsk() and are off on every other coast.
const KYST_LAND = {norge:'no'}, REGELVERK = {};
const RB_SVAR = ['at', 'byc', 'fjord', 'minMaal', 'minCm', 'minKg', 'minArter', 'slipp', 'sesong', 'sesongNar', 'tau', 'begrens', 'kontroll', 'kort', 'setNei', 'rokting', 'paamelding', 'kvote', 'trekk', 'mva', 'skatt'];
const RB_DEL = {kvote:['adgang', 'inndras', 'maalere', 'plass', 'vederlag', 'blakveite', 'leppefisk'], trekk:['lag', 'pens', 'prod', 'forsk', 'ress', 'ktrl', 'ktrlLen'], mva:['rate', 'limit'],
  skatt:['av', 'enkT', 'enkSettle', 'asT', 'asSettle', 'as', 'fisk', 'dep', 'depF', 'skjerm', 'min', 'change', 'warnD']};
let RB = null;   // the rulebook in force
function regelverk(land, bok){
  const m = RB_SVAR.flatMap(k => bok[k] == null ? [k] : (RB_DEL[k] || []).filter(d => bok[k][d] == null).map(d => k + '.' + d)); if (m.length) throw new Error('regelverk: ' + land + ' mangler ' + m.join(', '));
  if (REGELVERK[land]) throw new Error('regelverk: ' + land + ' er skrevet to ganger');
  REGELVERK[land] = bok; if (COAST_IN.d && KYST_LAND[COAST_IN.id] === land) rbVelg();   // (a coast that was in before the files were read)
}
// the coast's rulebook comes in force: the species get its minimum weights (SPECIES.minKg, without a place), the landing and the books its levies, VAT and tax
function rbVelg(){
  const land = KYST_LAND[COAST_IN.id], bok = land && REGELVERK[land];
  if (!bok) throw new Error('regelverk: kysten ' + COAST_IN.id + ' har ikke noe eget');
  RB = bok; for (const sp of RB.minArter) SPECIES[sp].minKg = RB.minKg(sp);
  TREKK = RB.trekk; MVA = RB.mva; TAX = RB.skatt;
}
const kvNorsk = () => RB.kvote.norsk === true;
onCoast(() => { if (Object.keys(REGELVERK).length) rbVelg(); });
