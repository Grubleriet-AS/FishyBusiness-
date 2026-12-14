// ===== The handbook's facts (OV1, 14.12.2026, docs/planer/handbok-oppslagsverk.md) =====
// A page of the handbook (src/handbok/<id>.json) never has a number of the game written by hand: its text has marks, [[key]], and
// a table is named by its key. Both are looked up here, in the game's own data, so a page cannot say something else than the game
// does after a number is tuned. The same functions answer in the game (ui/07d-oppslag.js) and in Node (tests/unit/handbok.test.mjs,
// and the web pages' build later), since the core runs in both. A key the code does not know gives undefined, and the unit test
// is red for a page that has one.
//
// Only what the player steers by is given a key (Jonas 14.12.2026: «tall spilleren styrer etter»): what a boat holds and carries,
// how long the gear should stand, the clock. Never the catch model's own factors.
//   baat.<id>.<felt>      a boat of VESSELS: navn, lengde (m), last (kg), is (kg), marsjfart, toppfart (knots), juksa (reels at most),
//                         garn, stamper (at most aboard), mannskap (crew at most, besides the player), koyer
//   staa.<slag>.best      the hour the gear holds the most (soakBest: line, garn, brf the monkfish net, teine)
//   staa.<slag>.pst.<t>   the share (%) of that most it holds after t hours (soakCurve)
//   staa.spis             the hour from which what hangs dead is eaten off (SOAK.eatH)
//   staa.teine.dor        the hour from which the catch starts to die in a pot (SOAK.pot.die)
//   tid.rate              game time against real time (GAME_RATE)
//   tid.spilltime         real minutes in a game hour; tid.spilldogn: real hours in a game day
const HBF_BAAT = {navn:v => v.name, lengde:v => v.len, last:v => v.holdCap, is:v => v.iceCap, marsjfart:v => v.vcruise, toppfart:v => v.vmax,
  juksa:v => v.jukseMax, garn:v => (v.gearMax || {}).garn, stamper:v => (v.gearMax || {}).stamp, mannskap:v => v.crewMax, koyer:v => v.berths};
// (no price: what a boat costs at the yard is not VESSELS.price alone. An ocean vessel's is havPrice, with its permit and by the time, and
// an offer with a licence adds the licence's value, ui/phone/10-fartoy.js. The independent check of OV1 found the table 30 to 350 million
// short for the ocean vessels. A price gets a key when it is the yard's own number, OV3)
const HBF_STAA = ['line', 'garn', 'brf', 'teine'];
// the value of a key: a number, a {no, en} text, or undefined when there is no such thing
function hbFakta(key){
  const p = String(key).split('.');
  if (p[0] === 'baat' && p.length === 3){ const v = Object.prototype.hasOwnProperty.call(VESSELS, p[1]) ? VESSELS[p[1]] : null, f = Object.prototype.hasOwnProperty.call(HBF_BAAT, p[2]) ? HBF_BAAT[p[2]] : null; return v && f ? f(v) : undefined; }
  if (p[0] === 'staa'){
    if (p.length === 2 && p[1] === 'spis') return SOAK.eatH[0];
    if (!HBF_STAA.includes(p[1])) return undefined;
    if (p.length === 3 && p[2] === 'best') return soakBest(p[1]).h;
    if (p.length === 3 && p[1] === 'teine' && p[2] === 'dor') return SOAK.pot.die[0][0];
    if (p.length === 4 && p[2] === 'pst' && /^[1-9][0-9]?$/.test(p[3])) return Math.round(100 * soakCurve(p[1], +p[3]).kg / soakBest(p[1]).kg);
    return undefined;
  }
  if (p[0] === 'tid' && p.length === 2) return p[1] === 'rate' ? GAME_RATE : p[1] === 'spilltime' ? 60 / GAME_RATE : p[1] === 'spilldogn' ? 24 / GAME_RATE : undefined;
  return undefined;
}
// a value as the page shows it: thousands apart and at most two decimals, the Norwegian way or the English; a text in its language
function hbVis(v, lang){
  if (v && typeof v === 'object') return String(v[lang === 'en' ? 'en' : 'no']);
  if (typeof v !== 'number' || !isFinite(v)) return typeof v === 'string' ? v : '';
  const r = Math.round(v * 100) / 100, [h, d] = Math.abs(r).toFixed(2).replace(/\.?0+$/, '').split('.');
  const tus = h.replace(/\B(?=(\d{3})+$)/g, lang === 'en' ? ',' : '\u00a0');
  return (r < 0 ? '\u2212' : '') + tus + (d ? (lang === 'en' ? '.' : ',') + d : '');
}
// (a key always has a dot; [[some-page]] without one is a link to another page, ui/07d-oppslag.js and tools/handbok/sider.mjs LENKE, OV2)
const HBF_MERKE = /\[\[([a-z0-9]+(?:\.[a-z0-9]+)+)\]\]/g;
// the keys a text asks for
function hbMerker(s){ return [...String(s).matchAll(HBF_MERKE)].map(m => m[1]); }
// a text with its marks filled in (a key that is not known leaves «?», and the unit test has said so before it gets here)
function hbTekst(s, lang){ return String(s).replace(HBF_MERKE, (m, k) => { const v = hbFakta(k); return v === undefined ? '?' : hbVis(v, lang); }); }
// the tables: {hode:[…], rader:[[…], …]} in the language asked for, or null. «–» where a boat has no such thing
const HBF_TAB = {
  // the boats that can be bought side by side, in the order of VESSELS (the order they are met in the game); one the yard still
  // has as «kommer» (lock) is not in it
  baater:{kol:[['Båt', 'Boat', 'navn'], ['Lasterom, kg', 'Hold, kg', 'last'], ['Marsjfart, knop', 'Cruising, knots', 'marsjfart'], ['Juksamaskiner', 'Jigging reels', 'juksa'], ['Garn', 'Nets', 'garn'],
    ['Stamper line', 'Tubs of line', 'stamper'], ['Mannskap', 'Crew', 'mannskap']], rader:() => Object.keys(VESSELS).filter(id => !VESSELS[id].lock).map(id => 'baat.' + id)}
};
function hbTabell(key, lang){
  const T = Object.prototype.hasOwnProperty.call(HBF_TAB, key) ? HBF_TAB[key] : null; if (!T) return null;
  return {hode:T.kol.map(c => c[lang === 'en' ? 1 : 0]), rader:T.rader().map(r => T.kol.map(c => { const v = hbFakta(r + '.' + c[2]); return v === undefined || v === null || v === 0 ? '–' : hbVis(v, lang); }))};
}
