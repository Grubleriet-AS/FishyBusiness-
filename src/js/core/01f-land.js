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
// (del c) The words and the year are the country's too:
//   ord.<name> [Norwegian, English]: land the country · tilsyn who makes and keeps the fishery's rules · vakt who inspects at sea · vaktskip its
//   ship, when it comes to help · tapt whom lost gear is reported to · salgslag who settles the catch, short · lagnavn its whole name (the
//   sender) · trekk the levies' line in the books · skatt the tax office · foretak the register of companies · hav the marine research ·
//   sjofart who a man overboard is reported to · kart whose chart it is · ord.lov {key: [Norwegian, English]} the statute named in brackets
//   after a line that holds anywhere (lovR; a key the country has not is left out) ·
//   ord.funn {a finding's code: its statute} what the paper names after an inspection (09h-press.js) · ord.landsdeler {id: [Norwegian, English]} and
//   ord.landsdel(p) the parts of the coast (the village contest) · ord.deler [[id, Norwegian, English]] south to north and ord.del(p) the smaller
//   parts (Kystfareren, the guest books) · ord.sjo {what happened: [more to the lesson no, en, its source no, en]} (the
//   Safety card, mobLearn in 14b-sikkerhet.js; without one the lesson stands as good practice) · ord.kilde() where the rules in the game are from
//   and when they were read · ord.nett the web address of whoever makes them
//   aar.sesonger, aar.datoer, aar.felles the seasons told on the radio, the rules' dates and the shared events (09c-seasons.js), aar.fest the
//   skrei festival, true or false
//   laer() the cards of the Rules app's «Lær mer» [heading no, en, text no, en, source, url, true when it stands first], laer.mer the heading
//   over the rest [no, en] · sted(p) the rows of «Hvor du er» [[heading no, en], [text no, en], [small text no, en] or nothing]
// Norway's own schemes (the open and the closed group, the fishermen's register, the quota market, structure quotas, quota cooperation, the
// fresh-fish scheme, the ocean permits) ask kvNorsk() and are off on every other coast.
const KYST_LAND = {norge:'no'}, REGELVERK = {};
const RB_SVAR = ['at', 'byc', 'fjord', 'minMaal', 'minCm', 'minKg', 'minArter', 'slipp', 'sesong', 'sesongNar', 'tau', 'begrens', 'kontroll', 'kort', 'setNei', 'rokting', 'paamelding', 'kvote', 'trekk', 'mva', 'skatt', 'ord', 'aar', 'laer', 'sted'];
const RB_DEL = {kvote:['adgang', 'inndras', 'maalere', 'plass', 'vederlag', 'blakveite', 'leppefisk'], trekk:['lag', 'pens', 'prod', 'forsk', 'ress', 'ktrl', 'ktrlLen'], mva:['rate', 'limit'],
  skatt:['av', 'enkT', 'enkSettle', 'asT', 'asSettle', 'as', 'fisk', 'dep', 'depF', 'skjerm', 'min', 'change', 'warnD'],
  ord:['land', 'tilsyn', 'vakt', 'vaktskip', 'tapt', 'salgslag', 'lagnavn', 'trekk', 'skatt', 'foretak', 'hav', 'sjofart', 'kart', 'lov', 'funn', 'sjo', 'kilde', 'nett', 'landsdeler', 'landsdel', 'deler', 'del'], aar:['sesonger', 'datoer', 'felles', 'fest']};
let RB = null;   // the rulebook in force
let ORD = null;  // its words
function regelverk(land, bok){
  const tom = v => v == null || Array.isArray(v) && !Array.isArray(v[0]) && v.length > 0 && !(v[0] && v[1]);   // (a word is in both languages)
  const m = RB_SVAR.flatMap(k => bok[k] == null ? [k] : (RB_DEL[k] || []).filter(d => k === 'ord' ? tom(bok[k][d]) : bok[k][d] == null).map(d => k + '.' + d)); if (m.length) throw new Error('regelverk: ' + land + ' mangler ' + m.join(', '));
  if (REGELVERK[land]) throw new Error('regelverk: ' + land + ' er skrevet to ganger');
  REGELVERK[land] = bok; if (COAST_IN.d && KYST_LAND[COAST_IN.id] === land) rbVelg();   // (a coast that was in before the files were read)
}
// the coast's rulebook comes in force: the species get its minimum weights (SPECIES.minKg, without a place), the landing and the books its levies, VAT and tax
function rbVelg(){
  const land = KYST_LAND[COAST_IN.id], bok = land && REGELVERK[land];
  if (!bok) throw new Error('regelverk: kysten ' + COAST_IN.id + ' har ikke noe eget');
  RB = bok; for (const sp of RB.minArter) SPECIES[sp].minKg = RB.minKg(sp);
  TREKK = RB.trekk; MVA = RB.mva; TAX = RB.skatt; ORD = RB.ord; LANDSDEL = ORD.landsdeler; SEASON_EV = RB.aar.sesonger; SEASON_FIXED = RB.aar.datoer; EVENTS = RB.aar.felles;
  [ACCT.trekk.no, ACCT.trekk.en] = ORD.trekk;
}
const kvNorsk = () => RB.kvote.norsk === true;
// a word at the start of a sentence, the statute in brackets after a line (i 0 Norwegian, 1 English), and a text written once with the
// words left open: «{tilsyn}», «{Vakt}» at the start of a sentence
const ordC = s => s[0].toUpperCase() + s.slice(1);
const lovR = (k, i) => { const r = ORD.lov[k]; return r ? ' (' + r[i] + ')' : ''; };
// the owner's form: «Fiskeridirektoratets», «the Directorate of Fisheries'»
const ordG = (k, i) => ORD[k][i] + (i ? /s$/.test(ORD[k][1]) ? '\'' : '\'s' : /[sxz]$/.test(ORD[k][0]) ? '\'' : 's');
// a message's sender in English, when it is one of the country's own bodies (msgFrom, ui/01-i18n.js, asks it after Norway's list)
const ordFra = f => { if (!RB || kvNorsk()) return ''; const k = ['tilsyn', 'vakt', 'tapt', 'lagnavn', 'skatt', 'foretak', 'hav', 'sjofart'].find(n => ORD[n][0] === f); return k ? ordC(ORD[k][1]) : ''; };
const ordT = (s, i) => s.replace(/\{([A-Za-zæøå]+)\}/g, (m, k) => { const w = ORD[k[0].toLowerCase() + k.slice(1)]; return !w ? m : k[0] === k[0].toUpperCase() ? ordC(w[i]) : w[i]; });
onCoast(() => { if (Object.keys(REGELVERK).length) rbVelg(); });
// ---- which coast a boat and a harbour belong to (VK4, steg 345, 31.12.2026) ----
// A boat has her coast in the save (kyst, one of VKEYS in 03-simulation.js). A boat without one is on Norway's coast, as every boat was before
// there were others, and nothing is written for Norway: a save from before is the same, sign for sign. Her gear is hers (vid) and so is
// its coast. A harbour's id says which coast it is on: «skottland-lerwick», the coast's id (letters alone) and a hyphen first; the
// Norwegian ones, older than the other coasts, never begin so (kystHavner stops the start on a harbour that says another coast than the one that is in), so a row from
// the server with a harbour in it (a landing, a boat for sale) needs no field of its own. A cell of the sea needs none either: its key is its
// place in the one map (gridKey, 00-proj.js), and the North Sea is the same cell for a boat from Norway and one from Scotland
// (tests/unit/kystlagring.test.mjs has every coast that is to come).
const KYST0 = 'norge';
const kystInne = () => COAST_IN.id || COAST_PACK.id;   // the coast the game is on, or, before its pack is in, the one the start fetches
const boatKyst = v => v && v.kyst || KYST0;
const portKyst = id => (/^([a-z]+)-/.exec(id) || [0, KYST0])[1];
function kystMerk(v){ if (kystInne() !== KYST0) v.kyst = kystInne(); }   // a new boat, bought or begun with
function kystHavner(){ for (const p of PORTS) if (portKyst(p.id) !== kystInne()) throw new Error('kysten ' + kystInne() + ': havna ' + p.id + ' må starte med kysten sin'); }
// what in a save this page cannot open, or '': a save of a later kind ('v3'), or a boat on a coast that is not in ('skottland'). load()
// (ui/02-format-state.js) stops the start on it: played on from here, the boat would be moved to the nearest harbour of this coast and saved
function saveFremmed(o){
  if (!o || typeof o !== 'object') return ''; if (o.v > 2) return 'v' + o.v;
  for (const v of o.fleet && o.fleet.length ? o.fleet : [o]) if (boatKyst(v) !== kystInne()) return boatKyst(v);
  return '';
}
